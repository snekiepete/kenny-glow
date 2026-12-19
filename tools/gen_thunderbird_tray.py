#!/usr/bin/env python3
"""Kenny Glow tray icons for Thunderbird's SysTray-X add-on (custom icons, 256 px PNG):
  thunderbird-tray.png         no unread mail: the Kenny Glow bird
  thunderbird-tray-unread.png  unread mail: the bird with a Kenny Glow badge (dark glass orb, cyan rim,
                               white envelope) in the shared tray badge spot. Turn SysTray-X's number off.
Usage: gen_thunderbird_tray.py <bird png> <out dir>   (needs python-pillow and rsvg-convert)"""
import base64, io, os, subprocess, sys
from PIL import Image
bird = Image.open(sys.argv[1]).convert("RGBA").resize((256, 256), Image.LANCZOS)
out = sys.argv[2]; os.makedirs(out, exist_ok=True)
buf = io.BytesIO(); bird.save(buf, "PNG"); b64 = base64.b64encode(buf.getvalue()).decode()
cx, cy, r = 100, 100, 23          # same badge spot and size as Arch-Update, Wi-Fi and ROG (128 grid)
a, b = "#5ef2ff", "#2f7bff"
defs = f'''<defs>
<radialGradient id="bglow" cx="0.5" cy="0.5" r="0.5"><stop offset="0.62" stop-color="{a}" stop-opacity="0.55"/><stop offset="1" stop-color="{a}" stop-opacity="0"/></radialGradient>
<linearGradient id="bbody" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2b3140"/><stop offset="1" stop-color="#0c0f16"/></linearGradient>
<linearGradient id="bgloss" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity="0.35"/><stop offset="0.5" stop-color="#ffffff" stop-opacity="0.05"/><stop offset="0.52" stop-color="#ffffff" stop-opacity="0"/></linearGradient>
<linearGradient id="brim" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="0.25" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>
</defs>'''
orb = (f'<circle cx="{cx}" cy="{cy}" r="{r*1.35:.1f}" fill="url(#bglow)"/>'
       f'<circle cx="{cx}" cy="{cy}" r="{r*1.095:.1f}" fill="#05070b"/>'
       f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#bbody)"/>'
       f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#bgloss)"/>'
       f'<circle cx="{cx}" cy="{cy}" r="{r*0.932:.1f}" fill="none" stroke="url(#brim)" stroke-width="{r*0.135:.1f}"/>')
# white envelope, outlined in near-black like the Arch-Update check and arrow
env = (f'M{cx-10} {cy-7} H{cx+10} V{cy+7} H{cx-10} Z M{cx-10} {cy-6} L{cx} {cy+2} L{cx+10} {cy-6}')
orb += (f'<path d="{env}" fill="none" stroke="#05070b" stroke-width="6.4" stroke-linejoin="round" stroke-linecap="round"/>'
        f'<path d="{env}" fill="none" stroke="#ffffff" stroke-width="3.2" stroke-linejoin="round" stroke-linecap="round"/>')
img = f'<image x="0" y="0" width="128" height="128" xlink:href="data:image/png;base64,{b64}"/>'
def svg(badge):
    return ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 128 128">'
            + (defs if badge else "") + img + (orb if badge else "") + "</svg>")
for name, badge in (("thunderbird-tray", False), ("thunderbird-tray-unread", True)):
    p = os.path.join(out, name + ".svg"); open(p, "w").write(svg(badge))
    subprocess.run(["rsvg-convert", "-w", "256", "-h", "256", p, "-o", os.path.join(out, name + ".png")], check=True)
    os.remove(p)
