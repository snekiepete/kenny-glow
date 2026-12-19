#!/usr/bin/env python3
"""Icons for kenny-volume-tray: the Kenny Glow volume gauge from the dock (gen_dock_gauges.py) with
the standard tray badge (kenny_badge.py).

Usage (from the repo root): python3 tools/gen_volume_tray_icons.py [THEME_DIR]  (default Kenny-Glow)
  writes THEME_DIR/scalable/status/:
    kenny-volume-0 .. kenny-volume-150   badge with the exact volume % (theme colour; amber above 100%)
    kenny-volume-muted                   red X badge
SVG, so the dock draws them sharp at any size. Run tools/make_variant.py denim afterwards.
"""
import os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kenny_badge import badge_svg, OK, ATTN, BAD  # noqa: E402

SHIFT = -6


def inner(svg_text, prefix):
    body = svg_text.split(">", 1)[1].rsplit("</svg>", 1)[0]
    body = re.sub(r'id="([^"]+)"', lambda m: f'id="{prefix}{m.group(1)}"', body)
    body = re.sub(r'url\(#([^)]+)\)', lambda m: f'url(#{prefix}{m.group(1)})', body)
    body = re.sub(r'href="#([^"]+)"', lambda m: f'href="#{prefix}{m.group(1)}"', body)
    return body


def icon(gauge_svg, badge):
    return ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 128 128">'
            f'<g transform="translate({SHIFT} 0)">{inner(gauge_svg, "g")}</g>{badge}</svg>\n')


def main():
    theme = sys.argv[1] if len(sys.argv) > 1 else "Kenny-Glow"
    tmp = tempfile.mkdtemp()
    subprocess.run([sys.executable, os.path.join(HERE, "gen_dock_gauges.py"), tmp], check=True, capture_output=True)
    g = os.path.join(tmp, "gauges", "Kenny-Glow-Volume")
    gauges = {i: open(os.path.join(g, f"{i}.svg")).read() for i in range(11)}
    out = os.path.join(theme, "scalable", "status")
    os.makedirs(out, exist_ok=True)
    for v in range(151):
        open(os.path.join(out, f"kenny-volume-{v}.svg"), "w").write(
            icon(gauges[min(10, round(v / 10))], badge_svg("text", OK if v <= 100 else ATTN, v)))
    open(os.path.join(out, "kenny-volume-muted.svg"), "w").write(icon(gauges[0], badge_svg("x", BAD)))
    print(f"wrote 152 volume tray icons to {out}")


if __name__ == "__main__":
    main()
