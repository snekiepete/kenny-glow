#!/usr/bin/env python3
"""Kenny Glow themes for Thunderbird (WebExtension themes, Thunderbird 115+).

Usage: gen_thunderbird_theme.py OUTDIR
  writes OUTDIR/kenny-glow/ and OUTDIR/kenny-glow-denim/ (manifest.json each) and
  OUTDIR/kenny-glow.xpi, OUTDIR/kenny-glow-denim.xpi (install from Thunderbird's Add-ons Manager:
  gear > Install Add-on From File).
"""
import json, os, sys, zipfile

BASE = {   # dark glass, matching the GTK and Openbox themes
    "frame": "#141821", "frame_inactive": "#12151c",
    "tab_selected": "#232a37", "tab_text": "#e6edf7", "tab_background_text": "#aab3c5",
    "toolbar": "#1d2330", "toolbar_text": "#e6edf7",
    "toolbar_field": "#10141c", "toolbar_field_text": "#e6edf7", "toolbar_field_border": "#2b3140",
    "toolbar_field_focus": "#10141c", "toolbar_field_text_focus": "#ffffff",
    "toolbar_top_separator": "#0c0f16", "toolbar_bottom_separator": "#0c0f16",
    "toolbar_vertical_separator": "#2b3140",
    "popup": "#1d2330", "popup_text": "#e6edf7", "popup_border": "#3a4356",
    "popup_highlight_text": "#ffffff",
    "sidebar": "#10141c", "sidebar_text": "#e6edf7", "sidebar_border": "#0c0f16",
    "sidebar_highlight_text": "#ffffff",
    "icons_attention": "#ffb347",
}
ACCENTS = {
    # name: (theme id suffix, display name, glow, light, deep selection)
    "kenny-glow": ("Kenny Glow", "#3fd8ff", "#5ef2ff", "#1a86b8"),
    "kenny-glow-denim": ("Kenny Glow Denim", "#3d82e6", "#5f9ff2", "#2560b0"),
}


def rgba(hexc, a):
    r, g, b = (int(hexc[i:i + 2], 16) for i in (1, 3, 5))
    return f"rgba({r}, {g}, {b}, {a})"


def manifest(key, name, glow, light, deep):
    colors = dict(BASE)
    colors.update({
        "tab_line": glow, "tab_loading": glow,
        "toolbar_field_border_focus": glow, "toolbar_field_highlight": deep,
        "toolbar_field_highlight_text": "#ffffff",
        "button_background_hover": rgba(glow, 0.16), "button_background_active": rgba(glow, 0.32),
        "icons": light,
        "popup_highlight": deep, "sidebar_highlight": deep,
    })
    return {
        "manifest_version": 2,
        "name": name,
        "version": "1.0",
        "description": f"{name}: dark glass with a {('cyan' if key == 'kenny-glow' else 'denim')} glow, "
                       "to match the Kenny Glow desktop.",
        "author": "Jeff Peterson",
        "browser_specific_settings": {"gecko": {"id": f"{key}@snekiepete.github.io", "strict_min_version": "115.0"}},
        "theme": {"colors": colors},
    }


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    for key, (name, glow, light, deep) in ACCENTS.items():
        d = os.path.join(out, key)
        os.makedirs(d, exist_ok=True)
        m = json.dumps(manifest(key, name, glow, light, deep), indent=2) + "\n"
        open(os.path.join(d, "manifest.json"), "w").write(m)
        with zipfile.ZipFile(os.path.join(out, key + ".xpi"), "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("manifest.json", m)
        print("wrote", os.path.join(out, key + ".xpi"))


if __name__ == "__main__":
    main()
