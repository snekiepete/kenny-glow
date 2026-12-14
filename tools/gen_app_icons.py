#!/usr/bin/env python3
"""Generate application icons in the Kenny Glow style.

  roxterm              - terminal (green glow)
  system-file-manager  - file manager, e.g. PCManFM (borderless amber glass folder)
  l3afpad              - text editor (borderless cyan glass page and pencil)
  cairo-dock           - dock settings (glowing "CD" over a miniature glass dock)
  org.flameshot.Flameshot, flameshot, flameshot-tray
                       - screenshot tool (borderless magenta selection frame + crosshair)
  org.remmina.Remmina, org.remmina.Remmina-status, remmina
                       - remote desktop in Remmina's blue and green (blue screen showing a
                         remote window, green link from a small far-away screen)
  kenny-office-suite, onlyoffice-desktopeditors
                       - office suite: three fanned glass documents (blue text, green
                         spreadsheet, orange slides); an original design, not ONLYOFFICE's logo
  multimedia-volume-control, org.pulseaudio.pavucontrol
                       - volume control: violet glass mixing desk with cyan, magenta and
                         amber faders
  gparted              - partition editor: steel glass drive (top view), platter split into
                         cyan/magenta/amber/green pie slices, spindle hub and read arm
  org.xfce.taskmanager, xfce4-taskmanager, lxtask, utilities-system-monitor
                       - task manager: steel glass panel with a glowing green CPU graph and
                         cyan/magenta memory and swap meters
  preferences-system-network, nm-connection-editor
                       - advanced network configuration: cyan glass router with two
                         antennas, status lights and signal waves
  kenny-pi-screen-1, kenny-pi-screen-2
                       - Remmina shortcuts to the Pi screens (green glass board, blue number badge)

Usage: gen_app_icons.py OUTDIR
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_nm_icons import defs, tile, svg, PLATE, CYAN, AMBER  # noqa: E402

GREEN = ("#8dffbf", "#1fbf6a", "#4dff9a", "#d6ffe6")


def terminal(pal):
    hl = pal[3]
    # title bar: a thin divider and three window dots
    bar = (f'  <line x1="22" y1="36" x2="106" y2="36" stroke="#3a4252" stroke-width="2"/>\n'
           + "".join(f'  <circle cx="{x}" cy="26" r="3.5" fill="#4a5366"/>\n' for x in (28, 39, 50)))
    prompt = 'd="M36 54 L54 68 L36 82"'
    cursor = 'd="M62 84 H88"'
    glow = (f'  <path {prompt} fill="none" stroke="{pal[2]}" stroke-width="11" stroke-linecap="round" stroke-linejoin="round" opacity="0.6" filter="url(#softer)"/>\n'
            f'  <path {cursor} fill="none" stroke="{pal[2]}" stroke-width="11" stroke-linecap="round" opacity="0.6" filter="url(#softer)"/>\n')
    lit = (f'  <path {prompt} fill="none" stroke="url(#lit)" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>\n'
           f'  <path {cursor} fill="none" stroke="{hl}" stroke-width="8" stroke-linecap="round"/>\n')
    return bar + glow + lit


def folder(pal):
    hl = pal[3]
    back = 'M28 46 a6 6 0 0 1 6 -6 h18 l8 8 h34 a6 6 0 0 1 6 6 v34 a6 6 0 0 1 -6 6 h-60 a6 6 0 0 1 -6 -6 z'
    front = 'M28 60 a4 4 0 0 1 4 -4 h64 a4 4 0 0 1 4 4 v28 a6 6 0 0 1 -6 6 h-60 a6 6 0 0 1 -6 -6 z'
    return (f'  <path d="{back}" fill="none" stroke="{pal[2]}" stroke-width="8" opacity="0.6" filter="url(#softer)"/>\n'
            f'  <path d="{back}" fill="{PLATE}" stroke="url(#lit)" stroke-width="4" stroke-linejoin="round"/>\n'
            f'  <path d="{front}" fill="url(#lit)" fill-opacity="0.28" stroke="url(#lit)" stroke-width="4" stroke-linejoin="round"/>\n'
            f'  <line x1="40" y1="68" x2="88" y2="68" stroke="{hl}" stroke-width="3" stroke-linecap="round" opacity="0.7"/>\n')


def editor(pal):
    hl = pal[3]
    page = (f'  <rect x="34" y="26" width="48" height="66" rx="7" fill="none" stroke="{pal[2]}" stroke-width="8" opacity="0.6" filter="url(#softer)"/>\n'
            f'  <rect x="34" y="26" width="48" height="66" rx="7" fill="{PLATE}" stroke="url(#lit)" stroke-width="4"/>\n')
    lines = "".join(
        f'  <line x1="43" y1="{y}" x2="{x2}" y2="{y}" stroke="{hl}" stroke-width="3.5" stroke-linecap="round" opacity="0.85"/>\n'
        for y, x2 in ((40, 73), (51, 73), (62, 66), (73, 58)))
    pencil = (f'  <path d="M66 96 L96 66" fill="none" stroke="{pal[2]}" stroke-width="13" stroke-linecap="round" opacity="0.6" filter="url(#softer)"/>\n'
              f'  <path d="M70 92 L96 66" fill="none" stroke="url(#lit)" stroke-width="10" stroke-linecap="round"/>\n'
              f'  <path d="M64 98 L67 87 L75 95 Z" fill="{hl}"/>\n'
              f'  <path d="M89 69 L93 73" stroke="{PLATE}" stroke-width="3"/>\n')
    return page + lines + pencil


def glass(path_d, pal, rim=4):
    """A borderless glass object (like the touchpad-tray icons): soft outer glow,
    dark glass body, glowing gradient rim."""
    return (f'  <path d="{path_d}" fill="none" stroke="{pal[2]}" stroke-width="7" opacity="0.45" filter="url(#soft)"/>\n'
            f'  <path d="{path_d}" fill="url(#body)" stroke="url(#rim)" stroke-width="{rim}" stroke-linejoin="round"/>\n')


def folder_bare(pal):
    hl = pal[3]
    back = 'M12 32 a9 9 0 0 1 9 -9 h28 l11 11 h47 a9 9 0 0 1 9 9 v54 a9 9 0 0 1 -9 9 h-86 a9 9 0 0 1 -9 -9 z'
    front = 'M12 52 a6 6 0 0 1 6 -6 h92 a6 6 0 0 1 6 6 v44 a9 9 0 0 1 -9 9 h-86 a9 9 0 0 1 -9 -9 z'
    return (glass(back, pal)
            + f'  <path d="{front}" fill="url(#lit)" fill-opacity="0.22" stroke="url(#rim)" stroke-width="4" stroke-linejoin="round"/>\n'
            + f'  <line x1="28" y1="60" x2="100" y2="60" stroke="{hl}" stroke-width="3" stroke-linecap="round" opacity="0.6"/>\n')


def editor_bare(pal):
    hl = pal[3]
    page = 'M26 20 a9 9 0 0 1 9 -9 h44 l18 18 v80 a9 9 0 0 1 -9 9 h-53 a9 9 0 0 1 -9 -9 z'
    fold = (f'  <path d="M79 11 v12 a6 6 0 0 0 6 6 h12" fill="none" stroke="url(#rim)" stroke-width="4" stroke-linejoin="round"/>\n')
    lines = "".join(
        f'  <line x1="38" y1="{y}" x2="{x2}" y2="{y}" stroke="{hl}" stroke-width="4" stroke-linecap="round" opacity="0.85"/>\n'
        for y, x2 in ((42, 84), (56, 84), (70, 74), (84, 62)))
    pencil = (f'  <path d="M66 112 L112 66" fill="none" stroke="{pal[2]}" stroke-width="17" stroke-linecap="round" opacity="0.55" filter="url(#softer)"/>\n'
              f'  <path d="M72 106 L112 66" fill="none" stroke="#141821" stroke-width="18" stroke-linecap="round"/>\n'
              f'  <path d="M72 106 L112 66" fill="none" stroke="url(#lit)" stroke-width="12" stroke-linecap="round"/>\n'
              f'  <path d="M62 116 L66 101 L77 112 Z" fill="{hl}" stroke="#141821" stroke-width="2" stroke-linejoin="round"/>\n'
              f'  <path d="M102 72 L106 76" stroke="#141821" stroke-width="3.5"/>\n')
    return glass(page, pal) + fold + lines + pencil


MAGENTA = ("#ff8ad8", "#c03cff", "#f05cff", "#ffe0f7")


def screenshot(pal):
    hl = pal[3]
    # translucent glass inside the selection
    s = (f'  <rect x="18" y="18" width="92" height="92" rx="10" fill="url(#body)" opacity="0.85"/>\n'
         f'  <rect x="18" y="18" width="92" height="92" rx="10" fill="none" stroke="{pal[2]}" stroke-width="2" stroke-dasharray="6 6" opacity="0.7"/>\n')
    # four glowing corner brackets
    corners = ("M14 40 V24 a10 10 0 0 1 10 -10 H40", "M88 14 H104 a10 10 0 0 1 10 10 V40",
               "M114 88 V104 a10 10 0 0 1 -10 10 H88", "M40 114 H24 a10 10 0 0 1 -10 -10 V88")
    for d in corners:
        s += (f'  <path d="{d}" fill="none" stroke="{pal[2]}" stroke-width="11" stroke-linecap="round" stroke-linejoin="round" opacity="0.55" filter="url(#softer)"/>\n'
              f'  <path d="{d}" fill="none" stroke="url(#lit)" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>\n')
    # crosshair with a center ring
    s += (f'  <path d="M64 42 V54 M64 74 V86 M42 64 H54 M74 64 H86" stroke="{hl}" stroke-width="4" stroke-linecap="round"/>\n'
          f'  <circle cx="64" cy="64" r="7" fill="none" stroke="{hl}" stroke-width="3.5"/>\n')
    # spark: the "snap"
    s += (f'  <path d="M98 22 L101 31 L110 34 L101 37 L98 46 L95 37 L86 34 L95 31 Z" fill="{pal[2]}" opacity="0.7" filter="url(#softer)"/>\n'
          f'  <path d="M98 24 L100.5 31.5 L108 34 L100.5 36.5 L98 44 L95.5 36.5 L88 34 L95.5 31.5 Z" fill="{hl}"/>\n')
    return s


def dock_app(pal):
    hl = pal[3]
    # glowing "CD" lettering (own drawing, not a logo)
    letters = ('M47 26 A20 20 0 1 0 47 58'            # C: open arc
               ' M60 22 V62 H70 A20 20 0 0 0 70 22 Z')  # D
    s = (f'  <path d="{letters}" fill="none" stroke="{pal[2]}" stroke-width="12" stroke-linecap="round" stroke-linejoin="round" opacity="0.55" filter="url(#softer)"/>\n'
         f'  <path d="{letters}" fill="none" stroke="url(#lit)" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>\n'
         f'  <path d="{letters}" fill="none" stroke="{hl}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" opacity="0.7"/>\n')
    # miniature glass dock with three tiles in mixed colors
    bar = 'M22 94 a8 8 0 0 1 8 -8 h68 a8 8 0 0 1 8 8 v6 a8 8 0 0 1 -8 8 h-68 a8 8 0 0 1 -8 -8 z'
    s += (f'  <path d="{bar}" fill="none" stroke="{pal[2]}" stroke-width="6" opacity="0.45" filter="url(#soft)"/>\n'
          f'  <path d="{bar}" fill="url(#body)" stroke="url(#rim)" stroke-width="3"/>\n')
    for x, col in ((34, "#ffb347"), (55, "#3fd8ff"), (76, "#f05cff")):
        s += (f'  <rect x="{x - 2}" y="{72}" width="22" height="22" rx="6" fill="{col}" opacity="0.5" filter="url(#softer)"/>\n'
              f'  <rect x="{x}" y="74" width="18" height="18" rx="5" fill="#141821" stroke="{col}" stroke-width="3"/>\n')
    return s


# Remmina's own blue and green (#4a93dd, #20aa73), in Kenny Glow form:
# rim start, rim end, glow, highlight
REMMINA_BLUE = ("#8cc4ff", "#4a93dd", "#5aa6f0", "#d6e9ff")
REMMINA_GREEN = ("#6be3b0", "#20aa73", "#33c98c", "#ccf5e3")


def remote(pal, pal2):
    """Remote desktop (Remmina): a glowing link from a small far-away screen
    to your own screen, which shows the remote desktop's window and pointer."""
    hl, hl2 = pal[3], pal2[3]
    # second palette for the far screen and the link
    extra = (f'  <defs>\n'
             f'    <linearGradient id="rim2" x1="0" y1="0" x2="1" y2="1">'
             f'<stop offset="0" stop-color="{pal2[0]}"/><stop offset="1" stop-color="{pal2[1]}"/></linearGradient>\n'
             f'  </defs>\n')
    # far screen (small, upper left)
    far = 'M8 17 a7 7 0 0 1 7 -7 h38 a7 7 0 0 1 7 7 v22 a7 7 0 0 1 -7 7 h-38 a7 7 0 0 1 -7 -7 z'
    s = extra
    s += (f'  <path d="{far}" fill="none" stroke="{pal2[2]}" stroke-width="6" opacity="0.45" filter="url(#soft)"/>\n'
          f'  <path d="{far}" fill="url(#body)" stroke="url(#rim2)" stroke-width="3.5" stroke-linejoin="round"/>\n'
          f'  <path d="M34 46 V52 M26 54 H42" stroke="url(#rim2)" stroke-width="3.5" stroke-linecap="round"/>\n'
          f'  <rect x="16" y="18" width="20" height="14" rx="3" fill="none" stroke="{hl2}" stroke-width="2.5" opacity="0.8"/>\n')
    # the link: dashed glowing arc with an arrowhead into your screen
    arc = 'M62 24 C86 18 100 24 102 38'
    s += (f'  <path d="{arc}" fill="none" stroke="{pal2[2]}" stroke-width="9" stroke-linecap="round" opacity="0.55" filter="url(#softer)"/>\n'
          f'  <path d="{arc}" fill="none" stroke="{hl2}" stroke-width="4.5" stroke-linecap="round" stroke-dasharray="7 6"/>\n'
          f'  <path d="M95 34 L102.5 44 L109 33" fill="none" stroke="{hl2}" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>\n')
    # your screen (large, lower right) with a stand
    near = 'M34 57 a9 9 0 0 1 9 -9 h66 a9 9 0 0 1 9 9 v38 a9 9 0 0 1 -9 9 h-66 a9 9 0 0 1 -9 -9 z'
    s += glass(near, pal)
    s += f'  <path d="M76 104 V113 M60 116 H92" stroke="url(#rim)" stroke-width="4.5" stroke-linecap="round"/>\n'
    # the remote desktop's window inside, with a pointer
    s += (f'  <rect x="45" y="58" width="44" height="32" rx="4" fill="url(#lit)" fill-opacity="0.18" stroke="{hl}" stroke-width="3"/>\n'
          f'  <line x1="45" y1="66" x2="89" y2="66" stroke="{hl}" stroke-width="2.5" opacity="0.8"/>\n'
          f'  <path d="M92 72 L92 94 L98 88 L102 97 L106 95 L102 86 L110 86 Z" fill="{pal[2]}" opacity="0.6" filter="url(#softer)"/>\n'
          f'  <path d="M92 72 L92 94 L98 88 L102 97 L106 95 L102 86 L110 86 Z" fill="{hl}" stroke="#141821" stroke-width="2" stroke-linejoin="round"/>\n')
    return s


