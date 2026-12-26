#!/usr/bin/env python3
"""Generate the KennyDE GPU and performance-profile tray icons in the borderless Kenny Glow style.

Usage: gen_gpu_profile_icons.py OUTDIR [cyan|denim]
  kenny-gpu-intel         a glass chip glowing blue: only the Intel GPU is in use (NVIDIA asleep)
  kenny-gpu-nvidia        the chip glowing green: the NVIDIA GPU is awake
  kenny-gpu-off           a grey chip: no NVIDIA GPU found
  kenny-profile-quiet / -balanced / -performance
                          a glass gauge, needle low / up / high (quiet glows cool, performance amber)
kenny-gpu-tray shows these as two tray icons; without them it falls back to one combined icon.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_nm_icons import AMBER, CYAN, GRAY, UNLIT, defs, glass, svg  # noqa: E402

DENIM = ("#5f9ff2", "#1550b0", "#3d82e6", "#cfe2fb")
INTEL = ("#8fd8ff", "#1f6fff", "#3aa0ff", "#dff3ff")
NVIDIA = ("#b6ff7a", "#2f9e2f", "#62d84d", "#e8ffd6")

CHIP = "M30 22 H98 A8 8 0 0 1 106 30 V98 A8 8 0 0 1 98 106 H30 A8 8 0 0 1 22 98 V30 A8 8 0 0 1 30 22 Z"
DIE = "M46 46 H82 V82 H46 Z"


def chip(pal, lit=True):
    pins = ""
    for i in range(4):
        p = 37 + i * 18
        for x1, y1, x2, y2 in ((p, 8, p, 20), (p, 108, p, 120), (8, p, 20, p), (108, p, 120, p)):
            pins += f'  <line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#aab4c8" stroke-width="7" stroke-linecap="round"/>\n'
    core = (f'  <path d="{DIE}" fill="{pal[2]}" opacity="0.55" filter="url(#softer)"/>\n'
            f'  <path d="{DIE}" fill="url(#lit)" stroke="{pal[3]}" stroke-width="2"/>\n') if lit else \
           f'  <path d="{DIE}" fill="{UNLIT}" stroke="#4a5266" stroke-width="2"/>\n'
    return pins + glass(CHIP, pal) + core


DIAL = "M6 90 A58 58 0 0 1 122 90 V100 A7 7 0 0 1 115 107 H13 A7 7 0 0 1 6 100 Z"


def gauge(pal, frac):
    """frac: 0 (needle far left) .. 1 (far right)."""
    cx, cy, r = 64, 92, 50
    ticks = ""
    for i in range(7):
        a = math.radians(180 + i * 30)
        x1, y1 = cx + (r - 2) * math.cos(a), cy + (r - 2) * math.sin(a)
        x2, y2 = cx + (r - 10) * math.cos(a), cy + (r - 10) * math.sin(a)
        ticks += f'  <line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{pal[3]}" stroke-width="4" stroke-linecap="round" opacity="0.85"/>\n'
    a = math.radians(180 + 180 * frac)
    nx, ny = cx + (r - 4) * math.cos(a), cy + (r - 4) * math.sin(a)
    needle = (f'  <line x1="{cx}" y1="{cy}" x2="{nx:.1f}" y2="{ny:.1f}" stroke="{pal[2]}" stroke-width="16" stroke-linecap="round" opacity="0.5" filter="url(#softer)"/>\n'
              f'  <line x1="{cx}" y1="{cy}" x2="{nx:.1f}" y2="{ny:.1f}" stroke="url(#lit)" stroke-width="10" stroke-linecap="round"/>\n'
              f'  <circle cx="{cx}" cy="{cy}" r="11" fill="url(#lit)"/>\n')
    return glass(DIAL, pal) + ticks + needle


def build(theme_pal):
    return {
        "kenny-gpu-intel": svg(defs(INTEL) + chip(INTEL)),
        "kenny-gpu-nvidia": svg(defs(NVIDIA) + chip(NVIDIA)),
        "kenny-gpu-off": svg(defs(GRAY) + chip(GRAY, lit=False)),
        "kenny-profile-quiet": svg(defs(theme_pal) + gauge(theme_pal, 0.12)),
        "kenny-profile-balanced": svg(defs(theme_pal) + gauge(theme_pal, 0.5)),
        "kenny-profile-performance": svg(defs(AMBER) + gauge(AMBER, 0.88)),
    }


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    pal = DENIM if len(sys.argv) > 2 and sys.argv[2] == "denim" else CYAN
    os.makedirs(out, exist_ok=True)
    icons = build(pal)
    for name, data in icons.items():
        with open(os.path.join(out, name + ".svg"), "w") as fh:
            fh.write(data)
    print(f"wrote {len(icons)} icons to {out}")


if __name__ == "__main__":
    main()
