#!/usr/bin/env python3
"""ROG Control Center tray icons: the ROG icon, always the same, with a Kenny Glow glass graphics
card as the badge showing the RTX GPU's power state:

  rog-control-center-gpu-sleeping  - cyan card with a crescent moon (dGPU asleep, saving power)
  rog-control-center-gpu-active    - red card with a lit fan (dGPU in use)
  rog-control-center-gpu-off       - grey card with a slash (dGPU switched off)

The ROG icon is Jeff's glowing ROG artwork from this theme (256x256/apps/rog-control-center.png),
falling back to the one the rog-control-center-x11 package installs. The results are git-ignored.
The cards come from gen_rog_icons.py.
Run after installing/updating rog-control-center-x11:
  gen_rog_eye_icons.py Kenny-Glow/scalable/apps
"""
import base64
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_rog_icons  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
THEME_BASE = os.path.join(HERE, "..", "Kenny-Glow", "256x256", "apps", "rog-control-center.png")
BASE = THEME_BASE if os.path.isfile(THEME_BASE) else "/usr/share/icons/hicolor/512x512/apps/rog-control-center.png"
NAMES = ("rog-control-center-gpu-sleeping", "rog-control-center-gpu-active", "rog-control-center-gpu-off")
# the card badge, scaled so it covers about the same area as the round status badges (centre 100,100,
# radius 23 in the 128 icon); the card's own centre is (66, 62) in its 128 box and it's 96 wide
BS = 66
BX, BY = 100 - 66 * BS / 128, 100 - 62 * BS / 128


def nested(card_svg, prefix):
    """The card SVG as a nested <svg> placed in the lower-right corner, ids made unique."""
    inner = re.sub(r"^<\?xml[^>]*>\s*", "", card_svg)
    inner = re.sub(r"<svg\b[^>]*>", f'<svg x="{BX:.1f}" y="{BY:.1f}" width="{BS}" height="{BS}" viewBox="0 0 128 128">', inner, count=1)
    ids = set(re.findall(r'id="([^"]+)"', inner))
    for i in sorted(ids, key=len, reverse=True):
        inner = re.sub(rf'id="{re.escape(i)}"', f'id="{prefix}{i}"', inner)
        inner = inner.replace(f"url(#{i})", f"url(#{prefix}{i})").replace(f'href="#{i}"', f'href="#{prefix}{i}"')
    return inner


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    base = sys.argv[2] if len(sys.argv) > 2 else BASE
    if not os.path.isfile(base):
        sys.exit(f"{base} not found (install rog-control-center-x11 first)")
    os.makedirs(out, exist_ok=True)
    with open(base, "rb") as fh:
        b64 = base64.b64encode(fh.read()).decode()
    cards = gen_rog_icons.build(tray=True)
    for name in NAMES:
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 128 128">\n'
               f'<image x="0" y="0" width="128" height="128" xlink:href="data:image/png;base64,{b64}"/>\n'
               + nested(cards[name], "b_") + "\n</svg>\n")
        with open(os.path.join(out, name + ".svg"), "w") as fh:
            fh.write(svg)
    print(f"wrote {len(NAMES)} ROG tray icons with card badges to {out}")


if __name__ == "__main__":
    main()
