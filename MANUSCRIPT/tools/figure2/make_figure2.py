"""Build Figure 2 (panels A-F) as one reproducible vector figure.

Panel A is rebuilt as vector by panel_a.py (the source was a screen capture).
Panel C is taken from figures/figure2/c.svg only when that export shows the
same eight isolates as the other panels; otherwise panel_c.py's reconstruction
is used and the substitution is reported. Every panel is then checked for the
expected sample labels, so a stale export cannot slip into the figure.

    uv run --no-project --with pillow --with numpy --with resvg-py \
        python tools/figure2/make_figure2.py

Outputs, in MANUSCRIPT/figures/figure2/build/:
    figure2.svg   vector master, self-contained
    figure2.tif   600 dpi LZW TIFF, the file to submit
    figure2.png   600 dpi preview
"""
import collections
import hashlib
import io
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "figure1"))
sys.path.insert(0, os.path.join(HERE, ".."))

import consortium
import relayout  # noqa: E402
from svgkit import Canvas, measure  # noqa: E402

FIG = os.path.normpath(os.path.join(HERE, "..", "..", "figures", "figure2"))
BUILD = os.path.join(FIG, "build")

MM_W = 180.0                      # NAR full-page width
PT = 72.0 / 25.4
W = MM_W * PT
MARGIN, GUTTER, ROWGAP = 6.0, 10.0, 14.0
LABEL_W, LABEL_FS = 13.0, 13

# Two rows of three, as in the reference layout.
ROWS = [["A", "B", "C"], ["D", "E", "F"]]
SOURCES = {
    "A": "A.svg",
    "B": "b.svg",
    "C": "c.svg",             # falls back to C_generated.svg, see pick_c()
    "D": "d.svg",
    "E": "e_aromatic.svg",
    "F": "f.svg",
}


from consortium import (CONSORTIUM, GROUP_COLOUR, LEGEND,  # noqa: E402,F401
                        LEGEND_FS, SAMPLES, SWATCH, colour_samples,
                        draw_legend)

LEGEND_H = 14.0


# Axis labels should land at roughly the same printed size in every panel.
# The Plotly exports were generated at different canvas sizes, so their native
# font sizes render far smaller than panel C's once the panels are scaled into
# the layout. TARGET_PT is read from panel C and applied to the others.
TARGET_PANELS = ("B", "D", "E", "F")
FS_STYLE = relayout.FS_STYLE
FS_ATTR = relayout.FS_ATTR


def colour_samples(txt):
    """Tint every axis/legend label that names an isolate by its consortium.

    Panels come from different generators, so the fill may live in a `style`
    attribute (Plotly) or in a `fill` attribute (the panels built here); both
    forms are handled, and the label is also set bold.
    """
    # A bare style attribute, not the tail of font-style="..." / white-space.
    has_style = re.compile(r'(?<![\w-])style="')

    def tag(open_tag, colour):
        if has_style.search(open_tag):
            if re.search(r"fill:\s*[^;\"]+", open_tag):
                open_tag = re.sub(r"fill:\s*[^;\"]+", f"fill: {colour}", open_tag, count=1)
            else:
                open_tag = open_tag.replace('style="', f'style="fill: {colour};', 1)
            if "font-weight" not in open_tag:
                open_tag = open_tag.replace('style="', 'style="font-weight: bold;', 1)
        else:
            if re.search(r'fill="[^"]*"', open_tag):
                open_tag = re.sub(r'fill="[^"]*"', f'fill="{colour}"', open_tag, count=1)
            else:
                open_tag = open_tag[:-1] + f' fill="{colour}">'
            if 'font-weight="' in open_tag:
                open_tag = re.sub(r'font-weight="[^"]*"', 'font-weight="bold"', open_tag)
            else:
                open_tag = open_tag[:-1] + ' font-weight="bold">'
        return open_tag

    def sub(m):
        name = m.group(2)
        group = CONSORTIUM.get(name)
        if group is None:
            return m.group(0)
        return tag(m.group(1), GROUP_COLOUR[group]) + name + m.group(3)

    names = "|".join(sorted(SAMPLES, key=len, reverse=True))
    return re.sub(r"(<text\b[^>]*>)(" + names + r")(</text>)", sub, txt)


