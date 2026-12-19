#!/usr/bin/env python3
"""Kenny Glow theme for the rEFInd boot manager (cyan and denim).

Usage: gen_refind_theme.py OUTDIR
  writes OUTDIR/kenny-glow/ and OUTDIR/kenny-glow-denim/, each with theme.conf, background.png,
  selection_big.png, selection_small.png, font.png and icons/ (os_arch, os_win, os_win8, os_gentoo,
  os_unknown, func_*, tool_*).
OS icons are Kenny Glow glass objects built with tools/gen_nm_icons.py.
Needs python-pillow, python-numpy, python-opencv (for the background) and rsvg-convert.
"""
import base64, io, math, os, shutil, subprocess, sys, tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, "..", "art")
W, H = 2560, 1600
BIG, SMALL = 256, 96
CYAN = ("#5ef2ff", "#2f7bff", "#3fd8ff", "#c4f9ff")
MONO = ["/usr/share/fonts/TTF/DejaVuSansMono-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"]
TITLE_FONTS = [os.path.join(ART, "Orbitron.ttf"), "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
               "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]


def lin(c):
    return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255


def rsvg(svg, size, tmp):
    p = os.path.join(tmp, "x.svg"); open(p, "w").write(svg)
    o = os.path.join(tmp, "x.png")
    subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size), p, "-o", o], check=True)
    return Image.open(o).convert("RGBA")


# ---------------------------------------------------------------- background
def background():
    import cv2
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = np.clip(xx / W * 0.35 + yy / H * 0.65, 0, 1)[..., None]
    bg = lin("#0d1f36") * (1 - t) + lin("#04060b") * t
    d = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H * 0.47) / H) ** 2)
    bg = bg + lin("#1a6fb0") * 0.42 * np.exp(-(d / 0.26) ** 2)[..., None]
    vig = np.clip(1 - ((xx - W / 2) / (W * 0.75)) ** 2 - ((yy - H / 2) / (H * 0.85)) ** 2, 0, 1)[..., None]
    bg = bg * (0.55 + 0.45 * vig)
    grid = np.zeros((H, W), np.float32)
    hy = 1290
    for k in range(1, 14):
        y = int(hy + (H - hy) * (k / 13) ** 1.8)
        cv2.line(grid, (0, y), (W, y), 1.0, 1, cv2.LINE_AA)
    for k in range(-24, 25):
        cv2.line(grid, (int(W / 2 + k * 60), hy), (int(W / 2 + k * 420), H), 1.0, 1, cv2.LINE_AA)
    gfade = np.clip((yy - hy) / (H - hy), 0, 1)
    gmask = grid * np.where(yy >= hy, 0.10 + 0.35 * gfade, 0) * (1 - np.clip(np.abs(xx - W / 2) / (W * 0.6), 0, 1))
    bg = bg + lin(CYAN[2])[None, None, :] * gmask[..., None]
    hor = np.exp(-((yy - hy) / 3.0) ** 2) * np.exp(-((xx - W / 2) / (W * 0.33)) ** 2)
    bg = bg + lin(CYAN[2]) * 0.5 * hor[..., None]
    # title: glowing glass lettering at the top
    font = None
    for f in TITLE_FONTS:
        if os.path.exists(f):
            font = ImageFont.truetype(f, 96)
            try:
                font.set_variation_by_axes([700])
            except Exception:
                pass
            break
    text = "KENNY-ROG"
    mask = Image.new("L", (W, H), 0)
    dr = ImageDraw.Draw(mask)
    sp = 22
    ws = [font.getbbox(c)[2] - font.getbbox(c)[0] for c in text]
    x = int(W / 2 - (sum(ws) + sp * (len(text) - 1)) / 2)
    ty = 150
    for c, w in zip(text, ws):
        bb = font.getbbox(c)
        dr.text((x - bb[0], ty), c, font=font, fill=255)
        x += w + sp
    m = np.asarray(mask).astype(np.float32) / 255
    ys = np.where(m.any(axis=1))[0]
    top, bot = ys.min(), ys.max()
    bg = bg + lin(CYAN[1]) * 0.5 * cv2.GaussianBlur(m, (0, 0), 22)[..., None] \
        + lin(CYAN[2]) * 0.7 * cv2.GaussianBlur(m, (0, 0), 6)[..., None]
    v = np.clip((yy - top) / max(1, bot - top), 0, 1)[..., None]
    fill = np.where(v < 0.5, lin("#eafdff") * (1 - v * 2) + lin(CYAN[0]) * (v * 2),
                    lin(CYAN[2]) * (1 - (v - 0.5) * 2) + lin(CYAN[1]) * ((v - 0.5) * 2))
    fill = fill + np.where(v < 0.48, 0.16, 0) * np.ones(3, np.float32)
    bg = bg * (1 - m[..., None]) + np.clip(fill, 0, 1) * m[..., None]
    return np.clip(bg, 0, 1)


