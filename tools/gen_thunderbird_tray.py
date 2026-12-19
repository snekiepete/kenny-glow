#!/usr/bin/env python3
"""Kenny Glow tray icons for Thunderbird's SysTray-X add-on (custom icons, 256 px PNG):
  thunderbird-tray.png         no unread mail: the Kenny Glow bird
  thunderbird-tray-unread.png  unread mail: the bird with a Kenny Glow yellow glass envelope (styled like the
                               PCManFM folder icon) in the lower right. Turn SysTray-X's number off.
Usage: gen_thunderbird_tray.py <bird png> <out dir>   (needs python-pillow, rsvg-convert and gen_nm_icons.py beside it)"""
import base64, io, os, subprocess, sys
from PIL import Image
bird = Image.open(sys.argv[1]).convert("RGBA").resize((256, 256), Image.LANCZOS)
out = sys.argv[2]; os.makedirs(out, exist_ok=True)
buf = io.BytesIO(); bird.save(buf, "PNG"); b64 = base64.b64encode(buf.getvalue()).decode()
# Kenny Glow yellow glass envelope, drawn like the PCManFM folder (system-file-manager): dark glass
# body, glowing amber rim and soft glow, using the theme's shared gen_nm_icons styles
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_nm_icons import defs as kdefs, svg as ksvg, AMBER   # noqa: E402
YELLOW = ("#fff9a0", "#ffd000", "#ffe94d", "#fffde0")   # Kenny Glow yellow: rim light, rim deep, glow, highlight
pal = YELLOW
body = 'M10 38 a9 9 0 0 1 9 -9 h90 a9 9 0 0 1 9 9 v52 a9 9 0 0 1 -9 9 h-90 a9 9 0 0 1 -9 -9 z'
env = (f'  <path d="{body}" fill="none" stroke="{pal[2]}" stroke-width="7" opacity="0.5" filter="url(#soft)"/>\n'
       f'  <path d="{body}" fill="url(#body)" stroke="url(#rim)" stroke-width="4.5" stroke-linejoin="round"/>\n'
       f'  <path d="M16 93 L52 63 M112 93 L76 63" fill="none" stroke="{pal[3]}" stroke-width="3" stroke-linecap="round" opacity="0.55"/>\n'
       f'  <path d="M15 36 L64 72 L113 36" fill="none" stroke="{pal[2]}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round" opacity="0.55" filter="url(#softer)"/>\n'
       f'  <path d="M15 36 L64 72 L113 36" fill="none" stroke="url(#lit)" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/>\n')
inner = ksvg(kdefs(pal) + env)
inner = inner.replace('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128">',
                      '<svg x="70" y="70" width="60" height="60" viewBox="0 0 128 128">', 1)
defs, orb = "", inner
img = f'<image x="0" y="0" width="128" height="128" xlink:href="data:image/png;base64,{b64}"/>'
def svg(badge):
    return ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 128 128">'
            + (defs if badge else "") + img + (orb if badge else "") + "</svg>")
for name, badge in (("thunderbird-tray", False), ("thunderbird-tray-unread", True)):
    p = os.path.join(out, name + ".svg"); open(p, "w").write(svg(badge))
    subprocess.run(["rsvg-convert", "-w", "256", "-h", "256", p, "-o", os.path.join(out, name + ".png")], check=True)
    os.remove(p)
