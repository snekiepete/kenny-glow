#!/usr/bin/env python3
"""Generate nm-applet icons in the borderless Kenny Glow style (glass objects, no tile).
Also provides the shared building blocks (defs, tile, svg, palettes) for the other generators.

Usage: gen_nm_icons.py OUTDIR
Writes OUTDIR/*.svg plus -symbolic.svg symlinks for the names nm-applet asks for.
"""
import math
import os
import re
import sys

CYAN = ("#5ef2ff", "#2f7bff", "#3fd8ff", "#c4f9ff")   # rim start, rim end, glow, highlight
AMBER = ("#ffd166", "#ff7a3d", "#ffb347", "#ffe7a8")
GRAY = ("#8a93a6", "#555d6e", "#6b7385", "#b9c0cf")
UNLIT = "#353c4d"
RED = "#ff4d5e"
DARK = "#141821"
PLATE = "#1d222d"

CX, BASE_Y = 64, 86          # wifi fan origin (raised so the lit arcs sit mid-icon next to other tray icons)
ARC_RADII = (26, 41, 56)


def _mix(c1, c2, t):
    """Blend two #rrggbb colours (t=0 -> c1, t=1 -> c2)."""
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


def defs(pal, glow=True):
    """Shared gradients and filters. Glossy 3D style: a deep glass body tinted with the
    icon's colour, metallic rims with a bright edge, and a soft drop shadow."""
    a, b, g, h = pal
    s = f'''  <defs>
    <radialGradient id="body" cx="0.38" cy="0.28" r="0.85">
      <stop offset="0" stop-color="{_mix("#3a4356", g, 0.22)}"/>
      <stop offset="0.55" stop-color="{_mix("#1f2533", b, 0.12)}"/>
      <stop offset="1" stop-color="#0c0f16"/>
    </radialGradient>
    <linearGradient id="rim" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{_mix(a, "#ffffff", 0.7)}"/>
      <stop offset="0.18" stop-color="{a}"/>
      <stop offset="0.4" stop-color="{_mix(b, "#000000", 0.25)}"/>
      <stop offset="0.55" stop-color="{_mix(a, "#ffffff", 0.45)}"/>
      <stop offset="0.75" stop-color="{b}"/>
      <stop offset="1" stop-color="{_mix(b, "#000000", 0.4)}"/>
    </linearGradient>
    <linearGradient id="underglow" x1="0" y1="1" x2="0" y2="0">
      <stop offset="0" stop-color="{g}" stop-opacity="0.5"/>
      <stop offset="0.28" stop-color="{g}" stop-opacity="0.1"/>
      <stop offset="0.45" stop-color="{g}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="lit" gradientUnits="userSpaceOnUse" x1="14" y1="14" x2="114" y2="114">
      <stop offset="0" stop-color="{_mix(a, "#ffffff", 0.35)}"/>
      <stop offset="0.35" stop-color="{a}"/>
      <stop offset="1" stop-color="{b}"/>
    </linearGradient>
    <linearGradient id="gloss" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#ffffff" stop-opacity="0.55"/>
      <stop offset="0.42" stop-color="#ffffff" stop-opacity="0.14"/>
      <stop offset="0.47" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="1" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="glosssoft" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#ffffff" stop-opacity="0.32"/>
      <stop offset="0.36" stop-color="#ffffff" stop-opacity="0.07"/>
      <stop offset="0.4" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <filter id="soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="4"/></filter>
    <filter id="softer" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3"/></filter>
    <filter id="drop" x="-30%" y="-30%" width="160%" height="170%"><feGaussianBlur stdDeviation="3.5"/></filter>
  </defs>
'''
    return s


