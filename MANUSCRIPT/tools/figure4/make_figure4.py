"""Compose Figure 4 (A-D) into one reproducible, self-contained SVG.

    uv run --no-project --with pillow --with numpy --with resvg-py \
        python tools/figure4/make_figure4.py

All four panels are Plotly exports, so there is nothing to redraw here: the
work is the shared repair pass (title stripped, axis titles re-placed, canvas
grown only where needed) plus the consortium colour code and one key at the
foot of the figure.

Unlike figures 2 and 3 there is no hand-drawn panel to take the type size
from, so the panels are pushed toward TARGET_PT and each one stops where its
own label spacing says it must.
"""

import collections
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "figure1"))
sys.path.insert(0, os.path.join(HERE, "..", "figure2"))
sys.path.insert(0, os.path.join(HERE, ".."))

import relayout                                        # noqa: E402
from consortium import (CONSORTIUM, GROUP_COLOUR, LEGEND,  # noqa: E402,F401
                        LEGEND_FS, SAMPLES, SWATCH, colour_samples,
                        draw_legend, legend_height, samples_in)
from svgkit import Canvas, measure                     # noqa: E402

FIG = os.path.normpath(os.path.join(HERE, "..", "..", "figures", "figure4"))
BUILD = os.path.join(FIG, "build")

MM_W = 180.0
PT = 72.0 / 25.4
W = MM_W * PT

ROWS = [["A", "B"], ["C", "D"]]
SOURCES = {"A": "a.svg", "B": "b.svg", "C": "c.svg", "D": "d.svg"}

# Panel A is a compound x endpoint heatmap: it names no isolate, so it is not
# part of the colour code and not checked against the others.
NO_SAMPLES = {"A"}

TARGET_PT = 5.0           # what we ask for; the per-track caps decide the rest
PASSES = 6
MAX_FACTOR = 6.0          # guard rail; a panel that needs more cannot use it
MARGIN, GUTTER, ROWGAP = 6.0, 10.0, 12.0
LABEL_W, LABEL_FS = 13.0, 13
LEGEND_GAP = 4.0


def load_raw(name):
    return open(os.path.join(FIG, name), encoding="utf8").read()


def load(name, font_factor=1.0):
    txt = load_raw(name)
    txt = txt.replace("'Times New Roman', Times, serif",
                      "Arial, Helvetica, sans-serif")
    txt = re.sub(r"'Open Sans', *verdana, *arial, *sans-serif",
                 "Arial, Helvetica, sans-serif", txt)
    txt = relayout.prepare(txt, font_factor, True)
    return colour_samples(txt)


def check_samples():
    """Every panel that names isolates must name the same eight."""
    bad = []
    for key, src in sorted(SOURCES.items()):
        if key in NO_SAMPLES:
            continue
        txt = load_raw(src)
        found = samples_in(txt)
        # A panel may legitimately show a subset - panel C only plots the
        # polyaromatic groups - so only unknown names are an error.
        stray = {s for s in re.findall(r"<text\b[^>]*>(.*?)</text>", txt, re.S)
                 if re.fullmatch(r"(BD\d+|E\d+)", re.sub(r"<[^>]+>", "", s).strip())
                 and re.sub(r"<[^>]+>", "", s).strip() not in SAMPLES}
        if stray:
            bad.append((key, sorted(stray)))
        elif found and found != SAMPLES:
            print("note     panel %s plots %d of the 8 isolates: %s"
                  % (key, len(found), ", ".join(sorted(found))))
    for key, found in bad:
        print("WARNING  panel %s names something that is not one of the eight "
              "isolates: %s" % (key, ", ".join(found)))
    return not bad


def aspect_of(txt):
    _x, _y, w, h = relayout.viewbox(txt)
    return w / h


def label_size(svg):
    """Size of the isolate-name labels; falls back to the modal tick size.

    Panel A has no isolate names, so without the fallback it could not be
    scaled at all.
    """
    sizes = [relayout.font_size(a)
             for a, body in re.findall(r"<text\b([^>]*)>(.*?)</text>", svg,
                                       re.S)
             if re.sub(r"<[^>]+>", "", body).strip() in SAMPLES]
    sizes = [s for s in sizes if s]
    if sizes:
        return collections.Counter(sizes).most_common(1)[0][0]
    ticks = [relayout.font_size(a)
             for a, _b in re.findall(
                 r'<g class="[xy]\d*tick"[^>]*>\s*<text\b([^>]*)>(.*?)</text>',
                 svg, re.S)]
    ticks = [t for t in ticks if t]
    return collections.Counter(ticks).most_common(1)[0][0] if ticks else None


