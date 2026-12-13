#!/usr/bin/env python3
"""Generate menu category icons (GMenu / any XDG menu) in the borderless Kenny Glow style.

  applications-accessories   glass desk cup holding a pencil (amber), ruler (cyan)
                             and scissors (magenta)

Usage: gen_category_icons.py OUTDIR
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_nm_icons import defs, svg, CYAN, AMBER, DARK  # noqa: E402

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


def build():
    return {
        "applications-accessories": svg(defs(TEAL) + accessories(TEAL)),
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
