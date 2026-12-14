"""Figure 2, panel A - vector rebuild of the UC-2.1 results screen.

The original panel was a screen capture, which cannot be re-rendered at the
resolution NAR asks for. This redraws the same interface as vector geometry at
the capture's native size (1397 x 972).

The bar values are not traced from the image: they are the number of KOs per
isolate that match the BioRemPP reference database, recomputed from
ISOLATES_GENOMES/all.txt. Run with --verify to recompute and compare.

    uv run --no-project --with pillow python tools/figure2/panel_a.py
    uv run --no-project --with pillow python tools/figure2/panel_a.py --verify
"""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "figure1"))
from svgkit import Canvas, fit_check, measure  # noqa: E402

OUT = os.path.normpath(os.path.join(HERE, "..", "..", "figures", "figure2", "A.svg"))
GENOMES = os.path.normpath(os.path.join(HERE, "..", "..", "ISOLATES_GENOMES", "all.txt"))
DB = os.path.normpath(os.path.join(HERE, "..", "..", "..", "src", "data",
                                   "databases", "biorempp_db.csv"))

# --- data -------------------------------------------------------------------
# Sample order as displayed (descending richness; BD54 and E7 tie at 221).
BARS = [("BD127", 233), ("BD54", 221), ("E7", 221), ("BD120", 217),
        ("BD161", 187), ("BD117", 153), ("BD2", 147), ("BD147", 77)]
SLIDER_LABELS = ["0", "23", "46", "69", "92", "115", "138", "161", "184",
                 "207", "230"]
SLIDER_MAX = "233"

TITLE = "UC-2.1: Ranking of Samples by KO Richness"
CHART_TITLE = "Ranking of Samples by Functional Richness"
DATABASES = [("BioRemPP", True), ("HADEG", False), ("KEGG", False)]


def counts_from_genomes(path=GENOMES, db=DB):
    """Unique KOs per sample that are present in the BioRemPP database."""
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
    return {k: len(v & ref) for k, v in samples.items()}


# --- geometry ---------------------------------------------------------------
W, H = 1397, 972

BAR = "#3CB371"          # mediumseagreen, the plot's bar fill
MINT = "#78C2AD"         # muted theme green: active pill, secondary button
MINT_STRONG = "#56CC9D"  # primary button and outlined accents
BLUE_TXT = "#0056B5"
BLUE_FILL = "#EBF5FF"
SLIDER = "#ABE2FB"
INK = "#2B2B2B"
PLOT_INK = "#444444"
CARD_BD = "#D2D2D2"
INNER_BD = "#DFDFDF"
HEAD_BG = "#FBFBFB"
HEAD_BD = "#CECECE"
BADGE = "#3A3A3A"
TOOL = "#B8B8B8"

AX_X, BASE = 169.0, 789.5
PX_PER_KO = 61.0 / 50.0           # tick spacing measured on the capture
BAR_X0, BAR_W, BAR_PITCH = 184.0, 106.0, 134.86
YTICKS = [0, 50, 100, 150, 200]

CHECKS = []


def icon(c, name, x, y, s, col):
    h = s / 2.0
    if name == "chart":
        for i, (dx, hh) in enumerate(((-0.66, 0.45), (0.0, 0.95), (0.66, 0.70))):
            c.rect(x + dx * h - h * 0.24, y + h - hh * h * 2 * 0.5, h * 0.48,
                   hh * h, fill=col)
    elif name == "info":
        c.circle(x, y, h * 0.95, fill=col)
        c.text(x, y + h * 0.52, "i", s * 0.95, bold=True, fill="#FFFFFF",
               anchor="middle")
    elif name == "download":
        c.path(f"M{x:.1f},{y-h*0.85:.1f} L{x:.1f},{y+h*0.15:.1f} "
               f"M{x-h*0.45:.1f},{y-h*0.30:.1f} L{x:.1f},{y+h*0.15:.1f} "
               f"L{x+h*0.45:.1f},{y-h*0.30:.1f}", stroke=col, sw=s * 0.17)
        c.rect(x - h * 0.75, y + h * 0.45, s * 0.75, s * 0.22, fill=col, rx=s * 0.07)
    elif name == "caret":
        c.poly([(x - h, y - h * 0.35), (x + h, y - h * 0.35), (x, y + h * 0.55)],
               fill=col)
    elif name == "chevron_up":
        c.path(f"M{x-h:.1f},{y+h*0.4:.1f} L{x:.1f},{y-h*0.4:.1f} "
               f"L{x+h:.1f},{y+h*0.4:.1f}", stroke=col, sw=s * 0.16)


