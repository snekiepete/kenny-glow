#!/usr/bin/env python3
"""Kenny Glow icon for GNOME Online Accounts (gnome-online-accounts-gtk):
a cyan glass cloud holding a glowing account figure.

Usage: gen_goa_icon.py OUTDIR
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_nm_icons import defs, svg, glass, CYAN, PLATE  # noqa: E402

CLOUD = ("M34 100 A22 22 0 0 1 28 57 A30 30 0 0 1 84 44 A24 24 0 0 1 106 64 "
         "A18 18 0 0 1 100 100 Z")


def online_accounts(pal):
    a, b, g, hl = pal
    s = glass(CLOUD, pal)
    # the account figure
    head = '<circle cx="66" cy="66" r="10.5"'
    body = '<path d="M46 94 C46 81 55 76 66 76 C77 76 86 81 86 94 Z"'
    s += (f'  {head} fill="{g}" opacity="0.55" filter="url(#softer)"/>\n'
          f'  {body} fill="{g}" opacity="0.55" filter="url(#softer)"/>\n'
          f'  {head} fill="url(#lit)" stroke="{hl}" stroke-width="1.5"/>\n'
          f'  {body} fill="url(#lit)" stroke="{hl}" stroke-width="1.5" stroke-linejoin="round"/>\n')
    return s


def build():
    return {"gnome-online-accounts-gtk": svg(defs(CYAN) + online_accounts(CYAN))}


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    for name, data in build().items():
        with open(os.path.join(out, name + ".svg"), "w") as fh:
            fh.write(data)
        print("wrote", os.path.join(out, name + ".svg"))


if __name__ == "__main__":
    main()
