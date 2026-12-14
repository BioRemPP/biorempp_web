"""Compose Figure 3 (A-C) into one reproducible, self-contained SVG.

    uv run --no-project --with pillow --with numpy --with resvg-py \
        python tools/figure3/make_figure3.py

Panel A is redrawn in vector by ``panel_a.py``; panel C is repaired by
``panel_c.py``; panel B is used as exported, with the shared relayout pass
(title stripped, axis titles re-placed, fonts enlarged) from figure 2.
"""

import collections
import io
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "figure1"))
sys.path.insert(0, os.path.join(HERE, "..", "figure2"))
sys.path.insert(0, HERE)

sys.path.insert(0, os.path.join(HERE, ".."))

import consortium  # noqa: F401
import panel_c                                         # noqa: E402
import relayout                                        # noqa: E402
from svgkit import Canvas, measure                     # noqa: E402

FIG = os.path.normpath(os.path.join(HERE, "..", "..", "figures", "figure3"))
BUILD = os.path.join(FIG, "build")

MM_W = 180.0
PT = 72.0 / 25.4
W = MM_W * PT

ROWS = [["A", "B", "C"]]
SOURCES = {"A": "A.svg", "B": "b.svg", "C": "C_fixed.svg"}
# Panel A is drawn here, so its type size is a free parameter and it makes the
# natural reference; B and C are scaled up to match what it prints at.
REF_PANEL = "A"
TARGET_PANELS = ("B", "C")

from consortium import (CONSORTIUM, GROUP_COLOUR, LEGEND,  # noqa: E402,F401
                        LEGEND_FS, SAMPLES, SWATCH, colour_samples,
                        draw_legend)

LEGEND_H = 14.0
MARGIN, GUTTER = 6.0, 10.0
LABEL_W, LABEL_FS = 13.0, 13

FS_STYLE = relayout.FS_STYLE
FS_ATTR = relayout.FS_ATTR



def samples_in(name):
    txt = open(os.path.join(FIG, name), encoding="utf8").read()
    found = set()
    for body in re.findall(r"<text\b[^>]*>(.*?)</text>", txt, re.S):
        s = re.sub(r"<[^>]+>", "", body).strip()
        if s in SAMPLES:
            found.add(s)
    return found


def check_samples(sources):
    """Panels A and C name the isolates; B is a gene network with no names."""
    bad = []
    for key, src in sorted(sources.items()):
        found = samples_in(src)
        if found and found != SAMPLES:
            bad.append((key, sorted(found)))
    for key, found in bad:
        print("WARNING  panel %s labels %d samples that do not match the "
              "other panels: %s" % (key, len(found), ", ".join(found)))
    return not bad


def load_raw(name):
    return open(os.path.join(FIG, name), encoding="utf8").read()


BARE_AXES = re.compile(
    r'<g class="(?:x|y)axislayer-above">.*?</g>(?=<g|</g>)', re.S)


def strip_axes(txt):
    """Drop the axis frame from panel B.

    The gene-gene network is a force layout: its x and y are arbitrary layout
    coordinates, so the ticks and the box around them carry no information and
    only add ink. The published figure has none either.
    """
    txt = BARE_AXES.sub("", txt)
    txt = re.sub(r'<path class="[xy]lines-(?:below|above)[^"]*"[^>]*/>', "", txt)
    return txt


def load(name, font_factor=1.0):
    txt = load_raw(name)
    txt = txt.replace("'Times New Roman', Times, serif",
                      "Arial, Helvetica, sans-serif")
    txt = re.sub(r"'Open Sans', *verdana, *arial, *sans-serif",
                 "Arial, Helvetica, sans-serif", txt)
    if name == SOURCES["B"]:
        txt = strip_axes(txt)
    txt = relayout.prepare(txt, font_factor, True)
    return colour_samples(txt)


def aspect_of(txt):
    _x, _y, w, h = relayout.viewbox(txt)
    return w / h


