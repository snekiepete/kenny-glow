#!/usr/bin/env python3
"""Icons for kenny-volume-tray: the Kenny Glow volume gauge from the dock (gen_dock_gauges.py) with
the standard tray badge (kenny_badge.py).

Usage (from the repo root): python3 tools/gen_volume_tray_icons.py [THEME_DIR]  (default Kenny-Glow-Cyan)
  writes THEME_DIR/scalable/status/:
    kenny-volume-0 .. kenny-volume-150   badge with the exact volume % (theme colour; amber above 100%)
    kenny-volume-muted                   red X badge
SVG, so the dock draws them sharp at any size. Run tools/make_variant.py denim afterwards.
"""
import os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kenny_badge import badge, badge_svg, OK, ATTN, BAD  # noqa: E402

SHIFT = -6


def inner(svg_text, prefix):
    body = svg_text.split(">", 1)[1].rsplit("</svg>", 1)[0]
    body = re.sub(r'id="([^"]+)"', lambda m: f'id="{prefix}{m.group(1)}"', body)
    body = re.sub(r'url\(#([^)]+)\)', lambda m: f'url(#{prefix}{m.group(1)})', body)
    body = re.sub(r'href="#([^"]+)"', lambda m: f'href="#{prefix}{m.group(1)}"', body)
    return body


def mic_badge():
    """Red badge with a crossed-out microphone, moved from the standard badge spot (lower right)
    to the upper-left corner, with its own ids so it can sit beside the volume badge."""
    defs, body = badge("text", BAD, "")
    W = 'stroke-linecap="round" stroke-linejoin="round" fill="none"'
    mic = ("M100 83 C96 83 94 85.5 94 89 V97 C94 100.5 96 103 100 103 C104 103 106 100.5 106 97 V89 "
           "C106 85.5 104 83 100 83 Z M89 96 C89 103 94 108 100 108 C106 108 111 103 111 96 M100 108 V114 M94 114 H106")
    slash = "M88 114 L113 86"
    g = (f'<path d="{mic}" stroke="#05070b" stroke-width="7" {W}/><path d="{mic}" stroke="#ffffff" stroke-width="3.4" {W}/>'
         f'<path d="{slash}" stroke="#05070b" stroke-width="7.5" {W}/><path d="{slash}" stroke="#ff4d5e" stroke-width="4" {W}/>')
    body = body[:-len("</g>")] + g + "</g>"
    m = f"<defs>{defs}</defs>{body}".replace('id="kb-', 'id="mk-').replace("url(#kb-", "url(#mk-")
    return f'<g transform="translate(-66 -66)">{m}</g>'


MIC = mic_badge()


def icon(gauge_svg, badge):
    return ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 128 128">'
            f'<g transform="translate({SHIFT} 0)">{inner(gauge_svg, "g")}</g>{badge}</svg>\n')


def main():
    theme = sys.argv[1] if len(sys.argv) > 1 else "Kenny-Glow-Cyan"
    tmp = tempfile.mkdtemp()
    subprocess.run([sys.executable, os.path.join(HERE, "gen_dock_gauges.py"), tmp], check=True, capture_output=True)
    g = os.path.join(tmp, "gauges", "Kenny-Glow-Cyan-Volume")
    gauges = {i: open(os.path.join(g, f"{i}.svg")).read() for i in range(11)}
    out = os.path.join(theme, "scalable", "status")
    os.makedirs(out, exist_ok=True)
    for v in range(151):
        open(os.path.join(out, f"kenny-volume-{v}.svg"), "w").write(
            icon(gauges[min(10, round(v / 10))], badge_svg("text", OK if v <= 100 else ATTN, v)))
    open(os.path.join(out, "kenny-volume-muted.svg"), "w").write(icon(gauges[0], badge_svg("x", BAD)))
    # the same with the mic-muted badge in the upper-left corner
    for v in range(151):
        open(os.path.join(out, f"kenny-volume-{v}-micmuted.svg"), "w").write(
            icon(gauges[min(10, round(v / 10))], badge_svg("text", OK if v <= 100 else ATTN, v) + MIC))
    open(os.path.join(out, "kenny-volume-muted-micmuted.svg"), "w").write(icon(gauges[0], badge_svg("x", BAD) + MIC))
    print(f"wrote 304 volume tray icons to {out}")


if __name__ == "__main__":
    main()