def tile(pal, glow=True):
    g = pal[2]
    s = ""
    if glow:
        s += f'  <rect x="14" y="14" width="100" height="100" rx="22" fill="none" stroke="{g}" stroke-width="6" opacity="0.45" filter="url(#soft)"/>\n'
    r = '<rect x="14" y="14" width="100" height="100" rx="22"'
    s += (f'  {r} fill="#000000" opacity="0.45" filter="url(#drop)" transform="translate(0 4)"/>\n'
          f'  {r} fill="url(#body)"/>\n'
          f'  {r} fill="url(#underglow)"/>\n'
          f'  {r} fill="url(#glosssoft)"/>\n'
          f'  {r} fill="none" stroke="#05070b" stroke-width="6.5" opacity="0.7"/>\n'
          f'  {r} fill="none" stroke="url(#rim)" stroke-width="4"/>\n'
          f'  {r} fill="none" stroke="#ffffff" stroke-width="1.2" opacity="0.55"/>\n')
    return s


_ELEM = re.compile(r'^(\s*)<(path|circle|ellipse|rect|line|polyline|polygon)\b(.*?)/>\s*$')


def _highlights(body):
    """Glossy 3D style for glowing parts: a bright core on strokes drawn with the 'lit'
    gradient (like a lit tube), and a specular gloss on shapes filled with it."""
    out = []
    for ln in body.split("\n"):
        out.append(ln)
        m = _ELEM.match(ln)
        if not m or "filter=" in ln:
            continue
        indent, tag, attrs = m.groups()
        if 'stroke="url(#lit)"' in attrs:
            w = re.search(r'stroke-width="([0-9.]+)"', attrs)
            w = float(w.group(1)) if w else 4.0
            a = re.sub(r'\s(opacity|stroke-opacity|fill|stroke-width|stroke-dasharray)="[^"]*"', "", attrs)
            a = a.replace('stroke="url(#lit)"', f'stroke="#ffffff" stroke-opacity="0.6" stroke-width="{max(0.8, w * 0.3):.1f}" fill="none"')
            out.append(f"{indent}<{tag}{a}/>")
        elif 'fill="url(#lit)"' in attrs:
            a = re.sub(r'\s(opacity|fill-opacity|stroke|stroke-width|stroke-linejoin|stroke-linecap)="[^"]*"', "", attrs)
            a = a.replace('fill="url(#lit)"', 'fill="url(#gloss)"')
            out.append(f"{indent}<{tag}{a}/>")
    return "\n".join(out)


