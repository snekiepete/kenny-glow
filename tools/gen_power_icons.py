#!/usr/bin/env python3
"""Kenny Glow battery icons for xfce4-power-manager's tray icon, made from the Cairo-Dock
Kenny Glow battery gauge (gen_dock_gauges.py) and the charge bolt.

Usage (from the repo root): python3 tools/gen_power_icons.py [THEME_DIR]   (default Kenny-Glow-Cyan)
  writes PNGs to THEME_DIR/<size>x<size>/status/:
    battery-level-{0,10,...,100}-symbolic.png, battery-level-{N}-charging-symbolic.png,
    battery-level-100-charged-symbolic.png, battery-missing-symbolic.png, ac-adapter(-symbolic).png
  Plugged in (charging or charged): a glass badge with the charge bolt. On battery: a glass badge
  with the charge level (in the 10% steps the power manager reports), its rim cyan from 50%,
  amber at 30-40% and red at 20% and below. Same badge spot and style as Arch-Update and Wi-Fi.
  They're PNGs on purpose: GTK repaints SVG icons whose names end in "-symbolic" in one flat colour,
  but leaves PNGs as they are, so the glass and glow survive.
Then run tools/make_variant.py denim to refresh Kenny-Glow-Denim.
"""
import os, subprocess, sys, tempfile
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SIZES = (16, 22, 24, 32, 48, 64, 96, 128)
R = 512   # render size, scaled down per size


def render(svg, tmp, name):
    o = os.path.join(tmp, name + ".png")
    subprocess.run(["rsvg-convert", "-w", str(R), "-h", str(R), svg, "-o", o], check=True)
    return Image.open(o).convert("RGBA")


CYAN = ("#5ef2ff", "#2f7bff"); AMBER = ("#ffd166", "#ff7a3d"); RED = ("#ff8a95", "#e02a3d")
CX, CY, BR = 100, 100, 23        # the shared tray badge spot (128 grid)
FONT = "DejaVu Sans"


def badge_svg(glyph, a, b):
    cx, cy, r = CX, CY, BR
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128"><defs>
<radialGradient id="bglow" cx="0.5" cy="0.5" r="0.5"><stop offset="0.62" stop-color="{a}" stop-opacity="0.55"/><stop offset="1" stop-color="{a}" stop-opacity="0"/></radialGradient>
<linearGradient id="bbody" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2b3140"/><stop offset="1" stop-color="#0c0f16"/></linearGradient>
<linearGradient id="bgloss" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity="0.35"/><stop offset="0.5" stop-color="#ffffff" stop-opacity="0.05"/><stop offset="0.52" stop-color="#ffffff" stop-opacity="0"/></linearGradient>
<linearGradient id="brim" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="0.25" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>
<linearGradient id="bolt" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fffbd0"/><stop offset="0.5" stop-color="#ffe94d"/><stop offset="1" stop-color="#ffb000"/></linearGradient>
</defs>
<circle cx="{cx}" cy="{cy}" r="{r * 1.35:.1f}" fill="url(#bglow)"/>
<circle cx="{cx}" cy="{cy}" r="{r * 1.095:.1f}" fill="#05070b"/>
<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#bbody)"/>
<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#bgloss)"/>
<circle cx="{cx}" cy="{cy}" r="{r * 0.932:.1f}" fill="none" stroke="url(#brim)" stroke-width="{r * 0.135:.1f}"/>
{glyph}</svg>'''


def bolt_glyph():
    p = f"M{CX + 3} {CY - 15} L{CX - 9} {CY + 2} H{CX - 1} L{CX - 4} {CY + 15} L{CX + 9} {CY - 3} H{CX + 1} Z"
    return (f'<path d="{p}" fill="#05070b" stroke="#05070b" stroke-width="4" stroke-linejoin="round"/>'
            f'<path d="{p}" fill="url(#bolt)"/>')


def number_glyph(n):
    t = str(n)
    fs = {1: 24, 2: 21, 3: 15.5}[len(t)]
    y = CY + fs * 0.36
    return (f'<text x="{CX}" y="{y:.1f}" font-family="{FONT}" font-weight="bold" font-size="{fs}" text-anchor="middle" '
            f'fill="none" stroke="#05070b" stroke-width="3.2" stroke-linejoin="round">{t}</text>'
            f'<text x="{CX}" y="{y:.1f}" font-family="{FONT}" font-weight="bold" font-size="{fs}" text-anchor="middle" '
            f'fill="#ffffff">{t}</text>')


def svg_png(svg_text, tmp, name):
    p = os.path.join(tmp, name + ".svg"); open(p, "w").write(svg_text)
    return render(p, tmp, name)


def shifted(battery):
    """The battery, moved a little left so the badge sits beside it."""
    im = Image.new("RGBA", battery.size)
    im.alpha_composite(battery, (-int(R * 0.07), 0))
    return im


def with_badge(battery, badge):
    im = shifted(battery)
    im.alpha_composite(badge)
    return im


def main():
    theme = sys.argv[1] if len(sys.argv) > 1 else "Kenny-Glow-Cyan"
    tmp = tempfile.mkdtemp()
    subprocess.run([sys.executable, os.path.join(HERE, "gen_dock_gauges.py"), tmp], check=True,
                   capture_output=True)
    g = os.path.join(tmp, "gauges", "Kenny-Glow-Cyan-Battery")
    bolt = render(os.path.join(tmp, "kenny-glow-charge.svg"), tmp, "bolt")
    plugged = svg_png(badge_svg(bolt_glyph(), *CYAN), tmp, "plugged")
    icons = {}
    bats = {}
    for i in range(11):
        n = i * 10
        bats[n] = bat = render(os.path.join(g, f"{i}.svg"), tmp, f"b{i}")
        cols = CYAN if n >= 50 else (AMBER if n >= 30 else RED)
        icons[f"battery-level-{n}-symbolic"] = with_badge(bat, svg_png(badge_svg(number_glyph(n), *cols), tmp, f"n{n}"))
        icons[f"battery-level-{n}-charging-symbolic"] = with_badge(bat, plugged)
    icons["battery-level-100-charged-symbolic"] = with_badge(bats[100], plugged)
    icons["battery-missing-symbolic"] = render(os.path.join(g, "undef.svg"), tmp, "undef")
    icons["ac-adapter-symbolic"] = icons["ac-adapter"] = bolt
    n = 0
    for size in SIZES:
        d = os.path.join(theme, f"{size}x{size}", "status")
        os.makedirs(d, exist_ok=True)
        for name, im in icons.items():
            im.resize((size, size), Image.LANCZOS).save(os.path.join(d, name + ".png"))
            n += 1
    print(f"wrote {n} battery icons to {theme}/<size>/status")


if __name__ == "__main__":
    main()
