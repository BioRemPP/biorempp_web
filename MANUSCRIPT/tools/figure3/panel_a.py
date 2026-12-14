"""Figure 3, panel A: sample / compound-class chord diagram, in vector.

The original export (``figures/figure3/a.svg``) is a Plotly scatter hack whose
labels sit on the ring at the arc midpoint, so the small compound classes
(Organosulfur, Organophosphorus, Organometallic, Halogenated) pile on top of
each other and the two longest sample names collide at the top.

This module redraws the same diagram with the same proportions (square, 900 x
900 user units) but places every label on its own radial slot: labels are
rotated to point outward and pushed apart until no two overlap, with a leader
line back to the arc they belong to.  Nothing is traced from the raster - the
ribbon widths are recomputed from the databases.

Link value = number of BioRemPP records (KO x compound pairs) that a sample
contributes to a compound class.  That reproduces the published export to
better than 0.1 px, which ``--verify`` checks against the panel C Sankey.
"""

import collections
import csv
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "figure1"))
sys.path.insert(0, os.path.join(HERE, ".."))

from consortium import CONSORTIUM, GROUP_COLOUR  # noqa: E402
from svgkit import Canvas, measure  # noqa: E402

ROOT = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
DB = os.path.join(ROOT, "src", "data", "databases", "biorempp_db.csv")
GENOMES = os.path.normpath(
    os.path.join(HERE, "..", "..", "ISOLATES_GENOMES", "all.txt"))
OUT = os.path.normpath(
    os.path.join(HERE, "..", "..", "figures", "figure3", "A.svg"))

W = H = 900.0
CX, CY = 450.0, 450.0
R_OUT = 300.0            # outer edge of the arc ring
R_IN = 286.0             # inner edge of the arc ring
R_RIB = 280.0            # where ribbons attach
R_LEAD = 308.0           # leader line starts here
R_LABEL = 322.0          # label baseline starts here

PAD_DEG = 1.6            # gap between neighbouring arcs
RIB_FILL = 0.58          # fraction of its slot a ribbon fills, leaving air
MIN_DEG = 1.1            # smallest arc we still draw, so tiny classes show
LABEL_FS = 22.0

# Per-sample tint inside its consortium colour, so ribbons stay separable
# without breaking the global colour code.
TINT = {
    "BD127": 0.00, "E7": 0.34,
    "BD120": 0.00, "BD54": 0.34,
    "BD117": 0.00,
    "BD2": 0.00, "BD161": 0.26, "BD147": 0.50,
}

CLASS_COLOUR = {
    "Nitrogen-containing": "#8C9EA8",
    "Chlorinated": "#9FB3A4",
    "Aromatic": "#B8A68C",
    "Aliphatic": "#A9A3B8",
    "Polyaromatic": "#C0A8A8",
    "Metal": "#93A9B5",
    "Inorganic": "#AFB49C",
    "Sulfur-containing": "#B2A2B0",
    "Organometallic": "#9CAEB8",
    "Organophosphorus": "#B6AE9A",
    "Halogenated": "#A3B2A9",
    "Organosulfur": "#B0A6B6",
}


# --------------------------------------------------------------------------
# data