def pi_screen(n, pal, pal2):
    """A remote Pi screen: a glass single-board computer (generic, not a logo)
    with a glowing number badge."""
    hl, hl2 = pal[3], pal2[3]
    extra = (f'  <defs>\n'
             f'    <linearGradient id="rim2" x1="0" y1="0" x2="1" y2="1">'
             f'<stop offset="0" stop-color="{pal2[0]}"/><stop offset="1" stop-color="{pal2[1]}"/></linearGradient>\n'
             f'  </defs>\n')
    board = 'M8 32 a9 9 0 0 1 9 -9 h80 a9 9 0 0 1 9 9 v52 a9 9 0 0 1 -9 9 h-80 a9 9 0 0 1 -9 -9 z'
    s = extra
    # ports sticking out on the right (drawn first, so the board covers their inner end)
    for y in (38, 60):
        s += f'  <rect x="96" y="{y}" width="22" height="16" rx="3" fill="#141821" stroke="url(#rim)" stroke-width="3"/>\n'
    s += glass(board, pal)
    # pin header: two rows along the top edge
    s += "".join(f'  <circle cx="{x}" cy="{y}" r="2.3" fill="{hl}" opacity="0.85"/>\n'
                 for x in range(22, 81, 7) for y in (32, 39))
    # processor chip with legs
    s += (f'  <rect x="26" y="50" width="30" height="30" rx="4" fill="#141821" stroke="{hl}" stroke-width="3"/>\n'
          f'  <rect x="33" y="57" width="16" height="16" rx="2" fill="url(#lit)" opacity="0.5"/>\n')
    for i in range(4):
        x, y = 31 + i * 7, 55 + i * 7
        s += (f'  <path d="M{x} 46 V50 M{x} 80 V84 M22 {y} H26 M56 {y} H60" stroke="{hl}" stroke-width="2.5" stroke-linecap="round" opacity="0.8"/>\n')
    # small parts
    s += (f'  <rect x="66" y="52" width="16" height="10" rx="2" fill="none" stroke="{hl}" stroke-width="2.5" opacity="0.7"/>\n'
          f'  <rect x="66" y="68" width="10" height="10" rx="2" fill="none" stroke="{hl}" stroke-width="2.5" opacity="0.7"/>\n')
    # number badge (lower right)
    cx, cy, r = 94, 98, 23
    digit = {1: f'M{cx-4} {cy-9} L{cx+1} {cy-13} V{cy+12} M{cx-6} {cy+12} H{cx+8}',
             2: f'M{cx-8} {cy-5} a8 8 0 0 1 16 -1 c0 7 -16 10 -16 18 H{cx+9}'}[n]
    s += (f'  <circle cx="{cx}" cy="{cy}" r="{r + 4}" fill="#141821"/>\n'
          f'  <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{pal2[2]}" stroke-width="7" opacity="0.5" filter="url(#soft)"/>\n'
          f'  <circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#body)" stroke="url(#rim2)" stroke-width="4"/>\n'
          f'  <path d="{digit}" fill="none" stroke="{pal2[2]}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round" opacity="0.6" filter="url(#softer)"/>\n'
          f'  <path d="{digit}" fill="none" stroke="{hl2}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>\n')
    return s


