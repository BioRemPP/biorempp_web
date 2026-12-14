"""Figure 2, panel C - sample functional similarity (KO-based) heatmap.

WHY THIS EXISTS: figures/figure2/c.svg was a byte-for-byte copy of b.svg (the
PCA), so the exported heatmap was missing. This rebuilds it from the same
source the app uses, as vector.

METHOD: each sample is a binary presence/absence vector over the union of the
KOs that the eight isolates share with the BioRemPP reference database
(424 KOs); the cell value is the Pearson correlation between two such vectors.
If the application computes the similarity differently, re-export the panel
from the app, drop it in as c.svg, and make_figure2.py will use that instead
of this file.

    uv run --no-project --with pillow --with numpy python tools/figure2/panel_c.py
"""
import csv
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "figure1"))
from svgkit import Canvas, measure  # noqa: E402

OUT = os.path.normpath(os.path.join(HERE, "..", "..", "figures", "figure2",
                                    "C_generated.svg"))
GENOMES = os.path.normpath(os.path.join(HERE, "..", "..", "ISOLATES_GENOMES", "all.txt"))
DB = os.path.normpath(os.path.join(HERE, "..", "..", "..", "src", "data",
                                   "databases", "biorempp_db.csv"))

ORDER = ["BD117", "BD120", "BD127", "BD147", "BD161", "BD2", "BD54", "E7"]
TITLE = "Sample Functional Similarity (KO-based)"

W, H = 800, 548
INK = "#2B2B2B"
PLOT_INK = "#444444"

# matplotlib RdBu_r anchors, low (-1) to high (+1)
RDBU_R = ["#053061", "#2166AC", "#4393C3", "#92C5DE", "#D1E5F0",
          "#F7F7F7", "#FDDBC7", "#F4A582", "#D6604D", "#B2182B", "#67001F"]


def ramp(v):
    """Map v in [-1, 1] onto RdBu_r."""
    t = min(1.0, max(0.0, (v + 1.0) / 2.0)) * (len(RDBU_R) - 1)
    i = min(int(t), len(RDBU_R) - 2)
    f = t - i
    a = tuple(int(RDBU_R[i][k:k + 2], 16) for k in (1, 3, 5))
    b = tuple(int(RDBU_R[i + 1][k:k + 2], 16) for k in (1, 3, 5))
    return "#%02X%02X%02X" % tuple(round(a[k] + (b[k] - a[k]) * f) for k in range(3))


def correlation(path=GENOMES, db=DB, order=ORDER):
    with open(db, encoding="utf8", errors="replace", newline="") as f:
        ref = {(r.get("ko") or "").strip()
               for r in csv.DictReader(f, delimiter=";")} - {""}
    samples, name = {}, None
    for line in open(path, encoding="utf8", errors="replace"):
        line = line.strip()
        if not line:
            continue
        if line.startswith(">"):
            name = line[1:]
            samples.setdefault(name, set())
        elif name:
            samples[name].add(line)
    prof = {s: samples[s] & ref for s in order}
    univ = sorted(set().union(*prof.values()))
    m = np.array([[1.0 if k in prof[s] else 0.0 for k in univ] for s in order])
    return np.corrcoef(m), len(univ)


def build(c_matrix):
    n = len(ORDER)
    c = Canvas(W, H, background="#FFFFFF")

    left, top, size = 232.0, 44.0, 376.0
    cell = size / n
    cb_x, cb_w = left + size + 58, 26.0



    for i in range(n):
        for j in range(n):
            c.rect(left + j * cell, top + i * cell, cell + 0.4, cell + 0.4,
                   fill=ramp(float(c_matrix[i, j])))
    c.rect(left, top, size, size, fill="none", stroke="#FFFFFF", sw=0.8)

    for i, s in enumerate(ORDER):
        c.text(left - 10, top + (i + 0.5) * cell + 5, s, 14, bold=True,
               fill=INK, anchor="end")
    for j, s in enumerate(ORDER):
        x, y = left + (j + 0.5) * cell, top + size + 12
        c.group(f'<g transform="rotate(-45 {x:.1f} {y:.1f})">'
                f'<text x="{x:.1f}" y="{y:.1f}" '
                f'font-family="Arial, Helvetica, sans-serif" font-size="14" '
                f'font-weight="bold" fill="{INK}" text-anchor="end">{s}</text></g>')

    longest = max(measure(s, 14, True) for s in ORDER)
    c.vtext(left - 22 - longest, top + size / 2, "Sample", 16, bold=True, fill=INK)
    c.text(left + size / 2, top + size + 46 + longest * 0.71, "Sample", 16,
           bold=True, fill=INK, anchor="middle")

    # colour bar
    steps = 120
    for k in range(steps):
        v = 1.0 - 2.0 * k / (steps - 1)
        c.rect(cb_x, top + size * k / steps, cb_w, size / steps + 0.4,
               fill=ramp(v))
    c.rect(cb_x, top, cb_w, size, fill="none", stroke="#CCCCCC", sw=0.8)
    for v in (1.0, 0.5, 0.0, -0.5, -1.0):
        y = top + size * (1.0 - v) / 2.0
        c.line(cb_x + cb_w, y, cb_x + cb_w + 5, y, stroke=PLOT_INK, sw=1.1)
        c.text(cb_x + cb_w + 9, y + 5, f"{v:g}", 13, fill=PLOT_INK)
    c.text(cb_x - 2, top - 12, "Correlation", 14, fill=INK)
    return c


if __name__ == "__main__":
    mat, n_ko = correlation()
    build(mat).save(OUT)
    print(f"{len(ORDER)} samples over {n_ko} BioRemPP-matched KOs")
    print("     " + "".join(f"{s:>8}" for s in ORDER))
    for i, s in enumerate(ORDER):
        print(f"{s:<6}" + "".join(f"{mat[i, j]:8.2f}" for j in range(len(ORDER))))
    print("wrote", OUT)
