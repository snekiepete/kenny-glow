#!/usr/bin/env python3
"""Touchpad tray icons (touchpad-tray): the Kenny Glow glass touchpad with the standard tray badge
(kenny_badge.py): theme colour "ON" when the touchpad is enabled, red "OFF" when it's disabled.
Usage (from the repo root): python3 tools/gen_touchpad_tray_icons.py [OUT_DIR]  (default Kenny-Glow-Cyan/scalable/apps)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kenny_badge import badge_svg, OK, BAD  # noqa: E402

TOUCHPAD = """
  <defs>
    <radialGradient id="on-body" cx="0.38" cy="0.28" r="0.85">
      <stop offset="0" stop-color="#3b647b"/>
      <stop offset="0.55" stop-color="#212f4b"/>
      <stop offset="1" stop-color="#0c0f16"/>
    </radialGradient>
    <linearGradient id="on-rim" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#cffbff"/>
      <stop offset="0.18" stop-color="#5ef2ff"/>
      <stop offset="0.4" stop-color="#235cbf"/>
      <stop offset="0.55" stop-color="#a6f8ff"/>
      <stop offset="0.75" stop-color="#2f7bff"/>
      <stop offset="1" stop-color="#1c4a99"/>
    </linearGradient>
    <linearGradient id="on-lines" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#5ef2ff"/><stop offset="1" stop-color="#2f7bff"/>
    </linearGradient>
    <linearGradient id="on-under" x1="0" y1="1" x2="0" y2="0">
      <stop offset="0" stop-color="#3fd8ff" stop-opacity="0.5"/>
      <stop offset="0.28" stop-color="#3fd8ff" stop-opacity="0.1"/>
      <stop offset="0.45" stop-color="#3fd8ff" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="on-gloss" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#ffffff" stop-opacity="0.36"/>
      <stop offset="0.38" stop-color="#ffffff" stop-opacity="0.08"/>
      <stop offset="0.42" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <filter id="on-soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="4"/></filter>
    <filter id="on-drop" x="-30%" y="-30%" width="160%" height="170%"><feGaussianBlur stdDeviation="3.5"/></filter>
    <radialGradient id="on-glow" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="#5ef2ff" stop-opacity="0.85"/>
      <stop offset="1" stop-color="#5ef2ff" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="on-pearl" cx="0.38" cy="0.32" r="0.7">
      <stop offset="0" stop-color="#ffffff"/>
      <stop offset="0.45" stop-color="#c4f9ff"/>
      <stop offset="1" stop-color="#5ec8ff"/>
    </radialGradient>
  </defs>
  <rect x="14" y="18" width="100" height="92" rx="18" fill="none" stroke="#3fd8ff" stroke-width="6" opacity="0.45" filter="url(#on-soft)"/>
  <rect x="14" y="18" width="100" height="92" rx="18" fill="#000000" opacity="0.45" filter="url(#on-drop)" transform="translate(0 4)"/>
  <rect x="14" y="18" width="100" height="92" rx="18" fill="url(#on-body)"/>
  <rect x="14" y="18" width="100" height="92" rx="18" fill="url(#on-under)"/>
  <rect x="14" y="18" width="100" height="92" rx="18" fill="url(#on-gloss)"/>
  <rect x="14" y="18" width="100" height="92" rx="18" fill="none" stroke="#05070b" stroke-width="6.5" opacity="0.7"/>
  <rect x="14" y="18" width="100" height="92" rx="18" fill="none" stroke="url(#on-rim)" stroke-width="4"/>
  <rect x="14" y="18" width="100" height="92" rx="18" fill="none" stroke="#ffffff" stroke-width="1.2" opacity="0.55"/>
  <line x1="22" y1="86" x2="106" y2="86" stroke="url(#on-lines)" stroke-width="2.5" opacity="0.8"/>
  <line x1="22" y1="86" x2="106" y2="86" stroke="#ffffff" stroke-width="0.8" opacity="0.5"/>
  <line x1="64" y1="86" x2="64" y2="104" stroke="url(#on-lines)" stroke-width="2.5" opacity="0.8"/>
  <line x1="64" y1="86" x2="64" y2="104" stroke="#ffffff" stroke-width="0.8" opacity="0.5"/>
  <path d="M28 70 Q44 60 54 54" fill="none" stroke="#5ef2ff" stroke-width="3.5" stroke-linecap="round" stroke-dasharray="1 7" opacity="0.8"/>
  <circle cx="64" cy="50" r="24" fill="url(#on-glow)"/>
  <circle cx="64" cy="50" r="16" fill="none" stroke="#5ef2ff" stroke-width="2" opacity="0.6"/>
  <circle cx="64" cy="50" r="16" fill="none" stroke="#ffffff" stroke-width="0.7" opacity="0.4"/>
  <circle cx="64" cy="50" r="8.5" fill="url(#on-pearl)"/>
  <ellipse cx="61.5" cy="46.5" rx="3.6" ry="2.2" fill="#ffffff" opacity="0.85"/>
"""


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join("Kenny-Glow-Cyan", "scalable", "apps")
    os.makedirs(out, exist_ok=True)
    for name, text, cols in (("touchpad-tray-on", "ON", OK), ("touchpad-tray-off", "OFF", BAD)):
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128">'
               + TOUCHPAD + badge_svg("text", cols, text) + "</svg>\n")
        with open(os.path.join(out, name + ".svg"), "w") as fh:
            fh.write(svg)
    print("wrote touchpad-tray-on.svg and touchpad-tray-off.svg to", out)


if __name__ == "__main__":
    main()