SUITE_BLUE = ("#9cc8ff", "#2f7bf0", "#4f95ff", "#dcebff")
SUITE_ORANGE = ("#ffc58a", "#ff7a2f", "#ff9a4d", "#ffe6d0")


def office_suite():
    """Office suite (for ONLYOFFICE and similar): three fanned glass documents -
    slides (orange), spreadsheet (green) and text (blue, in front)."""
    def g(gid, pal):
        return (f'    <linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1">'
                f'<stop offset="0" stop-color="{pal[0]}"/><stop offset="1" stop-color="{pal[1]}"/></linearGradient>\n')
    s = '  <defs>\n' + g("rO", SUITE_ORANGE) + g("rG", GREEN) + g("rB", SUITE_BLUE) + '  </defs>\n'
    page = "M42 22 h44 a7 7 0 0 1 7 7 v70 a7 7 0 0 1 -7 7 h-44 a7 7 0 0 1 -7 -7 v-70 a7 7 0 0 1 7 -7 z"

    def doc(rot, gid, pal, content):
        return (f'  <g transform="rotate({rot} 64 104)">\n'
                f'    <path d="{page}" fill="none" stroke="{pal[2]}" stroke-width="7" opacity="0.45" filter="url(#soft)"/>\n'
                f'    <path d="{page}" fill="url(#body)" stroke="url(#{gid})" stroke-width="4"/>\n'
                f'{content}  </g>\n')

    slides = (f'    <rect x="44" y="34" width="40" height="26" rx="3" fill="none" stroke="{SUITE_ORANGE[3]}" stroke-width="3"/>\n'
              f'    <path d="M48 56 L58 46 L66 52 L72 44 L80 56" fill="none" stroke="{SUITE_ORANGE[2]}" stroke-width="3" stroke-linejoin="round"/>\n')
    sheet = "".join(f'    <path d="M44 {y} H84" stroke="{GREEN[3]}" stroke-width="2.5" opacity="0.7"/>\n' for y in (36, 48, 60, 72))
    sheet += "".join(f'    <path d="M{x} 36 V72" stroke="{GREEN[3]}" stroke-width="2.5" opacity="0.7"/>\n' for x in (57, 70))
    text = (f'    <path d="M44 36 H72" stroke="{SUITE_BLUE[3]}" stroke-width="5" stroke-linecap="round"/>\n'
            + "".join(f'    <path d="M44 {y} H{44 + w}" stroke="{SUITE_BLUE[3]}" stroke-width="3" stroke-linecap="round" opacity="0.6"/>\n'
                      for y, w in ((50, 40), (60, 36), (70, 40), (80, 30), (90, 38))))
    return s + doc(-18, "rO", SUITE_ORANGE, slides) + doc(18, "rG", GREEN, sheet) + doc(0, "rB", SUITE_BLUE, text)


