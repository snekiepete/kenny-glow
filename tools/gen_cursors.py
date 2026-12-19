#!/usr/bin/env python3
"""Kenny Glow cursor theme: the crystal Arch A as the pointer, glass-and-glow shapes for the rest.

Usage: gen_cursors.py OUTDIR [cyan|denim]
  writes OUTDIR/Kenny-Glow-Cursors (cyan) or OUTDIR/Kenny-Glow-Denim-Cursors (denim):
  index.theme, cursor.theme and cursors/ (Xcursor files plus the usual alias links).
Sizes 24 to 96 in 8 px steps (every step of the cursor size setting). Needs rsvg-convert, python-pillow and python-numpy.
The Arch A artwork is art/arch-a.png and art/arch-a-outline.png (outline = same frame, padded 36 px).
"""
import base64, io, math, os, shutil, struct, subprocess, sys, tempfile

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, "..", "art")
SIZES = (24, 32, 40, 48, 56, 64, 72, 80, 96)   # every step of the size setting (8 px)
G = 64                                  # design grid
CYAN = ("#5ef2ff", "#2f7bff", "#3fd8ff", "#c4f9ff")
RED = ("#ff8a96", "#e02a3d", "#ff4d5e", "#ffd0d8")

A_W, A_H, A_TIP = 1191, 1080, (601, 28)     # arch-a.png size and the A's tip in it
A_PAD = 36                                  # arch-a-outline.png padding


def b64(path):
    return base64.b64encode(open(path, "rb").read()).decode()


A_IMG = b64(os.path.join(ART, "arch-a.png"))
A_OUT = b64(os.path.join(ART, "arch-a-outline.png"))


def defs(pal=CYAN):
    a, b, g, h = pal
    return f'''<defs>
<linearGradient id="body" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a4356"/><stop offset="0.5" stop-color="#1f2533"/><stop offset="1" stop-color="#0c0f16"/></linearGradient>
<linearGradient id="rim" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="0.3" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>
<linearGradient id="gloss" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity="0.45"/><stop offset="0.5" stop-color="#ffffff" stop-opacity="0.06"/><stop offset="0.52" stop-color="#ffffff" stop-opacity="0"/></linearGradient>
<linearGradient id="redrim" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="0.3" stop-color="{RED[0]}"/><stop offset="1" stop-color="{RED[1]}"/></linearGradient>
<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="1.6"/></filter>
</defs>'''


def svg(body, pal=CYAN):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'viewBox="0 0 {G} {G}">' + defs(pal) + body + "</svg>")


def glass(shapes, rim="url(#rim)", glowc=CYAN[2], w=2.2):
    """Union of shapes as one glass piece: dark outline, glow, cyan rim, dark glass body, gloss."""
    return (f'<g fill="none" stroke="#05070b" stroke-width="{w + 3.2}" stroke-linejoin="round" stroke-linecap="round">{shapes}</g>'
            f'<g fill="none" stroke="{glowc}" stroke-width="{w + 2.5}" stroke-linejoin="round" opacity="0.55" filter="url(#glow)">{shapes}</g>'
            f'<g fill="none" stroke="{rim}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round">{shapes}</g>'
            f'<g fill="url(#body)" stroke="none">{shapes}</g>'
            f'<g fill="url(#gloss)" stroke="none">{shapes}</g>')


def arch(tip, height, angle=0.0, outline=True):
    """The crystal A with its tip at `tip`, `height` grid units tall, rotated by `angle` degrees."""
    s = height / A_H
    tx, ty = tip
    g = f'<g transform="translate({tx} {ty}) rotate({angle}) scale({s}) translate({-A_TIP[0]} {-A_TIP[1]})">'
    if outline:
        g += (f'<image x="{-A_PAD}" y="{-A_PAD}" width="{A_W + 2 * A_PAD}" height="{A_H + 2 * A_PAD}" '
              f'xlink:href="data:image/png;base64,{A_OUT}"/>')
    g += f'<image x="0" y="0" width="{A_W}" height="{A_H}" xlink:href="data:image/png;base64,{A_IMG}"/></g>'
    return g


POINTER = arch((7, 4), 46, -28)         # tip up and to the left: the click point
HOT_POINTER = (7, 4)


def badge(glyph, rim="url(#rim)", cx=47, cy=47, r=11):
    return (f'<circle cx="{cx}" cy="{cy}" r="{r + 2.2}" fill="#05070b"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#body)"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#gloss)"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r - 1}" fill="none" stroke="{rim}" stroke-width="2"/>' + glyph)