def dither(img):
    rng = np.random.default_rng(7)
    n = rng.random(img.shape, np.float32) - rng.random(img.shape, np.float32)
    return np.clip(np.floor(img * 255 + 0.5 + n), 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- selection highlights
def selection(size, tmp):
    r = size * 0.14
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}">
<defs>
<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity="0.16"/>
<stop offset="0.5" stop-color="#ffffff" stop-opacity="0.04"/><stop offset="0.52" stop-color="#ffffff" stop-opacity="0"/></linearGradient>
<linearGradient id="rim" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="0.3" stop-color="{CYAN[0]}"/><stop offset="1" stop-color="{CYAN[1]}"/></linearGradient>
<filter id="b" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="{size * 0.025:.1f}"/></filter>
</defs>
<rect x="{size * .06}" y="{size * .06}" width="{size * .88}" height="{size * .88}" rx="{r}" fill="none" stroke="{CYAN[2]}" stroke-width="{size * .035:.1f}" opacity="0.7" filter="url(#b)"/>
<rect x="{size * .06}" y="{size * .06}" width="{size * .88}" height="{size * .88}" rx="{r}" fill="#1f2533" fill-opacity="0.55"/>
<rect x="{size * .06}" y="{size * .06}" width="{size * .88}" height="{size * .88}" rx="{r}" fill="url(#g)"/>
<rect x="{size * .06}" y="{size * .06}" width="{size * .88}" height="{size * .88}" rx="{r}" fill="none" stroke="url(#rim)" stroke-width="{max(2, size * .014):.1f}"/>
</svg>'''
    return rsvg(svg, size, tmp)


# ---------------------------------------------------------------- OS icons
# Kenny Glow glass objects (the same glass as the network and app icons, from gen_nm_icons.py):
# the OS marks as glossy dark glass with a glowing metallic rim. Outlines from Simple Icons (CC0),
# fitted to the 128 grid.
ARCH_D = "M 63.99,22 C 60.07,31.6 57.71,37.89 53.35,47.2 C 56.03,50.04 59.31,53.34 64.64,57.06 C 58.91,54.71 55,52.34 52.08,49.88 C 46.5,61.53 37.75,78.12 20.01,110 C 33.95,101.95 44.77,96.99 54.84,95.09 A 25.48,25.48 0 0,1 54.18,89.11 L 54.19,88.67 C 54.42,79.73 59.06,72.86 64.57,73.33 C 70.07,73.79 74.35,81.42 74.14,90.35 A 25.1,25.1 0 0,1 73.57,95.15 C 83.53,97.1 94.24,102.05 107.99,110 C 105.28,105 102.86,100.5 100.54,96.21 C 96.9,93.39 93.11,89.72 85.36,85.74 C 90.69,87.12 94.5,88.72 97.47,90.5 C 73.95,46.74 72.05,40.92 63.99,22 L 63.99,22"
GENTOO_D = "M 56.45,20 A 26.77,26.77 0 0,0 51.83,20.43 C 35.9,23.34 24.69,37.13 23.74,46.21 C 23.28,50.66 25.68,54 27,55.47 C 30.58,59.45 37.72,62.49 42.31,65.01 C 35.67,70.66 32.63,73.42 29.63,76.57 C 25.15,81.28 21.99,86.46 21.98,90.17 C 21.98,91.37 21.79,95.18 23.34,98.19 C 23.93,99.33 25.59,103.1 30.6,105.93 C 33.81,107.74 38.37,108.4 42.84,107.76 C 56.67,105.79 75.19,94.06 88.4,83.14 C 96.83,76.17 102.99,69.43 104.76,66.11 C 106.19,63.43 106.35,58.62 105.52,55.6 C 103.16,47.03 83.94,29.48 68.23,22.41 A 28.6,28.6 0 0,0 56.45,20 M 59.95,35.44 C 61.95,35.44 64.26,36.08 66.74,37.28 C 72.93,40.27 79.29,48.13 66.69,52.66 C 63.26,53.89 52.39,49.64 52.72,43.83 C 53.05,38.07 55.85,35.44 59.95,35.44 M 60.99,40.45 C 59.83,40.45 58.89,40.74 58.45,41.42 C 56.41,44.58 57.34,46.82 59.23,48.25 C 59.93,46.57 67.13,48.4 67.1,49.98 A 1.1,1.1 0 0,0 67.3,49.86 C 73.55,45.16 65.57,40.48 61,40.45 L 60.99,40.45"
WIN_D = " ".join(f"M{x + 4} {y} H{x + w - 4} Q{x + w} {y} {x + w} {y + 4} V{y + w - 4} Q{x + w} {y + w} {x + w - 4} "
                 f"{y + w} H{x + 4} Q{x} {y + w} {x} {y + w - 4} V{y + 4} Q{x} {y} {x + 4} {y} Z"
                 for (x, y, w) in ((22, 22, 40), (66, 22, 40), (22, 66, 40), (66, 66, 40)))


def glass_icon(d, tmp, label=None, size=BIG):
    """The glass mark, with the OS name under it (rEFInd's own label can only say
    "Boot ... from ...", so the theme hides it and the icons carry the name)."""
    sys.path.insert(0, HERE)
    import gen_nm_icons as k
    body = k.glass(d, k.CYAN, rim=3.5)
    body = body.replace('<path d="', '<path fill-rule="evenodd" d="').replace(
        '<clipPath id', '<clipPath clip-rule="evenodd" id')
    mark = rsvg(k.svg(k.defs(k.CYAN) + body), size, tmp)
    if not label:
        return mark
    im = Image.new("RGBA", (size, size))
    m = mark.resize((int(size * 0.74), int(size * 0.74)), Image.LANCZOS)
    im.alpha_composite(m, ((size - m.width) // 2, int(size * 0.02)))
    im.alpha_composite(name_tag(label, size), (0, 0))
    return im


def name_tag(text, size):
    """White glass lettering with a cyan glow along the bottom of an icon."""
    fp = next((f for f in TITLE_FONTS if os.path.exists(f)), None)
    fs = int(size * 0.105)
    font = ImageFont.truetype(fp, fs)
    try:
        font.set_variation_by_axes([700])
    except Exception:
        pass
    while font.getlength(text) > size * 0.9 and fs > 10:
        fs -= 1
        font = ImageFont.truetype(fp, fs)
        try:
            font.set_variation_by_axes([700])
        except Exception:
            pass
    layer = Image.new("RGBA", (size, size))
    mask = Image.new("L", (size, size), 0)
    dr = ImageDraw.Draw(mask)
    w = font.getlength(text)
    y = int(size * 0.80)
    dr.text(((size - w) / 2, y), text, font=font, fill=255)
    glowm = mask.filter(ImageFilter.GaussianBlur(size * 0.02))
    g = Image.new("RGBA", (size, size), CYAN[2])
    g.putalpha(glowm.point(lambda v: min(255, int(v * 1.6))))
    layer.alpha_composite(g)
    edge = mask.filter(ImageFilter.MaxFilter(3))
    dark = Image.new("RGBA", (size, size), (5, 7, 11, 255))
    dark.putalpha(edge.point(lambda v: int(v * 0.8)))
    layer.alpha_composite(dark)
    white = Image.new("RGBA", (size, size), (240, 248, 255, 255))
    white.putalpha(mask)
    layer.alpha_composite(white)
    return layer


# ---------------------------------------------------------------- function/tool icons (glass discs)
GLYPHS = {
    "func_shutdown": '<path d="M64 30 V62" stroke-width="9"/><path d="M44 42 A30 30 0 1 0 84 42" stroke-width="9"/>',
    "func_reset": '<path d="M88 50 A28 28 0 1 0 92 70" stroke-width="9"/><path d="M92 30 V52 H70" stroke-width="9"/>',
    "func_about": '<circle cx="64" cy="38" r="6" fill="#ffffff" stroke="none"/><path d="M64 56 V92" stroke-width="10"/>',
    "func_exit": '<path d="M52 36 H40 V92 H52" stroke-width="8"/><path d="M58 64 H94 M80 50 L94 64 L80 78" stroke-width="8"/>',
    "func_firmware": '<rect x="42" y="42" width="44" height="44" rx="5" stroke-width="7"/>'
                     '<path d="M52 42 V30 M64 42 V30 M76 42 V30 M52 98 V86 M64 98 V86 M76 98 V86 '
                     'M42 52 H30 M42 64 H30 M42 76 H30 M98 52 H86 M98 64 H86 M98 76 H86" stroke-width="5"/>',
    "func_hidden": '<path d="M30 64 Q64 30 98 64 Q64 98 30 64 Z" stroke-width="7"/><circle cx="64" cy="64" r="10" '
                   'stroke-width="7"/><path d="M36 92 L92 36" stroke-width="7"/>',
    "tool_shell": '<path d="M38 48 L54 64 L38 80" stroke-width="9"/><path d="M62 82 H90" stroke-width="9"/>',
    "tool_memtest": '<rect x="28" y="46" width="72" height="30" rx="3" stroke-width="6"/>'
                    '<path d="M40 56 V66 M52 56 V66 M64 56 V66 M76 56 V66 M88 56 V66 M36 76 V86 M92 76 V86" stroke-width="5"/>',
    "tool_part": '<circle cx="64" cy="64" r="32" stroke-width="7"/><path d="M64 64 V32 M64 64 L92 80" stroke-width="7"/>',
    "tool_mok_tool": '<circle cx="48" cy="58" r="14" stroke-width="7"/><path d="M60 66 L94 92 M80 81 L72 91 M88 87 L82 95" stroke-width="7"/>',
    "tool_fwupdate": '<rect x="42" y="50" width="44" height="40" rx="5" stroke-width="7"/>'
                     '<path d="M64 26 V60 M52 40 L64 28 L76 40" stroke-width="7"/>',
    "tool_netboot": '<circle cx="64" cy="64" r="32" stroke-width="6"/><path d="M32 64 H96 M64 32 Q46 64 64 96 '
                    'M64 32 Q82 64 64 96" stroke-width="5"/>',
    "tool_windows_rescue": '<path d="M40 40 H60 V60 H40 Z M68 40 H88 V60 H68 Z M40 68 H60 V88 H40 Z" stroke-width="5"/>'
                           '<path d="M68 78 H90 M79 67 V89" stroke-width="6"/>',
}


def disc(glyph, tmp, size=SMALL):
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128">
<defs>
<radialGradient id="body" cx="0.4" cy="0.3" r="0.85"><stop offset="0" stop-color="#3a4356"/><stop offset="0.55" stop-color="#1f2533"/><stop offset="1" stop-color="#0c0f16"/></radialGradient>
<linearGradient id="rim" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="0.3" stop-color="{CYAN[0]}"/><stop offset="1" stop-color="{CYAN[1]}"/></linearGradient>
<linearGradient id="gloss" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity="0.35"/><stop offset="0.48" stop-color="#ffffff" stop-opacity="0.05"/><stop offset="0.5" stop-color="#ffffff" stop-opacity="0"/></linearGradient>
<filter id="b" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="3.5"/></filter>
</defs>
<circle cx="64" cy="64" r="54" fill="none" stroke="{CYAN[2]}" stroke-width="6" opacity="0.6" filter="url(#b)"/>
<circle cx="64" cy="64" r="56" fill="#05070b"/>
<circle cx="64" cy="64" r="53" fill="url(#body)"/>
<circle cx="64" cy="64" r="50" fill="none" stroke="url(#rim)" stroke-width="5"/>
<g fill="none" stroke="{CYAN[2]}" stroke-linecap="round" stroke-linejoin="round" opacity="0.6" filter="url(#b)">{glyph}</g>
<g fill="none" stroke="#ffffff" stroke-linecap="round" stroke-linejoin="round">{glyph}</g>
<circle cx="64" cy="64" r="53" fill="url(#gloss)"/>
</svg>'''
    return rsvg(svg, size, tmp)