MIXER_VIOLET = ("#c9a6ff", "#7c4dff", "#9b6bff", "#efe4ff")


def mixer():
    """Volume control (pavucontrol): glass mixing desk with three glowing faders."""
    def g(gid, pal):
        return (f'    <linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1">'
                f'<stop offset="0" stop-color="{pal[0]}"/><stop offset="1" stop-color="{pal[1]}"/></linearGradient>\n')
    faders = ((40, 0.35, CYAN, "fC"), (64, 0.75, MAGENTA, "fM"), (88, 0.55, AMBER, "fA"))
    s = '  <defs>\n' + "".join(g(gid, pal) for _, _, pal, gid in faders) + '  </defs>\n'
    panel = "M24 14 h80 a10 10 0 0 1 10 10 v80 a10 10 0 0 1 -10 10 h-80 a10 10 0 0 1 -10 -10 v-80 a10 10 0 0 1 10 -10 z"
    s += glass(panel, MIXER_VIOLET)
    top, bot = 28, 100
    for x, level, pal, gid in faders:
        y = bot - (bot - top) * level
        s += (f'  <path d="M{x} {top} V{bot}" stroke="#0d1017" stroke-width="8" stroke-linecap="round"/>\n'
              f'  <path d="M{x} {y:.1f} V{bot}" stroke="{pal[2]}" stroke-width="8" stroke-linecap="round" opacity="0.55" filter="url(#softer)"/>\n'
              f'  <path d="M{x} {y:.1f} V{bot}" stroke="{pal[2]}" stroke-width="5" stroke-linecap="round"/>\n'
              f'  <rect x="{x - 10}" y="{y - 6:.1f}" width="20" height="12" rx="4" fill="#141821" stroke="{pal[3]}" stroke-width="3"/>\n'
              f'  <path d="M{x - 5} {y:.1f} H{x + 5}" stroke="{pal[3]}" stroke-width="2" stroke-linecap="round"/>\n')
    return s


