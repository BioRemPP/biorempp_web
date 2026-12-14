"""Make a Plotly SVG export survive being scaled into a multi-panel figure.

A Plotly export bakes its margins in: the axis titles, the legend box and the
colour-bar sit at fixed offsets computed for the font sizes in force when the
file was written. Enlarging the fonts so the panel is legible at print size
therefore pushes tick labels into the titles and out of the legend box.

This module repairs that after the fact:

    strip_title     drop the plot title (and its subtitle), and reclaim the
                    space it occupied at the top of the canvas
    scale_fonts     enlarge every font, capped per tick track so that labels
                    on a dense axis cannot collide with each other
    fit_legend      grow the legend's background and clip rectangle to the
                    text it now has to hold
    place_titles    move each axis title clear of its tick labels
    fit_viewbox     widen the canvas so nothing drawn falls outside it

Geometry is measured with the real Arial outlines, the face every panel is
normalised to, so the numbers match what the renderer will do.
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "figure1"))
from svgkit import measure  # noqa: E402

TEXT_OPEN = re.compile(r"<text\b([^>]*)>")
TEXT_FULL = re.compile(r"<text\b([^>]*)>(.*?)</text>", re.S)
FS_STYLE = re.compile(r"font-size:\s*([\d.]+)")
FS_ATTR = re.compile(r'font-size="([\d.]+)"')
TRANSLATE = re.compile(r"translate\(\s*([\d.eE+-]+)\s*[, ]\s*([\d.eE+-]+)\s*\)")
ROTATE = re.compile(r"rotate\(\s*([\d.eE+-]+)")
SQRT2 = math.sqrt(2.0) / 2.0


# --- small helpers ----------------------------------------------------------
def font_size(attrs):
    m = FS_STYLE.search(attrs) or FS_ATTR.search(attrs)
    return float(m.group(1)) if m else None


def set_font_size(attrs, value):
    if FS_STYLE.search(attrs):
        return FS_STYLE.sub(f"font-size: {value:.2f}", attrs, count=1)
    if FS_ATTR.search(attrs):
        return FS_ATTR.sub(f'font-size="{value:.2f}"', attrs, count=1)
    return attrs


def attr(attrs, name, default=0.0):
    m = re.search(rf'\b{name}="([^"]*)"', attrs)
    if not m:
        return default
    try:
        return float(m.group(1))
    except ValueError:
        return m.group(1)


def anchor(attrs):
    m = re.search(r'text-anchor="([^"]*)"', attrs)
    return m.group(1) if m else "start"


def is_bold(attrs):
    return "bold" in attrs or "font-weight: 7" in attrs or "font-weight:7" in attrs


def viewbox(svg):
    m = re.search(r'viewBox="([\d.eE+-]+) ([\d.eE+-]+) ([\d.eE+-]+) ([\d.eE+-]+)"', svg)
    return [float(g) for g in m.groups()]


def set_viewbox(svg, box):
    x, y, w, h = box
    svg = re.sub(r'viewBox="[^"]*"', f'viewBox="{x:.2f} {y:.2f} {w:.2f} {h:.2f}"',
                 svg, count=1)
    # width/height attributes would otherwise contradict the new aspect ratio
    svg = re.sub(r'\bwidth="[\d.]+"', f'width="{w:.2f}"', svg, count=1)
    svg = re.sub(r'\bheight="[\d.]+"', f'height="{h:.2f}"', svg, count=1)
    return svg


# --- title ------------------------------------------------------------------
def strip_title(svg, reclaim=True):
    """Remove the plot title; optionally crop the space it left at the top."""
    m = re.search(r'<text class="gtitle"([^>]*)>', svg)
    before = svg
    svg = re.sub(r'<g class="g-gtitle">.*?</g>\s*(?=<g|</)', "", svg, count=1, flags=re.S)
    if svg == before:
        svg = re.sub(r'<text class="gtitle".*?</text>', "", svg, count=1, flags=re.S)
    if m and reclaim:
        y = attr(m.group(1), "y", 0.0)
        size = font_size(m.group(1)) or 16.0
        x0, y0, w, h = viewbox(svg)
        cut = max(0.0, min(y + size * 0.45, y0 + h * 0.25) - y0)
        if cut > 0:
            svg = set_viewbox(svg, [x0, y0 + cut, w, h - cut])
    return svg


# --- fonts ------------------------------------------------------------------
def _track(attrs):
    """Which tick track a label sits on, and where along it."""
    m = re.search(r"translate\(0,\s*([\d.eE+-]+)\)", attrs)
    if m:
        return "y", float(m.group(1))
    m = re.search(r"translate\(([\d.eE+-]+),\s*0\)", attrs)
    if m:
        return ("x45" if ROTATE.search(attrs) else "x"), float(m.group(1))
    return None, None


def _legend_gap(svg):
    ys = [float(y) for _x, y in
          re.findall(r'<g class="traces"[^>]*transform="translate\(([\d.]+),([\d.]+)\)"',
                     svg)]
    ys = sorted(set(round(v, 2) for v in ys))
    gaps = [b - a for a, b in zip(ys, ys[1:]) if b - a > 0.5]
    return min(gaps) if gaps else None


def space_legend(svg, pitch):
    """Re-space the legend entries so their text has room to grow."""
    rows = list(re.finditer(
        r'<g class="traces"([^>]*)transform="translate\(([\d.]+),([\d.]+)\)"', svg))
    if len(rows) < 2:
        return svg
    ys = [float(m.group(3)) for m in rows]
    first, gap = ys[0], ys[1] - ys[0]
    if gap <= 0 or pitch <= gap:
        return svg
    for m in reversed(rows):
        i = round((float(m.group(3)) - first) / gap)
        new = first + i * pitch
        svg = (svg[:m.start()]
               + f'<g class="traces"{m.group(2) and ""}{m.group(1)}'
                 f'transform="translate({m.group(2)},{new:.2f})"'
               + svg[m.end():])
    extra = (len(rows) - 1) * (pitch - gap)
    for pat in (r'(<rect class="bg"[^>]*?height=")([\d.]+)(")',
                r'(<clipPath id="legend[^"]*"><rect[^>]*?height=")([\d.]+)(")'):
        svg = re.sub(pat, lambda mm: mm.group(1) + f"{float(mm.group(2)) + extra:.2f}"
                     + mm.group(3), svg, count=1)
    return svg


def scale_fonts(svg, factor):
    """Enlarge every font by `factor`, capped per track so labels still fit.

    A dense axis - the compound names in panel E, the gene symbols in panel F -
    cannot take the full factor without colliding, so each track is capped at
    the size its own measured spacing allows. The legend is capped the same
    way, by the spacing between its entries.
    """
    if factor <= 1.0:
        return svg

    tracks = {}
    for m in TEXT_OPEN.finditer(svg):
        kind, pos = _track(m.group(1))
        size = font_size(m.group(1))
        if kind and size:
            tracks.setdefault((kind, size), set()).add(round(pos, 2))

    caps = {}
    for (kind, size), positions in tracks.items():
        p = sorted(positions)
        gaps = [b - a for a, b in zip(p, p[1:]) if b - a > 0.5]
        if len(p) < 3 or not gaps:
            continue
        room = min(gaps) * (SQRT2 if kind == "x45" else 1.0) / 1.25
        caps[(kind, size)] = max(1.0, min(factor, room / size))

    legend_gap = _legend_gap(svg)
    legend_cap = legend_gap / 1.25 if legend_gap else None

    def one(m):
        attrs = m.group(1)
        size = font_size(attrs)
        if not size:
            return m.group(0)
        kind, _pos = _track(attrs)
        f = caps.get((kind, size), factor)
        if 'class="legendtext"' in attrs and legend_cap:
            f = max(1.0, min(f, legend_cap / size))
        return f"<text{set_font_size(attrs, size * f)}>"

    return TEXT_OPEN.sub(one, svg)


# --- legend -----------------------------------------------------------------
def fit_legend(svg):
    """Widen the legend background and its clip to the text it now holds."""
    entries = [(m.group(1), m.group(2)) for m in TEXT_FULL.finditer(svg)
               if 'class="legendtext"' in m.group(1)]
    if not entries:
        return svg
    need = max(attr(a, "x") + measure(re.sub(r"<[^>]+>", "", t), font_size(a) or 12,
                                      is_bold(a))
               for a, t in entries) + 10.0

    m = re.search(r'<rect class="bg"([^>]*)/>', svg)
    if not m:
        return svg
    old = attr(m.group(1), "width", need)
    if need <= old:
        return svg
    svg = svg.replace(m.group(0),
                      m.group(0).replace(f'width="{attr(m.group(1), "width"):g}"',
                                         f'width="{need:.2f}"'), 1)
    svg = re.sub(r'(<clipPath id="legend[^"]*"><rect )width="[\d.]+"',
                 rf'\1width="{need:.2f}"', svg, count=1)
    return svg


# --- axis titles ------------------------------------------------------------
TICK = {}


def _ticks(svg, cls):
    """Tick labels of one track. `cls` is a regex: faceted panels number their
    axes (xtick, x2tick, x3tick...), and all of them belong to the track."""
    pat = TICK.setdefault(cls, re.compile(
        r'<g class="(?:' + cls + r')"[^>]*>\s*<text\b([^>]*)>(.*?)</text>',
        re.S))
    return pat.findall(svg)


def _tick_extents(svg, cls):
    """Left/right/bottom reach of one tick track, in canvas units."""
    out = []
    for a, raw in _ticks(svg, cls):
        body = re.sub(r"<[^>]+>", "", raw)
        if not body.strip():
            continue
        size = font_size(a) or 10.0
        w = measure(body, size, is_bold(a))
        tm = TRANSLATE.search(a)
        tx, ty = (float(tm.group(1)), float(tm.group(2))) if tm else (0.0, 0.0)
        x, y = attr(a, "x") + tx, attr(a, "y") + ty
        if ROTATE.search(a):                      # -45 degrees, anchored at the end
            out.append((x - w * SQRT2, x, y + w * SQRT2 + size * 0.35))
        elif anchor(a) == "end":
            out.append((x - w, x, y + size * 0.35))
        elif anchor(a) == "middle":
            out.append((x - w / 2, x + w / 2, y + size * 0.35))
        else:
            out.append((x, x + w, y + size * 0.35))
    if not out:
        return None
    return min(o[0] for o in out), max(o[1] for o in out), max(o[2] for o in out)


def place_titles(svg, pad=7.0):
    """Push each axis title clear of its (now larger) tick labels.

    Returns the SVG and how far past each edge of the canvas the result
    reaches, so the caller can widen the canvas by exactly that much.
    """
    yext = _tick_extents(svg, r"y\d*tick")
    xext = _tick_extents(svg, r"x\d*tick")
    x0, y0, w, h = viewbox(svg)
    over = {"left": 0.0, "right": 0.0, "bottom": 0.0}

    m = re.search(r'<text class="ytitle"([^>]*)>', svg)
    if m and yext:
        a = m.group(1)
        size = font_size(a) or 14.0
        cx = attr(a, "x")
        left = cx < (yext[0] + yext[1]) / 2
        new = (yext[0] - pad - size * 0.8) if left else (yext[1] + pad + size * 0.8)
        b = re.sub(r'\bx="[^"]*"', f'x="{new:.2f}"', a, count=1)
        b = re.sub(r"rotate\(-90,[\d.eE+-]+,", f"rotate(-90,{new:.2f},", b, count=1)
        svg = svg.replace(f"<text class=\"ytitle\"{a}>",
                          f"<text class=\"ytitle\"{b}>", 1)
        if left:
            over["left"] = max(0.0, x0 - (new - size * 0.9))
        else:
            over["right"] = max(0.0, (new + size * 0.9) - (x0 + w))

    m = re.search(r'<text class="xtitle"([^>]*)>', svg)
    if m and xext:
        a = m.group(1)
        size = font_size(a) or 14.0
        new = xext[2] + pad + size * 0.8
        b = re.sub(r'\by="[^"]*"', f'y="{new:.2f}"', a, count=1)
        svg = svg.replace(f"<text class=\"xtitle\"{a}>",
                          f"<text class=\"xtitle\"{b}>", 1)
        over["bottom"] = max(0.0, (new + size * 0.4) - (y0 + h))
    return svg, over


# --- canvas -----------------------------------------------------------------
def grow(svg, over, limit=0.22):
    """Widen the canvas by the overflow the titles need, within reason."""
    x0, y0, w, h = viewbox(svg)
    left = min(over.get("left", 0.0), w * limit)
    right = min(over.get("right", 0.0), w * limit)
    bottom = min(over.get("bottom", 0.0), h * limit)
    if not (left or right or bottom):
        return svg
    return set_viewbox(svg, [x0 - left, y0, w + left + right, h + bottom])


def place_colorbar_title(svg, pad=5.0):
    """Lift the colour-bar title clear of the bar's topmost tick label."""
    m = re.search(r'<g class="cbtitle"[^>]*>\s*<text\b([^>]*)>', svg)
    if not m:
        return svg
    a = m.group(1)
    size = font_size(a) or 12.0
    y = attr(a, "y")
    new = y - size - pad
    b = re.sub(r'\by="[^"]*"', f'y="{new:.2f}"', a, count=1)
    b = re.sub(r"rotate\(([\d.eE+-]+),([\d.eE+-]+),[\d.eE+-]+\)",
               lambda mm: f"rotate({mm.group(1)},{mm.group(2)},{new:.2f})", b)
    svg = svg.replace(f"<text{a}>", f"<text{b}>", 1)

    cb = re.search(r'<g class="colorbar[^"]*"[^>]*transform="translate\('
                   r'([\d.eE+-]+)[, ]\s*([\d.eE+-]+)\)', svg)
    top = (float(cb.group(2)) if cb else 0.0) + new - size
    x0, y0, w, h = viewbox(svg)
    if top < y0:
        svg = set_viewbox(svg, [x0, top - 2, w, h + (y0 - top + 2)])
    return svg