def svg(body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128">\n{_highlights(body)}</svg>\n'


def arc_path(r):
    a0, a1 = math.radians(225), math.radians(315)
    x0, y0 = CX + r * math.cos(a0), BASE_Y + r * math.sin(a0)
    x1, y1 = CX + r * math.cos(a1), BASE_Y + r * math.sin(a1)
    return f"M{x0:.1f} {y0:.1f} A{r} {r} 0 0 1 {x1:.1f} {y1:.1f}"


def wifi(levels_lit, pal, lit_set=None):
    """levels_lit: 0..4 = dot + arcs lit cumulatively. lit_set overrides with explicit indices."""
    lit = set(range(levels_lit)) if lit_set is None else set(lit_set)
    glow, unlit = "", ""
    # element 0 = dot, 1..3 = arcs
    for i in range(4):
        if i == 0:
            el = f'<circle cx="{CX}" cy="{BASE_Y - 4}" r="7.5" '
            on = f'{el}fill="url(#lit)"/>'
            off = f'{el}fill="{UNLIT}"/>'
            gl = f'{el}fill="{pal[2]}" opacity="0.7" filter="url(#softer)"/>'
        else:
            d = arc_path(ARC_RADII[i - 1])
            on = f'<path d="{d}" fill="none" stroke="url(#lit)" stroke-width="9" stroke-linecap="round"/>'
            off = f'<path d="{d}" fill="none" stroke="{UNLIT}" stroke-width="9" stroke-linecap="round"/>'
            gl = f'<path d="{d}" fill="none" stroke="{pal[2]}" stroke-width="10" stroke-linecap="round" opacity="0.6" filter="url(#softer)"/>'
        if i in lit:
            glow += "  " + gl + "\n"
            unlit += "  " + on + "\n"
        else:
            unlit += "  " + off + "\n"
    return glow + unlit


def lock_badge(pal):
    hl = pal[3]
    return f'''  <rect x="74" y="74" width="44" height="44" rx="11" fill="{DARK}" stroke="{DARK}" stroke-width="6"/>
  <rect x="74" y="74" width="44" height="44" rx="11" fill="{PLATE}" stroke="url(#rim)" stroke-width="3"/>
  <path d="M88 93 v-5 a8 8 0 0 1 16 0 v5" fill="none" stroke="{hl}" stroke-width="3.5"/>
  <rect x="84" y="92" width="24" height="17" rx="3.5" fill="{hl}"/>
  <circle cx="96" cy="99.5" r="2.6" fill="{PLATE}"/>
'''


def slash():
    return f'''  <line x1="30" y1="100" x2="98" y2="28" stroke="{DARK}" stroke-width="12" stroke-linecap="round"/>
  <line x1="30" y1="100" x2="98" y2="28" stroke="{RED}" stroke-width="6" stroke-linecap="round"/>
'''


def wired(pal):
    hl = pal[3]
    pins = "".join(
        f'  <line x1="{x}" y1="50" x2="{x}" y2="61" stroke="{hl}" stroke-width="3" stroke-linecap="round"/>\n'
        for x in range(45, 84, 7))
    port = 'M38 46 a6 6 0 0 1 6 -6 h40 a6 6 0 0 1 6 6 v34 a6 6 0 0 1 -6 6 h-10 v8 h-20 v-8 h-10 a6 6 0 0 1 -6 -6 z'
    return (f'  <path d="{port}" fill="none" stroke="{pal[2]}" stroke-width="7" opacity="0.6" filter="url(#softer)"/>\n'
            f'  <path d="{port}" fill="{PLATE}" stroke="url(#lit)" stroke-width="4.5" stroke-linejoin="round"/>\n'
            + pins)


SHIELD = 'M64 32 L90 41 V62 C90 79 78 90 64 96 C50 90 38 79 38 62 V41 Z'


def shield(pal):
    hl = pal[3]
    return (f'  <path d="{SHIELD}" fill="none" stroke="{pal[2]}" stroke-width="7" opacity="0.6" filter="url(#softer)"/>\n'
            f'  <path d="{SHIELD}" fill="{PLATE}" stroke="url(#lit)" stroke-width="4.5" stroke-linejoin="round"/>\n'
            f'  <path d="M57 63 v-5 a7 7 0 0 1 14 0 v5" fill="none" stroke="{hl}" stroke-width="3.5"/>\n'
            f'  <rect x="53" y="62" width="22" height="16" rx="3.5" fill="{hl}"/>\n')


def spinner(pal, frame, nframes):
    ang = frame * 360 / nframes
    r = 41
    d = f"M{CX} {64 - r} A{r} {r} 0 0 1 {CX + r} 64"
    return (f'  <g transform="rotate({ang:.1f} 64 64)">\n'
            f'    <path d="{d}" fill="none" stroke="{pal[2]}" stroke-width="6" stroke-linecap="round" opacity="0.6" filter="url(#softer)"/>\n'
            f'    <path d="{d}" fill="none" stroke="url(#lit)" stroke-width="4" stroke-linecap="round"/>\n'
            f'  </g>\n')


# ---- borderless style (glass objects, no tile) ----
B_CX, B_BASE_Y = 64, 106
B_RADII = (34, 58, 82)
B_WIDTH = 15
UNLIT_RIM = "#4a5366"
UNLIT_FILL = "#1b2029"


_GLASS_N = [0]


def glass(path_d, pal, rim=4):
    """A glossy glass object: drop shadow, outer glow, tinted body, specular shine on the
    upper part, a dark outer edge, the metallic rim, and a thin bright inner edge."""
    _GLASS_N[0] += 1
    cid = f"gc{_GLASS_N[0]}"
    return (f'  <defs><clipPath id="{cid}"><path d="{path_d}"/></clipPath></defs>\n'
            f'  <path d="{path_d}" fill="#000000" opacity="0.45" filter="url(#drop)" transform="translate(0 4)"/>\n'
            f'  <path d="{path_d}" fill="none" stroke="{pal[2]}" stroke-width="7" opacity="0.45" filter="url(#soft)"/>\n'
            f'  <path d="{path_d}" fill="url(#body)"/>\n'
            f'  <path d="{path_d}" fill="url(#underglow)"/>\n'
            f'  <path d="{path_d}" fill="url(#gloss)"/>\n'
            f'  <path d="{path_d}" fill="none" stroke="#05070b" stroke-width="{rim + 2.5}" stroke-linejoin="round" opacity="0.7"/>\n'
            f'  <path d="{path_d}" fill="none" stroke="url(#rim)" stroke-width="{rim}" stroke-linejoin="round"/>\n'
            f'  <path d="{path_d}" fill="none" stroke="#ffffff" stroke-width="1.2" stroke-linejoin="round" opacity="0.55"/>\n')


def b_arc(r):
    a0, a1 = math.radians(225), math.radians(315)
    x0, y0 = B_CX + r * math.cos(a0), B_BASE_Y + r * math.sin(a0)
    x1, y1 = B_CX + r * math.cos(a1), B_BASE_Y + r * math.sin(a1)
    return f"M{x0:.1f} {y0:.1f} A{r} {r} 0 0 1 {x1:.1f} {y1:.1f}"


def wifi_bare(levels_lit, pal, lit_set=None):
    lit = set(range(levels_lit)) if lit_set is None else set(lit_set)
    out = ""
    for i in range(4):
        on = i in lit
        if i == 0:
            el = f'<circle cx="{B_CX}" cy="{B_BASE_Y - 6}" r="11" '
            if on:
                out += f'  {el}fill="{pal[2]}" opacity="0.7" filter="url(#softer)"/>\n  {el}fill="url(#lit)"/>\n'
            else:
                out += f'  {el}fill="{UNLIT_FILL}" stroke="{UNLIT_RIM}" stroke-width="2.5"/>\n'
        else:
            d = b_arc(B_RADII[i - 1])
            if on:
                out += (f'  <path d="{d}" fill="none" stroke="{pal[2]}" stroke-width="{B_WIDTH + 2}" stroke-linecap="round" opacity="0.6" filter="url(#softer)"/>\n'
                        f'  <path d="{d}" fill="none" stroke="url(#lit)" stroke-width="{B_WIDTH}" stroke-linecap="round"/>\n')
            else:  # a dark glass band with a faint rim
                out += (f'  <path d="{d}" fill="none" stroke="{UNLIT_RIM}" stroke-width="{B_WIDTH}" stroke-linecap="round"/>\n'
                        f'  <path d="{d}" fill="none" stroke="{UNLIT_FILL}" stroke-width="{B_WIDTH - 5}" stroke-linecap="round"/>\n')
    return out


def wired_bare(pal):
    hl = pal[3]
    port = 'M16 30 a10 10 0 0 1 10 -10 h76 a10 10 0 0 1 10 10 v60 a10 10 0 0 1 -10 10 h-18 v14 h-40 v-14 h-18 a10 10 0 0 1 -10 -10 z'
    pins = "".join(
        f'  <line x1="{x}" y1="34" x2="{x}" y2="54" stroke="{hl}" stroke-width="4" stroke-linecap="round"/>\n'
        for x in range(34, 100, 9))
    return glass(port, pal) + pins


SHIELD_BARE = 'M64 8 L110 25 V62 C110 92 90 110 64 120 C38 110 18 92 18 62 V25 Z'


def shield_bare(pal):
    hl = pal[3]
    return (glass(SHIELD_BARE, pal)
            + f'  <path d="M53 64 v-8 a11 11 0 0 1 22 0 v8" fill="none" stroke="{hl}" stroke-width="5"/>\n'
            + f'  <rect x="47" y="62" width="34" height="26" rx="5" fill="{hl}"/>\n'
            + f'  <circle cx="64" cy="74" r="4" fill="{PLATE}"/>\n')


def spinner_bare(pal, frame, nframes):
    ang = frame * 360 / nframes
    r = 54
    d = f"M{CX} {64 - r} A{r} {r} 0 0 1 {CX + r * 0.87:.1f} {64 - r * 0.5:.1f}"
    return (f'  <g transform="rotate({ang:.1f} 64 64)">\n'
            f'    <path d="{d}" fill="none" stroke="{pal[2]}" stroke-width="8" stroke-linecap="round" opacity="0.6" filter="url(#softer)"/>\n'
            f'    <path d="{d}" fill="none" stroke="url(#lit)" stroke-width="5" stroke-linecap="round"/>\n'
            f'  </g>\n')


def slash_bare():
    return f'''  <line x1="18" y1="112" x2="110" y2="20" stroke="{DARK}" stroke-width="14" stroke-linecap="round"/>
  <line x1="18" y1="112" x2="110" y2="20" stroke="{RED}" stroke-width="7" stroke-linecap="round"/>
'''


# The Wi-Fi arcs span the whole canvas; shrink them so they sit in the tray at the
# same visual size as the other tray icons (touchpad-tray uses ~104 of 128 px).
WIFI_SCALE = 0.9


def scaled(svg_text, k):
    head, sep, rest = svg_text.partition(">\n")
    body = rest.rsplit("</svg>", 1)[0]
    return (f'{head}{sep}  <g transform="translate(64 64) scale({k}) translate(-64 -64)">\n'
            f'{body}  </g>\n</svg>\n')


def build():
    icons = {}
    levels = {"00": 0, "25": 1, "50": 2, "75": 3, "100": 4}
    for name, n in levels.items():
        pal = AMBER if n <= 1 else CYAN   # weak signal reads amber
        base = defs(pal) + wifi_bare(n, pal)
        icons[f"nm-signal-{name}"] = svg(base)
        icons[f"nm-signal-{name}-secure"] = svg(base + lock_badge(pal))
    icons["nm-device-wireless"] = icons["nm-signal-100"]
    icons["nm-adhoc"] = icons["nm-signal-100"]

    icons["nm-device-wired"] = svg(defs(CYAN) + wired_bare(CYAN))
    icons["nm-device-wired-secure"] = svg(defs(CYAN) + wired_bare(CYAN) + lock_badge(CYAN))

    icons["nm-no-connection"] = svg(defs(GRAY) + wifi_bare(0, GRAY) + slash_bare())

    # Connecting: 3 stages x 11 frames.
    # stage 1: one element sweeps outward; stage 2: arcs fill up; stage 3: fill up, turning cyan.
    for stage in (1, 2, 3):
        pal = CYAN if stage == 3 else AMBER
        for f in range(1, 12):
            k = (f - 1) % 4
            lit = [k] if stage == 1 else list(range(k + 1))
            icons[f"nm-stage0{stage}-connecting{f:02d}"] = svg(defs(pal) + wifi_bare(0, pal, lit))

    icons["nm-vpn-active-lock"] = svg(defs(CYAN) + shield_bare(CYAN))
    icons["nm-vpn-standalone-lock"] = icons["nm-vpn-active-lock"]
    for f in range(1, 15):
        icons[f"nm-vpn-connecting{f:02d}"] = svg(defs(AMBER) + shield_bare(AMBER) + spinner_bare(AMBER, f - 1, 14))
    for name in icons:
        if name.startswith(("nm-signal-", "nm-stage0", "nm-no-connection", "nm-device-wireless", "nm-adhoc")):
            icons[name] = scaled(icons[name], WIFI_SCALE)
    return icons


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    icons = build()
    for name, data in icons.items():
        with open(os.path.join(out, name + ".svg"), "w") as fh:
            fh.write(data)
        link = os.path.join(out, name + "-symbolic.svg")
        if os.path.lexists(link):
            os.remove(link)
        os.symlink(name + ".svg", link)
    print(f"wrote {len(icons)} icons (+ symbolic links) to {out}")


if __name__ == "__main__":
    main()
