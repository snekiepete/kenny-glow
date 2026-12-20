#!/usr/bin/env bash
# Kenny Glow: install the themes from this repo as real copies (not links) in your home folder.
#
#   ./install.sh              install / update everything
#   ./install.sh --uninstall  remove what this script installs from your home folder
#
# What goes where:
#   Kenny-Glow, Kenny-Glow-Denim              icon themes    -> ~/.local/share/icons/
#   cursors/*                                 cursor themes  -> ~/.local/share/icons/
#   themes/Kenny-Glow*                        GTK + Openbox  -> ~/.themes/
#   cairo-dock/clock/*                        clock themes   -> ~/.config/cairo-dock/extras/clock/
#   cairo-dock/gauges/*                       gauge themes   -> ~/.config/cairo-dock/extras/gauges/
#   cairo-dock/theme/*                        dock themes    -> ~/.config/cairo-dock/themes/
#     (a dock theme you saved yourself under the same name is kept, not overwritten)
# System copies: if a Kenny Glow theme is also installed system-wide (/usr/share/icons or
# /usr/share/themes, which the login screen reads), that copy is refreshed too (asks for sudo).
# Boot themes (rEFInd, Plymouth) are installed by their own packages, not here.
set -euo pipefail
REPO="$(cd "$(dirname "$0")" && pwd)"
ICONS=~/.local/share/icons THEMES=~/.themes CD=~/.config/cairo-dock
UNINSTALL=0; [ "${1:-}" = "--uninstall" ] && UNINSTALL=1

# src|destination folder|kind   (kind "keep": don't overwrite a real folder the user owns)
items() {
  for d in Kenny-Glow Kenny-Glow-Denim; do [ -d "$REPO/$d" ] && echo "$REPO/$d|$ICONS|copy"; done
  for d in "$REPO"/cursors/*/; do [ -d "$d" ] && echo "${d%/}|$ICONS|copy"; done
  for d in "$REPO"/themes/Kenny-Glow*/; do [ -d "$d" ] && echo "${d%/}|$THEMES|copy"; done
  for d in "$REPO"/cairo-dock/clock/*/; do [ -d "$d" ] && echo "${d%/}|$CD/extras/clock|copy"; done
  for d in "$REPO"/cairo-dock/gauges/*/; do [ -d "$d" ] && echo "${d%/}|$CD/extras/gauges|copy"; done
  for d in "$REPO"/cairo-dock/theme/*/; do [ -d "$d" ] && echo "${d%/}|$CD/themes|keep"; done
  true
}

place() {   # copy src into dir, replacing a link or an older copy
  local src="$1" dir="$2" kind="$3" name dest
  name=$(basename "$src"); dest="$dir/$name"
  mkdir -p "$dir"
  if [ "$kind" = keep ] && [ -d "$dest" ] && [ ! -L "$dest" ]; then
    echo "  kept      $dest (your own saved copy)"; return
  fi
  rm -rf "$dest.kg-new"; cp -a "$src" "$dest.kg-new"
  rm -rf "$dest"; mv "$dest.kg-new" "$dest"
  echo "  installed $dest"
}

refresh_system() {   # system-wide copy the login screen uses, only if already there
  # icon themes go to /usr/share/icons and GTK themes to /usr/share/themes, never crossed:
  # the icon theme and the GTK theme are both named Kenny-Glow
  local src="$1" sysdir="$2" sys
  sys="$sysdir/$(basename "$src")"
  [ -d "$sys" ] || return 0
  sudo rm -rf "$sys"; sudo cp -a "$src" "$sys"
  if [ -f "$sys/icon-theme.cache" ]; then sudo gtk-update-icon-cache -q -f -t "$sys" || true; fi
  echo "  refreshed $sys"
}

if [ $UNINSTALL = 1 ]; then
  echo "Removing Kenny Glow themes from your home folder:"
  items | while IFS='|' read -r src dir kind; do
    dest="$dir/$(basename "$src")"
    if [ "$kind" = keep ] && [ -d "$dest" ] && [ ! -L "$dest" ]; then echo "  kept      $dest"; continue; fi
    [ -e "$dest" ] || [ -L "$dest" ] || continue
    rm -rf "$dest"; echo "  removed   $dest"
  done
  echo "Dock themes in ~/.config/cairo-dock/themes and system-wide copies in /usr/share were left alone."
  exit 0
fi

echo "Installing Kenny Glow from $REPO:"
items | while IFS='|' read -r src dir kind; do place "$src" "$dir" "$kind"; done
items | while IFS='|' read -r src dir kind; do
  case "$dir" in
    "$ICONS") refresh_system "$src" /usr/share/icons;;
    "$THEMES") refresh_system "$src" /usr/share/themes;;
  esac
done
# drop any leftover links into an old repo location (e.g. after moving the repo)
find "$ICONS" "$THEMES" "$CD/extras/clock" "$CD/extras/gauges" "$CD/themes" -maxdepth 1 -xtype l -name 'Kenny-Glow*' -print -delete 2>/dev/null | sed 's/^/  removed dead link /' || true
echo "Done."