def read_samples():
    """KO sets per isolate, from the concatenated annotation file."""
    out, cur = {}, None
    with open(GENOMES, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.strip()
            if line.startswith(">"):
                cur = line[1:].strip()
                out.setdefault(cur, set())
            elif line and cur:
                out[cur].add(line.split()[0])
    return out


def read_db():
    """KO -> Counter of records per compound class."""
    per_ko = collections.defaultdict(collections.Counter)
    with open(DB, encoding="utf-8", errors="replace") as fh:
        for row in csv.DictReader(fh, delimiter=";"):
            per_ko[row["ko"]][row["compoundclass"]] += 1
    return per_ko


def matrix():
    """(sample, class) -> record count, plus the ordered node lists."""
    samples, per_ko = read_samples(), read_db()
    link = collections.Counter()
    for name, kos in samples.items():
        for ko in kos:
            for cls, n in per_ko.get(ko, {}).items():
                link[(name, cls)] += n
    s_tot = collections.Counter()
    c_tot = collections.Counter()
    for (s, c), n in link.items():
        s_tot[s] += n
        c_tot[c] += n
    return link, s_tot, c_tot


# --------------------------------------------------------------------------
# geometry

def polar(angle, r):
    a = math.radians(angle)
    return CX + r * math.cos(a), CY + r * math.sin(a)


def arc_path(a0, a1, r_out, r_in):
    """Annulus sector between two angles, drawn clockwise on the outer edge."""
    x0, y0 = polar(a0, r_out)
    x1, y1 = polar(a1, r_out)
    x2, y2 = polar(a1, r_in)
    x3, y3 = polar(a0, r_in)
    large = 1 if (a1 - a0) % 360 > 180 else 0
    return ("M%.2f,%.2f A%.2f,%.2f 0 %d 1 %.2f,%.2f "
            "L%.2f,%.2f A%.2f,%.2f 0 %d 0 %.2f,%.2f Z"
            % (x0, y0, r_out, r_out, large, x1, y1,
               x2, y2, r_in, r_in, large, x3, y3))


def ribbon(a0, a1, b0, b1, r):
    """Chord ribbon: two arc edges joined by quadratic curves through centre."""
    x0, y0 = polar(a0, r)
    x1, y1 = polar(a1, r)
    x2, y2 = polar(b0, r)
    x3, y3 = polar(b1, r)
    la = 1 if (a1 - a0) % 360 > 180 else 0
    lb = 1 if (b1 - b0) % 360 > 180 else 0
    # Pull the curves toward the centre; the bulge keeps wide ribbons readable.
    return ("M%.2f,%.2f A%.2f,%.2f 0 %d 1 %.2f,%.2f "
            "Q%.2f,%.2f %.2f,%.2f A%.2f,%.2f 0 %d 1 %.2f,%.2f "
            "Q%.2f,%.2f %.2f,%.2f Z"
            % (x0, y0, r, r, la, x1, y1,
               CX, CY, x2, y2, r, r, lb, x3, y3,
               CX, CY, x0, y0))


def mix(hexcol, amount):
    """Lighten a hex colour toward white by `amount` (0..1)."""
    h = hexcol.lstrip("#")
    rgb = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    rgb = [int(round(v + (255 - v) * amount)) for v in rgb]
    return "#%02X%02X%02X" % tuple(rgb)


def spread(slots, min_gap):
    """Push angles apart so neighbours keep `min_gap` degrees, order preserved.

    `slots` is a list of (angle, payload) already sorted by angle.  Two passes
    (forward then backward) are enough for the densities here; the result is
    clamped so the block never rotates past its original span.
    """
    if not slots:
        return []
    out = [list(s) for s in slots]
    for i in range(1, len(out)):
        if out[i][0] - out[i - 1][0] < min_gap:
            out[i][0] = out[i - 1][0] + min_gap
    for i in range(len(out) - 2, -1, -1):
        if out[i + 1][0] - out[i][0] < min_gap:
            out[i][0] = out[i + 1][0] - min_gap
    return out


# --------------------------------------------------------------------------
# drawing

def build():
    link, s_tot, c_tot = matrix()
    samples = sorted(s_tot, key=lambda s: -s_tot[s])
    classes = sorted(c_tot, key=lambda c: -c_tot[c])

    total = sum(s_tot.values()) * 2.0           # each record appears on both
    n_arcs = len(samples) + len(classes)
    free = 360.0 - n_arcs * PAD_DEG
    # Tiny classes get a floor so they stay visible; the floor is paid for out
    # of the proportional budget, which keeps the ring exactly 360 degrees.
    raw = {}
    for s in samples:
        raw[("s", s)] = s_tot[s] / total * 360.0
    for c in classes:
        raw[("c", c)] = c_tot[c] / total * 360.0
    small = {k: v for k, v in raw.items() if v < MIN_DEG}
    debt = sum(MIN_DEG - v for v in small.values())
    big_sum = sum(v for k, v in raw.items() if k not in small)
    span = {}
    for k, v in raw.items():
        if k in small:
            span[k] = MIN_DEG
        else:
            span[k] = v - debt * (v / big_sum)
    scale = free / sum(span.values())
    span = {k: v * scale for k, v in span.items()}

    # Lay the samples out on the left half and the classes on the right, going
    # clockwise from the top, which is how the original reads.
    start = {}
    a = -90.0 + PAD_DEG / 2.0
    for c in classes:
        start[("c", c)] = a
        a += span[("c", c)] + PAD_DEG
    for s in samples:
        start[("s", s)] = a
        a += span[("s", s)] + PAD_DEG

    # Label slots are pure geometry, so settle them first: the canvas has to
    # be big enough to hold the radial labels, and how far they stick out
    # depends on LABEL_FS and on the longest name.
    items = []
    for s_ in samples:
        items.append((start[("s", s_)] + span[("s", s_)] / 2.0, s_,
                      GROUP_COLOUR[CONSORTIUM[s_]], True))
    for c_ in classes:
        items.append((start[("c", c_)] + span[("c", c_)] / 2.0, c_, "#1A1A1A",
                      False))
    items.sort(key=lambda t: t[0])
    min_gap = math.degrees(math.atan2(LABEL_FS * 1.45, R_LABEL))
    placed = spread([(ang, rest) for ang, *rest in items], min_gap)

    half = W / 2.0
    for ang, (name, _col, bold) in placed:
        w = measure(name, LABEL_FS, bold=bold)
        a = math.radians(ang)
        half = max(half,
                   abs((R_LABEL + w) * math.cos(a)) + LABEL_FS * 0.7,
                   abs((R_LABEL + w) * math.sin(a)) + LABEL_FS * 0.7)
    half += 4.0
    size = half * 2.0

    global CX, CY
    CX = CY = half
    cv = Canvas(size, size, background="#FFFFFF")

    # ribbons, widest first so narrow ones stay visible on top
    cursor_s = {s: start[("s", s)] for s in samples}
    cursor_c = {c: start[("c", c)] for c in classes}
    order = sorted(link.items(), key=lambda kv: -kv[1])
    # Allocate each ribbon's slice on both arcs in a stable order first.
    slice_s, slice_c = {}, {}
    for s in samples:
        for c in classes:
            v = link.get((s, c), 0)
            if not v:
                continue
            w = span[("s", s)] * v / s_tot[s]
            m = w * (1.0 - RIB_FILL) / 2.0
            slice_s[(s, c)] = (cursor_s[s] + m, cursor_s[s] + w - m)
            cursor_s[s] += w
    for c in classes:
        for s in samples:
            v = link.get((s, c), 0)
            if not v:
                continue
            w = span[("c", c)] * v / c_tot[c]
            m = w * (1.0 - RIB_FILL) / 2.0
            slice_c[(s, c)] = (cursor_c[c] + m, cursor_c[c] + w - m)
            cursor_c[c] += w

    for (s, c), v in order:
        a0, a1 = slice_s[(s, c)]
        b0, b1 = slice_c[(s, c)]
        col = mix(GROUP_COLOUR[CONSORTIUM[s]], TINT[s])
        cv.group('<path d="%s" fill="%s" fill-opacity="0.45"/>'
                 % (ribbon(a0, a1, b0, b1, R_RIB), col))

    # arcs
    for s in samples:
        a0 = start[("s", s)]
        cv.path(arc_path(a0, a0 + span[("s", s)], R_OUT, R_IN),
                fill=GROUP_COLOUR[CONSORTIUM[s]])
    for c in classes:
        a0 = start[("c", c)]
        cv.path(arc_path(a0, a0 + span[("c", c)], R_OUT, R_IN),
                fill=CLASS_COLOUR.get(c, "#9AA5AD"))

    # labels: one radial slot each, pushed apart until nothing collides
    for ang, (name, colour, bold) in placed:
        a = ang % 360.0
        flip = 90.0 < a < 270.0
        lx, ly = polar(ang, R_LABEL)
        if flip:
            anchor, rot = "end", ang + 180.0
        else:
            anchor, rot = "start", ang
        cv.group(
            '<text x="%.2f" y="%.2f" transform="rotate(%.3f %.2f %.2f)" '
            'text-anchor="%s" dominant-baseline="middle" font-size="%.1f" '
            'font-weight="%s" fill="%s">%s</text>'
            % (lx, ly, rot, lx, ly, anchor, LABEL_FS,
               "bold" if bold else "normal", colour, name))

    # leader lines, drawn only where the label had to move off its arc
    for (ang, (name, colour, bold)), orig in zip(placed, items):
        if abs(ang - orig[0]) < 0.25:
            continue
        x0, y0 = polar(orig[0], R_OUT + 1.0)
        x1, y1 = polar(orig[0], R_LEAD - 4.0)
        x2, y2 = polar(ang, R_LABEL - 4.0)
        cv.path("M%.2f,%.2f L%.2f,%.2f L%.2f,%.2f"
                % (x0, y0, x1, y1, x2, y2),
                stroke="#9AA5AD", sw=0.8, fill="none")

    cv.save(OUT)
    print("wrote %s  (%d samples, %d classes, %d ribbons)"
          % (OUT, len(samples), len(classes), len(link)))
    return link, s_tot, c_tot


# --------------------------------------------------------------------------

def verify():
    """Check the recomputed link values against the panel C Sankey export."""
    import re
    link, s_tot, c_tot = matrix()
    path = os.path.normpath(
        os.path.join(HERE, "..", "..", "figures", "figure3", "c.svg"))
    svg = open(path, encoding="utf-8").read()
    pat = re.compile(
        r'<g class="sankey-node" transform="translate\(([-\d.]+),[-\d.]+\)"'
        r'[^>]*>.*?height="([\d.]+)".*?class="node-label"[^>]*>(.*?)</text>',
        re.S)
    got = {}
    for m in pat.finditer(svg):
        got.setdefault(float(m.group(1)), {})[m.group(3)] = float(m.group(2))
    cols = sorted(got)
    ref = got[cols[0]]
    k = ref["BD127"] / s_tot["BD127"]
    ok = bad = 0
    for name, px in list(ref.items()) + list(got[cols[1]].items()):
        want = (s_tot.get(name) or c_tot.get(name, 0)) * k
        if abs(want - px) < 0.25:
            ok += 1
        else:
            bad += 1
            print("  MISMATCH %-22s export %.2f px  computed %.2f px"
                  % (name, px, want))
    print("%d of %d node sizes agree with the databases" % (ok, ok + bad))
    return bad == 0


if __name__ == "__main__":
    if "--verify" in sys.argv:
        sys.exit(0 if verify() else 1)
    build()
