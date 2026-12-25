#!/usr/bin/env python3
"""Generate the Kenny Glow theme for Cairo-Dock's Clock applet (analog mode).

Layer files (100x100 canvas, clock centered at 50,50):
  clock-drop-shadow, clock-face, clock-marks, clock-face-shadow, clock-glass, clock-frame
Hands are drawn lying flat, pointing right (+x) from the pivot at (0,0);
the applet rotates them. Tails stay within 11 px behind the pivot and nothing
is thicker than 4 px (see theme.conf).

Usage: gen_clock_theme.py OUTDIR
"""
import math
import os
import sys


def _mix(c1, c2, t):
    p = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    q = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(p, q))

CYAN = ("#5ef2ff", "#2f7bff", "#3fd8ff", "#c4f9ff")
SECOND = "#ff4d5e"  # Kenny Glow red
ORANGE = ("#ffd166", "#ff7a3d")  # the touchpad-tray mouse: light end, deep end
DARK = "#141821"


# The clock is drawn at this share of its square, centred, so it has equal breathing room on every
# side in the dock whatever sits next to it (the frame used to run edge to edge).
SCALE = 0.86


def svg(body, defs=""):
    o = 50 * (1 - SCALE)
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100">\n'
            + (f"  <defs>\n{defs}  </defs>\n" if defs else "")
            + f'<g transform="translate({o:g} {o:g}) scale({SCALE:g})">\n' + body + "</g>\n</svg>\n")


def hand_svg(body, defs=""):
    # hands: pivot at (0,0), pointing right; same 100x100 page as the default theme.
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100">\n'
            + (f"  <defs>\n{defs}  </defs>\n" if defs else "")
            + f'<g transform="scale({SCALE:g})">\n' + body + "</g>\n</svg>\n")


