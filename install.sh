#!/usr/bin/env bash
# Kenny Glow: install the themes from this repo as real copies (not links) in your home folder.
#
#   ./install.sh              install / update everything in your home folder (+ login-screen theme copies)
#   ./install.sh --system     refresh the boot and login art: rEFInd, Plymouth, login background (sudo)
#   ./install.sh --uninstall  remove what this script installs from your home folder
#
# What goes where:
#   Kenny-Glow-Cyan, Kenny-Glow-Denim         icon themes    -> ~/.local/share/icons/
#   Kenny-Glow (hidden stand-in, old name)    icon themes    -> ~/.local/share/icons/
#   cursors/*                                 cursor themes  -> ~/.local/share/icons/
#   themes/Kenny-Glow*                        GTK + Openbox  -> ~/.themes/
#   cairo-dock/clock/*                        clock themes   -> ~/.config/cairo-dock/extras/clock/
#   cairo-dock/gauges/*                       gauge themes   -> ~/.config/cairo-dock/extras/gauges/
#   cairo-dock/theme/*                        dock themes    -> ~/.config/cairo-dock/themes/
#     (a dock theme you saved yourself under the same name is kept, not overwritten)
#   extras/thunderbird-theme/*.xpi            Thunderbird themes: an installed copy in your
#                                             Thunderbird profile is updated (seen at next start)
#   extras/firefox-theme/signed/*.xpi         Firefox themes (Mozilla-signed): same, for Firefox
#   steam-theme/*                             Steam client themes -> ~/.steam/steam/millennium/themes/
#                                             (only when Millennium is installed; pick one in Steam)
# System copies: if a Kenny Glow theme is also installed system-wide (/usr/share/icons or
# /usr/share/themes, which the login screen reads), that copy is refreshed too (asks for sudo).
# --system only refreshes what is already installed (it never switches themes or adds new ones):
#   refind/<theme>       -> <EFI partition>/EFI/refind/themes/<theme>
#   plymouth/<theme>     -> /usr/share/plymouth/themes/<theme>  (boot image rebuilt if the active theme changed)
#   login background     -> /usr/share/backgrounds/kenny-glow/<file>  (files matched by name in the repo)
set -euo pipefail
REPO="$(cd "$(dirname "$0")" && pwd)"
ICONS=~/.local/share/icons THEMES=~/.themes CD=~/.config/cairo-dock
UNINSTALL=0; [ "${1:-}" = "--uninstall" ] && UNINSTALL=1
SYSTEM=0; [ "${1:-}" = "--system" ] && SYSTEM=1

# src|destination folder|kind   (kind "keep": don't overwrite a real folder the user owns)
items() {
  for d in Kenny-Glow Kenny-Glow-Cyan Kenny-Glow-Denim; do [ -d "$REPO/$d" ] && echo "$REPO/$d|$ICONS|copy"; done
  for d in "$REPO"/cursors/*/; do [ -d "$d" ] && echo "${d%/}|$ICONS|copy"; done
  for d in "$REPO"/themes/Kenny-Glow*/; do [ -d "$d" ] && echo "${d%/}|$THEMES|copy"; done
  for d in "$REPO"/cairo-dock/clock/*/; do [ -d "$d" ] && echo "${d%/}|$CD/extras/clock|copy"; done
  for d in "$REPO"/cairo-dock/gauges/*/; do [ -d "$d" ] && echo "${d%/}|$CD/extras/gauges|copy"; done
  for d in "$REPO"/cairo-dock/theme/*/; do [ -d "$d" ] && echo "${d%/}|$CD/themes|keep"; done
  if [ -d ~/.steam/steam/millennium/themes ]; then
    for d in "$REPO"/steam-theme/*/; do [ -d "$d" ] && echo "${d%/}|$HOME/.steam/steam/millennium/themes|copy"; done
  fi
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
  # the icon theme and the GTK theme are both named Kenny-Glow-Cyan
  local src="$1" sysdir="$2" sys
  sys="$sysdir/$(basename "$src")"
  [ -d "$sys" ] || return 0
  sudo rm -rf "$sys"; sudo cp -a "$src" "$sys"
  if [ -f "$sys/icon-theme.cache" ]; then sudo gtk-update-icon-cache -q -f -t "$sys" || true; fi
  echo "  refreshed $sys"
}