W = 'stroke="#ffffff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" fill="none"'
GLYPH = {
    "plus": f'<path d="M47 41 V53 M41 47 H53" {W}/>',
    "help": '<text x="47" y="52.5" font-family="DejaVu Sans,sans-serif" font-weight="bold" font-size="15" '
            'text-anchor="middle" fill="#ffffff">?</text>',
    "link": f'<path d="M42 52 L52 42 M45 42 H52 V49" {W}/>',
    "menu": f'<path d="M41.5 42.5 H52.5 M41.5 47 H52.5 M41.5 51.5 H52.5" {W.replace("3", "2.4", 1)}/>',
    "move": f'<path d="M47 40 V54 M40 47 H54 M44.5 42.5 L47 40 L49.5 42.5 M44.5 51.5 L47 54 L49.5 51.5 '
            f'M42.5 44.5 L40 47 L42.5 49.5 M51.5 44.5 L54 47 L51.5 49.5" {W.replace("3", "2.2", 1)}/>',
    "no": f'<circle cx="47" cy="47" r="6" {W.replace("#ffffff", RED[2])}/><path d="M43 51 L51 43" {W.replace("#ffffff", RED[2])}/>',
}


def spinner(cx, cy, r, phase, w=3.2):
    """A glowing arc (three quarters of a turn, fading tail) rotated by phase (0..1)."""
    out = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#05070b" stroke-width="{w + 3}" opacity="0.8"/>'
    n = 10
    for i in range(n):
        a0 = 2 * math.pi * (phase + i * 0.075)
        a1 = a0 + 2 * math.pi * 0.08
        x0, y0 = cx + r * math.cos(a0), cy + r * math.sin(a0)
        x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
        op = 0.15 + 0.85 * (i / (n - 1))
        col = CYAN[3] if i == n - 1 else (CYAN[0] if i > n * 0.5 else CYAN[2])
        out += (f'<path d="M{x0:.2f} {y0:.2f} A{r} {r} 0 0 1 {x1:.2f} {y1:.2f}" fill="none" stroke="{col}" '
                f'stroke-width="{w}" stroke-linecap="round" opacity="{op:.2f}"/>')
    return out


def dbl_arrow(angle):
    """Double-headed glass arrow through the centre, rotated (0 = left-right)."""
    p = ('<path d="M8 32 L19 21 V27.5 H45 V21 L56 32 L45 43 V36.5 H19 V43 Z"/>')
    return glass(f'<g transform="rotate({angle} 32 32)">{p}</g>')


SHAPES = {}

# pointers built from the A
SHAPES["default"] = (svg(POINTER), HOT_POINTER)
SHAPES["right-arrow"] = (svg(arch((57, 4), 46, 28)), (57, 4))
SHAPES["up-arrow"] = (svg(arch((32, 4), 44, 0)), (32, 4))
for name, g, rim in (("help", "help", "url(#rim)"), ("copy", "plus", "url(#rim)"), ("alias", "link", "url(#rim)"),
                     ("context-menu", "menu", "url(#rim)"), ("move", "move", "url(#rim)"),
                     ("no-drop", "no", "url(#redrim)")):
    SHAPES[name] = (svg(POINTER + badge(GLYPH[g], rim)), HOT_POINTER)

# glass shapes
SHAPES["text"] = (svg(glass('<path d="M24 9 H40 V13.5 H34.5 V50.5 H40 V55 H24 V50.5 H29.5 V13.5 H24 Z"/>')), (32, 32))
SHAPES["vertical-text"] = (svg(glass('<g transform="rotate(90 32 32)"><path d="M24 9 H40 V13.5 H34.5 V50.5 H40 V55 '
                                     'H24 V50.5 H29.5 V13.5 H24 Z"/></g>')), (32, 32))
SHAPES["crosshair"] = (svg(glass('<path d="M29.5 6 H34.5 V25 H29.5 Z M29.5 39 H34.5 V58 H29.5 Z M6 29.5 V34.5 H25 '
                                 'V29.5 Z M39 29.5 V34.5 H58 V29.5 Z"/><circle cx="32" cy="32" r="3"/>')), (32, 32))