def build():
    a, b, g, hl = CYAN
    f = {}

    f["clock-drop-shadow"] = svg(
        '  <circle cx="51" cy="52" r="46" fill="#000000" opacity="0.35" filter="url(#ds)"/>\n',
        '    <filter id="ds" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="2.5"/></filter>\n')

    f["clock-face"] = svg(
        '  <circle cx="50" cy="50" r="45" fill="url(#face)"/>\n'
        '  <circle cx="50" cy="50" r="45" fill="url(#under)"/>\n',
        '    <radialGradient id="face" cx="0.38" cy="0.28" r="0.85">\n'
        f'      <stop offset="0" stop-color="{_mix("#3a4356", g, 0.22)}"/>\n'
        f'      <stop offset="0.55" stop-color="{_mix("#1f2533", b, 0.12)}"/>\n'
        '      <stop offset="1" stop-color="#0c0f16"/>\n'
        '    </radialGradient>\n'
        '    <linearGradient id="under" x1="0" y1="1" x2="0" y2="0">\n'
        f'      <stop offset="0" stop-color="{g}" stop-opacity="0.45"/>\n'
        f'      <stop offset="0.28" stop-color="{g}" stop-opacity="0.08"/>\n'
        f'      <stop offset="0.45" stop-color="{g}" stop-opacity="0"/>\n'
        '    </linearGradient>\n')

    marks = ""
    for i in range(60):  # faint minute dots
        if i % 5:
            x, y = 50 + 39 * math.sin(math.radians(i * 6)), 50 - 39 * math.cos(math.radians(i * 6))
            marks += f'  <circle cx="{x:.2f}" cy="{y:.2f}" r="0.55" fill="{hl}" opacity="0.35"/>\n'
    for h in range(12):  # hour marks: bright bars at 12/3/6/9, softer ones elsewhere
        ang = math.radians(h * 30)
        major = (h % 3 == 0)
        r0, r1 = (31, 40) if major else (34, 40)
        x0, y0 = 50 + r0 * math.sin(ang), 50 - r0 * math.cos(ang)
        x1, y1 = 50 + r1 * math.sin(ang), 50 - r1 * math.cos(ang)
        if major:
            marks += (f'  <line x1="{x0:.2f}" y1="{y0:.2f}" x2="{x1:.2f}" y2="{y1:.2f}" stroke="{g}" stroke-width="4.5" stroke-linecap="round" opacity="0.6" filter="url(#mg)"/>\n'
                      f'  <line x1="{x0:.2f}" y1="{y0:.2f}" x2="{x1:.2f}" y2="{y1:.2f}" stroke="{a}" stroke-width="2.6" stroke-linecap="round"/>\n')
        else:
            marks += f'  <line x1="{x0:.2f}" y1="{y0:.2f}" x2="{x1:.2f}" y2="{y1:.2f}" stroke="{hl}" stroke-width="1.6" stroke-linecap="round" opacity="0.75"/>\n'
    f["clock-marks"] = svg(marks, '    <filter id="mg" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="1.2"/></filter>\n')

    # inner vignette over the hands, for depth
    f["clock-face-shadow"] = svg(
        '  <circle cx="50" cy="50" r="44" fill="url(#vig)"/>\n',
        '    <radialGradient id="vig" cx="0.5" cy="0.5" r="0.5">\n'
        '      <stop offset="0.82" stop-color="#000000" stop-opacity="0"/><stop offset="1" stop-color="#000000" stop-opacity="0.45"/>\n'
        '    </radialGradient>\n')

    # glossy glass: bright specular cap across the top, small sparkle
    f["clock-glass"] = svg(
        '  <path d="M8 46 A42 42 0 0 1 92 46 Q50 34 8 46 Z" fill="url(#gl)"/>\n'
        '  <ellipse cx="33" cy="20" rx="7" ry="3.2" transform="rotate(-28 33 20)" fill="#ffffff" opacity="0.35"/>\n',
        '    <linearGradient id="gl" x1="0" y1="0" x2="0" y2="1">\n'
        '      <stop offset="0" stop-color="#ffffff" stop-opacity="0.42"/>\n'
        '      <stop offset="0.75" stop-color="#ffffff" stop-opacity="0.08"/>\n'
        '      <stop offset="1" stop-color="#ffffff" stop-opacity="0"/>\n'
        '    </linearGradient>\n')

    # glowing chrome-banded cyan ring with dark outer edge and bright inner edge
    f["clock-frame"] = svg(
        f'  <circle cx="50" cy="50" r="46" fill="none" stroke="{g}" stroke-width="4" opacity="0.55" filter="url(#fg)"/>\n'
        '  <circle cx="50" cy="50" r="46" fill="none" stroke="#05070b" stroke-width="4.4" opacity="0.7"/>\n'
        '  <circle cx="50" cy="50" r="46" fill="none" stroke="url(#rim)" stroke-width="2.8"/>\n'
        '  <circle cx="50" cy="50" r="46" fill="none" stroke="#ffffff" stroke-width="0.8" opacity="0.5"/>\n'
        f'  <circle cx="50" cy="50" r="43.6" fill="none" stroke="{DARK}" stroke-width="1"/>\n',
        '    <linearGradient id="rim" x1="0" y1="0" x2="1" y2="1">\n'
        f'      <stop offset="0" stop-color="{_mix(a, "#ffffff", 0.7)}"/><stop offset="0.18" stop-color="{a}"/>\n'
        f'      <stop offset="0.4" stop-color="{_mix(b, "#000000", 0.25)}"/><stop offset="0.55" stop-color="{_mix(a, "#ffffff", 0.45)}"/>\n'
        f'      <stop offset="0.75" stop-color="{b}"/><stop offset="1" stop-color="{_mix(b, "#000000", 0.4)}"/>\n'
        '    </linearGradient>\n'
        '    <filter id="fg" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="2"/></filter>\n')

    # hands (pivot 0,0, pointing right; thickness within +-2)
    f["clock-hour-hand"] = hand_svg(
        '  <path d="M -4 0 L 20.5 0" stroke="url(#hh)" stroke-width="3.6" stroke-linecap="round"/>\n'
        '  <path d="M -2.5 -0.5 L 19 -0.5" stroke="#ffffff" stroke-width="1" stroke-linecap="round" opacity="0.55"/>\n'
        f'  <circle cx="0" cy="0" r="2" fill="{ORANGE[1]}"/>\n'
        '  <circle cx="-0.6" cy="-0.6" r="0.7" fill="#ffffff" opacity="0.7"/>\n',
        f'    <linearGradient id="hh" x1="-4" y1="0" x2="20.5" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{ORANGE[1]}"/><stop offset="1" stop-color="{ORANGE[0]}"/></linearGradient>\n')
    f["clock-minute-hand"] = hand_svg(
        '  <path d="M -6 0 L 30 0" stroke="url(#mh)" stroke-width="2.6" stroke-linecap="round"/>\n'
        '  <path d="M -4.5 -0.4 L 28.5 -0.4" stroke="#ffffff" stroke-width="0.8" stroke-linecap="round" opacity="0.55"/>\n'
        f'  <circle cx="0" cy="0" r="1.8" fill="{ORANGE[1]}"/>\n'
        '  <circle cx="-0.5" cy="-0.5" r="0.6" fill="#ffffff" opacity="0.7"/>\n',
        f'    <linearGradient id="mh" x1="-6" y1="0" x2="30" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{ORANGE[1]}"/><stop offset="1" stop-color="{ORANGE[0]}"/></linearGradient>\n')
    f["clock-second-hand"] = hand_svg(
        f'  <path d="M -9 0 L 35 0" stroke="{SECOND}" stroke-width="1" stroke-linecap="round"/>\n'
        f'  <circle cx="-7" cy="0" r="1.9" fill="{SECOND}"/>\n'
        f'  <circle cx="0" cy="0" r="1.6" fill="{SECOND}"/>\n'
        f'  <circle cx="0" cy="0" r="0.7" fill="{DARK}"/>\n')

    # hand shadows: same shapes, dark and soft (the applet offsets them)
    f["clock-hour-hand-shadow"] = hand_svg('  <path d="M -4 0 L 20.5 0" stroke="#000000" stroke-opacity="0.35" stroke-width="3.6" stroke-linecap="round"/>\n')
    f["clock-minute-hand-shadow"] = hand_svg('  <path d="M -6 0 L 30 0" stroke="#000000" stroke-opacity="0.35" stroke-width="2.6" stroke-linecap="round"/>\n')
    f["clock-second-hand-shadow"] = hand_svg('  <path d="M -9 0 L 35 0" stroke="#000000" stroke-opacity="0.3" stroke-width="1" stroke-linecap="round"/>\n')
    return f


THEME_CONF = """[Needle]
# height of the biggest needle, in pixels
height = 4
# horizontal left offset, in pixels.
offset x = 11
"""

README = "Kenny Glow: glossy dark glass face, chrome-banded, glowing cyan ring, orange hands (like the touchpad-tray mouse) and a red second hand. GPL-3.0-or-later (part of Kenny Glow).\n"


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "Kenny-Glow-Cyan"
    os.makedirs(out, exist_ok=True)
    files = build()
    for name, data in files.items():
        with open(os.path.join(out, name + ".svg"), "w") as fh:
            fh.write(data)
    with open(os.path.join(out, "theme.conf"), "w") as fh:
        fh.write(THEME_CONF)
    with open(os.path.join(out, "readme"), "w") as fh:
        fh.write(README)
    print(f"wrote {len(files)} layers + theme.conf + readme to {out}")


if __name__ == "__main__":
    main()
