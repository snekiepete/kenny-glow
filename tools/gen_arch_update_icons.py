#!/usr/bin/env python3
"""Kenny Glow Arch-Update tray icons from Jeff's glowing Arch logo. Usage: gen_arch_update_icons.py art/arch-update-logo.png (writes ./out; needs python-pillow, python-numpy)"""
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

def badge(kind, a, b):
    cx, cy, r = 101, 101, 21
    d = f'''    <radialGradient id="bb" cx="0.38" cy="0.3" r="0.85">
      <stop offset="0" stop-color="{mix(a, "#ffffff", 0.25)}"/><stop offset="0.6" stop-color="{b}"/><stop offset="1" stop-color="{mix(b, "#000000", 0.45)}"/>
    </radialGradient>
    <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#ffffff" stop-opacity="0.6"/><stop offset="0.45" stop-color="#ffffff" stop-opacity="0.12"/><stop offset="0.5" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <filter id="bglow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3"/></filter>
'''
    g = (f'  <circle cx="{cx}" cy="{cy}" r="{r+3}" fill="{a}" opacity="0.55" filter="url(#bglow)"/>\n'
         f'  <circle cx="{cx}" cy="{cy}" r="{r+4}" fill="#0c0f16"/>\n'
         f'  <circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#bb)"/>\n')
    if kind == "check":
        p = f"M{cx-11} {cy+1} L{cx-3} {cy+9} L{cx+12} {cy-8}"
    else:
        p = f"M{cx} {cy-12} L{cx} {cy+10} M{cx-10} {cy+1} L{cx} {cy+11} L{cx+10} {cy+1}"
    g += (f'  <path d="{p}" fill="none" stroke="#0c0f16" stroke-width="7.5" stroke-linecap="round" stroke-linejoin="round" opacity="0.55"/>\n'
          f'  <path d="{p}" fill="none" stroke="#ffffff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>\n'
          f'  <ellipse cx="{cx}" cy="{cy-r*0.5}" rx="{r*0.78}" ry="{r*0.45}" fill="url(#bg)"/>\n'
          f'  <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#ffffff" stroke-width="1.2" opacity="0.5"/>\n')
    return d, g

def svg(kind=None, cols=None):
    d, g = badge(kind, *cols) if kind else ("", "")
    return ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 128 128">\n'
            + (f"  <defs>\n{d}  </defs>\n" if d else "")
            + f'  <image x="2" y="2" width="124" height="124" xlink:href="data:image/png;base64,{b64}"/>\n'
            + g + "</svg>\n")

CYAN = ("#5ef2ff", "#2f7bff"); RED = ("#ff8a95", "#e02a3d"); AMBER = ("#ffe08a", "#f0a020")
import os
os.makedirs("out", exist_ok=True)
for v in ("blue", "dark", "light"):
    open(f"out/arch-update-{v}.svg", "w").write(svg("check", CYAN))
    open(f"out/arch-update_updates-available-{v}.svg", "w").write(svg("arrow", RED))
    open(f"out/arch-update_updates-available-{v}-cb.svg", "w").write(svg("arrow", AMBER))
