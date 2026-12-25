#!/usr/bin/env python3
"""Turn a piece of Jeff's own artwork into a set of PNG icons (16-512 px) in the theme.
Artwork that already has a transparent background is used as is; artwork on solid black gets the
black around it made transparent (only black touching the edge, with a soft edge).
Artwork that fills its whole square (a painting) can be made a tile instead: --tile rounds the
corners and adds a thin gold rim.
Usage: gen_art_icon.py ART.png ICON_NAME THEME_DIR [--tile]   (writes THEME_DIR/<n>x<n>/apps/ICON_NAME.png)
e.g.   gen_art_icon.py art/civ7-art.png steam_icon_1295660 Kenny-Glow-Cyan"""
import os
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter  # noqa: F401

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


def tile(img, radius=0.16):
    """Rounded corners and a thin gold rim, for artwork that fills its square."""
    n = max(img.size)
    img = img.resize((n, n), Image.LANCZOS)
    mask = Image.new("L", (n, n), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, n - 1, n - 1), radius=int(n * radius), fill=255)
    out = img.copy()
    out.putalpha(mask)
    w = max(2, n // 90)
    ImageDraw.Draw(out).rounded_rectangle((w // 2, w // 2, n - 1 - w // 2, n - 1 - w // 2), radius=int(n * radius),
                                          outline=(255, 214, 120, 255), width=w)
    return out


def main():
    args = [a for a in sys.argv[1:] if a != "--tile"]
    if len(args) != 3:
        sys.exit(__doc__)
    art, name, theme = args
    img = Image.open(art).convert("RGBA")
    if "--tile" in sys.argv:
        img = tile(img)
    elif not has_transparency(img):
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
