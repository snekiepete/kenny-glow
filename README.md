# Kenny Glow

A "glass + glow" icon theme: dark glass bodies with glowing gradient rims.
Rim colors carry meaning: cyan = active/connected, amber = in progress/weak,
gray + red slash = off/disconnected.

Inherits from elementary, then Adwaita, then hicolor, so only redrawn icons change.

## Contents
- `Kenny-Glow/` - the theme itself (symlink it into `~/.local/share/icons/`)
- `tools/gen_nm_icons.py` - regenerates the nm-applet icons:
  `python3 tools/gen_nm_icons.py Kenny-Glow/scalable/apps`

## Covered so far
- nm-applet: Wi-Fi signal (+secure), wired (+secure), no connection,
  connecting animation (3 stages x 11 frames), VPN active and connecting
- touchpad-tray: on/off
