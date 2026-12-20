#!/usr/bin/env python3
"""Kenny Glow 'Games' dock icon: an 1980s-style game cartridge in glass, with a glowing
retro label (castle, sword and shield, a football: strategy, RPG, sports). Original design, no console or game logos.
Drawn in red, and kept red in every variant.
Usage: gen_games_dock_icon.py APPS_DIR   (writes APPS_DIR/kenny-games.svg)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_nm_icons import defs, svg, glass  # noqa: E402

RED = ("#ff8a8a", "#c4142e", "#ff4d5e", "#ffd6da")

BODY = ("M30 14 H98 Q105 14 105 21 V90 L99 96 V108 Q99 112 95 112 H33 Q29 112 29 108 "
        "V96 L23 90 V21 Q23 14 30 14 Z")


def cartridge(pal):
    a, b, g, hl = pal
    s = glass(BODY, pal)
    # grip ridges across the top
    for y in (22, 27, 32):
        s += f'  <path d="M36 {y} H92" stroke="url(#lit)" stroke-width="2.2" stroke-linecap="round" opacity="0.9"/>\n'
    # recessed label window
    lab = "M36 41 H92 Q96 41 96 45 V83 Q96 87 92 87 H36 Q32 87 32 83 V45 Q32 41 36 41 Z"
    s += (f'  <path d="{lab}" fill="{g}" opacity="0.35" filter="url(#softer)"/>\n'
          f'  <path d="{lab}" fill="#070a14" stroke="#05070b" stroke-width="2.5"/>\n'
          f'  <defs><clipPath id="lab"><path d="{lab}"/></clipPath>\n'
          f'    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#070a14"/><stop offset="1" stop-color="{b}" stop-opacity="0.45"/></linearGradient>\n'
          '    <linearGradient id="purp" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d2c2ff"/><stop offset="1" stop-color="#6a4bd6"/></linearGradient>\n'
          '    <linearGradient id="steel" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#8fa3c0"/></linearGradient>\n'
          '    <linearGradient id="shield" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff8a8a"/><stop offset="1" stop-color="#b3122e"/></linearGradient>\n'
          '    <radialGradient id="ball" cx="0.35" cy="0.3" r="0.8"><stop offset="0" stop-color="#e8a878"/><stop offset="0.5" stop-color="#a0521f"/><stop offset="1" stop-color="#5a2a0c"/></radialGradient>\n'
          '    </defs>\n'
          '  <g clip-path="url(#lab)">\n')
    # label art: a castle (strategy / city builders), sword and shield (RPG), a football (sports)
    s += ('    <rect x="30" y="39" width="68" height="50" fill="url(#sky)"/>\n'
          f'    <path d="M30 80 Q50 74 64 79 T98 77 V90 H30 Z" fill="{g}" opacity="0.22"/>\n')
    castle = ("M36 82 V66 H39 V63 H41 V66 H43 V63 H45 V66 H48 V82 Z "
              "M48 82 V72 H50 V70 H52 V72 H54 V82 Z")
    s += (f'    <path d="{castle}" fill="#a98bff" opacity="0.6" filter="url(#softer)"/>\n'
          '    <path d="' + castle + '" fill="url(#purp)" stroke="#e6dcff" stroke-width="0.7"/>\n'
          '    <rect x="40.5" y="74" width="3" height="8" rx="1.5" fill="#070a14"/>\n')
    # shield with a sword behind it
    s += ('    <path d="M58 50 L76 74" stroke="#ffffff" stroke-width="4" opacity="0.35" filter="url(#softer)"/>\n'
          '    <path d="M57 48 L60 47 L77 72 L75 74 Z" fill="url(#steel)" stroke="#ffffff" stroke-width="0.5"/>\n'
          '    <path d="M71 64 L65 71" stroke="#ffd166" stroke-width="2.6" stroke-linecap="round"/>\n'
          '    <path d="M75 72 L79 78" stroke="#c9822f" stroke-width="2.6" stroke-linecap="round"/>\n')
    shield = "M58 58 H72 V66 Q72 75 65 79 Q58 75 58 66 Z"
    s += (f'    <path d="{shield}" fill="#ff5a6e" opacity="0.5" filter="url(#softer)"/>\n'
          f'    <path d="{shield}" fill="url(#shield)" stroke="#ffd166" stroke-width="1.3" stroke-linejoin="round"/>\n'
          '    <path d="M65 61 V75 M60.5 66 H69.5" stroke="#ffd166" stroke-width="1.4"/>\n')
    # a football, up and to the right, with a little motion trail
    s += ('    <path d="M74 60 Q78 56 81 55" stroke="#e0a070" stroke-width="1.2" fill="none" opacity="0.7"/>\n'
          '    <path d="M75 64 Q79 61 82 60" stroke="#e0a070" stroke-width="1.2" fill="none" opacity="0.5"/>\n'
          '    <g transform="translate(88 54) rotate(-32)">\n'
          '      <ellipse rx="9.5" ry="5.6" fill="#e08a4a" opacity="0.5" filter="url(#softer)"/>\n'
          '      <path d="M-8.6 0 Q0 -7.8 8.6 0 Q0 7.8 -8.6 0 Z" fill="url(#ball)" stroke="#ffe0c0" stroke-width="0.7"/>\n'
          '      <path d="M-5.2 -3.4 Q-4.4 0 -5.2 3.4 M5.2 -3.4 Q4.4 0 5.2 3.4" stroke="#ffffff" stroke-width="0.9" fill="none"/>\n'
          '      <path d="M-3 -1.2 H3 M-2 -2.3 V-0.1 M0 -2.5 V0.1 M2 -2.3 V-0.1" stroke="#ffffff" stroke-width="0.7"/>\n'
          '    </g>\n')
    # a few stars
    for x, y in ((35, 45), (47, 50), (54, 43), (80, 45), (93, 66)):
        s += f'    <circle cx="{x}" cy="{y}" r="0.8" fill="#ffffff" opacity="0.8"/>\n'
    s += '  </g>\n'
    # label edge shine
    s += f'  <path d="{lab}" fill="none" stroke="{hl}" stroke-width="1" opacity="0.45"/>\n'
    # contact edge at the bottom
    for x in range(40, 90, 6):
        s += f'  <rect x="{x}" y="100" width="3" height="7" rx="1" fill="url(#lit)" opacity="0.85"/>\n'
    return s


def build():
    # drawn in its own red, kept as is in every variant (Denim too)
    return svg(defs(RED) + cartridge(RED)).replace("</svg>", "<!-- kenny-variant: keep -->\n</svg>")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    os.makedirs(sys.argv[1], exist_ok=True)
    p = os.path.join(sys.argv[1], "kenny-games.svg")
    open(p, "w").write(build())
    print("wrote", p)
