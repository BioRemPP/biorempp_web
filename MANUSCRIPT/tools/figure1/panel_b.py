"""Figure 1, panel B - UpSet plot of KO overlap between KEGG, HADEG and BioRemPP.

Vector rebuild of the original raster panel. The counts in BARS below are
computed from the shipped reference databases; run with --verify to recompute
them from src/data/databases and confirm the panel still matches the data.

    uv run --no-project --with pillow python tools/figure1/panel_b.py
    uv run --no-project --with pillow python tools/figure1/panel_b.py --verify
"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import Canvas, fit_check, measure  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "..", "..", "figures", "Figure1", "B.svg")

# --- data -------------------------------------------------------------------
# Row order, top to bottom, as in the original panel.
ROWS = ["HADEG", "KEGG  Degradation", "BioRemPP"]
ROW_COLOR = {"HADEG": "#F39C12", "KEGG  Degradation": "#27AE60",
             "BioRemPP": "#E74C3C"}
# Exclusive intersections, left to right, in the order displayed.
# Verified against src/data/databases (see counts_from_databases below).
BARS = [
    (("BioRemPP",), 1246),
    (("KEGG  Degradation",), 181),
    (("KEGG  Degradation", "BioRemPP"), 167),
    (("HADEG",), 142),
    (("HADEG", "KEGG  Degradation", "BioRemPP"), 102),
    (("HADEG", "KEGG  Degradation"), 67),
    (("HADEG", "BioRemPP"), 26),
]
# Set totals = sum of every intersection the set takes part in.
TOTALS = {r: sum(n for m, n in BARS if r in m) for r in ROWS}

# --- provenance -------------------------------------------------------------
DB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                      "..", "..", "..", "src", "data", "databases")
DB_FILES = {"HADEG": "hadeg_db.csv", "KEGG  Degradation": "kegg_degradation_db.csv",
            "BioRemPP": "biorempp_db.csv"}


def counts_from_databases(db_dir=DB_DIR):
    """Recompute every bar from the reference databases shipped with the app."""
    sets = {}
    for name, fn in DB_FILES.items():
        with open(os.path.join(db_dir, fn), encoding="utf8", errors="replace",
                  newline="") as f:
            sets[name] = {(row.get("ko") or "").strip()
                          for row in csv.DictReader(f, delimiter=";")} - {""}
    out = []
    for members, _n in BARS:
        inside = set.intersection(*(sets[m] for m in members))
        outside = set().union(*(sets[r] for r in ROWS if r not in members))
        out.append((members, len(inside - outside)))
    return out, {r: len(s) for r, s in sets.items()}

# --- geometry (native units; the panel is placed by its viewBox) -------------
W, H = 1500, 1000
BAR_FILL = "#2C5F8D"
BAND = "#DCE7F5"
DOT_ON = "#2B2B2B"
DOT_OFF = "#DEDEDE"
INK = "#1A1A1A"

MAT_X0, COL_W, NCOL = 578.0, 128.0, len(BARS)
MAT_X1 = MAT_X0 + COL_W * NCOL
BAR_W = COL_W * 0.60
TOP, BASE = 40.0, 685.0
YMAX, YTICKS = 1300.0, [0, 500, 1000]

ROW_Y = [740.0, 815.0, 890.0]
BAND_H = 62.0

TOT_RIGHT, TOT_LEFT = 300.0, 26.0
TOT_MAX, TOT_TICKS = 1600.0, [1500, 1000, 500, 0]
TOT_BAR_H = 40.0

FS_TICK, FS_VALUE, FS_ROW, FS_AXIS = 21, 21, 25, 27


def build():
    c = Canvas(W, H, background="#FFFFFF")
    checks = []

    # ---- intersection bar chart -------------------------------------------
    scale = (BASE - TOP) / YMAX
    for t in YTICKS:
        y = BASE - t * scale
        c.line(MAT_X0 - 22, y, MAT_X0 - 10, y, stroke=INK, sw=2.0)
        c.text(MAT_X0 - 30, y + FS_TICK * 0.36, f"{t}", FS_TICK, fill=INK,
               anchor="end")
    c.line(MAT_X0 - 10, TOP - 12, MAT_X0 - 10, BASE, stroke=INK, sw=2.4)
    c.line(MAT_X0 - 10, BASE, MAT_X1 + 10, BASE, stroke=INK, sw=2.4)
    c.vtext(MAT_X0 - 250, (TOP + BASE) / 2, "Intersection Size", FS_AXIS, fill=INK)

    for i, (members, n) in enumerate(BARS):
        cx = MAT_X0 + COL_W * (i + 0.5)
        h = n * scale
        c.rect(cx - BAR_W / 2, BASE - h, BAR_W, h, fill=BAR_FILL)
        c.text(cx, BASE - h - 14, f"{n}", FS_VALUE, fill=BAR_FILL, anchor="middle")
        checks.append((f"bar {n}", measure(str(n), FS_VALUE), COL_W))

    # ---- membership matrix -------------------------------------------------
    for r, y in zip(ROWS, ROW_Y):
        c.rect(MAT_X0, y - BAND_H / 2, MAT_X1 - MAT_X0, BAND_H, fill=BAND)
        c.text(MAT_X0 - 30, y + FS_ROW * 0.36, r, FS_ROW, fill=INK, anchor="end")

    for i, (members, _n) in enumerate(BARS):
        cx = MAT_X0 + COL_W * (i + 0.5)
        ys = [y for r, y in zip(ROWS, ROW_Y) if r in members]
        if len(ys) > 1:
            c.line(cx, min(ys), cx, max(ys), stroke=DOT_ON, sw=7.0)
        for r, y in zip(ROWS, ROW_Y):
            c.circle(cx, y, 12.0, fill=DOT_ON if r in members else DOT_OFF)

    # ---- total KO count (reversed axis, growing leftwards) -----------------
    tscale = (TOT_RIGHT - TOT_LEFT) / TOT_MAX
    for r, y in zip(ROWS, ROW_Y):
        w = TOTALS[r] * tscale
        c.rect(TOT_RIGHT - w, y - TOT_BAR_H / 2, w, TOT_BAR_H, fill=ROW_COLOR[r])
    ty = max(ROW_Y) + TOT_BAR_H / 2 + 12
    c.line(TOT_LEFT - 6, ty, TOT_RIGHT, ty, stroke=INK, sw=2.4)
    for t in TOT_TICKS:
        x = TOT_RIGHT - t * tscale
        c.line(x, ty, x, ty + 11, stroke=INK, sw=2.0)
        c.text(x, ty + 11 + FS_TICK, f"{t}", FS_TICK, fill=INK, anchor="middle")
    c.text((TOT_LEFT + TOT_RIGHT) / 2, ty + 11 + FS_TICK * 2.4, "Total KO Count",
           FS_AXIS, fill=INK, anchor="middle")

    # Row labels must not run into the matrix.
    for r in ROWS:
        checks.append((f"row {r}", measure(r, FS_ROW), MAT_X0 - 30 - TOT_RIGHT - 10))
    fit_check(checks, "panel B")
    return c


if __name__ == "__main__":
    if "--verify" in sys.argv:
        live, live_totals = counts_from_databases()
        ok = True
        for (members, shown), (_m, actual) in zip(BARS, live):
            flag = "ok " if shown == actual else "MISMATCH"
            ok &= shown == actual
            print(f"{flag}  {' & '.join(members):<42} panel={shown:>5} db={actual:>5}")
        for r in ROWS:
            flag = "ok " if TOTALS[r] == live_totals[r] else "MISMATCH"
            ok &= TOTALS[r] == live_totals[r]
            print(f"{flag}  total {r:<36} panel={TOTALS[r]:>5} db={live_totals[r]:>5}")
        raise SystemExit(0 if ok else 1)
    path = os.path.normpath(OUT)
    build().save(path)
    print("totals:", TOTALS)
    print("wrote", path)
