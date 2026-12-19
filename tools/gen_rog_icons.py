#!/usr/bin/env python3
"""Kenny Glow icons for ROG Control Center (an original design, not ASUS's ROG logo).

  rog-control-center  - app icon: a glass graphics card on a glass tile with a performance gauge

With --tray it also writes card versions of the tray icons, whose colour follows the RTX GPU's
power state (cyan card + moon asleep, red card active, grey card + slash off). By default the
tray uses gen_rog_eye_icons.py instead (the app's ROG eye with Kenny Glow badges, built locally).
Usage: gen_rog_icons.py [--tray] OUTDIR
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_nm_icons import defs, tile, glass, svg, CYAN, GRAY  # noqa: E402

RED = ("#ff8a95", "#e02a3d", "#ff4d5e", "#ffe0e3")

CARD = "M18 34 a8 8 0 0 1 8 -8 h80 a8 8 0 0 1 8 8 v44 a8 8 0 0 1 -8 8 h-80 a8 8 0 0 1 -8 -8 z"


def card(pal, fan_lit=True):
    hl = pal[3]
    s = glass(CARD, pal)
    # PCIe connector fingers along the bottom edge
    s += "".join(f'  <rect x="{x}" y="88" width="5" height="9" rx="1" fill="#ffcf5a" stroke="#7a5a10" stroke-width="0.8"/>\n'
                 for x in range(40, 98, 8))
    # fan: glowing ring, hub and blades
    if fan_lit:
        s += f'  <circle cx="50" cy="56" r="19" fill="none" stroke="{pal[2]}" stroke-width="8" opacity="0.55" filter="url(#softer)"/>\n'
    s += f'  <circle cx="50" cy="56" r="19" fill="#0c0f16" stroke="url(#lit)" stroke-width="4"/>\n'
    for a in range(0, 360, 60):
        s += (f'  <path d="M50 56 q9 -4 13 -14" fill="none" stroke="{hl if fan_lit else pal[1]}" stroke-width="3.2" '
              f'stroke-linecap="round" opacity="{0.95 if fan_lit else 0.6}" transform="rotate({a} 50 56)"/>\n')
    s += f'  <circle cx="50" cy="56" r="4.5" fill="url(#lit)"/>\n'
    # heat-sink fins on the right
    for y in range(40, 74, 7):
        s += f'  <rect x="78" y="{y}" width="24" height="3.4" rx="1.7" fill="url(#lit)" opacity="0.9"/>\n'
    return s


def moon(pal):
    d = "M104 92 a17 17 0 1 1 -14 -27 a13 13 0 0 0 14 27 z"
    return (f'  <path d="{d}" fill="{pal[2]}" opacity="0.6" filter="url(#softer)"/>\n'
            f'  <path d="{d}" fill="url(#lit)" stroke="#05070b" stroke-width="2"/>\n')


def slash():
    return ('  <line x1="22" y1="102" x2="106" y2="20" stroke="#05070b" stroke-width="11" stroke-linecap="round"/>\n'
            '  <line x1="22" y1="102" x2="106" y2="20" stroke="#ff4d5e" stroke-width="6" stroke-linecap="round"/>\n')


def gauge(pal):
    # small performance gauge badge in the lower right of the app icon
    return (f'  <circle cx="98" cy="96" r="19" fill="#0c0f16" stroke="#05070b" stroke-width="3"/>\n'
            f'  <path d="M84 102 a15 15 0 1 1 28 0" fill="none" stroke="{pal[2]}" stroke-width="7" opacity="0.6" filter="url(#softer)"/>\n'
            f'  <path d="M84 102 a15 15 0 1 1 28 0" fill="none" stroke="url(#lit)" stroke-width="4" stroke-linecap="round"/>\n'
            f'  <line x1="98" y1="98" x2="107" y2="86" stroke="#ffffff" stroke-width="3" stroke-linecap="round"/>\n'
            f'  <circle cx="98" cy="98" r="3" fill="#ffffff"/>\n')


def build(tray=False, app=False):
    icons = {"rog-control-center": svg(defs(CYAN) + tile(CYAN) + card(CYAN) + gauge(CYAN))} if app else {}
    if tray:
        icons.update({
            "rog-control-center-gpu-sleeping": svg(defs(CYAN) + card(CYAN, fan_lit=False) + moon(CYAN)),
            "rog-control-center-gpu-active": svg(defs(RED) + card(RED)),
            "rog-control-center-gpu-off": svg(defs(GRAY, glow=False) + card(GRAY, fan_lit=False) + slash()),
        })
    return icons


def main():
    args = [a for a in sys.argv[1:] if a != "--tray"]
    out = args[0] if args else "."
    os.makedirs(out, exist_ok=True)
    icons = build("--tray" in sys.argv, "--app" in sys.argv)
    for name, data in icons.items():
        with open(os.path.join(out, name + ".svg"), "w") as fh:
            fh.write(data)
    print(f"wrote {len(icons)} icons to {out}")


if __name__ == "__main__":
    main()