STEEL = ("#b8d4f0", "#4a6c96", "#7aa0cc", "#e2eefa")


def partition_editor():
    """Partition editor (GParted): steel glass drive, top view, with its platter
    split into coloured pie slices (partitions), a spindle hub and a read arm."""
    import math
    cx, cy, r = 60, 66, 38
    s = ""
    case = "M16 18 a10 10 0 0 1 10 -10 h76 a10 10 0 0 1 10 10 v92 a10 10 0 0 1 -10 10 h-76 a10 10 0 0 1 -10 -10 z"
    s += glass(case, STEEL)
    # platter slices
    slices = ((0.40, CYAN), (0.28, MAGENTA), (0.20, AMBER), (0.12, GREEN))
    a = -90.0
    gap = 4.0
    for frac, pal in slices:
        a0, a1 = a + gap / 2, a + frac * 360 - gap / 2
        x0, y0 = cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0))
        x1, y1 = cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1))
        large = 1 if (a1 - a0) > 180 else 0
        d = f"M{cx} {cy} L{x0:.2f} {y0:.2f} A{r} {r} 0 {large} 1 {x1:.2f} {y1:.2f} Z"
        s += (f'  <path d="{d}" fill="{pal[2]}" opacity="0.5" filter="url(#softer)"/>\n'
              f'  <path d="{d}" fill="{pal[1]}" stroke="{pal[3]}" stroke-width="2" stroke-linejoin="round"/>\n')
        a += frac * 360
    # spindle hub
    s += (f'  <circle cx="{cx}" cy="{cy}" r="11" fill="#141821" stroke="{STEEL[3]}" stroke-width="3"/>\n'
          f'  <circle cx="{cx}" cy="{cy}" r="3" fill="{STEEL[3]}"/>\n')
    # read arm from the lower-right corner
    s += (f'  <circle cx="98" cy="104" r="7" fill="#141821" stroke="{STEEL[3]}" stroke-width="3"/>\n'
          f'  <path d="M98 104 L80 74" stroke="{STEEL[0]}" stroke-width="5" stroke-linecap="round"/>\n'
          f'  <circle cx="80" cy="74" r="3.5" fill="{STEEL[3]}"/>\n')
    # screws
    s += "".join(f'  <circle cx="{x}" cy="{y}" r="2" fill="{STEEL[3]}" opacity="0.6"/>\n'
                 for x, y in ((24, 16), (104, 16), (24, 112)))
    return s


