#!/usr/bin/env python3
"""Cairo-Dock "multiple windows" (class) indicator in the standard Kenny Glow badge style:
a glass badge with two overlapping windows in it.

Usage: gen_dock_class_badge.py OUT.svg [denim]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kenny_badge as kb  # noqa: E402

CX, CY = 100, 100      # kenny_badge design coordinates (radius 23 orb)


def window(x, y, w, h):
    """One window frame: dark glass pane, white frame, thicker title bar."""
    frame = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2"/>'
    bar = f'<path d="M{x} {y + 4.2} H{x + w}"/>'
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="#141a26"/>'
            f'<g fill="none" stroke="#05070b" stroke-width="5.6" stroke-linejoin="round">{frame}</g>'
            f'<g fill="none" stroke="#ffffff" stroke-width="2.6" stroke-linejoin="round">{frame}{bar}</g>'
            f'<rect x="{x}" y="{y}" width="{w}" height="4.2" rx="1.5" fill="#ffffff"/>')


def glyph():
    return window(CX - 13, CY - 12, 17, 14) + window(CX - 4, CY - 3, 17, 14)


def build():
    d, b = kb.badge("text", kb.OK, "")
    b = b[: b.rindex("</g>")] + glyph() + "</g>"
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="59 59 76 76">\n'
            '<!-- Kenny Glow badge for grouped windows: two overlapping windows -->\n'
            f"<defs>{d}</defs>{b}</svg>\n")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    with open(sys.argv[1], "w") as fh:
        fh.write(build())
