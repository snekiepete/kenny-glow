#!/usr/bin/env python3
"""Build a colour variant of Kenny Glow, e.g. Kenny-Glow-Denim.

Usage (from the repo root):  python3 tools/make_variant.py denim
                             python3 tools/make_variant.py denim --dock [SOURCE_DOCK_THEME]

What it makes:
  Kenny-Glow-<Name>/             icon theme that inherits Kenny-Glow-Cyan; holds only the icons that change
  themes/Kenny-Glow-<Name>/      Openbox theme (and index.theme)

How:
  1. Every icon generator in tools/ is run from a temporary copy in which the cyan palette is
     swapped for the variant's palette, so generated icons come out exactly as designed.
     Each result replaces the icon of the same name wherever it lives in Kenny-Glow-Cyan/.
  2. Every other icon (hand-drawn SVGs, raster PNG sets) is recoloured: cyan hues are moved to the
     variant's hue. SVG colours are rewritten in place; PNGs need python-pillow and python-numpy.
  3. The Openbox theme generator is run the same way as in step 1.
Icons that don't contain cyan are left out, so they fall through to Kenny-Glow-Cyan.

With --dock it makes the Cairo-Dock side instead:
  cairo-dock/clock/Kenny-Glow-<Name>/         clock theme
  cairo-dock/gauges/Kenny-Glow-<Name>-*/      gauge themes (volume, battery)
  cairo-dock/theme/Kenny-Glow-<Name>/         full dock theme, made from SOURCE_DOCK_THEME
                                              (default: cairo-dock/theme/Kenny-Glow-Cyan): cyan colours
                                              and images recoloured, and its clock and gauge
                                              themes pointed at the variant's
"""
import colorsys, os, re, shutil, subprocess, sys, tempfile

CYAN = ("#5ef2ff", "#2f7bff", "#3fd8ff", "#c4f9ff")   # rim start, rim end, glow, highlight

VARIANTS = {
    # name: (theme suffix, palette, target hue for the light end, for the deep end, value scale light/deep)
    "denim": ("Denim", ("#5f9ff2", "#1550b0", "#3d82e6", "#cfe2fb"), 214, 217, 0.95, 0.69),
}

# generators that don't make icons for the icon theme (or need their own handling)
SKIP_GENS = {"gen_openbox_theme.py", "gen_gtk_theme.py", "gen_clock_theme.py", "gen_dock_gauges.py",
             "gen_rog_eye_icons.py", "gen_thunderbird_tray.py"}


def hx(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def mix(c1, c2, t):
    a, b = hx(c1), hx(c2)
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(a, b))


# other cyans used by the GTK theme generator; swapped through the hue shift
EXTRA_CYANS = ("#1a86b8", "#0f5f86", "#3fb8e0", "#155f86", "#d8f6ff")


def colour_map(p, shift=None):
    """Exact swaps for the cyan colours that appear literally in the generators."""
    a, b, g, h = p
    extra = {c: shift.hexcol(c) for c in EXTRA_CYANS} if shift else {}
    return extra | {"#5ef2ff": a, "#2f7bff": b, "#3fd8ff": g, "#c4f9ff": h,
            "#9ff8ff": mix(a, "#ffffff", 0.4), "#34b4f0": mix(g, b, 0.5), "#2f9fc4": mix(g, "#000000", 0.25),
            "#1f5f8a": mix(b, "#000000", 0.45), "#174a70": mix(b, "#000000", 0.55),
            "#0f3554": mix(b, "#000000", 0.67), "#0a2740": mix(b, "#000000", 0.77),
            "#2a8fb0": mix(g, "#000000", 0.3)}