def os_unknown(tmp):
    return disc('<path d="M50 48 Q50 32 64 32 Q80 32 80 46 Q80 56 66 62 V72" stroke-width="9"/>'
                '<circle cx="66" cy="90" r="6" fill="#ffffff" stroke="none"/>', tmp, BIG)


# ---------------------------------------------------------------- font (rEFInd: 96 glyphs, ASCII 32..127, one strip)
def font_png():
    path = next((f for f in MONO if os.path.exists(f)), None)
    if not path:
        return None
    f = ImageFont.truetype(path, 30)
    cw = int(round(f.getlength("M")))
    asc, desc = f.getmetrics()
    ch = asc + desc + 4
    im = Image.new("RGBA", (cw * 96, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i in range(96):
        c = chr(32 + i) if i < 95 else " "
        d.text((i * cw, 2), c, font=f, fill=(0, 0, 0, 255))   # rEFInd turns it white on dark backgrounds
    return im


THEME_CONF = """# Kenny Glow theme for rEFInd. Generated by tools/gen_refind_theme.py.
# Use it by adding this line at the end of refind.conf:
#   include themes/{name}/theme.conf
# label hidden: rEFInd's label always reads "Boot ... from ...", so the OS names are in the icons
hideui singleuser,hints,arrows,badges,label
icons_dir themes/{name}/icons
banner themes/{name}/background.png
banner_scale fillscreen
big_icon_size {big}
small_icon_size {small}
selection_big themes/{name}/selection_big.png
selection_small themes/{name}/selection_small.png
font themes/{name}/font.png
"""


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    tmp = tempfile.mkdtemp()
    try:
        base = os.path.join(out, "kenny-glow")
        shutil.rmtree(base, ignore_errors=True)
        os.makedirs(os.path.join(base, "icons"))
        bgf = background()
        Image.fromarray(dither(bgf)).save(os.path.join(base, "background.png"))
        selection(BIG, tmp).save(os.path.join(base, "selection_big.png"))
        selection(SMALL, tmp).save(os.path.join(base, "selection_small.png"))
        icons = {"os_arch": glass_icon(ARCH_D, tmp, "Arch Linux"),
                 "os_gentoo": glass_icon(GENTOO_D, tmp, "Gentoo Linux"),
                 "os_win": glass_icon(WIN_D, tmp, "Windows 11"), "os_unknown": os_unknown(tmp)}
        icons["os_win8"] = icons["os_win"]
        for name, g in GLYPHS.items():
            icons[name] = disc(g, tmp)
        for name, im in icons.items():
            im.save(os.path.join(base, "icons", name + ".png"))
        fp = font_png()
        conf = THEME_CONF
        if fp:
            fp.save(os.path.join(base, "font.png"))
        else:
            conf = "\n".join(l for l in conf.split("\n") if not l.startswith("font "))
        open(os.path.join(base, "theme.conf"), "w").write(conf.format(name="kenny-glow", big=BIG, small=SMALL))
        print("wrote", base)

        # denim: the same, recoloured 
        sys.path.insert(0, HERE)
        import make_variant as mv
        sh = mv.HueShift(*mv.VARIANTS["denim"][2:])
        den = os.path.join(out, "kenny-glow-denim")
        shutil.rmtree(den, ignore_errors=True)
        shutil.copytree(base, den)
        dbg, _ = sh.array(bgf)
        Image.fromarray(dither(np.clip(dbg, 0, 1))).save(os.path.join(den, "background.png"))
        for root, _, files in os.walk(den):
            for f in files:
                p = os.path.join(root, f)
                if f.endswith(".png") and f not in ("background.png", "font.png"):
                    sh.png(p, p)
        open(os.path.join(den, "theme.conf"), "w").write(
            conf.format(name="kenny-glow-denim", big=BIG, small=SMALL).replace("Kenny Glow theme", "Kenny Glow Denim theme"))
        print("wrote", den)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
