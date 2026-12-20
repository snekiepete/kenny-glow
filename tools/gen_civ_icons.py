#!/usr/bin/env python3
"""Kenny Glow icons for Sid Meier's Civilization V, VI and VII (Steam apps 8930, 289070, 1295660): an
original design, not the games' logos. A glossy blue glass globe in the style of the Kenny Glow Firefox globe, a silver laurel
wreath around it, and a tall carved-stone Roman numeral (V, VI, VII) over the globe.
Named like Steam's own icons (steam_icon_<appid>), so the theme replaces them in the menu.
Usage: gen_civ_icons.py OUTDIR"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

NORTH_AMERICA = [(30, 38), (40, 30), (52, 25), (62, 24), (66, 30), (70, 35), (74, 30), (78, 27), (82, 35), (76, 40),
                 (72, 47), (70, 54), (66, 52), (61, 55), (59, 61), (62, 67), (57, 66),
                 (52, 59), (46, 52), (41, 46), (35, 44)]
GREENLAND = [(84, 20), (92, 19), (95, 25), (89, 31), (84, 27)]
SOUTH_AMERICA = [(62, 69), (70, 68), (78, 73), (86, 80), (84, 88), (76, 96), (70, 104), (66, 98), (66, 88), (62, 80)]

GX, GY, GR = 64, 58, 33          # the globe


def smooth(points):
    pts = list(points); n = len(pts)
    d = f"M{pts[0][0]} {pts[0][1]} "
    for i in range(n):
        p0, p1, p2, p3 = pts[(i - 1) % n], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f"C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]} {p2[1]} "
    return d + "Z"


METALS = {
    "silver": ("#ffffff", "#dfe7f2", "#9aa8bd", "#5b6a82", "#4da6ff"),   # light..dark, glow
    "gold": ("#fff6d0", "#ffd977", "#d9a032", "#8a5a12", "#ffc94d"),
}


def defs(metal):
    l0, l1, l2, l3, glow = METALS[metal]
    return f'''  <defs>
    <linearGradient id="metal" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{l0}"/><stop offset="0.3" stop-color="{l1}"/>
      <stop offset="0.55" stop-color="{l2}"/><stop offset="0.7" stop-color="{l1}"/><stop offset="1" stop-color="{l3}"/>
    </linearGradient>
    <linearGradient id="metalv" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{l0}"/><stop offset="0.45" stop-color="{l1}"/>
      <stop offset="0.5" stop-color="{l2}"/><stop offset="1" stop-color="{l3}"/>
    </linearGradient>
    <radialGradient id="ocean" cx="0.36" cy="0.3" r="0.85">
      <stop offset="0" stop-color="#7fd4ff"/><stop offset="0.35" stop-color="#1e88f0"/>
      <stop offset="0.75" stop-color="#0b46b8"/><stop offset="1" stop-color="#06205e"/>
    </radialGradient>
    <linearGradient id="land" x1="0" y1="0" x2="0.4" y2="1">
      <stop offset="0" stop-color="#e6fbff"/><stop offset="0.4" stop-color="#8fe3ff"/><stop offset="1" stop-color="#3aa6e8"/>
    </linearGradient>
    <linearGradient id="shine" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#ffffff" stop-opacity="0.75"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <filter id="soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="4"/></filter>
    <filter id="softer" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.2"/></filter>
    <filter id="drop" x="-30%" y="-30%" width="160%" height="170%"><feGaussianBlur stdDeviation="2.5"/></filter>
    <linearGradient id="stone" x1="0" y1="0" x2="0.5" y2="1">
      <stop offset="0" stop-color="#ece7dc"/><stop offset="0.45" stop-color="#c9c2b3"/>
      <stop offset="1" stop-color="#8d8677"/>
    </linearGradient>
    <filter id="grain" x="0" y="0" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="3" seed="7" result="noise"/>
      <feColorMatrix in="noise" type="saturate" values="0" result="grey"/>
      <feBlend in="SourceGraphic" in2="grey" mode="multiply" result="speckled"/>
      <feComponentTransfer in="speckled" result="lift"><feFuncR type="linear" slope="1.35"/><feFuncG type="linear" slope="1.35"/><feFuncB type="linear" slope="1.35"/></feComponentTransfer>
      <feComposite in="lift" in2="SourceGraphic" operator="in"/>
    </filter>
    <clipPath id="globe"><circle cx="{GX}" cy="{GY}" r="{GR}"/></clipPath>
  </defs>
'''


def leaf(x, y, ang, L, W):
    """An almond leaf from (x, y) pointing along ang (degrees)."""
    a = math.radians(ang)
    tx, ty = x + L * math.cos(a), y + L * math.sin(a)
    nx, ny = -math.sin(a) * W, math.cos(a) * W
    mx, my = x + L * 0.5 * math.cos(a), y + L * 0.5 * math.sin(a)
    return (f"M{x:.1f} {y:.1f} Q{mx + nx:.1f} {my + ny:.1f} {tx:.1f} {ty:.1f} "
            f"Q{mx - nx:.1f} {my - ny:.1f} {x:.1f} {y:.1f} Z")


def branch(side):
    """One side of the wreath: a stem curving up from the bottom, leaves in pairs (outside and
    inside), getting smaller towards the tip. side = -1 left, +1 right."""
    cx, cy, R = 64, 60, 47
    leaves, stem = [], []
    a0, a1 = 100, 238            # degrees round the circle (90 = bottom), for the left side
    N = 8
    for i in range(N + 1):
        t = i / N
        deg = a0 + (a1 - a0) * t
        if side > 0:
            deg = 180 - deg
        r = math.radians(deg)
        x, y = cx + R * math.cos(r), cy + R * math.sin(r)
        stem.append((x, y))
        if i == 0:
            continue
        # direction of growth (towards the tip) along the circle
        tang = deg + (90 if side < 0 else -90)
        size = 1.0 - 0.42 * t
        L, W = 17 * size, 5.6 * size
        out = tang + (38 if side < 0 else -38)     # leaning outwards
        inn = tang - (38 if side < 0 else -38)     # leaning inwards
        leaves.append(leaf(x, y, out, L, W))
        if i < N:
            leaves.append(leaf(x, y, inn, L * 0.92, W * 0.92))
        else:
            leaves.append(leaf(x, y, tang, L * 1.1, W))   # the tip
    sd = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in stem)
    return sd, leaves


def wreath(metal):
    glow = METALS[metal][4]
    s = ""
    for side in (-1, 1):
        sd, leaves = branch(side)
        allp = " ".join(leaves)
        s += f'  <path d="{allp}" fill="{glow}" opacity="0.45" filter="url(#soft)"/>\n'
        s += f'  <path d="{allp}" fill="#000000" opacity="0.4" filter="url(#drop)" transform="translate(0 2)"/>\n'
        s += f'  <path d="{sd}" fill="none" stroke="url(#metal)" stroke-width="2.6" stroke-linecap="round"/>\n'
        for lp in leaves:
            s += f'  <path d="{lp}" fill="url(#metal)" stroke="#1b2333" stroke-width="0.9" stroke-opacity="0.8"/>\n'
        s += f'  <path d="{allp}" fill="none" stroke="#ffffff" stroke-width="0.5" opacity="0.5"/>\n'
    return s


def globe():
    k = GR / 50.0
    tr = f"translate({GX - 64 * k:.2f} {GY - 64 * k:.2f}) scale({k:.4f})"
    s = (f'  <circle cx="{GX}" cy="{GY}" r="{GR + 5}" fill="#3fa9ff" opacity="0.55" filter="url(#soft)"/>\n'
         f'  <circle cx="{GX}" cy="{GY + 3}" r="{GR}" fill="#000000" opacity="0.45" filter="url(#drop)"/>\n'
         f'  <circle cx="{GX}" cy="{GY}" r="{GR}" fill="url(#ocean)"/>\n'
         f'  <g clip-path="url(#globe)"><g transform="{tr}">\n')
    for rx in (22, 40):
        s += f'    <ellipse cx="64" cy="64" rx="{rx}" ry="50" fill="none" stroke="#9fe6ff" stroke-width="1.2" opacity="0.35"/>\n'
    for d in ("M14 64 H114", "M19 42 Q64 33 109 42", "M19 86 Q64 95 109 86"):
        s += f'    <path d="{d}" fill="none" stroke="#9fe6ff" stroke-width="1.2" opacity="0.35"/>\n'
    for shape in (NORTH_AMERICA, GREENLAND, SOUTH_AMERICA):
        d = smooth(shape)
        s += (f'    <path d="{d}" fill="#bff1ff" opacity="0.5" filter="url(#softer)"/>\n'
              f'    <path d="{d}" fill="url(#land)" stroke="#ffffff" stroke-width="1.2" stroke-opacity="0.8" stroke-linejoin="round"/>\n')
    s += '  </g></g>\n'
    # rim light and shine, like the Firefox globe
    s += (f'  <circle cx="{GX}" cy="{GY}" r="{GR - 0.8}" fill="none" stroke="#bfefff" stroke-width="1.8" opacity="0.85"/>\n'
          f'  <circle cx="{GX}" cy="{GY}" r="{GR + 0.8}" fill="none" stroke="#06205e" stroke-width="1.2" opacity="0.7"/>\n'
          f'  <ellipse cx="{GX - 9}" cy="{GY - 17}" rx="19" ry="10" fill="url(#shine)" transform="rotate(-24 {GX - 9} {GY - 17})"/>\n')
    return s


def numeral(text="VI"):
    """A Roman numeral (V, I letters) tall and slim like carved capitals (thick left stroke of the V,
    thin right one, flat serifs), drawn as shapes in carved stone, placed large over the globe.
    Longer numerals are drawn a little shorter so they still fit."""
    h = {1: 56, 2: 56, 3: 50}.get(len(text), 46)
    t = h * 0.12                 # main stroke
    tt = t * 0.5                 # thin stroke
    vw = h * 0.62                # width of a V
    gap = h * 0.1
    ser, sh = t * 0.85, t * 0.32  # serif overhang and height
    widths = [vw if c == "V" else t for c in text]
    total = sum(widths) + gap * (len(text) - 1)
    x = 64 - total / 2
    bot = GY + h / 2 + 2
    top = bot - h
    parts = []
    for c, wd in zip(text, widths):
        if c == "V":
            x0 = x
            apex_l, apex_r = x0 + vw / 2 - t * 0.3, x0 + vw / 2 + t * 0.3
            parts.append(
                f"M{x0 - ser:.1f} {top:.1f} H{x0 + t + ser:.1f} V{top + sh:.1f} H{x0 + t:.1f} "
                f"L{x0 + vw / 2 + t * 0.15:.1f} {bot - h * 0.2:.1f} "
                f"L{x0 + vw - tt:.1f} {top + sh:.1f} H{x0 + vw - tt - ser * 0.8:.1f} V{top:.1f} H{x0 + vw + ser * 0.8:.1f} "
                f"V{top + sh:.1f} H{x0 + vw:.1f} L{apex_r:.1f} {bot:.1f} H{apex_l:.1f} "
                f"L{x0:.1f} {top + sh:.1f} H{x0 - ser:.1f} Z")
        else:
            ix = x
            parts.append(
                f"M{ix - ser:.1f} {top:.1f} H{ix + t + ser:.1f} V{top + sh:.1f} H{ix + t:.1f} V{bot - sh:.1f} "
                f"H{ix + t + ser:.1f} V{bot:.1f} H{ix - ser:.1f} V{bot - sh:.1f} H{ix:.1f} V{top + sh:.1f} H{ix - ser:.1f} Z")
        x += wd + gap
    d = " ".join(parts)
    return (f'  <path d="{d}" fill="#7fc8ff" opacity="0.5" filter="url(#soft)"/>\n'
            f'  <path d="{d}" fill="#000000" opacity="0.6" filter="url(#drop)" transform="translate(1 3)"/>\n'
            f'  <path d="{d}" fill="none" stroke="#141820" stroke-width="2.6" stroke-linejoin="round"/>\n'
            f'  <path d="{d}" fill="url(#stone)" filter="url(#grain)"/>\n'
            # chiselled edges: light on the upper left, shade on the lower right
            f'  <path d="{d}" fill="none" stroke="#ffffff" stroke-width="0.9" stroke-opacity="0.55" transform="translate(-0.5 -0.5)" stroke-linejoin="round"/>\n'
            f'  <path d="{d}" fill="none" stroke="#3a3630" stroke-width="0.9" stroke-opacity="0.6" transform="translate(0.5 0.6)" stroke-linejoin="round"/>\n')


# Steam app id -> numeral (Civilization V, VI, VII)
GAMES = {"8930": "V", "289070": "VI"}   # Civ VII: Jeff's own art (art/civ7-art.png, gen_art_icon.py)


def build(text="VI", metal="silver"):
    body = defs(metal) + wreath(metal) + globe() + numeral(text)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128">\n{body}</svg>\n'


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for appid, text in GAMES.items():
        p = os.path.join(out, f"steam_icon_{appid}.svg")
        # drawn in its own colours: kept as is in every variant (Denim too)
        open(p, "w").write(build(text).replace("</svg>", "<!-- kenny-variant: keep -->\n</svg>"))
        print("wrote", p)
