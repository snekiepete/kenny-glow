#!/usr/bin/env python3
"""Generate nm-applet icons in the touchpad-tray "glass + glow" style.

Usage: gen_nm_icons.py OUTDIR
Writes OUTDIR/*.svg plus -symbolic.svg symlinks for the names nm-applet asks for.
"""
import math
import os
import sys

CYAN = ("#5ef2ff", "#2f7bff", "#3fd8ff", "#c4f9ff")   # rim start, rim end, glow, highlight
AMBER = ("#ffd166", "#ff7a3d", "#ffb347", "#ffe7a8")
GRAY = ("#8a93a6", "#555d6e", "#6b7385", "#b9c0cf")
UNLIT = "#353c4d"
RED = "#ff4d5e"
DARK = "#141821"
PLATE = "#1d222d"

CX, BASE_Y = 64, 94          # wifi fan origin
ARC_RADII = (26, 41, 56)


def defs(pal, glow=True):
    a, b, g, _ = pal
    s = f'''  <defs>
    <linearGradient id="body" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#2b3140"/><stop offset="1" stop-color="{DARK}"/>
    </linearGradient>
    <linearGradient id="rim" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/>
    </linearGradient>
    <linearGradient id="lit" gradientUnits="userSpaceOnUse" x1="14" y1="14" x2="114" y2="114">
      <stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/>
    </linearGradient>
    <filter id="soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="4"/></filter>
    <filter id="softer" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3"/></filter>
  </defs>
'''
    return s


def tile(pal, glow=True):
    g = pal[2]
    s = ""
    if glow:
        s += f'  <rect x="14" y="14" width="100" height="100" rx="22" fill="none" stroke="{g}" stroke-width="6" opacity="0.45" filter="url(#soft)"/>\n'
    s += '  <rect x="14" y="14" width="100" height="100" rx="22" fill="url(#body)" stroke="url(#rim)" stroke-width="4"/>\n'
    return s


