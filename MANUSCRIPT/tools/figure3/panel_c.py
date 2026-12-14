"""Figure 3, panel C: repairs of the Sankey export.

Three changes, all applied to a copy of ``c.svg`` so the export itself is never
touched:

1. The isolate labels (first column) sat *inside* the diagram, on top of the
   ribbons.  They are moved outside, to the left of the column, and the
   viewBox grows to the left to make room.
2. The last column carries 103 enzyme-activity labels at 13 px in a 1000 px
   canvas; at figure scale they are an unreadable grey texture.  Only the five
   largest nodes keep their label, the rest are dropped.
3. Isolate labels and their node rectangles take the global consortium colour,
   the same one used in figures 1 and 2.
"""

import os
import re
import sys

sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.abspath(__file__)), ".."))

HERE = os.path.dirname(os.path.abspath(__file__))

from consortium import CONSORTIUM, GROUP_COLOUR  # noqa: E402

SRC = os.path.normpath(
    os.path.join(HERE, "..", "..", "figures", "figure3", "c.svg"))
OUT = os.path.normpath(
    os.path.join(HERE, "..", "..", "figures", "figure3", "C_fixed.svg"))


KEEP_TOP = 5          # enzyme labels to keep, by node size
CENTRE_LEFT = True    # vertically centre the two left columns
LABEL_PAD = 6.0       # gap between a node rect and its outside label
FS = 13.0             # node-label font size in the export

NODE = re.compile(
    r'<g class="sankey-node" transform="translate\(([-\d.]+),([-\d.]+)\)"'
    r'[^>]*>(.*?)</g>', re.S)


def _width(text, size=FS, bold=False):
    from PIL import ImageFont
    font = "arialbd.ttf" if bold else "arial.ttf"
    return ImageFont.truetype("C:/Windows/Fonts/" + font,
                              int(round(size))).getlength(text)


LINK = re.compile(
    r'<path class="sankey-link" d="M(?P<x0>[\d.]+),(?P<y0>[-\d.]+)'
    r'C(?P<c>[\d.]+),(?P=y0) (?P=c),(?P<y1>[-\d.]+) '
    r'(?P<x1>[\d.]+),(?P=y1)L(?P=x1),(?P<y1b>[-\d.]+)'
    r'C(?P=c),(?P=y1b) (?P=c),(?P<y0b>[-\d.]+) (?P=x0),(?P=y0b)Z"')


def _recentre(svg, cols, delta):
    """Shift the two left columns down by `delta`, links included.

    Plotly bottom-aligns the short left columns against the 103-node enzyme
    column, which leaves the whole upper-left quadrant empty.  Both left
    columns move by the same amount, so the links between them only need the
    same shift; the links that run from the middle column to the enzyme
    column have one end fixed, and in Plotly's path grammar that end is always
    the second coordinate of each cubic.
    """
    def link(m):
        g = m.groupdict()
        y = {k: float(v) for k, v in g.items() if k.startswith("y")}
        if float(g["x0"]) <= cols[1] + 20.5 and float(g["x1"]) <= cols[1] + 20.5:
            for k in y:
                y[k] += delta          # col1 -> col2: both ends move
        else:
            y["y0"] += delta           # col2 -> col3: only the left end
            y["y0b"] += delta
        return ('<path class="sankey-link" d="M%s,%.6fC%s,%.6f %s,%.6f '
                '%s,%.6fL%s,%.6fC%s,%.6f %s,%.6f %s,%.6fZ"'
                % (g["x0"], y["y0"], g["c"], y["y0"], g["c"], y["y1"],
                   g["x1"], y["y1"], g["x1"], y["y1b"], g["c"], y["y1b"],
                   g["c"], y["y0b"], g["x0"], y["y0b"]))

    svg, n = LINK.subn(link, svg)
    if n == 0:
        raise RuntimeError("no sankey link matched the expected path grammar")
    return svg


def _spread(nodes, column, min_gap):
    """Vertical label slots for one column, pushed apart to `min_gap`.

    The compound-class column has four classes so small that their nodes are a
    couple of pixels apart; once the whole panel's type is scaled up for print
    their labels collide.  Moving the label off its node's centre is the only
    free variable here - the nodes themselves carry the quantity.
    """
    col = sorted((n for n in nodes if n["x"] == column),
                 key=lambda n: n["y"])
    want = [n["y"] + n["h"] / 2.0 for n in col]
    for i in range(1, len(want)):
        want[i] = max(want[i], want[i - 1] + min_gap)
    for i in range(len(want) - 2, -1, -1):
        want[i] = min(want[i], want[i + 1] - min_gap)
    for n, w in zip(col, want):
        n["label_dy"] = w - n["y"]