def task_manager():
    """Task manager / system monitor: steel glass panel with a glowing CPU graph
    and two usage meters."""
    s = ('  <defs>\n'
         f'    <linearGradient id="area" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{GREEN[2]}" stop-opacity="0.55"/>'
         f'<stop offset="1" stop-color="{GREEN[2]}" stop-opacity="0"/></linearGradient>\n'
         '  </defs>\n')
    panel = "M16 22 a10 10 0 0 1 10 -10 h76 a10 10 0 0 1 10 10 v84 a10 10 0 0 1 -10 10 h-76 a10 10 0 0 1 -10 -10 z"
    s += glass(panel, STEEL)
    # graph grid
    s += "".join(f'  <path d="M26 {y} H102" stroke="{STEEL[3]}" stroke-width="1.5" opacity="0.18"/>\n' for y in (30, 46, 62))
    # CPU line + area
    pts = [(26, 64), (34, 58), (42, 61), (50, 44), (58, 50), (66, 30), (74, 42), (82, 36), (90, 52), (102, 40)]
    line = "M" + " L".join(f"{x} {y}" for x, y in pts)
    s += (f'  <path d="{line} L102 72 L26 72 Z" fill="url(#area)"/>\n'
          f'  <path d="{line}" fill="none" stroke="{GREEN[2]}" stroke-width="8" stroke-linejoin="round" stroke-linecap="round" opacity="0.5" filter="url(#softer)"/>\n'
          f'  <path d="{line}" fill="none" stroke="{GREEN[0]}" stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round"/>\n'
          f'  <path d="M26 72 H102" stroke="{STEEL[3]}" stroke-width="2" opacity="0.5"/>\n')
    # memory / swap meters
    for y, frac, pal in ((86, 0.62, CYAN), (100, 0.28, MAGENTA)):
        w = 76 * frac
        s += (f'  <rect x="26" y="{y - 4}" width="76" height="8" rx="4" fill="#0d1017"/>\n'
              f'  <rect x="26" y="{y - 4}" width="{w:.1f}" height="8" rx="4" fill="{pal[2]}" opacity="0.55" filter="url(#softer)"/>\n'
              f'  <rect x="26" y="{y - 4}" width="{w:.1f}" height="8" rx="4" fill="{pal[2]}"/>\n')
    return s


