"""Bright Denim recolour for a raster icon: cyan -> royal/denim blue by brightness (like the Firefox
globe), keeping highlights near white so the icon stays as bright as the cyan original."""
import sys, numpy as np
from PIL import Image
im = np.asarray(Image.open(sys.argv[1]).convert("RGBA")).astype(np.float32) / 255
rgb, al = im[..., :3], im[..., 3]
mx, mn = rgb.max(-1), rgb.min(-1); d = mx - mn
s = np.where(mx > 0, d / np.maximum(mx, 1e-6), 0); v = mx
r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]; dd = np.maximum(d, 1e-6)
h = np.where(mx == r, ((g - b) / dd) % 6, np.where(mx == g, (b - r) / dd + 2, (r - g) / dd + 4)) * 60
h = np.where(d > 0, h, 0)
w = np.clip((h - 160) / 8, 0, 1) * np.clip((232 - h) / 6, 0, 1) * np.clip((s - 0.24) / 0.16, 0, 1)
# perceived lightness of the original drives the ramp, so bright cyan stays bright
L = 0.30 * r + 0.59 * g + 0.11 * b
t = np.clip((L - 0.05) / 0.85, 0, 1) ** 0.85
stops = [(0.0, "#040d2e"), (0.25, "#0b2f8a"), (0.50, "#1957d6"), (0.70, "#2f7cf5"),
         (0.86, "#6aa8ff"), (1.0, "#e4f0ff")]
out = np.zeros_like(rgb)
for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
    c0 = np.array([int(c0[i:i+2], 16) for i in (1, 3, 5)]) / 255
    c1 = np.array([int(c1[i:i+2], 16) for i in (1, 3, 5)]) / 255
    k = np.clip((t - t0) / (t1 - t0), 0, 1)[..., None]
    out = np.where(((t >= t0) & (t <= t1))[..., None], c0 * (1 - k) + c1 * k, out)
# keep some of the original saturation detail: less-saturated cyan gets a softer blue
sat_mix = np.clip(s / 0.6, 0.35, 1)[..., None]
grey = L[..., None].repeat(3, -1)
out = grey * (1 - sat_mix) + out * sat_mix
res = rgb + (out - rgb) * w[..., None]
Image.fromarray((np.dstack([np.clip(res, 0, 1), al]) * 255 + 0.5).astype(np.uint8), "RGBA").save(sys.argv[2])