def fix(svg=None, scale=1.0):
    if svg is None:
        svg = open(SRC, encoding="utf-8").read()

    nodes = []
    for m in NODE.finditer(svg):
        body = m.group(3)
        rect = re.search(r'class="node-rect" width="([\d.]+)" '
                         r'height="([\d.]+)"', body)
        lab = re.search(r'class="node-label"[^>]*>(.*?)</text>', body)
        if not rect or not lab:
            continue
        nodes.append({
            "span": m.span(), "x": float(m.group(1)),
            "y": float(m.group(2)), "body": body,
            "h": float(rect.group(2)), "name": lab.group(1),
        })

    cols = sorted({n["x"] for n in nodes})
    first, last = cols[0], cols[-1]

    delta = 0.0
    if CENTRE_LEFT and len(cols) >= 3:
        def mid(x):
            ys = [n["y"] for n in nodes if n["x"] == x]
            hs = [n["y"] + n["h"] for n in nodes if n["x"] == x]
            return (min(ys) + max(hs)) / 2.0
        left_mid = (mid(cols[0]) + mid(cols[1])) / 2.0
        delta = mid(last) - left_mid

    # Which enzyme labels survive.
    tail = sorted((n for n in nodes if n["x"] == last),
                  key=lambda n: -n["h"])
    keep = {n["name"] for n in tail[:KEEP_TOP]}
    dropped = len(tail) - len(keep)

    # Room needed on the left for the isolate labels, once they move out.
    # `scale` is the font factor the composer will apply afterwards, so the
    # margin has to be reserved at the final size, not the exported one.
    need = (max(_width(n["name"], bold=True)
                for n in nodes if n["x"] == first) + LABEL_PAD) * scale

    for n in nodes:
        n["label_dy"] = None
    if len(cols) >= 3:
        _spread(nodes, cols[1], FS * scale * 1.15)

    out, cursor = [], 0
    for n in nodes:
        out.append(svg[cursor:n["span"][0]])
        cursor = n["span"][1]
        body = n["body"]

        if n["label_dy"] is not None:
            body = re.sub(
                r'(class="node-label"[^>]*transform="translate\([-\d.]+),'
                r'[-\d.]+\)',
                lambda mm: mm.group(1) + ",%.3f)" % n["label_dy"], body)

        if n["x"] == first:
            colour = GROUP_COLOUR[CONSORTIUM[n["name"]]]
            # Flip the label to the outside: anchor at its right edge, sitting
            # LABEL_PAD to the left of the rect.
            body = re.sub(
                r'(class="node-label"[^>]*?)text-anchor="start"',
                r'\1text-anchor="end"', body)
            body = re.sub(
                r'(class="node-label"[^>]*transform="translate\()[-\d.]+,',
                r'\g<1>%.2f,' % (-LABEL_PAD), body)
            body = re.sub(
                r'(class="node-label"[^>]*style="[^"]*?)fill: rgb\([^)]*\)',
                r'\g<1>fill: %s' % colour, body)
            body = re.sub(
                r'(class="node-label"[^>]*style="[^"]*?)white-space: pre;',
                r'\g<1>white-space: pre; font-weight: bold;', body)
            body = re.sub(
                r'(class="node-rect"[^>]*style="[^"]*?)fill: rgb\([^)]*\)',
                r'\g<1>fill: %s' % colour, body)
        elif n["x"] == last and n["name"] not in keep:
            body = re.sub(r'<text class="node-label".*?</text>', '', body,
                          flags=re.S)

        y = n["y"] + (delta if n["x"] in (cols[0], cols[1]) else 0.0)
        out.append('<g class="sankey-node" transform="translate(%.3f,%.3f)" '
                   'style="opacity: 1;">%s</g>'
                   % (n["x"], y, body))
    out.append(svg[cursor:])
    svg = "".join(out)
    if delta:
        svg = _recentre(svg, cols, delta)

    # Grow the canvas to the left so the relocated labels are inside it.
    vb = re.search(r'viewBox="([-\d.]+) ([-\d.]+) ([\d.]+) ([\d.]+)"', svg)
    x0, y0, w, h = (float(v) for v in vb.groups())
    sankey_x = float(re.search(
        r'class="sankey" transform="translate\(([-\d.]+),', svg).group(1))
    short = max(0.0, need - (sankey_x - x0))
    if short:
        svg = svg.replace(vb.group(0), 'viewBox="%.2f %.2f %.2f %.2f"'
                          % (x0 - short, y0, w + short, h))
        # the white background rect has to follow
        svg = re.sub(r'<rect x="0" y="0" width="%g" height="%g"' % (w, h),
                     '<rect x="%.2f" y="0" width="%.2f" height="%g"'
                     % (x0 - short, w + short, h), svg, count=1)
        # ... and so must the root width, or the renderer letterboxes the
        # canvas to the old aspect ratio and the margin comes out transparent.
        root = re.search(r'<svg[^>]*?width="([\d.]+)" height="([\d.]+)"', svg)
        rw, rh = float(root.group(1)), float(root.group(2))
        svg = svg.replace(root.group(0),
                          root.group(0).replace('width="%s"' % root.group(1),
                                                'width="%.2f"'
                                                % (rh * (w + short) / h)), 1)

    svg = re.sub(r'<g class="g-gtitle">.*?</g>', '', svg, flags=re.S)
    return svg, dropped, len(keep), short


def main(scale=1.0):
    svg, dropped, kept, short = fix(scale=scale)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(svg)
    print("wrote %s" % OUT)
    print("  isolate labels moved outside, canvas grown %.1f px to the left"
          % short)
    print("  enzyme labels: kept %d largest, dropped %d" % (kept, dropped))


if __name__ == "__main__":
    main(float(sys.argv[1]) if len(sys.argv) > 1 else 1.0)
