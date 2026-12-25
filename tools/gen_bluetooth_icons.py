#!/usr/bin/env python3
"""Generate Bluetooth tray icons in the borderless Kenny Glow style (glass capsule, glowing rune).

Usage: gen_bluetooth_icons.py OUTDIR [cyan|denim]
Writes bluetooth-active (on), bluetooth-connected (a device connected: rune with link dots),
bluetooth-disabled (off: grey, slashed) and bluetooth (= active), plus -symbolic links.
Blueman's own names (blueman-tray, blueman-active, blueman-disabled) reach these through
KennyDE's shared icon aliases (kennyde/data/icon-aliases.csv).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_nm_icons import CYAN, GRAY, UNLIT, defs, glass, svg, slash_bare  # noqa: E402

DENIM = ("#5f9ff2", "#1550b0", "#3d82e6", "#cfe2fb")   # same as make_variant.py's denim
CAPSULE = "M64 10 C88 10 98 26 98 46 V82 C98 102 88 118 64 118 C40 118 30 102 30 82 V46 C30 26 40 10 64 10 Z"
RUNE = "M46 44 L82 78 L64 96 V32 L82 50 L46 84"


def rune(pal, lit=True):
    if lit:
        return (f'  <path d="{RUNE}" fill="none" stroke="{pal[2]}" stroke-width="12" stroke-linecap="round" stroke-linejoin="round" opacity="0.5" filter="url(#softer)"/>\n'
                f'  <path d="{RUNE}" fill="none" stroke="url(#lit)" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>\n')
    return f'  <path d="{RUNE}" fill="none" stroke="{UNLIT}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>\n'


def link_dots(pal):
    return "".join(f'  <circle cx="{x}" cy="64" r="5.5" fill="url(#lit)"/>\n' for x in (40, 88))


def build(pal):
    on = svg(defs(pal) + glass(CAPSULE, pal) + rune(pal))
    return {
        "bluetooth-active": on,
        "bluetooth": on,
        "bluetooth-connected": svg(defs(pal) + glass(CAPSULE, pal) + rune(pal) + link_dots(pal)),
        "bluetooth-disabled": svg(defs(GRAY) + glass(CAPSULE, GRAY) + rune(GRAY, lit=False) + slash_bare()),
    }


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    pal = DENIM if len(sys.argv) > 2 and sys.argv[2] == "denim" else CYAN
    os.makedirs(out, exist_ok=True)
    icons = build(pal)
    for name, data in icons.items():
        with open(os.path.join(out, name + ".svg"), "w") as fh:
            fh.write(data)
        link = os.path.join(out, name + "-symbolic.svg")
        if os.path.lexists(link):
            os.remove(link)
        os.symlink(name + ".svg", link)
    print(f"wrote {len(icons)} icons (+ symbolic links) to {out}")


if __name__ == "__main__":
    main()
