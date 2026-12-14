"""Build Figure 1 (panels A-E) as one reproducible vector figure.

Run order: panel_b.py and panel_c.py write B.svg and C.svg, then this script
composes A-E into figure1.svg and renders the submission rasters.

    uv run --no-project --with pillow --with resvg-py \
        python tools/figure1/make_figure1.py

Outputs, in MANUSCRIPT/figures/Figure1/build/:
    figure1.svg   vector master, self-contained
    figure1.tif   600 dpi LZW TIFF, the file to submit
    figure1.png   600 dpi preview

NAR specifications applied: 180 mm (full page) width, sans-serif (Arial)
throughout, 600 dpi for the combined line-art/halftone panel.
"""
import io
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "figure2"))

import relayout  # noqa: E402
from consortium import colour_samples, draw_legend, legend_height  # noqa: E402
from svgkit import Canvas, measure  # noqa: E402
FIG = os.path.normpath(os.path.join(HERE, "..", "..", "figures", "Figure1"))
BUILD = os.path.join(FIG, "build")

MM_W = 180.0                      # NAR full-page width
PT = 72.0 / 25.4
W = MM_W * PT                     # 510.24 pt
MARGIN, GUTTER, ROWGAP = 6.0, 10.0, 14.0
LABEL_W, LABEL_FS = 14.0, 13
LEGEND_GAP = 4.0          # breathing room between panel D and its key

# source, aspect ratio (w/h), and the id prefix that namespaces its ids
PANELS = {
    "A": ("A.svg", 960 / 640),
    "B": ("B.svg", 1500 / 1000),
    "C": ("C.svg", 1660 / 948),
    "D": ("D.svg", 1400 / 900),
    "E": ("E.png", 10171 / 3422),
}


def load(name):
    txt = open(os.path.join(FIG, name), encoding="utf8").read()
    # NAR asks for a sans-serif face; normalise every panel on Arial.
    txt = txt.replace("'Times New Roman', Times, serif",
                      "Arial, Helvetica, sans-serif")
    txt = re.sub(r"'Open Sans', *verdana, *arial, *sans-serif",
                 "Arial, Helvetica, sans-serif", txt)
    if name == PANELS["D"][0]:
        # D is the only panel of this figure that names the isolates, so it is
        # the only one that carries the consortium code - and its own key.
        txt = relayout.prepare(txt, 1.0, True)
        txt = colour_samples(txt)
    return txt


def aspect(name):
    """Aspect ratio measured after the repair pass, not as exported."""
    _x, _y, w, h = relayout.viewbox(load(name))
    return w / h


def build():
    col = (W - 2 * MARGIN - GUTTER) / 2
    pw_half = col - LABEL_W
    pw_full = W - 2 * MARGIN - LABEL_W

    # Stripping D's title reclaims the top of its canvas, which changes its
    # aspect ratio, so measure it rather than trusting the exported size.
    ar_d = aspect(PANELS["D"][0])
    leg_h = legend_height(measure, pw_half) + LEGEND_GAP

    h1 = max(pw_half / PANELS["A"][1], pw_half / PANELS["B"][1])
    h2 = max(pw_half / PANELS["C"][1], pw_half / ar_d + leg_h)
    h3 = pw_full / PANELS["E"][1]
    H = MARGIN + h1 + ROWGAP + h2 + ROWGAP + h3 + MARGIN

    c = Canvas(W, H, background="#FFFFFF")
    y1 = MARGIN
    y2 = y1 + h1 + ROWGAP
    y3 = y2 + h2 + ROWGAP

    boxes = {
        "A": (MARGIN, y1, pw_half, h1),
        "B": (MARGIN + col + GUTTER, y1, pw_half, h1),
        "C": (MARGIN, y2, pw_half, h2),
        "D": (MARGIN + col + GUTTER, y2, pw_half, h2),
        "E": (MARGIN, y3, pw_full, h3),
    }

    for key, (bx, by, bw, bh) in boxes.items():
        src, ar = PANELS[key]
        if key == "D":
            ar, bh = ar_d, bh - leg_h
        ph = min(bh, bw / ar)
        pw = ph * ar
        px = bx + LABEL_W + (bw - pw) / 2
        py = by + (bh - ph) / 2
        c.text(bx, by + LABEL_FS, key, LABEL_FS, bold=True, fill="#000000")
        if src.lower().endswith(".svg"):
            # nested_svg rebuilds the root tag, so the face has to be restated
            # here or the panel falls back to the renderer's default serif.
            c.nested_svg(load(src), px, py, pw, ph, prefix=f"p{key.lower()}_",
                         font_family="Arial, Helvetica, sans-serif")
        else:
            c.image(os.path.join(FIG, src), px, py, pw, ph)

        if key == "D":
            draw_legend(c, py + ph + LEGEND_GAP + leg_h / 2 - LEGEND_GAP / 2,
                        measure, x0=bx + LABEL_W, width=bw - LABEL_W)

    return c, H


def main():
    os.makedirs(BUILD, exist_ok=True)
    c, H = build()
    svg = os.path.join(BUILD, "figure1.svg")
    c.save(svg, mm_w=MM_W, mm_h=round(H / PT, 2))
    print(f"figure1.svg  {MM_W:.0f} x {H / PT:.1f} mm  ({W:.1f} x {H:.1f} pt)")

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
    im.save(os.path.join(BUILD, "figure1.png"), dpi=(dpi, dpi))
    im.save(os.path.join(BUILD, "figure1.tif"), compression="tiff_lzw",
            dpi=(dpi, dpi))
    print(f"rasters      {im.size[0]} x {im.size[1]} px @ {dpi} dpi "
          f"({im.size[0]/dpi*25.4:.1f} x {im.size[1]/dpi*25.4:.1f} mm)")


if __name__ == "__main__":
    for mod in ("panel_b.py", "panel_c.py"):
        subprocess.run([sys.executable, os.path.join(HERE, mod)], check=True)
    main()
