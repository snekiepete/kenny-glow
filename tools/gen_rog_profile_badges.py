#!/usr/bin/env python3
"""ROG tray icons with the performance profile: each of the GPU-state tray icons
(rog-control-center-gpu-active / -sleeping / -off, made by gen_rog_eye_icons.py) gets a badge in the
upper-left corner for the platform profile asusd sets (Fn+F5):

  -quiet         green rim, gauge needle low
  -balanced      theme-colour rim, gauge needle straight up
  -performance   red rim, gauge needle high

e.g. rog-control-center-gpu-active-performance. Run after gen_rog_eye_icons.py:
  gen_rog_profile_badges.py Kenny-Glow-Cyan/scalable/apps
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kenny_badge import badge, OK, BAD  # noqa: E402

STATES = ("active", "sleeping", "off")
GREEN = ("#8dffbf", "#1fbf6a")
W = 'stroke-linecap="round" stroke-linejoin="round" fill="none"'


def line(d, w=3.6, colour="#ffffff"):
    return (f'<path d="{d}" stroke="#05070b" stroke-width="{w + 3.4:.1f}" {W}/>'
            f'<path d="{d}" stroke="{colour}" stroke-width="{w}" {W}/>')


def shape(d, fill):
    return (f'<path d="{d}" fill="#05070b" stroke="#05070b" stroke-width="3.6" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="{fill}"/>')


def gauge(level):
    """A speedometer: dim track, the part up to the needle lit, needle and hub.
    level 0 (needle low left) .. 1 (needle low right); 0.5 = straight up."""
    cx, cy, r = 100, 102, 14.5
    a0, a1 = -225, 45                 # track from lower left, over the top, to lower right (degrees)
    an = a0 + (a1 - a0) * level

    def pt(a, rr=r):
        t = math.radians(a)
        return cx + rr * math.cos(t), cy + rr * math.sin(t)

    def arc(f, t):
        (x0, y0), (x1, y1) = pt(f), pt(t)
        large = 1 if (t - f) > 180 else 0
        return f"M{x0:.1f} {y0:.1f} A{r} {r} 0 {large} 1 {x1:.1f} {y1:.1f}"

    nx, ny = pt(an, r - 2.5)
    out = (f'<path d="{arc(a0, a1)}" stroke="#05070b" stroke-width="7" {W}/>'
           f'<path d="{arc(a0, a1)}" stroke="#ffffff" stroke-opacity="0.3" stroke-width="3.4" {W}/>')
    if an - a0 > 2:
        out += f'<path d="{arc(a0, an)}" stroke="#ffffff" stroke-width="3.4" {W}/>'
    out += line(f"M{cx} {cy} L{nx:.1f} {ny:.1f}", 3.0)
    out += shape(f"M{cx - 3.4} {cy} A3.4 3.4 0 1 0 {cx + 3.4} {cy} A3.4 3.4 0 1 0 {cx - 3.4} {cy} Z", "#ffffff")
    return out


# the same gauge for each profile: needle low (Quiet), up (Balanced), high (Performance)
GLYPHS = {
    "quiet": (GREEN, gauge(0.12)),
    "balanced": (OK, gauge(0.5)),
    "performance": (BAD, gauge(0.9)),
}


def profile_badge(profile):
    colours, glyph = GLYPHS[profile]
    defs, body = badge("text", colours, "")
    body = body[:-len("</g>")] + glyph + "</g>"
    m = f"<defs>{defs}</defs>{body}".replace('id="kb-', 'id="pf-').replace("url(#kb-", "url(#pf-")
    return f'<g transform="translate(-66 -66)">{m}</g>'     # lower-right badge spot -> upper left


def main():
    d = sys.argv[1] if len(sys.argv) > 1 else "Kenny-Glow-Cyan/scalable/apps"
    n = 0
    for st in STATES:
        src = os.path.join(d, f"rog-control-center-gpu-{st}.svg")
        if not os.path.isfile(src):
            sys.exit(f"{src} not found: run gen_rog_eye_icons.py first")
        base = open(src).read()
        for prof in GLYPHS:
            out = re.sub(r"</svg>\s*$", profile_badge(prof) + "\n</svg>\n", base)
            open(os.path.join(d, f"rog-control-center-gpu-{st}-{prof}.svg"), "w").write(out)
            n += 1
    print(f"wrote {n} ROG tray icons with profile badges to {d}")


if __name__ == "__main__":
    main()
