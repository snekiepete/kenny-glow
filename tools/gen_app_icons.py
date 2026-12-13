#!/usr/bin/env python3
"""Generate application icons in the Kenny Glow style.

  roxterm  - terminal (green glow)

Usage: gen_app_icons.py OUTDIR
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_nm_icons import defs, tile, svg, PLATE  # noqa: E402

GREEN = ("#8dffbf", "#1fbf6a", "#4dff9a", "#d6ffe6")


def terminal(pal):
    hl = pal[3]
    # title bar: a thin divider and three window dots
    bar = (f'  <line x1="22" y1="36" x2="106" y2="36" stroke="#3a4252" stroke-width="2"/>\n'
           + "".join(f'  <circle cx="{x}" cy="26" r="3.5" fill="#4a5366"/>\n' for x in (28, 39, 50)))
    prompt = 'd="M36 54 L54 68 L36 82"'
    cursor = 'd="M62 84 H88"'
    glow = (f'  <path {prompt} fill="none" stroke="{pal[2]}" stroke-width="11" stroke-linecap="round" stroke-linejoin="round" opacity="0.6" filter="url(#softer)"/>\n'
            f'  <path {cursor} fill="none" stroke="{pal[2]}" stroke-width="11" stroke-linecap="round" opacity="0.6" filter="url(#softer)"/>\n')
    lit = (f'  <path {prompt} fill="none" stroke="url(#lit)" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>\n'
           f'  <path {cursor} fill="none" stroke="{hl}" stroke-width="8" stroke-linecap="round"/>\n')
    return bar + glow + lit


def build():
    return {"roxterm": svg(defs(GREEN) + tile(GREEN) + terminal(GREEN))}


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