def modebar(c, x, y, s, col):
    """The Plotly mode bar: ten small outline glyphs, drawn generically."""
    gap = 27.0
    for i in range(10):
        cx = x + i * gap
        if i == 0:                                   # camera
            c.rect(cx - s * 0.5, y - s * 0.28, s, s * 0.62, fill="none",
                   stroke=col, sw=1.6, rx=2)
            c.circle(cx, y + s * 0.03, s * 0.2, fill="none", stroke=col, sw=1.6)
        elif i == 1:                                 # zoom
            c.circle(cx - s * 0.1, y - s * 0.08, s * 0.33, fill="none",
                     stroke=col, sw=1.8)
            c.line(cx + s * 0.16, y + s * 0.18, cx + s * 0.46, y + s * 0.46,
                   stroke=col, sw=2.0, cap="round")
        elif i == 2:                                 # pan
            c.line(cx, y - s * 0.45, cx, y + s * 0.45, stroke=col, sw=1.8)
            c.line(cx - s * 0.45, y, cx + s * 0.45, y, stroke=col, sw=1.8)
        elif i in (3, 4):                            # select / lasso
            c.rect(cx - s * 0.45, y - s * 0.35, s * 0.9, s * 0.7, fill="none",
                   stroke=col, sw=1.6, rx=2, dash="3,3")
        elif i in (5, 6):                            # zoom in / out
            c.rect(cx - s * 0.45, y - s * 0.35, s * 0.9, s * 0.7, fill="none",
                   stroke=col, sw=1.6, rx=2)
            c.line(cx - s * 0.2, y, cx + s * 0.2, y, stroke=col, sw=1.8)
            if i == 5:
                c.line(cx, y - s * 0.2, cx, y + s * 0.2, stroke=col, sw=1.8)
        elif i == 7:                                 # autoscale
            c.path(f"M{cx-s*0.45:.1f},{y-s*0.35:.1f} L{cx+s*0.45:.1f},{y+s*0.35:.1f} "
                   f"M{cx-s*0.45:.1f},{y+s*0.35:.1f} L{cx+s*0.45:.1f},{y-s*0.35:.1f}",
                   stroke=col, sw=1.6)
        elif i == 8:                                 # reset axes (home)
            c.path(f"M{cx-s*0.45:.1f},{y:.1f} L{cx:.1f},{y-s*0.42:.1f} "
                   f"L{cx+s*0.45:.1f},{y:.1f} L{cx+s*0.3:.1f},{y:.1f} "
                   f"L{cx+s*0.3:.1f},{y+s*0.38:.1f} L{cx-s*0.3:.1f},{y+s*0.38:.1f} "
                   f"L{cx-s*0.3:.1f},{y:.1f} Z", fill="none", stroke=col, sw=1.6)
        else:                                        # active: filled bar glyph
            c.rect(cx - s * 0.5, y - s * 0.42, s, s * 0.84, fill=BADGE, rx=2)
            for k, hh in enumerate((0.30, 0.52, 0.38)):
                c.rect(cx - s * 0.3 + k * s * 0.22, y + s * 0.3 - s * hh,
                       s * 0.13, s * hh, fill="#FFFFFF")