if [ $SYSTEM = 1 ]; then
  echo "Refreshing Kenny Glow boot and login art from $REPO:"
  # rEFInd, on the EFI partition (wherever it is mounted)
  rd=""; for e in /efi /boot/efi /boot; do sudo test -d "$e/EFI/refind" && { rd="$e/EFI/refind"; break; }; done
  if [ -n "$rd" ]; then
    for t in "$REPO"/refind/*/; do
      t=${t%/}; n=$(basename "$t")
      sudo test -d "$rd/themes/$n" || continue
      if sudo diff -rq "$t" "$rd/themes/$n" >/dev/null 2>&1; then echo "  up to date $rd/themes/$n"; continue; fi
      sudo rm -rf "$rd/themes/$n"; sudo cp -r "$t" "$rd/themes/$n"; echo "  refreshed $rd/themes/$n"
    done
  else echo "  (rEFInd not found, skipped)"; fi
  # Plymouth
  active=$(sed -n 's/^Theme=//p' /etc/plymouth/plymouthd.conf 2>/dev/null | head -1)
  rebuild=0
  for t in "$REPO"/plymouth/*/; do
    t=${t%/}; n=$(basename "$t"); dst=/usr/share/plymouth/themes/$n
    [ -d "$dst" ] || continue
    if diff -rq "$t" "$dst" >/dev/null 2>&1; then echo "  up to date $dst"; continue; fi
    sudo rm -rf "$dst"; sudo cp -r "$t" "$dst"; echo "  refreshed $dst"
    [ "$n" = "$active" ] && rebuild=1
  done
  if [ $rebuild = 1 ]; then
    echo "  the active boot splash ($active) changed: rebuilding the boot image"
    if command -v mkinitcpio >/dev/null; then sudo mkinitcpio -P >/dev/null && echo "  boot image rebuilt (mkinitcpio)"
    elif command -v dracut >/dev/null; then sudo dracut --force >/dev/null && echo "  boot image rebuilt (dracut)"
    else echo "  rebuild your initramfs yourself (no mkinitcpio or dracut found)"; fi
  fi
  # login screen background and logo: refresh files that exist under the same name in the repo
  bg=/usr/share/backgrounds/kenny-glow
  if [ -d "$bg" ]; then
    for f in "$bg"/*; do
      [ -f "$f" ] || continue
      src=$(find "$REPO" -path "$REPO/.git" -prune -o -type f -name "$(basename "$f")" -print | head -1)
      [ -n "$src" ] || { echo "  kept       $f (not in the repo)"; continue; }
      if cmp -s "$src" "$f"; then echo "  up to date $f"; else sudo install -m644 "$src" "$f"; echo "  refreshed $f"; fi
    done
  fi
  echo "Done."
  exit 0
fi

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
# Thunderbird and Firefox themes: update the copy kept in the app's profile, if that theme is installed
for x in "$REPO"/extras/thunderbird-theme/*.xpi "$REPO"/extras/firefox-theme/signed/*.xpi; do
  [ -f "$x" ] || continue
  id=$(python3 -c 'import json,sys,zipfile; m=json.loads(zipfile.ZipFile(sys.argv[1]).read("manifest.json")); g=(m.get("browser_specific_settings") or m.get("applications") or {}).get("gecko",{}); print(g.get("id",""))' "$x" 2>/dev/null || true)
  [ -n "$id" ] || continue
  for prof in ~/.thunderbird/*/ ~/.config/thunderbird/*/ ~/.mozilla/firefox/*/ ~/.config/mozilla/firefox/*/; do
    dst="${prof}extensions/$id.xpi"
    [ -f "$dst" ] || continue
    if cmp -s "$x" "$dst"; then echo "  up to date $dst"; continue; fi
    cp "$x" "$dst.kg-new" && mv "$dst.kg-new" "$dst"
    echo "  updated   $dst  (seen the next time the app starts)"
  done
done
# Kenny Glow became Kenny Glow Cyan (1.1.0): set aside home copies installed under the old
# names that have no stand-in (the icon and cursor themes under the old names are hidden
# stand-ins, refreshed above), so pickers don't show the old theme twice
old_copies=~/.local/share/kenny-glow-old-copies
for o in "$THEMES/Kenny-Glow" "$CD/extras/clock/Kenny-Glow" "$CD/extras/gauges/Kenny-Glow-Battery" "$CD/extras/gauges/Kenny-Glow-Volume"; do
  [ -d "$o" ] && [ ! -L "$o" ] || continue
  mkdir -p "$old_copies"; rm -rf "$old_copies/$(basename "$o")"; mv "$o" "$old_copies/"
  echo "  set aside $o (old name; now Kenny-Glow-Cyan) -> $old_copies/"
done
# drop any leftover links into an old repo location (e.g. after moving the repo)
find "$ICONS" "$THEMES" "$CD/extras/clock" "$CD/extras/gauges" "$CD/themes" -maxdepth 1 -xtype l -name 'Kenny-Glow*' -print -delete 2>/dev/null | sed 's/^/  removed dead link /' || true
echo "Done."
