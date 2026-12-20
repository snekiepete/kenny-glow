#!/usr/bin/env python3
"""Kenny Glow themes for Firefox (WebExtension themes): the same dark glass and cyan / denim glow as the
Thunderbird themes (colours shared from gen_thunderbird_theme.py), plus Firefox's own pages.

Usage: gen_firefox_theme.py OUTDIR
  writes OUTDIR/kenny-glow/ and OUTDIR/kenny-glow-denim/ (manifest.json each) and the two .xpi files.
  Release Firefox installs only Mozilla-signed themes for good: sign them as unlisted add-ons
  (free; tools/sign_firefox_theme.sh). To try one first: about:debugging > This Firefox >
  Load Temporary Add-on (lasts until Firefox closes).
"""
import json, os, sys, zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_thunderbird_theme import BASE, ACCENTS, rgba  # noqa: E402

VERSION = "1.0"


def manifest(key, name, glow, light, deep):
    colors = dict(BASE)
    colors.update({
        "tab_line": glow, "tab_loading": glow,
        "tab_background_separator": "#2b3140",
        "toolbar_field_border_focus": glow, "toolbar_field_highlight": deep,
        "toolbar_field_highlight_text": "#ffffff",
        "button_background_hover": rgba(glow, 0.16), "button_background_active": rgba(glow, 0.32),
        "icons": light,
        "popup_highlight": deep, "sidebar_highlight": deep,
        # Firefox's new-tab and home pages
        "ntp_background": "#0c0f16", "ntp_text": "#e6edf7", "ntp_card_background": "#1d2330",
    })
    return {
        "manifest_version": 2,
        "name": name,   # Mozilla refuses add-on names containing "Firefox"
        "version": VERSION,
        "description": f"{name}: dark glass with a {('cyan' if key == 'kenny-glow' else 'denim')} glow, "
                       "to match the Kenny Glow desktop.",
        "author": "Jeff Peterson",
        "browser_specific_settings": {"gecko": {"id": f"firefox-{key}@snekiepete.github.io",
                                                "strict_min_version": "128.0"}},
        "theme": {"colors": colors},
    }


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    for key, (name, glow, light, deep) in ACCENTS.items():
        m = manifest(key, name, glow, light, deep)
        d = os.path.join(out, key)
        os.makedirs(d, exist_ok=True)
        text = json.dumps(m, indent=2) + "\n"
        open(os.path.join(d, "manifest.json"), "w").write(text)
        with zipfile.ZipFile(os.path.join(out, key + ".xpi"), "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("manifest.json", text)
        print("wrote", os.path.join(out, key + ".xpi"))


if __name__ == "__main__":
    main()
