#!/usr/bin/env python3
"""ROG Control Center tray icons: the ROG artwork with the standard Kenny Glow tray badge
(kenny_badge.py) showing the RTX GPU's power state, with NVIDIA's green eye mark inside
(grey with a slash when the GPU is off); the rim colour gives the state:

  rog-control-center-gpu-sleeping  - theme colour (cyan / denim): dGPU asleep, saving power
  rog-control-center-gpu-active    - amber: dGPU in use
  rog-control-center-gpu-off       - grey with a slash: dGPU switched off

The ROG artwork is Jeff's glowing ROG icon from this theme (256x256/apps/rog-control-center.png),
falling back to the one the rog-control-center-x11 package installs. The results are git-ignored.
  gen_rog_eye_icons.py Kenny-Glow-Cyan/scalable/apps
"""
import base64
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kenny_badge import badge_svg, OK, ATTN, IDLE  # noqa: E402

THEME_BASE = os.path.join(HERE, "..", "Kenny-Glow-Cyan", "256x256", "apps", "rog-control-center.png")
BASE = THEME_BASE if os.path.isfile(THEME_BASE) else "/usr/share/icons/hicolor/512x512/apps/rog-control-center.png"
STATES = {"rog-control-center-gpu-sleeping": ("nvidia", OK),
          "rog-control-center-gpu-active": ("nvidia", ATTN),
          "rog-control-center-gpu-off": ("nvidia-off", IDLE)}


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    base = sys.argv[2] if len(sys.argv) > 2 else BASE
    if not os.path.isfile(base):
        sys.exit(f"{base} not found")
    os.makedirs(out, exist_ok=True)
    with open(base, "rb") as fh:
        b64 = base64.b64encode(fh.read()).decode()
    for name, (kind, cols) in STATES.items():
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 128 128">\n'
               f'<image x="-9.9" y="-17.5" width="142.6" height="142.6" xlink:href="data:image/png;base64,{b64}"/>\n'
               + badge_svg(kind, cols) + "\n</svg>\n")
        with open(os.path.join(out, name + ".svg"), "w") as fh:
            fh.write(svg)
    print(f"wrote {len(STATES)} ROG tray icons to {out}")


if __name__ == "__main__":
    main()
