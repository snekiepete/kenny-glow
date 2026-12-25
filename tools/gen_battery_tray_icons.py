#!/usr/bin/env python3
"""Icons for kenny-battery-tray (Cairo-Tray's battery item): the Kenny Glow battery gauge from the
dock (gen_dock_gauges.py) with a glass badge in the shared tray badge spot.

Usage (from the repo root): python3 tools/gen_battery_tray_icons.py [THEME_DIR]  (default Kenny-Glow-Cyan)
  writes THEME_DIR/scalable/status/:
    kenny-battery-0 .. kenny-battery-100   on battery: badge with the exact percentage, rim cyan from
                                            50%, amber at 30-49%, red below 30%
    kenny-battery-charging-0 .. -100        plugged in (by tens): badge with the charge bolt
    kenny-battery-missing                   no battery
They're SVG, so Cairo-Dock draws them sharp at any size. Run tools/make_variant.py denim afterwards.
"""
import os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kenny_badge import badge_svg, OK, ATTN, BAD   # noqa: E402  (the standard tray badge)

SHIFT = -12         # battery moved left so the badge sits beside it


def inner(svg_text, prefix):
    """The gauge SVG's content with its ids prefixed, ready to nest in another SVG."""
    body = svg_text.split(">", 1)[1].rsplit("</svg>", 1)[0]
    body = re.sub(r'id="([^"]+)"', lambda m: f'id="{prefix}{m.group(1)}"', body)
    body = re.sub(r'url\(#([^)]+)\)', lambda m: f'url(#{prefix}{m.group(1)})', body)
    body = re.sub(r'href="#([^"]+)"', lambda m: f'href="#{prefix}{m.group(1)}"', body)
    return body


def icon(gauge_svg, badge=""):
    return ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 128 128">'
            f'<g transform="translate({SHIFT} 0)">{inner(gauge_svg, "g")}</g>{badge}</svg>\n')


def main():
    theme = sys.argv[1] if len(sys.argv) > 1 else "Kenny-Glow-Cyan"
    tmp = tempfile.mkdtemp()
    subprocess.run([sys.executable, os.path.join(HERE, "gen_dock_gauges.py"), tmp], check=True, capture_output=True)
    g = os.path.join(tmp, "gauges", "Kenny-Glow-Cyan-Battery")
    gauges = {i: open(os.path.join(g, f"{i}.svg")).read() for i in range(11)}
    out = os.path.join(theme, "scalable", "status")
    os.makedirs(out, exist_ok=True)
    for p in range(101):
        cols = OK if p >= 50 else (ATTN if p >= 30 else BAD)
        open(os.path.join(out, f"kenny-battery-{p}.svg"), "w").write(
            icon(gauges[round(p / 10)], badge_svg("text", cols, p)))
    for i in range(11):
        open(os.path.join(out, f"kenny-battery-charging-{i * 10}.svg"), "w").write(
            icon(gauges[i], badge_svg("bolt", OK)))
    open(os.path.join(out, "kenny-battery-missing.svg"), "w").write(
        icon(open(os.path.join(g, "undef.svg")).read()))
    print(f"wrote 113 battery tray icons to {out}")


if __name__ == "__main__":
    main()