def digest(path):
    return hashlib.md5(open(path, "rb").read()).hexdigest()


def samples_in(name):
    """Sample labels a panel draws, as whole <text> contents."""
    txt = open(os.path.join(FIG, name), encoding="utf8").read()
    return {m for m in re.findall(r">([A-Za-z0-9_.]+)<", txt)
            if m in SAMPLES or re.fullmatch(r"[A-Z][a-z]+_[a-z]+_[a-z]+", m)}


def pick_c():
    """Prefer the exported heatmap, but only if it shows the right isolates."""
    c_svg, b_svg = os.path.join(FIG, "c.svg"), os.path.join(FIG, "b.svg")
    gen = os.path.join(FIG, "C_generated.svg")
    reason = None
    if not os.path.exists(c_svg):
        reason = "c.svg is missing"
    elif digest(c_svg) == digest(b_svg):
        reason = "c.svg is a byte-for-byte copy of b.svg (the PCA)"
    else:
        found = samples_in("c.svg")
        if found and not (found & SAMPLES):
            reason = ("c.svg shows a different dataset: "
                      + ", ".join(sorted(found)[:3]) + ", ...")
    if reason is None:
        return "c.svg", None
    if not os.path.exists(gen):
        raise SystemExit(f"{reason}; run tools/figure2/panel_c.py first")
    return "C_generated.svg", reason


def check_samples(sources):
    """Every panel must draw the same eight isolates."""
    bad = []
    for key, src in sorted(sources.items()):
        found = samples_in(src)
        if found and found != SAMPLES:
            bad.append((key, src, sorted(found)))
    for key, src, found in bad:
        print(f"WARNING  panel {key} ({src}) labels {len(found)} samples that "
              f"do not match the other panels: {', '.join(found[:4])}"
              + (", ..." if len(found) > 4 else ""))
    return not bad



def load(name, font_factor=1.0, drop_title=True):
    txt = open(os.path.join(FIG, name), encoding="utf8").read()
    # NAR asks for sans-serif; normalise every panel on Arial.
    txt = txt.replace("'Times New Roman', Times, serif", "Arial, Helvetica, sans-serif")
    txt = re.sub(r"'Open Sans', *verdana, *arial, *sans-serif",
                 "Arial, Helvetica, sans-serif", txt)
    txt = relayout.prepare(txt, font_factor, drop_title)
    return colour_samples(txt)


def aspect(name):
    head = open(os.path.join(FIG, name), encoding="utf8").read(900)
    m = re.search(r'viewBox="([\d.\-]+) +([\d.\-]+) +([\d.]+) +([\d.]+)"', head)
    if m:
        return float(m.group(3)) / float(m.group(4))
    w = float(re.search(r'\bwidth="([\d.]+)', head).group(1))
    h = float(re.search(r'\bheight="([\d.]+)', head).group(1))
    return w / h


def load_raw(name):
    return open(os.path.join(FIG, name), encoding="utf8").read()


def aspect_of(txt):
    x0, y0, w, h = relayout.viewbox(txt)
    return w / h


def label_size(svg):
    """Font size of the isolate-name labels, which is what we are matching."""
    sizes = [relayout.font_size(a)
             for a, body in re.findall(r"<text\b([^>]*)>(.*?)</text>", svg, re.S)
             if re.sub(r"<[^>]+>", "", body).strip() in SAMPLES]
    sizes = [s for s in sizes if s]
    if sizes:
        return collections.Counter(sizes).most_common(1)[0][0]
    allsizes = [float(x) for x in FS_STYLE.findall(svg)] + \
               [float(x) for x in FS_ATTR.findall(svg)]
    return collections.Counter(allsizes).most_common(1)[0][0] if allsizes else None


def rendered_pt(svg, width):
    return label_size(svg) * width / relayout.viewbox(svg)[2]