def network_settings():
    """Advanced network configuration (nm-connection-editor): cyan glass router
    with two antennas, status lights and signal waves."""
    import math
    s = ""
    # antennas
    for x, tilt in ((34, -10), (94, 10)):
        s += (f'  <g transform="rotate({tilt} {x} 72)">\n'
              f'    <path d="M{x} 72 V26" stroke="{CYAN[2]}" stroke-width="10" stroke-linecap="round" opacity="0.4" filter="url(#softer)"/>\n'
              f'    <path d="M{x} 72 V26" stroke="{CYAN[1]}" stroke-width="6" stroke-linecap="round"/>\n'
              f'    <path d="M{x - 1} 66 V30" stroke="{CYAN[3]}" stroke-width="2" stroke-linecap="round" opacity="0.7"/>\n'
              '  </g>\n')
    # signal waves between the antennas
    for r, op in ((12, 1.0), (22, 0.8)):
        a0, a1 = -140, -40
        x0, y0 = 64 + r * math.cos(math.radians(a0)), 58 + r * math.sin(math.radians(a0))
        x1, y1 = 64 + r * math.cos(math.radians(a1)), 58 + r * math.sin(math.radians(a1))
        d = f"M{x0:.1f} {y0:.1f} A{r} {r} 0 0 1 {x1:.1f} {y1:.1f}"
        s += (f'  <path d="{d}" fill="none" stroke="{CYAN[2]}" stroke-width="8" stroke-linecap="round" opacity="{0.5 * op}" filter="url(#softer)"/>\n'
              f'  <path d="{d}" fill="none" stroke="url(#lit)" stroke-width="4.5" stroke-linecap="round" opacity="{op}"/>\n')
    s += f'  <circle cx="64" cy="58" r="3.5" fill="{CYAN[3]}"/>\n'
    # router body
    body = "M18 80 a10 10 0 0 1 10 -10 h72 a10 10 0 0 1 10 10 v16 a10 10 0 0 1 -10 10 h-72 a10 10 0 0 1 -10 -10 z"
    s += glass(body, CYAN)
    # status lights
    for x, pal in ((34, GREEN), (48, GREEN), (62, CYAN), (76, AMBER)):
        s += (f'  <circle cx="{x}" cy="88" r="4.8" fill="{pal[2]}" opacity="0.7" filter="url(#softer)"/>\n'
              f'  <circle cx="{x}" cy="88" r="3.4" fill="{pal[0]}"/>\n')
    s += f'  <path d="M88 88 H98" stroke="{CYAN[3]}" stroke-width="3" stroke-linecap="round" opacity="0.5"/>\n'
    # feet
    s += f'  <path d="M30 110 H40 M88 110 H98" stroke="{CYAN[1]}" stroke-width="4" stroke-linecap="round"/>\n'
    return s


