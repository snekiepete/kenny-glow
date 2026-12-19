#!/usr/bin/env python3
"""Kenny Glow Arch-Update tray icons from Jeff's glowing Arch logo, with Kenny Glow status badges
(the standard Kenny Glow tray badge from kenny_badge.py: cyan check = up to date, red arrow = updates,
amber arrow for the colour-blind option).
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

import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kenny_badge import badge_svg, OK, BAD, ATTN   # noqa: E402  (the standard tray badge)


def svg(kind, cols):
    return ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 128 128">\n'
            f'  <image x="2" y="2" width="124" height="124" xlink:href="data:image/png;base64,{b64}"/>\n'
            + badge_svg(kind, cols) + "</svg>\n")


CYAN, RED, AMBER = OK, BAD, ATTN
import os
os.makedirs("out", exist_ok=True)
for v in ("blue", "dark", "light"):
    open(f"out/arch-update-{v}.svg", "w").write(svg("check", CYAN))
    open(f"out/arch-update_updates-available-{v}.svg", "w").write(svg("arrow", RED))
    open(f"out/arch-update_updates-available-{v}-cb.svg", "w").write(svg("arrow", AMBER))
