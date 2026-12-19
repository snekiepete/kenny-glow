"""The standard Kenny Glow tray badge, shared by every tray icon generator.

A dark glass orb with a glowing rim, sitting in the lower-right corner of a 128x128 icon picture,
with a white symbol or number inside. Cairo-Tray draws an item's picture a little inside the icon,
so the orb is radius 28 here (it matches the Wi-Fi badge Cairo-Tray draws over the whole icon).

Rim colours (what they mean, everywhere):
  OK     theme colour (cyan; the denim theme recolours it to denim): fine, on, plugged in
  ATTN   amber: needs attention (battery getting low, colour-blind "updates" version)
  BAD    red: a problem, off, updates waiting (Arch-Update keeps red), battery very low
  IDLE   grey: off / not in use
Use: defs, body = badge("check", OK); put defs inside <defs> (or use badge_svg(), which wraps it).
"""

OK = ("#5ef2ff", "#2f7bff")
ATTN = ("#ffd166", "#ff7a3d")
BAD = ("#ff8a95", "#e02a3d")
IDLE = ("#c8d0dc", "#5a6478")

# NVIDIA's eye mark (outline from Simple Icons, CC0), fitted to the badge
NVIDIA_D = "M 96.57,96.4 L 96.57,94.79 A 7.88,7.88 0 0,1 97.04,94.77 C 101.46,94.63 104.35,98.56 104.35,98.56 C 104.35,98.56 101.23,102.9 97.88,102.9 A 4.16,4.16 0 0,1 96.58,102.69 L 96.58,97.8 C 98.3,98.01 98.64,98.76 99.67,100.48 L 101.96,98.55 C 101.96,98.55 100.28,96.36 97.46,96.36 A 6.75,6.75 0 0,0 96.57,96.4 M 96.57,91.07 L 96.57,93.48 L 97.04,93.45 C 103.17,93.24 107.18,98.47 107.18,98.47 C 107.18,98.47 102.59,104.06 97.81,104.06 A 7.31,7.31 0 0,1 96.58,103.95 L 96.58,105.44 C 96.91,105.48 97.26,105.51 97.6,105.51 C 102.05,105.51 105.27,103.23 108.39,100.55 C 108.91,100.97 111.03,101.97 111.46,102.41 C 108.5,104.89 101.6,106.89 97.68,106.89 C 97.3,106.89 96.94,106.87 96.59,106.83 L 96.59,108.93 L 113.5,108.93 L 113.5,91.07 L 96.57,91.07 M 96.57,102.69 L 96.57,103.96 C 92.45,103.22 91.31,98.94 91.31,98.94 C 91.31,98.94 93.29,96.76 96.57,96.4 L 96.57,97.79 L 96.56,97.79 C 94.84,97.58 93.49,99.19 93.49,99.19 C 93.49,99.19 94.25,101.9 96.57,102.69 M 89.26,98.76 C 89.26,98.76 91.7,95.17 96.58,94.79 L 96.58,93.48 C 91.17,93.91 86.5,98.48 86.5,98.48 C 86.5,98.48 89.14,106.14 96.57,106.83 L 96.57,105.44 C 91.12,104.77 89.26,98.76 89.26,98.76"

# designed at centre 100,100 radius 23, then scaled to the standard spot
_CX, _CY, _R = 100, 100, 23
CENTRE, RADIUS = 97, 28
_K = RADIUS / _R
FONT = "DejaVu Sans, Sans"


