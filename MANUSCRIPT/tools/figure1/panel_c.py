"""Figure 1, panel C - vector rebuild of the BioRemPP results interface.

The original panel was a screen capture, which is a raster and cannot be
re-rendered at the resolution NAR asks for. This script redraws the same two
cards as vector geometry at the capture's native size (1660 x 948), so the
panel stays legible at any output resolution and every value is editable.

    uv run --no-project --with pillow python tools/figure1/panel_c.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import Canvas, fit_check, measure  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "..", "..", "figures", "Figure1", "C.svg")

W, H = 1660, 948

# --- interface palette, sampled from the capture ----------------------------
GREEN = "#00814B"
GREEN_PILL = "#0A7F30"
GREEN_BTN = "#0A8835"
BLUE = "#0A5BF0"
BLUE_PILL = "#077DBF"
BLUE_BTN = "#197CC0"
TEAL = "#006E97"
ORANGE = "#FEA404"
INK = "#1A1D21"
MUTED = "#4A5159"
RULE = "#DFE3E8"
CHIP_BG = "#F7F8FA"
CHIP_BD = "#D8DDE3"

# --- content ----------------------------------------------------------------
CARD1_TITLE = "Data Tables and Database Integration"
CARD1_PILLS = [("4 Databases", GREEN_PILL, "db"), ("8 Analysis Modules", BLUE_PILL, "chart")]
CARD1_SUB = ("Comprehensive overview of integrated data across BioRemPP, "
             "HADEG, ToxCSM, and KEGG databases")
TILES = [("flask", "9", GREEN_PILL, "Samples Processed"),
         ("dna", "23644", BLUE, "KO Identifiers"),
         ("clock", "0.03s", BLUE, "Processing Time")]
METRICS = [("link", "Integrated Relations", "17,501", True),
           ("db", "Databases with Matches", "4/4", False),
           ("pct", "KO Match Rate", "2.55%", False)]
CONTRIB = ["BioRemPP: 14,131 (80.7%)", "HADEG: 1,737 (9.9%)",
           "ToxCSM: 902 (5.2%)", "KEGG: 731 (4.2%)"]

CARD2_TITLE = "BioRemPP Integrated Database"
CARD2_SUB = ("Integrates your data with the BioRemPP curated database of "
             "bioremediation-associated genes, enzymes, and pathways, enabling "
             "comprehensive annotation and functional analysis.")
OVERVIEW = [("14,131", BLUE, None, "Enzyme-Compound Relations"),
            ("198", GREEN_PILL, "384", "Environmental Compounds"),
            ("12", TEAL, "12", "Compound Classes"),
            ("9", ORANGE, "9", "Regulatory Frameworks")]
FOOTER = "View BioRemPP Integrated Results Table"

CHECKS = []


# --- icon glyphs ------------------------------------------------------------
def icon(c, name, x, y, s, col):
    """Draw glyph `name` centred on (x, y) at nominal size s."""
    h = s / 2.0
    if name == "db":
        for i, dy in enumerate((-h * 0.55, 0.0, h * 0.55)):
            c.path(f"M{x-h:.1f},{y+dy:.1f} a{h:.1f},{h*0.42:.1f} 0 1,0 {2*h:.1f},0 "
                   f"a{h:.1f},{h*0.42:.1f} 0 1,0 {-2*h:.1f},0 Z", fill=col)
    elif name == "chart":
        c.path(f"M{x-h:.1f},{y+h*0.6:.1f} L{x-h*0.25:.1f},{y-h*0.2:.1f} "
               f"L{x+h*0.2:.1f},{y+h*0.25:.1f} L{x+h:.1f},{y-h*0.75:.1f}",
               stroke=col, sw=s * 0.17)
    elif name == "flask":
        c.path(f"M{x-h*0.38:.1f},{y-h:.1f} L{x-h*0.38:.1f},{y-h*0.15:.1f} "
               f"L{x-h*0.78:.1f},{y+h*0.85:.1f} L{x+h*0.78:.1f},{y+h*0.85:.1f} "
               f"L{x+h*0.38:.1f},{y-h*0.15:.1f} L{x+h*0.38:.1f},{y-h:.1f} Z",
               fill=col)
        c.line(x - h * 0.6, y - h, x + h * 0.6, y - h, stroke=col, sw=s * 0.16, cap="round")
    elif name == "dna":
        for sgn in (1, -1):
            c.path(f"M{x-sgn*h*0.62:.1f},{y-h*0.9:.1f} "
                   f"C{x+sgn*h*0.80:.1f},{y-h*0.30:.1f} "
                   f"{x-sgn*h*0.80:.1f},{y+h*0.30:.1f} "
                   f"{x+sgn*h*0.62:.1f},{y+h*0.9:.1f}", stroke=col, sw=s * 0.13)
        for dy, wf in ((-h * 0.42, 0.52), (0.0, 0.70), (h * 0.42, 0.52)):
            c.line(x - h * wf * 0.6, y + dy, x + h * wf * 0.6, y + dy,
                   stroke=col, sw=s * 0.09)
        c.line(x - h * 0.72, y - h * 0.9, x + h * 0.52, y - h * 0.9, stroke=col,
               sw=s * 0.13, cap="round")
        c.line(x - h * 0.72, y + h * 0.9, x + h * 0.52, y + h * 0.9, stroke=col,
               sw=s * 0.13, cap="round")
    elif name == "clock":
        c.circle(x, y, h * 0.92, fill=col)
        c.path(f"M{x:.1f},{y-h*0.52:.1f} L{x:.1f},{y:.1f} L{x+h*0.45:.1f},{y+h*0.2:.1f}",
               stroke="#FFFFFF", sw=s * 0.13)
    elif name == "link":
        for sgn in (-1, 1):
            c.path(f"M{x+sgn*h*0.12:.1f},{y-h*0.5:.1f} "
                   f"a{h*0.42:.1f},{h*0.42:.1f} 0 0,{1 if sgn>0 else 0} "
                   f"{sgn*h*0.72:.1f},{h:.1f}", stroke=col, sw=s * 0.16)
        c.line(x - h * 0.3, y, x + h * 0.3, y, stroke=col, sw=s * 0.16, cap="round")
    elif name == "pct":
        c.circle(x - h * 0.42, y - h * 0.42, h * 0.3, stroke=col, sw=s * 0.13)
        c.circle(x + h * 0.42, y + h * 0.42, h * 0.3, stroke=col, sw=s * 0.13)
        c.line(x + h * 0.7, y - h * 0.8, x - h * 0.7, y + h * 0.8, stroke=col,
               sw=s * 0.13, cap="round")
    elif name == "layers":
        for dy in (h * 0.46, 0.0, -h * 0.46):
            c.poly([(x, y + dy - h * 0.34), (x + h, y + dy), (x, y + dy + h * 0.34),
                    (x - h, y + dy)], fill=col, stroke="#FFFFFF", sw=s * 0.07)
    elif name == "grid":
        c.rect(x - h, y - h, s, s, fill="none", stroke=col, sw=s * 0.14, rx=s * 0.16)
        c.line(x - h, y, x + h, y, stroke=col, sw=s * 0.14)
        c.line(x, y - h, x, y + h, stroke=col, sw=s * 0.14)
    elif name == "info":
        c.circle(x, y, h * 0.92, fill=col)
        c.text(x, y + h * 0.5, "i", s * 0.95, bold=True, fill="#FFFFFF", anchor="middle")
    elif name == "download":
        c.path(f"M{x:.1f},{y-h*0.85:.1f} L{x:.1f},{y+h*0.2:.1f} "
               f"M{x-h*0.45:.1f},{y-h*0.25:.1f} L{x:.1f},{y+h*0.2:.1f} "
               f"L{x+h*0.45:.1f},{y-h*0.25:.1f}", stroke=col, sw=s * 0.16)
        c.line(x - h * 0.75, y + h * 0.75, x + h * 0.75, y + h * 0.75, stroke=col,
               sw=s * 0.16, cap="round")
    elif name == "chevron":
        c.path(f"M{x-h:.1f},{y-h*0.35:.1f} L{x:.1f},{y+h*0.4:.1f} "
               f"L{x+h:.1f},{y-h*0.35:.1f}", stroke=col, sw=s * 0.17)


def pill(c, x, y, w, h, label, bg, ic, fs=19):
    c.rect(x, y, w, h, fill=bg, rx=h / 2)
    icon(c, ic, x + h * 0.60, y + h / 2, h * 0.46, "#FFFFFF")
    c.text(x + h * 1.05, y + h / 2 + fs * 0.36, label, fs, bold=True, fill="#FFFFFF")
    CHECKS.append((label, measure(label, fs, True) + h * 1.05 + 12, w))


def centred(c, cx, baseline, text, fs, bold=False, fill=INK, limit=None):
    c.text(cx, baseline, text, fs, bold=bold, fill=fill, anchor="middle")
    if limit:
        CHECKS.append((text, measure(text, fs, bold), limit))


def build():
    CHECKS.clear()
    c = Canvas(W, H, background="#FFFFFF")

    # ===== card 1 ===========================================================
    c.rect(8, 8, 1644, 476, fill="#FFFFFF", stroke=GREEN, sw=2.4, rx=10)
    icon(c, "grid", 48, 56, 26, GREEN_PILL)
    c.text(76, 68, CARD1_TITLE, 32, bold=True, fill=INK)
    CHECKS.append((CARD1_TITLE, 76 + measure(CARD1_TITLE, 32, True), 1200))
    pill(c, 1213, 37, 169, 34, CARD1_PILLS[0][0], GREEN_PILL, "db")
    pill(c, 1386, 37, 231, 34, CARD1_PILLS[1][0], BLUE_PILL, "chart")
    c.line(8, 90, 1652, 90, stroke=RULE, sw=1.6)

    c.text(38, 128, CARD1_SUB, 18, fill=MUTED)
    CHECKS.append(("card1 subtitle", 38 + measure(CARD1_SUB, 18), 1640))

    cols3 = (295.0, 822.0, 1361.0)
    for cx, (ic, val, col, lab) in zip(cols3, TILES):
        icon(c, ic, cx, 178, 34, col)
        centred(c, cx, 240, val, 32, True, col, 480)
        centred(c, cx, 268, lab, 18, False, MUTED, 480)

    c.line(38, 288, 1622, 288, stroke=RULE, sw=1.6)

    for cx, (ic, lab, val, info) in zip(cols3, METRICS):
        wlab = measure(lab, 19)
        extra = 30 if info else 0
        x0 = cx - (wlab + 34 + extra) / 2
        icon(c, ic, x0 + 12, 326, 24, GREEN_PILL if ic == "link" else BLUE_PILL)
        c.text(x0 + 34, 333, lab, 19, fill=INK)
        if info:
            icon(c, "info", x0 + 34 + wlab + 15, 326, 20, "#9AA3AC")
        centred(c, cx, 372, val, 28, True, INK, 480)

    wc = measure("Per-database contribution", 19)
    icon(c, "layers", 836 - wc / 2 - 18, 416, 22, MUTED)
    c.text(836 - wc / 2 + 4, 423, "Per-database contribution", 19, fill=INK)

    chip_y, chip_h, gap, fs = 443, 31, 14, 17
    widths = [measure(t, fs) + 28 for t in CONTRIB]
    x = 836 - (sum(widths) + gap * (len(widths) - 1)) / 2
    for t, w in zip(CONTRIB, widths):
        c.rect(x, chip_y, w, chip_h, fill=CHIP_BG, stroke=CHIP_BD, sw=1.4, rx=6)
        c.text(x + w / 2, chip_y + chip_h / 2 + fs * 0.36, t, fs, fill=INK, anchor="middle")
        x += w + gap

    # ===== card 2 ===========================================================
    c.text(14, 586, CARD2_TITLE, 36, bold=True, fill=INK)
    CHECKS.append((CARD2_TITLE, 14 + measure(CARD2_TITLE, 36, True), 1180))

    c.rect(1194, 531, 191, 44, fill="#FFFFFF", stroke=BLUE_BTN, sw=1.8, rx=7)
    icon(c, "info", 1218, 553, 22, BLUE_BTN)
    c.text(1238, 561, "Database Info", 20, bold=True, fill=BLUE_BTN)
    c.rect(1397, 531, 248, 44, fill=GREEN_BTN, rx=7)
    icon(c, "download", 1422, 553, 22, "#FFFFFF")
    c.text(1446, 561, "Download Data", 20, bold=True, fill="#FFFFFF")
    icon(c, "chevron", 1620, 554, 16, "#FFFFFF")

    c.text(26, 626, CARD2_SUB, 18, fill=MUTED)
    CHECKS.append(("card2 subtitle", 26 + measure(CARD2_SUB, 18), 1645))

    # overview card
    c.rect(17, 652, 1628, 186, fill="#FFFFFF", stroke=RULE, sw=1.6, rx=9)
    c.path("M17,661 a9,9 0 0,1 9,-9 L1636,652 a9,9 0 0,1 9,9 L1645,713 L17,713 Z",
           fill=GREEN_PILL)
    icon(c, "db", 46, 683, 24, "#FFFFFF")
    c.text(68, 692, "BioRemPP Database Overview", 23, bold=True, fill="#FFFFFF")

    for cx, (val, col, sub, lab) in zip((224.0, 630.0, 1034.0, 1433.0), OVERVIEW):
        centred(c, cx, 764, val, 32, True, col, 380)
        if sub is None:
            centred(c, cx, 796, lab, 18, False, MUTED, 380)
        else:
            wsub = measure(sub, 17)
            icon(c, "db", cx - wsub / 2 - 14, 790, 18, MUTED)
            c.text(cx - wsub / 2 + 4, 796, sub, 17, fill=MUTED)
            centred(c, cx, 826, lab, 18, False, MUTED, 380)

    # footer strip
    c.rect(17, 873, 1628, 62, fill="#FFFFFF", stroke=RULE, sw=1.6, rx=9)
    c.text(42, 911, FOOTER, 20, bold=True, fill=INK)
    icon(c, "chevron", 1604, 902, 22, MUTED)

    fit_check(CHECKS, "panel C")
    return c


if __name__ == "__main__":
    path = os.path.normpath(OUT)
    build().save(path)
    print("wrote", path)
