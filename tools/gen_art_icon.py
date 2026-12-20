#!/usr/bin/env python3
"""Turn a piece of Jeff's own artwork into a set of PNG icons (16-512 px) in the theme.
Artwork that already has a transparent background is used as is; artwork on solid black gets the
black around it made transparent (only black touching the edge, with a soft edge).
Usage: gen_art_icon.py ART.png ICON_NAME THEME_DIR    (writes THEME_DIR/<n>x<n>/apps/ICON_NAME.png)
e.g.   gen_art_icon.py art/civ7-art.png steam_icon_1295660 Kenny-Glow"""
import os
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter

SIZES = (16, 22, 24, 32, 48, 64, 96, 128, 256, 512)


def has_transparency(img):
    a = img.getchannel("A")
    w, h = img.size
    return any(a.getpixel(p) < 128 for p in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)))


def cut_black(img):
    rgb = img.convert("RGB")
    w, h = rgb.size
    r, g, b = rgb.split()
    mx = ImageChops.lighter(ImageChops.lighter(r, g), b)
    dark = mx.point(lambda v: 255 if v < 22 else 0)
    border = [(x, y) for x in range(0, w, 8) for y in (0, h - 1)] + [(x, y) for y in range(0, h, 8) for x in (0, w - 1)]
    for p in border:
        if dark.getpixel(p) == 255:
            ImageDraw.floodfill(dark, p, 128)
    alpha = dark.point(lambda v: 0 if v == 128 else 255)
    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    out = rgb.convert("RGBA")
    out.putalpha(alpha)
    return out


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    art, name, theme = sys.argv[1:]
    img = Image.open(art).convert("RGBA")
    if not has_transparency(img):
        img = cut_black(img)
    img = img.crop(img.getbbox())
    s = max(img.size)
    sq = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    sq.paste(img, ((s - img.width) // 2, (s - img.height) // 2), img)
    for n in SIZES:
        d = os.path.join(theme, f"{n}x{n}", "apps")
        os.makedirs(d, exist_ok=True)
        sq.resize((n, n), Image.LANCZOS).save(os.path.join(d, name + ".png"))
    print(f"wrote {len(SIZES)} sizes of {name} to {theme}")


if __name__ == "__main__":
    main()
