"""Jeff's Steam art -> Kenny Glow glass, drawn like the Games controller (gen_nm_icons.glass):
the art supplies only the shapes (outline, inner rings, grooves); body, gloss, rims and glow are
the theme's. Usage: steam_glass.py SRC.png OUT.png [MARGIN]   (launcher 0.10, tray 0.05)"""
import sys, numpy as np, cv2
from PIL import Image

# yellow palette: rim start, rim end, glow, highlight
PAL = ("#fff35c", "#ffc21a", "#ffe040", "#fffbd0")
hx = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255  # noqa: E731
mix = lambda c1, c2, t: hx(c1) * (1 - t) + hx(c2) * t  # noqa: E731
A, B, G, H = (hx(c) for c in PAL)

src = np.asarray(Image.open(sys.argv[1]).convert("RGBA")).astype(np.float32) / 255
rgb, al = src[..., :3], src[..., 3]
r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
v = rgb.max(-1)
green = np.clip((g - np.maximum(r, b)) / np.maximum(v, 1e-6), 0, 1)

# shapes from the art
bright = ((v > 0.30) & (al > 0.5)).astype(np.uint8)
bright = cv2.morphologyEx(bright, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
cnts, _ = cv2.findContours(bright, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
cnts = [c for c in cnts if cv2.contourArea(c) > 2000]
x, y, w, h = cv2.boundingRect(np.vstack(cnts))
solid = np.zeros(bright.shape, np.uint8); cv2.drawContours(solid, cnts, -1, 255, -1)
rimm = ((green > 0.45) & (v > 0.35) & (solid > 0)).astype(np.uint8) * 255      # every green outline
groove = ((v < 0.28) & (green < 0.45) & (solid > 0)).astype(np.uint8) * 255   # the dark gaps

# square canvas, 1024 px, shape centred with room for the glow
S = 1024
m = float(sys.argv[3]) if len(sys.argv) > 3 else 0.10   # margin around the shape (tray: smaller)
k = S * (1 - 2 * m) / max(w, h)
M = np.float32([[k, 0, (S - w * k) / 2 - x * k], [0, k, (S - h * k) / 2 - y * k]])
warp = lambda im: cv2.warpAffine(im, M, (S, S), flags=cv2.INTER_LINEAR).astype(np.float32) / 255  # noqa: E731
solid, rimm, groove = warp(solid), warp(rimm), warp(groove)
f = S / 128.0                                   # controller units -> pixels

# rims as thick as the controller's (4 units), straddling the art's outlines
thick = max(1, int(round(2.6 * f / 2)))
ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * thick + 1, 2 * thick + 1))
rim = cv2.dilate(rimm, ker) * solid
rim = cv2.GaussianBlur(rim, (0, 0), 0.8)
dark_edge = np.clip(cv2.dilate(rim, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))) - rim, 0, 1) * solid

yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
ys, xs = np.nonzero(solid > 0.5); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
u = (xx - x0) / (x1 - x0); t = (yy - y0) / (y1 - y0)

def ramp(tt, stops):
    out = np.zeros(tt.shape + (3,), np.float32)
    tt = np.clip(tt, 0, 1)
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        kk = np.clip((tt - t0) / max(t1 - t0, 1e-6), 0, 1)[..., None]
        out = np.where(((tt >= t0) & (tt <= t1))[..., None], c0 * (1 - kk) + c1 * kk, out)
    return out

# body: the controller's radial glass, tinted yellow
d = np.sqrt((u - 0.38) ** 2 + (t - 0.28) ** 2) / 0.85
col = ramp(d, [(0, mix("#3a4356", PAL[2], 0.22)), (0.55, mix("#1f2533", PAL[1], 0.12)), (1, hx("#0c0f16"))])
col = col * (1 - 0.55 * groove[..., None])                       # grooves sit deeper
ug = np.clip(1 - (1 - t) / 0.45, 0, 1) ** 1.6 * 0.5               # underglow from the bottom
col = col + (G - col) * ug[..., None]
gl = np.where(t < 0.42, 0.55 + (0.14 - 0.55) * t / 0.42, np.where(t < 0.47, 0.14 * (0.47 - t) / 0.05, 0))
col = col + (1 - col) * (gl * (1 - groove))[..., None]            # gloss on the upper part
# metallic rim gradient (diagonal), as in the theme's #rim
rg = ramp((u + t) / 2, [(0, mix(PAL[0], "#ffffff", 0.7)), (0.18, A), (0.4, mix(PAL[1], "#000000", 0.25)),
                         (0.55, mix(PAL[0], "#ffffff", 0.45)), (0.75, B), (1, mix(PAL[1], "#000000", 0.4))])
col = col * (1 - 0.7 * dark_edge[..., None])
col = col * (1 - rim[..., None]) + rg * rim[..., None]

# outside: drop shadow + soft coloured glow (the controller's, scaled)
sh = cv2.GaussianBlur(np.roll(solid, int(4 * f), axis=0), (0, 0), 3.5 * f) * 0.45
edge = np.clip(cv2.dilate(solid, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(7 * f) | 1,) * 2)) - solid, 0, 1)
glow = np.clip(cv2.GaussianBlur(edge, (0, 0), 4 * f) * 0.45 * 1.4, 0, 0.5)
ga = glow + sh * (1 - glow)
gc = (G * glow[..., None]) / np.maximum(ga[..., None], 1e-4)
oa = solid + ga * (1 - solid)
oc = (col * solid[..., None] + gc * (ga * (1 - solid))[..., None]) / np.maximum(oa[..., None], 1e-4)
Image.fromarray((np.dstack([np.clip(oc, 0, 1), oa]) * 255).round().astype(np.uint8), "RGBA").save(sys.argv[2])
