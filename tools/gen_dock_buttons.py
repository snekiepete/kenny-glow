#!/usr/bin/env python3
"""Kenny Glow OK / Cancel buttons for Cairo-Dock's dialogs (the same dark glass orb as the tray badges).

Usage: gen_dock_buttons.py OUTDIR
  writes kenny-glow-ok.svg (cyan check), kenny-glow-denim-ok.svg (denim check) and
  kenny-glow-cancel.svg (red X, used by both themes).
"""
import os, sys

CYAN = ("#5ef2ff", "#2f7bff", "#3fd8ff")
DENIM = ("#5f9ff2", "#1550b0", "#3d82e6")
RED = ("#ff8a96", "#e02a3d", "#ff4d5e")

CHECK = "M40 66 L56 82 L88 46"
CROSS = "M44 44 L84 84 M84 44 L44 84"


def button(pal, glyph):
    a, b, g = pal
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128">
<defs>
<radialGradient id="glow" cx="0.5" cy="0.5" r="0.5"><stop offset="0.66" stop-color="{g}" stop-opacity="0.55"/><stop offset="1" stop-color="{g}" stop-opacity="0"/></radialGradient>
<linearGradient id="body" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2b3140"/><stop offset="1" stop-color="#0c0f16"/></linearGradient>
<linearGradient id="gloss" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity="0.38"/><stop offset="0.5" stop-color="#ffffff" stop-opacity="0.06"/><stop offset="0.52" stop-color="#ffffff" stop-opacity="0"/></linearGradient>
<linearGradient id="rim" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="0.25" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>
<filter id="soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="3"/></filter>
</defs>
<circle cx="64" cy="64" r="62" fill="url(#glow)"/>
<circle cx="64" cy="64" r="50" fill="#05070b"/>
<circle cx="64" cy="64" r="46" fill="url(#body)"/>
<circle cx="64" cy="64" r="42.5" fill="none" stroke="url(#rim)" stroke-width="6"/>
<path d="{glyph}" fill="none" stroke="{g}" stroke-width="14" stroke-linecap="round" stroke-linejoin="round" opacity="0.7" filter="url(#soft)"/>
<path d="{glyph}" fill="none" stroke="#05070b" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/>
<path d="{glyph}" fill="none" stroke="#ffffff" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>
<circle cx="64" cy="64" r="46" fill="url(#gloss)"/>
</svg>
'''


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    for name, pal, glyph in (("kenny-glow-ok", CYAN, CHECK), ("kenny-glow-denim-ok", DENIM, CHECK),
                             ("kenny-glow-cancel", RED, CROSS)):
        open(os.path.join(out, name + ".svg"), "w").write(button(pal, glyph))
        print("wrote", os.path.join(out, name + ".svg"))


if __name__ == "__main__":
    main()
