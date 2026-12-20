#!/usr/bin/env python3
"""Kenny Glow icons for games (original designs, no game-company logos).

  applications-games   Games menu category: green glass game controller, lit D-pad and buttons.
                       Drawn in its own green, so it stays green in every variant (Denim too).
(The Steam launcher icon will come from Jeff's own artwork, like Firefox and Thunderbird.)

Usage: gen_games_icons.py CATEGORY_DIR APPS_DIR
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_nm_icons import defs, svg, glass, CYAN, AMBER  # noqa: E402

GREEN = ("#8dffbf", "#1fbf6a", "#4dff9a", "#d6ffe6")

PAD = ("M38 44 C30 44 24 50 22 60 L15 88 C13 98 19 104 27 104 C33 104 37 100 41 94 L46 87 "
       "H82 L87 94 C91 100 95 104 101 104 C109 104 115 98 113 88 L106 60 C104 50 98 44 90 44 Z")


def lit(d, g, hl, w=1.4):
    return (f'  <path d="{d}" fill="{g}" opacity="0.55" filter="url(#softer)"/>\n'
            f'  <path d="{d}" fill="url(#lit)" stroke="{hl}" stroke-width="{w}" stroke-linejoin="round"/>\n')


def controls(pal, dx=0, dy=0, k=1.0):
    """D-pad and four buttons, laid out for the PAD shape (optionally moved / scaled)."""
    a, b, g, hl = pal
    t = lambda x, y: (dx + x * k, dy + y * k)  # noqa: E731
    cx, cy, arm, w = 44, 66, 11, 4.5
    pts = [(-w, -arm), (w, -arm), (w, -w), (arm, -w), (arm, w), (w, w), (w, arm), (-w, arm), (-w, w),
           (-arm, w), (-arm, -w), (-w, -w)]
    dpad = "M" + " L".join("%.1f %.1f" % t(cx + x, cy + y) for x, y in pts) + " Z"
    s = lit(dpad, g, hl, 1.2)
    bx, by, r = 84, 66, 5.2
    for ox, oy, col in ((0, -9, "#ffe066"), (9, 0, "#ff6b6b"), (0, 9, "#6bff9e"), (-9, 0, "#6bb8ff")):
        x, y = t(bx + ox, by + oy)
        s += (f'  <circle cx="{x:.1f}" cy="{y:.1f}" r="{r * k + 2.5:.1f}" fill="{col}" opacity="0.5" filter="url(#softer)"/>\n'
              f'  <circle cx="{x:.1f}" cy="{y:.1f}" r="{r * k:.1f}" fill="{col}" stroke="#ffffff" stroke-width="1" stroke-opacity="0.7"/>\n'
              f'  <circle cx="{x - 1.4 * k:.1f}" cy="{y - 1.6 * k:.1f}" r="{r * k * 0.4:.1f}" fill="#ffffff" opacity="0.65"/>\n')
    return s


def games_category(pal):
    return glass(PAD, pal) + controls(pal)


def steam_launcher(pal):
    a, b, g, hl = pal
    orb = "M14 64 A50 50 0 1 1 114 64 A50 50 0 1 1 14 64 Z"
    s = glass(orb, pal)
    # a smaller glowing controller inside the orb
    k, dx, dy = 0.62, 24.3, 21.5
    pad = PAD
    s += (f'  <g transform="translate({dx} {dy}) scale({k})">\n'
          f'    <path d="{pad}" fill="{g}" opacity="0.5" filter="url(#softer)"/>\n'
          f'    <path d="{pad}" fill="url(#lit)" fill-opacity="0.85" stroke="{hl}" stroke-width="2.4" stroke-linejoin="round"/>\n'
          f'  </g>\n')
    s += controls(("#0b1830", "#0b1830", "#0b1830", "#0b1830"), dx, dy, k).replace('fill="url(#lit)"', 'fill="#0b2346"')
    return s


def build():
    # "kenny-variant: keep" tells make_variant.py to leave this icon as is in Denim and other variants
    keep = lambda d: d.replace("</svg>", "<!-- kenny-variant: keep -->\n</svg>")  # noqa: E731
    return {"categories": {"applications-games": keep(svg(defs(GREEN) + games_category(GREEN)))},
            "apps": {}}


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    outs = {"categories": sys.argv[1], "apps": sys.argv[2]}
    for kind, icons in build().items():
        os.makedirs(outs[kind], exist_ok=True)
        for name, data in icons.items():
            p = os.path.join(outs[kind], name + ".svg")
            with open(p, "w") as fh:
                fh.write(data)
            print("wrote", p)


if __name__ == "__main__":
    main()