def build():
    return {
        "roxterm": svg(defs(GREEN) + tile(GREEN) + terminal(GREEN)),
        "system-file-manager": svg(defs(AMBER) + folder_bare(AMBER)),
        "l3afpad": svg(defs(CYAN) + editor_bare(CYAN)),
        "cairo-dock": svg(defs(CYAN) + dock_app(CYAN)),
        "org.flameshot.Flameshot": svg(defs(MAGENTA) + screenshot(MAGENTA)),
        "flameshot": svg(defs(MAGENTA) + screenshot(MAGENTA)),
        "flameshot-tray": svg(defs(MAGENTA) + screenshot(MAGENTA)),
        "org.remmina.Remmina": svg(defs(REMMINA_BLUE) + remote(REMMINA_BLUE, REMMINA_GREEN)),
        "org.remmina.Remmina-status": svg(defs(REMMINA_BLUE) + remote(REMMINA_BLUE, REMMINA_GREEN)),
        "remmina": svg(defs(REMMINA_BLUE) + remote(REMMINA_BLUE, REMMINA_GREEN)),
        "kenny-office-suite": svg(defs(SUITE_BLUE) + office_suite()),
        "multimedia-volume-control": svg(defs(MIXER_VIOLET) + mixer()),
        "gparted": svg(defs(STEEL) + partition_editor()),
        "preferences-system-network": svg(defs(CYAN) + network_settings()),
        "nm-connection-editor": svg(defs(CYAN) + network_settings()),
        "org.xfce.taskmanager": svg(defs(STEEL) + task_manager()),
        "xfce4-taskmanager": svg(defs(STEEL) + task_manager()),
        "lxtask": svg(defs(STEEL) + task_manager()),
        "utilities-system-monitor": svg(defs(STEEL) + task_manager()),
        "org.pulseaudio.pavucontrol": svg(defs(MIXER_VIOLET) + mixer()),
        "onlyoffice-desktopeditors": svg(defs(SUITE_BLUE) + office_suite()),
        "kenny-pi-screen-1": svg(defs(REMMINA_GREEN) + pi_screen(1, REMMINA_GREEN, REMMINA_BLUE)),
        "kenny-pi-screen-2": svg(defs(REMMINA_GREEN) + pi_screen(2, REMMINA_GREEN, REMMINA_BLUE)),
    }


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    icons = build()
    for name, data in icons.items():
        with open(os.path.join(out, name + ".svg"), "w") as fh:
            fh.write(data)
    print(f"wrote {len(icons)} icons to {out}")


if __name__ == "__main__":
    main()