def label_size(svg, fallback=True):
    """Size of the isolate-name labels, which is what the panels match on."""
    sizes = [relayout.font_size(a)
             for a, body in re.findall(r"<text\b([^>]*)>(.*?)</text>", svg,
                                       re.S)
             if re.sub(r"<[^>]+>", "", body).strip() in SAMPLES]
    sizes = [s for s in sizes if s]
    if sizes:
        return collections.Counter(sizes).most_common(1)[0][0]
    if not fallback:
        return None
    allsizes = ([float(x) for x in FS_STYLE.findall(svg)]
                + [float(x) for x in FS_ATTR.findall(svg)])
    return (collections.Counter(allsizes).most_common(1)[0][0]
            if allsizes else None)


def rendered_pt(svg, width):
    size = label_size(svg)
    return size * width / relayout.viewbox(svg)[2] if size else None


def font_factors(prepared, widths):
    """Step each target panel needs so its type prints at panel C's size."""
    ref = rendered_pt(prepared[REF_PANEL], widths[REF_PANEL])
    out = {}
    for key in TARGET_PANELS:
        now = rendered_pt(prepared[key], widths[key])
        out[key] = max(1.0, ref / now) if now else 1.0
    return out, ref


def build(sources):
    inner = W - 2 * MARGIN - 2 * GUTTER - 3 * LABEL_W
    factors = {}
    for _pass in range(3):
        # Panel C reserves its left margin at the final type size, so it has
        # to be regenerated whenever the factor moves.
        panel_c.main(factors.get("C", 1.0))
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
    print("type targeted at %.2f pt (panel %s): " % (ref_pt, REF_PANEL)
          + ", ".join("%sx%.2f" % (k, factors[k]) for k in TARGET_PANELS))

    H = MARGIN * 2 + sum(h for h, _ in rows) + LEGEND_H
    c = Canvas(W, H, background="#FFFFFF")

    y = MARGIN
    for h, panels in rows:
        x = MARGIN
        for key, pw in panels:
            c.text(x, y + LABEL_FS, key, LABEL_FS, bold=True, fill="#000000")
            c.nested_svg(load(sources[key], factors.get(key, 1.0)),
                         x + LABEL_W, y, pw, h,
                         prefix="p%s_" % key.lower(),
                         font_family="Arial, Helvetica, sans-serif")
            x += LABEL_W + pw + GUTTER
        y += h

    draw_legend(c, H - MARGIN - LEGEND_H / 2, measure)
    return c, H




def main():
    os.makedirs(BUILD, exist_ok=True)
    sources = dict(SOURCES)
    check_samples(sources)

    c, H = build(sources)
    svg = os.path.join(BUILD, "figure3.svg")
    c.save(svg, mm_w=MM_W, mm_h=round(H / PT, 2))
    print("figure3.svg  %.0f x %.1f mm  (%.1f x %.1f pt)"
          % (MM_W, H / PT, W, H))

    try:
        import resvg_py
        from PIL import Image
    except ImportError:
        print("resvg-py / Pillow missing: vector master written, "
              "rasters skipped")
        return

    dpi = 600
    png = bytes(resvg_py.svg_to_bytes(
        svg_string=open(svg, encoding="utf8").read(), dpi=float(dpi)))
    im = Image.open(io.BytesIO(png)).convert("RGB")
    im.save(os.path.join(BUILD, "figure3.png"), dpi=(dpi, dpi))
    im.save(os.path.join(BUILD, "figure3.tif"), compression="tiff_lzw",
            dpi=(dpi, dpi))
    print("rasters      %d x %d px @ %d dpi (%.1f x %.1f mm)"
          % (im.size[0], im.size[1], dpi,
             im.size[0] / dpi * 25.4, im.size[1] / dpi * 25.4))


if __name__ == "__main__":
    subprocess.run([sys.executable, os.path.join(HERE, "panel_a.py")],
                   check=True)
    main()
