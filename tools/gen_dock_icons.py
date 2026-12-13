#!/usr/bin/env python3
"""Generate dock/launcher icons in the Kenny Glow style.

  start-here  - main menu (Cairo-Dock's Applications Menu applet uses it)

Usage: gen_dock_icons.py OUTDIR
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_nm_icons import defs, tile, svg, CYAN, PLATE  # noqa: E402


def app_grid(pal):
    s = ""
    size, gap = 20, 7
    start = 64 - (3 * size + 2 * gap) / 2
    for row in range(3):
        for col in range(3):
            x = start + col * (size + gap)
            y = start + row * (size + gap)
            center = (row == 1 and col == 1)
            if center:
                s += (f'  <rect x="{x - 3:.1f}" y="{y - 3:.1f}" width="{size + 6}" height="{size + 6}" rx="8" '
                      f'fill="{pal[2]}" opacity="0.7" filter="url(#softer)"/>\n'
                      f'  <rect x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" rx="6" fill="{pal[3]}"/>\n')
            else:
                s += (f'  <rect x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" rx="6" '
                      f'fill="{PLATE}" stroke="url(#lit)" stroke-width="3.5"/>\n')
    return s


def build():
    return {"start-here": svg(defs(CYAN) + tile(CYAN) + app_grid(CYAN))}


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
