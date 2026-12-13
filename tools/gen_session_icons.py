#!/usr/bin/env python3
"""Generate session icons (shut down, restart, log out, lock, switch user,
suspend, hibernate, scheduled shut-down) and system-run in the Kenny Glow style.

Usage: gen_session_icons.py OUTDIR
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_nm_icons import defs, tile, svg, CYAN, AMBER, GRAY, DARK, PLATE  # noqa: E402

RED = ("#ff6b7a", "#ff2d75", "#ff4d6d", "#ffd0d8")
VIOLET = ("#c3a6ff", "#6f5bff", "#9b7bff", "#e6dcff")


def glow_and(shape_attrs, pal, width=8):
    """A stroked shape with a soft glow under it."""
    return (f'  <path {shape_attrs} fill="none" stroke="{pal[2]}" stroke-width="{width + 3}" '
            f'stroke-linecap="round" stroke-linejoin="round" opacity="0.6" filter="url(#softer)"/>\n'
            f'  <path {shape_attrs} fill="none" stroke="url(#lit)" stroke-width="{width}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>\n')


def pt(cx, cy, r, deg):
    a = math.radians(deg)
    return cx + r * math.cos(a), cy + r * math.sin(a)


def power(pal, cx=64, cy=68, r=26, width=8):
    x0, y0 = pt(cx, cy, r, -50)
    x1, y1 = pt(cx, cy, r, 230)
    d = f'd="M{x0:.1f} {y0:.1f} A{r} {r} 0 1 1 {x1:.1f} {y1:.1f} M{cx} {cy - r - 8} V{cy - 4}"'
    return glow_and(d, pal, width)


def restart(pal):
    cx, cy, r = 64, 66, 26
    a0, a1 = -40, 230          # clockwise from upper right, around, to upper left
    x0, y0 = pt(cx, cy, r, a0)
    x1, y1 = pt(cx, cy, r, a1)
    body = glow_and(f'd="M{x0:.1f} {y0:.1f} A{r} {r} 0 1 1 {x1:.1f} {y1:.1f}"', pal)
    # arrowhead at the end, pointing along the clockwise tangent
    t = math.radians(a1)
    tx, ty = -math.sin(t), math.cos(t)          # tangent (clockwise in screen coords)
    nx, ny = math.cos(t), math.sin(t)           # outward normal
    tipx, tipy = x1 + tx * 13, y1 + ty * 13
    b1x, b1y = x1 + nx * 10, y1 + ny * 10
    b2x, b2y = x1 - nx * 10, y1 - ny * 10
    head = (f'  <path d="M{tipx:.1f} {tipy:.1f} L{b1x:.1f} {b1y:.1f} L{b2x:.1f} {b2y:.1f} Z" '
            f'fill="url(#lit)" stroke="url(#lit)" stroke-width="3" stroke-linejoin="round"/>\n')
    return body + head


def log_out(pal):
    door = glow_and('d="M66 40 H42 V92 H66"', pal, 7)
    arrow = glow_and('d="M56 66 H94 M82 53 L95 66 L82 79"', pal, 7)
    return door + arrow


def lock(pal):
    hl = pal[3]
    shackle = glow_and('d="M48 62 V50 a16 16 0 0 1 32 0 V62"', pal, 7)
    body = (f'  <rect x="38" y="60" width="52" height="38" rx="8" fill="none" stroke="{pal[2]}" stroke-width="7" opacity="0.6" filter="url(#softer)"/>\n'
            f'  <rect x="38" y="60" width="52" height="38" rx="8" fill="{PLATE}" stroke="url(#lit)" stroke-width="4.5"/>\n'
            f'  <circle cx="64" cy="76" r="5.5" fill="{hl}"/>\n'
            f'  <rect x="61.5" y="78" width="5" height="11" rx="2.5" fill="{hl}"/>\n')
    return shackle + body


def person(cx, cy, scale, fill, stroke, opacity=1.0):
    r = 11 * scale
    sh = (f'M{cx - 22 * scale:.1f} {cy + 34 * scale:.1f} '
          f'a{22 * scale:.1f} {20 * scale:.1f} 0 0 1 {44 * scale:.1f} 0 Z')
    return (f'  <g opacity="{opacity}">\n'
            f'    <circle cx="{cx}" cy="{cy}" r="{r:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="4"/>\n'
            f'    <path d="{sh}" fill="{fill}" stroke="{stroke}" stroke-width="4" stroke-linejoin="round"/>\n'
            f'  </g>\n')


def switch_user(pal):
    back = person(80, 46, 0.85, PLATE, "#6b7385", 0.9)
    glow = (f'  <circle cx="54" cy="54" r="15" fill="{pal[2]}" opacity="0.35" filter="url(#softer)"/>\n')
    front = person(54, 54, 1.0, PLATE, "url(#lit)")
    return back + glow + front


def moon(pal, cx=62, cy=60, r=28):
    # crescent: big circle minus an offset circle
    ox, oy = cx + 14, cy - 10
    d = (f'M{cx} {cy - r} A{r} {r} 0 1 0 {cx + r * 0.94:.1f} {cy + r * 0.34:.1f} '
         f'A{r * 0.82:.1f} {r * 0.82:.1f} 0 1 1 {cx} {cy - r} Z')
    hl = pal[3]
    return (f'  <path d="{d}" fill="{pal[2]}" opacity="0.6" filter="url(#softer)"/>\n'
            f'  <path d="{d}" fill="url(#lit)"/>\n'
            f'  <circle cx="{ox + 14}" cy="{oy - 8}" r="2.6" fill="{hl}"/>\n'
            f'  <circle cx="{ox + 22}" cy="{oy + 10}" r="1.8" fill="{hl}"/>\n')


def suspend(pal):
    return moon(pal)


def hibernate(pal):
    # moon going down into a tray (saved to disk)
    m = moon(pal, cx=60, cy=50, r=22)
    tray = glow_and('d="M38 84 V96 H90 V84"', pal, 6)
    arrow = glow_and('d="M64 74 V90 M57 83 L64 90 L71 83"', pal, 5)
    return m + tray + arrow


def clock(pal):
    face = (f'  <circle cx="60" cy="62" r="30" fill="none" stroke="{pal[2]}" stroke-width="8" opacity="0.6" filter="url(#softer)"/>\n'
            f'  <circle cx="60" cy="62" r="30" fill="{PLATE}" stroke="url(#lit)" stroke-width="5"/>\n')
    ticks = "".join(
        '  <line x1="{:.1f}" y1="{:.1f}" x2="{:.1f}" y2="{:.1f}" stroke="{}" stroke-width="3" stroke-linecap="round"/>\n'.format(
            *pt(60, 62, 22, a), *pt(60, 62, 26, a), pal[3]) for a in range(-90, 270, 90))
    hands = (f'  <path d="M60 62 V45 M60 62 L72 70" fill="none" stroke="{pal[3]}" stroke-width="4.5" stroke-linecap="round"/>\n'
             f'  <circle cx="60" cy="62" r="3.5" fill="{pal[3]}"/>\n')
    return face + ticks + hands


def power_badge():
    pal = RED
    return (f'  <rect x="74" y="74" width="44" height="44" rx="11" fill="{DARK}" stroke="{DARK}" stroke-width="6"/>\n'
            f'  <rect x="74" y="74" width="44" height="44" rx="11" fill="{PLATE}" stroke="{pal[0]}" stroke-width="3"/>\n'
            + power(pal, cx=96, cy=98, r=10, width=4).replace('url(#lit)', pal[0]))


def gear_path(cx, cy, r_out, r_in, teeth, phase=0.0):
    """Closed gear outline: trapezoid teeth around a circle."""
    pts = []
    step = 2 * math.pi / teeth
    for i in range(teeth):
        a = phase + i * step
        for da, r in ((-0.30, r_in), (-0.17, r_out), (0.17, r_out), (0.30, r_in)):
            ang = a + da * step * 2
            pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + " Z"


def run(pal):
    """Borderless glass gears (no tile), like the app icons."""
    hl = pal[3]
    big = gear_path(52, 54, 44, 35, 10)
    small = gear_path(94, 94, 27, 20, 8, phase=0.2)
    out = ""
    for d in (big, small):
        out += (f'  <path d="{d}" fill="none" stroke="{pal[2]}" stroke-width="7" opacity="0.45" filter="url(#soft)"/>\n'
                f'  <path d="{d}" fill="url(#body)" stroke="url(#lit)" stroke-width="4" stroke-linejoin="round"/>\n')
    out += (f'  <circle cx="52" cy="54" r="14" fill="none" stroke="{hl}" stroke-width="5"/>\n'
            f'  <circle cx="94" cy="94" r="8" fill="none" stroke="{hl}" stroke-width="4"/>\n')
    return out


def build():
    icons = {}
    icons["system-shutdown"] = svg(defs(RED) + tile(RED) + power(RED))
    icons["system-reboot"] = svg(defs(CYAN) + tile(CYAN) + restart(CYAN))
    icons["system-log-out"] = svg(defs(AMBER) + tile(AMBER) + log_out(AMBER))
    icons["system-lock-screen"] = svg(defs(CYAN) + tile(CYAN) + lock(CYAN))
    icons["system-switch-user"] = svg(defs(CYAN) + tile(CYAN) + switch_user(CYAN))
    icons["system-suspend"] = svg(defs(VIOLET) + tile(VIOLET) + suspend(VIOLET))
    icons["system-hibernate"] = svg(defs(VIOLET) + tile(VIOLET) + hibernate(VIOLET))
    icons["appointment-soon"] = svg(defs(AMBER) + tile(AMBER) + clock(AMBER) + power_badge())
    icons["system-run"] = svg(defs(GRAY) + run(GRAY))
    return icons


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    for name, data in build().items():
        with open(os.path.join(out, name + ".svg"), "w") as fh:
            fh.write(data)
    print(f"wrote {len(build())} icons to {out}")


if __name__ == "__main__":
    main()
