#!/usr/bin/env python3
"""Kenny Glow Arch-Update tray icons from Jeff's glowing Arch logo, with Kenny Glow status badges
(dark glass orb, glowing rim in the status colour, white symbol; same size and spot as the other tray badges).
Usage: gen_arch_update_icons.py art/arch-update-logo.png  (writes ./out; needs python-pillow, python-numpy)"""
import base64, io, sys
import numpy as np
from PIL import Image
src = Image.open(sys.argv[1]).convert("RGB")
a = np.asarray(src).astype(np.float32)
# un-blend from black: alpha = brightest channel, colour = c / alpha
al = a.max(axis=2)
al = np.clip((al - 6) / (255 - 6), 0, 1)   # kill near-black noise
rgb = np.where(al[..., None] > 0, np.clip(a / 255 / np.maximum(al[..., None], 1e-3), 0, 1), 0)
out = np.dstack([rgb * 255, al * 255]).astype(np.uint8)
im = Image.fromarray(out, "RGBA")
im = im.crop(Image.fromarray((al > 0.12).astype(np.uint8) * 255).getbbox())
w, h = im.size; s = max(w, h)
sq = Image.new("RGBA", (s, s), (0, 0, 0, 0)); sq.paste(im, ((s - w) // 2, (s - h) // 2))
sq = sq.resize((256, 256), Image.LANCZOS)
sq.save("arch-update-logo-256.png")
buf = io.BytesIO(); sq.save(buf, "PNG"); b64 = base64.b64encode(buf.getvalue()).decode()

def mix(c1, c2, t):
    p = [int(c1[i:i+2], 16) for i in (1, 3, 5)]; q = [int(c2[i:i+2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(p, q))

# Kenny Glow status badge, shared geometry with the Wi-Fi badge in Cairo-Tray and the ROG card
# badge: centre (100,100), radius 23 in the 128 icon. Dark glass orb, glossy top, a glowing rim in
# the status colour, white symbol.
BADGE_CX, BADGE_CY, BADGE_R = 100, 100, 23


def badge(kind, a, b):
    cx, cy, r = BADGE_CX, BADGE_CY, BADGE_R
    d = f'''    <radialGradient id="bglow" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0.62" stop-color="{a}" stop-opacity="0.55"/><stop offset="1" stop-color="{a}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="bbody" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#2b3140"/><stop offset="1" stop-color="#0c0f16"/>
    </linearGradient>
    <linearGradient id="bgloss" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#ffffff" stop-opacity="0.35"/><stop offset="0.5" stop-color="#ffffff" stop-opacity="0.05"/><stop offset="0.52" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="brim" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#ffffff"/><stop offset="0.25" stop-color="{a}"/><stop offset="1" stop-color="{b}"/>
    </linearGradient>
'''
    g = (f'  <circle cx="{cx}" cy="{cy}" r="{r * 1.35:.1f}" fill="url(#bglow)"/>\n'
         f'  <circle cx="{cx}" cy="{cy}" r="{r * 1.095:.1f}" fill="#05070b"/>\n'
         f'  <circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#bbody)"/>\n'
         f'  <circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#bgloss)"/>\n'
         f'  <circle cx="{cx}" cy="{cy}" r="{r * 0.932:.1f}" fill="none" stroke="url(#brim)" stroke-width="{r * 0.135:.1f}"/>\n')
    if kind == "check":
        p = f"M{cx-10} {cy+1} L{cx-3} {cy+8} L{cx+11} {cy-7}"
    else:
        p = f"M{cx} {cy-11} L{cx} {cy+9} M{cx-9} {cy+1} L{cx} {cy+10} L{cx+9} {cy+1}"
    g += (f'  <path d="{p}" fill="none" stroke="#05070b" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>\n'
          f'  <path d="{p}" fill="none" stroke="#ffffff" stroke-width="4.6" stroke-linecap="round" stroke-linejoin="round"/>\n')
    return d, g

def svg(kind=None, cols=None):
    d, g = badge(kind, *cols) if kind else ("", "")
    return ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 128 128">\n'
            + (f"  <defs>\n{d}  </defs>\n" if d else "")
            + f'  <image x="2" y="2" width="124" height="124" xlink:href="data:image/png;base64,{b64}"/>\n'
            + g + "</svg>\n")

CYAN = ("#5ef2ff", "#2f7bff"); RED = ("#ff8a95", "#e02a3d"); AMBER = ("#ffd166", "#ff7a3d")
import os
os.makedirs("out", exist_ok=True)
for v in ("blue", "dark", "light"):
    open(f"out/arch-update-{v}.svg", "w").write(svg("check", CYAN))
    open(f"out/arch-update_updates-available-{v}.svg", "w").write(svg("arrow", RED))
    open(f"out/arch-update_updates-available-{v}-cb.svg", "w").write(svg("arrow", AMBER))
