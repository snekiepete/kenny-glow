#!/usr/bin/env python3
"""Generate menu category icons (GMenu / any XDG menu) in the borderless Kenny Glow style.

  applications-accessories   glass desk cup holding a pencil (amber), ruler (cyan)
                             and scissors (magenta)
  applications-graphics      glass artist's palette with glowing paint wells (cyan,
                             magenta, amber, green) and a violet brush
  applications-internet      glossy 3D blue globe with ice-blue North and South America
  applications-office        glass document (silver) with text lines and a magenta/amber/green
                             bar chart
  applications-multimedia    glass headphones (violet) around a glowing play button (amber)
  applications-system        stack of three steel-blue glass system units with green, amber
                             and cyan status lights
  preferences-system         System Preferences: three glass toggles (cyan on, off, magenta on)

Usage: gen_category_icons.py OUTDIR
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_nm_icons import defs, svg, CYAN, AMBER, GRAY, DARK  # noqa: E402

TEAL = ("#7ff5e1", "#14b8a6", "#2ee6c8", "#d4fff7")
MAGENTA = ("#ff8ad8", "#c03cff", "#f05cff", "#ffe0f7")


def grad(gid, pal):
    return (f'    <linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="{pal[0]}"/><stop offset="1" stop-color="{pal[1]}"/></linearGradient>\n')


def accessories(cup):
    s = '  <defs>\n' + grad("gA", AMBER) + grad("gC", CYAN) + grad("gM", MAGENTA) + '  </defs>\n'
    # ruler (cyan), leaning left
    s += ('  <g transform="rotate(-16 40 70)">\n'
          f'    <rect x="28" y="10" width="20" height="66" rx="4" fill="none" stroke="{CYAN[2]}" stroke-width="7" opacity="0.45" filter="url(#soft)"/>\n'
          f'    <rect x="28" y="10" width="20" height="66" rx="4" fill="{DARK}" stroke="url(#gC)" stroke-width="3.5"/>\n'
          + "".join(f'    <line x1="28" y1="{y}" x2="{28 + (10 if i % 2 == 0 else 6)}" y2="{y}" stroke="{CYAN[3]}" stroke-width="2.5" stroke-linecap="round"/>\n'
                    for i, y in enumerate(range(18, 66, 7)))
          + '  </g>\n')
    # pencil (amber), upright
    s += ('  <g transform="rotate(4 64 60)">\n'
          f'    <path d="M58 70 V20 L64 6 L70 20 V70 Z" fill="none" stroke="{AMBER[2]}" stroke-width="7" opacity="0.45" filter="url(#soft)"/>\n'
          f'    <path d="M58 70 V20 L64 6 L70 20 V70 Z" fill="{DARK}" stroke="url(#gA)" stroke-width="3.5" stroke-linejoin="round"/>\n'
          f'    <path d="M58 20 H70" stroke="url(#gA)" stroke-width="3"/>\n'
          f'    <path d="M62 11 L64 6 L66 11 Z" fill="{AMBER[3]}"/>\n'
          f'    <line x1="64" y1="26" x2="64" y2="66" stroke="{AMBER[3]}" stroke-width="2.5" opacity="0.7"/>\n'
          '  </g>\n')
    # scissors (magenta), leaning right: two handle rings and blades going down into the cup
    s += ('  <g transform="rotate(18 92 60)">\n'
          f'    <path d="M86 70 L92 40 M98 70 L92 40" stroke="{MAGENTA[2]}" stroke-width="9" stroke-linecap="round" opacity="0.45" filter="url(#softer)"/>\n'
          f'    <path d="M86 70 L92 40 M98 70 L92 40" stroke="url(#gM)" stroke-width="4" stroke-linecap="round"/>\n'
          f'    <circle cx="84" cy="26" r="9" fill="none" stroke="{MAGENTA[2]}" stroke-width="8" opacity="0.45" filter="url(#softer)"/>\n'
          f'    <circle cx="100" cy="26" r="9" fill="none" stroke="{MAGENTA[2]}" stroke-width="8" opacity="0.45" filter="url(#softer)"/>\n'
          f'    <circle cx="84" cy="26" r="9" fill="{DARK}" stroke="url(#gM)" stroke-width="4"/>\n'
          f'    <circle cx="100" cy="26" r="9" fill="{DARK}" stroke="url(#gM)" stroke-width="4"/>\n'
          f'    <path d="M88 33 L92 40 L96 33" fill="none" stroke="url(#gM)" stroke-width="4" stroke-linejoin="round"/>\n'
          f'    <circle cx="92" cy="40" r="2.5" fill="{MAGENTA[3]}"/>\n'
          '  </g>\n')
    # the cup (teal glass), in front
    body = 'M24 62 H104 L98 110 a8 8 0 0 1 -8 7 H38 a8 8 0 0 1 -8 -7 Z'
    s += (f'  <path d="{body}" fill="none" stroke="{cup[2]}" stroke-width="7" opacity="0.45" filter="url(#soft)"/>\n'
          f'  <path d="{body}" fill="url(#body)" stroke="url(#rim)" stroke-width="4" stroke-linejoin="round"/>\n'
          f'  <path d="M20 62 H108" stroke="url(#rim)" stroke-width="5" stroke-linecap="round"/>\n'
          f'  <path d="M36 82 H92" stroke="{cup[3]}" stroke-width="3" stroke-linecap="round" opacity="0.55"/>\n'
          f'  <path d="M39 96 H89" stroke="{cup[3]}" stroke-width="3" stroke-linecap="round" opacity="0.3"/>\n')
    return s


SILVER = ("#eef2f8", "#9aa3b5", "#c9d1e0", "#ffffff")
GREEN = ("#8dffbf", "#1fbf6a", "#4dff9a", "#d6ffe6")
VIOLET = ("#c9a6ff", "#7c4dff", "#9b6bff", "#efe4ff")


def graphics(pal):
    s = '  <defs>\n' + grad("gA", AMBER) + grad("gC", CYAN) + grad("gM", MAGENTA) + grad("gG", GREEN) + '  </defs>\n'
    # palette: rounded blob with a thumb hole
    blob = ("M64 14 C96 14 118 34 118 60 C118 78 106 84 94 82 C84 80 78 84 80 94 "
            "C82 106 74 116 60 116 C32 116 10 92 10 64 C10 36 34 14 64 14 Z")
    s += (f'  <path d="{blob}" fill="none" stroke="{pal[2]}" stroke-width="7" opacity="0.45" filter="url(#soft)"/>\n'
          f'  <path d="{blob}" fill="url(#body)" stroke="url(#rim)" stroke-width="4" stroke-linejoin="round"/>\n'
          f'  <ellipse cx="44" cy="88" rx="9" ry="8" fill="#0d1017" stroke="url(#rim)" stroke-width="3"/>\n')
    # paint wells
    for (cx, cy, g, p) in ((40, 44, "gC", CYAN), (64, 32, "gM", MAGENTA), (90, 42, "gA", AMBER), (28, 66, "gG", GREEN)):
        s += (f'  <circle cx="{cx}" cy="{cy}" r="9" fill="{p[2]}" opacity="0.6" filter="url(#softer)"/>\n'
              f'  <circle cx="{cx}" cy="{cy}" r="8" fill="url(#{g})"/>\n'
              f'  <circle cx="{cx - 2.5}" cy="{cy - 2.5}" r="2.2" fill="#ffffff" opacity="0.55"/>\n')
    # brush across the palette: handle (violet) + ferrule + tip dipped in cyan
    s += ('  <g transform="translate(14 10) rotate(-40 76 82)">\n'
          f'    <rect x="70" y="58" width="12" height="62" rx="6" fill="none" stroke="{VIOLET[2]}" stroke-width="7" opacity="0.45" filter="url(#softer)"/>\n'
          f'    <rect x="70" y="58" width="12" height="62" rx="6" fill="#141821" stroke="{VIOLET[1]}" stroke-width="3.5"/>\n'
          f'    <line x1="76" y1="66" x2="76" y2="112" stroke="{VIOLET[3]}" stroke-width="2.5" stroke-linecap="round" opacity="0.6"/>\n'
          f'    <rect x="69" y="46" width="14" height="13" rx="2" fill="#141821" stroke="#c9d1e0" stroke-width="3"/>\n'
          f'    <path d="M69 46 C69 34 73 26 76 18 C79 26 83 34 83 46 Z" fill="{CYAN[2]}" opacity="0.6" filter="url(#softer)"/>\n'
          f'    <path d="M69 46 C69 34 73 26 76 18 C79 26 83 34 83 46 Z" fill="url(#gC)" stroke="#141821" stroke-width="2"/>\n'
          '  </g>\n')
    return s


def smooth(points, closed=True):
    """Catmull-Rom spline through points -> SVG path (cubic Beziers)."""
    pts = list(points)
    n = len(pts)
    d = f"M{pts[0][0]} {pts[0][1]} "
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        p0 = pts[(i - 1) % n] if closed or i > 0 else pts[i]
        p1, p2 = pts[i], pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if closed or i + 2 < n else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f"C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]} {p2[1]} "
    return d + ("Z" if closed else "")


NORTH_AMERICA = [(30, 38), (40, 30), (52, 25), (62, 24), (66, 30), (70, 35), (74, 30), (78, 27), (82, 35), (76, 40),
                 (72, 47), (70, 54), (66, 52), (61, 55), (59, 61), (62, 67), (57, 66),
                 (52, 59), (46, 52), (41, 46), (35, 44)]
GREENLAND = [(84, 20), (92, 19), (95, 25), (89, 31), (84, 27)]
SOUTH_AMERICA = [(62, 69), (70, 68), (78, 73), (86, 80), (84, 88), (76, 96), (70, 104),
                 (65, 112), (62, 104), (61, 92), (57, 80)]


def internet(pal):
    """Glossy 3D globe: shaded blue sphere, ice-blue Americas, specular shine."""
    s = ('  <defs>\n'
         '    <radialGradient id="sea" cx="0.42" cy="0.38" r="0.68">'
         '<stop offset="0" stop-color="#4fc3ff"/><stop offset="0.45" stop-color="#1a6fe0"/>'
         '<stop offset="0.85" stop-color="#0b2f86"/><stop offset="1" stop-color="#06184d"/></radialGradient>\n'
         '    <radialGradient id="landg" cx="0.4" cy="0.35" r="0.75">'
         '<stop offset="0" stop-color="#ffffff"/><stop offset="0.5" stop-color="#bfe6ff"/>'
         '<stop offset="1" stop-color="#6fb6f0"/></radialGradient>\n'
         '    <radialGradient id="shade" cx="0.38" cy="0.34" r="0.72">'
         '<stop offset="0.55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.55"/></radialGradient>\n'
         '    <linearGradient id="shine" x1="0" y1="0" x2="0" y2="1">'
         '<stop offset="0" stop-color="#fff" stop-opacity="0.75"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>\n'
         '    <clipPath id="globe"><circle cx="64" cy="64" r="50"/></clipPath>\n'
         '  </defs>\n')
    # outer glow + sea
    s += (f'  <circle cx="64" cy="64" r="52" fill="none" stroke="{pal[2]}" stroke-width="8" opacity="0.5" filter="url(#soft)"/>\n'
          '  <circle cx="64" cy="64" r="50" fill="url(#sea)"/>\n'
          '  <g clip-path="url(#globe)">\n')
    # faint grid
    g = 'stroke="#9fd8ff" stroke-width="1.4" fill="none" opacity="0.22"'
    s += (f'    <path d="M14 64 H114 M20 42 Q64 34 108 42 M20 86 Q64 94 108 86" {g}/>\n'
          f'    <ellipse cx="64" cy="64" rx="22" ry="50" {g}/>\n'
          f'    <ellipse cx="64" cy="64" rx="40" ry="50" {g}/>\n')
    for shape in (NORTH_AMERICA, GREENLAND, SOUTH_AMERICA):
        d = smooth(shape)
        s += (f'    <path d="{d}" fill="#9fdcff" opacity="0.55" filter="url(#softer)"/>\n'
              f'    <path d="{d}" fill="url(#landg)" stroke="#e6f6ff" stroke-width="1.2" stroke-linejoin="round"/>\n')
    # shading toward the edge, then shine and rim light
    s += ('    <circle cx="64" cy="64" r="50" fill="url(#shade)"/>\n'
          '  </g>\n'
          '  <ellipse cx="54" cy="36" rx="30" ry="17" fill="url(#shine)" transform="rotate(-20 54 36)"/>\n'
          f'  <path d="M108 76 A46 46 0 0 1 76 108" fill="none" stroke="{pal[3]}" stroke-width="3" stroke-linecap="round" opacity="0.4"/>\n'
          f'  <circle cx="64" cy="64" r="50" fill="none" stroke="url(#rim)" stroke-width="2.5" opacity="0.9"/>\n')
    return s


def office(pal):
    """Glass document with a folded corner, text lines and a small bar chart."""
    s = '  <defs>\n' + grad("gA", AMBER) + grad("gM", MAGENTA) + grad("gG", GREEN) + '  </defs>\n'
    page = "M30 10 H80 L102 32 V110 a8 8 0 0 1 -8 8 H30 a8 8 0 0 1 -8 -8 V18 a8 8 0 0 1 8 -8 Z"
    fold = "M80 10 V26 a6 6 0 0 0 6 6 H102"
    s += (f'  <path d="{page}" fill="none" stroke="{pal[2]}" stroke-width="7" opacity="0.45" filter="url(#soft)"/>\n'
          f'  <path d="{page}" fill="url(#body)" stroke="url(#rim)" stroke-width="4" stroke-linejoin="round"/>\n'
          f'  <path d="{fold} Z" fill="url(#lit)" fill-opacity="0.35"/>\n'
          f'  <path d="{fold}" fill="none" stroke="url(#rim)" stroke-width="3.5" stroke-linejoin="round"/>\n')
    # title and text lines
    s += f'  <path d="M34 30 H66" stroke="{pal[3]}" stroke-width="5" stroke-linecap="round"/>\n'
    for y, w in ((44, 54), (54, 50), (64, 56)):
        s += f'  <path d="M34 {y} H{34 + w}" stroke="{pal[3]}" stroke-width="3" stroke-linecap="round" opacity="0.55"/>\n'
    # bar chart
    s += f'  <path d="M34 106 H90" stroke="{pal[3]}" stroke-width="2.5" stroke-linecap="round" opacity="0.6"/>\n'
    for x, h, g, p in ((38, 14, "gM", MAGENTA), (54, 24, "gA", AMBER), (70, 32, "gG", GREEN)):
        s += (f'  <rect x="{x}" y="{102 - h}" width="11" height="{h}" rx="2.5" fill="{p[2]}" opacity="0.55" filter="url(#softer)"/>\n'
              f'  <rect x="{x}" y="{102 - h}" width="11" height="{h}" rx="2.5" fill="url(#{g})"/>\n')
    return s


def multimedia(pal):
    """Glass headphones (violet) around a glowing play button (amber)."""
    s = '  <defs>\n' + grad("gA", AMBER) + '  </defs>\n'
    band = "M22 74 V62 a42 42 0 0 1 84 0 V74"
    s += (f'  <path d="{band}" fill="none" stroke="{pal[2]}" stroke-width="12" opacity="0.4" filter="url(#soft)"/>\n'
          f'  <path d="{band}" fill="none" stroke="url(#rim)" stroke-width="7" stroke-linecap="round"/>\n'
          f'  <path d="M30 56 a34 34 0 0 1 20 -26" fill="none" stroke="{pal[3]}" stroke-width="2.5" stroke-linecap="round" opacity="0.6"/>\n')
    for x in (12, 92):
        cup = f"M{x + 6} 70 h12 a6 6 0 0 1 6 6 v26 a6 6 0 0 1 -6 6 h-12 a6 6 0 0 1 -6 -6 v-26 a6 6 0 0 1 6 -6 z"
        s += (f'  <path d="{cup}" fill="none" stroke="{pal[2]}" stroke-width="7" opacity="0.45" filter="url(#soft)"/>\n'
              f'  <path d="{cup}" fill="url(#body)" stroke="url(#rim)" stroke-width="4"/>\n'
              f'  <path d="M{x + 12} 78 V100" stroke="{pal[3]}" stroke-width="3" stroke-linecap="round" opacity="0.55"/>\n')
    # play button
    s += (f'  <circle cx="64" cy="84" r="20" fill="#141821" stroke="{AMBER[2]}" stroke-width="7" opacity="0.5" filter="url(#softer)"/>\n'
          f'  <circle cx="64" cy="84" r="20" fill="url(#body)" stroke="url(#gA)" stroke-width="4"/>\n'
          f'  <path d="M58 73 L76 84 L58 95 Z" fill="{AMBER[2]}" opacity="0.6" filter="url(#softer)"/>\n'
          f'  <path d="M58 73 L76 84 L58 95 Z" fill="url(#gA)" stroke="{AMBER[3]}" stroke-width="1.5" stroke-linejoin="round"/>\n')
    return s


STEEL = ("#b8d4f0", "#4a6c96", "#7aa0cc", "#e2eefa")


def system(pal):
    """Stack of three glass system units with glowing status lights."""
    s = ""
    lights = ((GREEN, AMBER), (CYAN, GREEN), (AMBER, CYAN))
    for i, y in enumerate((16, 50, 84)):
        unit = f"M20 {y + 6} a6 6 0 0 1 6 -6 h76 a6 6 0 0 1 6 6 v16 a6 6 0 0 1 -6 6 h-76 a6 6 0 0 1 -6 -6 z"
        s += (f'  <path d="{unit}" fill="none" stroke="{pal[2]}" stroke-width="7" opacity="0.4" filter="url(#soft)"/>\n'
              f'  <path d="{unit}" fill="url(#body)" stroke="url(#rim)" stroke-width="4"/>\n')
        cy = y + 14
        # vents
        for x in (34, 42, 50, 58):
            s += f'  <path d="M{x} {cy - 5} V{cy + 5}" stroke="{pal[3]}" stroke-width="2.5" stroke-linecap="round" opacity="0.45"/>\n'
        # status lights
        for x, lp in zip((84, 96), lights[i]):
            s += (f'  <circle cx="{x}" cy="{cy}" r="5" fill="{lp[2]}" opacity="0.7" filter="url(#softer)"/>\n'
                  f'  <circle cx="{x}" cy="{cy}" r="3.6" fill="{lp[0]}"/>\n')
    return s


def preferences():
    """Three glass toggle switches: on (cyan), off, on (magenta)."""
    s = ""
    h, r = 26, 13
    rows = ((20, CYAN, True), (51, None, False), (82, MAGENTA, True))
    for y, pal, on in rows:
        cy = y + r
        pill = f"M32 {y} h64 a{r} {r} 0 0 1 0 {h} h-64 a{r} {r} 0 0 1 0 -{h} z"
        if on:
            s += (f'  <path d="{pill}" fill="none" stroke="{pal[2]}" stroke-width="7" opacity="0.5" filter="url(#soft)"/>\n'
                  f'  <path d="{pill}" fill="{pal[1]}" fill-opacity="0.35" stroke="{pal[2]}" stroke-width="3.5"/>\n'
                  f'  <circle cx="96" cy="{cy}" r="9" fill="{pal[2]}" opacity="0.6" filter="url(#softer)"/>\n'
                  f'  <circle cx="96" cy="{cy}" r="8.5" fill="{pal[3]}" stroke="{pal[2]}" stroke-width="2"/>\n'
                  f'  <path d="M40 {cy} H54" stroke="{pal[3]}" stroke-width="3" stroke-linecap="round" opacity="0.7"/>\n')
        else:
            s += (f'  <path d="{pill}" fill="#141821" stroke="#59627a" stroke-width="3.5"/>\n'
                  f'  <circle cx="32" cy="{cy}" r="8.5" fill="#2a3040" stroke="#7a849b" stroke-width="2"/>\n'
                  f'  <circle cx="86" cy="{cy}" r="4.5" fill="none" stroke="#59627a" stroke-width="2.5"/>\n')
    return s


def build():
    return {
        "applications-accessories": svg(defs(TEAL) + accessories(TEAL)),
        "applications-graphics": svg(defs(TEAL) + graphics(TEAL)),
        "applications-internet": svg(defs(CYAN) + internet(CYAN)),
        "applications-office": svg(defs(SILVER) + office(SILVER)),
        "applications-multimedia": svg(defs(VIOLET) + multimedia(VIOLET)),
        "applications-system": svg(defs(STEEL) + system(STEEL)),
        "preferences-system": svg(defs(CYAN) + preferences()),
    }


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    icons = build()
    for name, data in icons.items():
        with open(os.path.join(out, name + ".svg"), "w") as fh:
            fh.write(data)
    print(f"wrote {len(icons)} icons to {out}")


if __name__ == "__main__":
    main()