def _glyph(kind, value=None):
    cx, cy = _CX, _CY
    W = 'stroke-linecap="round" stroke-linejoin="round" fill="none"'

    def line(d, w=4.6):
        return (f'<path d="{d}" stroke="#05070b" stroke-width="{w + 3.4:.1f}" {W}/>'
                f'<path d="{d}" stroke="#ffffff" stroke-width="{w}" {W}/>')

    if kind == "check":
        return line(f"M{cx - 10} {cy + 1} L{cx - 3} {cy + 8} L{cx + 11} {cy - 7}")
    if kind == "arrow":
        return line(f"M{cx} {cy - 11} L{cx} {cy + 9} M{cx - 9} {cy + 1} L{cx} {cy + 10} L{cx + 9} {cy + 1}")
    if kind == "x":
        return line(f"M{cx - 8} {cy - 8} L{cx + 8} {cy + 8} M{cx + 8} {cy - 8} L{cx - 8} {cy + 8}")
    if kind == "bolt":
        p = f"M{cx + 3} {cy - 15} L{cx - 9} {cy + 2} H{cx - 1} L{cx - 4} {cy + 15} L{cx + 9} {cy - 3} H{cx + 1} Z"
        return (f'<path d="{p}" fill="#05070b" stroke="#05070b" stroke-width="4" stroke-linejoin="round"/>'
                f'<path d="{p}" fill="url(#kb-bolt)"/>')
    if kind in ("chip", "chip-off"):
        body = (f'<rect x="{cx - 8}" y="{cy - 8}" width="16" height="16" rx="2.5"/>'
                f'<path d="M{cx - 4} {cy - 8} V{cy - 12.5} M{cx + 4} {cy - 8} V{cy - 12.5} '
                f'M{cx - 4} {cy + 8} V{cy + 12.5} M{cx + 4} {cy + 8} V{cy + 12.5} '
                f'M{cx - 8} {cy - 4} H{cx - 12.5} M{cx - 8} {cy + 4} H{cx - 12.5} '
                f'M{cx + 8} {cy - 4} H{cx + 12.5} M{cx + 8} {cy + 4} H{cx + 12.5}"/>')
        out = (f'<g stroke="#05070b" stroke-width="6" {W}>{body}</g>'
               f'<g stroke="#ffffff" stroke-width="2.8" {W}>{body}</g>'
               f'<rect x="{cx - 3.5}" y="{cy - 3.5}" width="7" height="7" rx="1" fill="#ffffff"/>')
        if kind == "chip-off":
            out += line(f"M{cx - 13} {cy + 13} L{cx + 13} {cy - 13}", 3.6)
        return out
    if kind in ("nvidia", "nvidia-off"):
        fill = "url(#kb-nv)" if kind == "nvidia" else "#8a93a6"
        out = (f'<path d="{NVIDIA_D}" fill="#05070b" stroke="#05070b" stroke-width="3" stroke-linejoin="round"/>'
               f'<path d="{NVIDIA_D}" fill="{fill}"/>')
        if kind == "nvidia-off":
            out += line(f"M{cx - 13} {cy + 13} L{cx + 13} {cy - 13}", 3.6)
        return out
    if kind == "text":
        t = str(value)
        fs = {1: 24, 2: 21, 3: 15.5}.get(len(t), 13)
        y = cy + fs * 0.36
        c = f'x="{cx}" y="{y:.1f}" font-family="{FONT}" font-weight="bold" font-size="{fs}" text-anchor="middle"'
        return (f'<text {c} fill="none" stroke="#05070b" stroke-width="3.2" stroke-linejoin="round">{t}</text>'
                f'<text {c} fill="#ffffff">{t}</text>')
    raise ValueError(kind)


def badge(kind, colours=OK, value=None):
    """(defs, body) for one badge. kind: check, arrow, x, bolt, chip, chip-off, nvidia, nvidia-off,
    text (value=...)."""
    a, b = colours
    cx, cy, r = _CX, _CY, _R
    defs = (f'<radialGradient id="kb-glow" cx="0.5" cy="0.5" r="0.5"><stop offset="0.62" stop-color="{a}" stop-opacity="0.55"/>'
            f'<stop offset="1" stop-color="{a}" stop-opacity="0"/></radialGradient>'
            '<linearGradient id="kb-body" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2b3140"/>'
            '<stop offset="1" stop-color="#0c0f16"/></linearGradient>'
            '<linearGradient id="kb-gloss" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity="0.35"/>'
            '<stop offset="0.5" stop-color="#ffffff" stop-opacity="0.05"/><stop offset="0.52" stop-color="#ffffff" stop-opacity="0"/></linearGradient>'
            f'<linearGradient id="kb-rim" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/>'
            f'<stop offset="0.25" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'
            '<linearGradient id="kb-bolt" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fffbd0"/>'
            '<stop offset="0.5" stop-color="#ffe94d"/><stop offset="1" stop-color="#ffb000"/></linearGradient>'
            '<linearGradient id="kb-nv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b8f04a"/>'
            '<stop offset="0.5" stop-color="#76b900"/><stop offset="1" stop-color="#4f8000"/></linearGradient>')
    body = (f'<g transform="translate({CENTRE} {CENTRE}) scale({_K:.4f}) translate(-{_CX} -{_CY})">'
            f'<circle cx="{cx}" cy="{cy}" r="{r * 1.35:.1f}" fill="url(#kb-glow)"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r * 1.095:.1f}" fill="#05070b"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#kb-body)"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#kb-gloss)"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r * 0.932:.1f}" fill="none" stroke="url(#kb-rim)" stroke-width="{r * 0.135:.1f}"/>'
            + _glyph(kind, value) + '</g>')
    return defs, body


def badge_svg(kind, colours=OK, value=None):
    """The badge alone as SVG markup to append inside an icon's <svg> (with its own <defs>)."""
    d, b = badge(kind, colours, value)
    return f"<defs>{d}</defs>{b}"