def build():
    CHECKS.clear()
    c = Canvas(W, H, background="#FFFFFF")

    # ---- outer card and its header ----------------------------------------
    c.rect(44, 33, 1289, 926, fill="#FFFFFF", stroke=CARD_BD, sw=1.4, rx=8)
    c.path("M44,41 a8,8 0 0,1 8,-8 L1325,33 a8,8 0 0,1 8,8 L1333,96 L44,96 Z",
           fill=HEAD_BG)
    c.line(44, 96, 1333, 96, stroke=HEAD_BD, sw=1.4)
    icon(c, "chart", 80, 65, 22, PLOT_INK)
    c.text(98, 74, TITLE, 26, bold=True, fill=INK)
    CHECKS.append((TITLE, 98 + measure(TITLE, 26, True), 1020))

    c.rect(1029, 46, 81, 38, fill=MINT, rx=6)
    c.text(1069, 72, "Methods", 19, fill="#FFFFFF", anchor="middle")
    c.rect(1118, 46, 187, 38, fill=MINT_STRONG, rx=6)
    icon(c, "download", 1134, 65, 19, "#FFFFFF")
    c.text(1152, 72, "Download Data", 18, bold=True, fill="#FFFFFF")
    icon(c, "caret", 1294, 66, 12, "#FFFFFF")
    CHECKS.append(("Download Data", 1152 + measure("Download Data", 18, True), 1286))

    # ---- use-case description strip ---------------------------------------
    c.rect(69, 121, 1239, 38, fill="#FFFFFF", stroke=MINT_STRONG, sw=1.6, rx=6)
    label = "View Use Case Description"
    wl = measure(label, 20)
    icon(c, "info", 688 - wl / 2 - 16, 140, 18, "#1A9E62")
    c.text(688 - wl / 2 + 2, 147, label, 20, fill="#1A9E62")

    # ---- results panel -----------------------------------------------------
    c.rect(69, 175, 1239, 751, fill="#FFFFFF", stroke=INNER_BD, sw=1.4, rx=5)
    c.rect(69, 175, 1239, 53, fill=BLUE_FILL, stroke=INNER_BD, sw=1.4, rx=5)
    c.text(90, 209, "View Results", 21, fill=BLUE_TXT)
    icon(c, "chevron_up", 1262, 201, 20, BLUE_TXT)

    c.text(88, 265, "Select Database:", 15, bold=True, fill=INK)
    CHECKS.append(("Select Database:", 88 + measure("Select Database:", 15, True), 211))
    px, pills = 213.0, []
    for name, active in DATABASES:
        w = measure(name, 19) + 26
        pills.append((px, w, name, active))
        px += w + 4
    for x, w, name, active in pills:
        c.rect(x, 244, w, 30, fill=MINT if active else "#FFFFFF",
               stroke="none" if active else MINT, sw=1.4, rx=4)
        c.text(x + w / 2, 265, name, 19,
               fill="#FFFFFF" if active else MINT, anchor="middle")

    c.text(88, 332, "Filter by KO Count Range:", 19, bold=True, fill=INK)

    # ---- range slider ------------------------------------------------------
    sx0, sx1, sy = 114.5, 1262.5, 353.0
    c.line(sx0, sy, sx1, sy, stroke=SLIDER, sw=4.0, cap="round")
    # Ten even steps up to 230, then the maximum crammed against the end,
    # exactly as the control renders it.
    last = 1247.5
    stops = [sx0 + (last - sx0) * i / 10.0 for i in range(11)] + [sx1]
    for i, x in enumerate(stops):
        c.circle(x, sy - 5, 6.5, fill="#FFFFFF", stroke=SLIDER, sw=2.2)
        if i < len(SLIDER_LABELS):
            c.text(x, 382, SLIDER_LABELS[i], 16, fill=PLOT_INK, anchor="middle")
    for x, txt in ((sx0, "0"), (sx1, SLIDER_MAX)):
        w = measure(txt, 16, True) + 14
        c.rect(x - w / 2, 368, w, 22, fill=BADGE, rx=4)
        c.text(x, 384, txt, 16, bold=True, fill="#FFFFFF", anchor="middle")

    # ---- plot --------------------------------------------------------------
    modebar(c, 1030, 415, 17, TOOL)
    c.text(688, 450, CHART_TITLE, 24, fill=INK, anchor="middle")
    CHECKS.append((CHART_TITLE, measure(CHART_TITLE, 24), 1150))

    for t in YTICKS:
        y = BASE - t * PX_PER_KO
        c.line(AX_X - 7, y, AX_X, y, stroke=PLOT_INK, sw=1.6)
        c.text(AX_X - 12, y + 6, f"{t}", 17, fill=PLOT_INK, anchor="end")
    c.line(AX_X, BASE - 250 * PX_PER_KO, AX_X, BASE, stroke=PLOT_INK, sw=1.6)
    c.line(AX_X, BASE, 1240, BASE, stroke=PLOT_INK, sw=1.6)
    c.vtext(105, (BASE + 500) / 2, "Number of Unique KOs", 25, fill=PLOT_INK)

    for i, (name, n) in enumerate(BARS):
        x = BAR_X0 + i * BAR_PITCH
        h = n * PX_PER_KO
        c.rect(x, BASE - h, BAR_W, h, fill=BAR)
        cx, cy = x + BAR_W / 2, BASE + 14
        c.group(f'<g transform="rotate(-45 {cx:.1f} {cy:.1f})">'
                f'<text x="{cx:.1f}" y="{cy:.1f}" '
                f'font-family="Arial, Helvetica, sans-serif" font-size="24" font-weight="bold" '
                f'fill="{PLOT_INK}" text-anchor="end">{name}</text></g>')
    c.text(708, 876, "Sample ID", 25, fill=PLOT_INK, anchor="middle")

    fit_check(CHECKS, "figure 2 panel A")
    return c


if __name__ == "__main__":
    if "--verify" in sys.argv:
        live = counts_from_genomes()
        ok = True
        for name, shown in BARS:
            actual = live.get(name)
            good = shown == actual
            ok &= good
            print(f"{'ok ' if good else 'MISMATCH'}  {name:<8} "
                  f"panel={shown:>4} genomes={actual}")
        raise SystemExit(0 if ok else 1)
    build().save(OUT)
    print("wrote", OUT)