def fit_colorbar_title(svg):
    """Shrink a colour-bar title that the enlarged font pushed off the canvas."""
    m = re.search(r'<g class="cbtitle"[^>]*>\s*<text\b([^>]*)>(.*?)</text>', svg, re.S)
    if not m:
        return svg
    a, body = m.group(1), re.sub(r"<[^>]+>", "", m.group(2))
    size = font_size(a)
    if not size:
        return svg
    anc = re.search(r'<g class="colorbar[^"]*"[^>]*transform="translate\(([\d.eE+-]+)',
                    svg)
    base = float(anc.group(1)) if anc else 0.0
    x0, y0, w, _h = viewbox(svg)
    room = (x0 + w) - (base + attr(a, "x")) - 4.0
    width = measure(body, size, is_bold(a))
    if width <= room or room <= 0:
        return svg
    return svg.replace(m.group(0),
                       m.group(0).replace(f"<text{a}>",
                                          f"<text{set_font_size(a, size * room / width)}>"),
                       1)


ANNOT = re.compile(
    r'<g class="cursor-pointer" transform="translate\(([-\d.]+),([-\d.]+)\)">'
    r'.*?<text class="annotation-text"([^>]*)>(.*?)</text>', re.S)


def cap_annotations(svg, pad=6.0):
    """Shrink facet titles until neighbours on the same row stop colliding.

    Annotations sit on no tick track, so `scale_fonts` has no spacing to cap
    them by and gives them the full factor. In a faceted panel that is exactly
    the text that runs into its neighbour, because the facets are narrow and
    the titles are words, not numbers.
    """
    rows = {}
    for m in ANNOT.finditer(svg):
        tx, ty, attrs, body = (float(m.group(1)), float(m.group(2)),
                               m.group(3), m.group(4))
        text = re.sub(r"<[^>]+>", "", body).strip()
        size = font_size(attrs)
        if not text or not size:
            continue
        cx = tx + attr(attrs, "x")
        rows.setdefault(round(ty + attr(attrs, "y"), 1), []).append(
            (cx, measure(text, size, is_bold(attrs))))

    worst = 1.0
    for row in rows.values():
        row.sort()
        for (xa, wa), (xb, wb) in zip(row, row[1:]):
            need = (wa + wb) / 2.0 + pad
            if need > 0:
                worst = min(worst, (xb - xa) / need)
    if worst >= 1.0:
        return svg

    def one(m):
        size = font_size(m.group(1))
        if not size:
            return m.group(0)
        return '<text class="annotation-text"%s>' % set_font_size(
            m.group(1), size * worst)

    return re.sub(r'<text class="annotation-text"([^>]*)>', one, svg)


def prepare(svg, factor=1.0, drop_title=True):
    """The whole repair, in the order the steps depend on each other."""
    if drop_title:
        svg = strip_title(svg)
    if factor > 1.0:
        m = re.search(r'<text class="legendtext"([^>]*)>', svg)
        if m:
            svg = space_legend(svg, (font_size(m.group(1)) or 12.0) * factor * 1.3)
    svg = scale_fonts(svg, factor)
    svg = cap_annotations(svg)
    svg = fit_legend(svg)
    svg, over = place_titles(svg)
    svg = grow(svg, over)
    svg = place_colorbar_title(svg)
    return fit_colorbar_title(svg)
