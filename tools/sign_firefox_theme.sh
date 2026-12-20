#!/usr/bin/env bash
# Sign the Kenny Glow Firefox themes with Mozilla as *unlisted* add-ons (private: not published on
# addons.mozilla.org), so release Firefox will keep them installed.
#
#   tools/sign_firefox_theme.sh            sign both themes (cyan + Denim)
#   tools/sign_firefox_theme.sh denim      sign just one (kenny-glow-<name>)
#
# Needs your API keys in ~/.config/kenny-glow/amo.env (AMO_JWT_ISSUER=..., AMO_JWT_SECRET=...),
# from https://addons.mozilla.org/developers/addon/api/key/ - never put them in the repo.
# Mozilla signs each version only once: after changing a theme, raise VERSION in
# tools/gen_firefox_theme.py and rebuild before signing again.
# Signed files land in extras/firefox-theme/signed/<theme>.xpi
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
KEYS=~/.config/kenny-glow/amo.env
[ -f "$KEYS" ] || { echo "missing $KEYS (AMO_JWT_ISSUER / AMO_JWT_SECRET)"; exit 1; }
# shellcheck disable=SC1090
. "$KEYS"
[ -n "${AMO_JWT_ISSUER:-}" ] && [ -n "${AMO_JWT_SECRET:-}" ] || { echo "$KEYS needs both values"; exit 1; }
command -v npx >/dev/null || { echo "npx not found: sudo pacman -S nodejs npm"; exit 1; }

FX="$REPO/extras/firefox-theme"
themes=(kenny-glow kenny-glow-denim)
[ -n "${1:-}" ] && themes=("kenny-glow-$1")
[ "${1:-}" = cyan ] && themes=(kenny-glow)
mkdir -p "$FX/signed"
for t in "${themes[@]}"; do
  [ -f "$FX/$t/manifest.json" ] || { echo "no $FX/$t/manifest.json"; exit 1; }
  ver=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["version"])' "$FX/$t/manifest.json")
  echo "== signing $t $ver (unlisted; Mozilla's check can take a few minutes)"
  tmp=$(mktemp -d)
  # keys go in through the environment, never on the command line (npx prints its command line)
  WEB_EXT_API_KEY="$AMO_JWT_ISSUER" WEB_EXT_API_SECRET="$AMO_JWT_SECRET" \
    npx --yes --loglevel=error web-ext@latest sign --channel=unlisted --source-dir "$FX/$t" \
      --artifacts-dir "$tmp" --approval-timeout 900000
  f=$(ls -t "$tmp"/*.xpi | head -1)
  mv "$f" "$FX/signed/$t.xpi"; rm -rf "$tmp"
  echo "   signed: $FX/signed/$t.xpi"
done
