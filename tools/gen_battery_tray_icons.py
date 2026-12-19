#!/usr/bin/env python3
"""Icons for kenny-battery-tray (Cairo-Tray's battery item): the Kenny Glow battery gauge from the
dock (gen_dock_gauges.py) with a glass badge in the shared tray badge spot.

Usage (from the repo root): python3 tools/gen_battery_tray_icons.py [THEME_DIR]  (default Kenny-Glow)
  writes THEME_DIR/scalable/status/:
    kenny-battery-0 .. kenny-battery-100   on battery: badge with the exact percentage, rim cyan from
                                            50%, amber at 30-49%, red below 30%
    kenny-battery-charging-0 .. -100        plugged in (by tens): badge with the charge bolt
    kenny-battery-missing                   no battery
They're SVG, so Cairo-Dock draws them sharp at any size. Run tools/make_variant.py denim afterwards.
"""
import os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CYAN = ("#5ef2ff", "#2f7bff"); AMBER = ("#ffd166", "#ff7a3d"); RED = ("#ff8a95", "#e02a3d")
CX, CY, BR = 100, 100, 23
SHIFT = -9          # battery moved left so the badge sits beside it


def inner(svg_text, prefix):
    """The gauge SVG's content with its ids prefixed, ready to nest in another SVG."""
    body = svg_text.split(">", 1)[1].rsplit("</svg>", 1)[0]
    body = re.sub(r'id="([^"]+)"', lambda m: f'id="{prefix}{m.group(1)}"', body)
    body = re.sub(r'url\(#([^)]+)\)', lambda m: f'url(#{prefix}{m.group(1)})', body)
    body = re.sub(r'href="#([^"]+)"', lambda m: f'href="#{prefix}{m.group(1)}"', body)
    return body


def badge(glyph, a, b):
    cx, cy, r = CX, CY, BR
    return f'''<defs>
<radialGradient id="bglow" cx="0.5" cy="0.5" r="0.5"><stop offset="0.62" stop-color="{a}" stop-opacity="0.55"/><stop offset="1" stop-color="{a}" stop-opacity="0"/></radialGradient>
<linearGradient id="bbody" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2b3140"/><stop offset="1" stop-color="#0c0f16"/></linearGradient>
<linearGradient id="bgloss" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity="0.35"/><stop offset="0.5" stop-color="#ffffff" stop-opacity="0.05"/><stop offset="0.52" stop-color="#ffffff" stop-opacity="0"/></linearGradient>
<linearGradient id="brim" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="0.25" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>
<linearGradient id="bbolt" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fffbd0"/><stop offset="0.5" stop-color="#ffe94d"/><stop offset="1" stop-color="#ffb000"/></linearGradient>
</defs>
<circle cx="{cx}" cy="{cy}" r="{r * 1.35:.1f}" fill="url(#bglow)"/>
<circle cx="{cx}" cy="{cy}" r="{r * 1.095:.1f}" fill="#05070b"/>
<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#bbody)"/>
<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#bgloss)"/>
<circle cx="{cx}" cy="{cy}" r="{r * 0.932:.1f}" fill="none" stroke="url(#brim)" stroke-width="{r * 0.135:.1f}"/>
{glyph}'''


def bolt():
    p = f"M{CX + 3} {CY - 15} L{CX - 9} {CY + 2} H{CX - 1} L{CX - 4} {CY + 15} L{CX + 9} {CY - 3} H{CX + 1} Z"
    return (f'<path d="{p}" fill="#05070b" stroke="#05070b" stroke-width="4" stroke-linejoin="round"/>'
            f'<path d="{p}" fill="url(#bbolt)"/>')


def number(n):
    t = str(n)
    fs = {1: 24, 2: 21, 3: 15.5}[len(t)]
    y = CY + fs * 0.36
    common = f'x="{CX}" y="{y:.1f}" font-family="DejaVu Sans, Sans" font-weight="bold" font-size="{fs}" text-anchor="middle"'
    return (f'<text {common} fill="none" stroke="#05070b" stroke-width="3.2" stroke-linejoin="round">{t}</text>'
            f'<text {common} fill="#ffffff">{t}</text>')


def icon(gauge_svg, badge_svg=""):
    return ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 128 128">'
            f'<g transform="translate({SHIFT} 0)">{inner(gauge_svg, "g")}</g>{badge_svg}</svg>\n')


def main():
    theme = sys.argv[1] if len(sys.argv) > 1 else "Kenny-Glow"
    tmp = tempfile.mkdtemp()
    subprocess.run([sys.executable, os.path.join(HERE, "gen_dock_gauges.py"), tmp], check=True, capture_output=True)
    g = os.path.join(tmp, "gauges", "Kenny-Glow-Battery")
    gauges = {i: open(os.path.join(g, f"{i}.svg")).read() for i in range(11)}
    out = os.path.join(theme, "scalable", "status")
    os.makedirs(out, exist_ok=True)
    for p in range(101):
        cols = CYAN if p >= 50 else (AMBER if p >= 30 else RED)
        open(os.path.join(out, f"kenny-battery-{p}.svg"), "w").write(
            icon(gauges[round(p / 10)], badge(number(p), *cols)))
    for i in range(11):
        open(os.path.join(out, f"kenny-battery-charging-{i * 10}.svg"), "w").write(
            icon(gauges[i], badge(bolt(), *CYAN)))
    open(os.path.join(out, "kenny-battery-missing.svg"), "w").write(
        icon(open(os.path.join(g, "undef.svg")).read()))
    print(f"wrote 113 battery tray icons to {out}")


if __name__ == "__main__":
    main()