def rendered_pt(svg, width):
    size = label_size(svg)
    return size * width / relayout.viewbox(svg)[2] if size else None


def build():
    inner = {}
    for keys in ROWS:
        inner[tuple(keys)] = (W - 2 * MARGIN - (len(keys) - 1) * GUTTER
                              - len(keys) * LABEL_W)

    factors = {k: 1.0 for k in SOURCES}
    best = {k: (1.0, 0.0) for k in SOURCES}   # factor that actually paid off
    frozen = set()
    rows = widths = None
    for _pass in range(PASSES):
        prepared = {k: relayout.prepare(load_raw(v), factors[k], True)
                    for k, v in SOURCES.items()}
        ars = {k: aspect_of(t) for k, t in prepared.items()}
        rows, widths = [], {}
        for keys in ROWS:
            h = inner[tuple(keys)] / sum(ars[k] for k in keys)
            rows.append((h, [(k, h * ars[k]) for k in keys]))
            for k in keys:
                widths[k] = h * ars[k]
        # Ask every panel for the shortfall to TARGET_PT; scale_fonts caps each
        # track at what its own spacing allows. A panel whose ticks are already
        # at their cap stops growing - keep asking and the factor runs away,
        # inflating the text that has no track to cap it (facet titles, colour
        # bar titles), so freeze a panel as soon as it stops responding.
        for k in SOURCES:
            now = rendered_pt(prepared[k], widths[k])
            if not now or k in frozen:
                continue
            if now > best[k][1] * 1.01:
                best[k] = (factors[k], now)
            else:
                factors[k] = best[k][0]
                frozen.add(k)
                continue
            if now >= TARGET_PT * 0.995:
                frozen.add(k)
                continue
            factors[k] = min(MAX_FACTOR, factors[k] * TARGET_PT / now)

    final = {k: rendered_pt(relayout.prepare(load_raw(v), factors[k], True),
                            widths[k])
             for k, v in SOURCES.items()}
    print("label sizes: " + ", ".join(
        "%s %.2f pt (x%.2f)" % (k, final[k], factors[k])
        for k in sorted(SOURCES)))

    leg_h = legend_height(measure, W - 2 * MARGIN) + LEGEND_GAP
    H = (MARGIN * 2 + sum(h for h, _ in rows) + ROWGAP * (len(rows) - 1)
         + leg_h)
    c = Canvas(W, H, background="#FFFFFF")

    y = MARGIN
    for h, panels in rows:
        x = MARGIN
        for key, pw in panels:
            c.text(x, y + LABEL_FS, key, LABEL_FS, bold=True, fill="#000000")
            c.nested_svg(load(SOURCES[key], factors[key]),
                         x + LABEL_W, y, pw, h,
                         prefix="p%s_" % key.lower(),
                         font_family="Arial, Helvetica, sans-serif")
            x += LABEL_W + pw + GUTTER
        y += h + ROWGAP

    draw_legend(c, H - MARGIN - (leg_h - LEGEND_GAP) / 2, measure,
                x0=MARGIN, width=W - 2 * MARGIN)
    return c, H


def main():
    os.makedirs(BUILD, exist_ok=True)
    check_samples()

    c, H = build()
    svg = os.path.join(BUILD, "figure4.svg")
    c.save(svg, mm_w=MM_W, mm_h=round(H / PT, 2))
    print("figure4.svg  %.0f x %.1f mm  (%.1f x %.1f pt)"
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
    im.save(os.path.join(BUILD, "figure4.png"), dpi=(dpi, dpi))
    im.save(os.path.join(BUILD, "figure4.tif"), compression="tiff_lzw",
            dpi=(dpi, dpi))
    print("rasters      %d x %d px @ %d dpi (%.1f x %.1f mm)"
          % (im.size[0], im.size[1], dpi,
             im.size[0] / dpi * 25.4, im.size[1] / dpi * 25.4))


if __name__ == "__main__":
    main()
