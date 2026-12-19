#!/usr/bin/env python3
"""Kenny Glow icons for accounts and sign-ins.

  gnome-online-accounts-gtk           Online Accounts: cyan glass cloud with a glowing account figure
  org.gnome.seahorse.Application,     Passwords and Keys (Seahorse): amber glass key
  seahorse

Usage: gen_account_icons.py OUTDIR
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_nm_icons import defs, svg, glass, CYAN, AMBER, PLATE  # noqa: E402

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


def key(pal):
    """A glass key, bow at the upper left and teeth at the lower right."""
    a, b, g, hl = pal
    blade = "M48 57 H112 V84 H103 V71 H98 V81 H89 V71 H48 Z"
    bow = "M14 64 A24 24 0 1 1 62 64 A24 24 0 1 1 14 64 Z"
    s = '  <g transform="translate(-3 -6) rotate(40 64 64) translate(2 0)">\n'
    s += glass(blade, pal, rim=3.5) + glass(bow, pal)
    # the bow's hole, and a glowing ring around it
    s += (f'  <circle cx="30" cy="64" r="8.5" fill="{PLATE}" stroke="#05070b" stroke-width="2"/>\n'
          f'  <circle cx="30" cy="64" r="8.5" fill="none" stroke="{g}" stroke-width="5" opacity="0.6" filter="url(#softer)"/>\n'
          f'  <circle cx="30" cy="64" r="8.5" fill="none" stroke="url(#lit)" stroke-width="3"/>\n'
          f'  <line x1="70" y1="64" x2="104" y2="64" stroke="{hl}" stroke-width="2.5" stroke-linecap="round" opacity="0.55"/>\n')
    return s + "  </g>\n"


def build():
    keyicon = svg(defs(AMBER) + key(AMBER))
    return {"gnome-online-accounts-gtk": svg(defs(CYAN) + online_accounts(CYAN)),
            "org.gnome.seahorse.Application": keyicon,
            "seahorse": keyicon}


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    for name, data in build().items():
        with open(os.path.join(out, name + ".svg"), "w") as fh:
            fh.write(data)
        print("wrote", os.path.join(out, name + ".svg"))


if __name__ == "__main__":
    main()