SHAPES["cell"] = (svg(glass('<path d="M26 10 H38 V26 H54 V38 H38 V54 H26 V38 H10 V26 H26 Z"/>')), (32, 32))
SHAPES["all-scroll"] = (svg(glass('<path d="M32 4 L41 14 H35.5 V28.5 H50 V23 L60 32 L50 41 V35.5 H35.5 V50 H41 L32 60 '
                                  'L23 50 H28.5 V35.5 H14 V41 L4 32 L14 23 V28.5 H28.5 V14 H23 Z"/>')), (32, 32))
SHAPES["ew-resize"] = (svg(dbl_arrow(0)), (32, 32))
SHAPES["ns-resize"] = (svg(dbl_arrow(90)), (32, 32))
SHAPES["nwse-resize"] = (svg(dbl_arrow(45)), (32, 32))
SHAPES["nesw-resize"] = (svg(dbl_arrow(-45)), (32, 32))
SHAPES["col-resize"] = (svg(glass('<path d="M4 32 L14 22 V28.5 H25 V35.5 H14 V42 Z"/>'
                                  '<path d="M60 32 L50 22 V28.5 H39 V35.5 H50 V42 Z"/>'
                                  '<rect x="28.5" y="10" width="7" height="44" rx="2"/>')), (32, 32))
SHAPES["row-resize"] = (svg('<g transform="rotate(90 32 32)">' + SHAPES["col-resize"][0].split("</defs>", 1)[1]
                            .rsplit("</svg>", 1)[0] + "</g>"), (32, 32))
SHAPES["not-allowed"] = (svg(f'<circle cx="32" cy="32" r="20" fill="none" stroke="#05070b" stroke-width="12"/>'
                             f'<circle cx="32" cy="32" r="20" fill="none" stroke="{RED[2]}" stroke-width="10" opacity="0.5" filter="url(#glow)"/>'
                             f'<circle cx="32" cy="32" r="20" fill="none" stroke="url(#redrim)" stroke-width="8"/>'
                             f'<path d="M18 46 L46 18" stroke="#05070b" stroke-width="12" stroke-linecap="round"/>'
                             f'<path d="M18 46 L46 18" stroke="url(#redrim)" stroke-width="8" stroke-linecap="round"/>'), (32, 32))
SHAPES["X-cursor"] = (svg(glass('<path d="M12 18 L18 12 L32 26 L46 12 L52 18 L38 32 L52 46 L46 52 L32 38 L18 52 L12 46 '
                                'L26 32 Z"/>', rim="url(#redrim)", glowc=RED[2])), (32, 32))
SHAPES["pirate"] = SHAPES["X-cursor"]
SHAPES["pencil"] = (svg(glass('<path d="M6 58 L9 45 L45 9 L55 19 L19 55 Z"/>') +
                        '<path d="M6 58 L9 45 L19 55 Z" fill="#e6edf7"/><path d="M6 58 L7.4 52 L12 56.6 Z" fill="#05070b"/>'
                        f'<path d="M40 14 L50 24" stroke="{CYAN[0]}" stroke-width="2"/>'), (6, 58))
for name, glyph in (("zoom-in", "M19 26 H33 M26 19 V33"), ("zoom-out", "M19 26 H33")):
    SHAPES[name] = (svg(glass('<path d="M36 42 L42 36 L58 52 L52 58 Z"/>') +
                        glass('<circle cx="26" cy="26" r="17"/>') +
                        f'<circle cx="26" cy="26" r="12" fill="#0c0f16" opacity="0.6"/>'
                        f'<path d="{glyph}" stroke="#ffffff" stroke-width="4" stroke-linecap="round"/>'), (26, 26))

# hands (glass): pointing, open, closed
HAND = ('<rect x="22" y="5" width="10" height="32" rx="5"/>'
        '<rect x="30.5" y="23" width="9.5" height="16" rx="4.75"/>'
        '<rect x="38.5" y="26" width="9" height="15" rx="4.5"/>'
        '<rect x="46" y="29" width="8" height="14" rx="4"/>'
        '<rect x="20" y="29" width="34" height="25" rx="9"/>'
        '<rect x="7" y="34" width="20" height="9.5" rx="4.75" transform="rotate(32 17 39)"/>'
        '<rect x="24" y="49" width="24" height="10" rx="3"/>')
