# Kenny Glow

A "glass + glow" icon theme: dark glass bodies with glowing gradient rims.
Rim colors carry meaning: cyan = active/connected, amber = in progress/weak,
gray + red slash = off/disconnected.

Inherits from elementary, then Adwaita, then hicolor, so only redrawn icons change.

## Contents
- Names: the original is **Kenny Glow Cyan** (`Kenny-Glow-Cyan`), the default is **Kenny Glow Denim**
  (`Kenny-Glow-Denim`). `Kenny-Glow/` and `cursors/Kenny-Glow-Cursors/` are hidden stand-ins under
  the old names (they only inherit the Cyan themes) so settings from before the rename keep working.
- `Kenny-Glow-Cyan/` - the theme itself (symlink it into `~/.local/share/icons/`)
- `tools/gen_session_icons.py` - regenerates the session icons:
  `python3 tools/gen_session_icons.py Kenny-Glow-Cyan/scalable/apps`
- `tools/gen_dock_icons.py` - regenerates dock icons (start-here):
  `python3 tools/gen_dock_icons.py Kenny-Glow-Cyan/scalable/apps`
- `tools/gen_app_icons.py` - regenerates application icons (roxterm):
  `python3 tools/gen_app_icons.py Kenny-Glow-Cyan/scalable/apps`
- `cairo-dock/` - Cairo-Dock images: running-app indicator, separator, grouped-windows badge
- `cairo-dock/clock/Kenny-Glow-Cyan/` - analog theme for the Clock applet (copy to /usr/share/cairo-dock/plug-ins/clock/themes/)
- `cairo-dock/theme/Kenny-Glow-Cyan/` - full Cairo-Dock theme (copy to ~/.config/cairo-dock/themes/ and load it from the Themes manager)
- `tools/gen_clock_theme.py` - regenerates the Clock applet theme:
  `python3 tools/gen_clock_theme.py cairo-dock/clock/Kenny-Glow-Cyan`
- `tools/gen_nm_icons.py` - regenerates the nm-applet icons:
  `python3 tools/gen_nm_icons.py Kenny-Glow-Cyan/scalable/apps`

## Covered so far
- nm-applet: Wi-Fi signal (+secure), wired (+secure), no connection,
  connecting animation (3 stages x 11 frames), VPN active and connecting
- touchpad-tray: on/off
- session (GMenu Session submenu, Logout applet): shut down, restart, log out,
  lock screen, switch user, suspend, hibernate, scheduled shut-down (appointment-soon), run (system-run)
- dock: start-here (Applications Menu / GMenu); the Logout applet uses system-shutdown
- apps: Firefox (third-party GPL icon, see CREDITS.md); Cairo-Dock (glowing CD over a mini dock); Flameshot (magenta selection frame); roxterm (green glow); PCManFM (system-file-manager) and l3afpad as borderless glass objects
- style: most app icons and nm-applet are borderless glass objects (like touchpad-tray); roxterm, session and menu icons keep the glass tile

## Setup
1. Icon theme: `ln -sfn "$PWD/Kenny-Glow-Cyan" ~/.local/share/icons/Kenny-Glow-Cyan`, then select it:
   - with xfsettingsd running: `xfconf-query -c xsettings -p /Net/IconThemeName -s Kenny-Glow-Cyan`
   - otherwise: `gtk-icon-theme-name=Kenny-Glow-Cyan` in `~/.config/gtk-3.0/settings.ini`
2. Bigger menu icons in GTK menus (optional): `xfconf-query -c xsettings -p /Gtk/IconSizes -n -t string -s "gtk-menu=32,32"`
3. Fonts: the dock theme uses Aptos (labels, dialogs, menus). Aptos is Microsoft's font and is
   not included here; install it separately, or change the fonts in the dock's settings.
4. Dock theme: copy `cairo-dock/theme/Kenny-Glow-Cyan` to `~/.config/cairo-dock/themes/` and load it
   from Cairo-Dock's Themes manager.

## License
GPL-3.0-or-later (see `LICENSE`). Third-party icons and their credits are listed in `CREDITS.md`.
5. Cairo-Dock's own menu icon is a fixed file, not a theme icon. To use the Kenny Glow one:
   `sudo cp Kenny-Glow-Cyan/scalable/apps/cairo-dock.svg /usr/share/cairo-dock/cairo-dock.svg`
   and add `NoUpgrade = usr/share/cairo-dock/cairo-dock.svg` under `[options]` in `/etc/pacman.conf`
   so package updates keep it (the stock file is then saved as `.pacnew`).

## Installing

```bash
./install.sh              # install or update every theme (real copies, not links)
./install.sh --system     # refresh rEFInd, Plymouth and the login background (sudo)
./install.sh --uninstall  # remove them from your home folder
```

Icons and cursors go to `~/.local/share/icons`, GTK and Openbox themes to `~/.themes`, and the
Cairo-Dock clock, gauge and dock themes to `~/.config/cairo-dock`. System-wide copies in `/usr/share`
(used by the login screen) are refreshed when present.
