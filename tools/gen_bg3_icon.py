#!/usr/bin/env python3
"""Baldur's Gate 3 icon from Jeff's own artwork (art/bg3-art.png): the black background around the
emblem is made transparent (only black connected to the image edge, so dark areas inside the
emblem stay), with a soft edge, and the result is written as PNG icons named like Steam's own
(steam_icon_1086940), so the theme uses it in the menu and on the dock.
Usage: gen_bg3_icon.py ART.png THEME_DIR     (writes THEME_DIR/<size>x<size>/apps/steam_icon_1086940.png)"""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageChops

NAME = "steam_icon_1086940"
SIZES = (16, 22, 24, 32, 48, 64, 96, 128, 256, 512)


def cut_out(path):
    rgb = Image.open(path).convert("RGB")
    w, h = rgb.size
    # 255 where the pixel is near-black, 0 elsewhere
    r, g, b = rgb.split()
    mx = ImageChops.lighter(ImageChops.lighter(r, g), b)
    dark = mx.point(lambda v: 255 if v < 22 else 0)
    # background = near-black connected to the edge: flood it to 128 from points all round the border
    for x in range(0, w, 8):
        for y in (0, h - 1):
            if dark.getpixel((x, y)) == 255:
                ImageDraw.floodfill(dark, (x, y), 128)
    for y in range(0, h, 8):
        for x in (0, w - 1):
            if dark.getpixel((x, y)) == 255:
                ImageDraw.floodfill(dark, (x, y), 128)
    alpha = dark.point(lambda v: 0 if v == 128 else 255)
    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))   # tidy specks
    alpha = alpha.filter(ImageFilter.GaussianBlur(1.2))                                 # soft edge
    img = rgb.convert("RGBA")
    img.putalpha(alpha)
    return img.crop(img.getbbox())


def square(img):
    s = max(img.size)
    out = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    out.paste(img, ((s - img.width) // 2, (s - img.height) // 2), img)
    return out


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    art, theme = sys.argv[1], sys.argv[2]
    big = square(cut_out(art))
    for n in SIZES:
        d = os.path.join(theme, f"{n}x{n}", "apps")
        os.makedirs(d, exist_ok=True)
        big.resize((n, n), Image.LANCZOS).save(os.path.join(d, NAME + ".png"))
    print(f"wrote {len(SIZES)} sizes of {NAME} to {theme}")


if __name__ == "__main__":
    main()