SHAPES["pointer"] = (svg(glass(HAND)), (27, 5))
OPEN = ('<rect x="17" y="9" width="8" height="26" rx="4"/><rect x="26" y="5" width="8.5" height="28" rx="4.25"/>'
        '<rect x="35.5" y="7" width="8.5" height="27" rx="4.25"/><rect x="45" y="13" width="8" height="23" rx="4"/>'
        '<rect x="16" y="27" width="37" height="25" rx="10"/>'
        '<rect x="3" y="31" width="19" height="9" rx="4.5" transform="rotate(38 12 35)"/>'
        '<rect x="22" y="47" width="25" height="10" rx="3"/>')
SHAPES["grab"] = (svg(glass(OPEN)), (32, 30))
FIST = ('<rect x="16" y="20" width="9" height="16" rx="4.5"/><rect x="24.5" y="17" width="9.5" height="17" rx="4.75"/>'
        '<rect x="33.5" y="18" width="9.5" height="16" rx="4.75"/><rect x="42.5" y="21" width="8.5" height="14" rx="4.25"/>'
        '<rect x="15" y="27" width="36" height="25" rx="10"/>'
        '<rect x="10" y="33" width="17" height="9" rx="4.5" transform="rotate(20 18 37)"/>'
        '<rect x="22" y="47" width="25" height="10" rx="3"/>')
SHAPES["grabbing"] = (svg(glass(FIST)), (32, 32))

# animated: busy = the A in a spinning ring, working = pointer + small spinner
FRAMES = 12
DELAY = 60


def anim_wait(i):
    return svg(arch((32, 13), 34, 0) + spinner(32, 32, 26, i / FRAMES, 3.6))


def anim_progress(i):
    return svg(POINTER + f'<circle cx="47" cy="47" r="12.5" fill="#05070b" opacity="0.85"/>' +
               spinner(47, 47, 9, i / FRAMES, 3.4))


# names: base file -> aliases (links). Covers the old ArchCursorTheme names and the modern set.
ALIASES = {
    "default": ["left_ptr", "top_left_arrow", "left-arrow"],
    "right-arrow": ["arrow", "right_ptr", "draft_large", "draft_small"],
    "up-arrow": ["center_ptr"],
    "pointer": ["hand", "hand1", "hand2", "pointing_hand", "e29285e634086352946a0e7090d73106",
                "9d800788f1b08800ae810202380a0822"],
    "grab": ["openhand", "5aca4d189052212118709018842178c0"],
    "grabbing": ["closedhand", "dnd_no_drop", "208530c400c041818281048008011002"],
    "text": ["xterm", "ibeam"],
    "vertical-text": ["048008013003cff3c00c801001200000"],
    "help": ["question_arrow", "whats_this", "dnd-ask", "left_ptr_help", "5c6cd98b3f3ebcb1f9c7f1c204630408",
             "d9ce0ab605698f320427677b458ad60b"],
    "copy": ["dnd-copy", "08ffe1cb5fe6fc01f906f1c063814ccf", "1081e37283d90000800003c07f3ef6bf",
             "6407b0e94181790501fd1e167b474872"],
    "alias": ["dnd-link", "link", "0876e1c15ff2fc01f906f1c363074c0f", "3085a0e285430894940527032f8b26df",
              "640fb0e74195791501fd1ed57b41487f"],
    "move": ["dnd-move", "4498f0e0c1937ffe01fd06f973665830", "9081237383d90e509aa00f00170e968f"],
    "context-menu": ["08ffe1e65f80fcfdf9fff11263e74c48"],
    "no-drop": ["dnd-none", "03b6e0fcb3499374a867c041f52298f0", "03b6e0fcb3499374a867d041f52298f0"],
    "not-allowed": ["forbidden", "circle", "crossed_circle"],
    "all-scroll": ["fleur", "size_all", "plus"],
    "cell": [],
    "crosshair": ["cross", "tcross", "cross_reverse", "diamond_cross"],
    "ew-resize": ["sb_h_double_arrow", "h_double_arrow", "size_hor", "e-resize", "w-resize", "left_side",
                  "right_side", "028006030e0e7ebffc7f7070c0600140"],
    "ns-resize": ["sb_v_double_arrow", "v_double_arrow", "size_ver", "n-resize", "s-resize", "top_side",
                  "bottom_side", "00008160000006810000408080010102"],
    "nwse-resize": ["size_fdiag", "bd_double_arrow", "nw-resize", "se-resize", "top_left_corner",
                    "bottom_right_corner", "c7088f0f3e6c8088236ef8e1e3e70000"],
    "nesw-resize": ["size_bdiag", "fd_double_arrow", "ne-resize", "sw-resize", "top_right_corner",
                    "bottom_left_corner", "fcf1c3c7cd4491d801f1e1c78f100000"],
    "col-resize": ["split_h", "14fef782d02440884392942c11205230"],
    "row-resize": ["split_v", "2870a09082c103050810ffdffffe0204"],
    "pencil": [],
    "pirate": [],
    "X-cursor": ["X_cursor"],
    "zoom-in": ["f41c0e382c94c0958e07017e42b00462"],
    "zoom-out": ["f41c0e382c97c0938e07017e42800402"],
    "wait": ["watch", "0426c94ea35c87780ff01dc239897213"],
    "progress": ["left_ptr_watch", "half-busy", "08e8e1c95fe2fc01f976f1e063a24ccd",
                 "3ecb610c1bf2410f44200f48c40d3599", "9116a3ea924ed2162ecab71ba103b17f"],
}