class HueShift:
    """Move cyan hues (light cyan ~186deg .. deep blue ~218deg) to the variant's hue, darkening the
    deep end; colours outside 165-228deg or with little saturation are left alone."""

    def __init__(self, h_light, h_deep, v_light, v_deep):
        self.hl, self.hd, self.vl, self.vd = h_light / 360, h_deep / 360, v_light, v_deep

    def weight(self, h, s, v=1.0):
        if v < 0.25:                      # dark glass and backgrounds keep their colour
            return 0.0
        hd = h * 360
        if hd < 165 or hd > 228:
            return 0.0
        w = min(1.0, (hd - 165) / 7) if hd < 172 else (min(1.0, (228 - hd) / 6) if hd > 222 else 1.0)
        return w * max(0.0, min(1.0, (s - 0.12) / 0.13)) * min(1.0, (v - 0.25) / 0.15)

    def rgb(self, r, g, b):
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        w = self.weight(h, s, v)
        if w <= 0:
            return r, g, b
        t = max(0.0, min(1.0, (h * 360 - 186) / 32))
        nh = self.hl + (self.hd - self.hl) * t
        nv = v * (self.vl + (self.vd - self.vl) * t)
        ns = min(1.0, s * (1 + 0.07 * t))
        nr, ng, nb = colorsys.hsv_to_rgb(nh, ns, nv)
        return tuple(round(o + (n * 255 - o) * w) for o, n in zip((r, g, b), (nr, ng, nb)))

    def hexcol(self, c):
        r, g, b = hx(c)
        return "#%02x%02x%02x" % self.rgb(r, g, b)

    def svg(self, text):
        def sub6(m):
            return self.hexcol(m.group(0))

        def sub3(m):
            c = m.group(0)
            return self.hexcol("#" + "".join(ch * 2 for ch in c[1:]))
        text = re.sub(r"#[0-9a-fA-F]{6}\b", sub6, text)
        text = re.sub(r"(?<=[\"':;(\s])#[0-9a-fA-F]{3}\b", sub3, text)
        return text

    def png(self, src, dst):
        """Returns True if the image had enough cyan to be worth writing."""
        try:
            import numpy as np
            from PIL import Image
        except ImportError:
            return None
        im = Image.open(src).convert("RGBA")
        a = np.asarray(im).astype(np.float32) / 255
        rgb, al = a[..., :3], a[..., 3]
        out, w = self.array(rgb)
        if (w * al).sum() < 0.004 * al.sum() + 1:
            return False
        res = np.concatenate([out, al[..., None]], -1)
        Image.fromarray((np.clip(res, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(dst, format="PNG")
        return True

    def array(self, rgb):
        """Recolour a float RGB array (0..1, HxWx3); returns (new array, per-pixel weight)."""
        import numpy as np
        mx, mn = rgb.max(-1), rgb.min(-1)
        v, d = mx, mx - mn
        s = np.where(mx > 0, d / np.maximum(mx, 1e-6), 0)
        r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        dd = np.maximum(d, 1e-6)
        h = np.where(mx == r, ((g - b) / dd) % 6, np.where(mx == g, (b - r) / dd + 2, (r - g) / dd + 4)) * 60
        h = np.where(d > 0, h, 0)
        w = np.clip((h - 165) / 7, 0, 1) * np.clip((228 - h) / 6, 0, 1) * np.clip((s - 0.12) / 0.13, 0, 1) * np.clip((v - 0.25) / 0.15, 0, 1)
        t = np.clip((h - 186) / 32, 0, 1)
        nh = (self.hl + (self.hd - self.hl) * t) * 360
        nv = v * (self.vl + (self.vd - self.vl) * t)
        ns = np.minimum(1, s * (1 + 0.07 * t))
        c = nv * ns
        x = c * (1 - np.abs((nh / 60) % 2 - 1))
        m = nv - c
        z = np.zeros_like(c)
        sec = (nh // 60).astype(int) % 6
        rr = np.choose(sec, [c, x, z, z, x, c])
        gg = np.choose(sec, [x, c, c, x, z, z])
        bb = np.choose(sec, [z, z, x, c, c, x])
        new = np.stack([rr + m, gg + m, bb + m], -1)
        return rgb + (new - rgb) * w[..., None], w


def swapped_tools(repo, cmap, tmp):
    """A copy of tools/ with the cyan colours swapped for the variant's."""
    tools = os.path.join(tmp, "tools")
    shutil.copytree(os.path.join(repo, "tools"), tools, symlinks=True,
                    ignore=shutil.ignore_patterns("__pycache__"))
    for root, _, files in os.walk(tools):
        for f in files:
            if f.endswith((".py", ".scss")):
                p = os.path.join(root, f)
                s = open(p).read()
                n = re.sub(r"#[0-9a-fA-F]{6}\b", lambda m: cmap.get(m.group(0).lower(), m.group(0)), s)
                if n != s:
                    open(p, "w").write(n)
    return tools


FLOATS = re.compile(r"^(?P<k>[^#=\n]+=)(?P<v>[ \t]*[0-9.]+;[ \t]*[0-9.]+;[ \t]*[0-9.]+(?:;[ \t]*[0-9.]+)?;?)[ \t]*$", re.M)


def dock(variant, src):
    suffix, pal, hl, hd, vl, vd = VARIANTS[variant]
    repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    name = f"Kenny-Glow-{suffix}"
    shift = HueShift(hl, hd, vl, vd)
    cmap = colour_map(pal, shift)
    cd = os.path.join(repo, "cairo-dock")
    src = src or os.path.join(cd, "theme", "Kenny-Glow-Cyan")
    src = os.path.realpath(src)
    tmp = tempfile.mkdtemp(prefix="kg-dock-")
    try:
        tools = swapped_tools(repo, cmap, tmp)
        # clock
        g = os.path.join(tools, "gen_clock_theme.py")
        if os.path.exists(g):
            out = os.path.join(cd, "clock", name)
            shutil.rmtree(out, ignore_errors=True)
            subprocess.run([sys.executable, g, out], check=True, capture_output=True)
            print(f"  clock theme: cairo-dock/clock/{name}")
        # gauges: Kenny-Glow-Cyan-Volume -> Kenny-Glow-<Name>-Volume
        g = os.path.join(tools, "gen_dock_gauges.py")
        if os.path.exists(g):
            out = os.path.join(tmp, "gauges-out")
            subprocess.run([sys.executable, g, out], check=True, capture_output=True)
            for d in sorted(os.listdir(os.path.join(out, "gauges"))):
                nd = d.replace("Kenny-Glow-Cyan", name, 1)
                dst = os.path.join(cd, "gauges", nd)
                shutil.rmtree(dst, ignore_errors=True)
                shutil.copytree(os.path.join(out, "gauges", d), dst)
                x = os.path.join(dst, "theme.xml")
                t = open(x).read().replace("<name>Kenny Glow Cyan ", f"<name>Kenny Glow {suffix} ")
                open(x, "w").write(t)
                print(f"  gauge theme: cairo-dock/gauges/{nd}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # the dock theme
    dst = os.path.join(cd, "theme", name)
    shutil.rmtree(dst, ignore_errors=True)
    shutil.copytree(src, dst, symlinks=False, ignore=shutil.ignore_patterns("*.bak", "*~"))
    n_col = n_img = 0
    ref = re.compile(r"Kenny-Glow-Cyan(?!-" + suffix + r")(?=$|[;\s\n]|-Volume|-Battery)", re.M)

    def floats(m):
        nonlocal n_col
        parts = [x.strip() for x in m.group("v").strip().rstrip(";").split(";")]
        r, g, b = (max(0.0, min(1.0, float(x))) for x in parts[:3])
        nr, ng, nb = shift.rgb(round(r * 255), round(g * 255), round(b * 255))
        if (nr, ng, nb) == (round(r * 255), round(g * 255), round(b * 255)):
            return m.group(0)
        n_col += 1
        new = [f"{nr / 255:.3f}", f"{ng / 255:.3f}", f"{nb / 255:.3f}"] + parts[3:]
        return m.group("k") + ";".join(new) + ";"
    for root, _, files in os.walk(dst):
        for f in files:
            p = os.path.join(root, f)
            if f.endswith((".conf", ".desktop")) or f == "readme":
                t = open(p, encoding="utf-8", errors="surrogateescape").read()
                n = FLOATS.sub(floats, t)
                n = ref.sub(name, n)
                if f == "readme":
                    n = n.replace("Kenny Glow", f"Kenny Glow {suffix}", 1)
                if n != t:
                    open(p, "w", encoding="utf-8", errors="surrogateescape").write(n)
            elif f.endswith(".svg"):
                t = open(p, encoding="utf-8", errors="surrogateescape").read()
                n = shift.svg(t)
                if n != t:
                    open(p, "w", encoding="utf-8", errors="surrogateescape").write(n)
                    n_img += 1
            elif f.endswith(".png") or f == "preview":
                if shift.png(p, p + ".new"):
                    os.replace(p + ".new", p)
                    n_img += 1
                elif os.path.exists(p + ".new"):
                    os.remove(p + ".new")
    print(f"  dock theme: cairo-dock/theme/{name} ({n_col} colours, {n_img} images recoloured)")


def main():
    if len(sys.argv) >= 3 and sys.argv[2] == "--dock" and sys.argv[1] in VARIANTS:
        dock(sys.argv[1], sys.argv[3] if len(sys.argv) > 3 else None)
        return
    if len(sys.argv) != 2 or sys.argv[1] not in VARIANTS:
        sys.exit("usage: make_variant.py {" + ",".join(VARIANTS) + "} [--dock [SOURCE_DOCK_THEME]]")
    suffix, pal, hl, hd, vl, vd = VARIANTS[sys.argv[1]]
    repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    src_theme = os.path.join(repo, "Kenny-Glow-Cyan")
    name = f"Kenny-Glow-{suffix}"
    dst_theme = os.path.join(repo, name)
    shift = HueShift(hl, hd, vl, vd)
    cmap = colour_map(pal, shift)

    # index of the base theme: icon file name -> relative paths
    where = {}
    for root, _, files in os.walk(src_theme):
        for f in files:
            rel = os.path.relpath(os.path.join(root, f), src_theme)
            where.setdefault(f, []).append(rel)

    shutil.rmtree(dst_theme, ignore_errors=True)
    os.makedirs(dst_theme)
    written = set()

    def put(rel, data=None, link=None, copy_from=None):
        p = os.path.join(dst_theme, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        if link is not None:
            if os.path.lexists(p):
                os.remove(p)
            os.symlink(link, p)
        elif copy_from is not None:
            shutil.copyfile(copy_from, p)
        else:
            open(p, "w").write(data)
        written.add(rel)

    tmp = tempfile.mkdtemp(prefix="kg-variant-")
    try:
        # 1. generators with the palette swapped
        tools = swapped_tools(repo, cmap, tmp)
        gens = sorted(f for f in os.listdir(tools) if f.startswith("gen_") and f.endswith(".py") and f not in SKIP_GENS)
        n_gen = 0
        for g in gens:
            out = os.path.join(tmp, "out", g[:-3])
            os.makedirs(out)
            r = subprocess.run([sys.executable, os.path.join(tools, g), out], cwd=repo,
                               capture_output=True, text=True, timeout=600)
            if r.returncode:
                print(f"  {g}: skipped (it exited with an error; its icons get recoloured instead)")
                continue
            for root, _, files in os.walk(out):
                for f in files:
                    p = os.path.join(root, f)
                    for rel in where.get(f, []):
                        if os.path.islink(os.path.join(src_theme, rel)):
                            continue
                        if os.path.islink(p) or open(p, "rb").read() == open(os.path.join(src_theme, rel), "rb").read():
                            continue        # no cyan in it: leave it to Kenny-Glow-Cyan
                        put(rel, copy_from=p)
                        n_gen += 1
        print(f"  {n_gen} generated icons rebuilt in {suffix}")

        # 2. everything else: recolour
        n_svg = n_png = 0
        no_png = False
        for root, _, files in os.walk(src_theme):
            for f in files:
                p = os.path.join(root, f)
                rel = os.path.relpath(p, src_theme)
                if rel in written or os.path.islink(p) or rel == "index.theme":
                    continue
                if f.endswith(".svg"):
                    s = open(p, encoding="utf-8", errors="surrogateescape").read()
                    if 'kenny-variant: keep' in s:    # drawn in its own colours on purpose
                        continue
                    n = shift.svg(s)
                    if n != s:
                        d = os.path.join(dst_theme, rel)
                        os.makedirs(os.path.dirname(d), exist_ok=True)
                        open(d, "w", encoding="utf-8", errors="surrogateescape").write(n)
                        written.add(rel)
                        n_svg += 1
                elif f.endswith(".png"):
                    d = os.path.join(dst_theme, rel)
                    os.makedirs(os.path.dirname(d), exist_ok=True)
                    art_override = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art', suffix.lower(), f)
                    if os.path.exists(art_override):    # hand-tuned art for this variant: resize, don't recolour
                        from PIL import Image
                        size = Image.open(p).size
                        Image.open(art_override).convert('RGBA').resize(size, Image.LANCZOS).save(d, format='PNG')
                        ok = True
                    else:
                        ok = shift.png(p, d)
                    if ok is None:
                        no_png = True
                    elif ok:
                        written.add(rel)
                        n_png += 1
        print(f"  {n_svg} SVG and {n_png} PNG icons recoloured")
        if no_png:
            print("  PNG icons were left cyan: install python-pillow and python-numpy, then run this again")

        # symlinks whose target exists in the variant (aliases like org.mozilla.Thunderbird.png)
        for root, _, files in os.walk(src_theme):
            for f in files:
                p = os.path.join(root, f)
                if not os.path.islink(p):
                    continue
                rel = os.path.relpath(p, src_theme)
                tgt = os.readlink(p)
                tgt_rel = os.path.normpath(os.path.join(os.path.dirname(rel), tgt))
                if tgt_rel in written:
                    put(rel, link=tgt)

        # index.theme: same directories, inherits the cyan theme for everything not here
        it = open(os.path.join(src_theme, "index.theme")).read()
        it = re.sub(r"^Name=.*$", f"Name=Kenny Glow {suffix}", it, count=1, flags=re.M)
        it = re.sub(r"^Comment=.*$", f"Comment=Kenny Glow in {suffix.lower()} (inherits Kenny Glow Cyan)", it, count=1, flags=re.M)
        it = re.sub(r"^Inherits=(.*)$", r"Inherits=Kenny-Glow-Cyan,\1", it, count=1, flags=re.M)
        put("index.theme", it)
        # empty dirs from failed PNG writes
        for root, dirs, files in os.walk(dst_theme, topdown=False):
            for f in files:
                rel = os.path.relpath(os.path.join(root, f), dst_theme)
                if rel not in written:
                    os.remove(os.path.join(root, f))
            if not os.listdir(root):
                os.rmdir(root)

        # extras that live outside the icon theme: SysTray-X tray icons for Thunderbird
        stx = os.path.join(repo, "extras", "systray-x")
        if os.path.isdir(stx):
            out = os.path.join(stx, sys.argv[1])
            os.makedirs(out, exist_ok=True)
            n = sum(1 for f in sorted(os.listdir(stx)) if f.endswith(".png")
                    and shift.png(os.path.join(stx, f), os.path.join(out, f)))
            print(f"  {n} SysTray-X tray icons written to extras/systray-x/{sys.argv[1]}/")

        # 3. Openbox theme
        obgen = os.path.join(tools, "gen_openbox_theme.py")
        if os.path.exists(obgen):
            obdir = os.path.join(repo, "themes", name)
            shutil.rmtree(os.path.join(obdir, "openbox-3"), ignore_errors=True)
            subprocess.run([sys.executable, obgen, os.path.join(obdir, "openbox-3")], cwd=repo, check=True,
                           capture_output=True)
            # GTK 2/3 theme
            gtkgen = os.path.join(tools, "gen_gtk_theme.py")
            has_gtk = False
            if os.path.exists(gtkgen):
                if shutil.which("sassc"):
                    r = subprocess.run([sys.executable, gtkgen, os.path.join(obdir, "gtk-3.0")], cwd=repo,
                                       capture_output=True, text=True)
                    has_gtk = r.returncode == 0
                    print(f"  GTK theme written to themes/{name}/gtk-3.0 and gtk-2.0" if has_gtk
                          else f"  GTK theme failed: {r.stderr.strip()[-300:]}")
                else:
                    print("  GTK theme skipped: install sassc (sudo pacman -S sassc) and run this again")
            base_it = os.path.join(repo, "themes", "Kenny-Glow-Cyan", "index.theme")
            if os.path.exists(base_it):
                t = open(base_it).read()
                t = re.sub(r"^Name=.*$", f"Name=Kenny Glow {suffix}", t, flags=re.M)
                t = re.sub(r"^IconTheme=.*$", f"IconTheme={name}", t, flags=re.M)
                if has_gtk:
                    t = re.sub(r"^GtkTheme=.*$", f"GtkTheme={name}", t, flags=re.M)
                open(os.path.join(obdir, "index.theme"), "w").write(t)
            print(f"  Openbox theme written to themes/{name}/openbox-3")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"{name} done.")


if __name__ == "__main__":
    main()