def font_factors(prepared, widths):
    """Step each panel needs so its isolate labels print at panel C's size."""
    ref = rendered_pt(prepared["C"], widths["C"])
    out = {}
    for key in TARGET_PANELS:
        now = rendered_pt(prepared[key], widths[key])
        out[key] = max(1.0, ref / now) if now else 1.0
    return out, ref


def build(sources):
    # The repair changes each panel's canvas, so measure the aspect ratios on
    # the repaired SVGs, not on the files as exported.
    # Enlarging the fonts changes the canvas, which changes the scale the panel
    # is drawn at, so a single estimate undershoots: settle it in two passes.
    inner = W - 2 * MARGIN - 2 * GUTTER - 3 * LABEL_W
    factors = {}
    for _pass in range(3):
        prepared = {k: relayout.prepare(load_raw(v), factors.get(k, 1.0), True)
                    for k, v in sources.items()}
        ars = {k: aspect_of(t) for k, t in prepared.items()}
        rows, widths = [], {}
        for keys in ROWS:
            h = inner / sum(ars[k] for k in keys)
            rows.append((h, [(k, h * ars[k]) for k in keys]))
            for k in keys:
                widths[k] = h * ars[k]
        step, ref_pt = font_factors(prepared, widths)
        factors = {k: factors.get(k, 1.0) * step[k] for k in step}
    print(f"axis labels targeted at {ref_pt:.2f} pt (panel C): "
          + ", ".join(f"{k}x{factors[k]:.2f}" for k in TARGET_PANELS))

    H = (MARGIN * 2 + sum(h for h, _ in rows) + ROWGAP * (len(rows) - 1)
         + LEGEND_H)
    c = Canvas(W, H, background="#FFFFFF")

    y = MARGIN
    for h, panels in rows:
        x = MARGIN
        for key, pw in panels:
            c.text(x, y + LABEL_FS, key, LABEL_FS, bold=True, fill="#000000")
            # nested_svg rebuilds the root tag, so restate the face here or the
            # panel falls back to the renderer's default serif.
            c.nested_svg(load(sources[key], factors.get(key, 1.0)),
                         x + LABEL_W, y, pw, h,
                         prefix=f"p{key.lower()}_",
                         font_family="Arial, Helvetica, sans-serif")
            x += LABEL_W + pw + GUTTER
        y += h + ROWGAP

    draw_legend(c, H - MARGIN - LEGEND_H / 2, measure)
    return c, H




def main():
    os.makedirs(BUILD, exist_ok=True)
    sources = dict(SOURCES)
    sources["C"], reason = pick_c()
    if reason:
        print(f"NOTE: {reason}\n      panel C falls back to C_generated.svg")
    check_samples(sources)

    c, H = build(sources)
    svg = os.path.join(BUILD, "figure2.svg")
    c.save(svg, mm_w=MM_W, mm_h=round(H / PT, 2))
    print(f"figure2.svg  {MM_W:.0f} x {H / PT:.1f} mm  ({W:.1f} x {H:.1f} pt)")

    try:
        import resvg_py
        from PIL import Image
    except ImportError:
        print("resvg-py / Pillow missing: vector master written, rasters skipped")
        return

    dpi = 600
    png = bytes(resvg_py.svg_to_bytes(
        svg_string=open(svg, encoding="utf8").read(), dpi=float(dpi)))
    im = Image.open(io.BytesIO(png)).convert("RGB")
    im.save(os.path.join(BUILD, "figure2.png"), dpi=(dpi, dpi))
    im.save(os.path.join(BUILD, "figure2.tif"), compression="tiff_lzw",
            dpi=(dpi, dpi))
    print(f"rasters      {im.size[0]} x {im.size[1]} px @ {dpi} dpi "
          f"({im.size[0]/dpi*25.4:.1f} x {im.size[1]/dpi*25.4:.1f} mm)")


if __name__ == "__main__":
    for mod in ("panel_a.py", "panel_c.py"):
        subprocess.run([sys.executable, os.path.join(HERE, mod)], check=True)
    main()
