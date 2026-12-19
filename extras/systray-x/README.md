# Kenny Glow icons for Thunderbird's SysTray-X tray icon

- `thunderbird-tray.png`: no unread mail
- `thunderbird-tray-unread.png`: unread mail. SysTray-X draws the count inside the badge.

SysTray-X → Preferences → Icon:
- Default icon: Custom icon → `thunderbird-tray.png`
- Unread mail icon: Custom icon → `thunderbird-tray-unread.png`
- Display unread message count: on. Number colour `#ffffff`, size `4`, alignment *Middle center*,
  margins left `144`, top `144`, right `0`, bottom `0` (centres the number in the badge).

Rebuild with `python3 tools/gen_thunderbird_tray.py Kenny-Glow/512x512/apps/thunderbird.png extras/systray-x`.
