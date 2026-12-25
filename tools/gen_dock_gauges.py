#!/usr/bin/env python3
"""Generate Cairo-Dock gauge themes in the Kenny Glow style.

  Kenny-Glow-Cyan-Volume   for the Sound Control (AlsaMixer) applet: glass speaker in a
                      glowing level ring; waves light up as the volume rises;
                      muted = red X
  Kenny-Glow-Cyan-Battery  for the Power Manager applet: glass battery filling with the
                      charge (green -> amber -> red); no battery = dashed outline
  kenny-glow-charge.svg  charging emblem (lightning bolt), overlaid by Power Manager

Usage: gen_dock_gauges.py OUTDIR   (writes OUTDIR/gauges/<theme>/ and OUTDIR/kenny-glow-charge.svg)
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_nm_icons import defs, svg, CYAN, AMBER, DARK, UNLIT  # noqa: E402

GREEN = ("#8dffbf", "#1fbf6a", "#4dff9a", "#d6ffe6")
RED = ("#ff8a96", "#ff2d55", "#ff4d5e", "#ffd0d8")
LEVELS = 11  # images 0..10 (0%, 10%, ... 100%)


def arc(cx, cy, r, a0, a1):
    """Clockwise arc from angle a0 to a1 (degrees, 0 = right, 90 = down)."""
    x0, y0 = cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0))
    x1, y1 = cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1))
    large = 1 if (a1 - a0) % 360 > 180 else 0
    return f"M{x0:.2f} {y0:.2f} A{r} {r} 0 {large} 1 {x1:.2f} {y1:.2f}"


# ---------------- volume ----------------
RING_START, RING_SWEEP = 135, 270  # from lower-left, clockwise, to lower-right


def speaker(pal, dim=False):
    body = "M30 52 H44 L64 34 V94 L44 76 H30 a4 4 0 0 1 -4 -4 V56 a4 4 0 0 1 4 -4 Z"
    if dim:
        return f'  <path d="{body}" fill="url(#body)" stroke="#59627a" stroke-width="4" stroke-linejoin="round"/>\n'
    return (f'  <path d="{body}" fill="none" stroke="{pal[2]}" stroke-width="7" opacity="0.45" filter="url(#soft)"/>\n'
            f'  <path d="{body}" fill="url(#body)" stroke="url(#rim)" stroke-width="4" stroke-linejoin="round"/>\n'
            f'  <path d="M44 56 V72" stroke="{pal[3]}" stroke-width="3" stroke-linecap="round" opacity="0.6"/>\n')


def waves(n_lit, pal):
    s = ""
    for i, r in enumerate((12, 22, 32)):
        d = arc(64, 64, r, -45, 45)
        if i < n_lit:
            s += (f'  <path d="{d}" fill="none" stroke="{pal[2]}" stroke-width="9" stroke-linecap="round" opacity="0.6" filter="url(#softer)"/>\n'
                  f'  <path d="{d}" fill="none" stroke="url(#lit)" stroke-width="6" stroke-linecap="round"/>\n')
        else:
            s += f'  <path d="{d}" fill="none" stroke="{UNLIT}" stroke-width="6" stroke-linecap="round"/>\n'
    return s.replace('cx', 'cx')


def ring(frac, pal):
    track = arc(64, 64, 56, RING_START, RING_START + RING_SWEEP)
    s = f'  <path d="{track}" fill="none" stroke="{UNLIT}" stroke-width="6" stroke-linecap="round"/>\n'
    if frac > 0:
        d = arc(64, 64, 56, RING_START, RING_START + RING_SWEEP * frac)
        s += (f'  <path d="{d}" fill="none" stroke="{pal[2]}" stroke-width="9" stroke-linecap="round" opacity="0.55" filter="url(#softer)"/>\n'
              f'  <path d="{d}" fill="none" stroke="url(#lit)" stroke-width="6" stroke-linecap="round"/>\n')
    return s


def volume(level):
    frac = level / (LEVELS - 1)
    n = 0 if level == 0 else (1 if frac <= 0.34 else (2 if frac <= 0.67 else 3))
    # waves are centred on the speaker's mouth: shift them right
    w = waves(n, CYAN).replace('M', 'M').replace('"', '"')
    return svg(defs(CYAN) + ring(frac, CYAN) + speaker(CYAN)
               + f'  <g transform="translate(6 0)">\n{w}  </g>\n')


def volume_muted():
    x = "M78 52 L102 76 M102 52 L78 76"
    return svg(defs(RED) + ring(0, RED) + speaker(RED, dim=True)
               + f'  <path d="{x}" stroke="{RED[2]}" stroke-width="11" stroke-linecap="round" opacity="0.6" filter="url(#softer)"/>\n'
               + f'  <path d="{x}" stroke="url(#lit)" stroke-width="7" stroke-linecap="round"/>\n')


# ---------------- battery ----------------
BX, BY, BW, BH = 36, 22, 56, 92   # body
INSET = 8


def battery(level):
    frac = level / (LEVELS - 1)
    pal = GREEN if frac > 0.4 else (AMBER if frac > 0.2 else RED)
    body = f"M{BX + 10} {BY} h{BW - 20} a10 10 0 0 1 10 10 v{BH - 20} a10 10 0 0 1 -10 10 h-{BW - 20} a10 10 0 0 1 -10 -10 v-{BH - 20} a10 10 0 0 1 10 -10 z"
    s = defs(pal)
    s += (f'  <rect x="52" y="10" width="24" height="10" rx="3" fill="url(#body)" stroke="url(#rim)" stroke-width="3.5"/>\n'
          f'  <path d="{body}" fill="none" stroke="{pal[2]}" stroke-width="7" opacity="0.45" filter="url(#soft)"/>\n'
          f'  <path d="{body}" fill="url(#body)" stroke="url(#rim)" stroke-width="4"/>\n')
    inner_h = BH - 2 * INSET
    h = max(0.0, inner_h * frac)
    if level == 0:
        h = 4  # a sliver, so empty still reads as "battery"
    y = BY + INSET + inner_h - h
    s += (f'  <rect x="{BX + INSET}" y="{y:.1f}" width="{BW - 2 * INSET}" height="{h:.1f}" rx="5" fill="{pal[2]}" opacity="0.5" filter="url(#softer)"/>\n'
          f'  <rect x="{BX + INSET}" y="{y:.1f}" width="{BW - 2 * INSET}" height="{h:.1f}" rx="5" fill="url(#lit)" fill-opacity="0.85"/>\n')
    # glass highlight
    s += f'  <path d="M{BX + 12} {BY + 14} V{BY + BH - 14}" stroke="#ffffff" stroke-width="3" stroke-linecap="round" opacity="0.18"/>\n'
    return svg(s)


def battery_none():
    pal = ("#8a93a6", "#555d6e", "#6b7385", "#b9c0cf")
    body = f"M{BX + 10} {BY} h{BW - 20} a10 10 0 0 1 10 10 v{BH - 20} a10 10 0 0 1 -10 10 h-{BW - 20} a10 10 0 0 1 -10 -10 v-{BH - 20} a10 10 0 0 1 10 -10 z"
    return svg(defs(pal)
               + f'  <rect x="52" y="10" width="24" height="10" rx="3" fill="url(#body)" stroke="url(#rim)" stroke-width="3.5"/>\n'
               + f'  <path d="{body}" fill="url(#body)" stroke="url(#rim)" stroke-width="4" stroke-dasharray="9 7"/>\n')


def charge_emblem():
    bolt = "M70 10 L36 70 H60 L52 118 L92 52 H66 Z"
    return svg(defs(AMBER)
               + f'  <path d="{bolt}" fill="{AMBER[2]}" opacity="0.7" filter="url(#soft)"/>\n'
               + f'  <path d="{bolt}" fill="url(#lit)" stroke="{DARK}" stroke-width="5" stroke-linejoin="round"/>\n'
               + f'  <path d="{bolt}" fill="none" stroke="{AMBER[3]}" stroke-width="2" stroke-linejoin="round" opacity="0.8"/>\n')


def theme_xml(name, files, undef):
    lines = "".join(f"\t\t<file>{f}</file>\n" for f in files)
    return (f"<gauge>\n\t<name>{name}</name>\n\t<version>3</version>\n\t<author>Kenny Glow</author>\n"
            f'\t<indicator type="images">\n{lines}\t\t<file type="undef-value">{undef}</file>\n\t</indicator>\n</gauge>\n')


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as fh:
        fh.write(data)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    vol = os.path.join(out, "gauges", "Kenny-Glow-Cyan-Volume")
    bat = os.path.join(out, "gauges", "Kenny-Glow-Cyan-Battery")
    files = [f"{i}.svg" for i in range(LEVELS)]
    for i in range(LEVELS):
        write(os.path.join(vol, files[i]), volume(i))
        write(os.path.join(bat, files[i]), battery(i))
    write(os.path.join(vol, "undef.svg"), volume_muted())
    write(os.path.join(bat, "undef.svg"), battery_none())
    write(os.path.join(vol, "theme.xml"), theme_xml("Kenny Glow Cyan Volume", files, "undef.svg"))
    write(os.path.join(bat, "theme.xml"), theme_xml("Kenny Glow Cyan Battery", files, "undef.svg"))
    write(os.path.join(out, "kenny-glow-charge.svg"), charge_emblem())
    print(f"wrote Kenny-Glow-Cyan-Volume, Kenny-Glow-Cyan-Battery and kenny-glow-charge.svg to {out}")


if __name__ == "__main__":
    main()
