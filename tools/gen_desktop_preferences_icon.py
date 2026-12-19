#!/usr/bin/env python3
"""Kenny Glow icon for Desktop Preferences: a glass monitor whose screen shows three glowing
sliders (cyan, magenta, amber), on a stand. Name: desktop-preferences.
Usage: gen_desktop_preferences_icon.py OUTDIR
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_nm_icons import defs, glass, svg, CYAN, AMBER  # noqa: E402

MAGENTA = ("#ff8ad8", "#c03cff", "#f05cff", "#ffe0f7")
SCREEN = "M14 26 a9 9 0 0 1 9 -9 h82 a9 9 0 0 1 9 9 v56 a9 9 0 0 1 -9 9 h-82 a9 9 0 0 1 -9 -9 z"
STAND = "M54 91 h20 l5 15 h-30 z"
FOOT = "M36 106 a4 4 0 0 1 4 -4 h48 a4 4 0 0 1 4 4 v4 a4 4 0 0 1 -4 4 h-48 a4 4 0 0 1 -4 -4 z"


def slider(y, x_knob, pal):
    x0, x1 = 30, 98
    return (f'  <line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="#0c0f16" stroke-width="8" stroke-linecap="round"/>\n'
            f'  <line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="#2a3142" stroke-width="5" stroke-linecap="round"/>\n'
            f'  <line x1="{x0}" y1="{y}" x2="{x_knob}" y2="{y}" stroke="{pal[2]}" stroke-width="8" stroke-linecap="round" opacity="0.55" filter="url(#softer)"/>\n'
            f'  <line x1="{x0}" y1="{y}" x2="{x_knob}" y2="{y}" stroke="{pal[2]}" stroke-width="5" stroke-linecap="round"/>\n'
            f'  <circle cx="{x_knob}" cy="{y}" r="9" fill="{pal[2]}" opacity="0.6" filter="url(#softer)"/>\n'
            f'  <circle cx="{x_knob}" cy="{y}" r="7.5" fill="{pal[3]}" stroke="{pal[1]}" stroke-width="2"/>\n'
            f'  <ellipse cx="{x_knob - 2}" cy="{y - 3}" rx="3.2" ry="2" fill="#ffffff" opacity="0.8"/>\n')


def icon():
    pal = CYAN
    s = defs(pal)
    s += glass(STAND, pal, rim=3) + glass(FOOT, pal, rim=3)
    s += glass(SCREEN, pal)
    s += '  <rect x="22" y="25" width="84" height="58" rx="5" fill="#0a0d14" opacity="0.75"/>\n'
    s += slider(38, 80, CYAN) + slider(54, 50, MAGENTA) + slider(70, 68, AMBER)
    return svg(s)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "desktop-preferences.svg"), "w") as fh:
        fh.write(icon())
    print(f"wrote desktop-preferences.svg to {out}")


if __name__ == "__main__":
    main()
