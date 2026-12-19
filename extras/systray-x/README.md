# Kenny Glow icons for Thunderbird's SysTray-X tray icon

- `thunderbird-tray.png`: no unread mail
- `thunderbird-tray-unread.png`: unread mail (amber glass envelope, like the PCManFM folder icon)

SysTray-X → Preferences → Icon:
- Default icon: Custom icon → `thunderbird-tray.png`
- Unread mail icon: Custom icon → `thunderbird-tray-unread.png`
- Display unread message count: off

Rebuild with `python3 tools/gen_thunderbird_tray.py Kenny-Glow/512x512/apps/thunderbird.png extras/systray-x`.