def svg(body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128">\n{body}</svg>\n'


def arc_path(r):
    a0, a1 = math.radians(225), math.radians(315)
    x0, y0 = CX + r * math.cos(a0), BASE_Y + r * math.sin(a0)
    x1, y1 = CX + r * math.cos(a1), BASE_Y + r * math.sin(a1)
    return f"M{x0:.1f} {y0:.1f} A{r} {r} 0 0 1 {x1:.1f} {y1:.1f}"


def wifi(levels_lit, pal, lit_set=None):
    """levels_lit: 0..4 = dot + arcs lit cumulatively. lit_set overrides with explicit indices."""
    lit = set(range(levels_lit)) if lit_set is None else set(lit_set)
    glow, unlit = "", ""
    # element 0 = dot, 1..3 = arcs
    for i in range(4):
        if i == 0:
            el = f'<circle cx="{CX}" cy="{BASE_Y - 4}" r="7.5" '
            on = f'{el}fill="url(#lit)"/>'
            off = f'{el}fill="{UNLIT}"/>'
            gl = f'{el}fill="{pal[2]}" opacity="0.7" filter="url(#softer)"/>'
        else:
            d = arc_path(ARC_RADII[i - 1])
            on = f'<path d="{d}" fill="none" stroke="url(#lit)" stroke-width="9" stroke-linecap="round"/>'
            off = f'<path d="{d}" fill="none" stroke="{UNLIT}" stroke-width="9" stroke-linecap="round"/>'
            gl = f'<path d="{d}" fill="none" stroke="{pal[2]}" stroke-width="10" stroke-linecap="round" opacity="0.6" filter="url(#softer)"/>'
        if i in lit:
            glow += "  " + gl + "\n"
            unlit += "  " + on + "\n"
        else:
            unlit += "  " + off + "\n"
    return glow + unlit


def lock_badge(pal):
    hl = pal[3]
    return f'''  <rect x="74" y="74" width="44" height="44" rx="11" fill="{DARK}" stroke="{DARK}" stroke-width="6"/>
  <rect x="74" y="74" width="44" height="44" rx="11" fill="{PLATE}" stroke="url(#rim)" stroke-width="3"/>
  <path d="M88 93 v-5 a8 8 0 0 1 16 0 v5" fill="none" stroke="{hl}" stroke-width="3.5"/>
  <rect x="84" y="92" width="24" height="17" rx="3.5" fill="{hl}"/>
  <circle cx="96" cy="99.5" r="2.6" fill="{PLATE}"/>
'''


def slash():
    return f'''  <line x1="30" y1="100" x2="98" y2="28" stroke="{DARK}" stroke-width="12" stroke-linecap="round"/>
  <line x1="30" y1="100" x2="98" y2="28" stroke="{RED}" stroke-width="6" stroke-linecap="round"/>
'''


def wired(pal):
    hl = pal[3]
    pins = "".join(
        f'  <line x1="{x}" y1="50" x2="{x}" y2="61" stroke="{hl}" stroke-width="3" stroke-linecap="round"/>\n'
        for x in range(45, 84, 7))
    port = 'M38 46 a6 6 0 0 1 6 -6 h40 a6 6 0 0 1 6 6 v34 a6 6 0 0 1 -6 6 h-10 v8 h-20 v-8 h-10 a6 6 0 0 1 -6 -6 z'
    return (f'  <path d="{port}" fill="none" stroke="{pal[2]}" stroke-width="7" opacity="0.6" filter="url(#softer)"/>\n'
            f'  <path d="{port}" fill="{PLATE}" stroke="url(#lit)" stroke-width="4.5" stroke-linejoin="round"/>\n'
            + pins)


SHIELD = 'M64 32 L90 41 V62 C90 79 78 90 64 96 C50 90 38 79 38 62 V41 Z'


def shield(pal):
    hl = pal[3]
    return (f'  <path d="{SHIELD}" fill="none" stroke="{pal[2]}" stroke-width="7" opacity="0.6" filter="url(#softer)"/>\n'
            f'  <path d="{SHIELD}" fill="{PLATE}" stroke="url(#lit)" stroke-width="4.5" stroke-linejoin="round"/>\n'
            f'  <path d="M57 63 v-5 a7 7 0 0 1 14 0 v5" fill="none" stroke="{hl}" stroke-width="3.5"/>\n'
            f'  <rect x="53" y="62" width="22" height="16" rx="3.5" fill="{hl}"/>\n')


def spinner(pal, frame, nframes):
    ang = frame * 360 / nframes
    r = 41
    d = f"M{CX} {64 - r} A{r} {r} 0 0 1 {CX + r} 64"
    return (f'  <g transform="rotate({ang:.1f} 64 64)">\n'
            f'    <path d="{d}" fill="none" stroke="{pal[2]}" stroke-width="6" stroke-linecap="round" opacity="0.6" filter="url(#softer)"/>\n'
            f'    <path d="{d}" fill="none" stroke="url(#lit)" stroke-width="4" stroke-linecap="round"/>\n'
            f'  </g>\n')


def build():
    icons = {}
    levels = {"00": 0, "25": 1, "50": 2, "75": 3, "100": 4}
    for name, n in levels.items():
        pal = AMBER if n <= 1 else CYAN   # weak signal reads amber
        base = defs(pal) + tile(pal) + wifi(max(n, 0), pal)
        icons[f"nm-signal-{name}"] = svg(base)
        icons[f"nm-signal-{name}-secure"] = svg(base + lock_badge(pal))
    icons["nm-device-wireless"] = icons["nm-signal-100"]
    icons["nm-adhoc"] = icons["nm-signal-100"]

    icons["nm-device-wired"] = svg(defs(CYAN) + tile(CYAN) + wired(CYAN))
    icons["nm-device-wired-secure"] = svg(defs(CYAN) + tile(CYAN) + wired(CYAN) + lock_badge(CYAN))

    icons["nm-no-connection"] = svg(defs(GRAY) + tile(GRAY, glow=False) + wifi(0, GRAY) + slash())

    # Connecting: 3 stages x 11 frames.
    # stage 1: one element sweeps outward; stage 2: arcs fill up; stage 3: fill up, turning cyan.
    for stage in (1, 2, 3):
        pal = CYAN if stage == 3 else AMBER
        for f in range(1, 12):
            k = (f - 1) % 4
            lit = [k] if stage == 1 else list(range(k + 1))
            icons[f"nm-stage0{stage}-connecting{f:02d}"] = svg(defs(pal) + tile(pal) + wifi(0, pal, lit))

    icons["nm-vpn-active-lock"] = svg(defs(CYAN) + tile(CYAN) + shield(CYAN))
    icons["nm-vpn-standalone-lock"] = icons["nm-vpn-active-lock"]
    for f in range(1, 15):
        icons[f"nm-vpn-connecting{f:02d}"] = svg(defs(AMBER) + tile(AMBER) + shield(AMBER) + spinner(AMBER, f - 1, 14))
    return icons


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    icons = build()
    for name, data in icons.items():
        with open(os.path.join(out, name + ".svg"), "w") as fh:
            fh.write(data)
        link = os.path.join(out, name + "-symbolic.svg")
        if os.path.lexists(link):
            os.remove(link)
        os.symlink(name + ".svg", link)
    print(f"wrote {len(icons)} icons (+ symbolic links) to {out}")


if __name__ == "__main__":
    main()