def render(svg_text, size, tmp):
    p = os.path.join(tmp, "c.svg"); open(p, "w").write(svg_text)
    o = os.path.join(tmp, "c.png")
    subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size), p, "-o", o], check=True)
    return np.asarray(Image.open(o).convert("RGBA")).astype(np.float32) / 255


def recolour(img, shift):
    if shift is None:
        return img
    rgb, _ = shift.array(img[..., :3])
    return np.concatenate([np.clip(rgb, 0, 1), img[..., 3:]], -1)


def xcursor(images):
    """images: list of (nominal, w, h, xhot, yhot, delay, rgba float array). Returns Xcursor bytes."""
    n = len(images)
    hdr = struct.pack("<4sIII", b"Xcur", 16, 0x10000, n)
    pos = 16 + 12 * n
    toc, chunks = b"", b""
    for nom, w, h, xh, yh, dl, a in images:
        toc += struct.pack("<III", 0xFFFD0002, nom, pos)
        al = a[..., 3:4]
        pm = np.concatenate([a[..., :3] * al, al], -1)
        px = (np.clip(pm, 0, 1) * 255 + 0.5).astype(np.uint32)
        argb = (px[..., 3] << 24) | (px[..., 0] << 16) | (px[..., 1] << 8) | px[..., 2]
        body = struct.pack("<IIIIIIIII", 36, 0xFFFD0002, nom, 1, w, h, xh, yh, dl) + argb.astype("<u4").tobytes()
        chunks += body
        pos += len(body)
    return hdr + toc + chunks


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    variant = sys.argv[2] if len(sys.argv) > 2 else "cyan"
    shift = None
    name = "Kenny-Glow-Cursors"
    if variant != "cyan":
        sys.path.insert(0, HERE)
        import make_variant as mv
        v = mv.VARIANTS[variant]
        shift = mv.HueShift(*v[2:])
        name = f"Kenny-Glow-{v[0]}-Cursors"
    root = os.path.join(out, name)
    cur = os.path.join(root, "cursors")
    shutil.rmtree(root, ignore_errors=True)
    os.makedirs(cur)
    tmp = tempfile.mkdtemp()
    try:
        def build(base, frames_fn, hot, nframes=1, delay=0):
            imgs = []
            for size in SIZES:
                k = size / G
                for i in range(nframes):
                    a = recolour(render(frames_fn(i), size, tmp), shift)
                    imgs.append((size, size, size, round(hot[0] * k), round(hot[1] * k), delay, a))
            open(os.path.join(cur, base), "wb").write(xcursor(imgs))

        for base, (s, hot) in SHAPES.items():
            build(base, lambda i, s=s: s, hot)
        build("wait", anim_wait, (32, 32), FRAMES, DELAY)
        build("progress", anim_progress, HOT_POINTER, FRAMES, DELAY)
        for base, names in ALIASES.items():
            for n in names:
                if n != base and not os.path.exists(os.path.join(cur, n)):
                    os.symlink(base, os.path.join(cur, n))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    label = "Kenny Glow" + ("" if variant == "cyan" else f" {variant.title()}")
    for f in ("index.theme", "cursor.theme"):
        open(os.path.join(root, f), "w").write(f"[Icon Theme]\nName={label} Cursors\n"
                                               f"Comment=Crystal Arch A pointer with Kenny Glow glass cursors\n")
    print(f"wrote {root} ({len(os.listdir(cur))} cursor names)")


if __name__ == "__main__":
    main()
