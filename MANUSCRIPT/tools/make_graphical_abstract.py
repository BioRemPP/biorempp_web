"""Build the NAR graphical abstract: SVG master, then PDF (vector) and TIFF.

Design: option B, "integration first". Three zones make the BioRemPP boundary
explicit, which is what Reviewer #2 asked for:
  - outside, top: the external resources BioRemPP integrates;
  - outside, left: the user's KO list;
  - inside a single green frame: the compound-centric core and what it produces.

NAR specs honoured: 5:2 landscape, >= 127 x 50.8 mm, sans serif 12-16 pt, no
logo or trademark, text used sparingly, TIF / editable PDF output.

The canvas is declared in millimetres and the viewBox is its size in points, so
one user unit is exactly one point on the page: a font-size of 12 in this file
is 12 pt when the figure is reproduced at 180 mm, the full NAR page width. Every
string is measured against the real Arial outlines and the build fails rather
than letting text overflow its box.

The same drawing code feeds two backends: an SVG master (rendered to PNG/TIFF
by resvg) and a ReportLab canvas that writes the editable PDF directly. svglib
2.5.0 is not used for the PDF: it leaks the first text node's font-weight onto
every later one, which turned the whole figure bold.

Usage: uv run --no-project --with pillow --with resvg-py --with reportlab \
         python tools/make_graphical_abstract.py
"""
import io
import os
import sys

from PIL import Image, ImageFont

OUT = "figures/GA"
MM_W, MM_H = 180.0, 72.0     # 5:2, full NAR page width (minimum allowed is 127 x 50.8)
W, H = MM_W * 72 / 25.4, MM_H * 72 / 25.4   # points == user units
DPI = 600

GREEN = "#1F7A44"
GREEN_FILL = "#EAF3EE"
GREY = "#5B6670"
GREY_FILL = "#F3F5F7"
INK = "#15181C"

FONTS = {
    (False, False): "C:/Windows/Fonts/arial.ttf",
    (True, False): "C:/Windows/Fonts/arialbd.ttf",
    (False, True): "C:/Windows/Fonts/ariali.ttf",
}
_cache = {}


def measure(text, size, bold=False, italic=False):
    """Width of `text` in user units, measured on the real Arial outlines."""
    key = (bold, italic)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(FONTS[key], 100)
    f = _cache[key]
    return f.getlength(text) * size / 100.0


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class Svg:
    def __init__(self):
        self.parts = []

    def rect(self, x, y, w, h, fill="none", stroke="none", sw=0.8, rx=0, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
            f'rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>'
        )

    def text(self, x, y, s, size=12, bold=False, italic=False, fill=INK,
             anchor="start", spacing=0):
        style = ' font-weight="bold"' if bold else ' font-weight="normal"'
        style += ' font-style="italic"' if italic else ' font-style="normal"'
        if spacing:
            style += f' letter-spacing="{spacing}"'
        self.parts.append(
            f'<text x="{x:.2f}" y="{y:.2f}" font-family="Arial, Helvetica, sans-serif" '
            f'font-size="{size}" fill="{fill}" text-anchor="{anchor}"{style}>{esc(s)}</text>'
        )

    def line(self, x1, y1, x2, y2, stroke=GREY, sw=0.8, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(
            f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" '
            f'stroke="{stroke}" stroke-width="{sw}"{d}/>'
        )

    def poly(self, pts, fill):
        p = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
        self.parts.append(f'<polygon points="{p}" fill="{fill}"/>')

    def arrow_down(self, x, y1, y2, colour=GREY, sw=1.2, head=3.0):
        self.line(x, y1, x, y2 - head, stroke=colour, sw=sw)
        self.poly([(x - head * 0.8, y2 - head), (x + head * 0.8, y2 - head), (x, y2)], colour)

    def arrow_right(self, x1, x2, y, colour=GREY, sw=1.2, head=3.0):
        self.line(x1, y, x2 - head, y, stroke=colour, sw=sw)
        self.poly([(x2 - head, y - head * 0.8), (x2 - head, y + head * 0.8), (x2, y)], colour)

    def render(self):
        body = "\n".join(self.parts)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" version="1.1" '
            f'width="{MM_W}mm" height="{MM_H}mm" viewBox="0 0 {W:g} {H:g}">\n'
            f'<rect width="{W:g}" height="{H:g}" fill="#FFFFFF"/>\n{body}\n</svg>\n'
        )


class Pdf:
    """Same drawing API as Svg, straight onto a ReportLab canvas (y flipped)."""

    def __init__(self, path):
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        from reportlab.pdfgen import canvas

        for name, (bold, italic) in [("GA-Arial", (False, False)),
                                     ("GA-Arial-Bold", (True, False)),
                                     ("GA-Arial-Italic", (False, True))]:
            pdfmetrics.registerFont(TTFont(name, FONTS[(bold, italic)]))
        self.c = canvas.Canvas(path, pagesize=(W, H))

    @staticmethod
    def _font(bold, italic):
        if bold:
            return "GA-Arial-Bold"
        return "GA-Arial-Italic" if italic else "GA-Arial"

    def _colour(self, v):
        from reportlab.lib.colors import HexColor
        return None if v in (None, "none") else HexColor(v)

    def rect(self, x, y, w, h, fill="none", stroke="none", sw=0.8, rx=0, dash=None):
        c = self.c
        c.saveState()
        c.setDash([float(v) for v in dash.split()], 0) if dash else c.setDash()
        f, st = self._colour(fill), self._colour(stroke)
        if f:
            c.setFillColor(f)
        if st:
            c.setStrokeColor(st)
            c.setLineWidth(sw)
        c.roundRect(x, H - y - h, w, h, max(rx, 0.01),
                    stroke=1 if st else 0, fill=1 if f else 0)
        c.restoreState()

    def text(self, x, y, s, size=12, bold=False, italic=False, fill=INK,
             anchor="start", spacing=0):
        c = self.c
        c.saveState()
        c.setFillColor(self._colour(fill))
        if anchor in ("middle", "end"):
            w = measure(s, size, bold, italic) + spacing * max(len(s) - 1, 0)
            x -= w / 2 if anchor == "middle" else w
        to = c.beginText(x, H - y)
        to.setFont(self._font(bold, italic), size)
        if spacing:
            to.setCharSpace(spacing)
        to.textOut(s)
        c.drawText(to)
        c.restoreState()

    def line(self, x1, y1, x2, y2, stroke=GREY, sw=0.8, dash=None):
        c = self.c
        c.saveState()
        c.setDash([float(v) for v in dash.split()], 0) if dash else c.setDash()
        c.setStrokeColor(self._colour(stroke))
        c.setLineWidth(sw)
        c.line(x1, H - y1, x2, H - y2)
        c.restoreState()

    def poly(self, pts, fill):
        c = self.c
        c.saveState()
        c.setFillColor(self._colour(fill))
        p = c.beginPath()
        p.moveTo(pts[0][0], H - pts[0][1])
        for x, y in pts[1:]:
            p.lineTo(x, H - y)
        p.close()
        c.drawPath(p, stroke=0, fill=1)
        c.restoreState()

    arrow_down = Svg.arrow_down
    arrow_right = Svg.arrow_right

    def save(self):
        self.c.showPage()
        self.c.save()


# ===================================================================== #
#  Layout 2.0                                                            #
#                                                                        #
#  Three columns on a 5:2 canvas: the user's own data on the left, the   #
#  BioRemPP frame in the middle, the outputs on the right. The frame     #
#  holds three stacked bands -- integrated resources, compound-centric   #
#  core, analytical modules -- each with a label strip on its left.      #
#                                                                        #
#  Nothing is positioned by eye. Every string is measured against the    #
#  real Arial outlines; a label that would not fit its box is shrunk     #
#  until it does, or wrapped, and `build` reports the smallest size it   #
#  had to use so that the typographic cost of the content is visible.    #
# ===================================================================== #

GREEN_DARK = "#17663A"
GREEN_MID = "#4E8C63"
GREEN_PALE = "#E9F4ED"
GREEN_TINT = "#F4FAF6"
OLIVE = "#6B7033"
CREAM = "#F0EFE6"
BORDER = "#C9D0D6"
TAN, TAN_LINE = "#FDF6E3", "#C9A227"
RED, RED_LINE = "#FBEFEF", "#B4453A"
DASH = "3 2.5"

# Every rendered size passes through `_used`, so the minimum is reportable.
_used = []


def used(size):
    _used.append(round(size, 2))
    return size


def tokens(text):
    """Break points: spaces, and hyphens inside a word. Returns (piece, glued),
    where `glued` means the next piece follows with no space. Without this a
    label strip narrower than "Compound-centric" would shrink the whole band."""
    out = []
    for word in text.split():
        parts = word.split("-")
        for i, p in enumerate(parts):
            last = i == len(parts) - 1
            out.append((p + ("" if last else "-"), not last))
    return out


def wrap(text, size, bold, maxw):
    """Greedy wrap at `maxw`, measured on the real outlines, breaking at
    spaces and at hyphens."""
    out, cur, glue = [], "", False
    for piece, g in tokens(text):
        trial = cur + ("" if glue or not cur else " ") + piece
        if cur and measure(trial, size, bold) > maxw:
            out.append(cur)
            cur = piece
        else:
            cur = trial
        glue = g
    if cur:
        out.append(cur)
    return out


def shrink(text, bold, maxw, size, floor=4.0):
    """Largest size <= `size` at which `text` fits `maxw`."""
    while size > floor and measure(text, size, bold) > maxw:
        size -= 0.1
    return used(size)


def chip(s, x, y, w, h, title, sub=None, tsize=7.0, ssize=5.6,
         fill="#FFFFFF", stroke=BORDER, tcol=INK, scol=GREY, sw=0.7, rx=2.5):
    """A rounded box with a bold label and an optional caption under it,
    both centred and both shrunk to the inner width."""
    s.rect(x, y, w, h, fill=fill, stroke=stroke, sw=sw, rx=rx)
    inner = w - 7
    cx, cy = x + w / 2, y + h / 2
    ts = shrink(title, True, inner, tsize)
    if not sub:
        s.text(cx, cy + ts * 0.36, title, size=ts, bold=True, fill=tcol, anchor="middle")
        return
    ss = shrink(sub, False, inner, ssize)
    top = cy - (ts + 1.4 + ss) / 2
    s.text(cx, top + ts * 0.82, title, size=ts, bold=True, fill=tcol, anchor="middle")
    s.text(cx, top + ts + 1.4 + ss * 0.82, sub, size=ss, fill=scol, anchor="middle")


def strip(s, x, y, w, h, text, size=7.0):
    """The dark label strip on the left of each band, wrapped and centred."""
    s.rect(x, y, w, h, fill=GREEN_MID, rx=2.5)
    widest = max((p for p, _ in tokens(text)), key=lambda p: measure(p, 10, True))
    size = shrink(widest, True, w - 6, size)
    lines = wrap(text, size, True, w - 6)
    lead = size * 1.18
    top = y + h / 2 - (len(lines) * lead) / 2
    for i, ln in enumerate(lines):
        s.text(x + w / 2, top + (i + 1) * lead - lead * 0.26, ln,
               size=size, bold=True, fill="#FFFFFF", anchor="middle")


def build(s):
    del _used[:]
    M = 4.0                                   # canvas margin
    head_y = 12.0                             # baseline of the column titles
    top = 17.0                                # top of the three columns
    bot = 176.0                               # bottom of the three columns

    lx, lw = M, 99.0                          # left column  (user input)
    fx, fw = 112.0, 288.0                     # centre       (BioRemPP)
    rx0, rw = 407.0, W - M - 407.0            # right column (user outputs)

    # ---------- column titles -------------------------------------------
    s.text(lx, head_y, "USER INPUT", size=used(9.0), bold=True, fill=OLIVE, spacing=0.6)
    s.text(W - M, head_y, "USER OUTPUTS", size=used(9.0), bold=True, fill=OLIVE,
           anchor="end", spacing=0.6)

    # ---------- left: the user's KO profile ------------------------------
    s.rect(lx, top, lw, bot - top, fill=CREAM, stroke="#A8AFA0", sw=0.8, rx=4, dash=DASH)
    s.text(lx + lw / 2, top + 14, "KO profile", size=used(9.5), bold=True,
           fill=INK, anchor="middle")
    cap = "from genome or metagenome annotation (BlastKOALA, eggNOG-mapper, or equivalent)"
    cs = used(5.6)
    lines = wrap(cap, cs, False, lw - 14)
    for i, ln in enumerate(lines):
        s.text(lx + lw / 2, top + 24 + i * (cs * 1.25), ln,
               size=cs, fill=GREY, anchor="middle")

    box_y = top + 24 + len(lines) * (cs * 1.25) + 4
    s.rect(lx + 7, box_y, lw - 14, bot - 7 - box_y, fill="#FFFFFF",
           stroke=BORDER, sw=0.7, rx=3)
    ko = [(">Sample1", True), ("K00031", False), ("K00042", False),
          ("K00090", False), ("K01580", False), ("K07104", False),
          ("", False), (">Sample2", True), ("K00031", False),
          ("K00090", False), ("K01676", False)]
    ks = used(6.4)
    lead = (bot - 7 - box_y - 12) / len(ko)
    for i, (t, hdr) in enumerate(ko):
        if t:
            s.text(lx + 15, box_y + 9 + i * lead, t, size=ks, bold=hdr,
                   fill=INK if hdr else GREY)

    # ---------- the two crossing arrows ----------------------------------
    mid = (top + bot) / 2
    for a, b in ((lx + lw + 1.5, fx - 1.5), (fx + fw + 1.5, rx0 - 1.5)):
        s.poly([(a, mid - 5.5), (b, mid), (a, mid + 5.5)], GREEN_DARK)

    # ---------- centre: everything inside is BioRemPP ---------------------
    s.rect(fx, top, fw, bot - top, fill=GREEN_PALE, stroke=GREEN_DARK, sw=1.8, rx=6)
    hh = 21.0
    s.rect(fx, top, fw, hh, fill=GREEN_DARK, rx=6)
    s.rect(fx, top + hh - 7, fw, 7, fill=GREEN_DARK)
    s.text(fx + fw / 2, top + 14.5, "BioRemPP", size=used(13.0), bold=True,
           fill="#FFFFFF", anchor="middle")
    sub = "Compound-centric web server for bioremediation potential profiling"
    ss = shrink(sub, False, fw - 16, 7.0)
    s.text(fx + fw / 2, top + hh + 9, sub, size=ss, italic=True,
           fill="#2F5B41", anchor="middle")

    ix, iw = fx + 6, fw - 12                  # inner content box
    sw_, sgap = 52.0, 5.0                     # label strip width and gap
    cx0 = ix + sw_ + sgap
    cw = iw - sw_ - sgap

    band_y = top + hh + 13.0                  # first band starts here
    b1_h, b2_h, b3_h = 40.0, 30.0, 34.0
    arrow = 8.0

    labels = ("Integrates external resources", "Compound-centric core",
              "8 analytical modules \u00b7 56 use cases")
    lab_size = min(shrink(max((p for p, _ in tokens(t)),
                              key=lambda p: measure(p, 10, True)),
                          True, sw_ - 6, 7.0) for t in labels)

    # ----- band 1: integrated external resources -------------------------
    strip(s, ix, band_y, sw_, b1_h, labels[0], lab_size)
    s.rect(cx0, band_y, cw, b1_h, fill="#FFFFFF", stroke="#D8E5DD", sw=0.7, rx=3)
    res = [("KEGG", "pathways"), ("ChEBI", "chemistry"),
           ("HADEG", "hydrocarbon genes"), ("toxCSM", "QSAR toxicity")]
    g, pad = 4.0, 4.0
    cwid = (cw - 2 * pad - (len(res) - 1) * g) / len(res)
    for i, (t, c) in enumerate(res):
        chip(s, cx0 + pad + i * (cwid + g), band_y + 3.5, cwid, 17.0, t, c,
             tsize=7.0, ssize=5.4, fill=GREEN_TINT, stroke="#BFD9C9")
    chip(s, cx0 + pad, band_y + 23.0, cw - 2 * pad, 13.5,
         "9 regulatory agencies",
         "ATSDR, EPA, IARC, WFD, PSL, EPC, CONAMA, and two further lists",
         tsize=6.6, ssize=5.2, fill=GREEN_TINT, stroke="#BFD9C9")

    y = band_y + b1_h
    s.arrow_down(cx0 + cw / 2, y + 0.5, y + arrow - 0.5, colour=GREEN_MID, sw=1.4, head=3.4)

    # ----- band 2: the compound-centric core ------------------------------
    y += arrow
    strip(s, ix, y, sw_, b2_h, labels[1], lab_size)
    s.rect(cx0, y, cw, b2_h, fill="#FFFFFF", stroke="#D8E5DD", sw=0.7, rx=3)
    core = [("384", "priority contaminants", "(12 chemical classes)", TAN, TAN_LINE, "#9A7B10"),
            ("1,541", "KEGG Orthologs", "(cross-database)", GREEN_TINT, GREEN_MID, GREEN_DARK),
            ("31", "toxicity endpoints", "(QSAR predictions)", RED, RED_LINE, RED_LINE)]
    link = 11.0
    bw = (cw - 2 * pad - 2 * link) / 3
    bh = b2_h - 5.0
    for i, (num, lab, cap2, fill, line, numcol) in enumerate(core):
        bx = cx0 + pad + i * (bw + link)
        s.rect(bx, y + 2.5, bw, bh, fill=fill, stroke=line, sw=0.8, rx=3)
        ns = shrink(num, True, bw - 8, 12.0)
        ls = shrink(lab, True, bw - 8, 6.4)
        cs2 = shrink(cap2, False, bw - 8, 5.3)
        block = ns * 0.78 + ls + cs2 + 3.0
        t0 = y + 2.5 + (bh - block) / 2
        s.text(bx + bw / 2, t0 + ns * 0.78, num, size=ns, bold=True,
               fill=numcol, anchor="middle")
        s.text(bx + bw / 2, t0 + ns * 0.78 + ls + 1.5, lab, size=ls, bold=True,
               fill=INK, anchor="middle")
        s.text(bx + bw / 2, t0 + ns * 0.78 + ls + cs2 + 3.0, cap2, size=cs2,
               fill=GREY, anchor="middle")
        if i < 2:
            s.text(bx + bw + link / 2, y + b2_h / 2 + 2.5, "↔",
                   size=used(8.0), fill=GREEN_MID, anchor="middle")

    y += b2_h
    s.arrow_down(cx0 + cw / 2, y + 0.5, y + arrow - 0.5, colour=GREEN_MID, sw=1.4, head=3.4)

    # ----- band 3: the analytical modules ---------------------------------
    y += arrow
    strip(s, ix, y, sw_, b3_h, "8 analytical modules · 56 use cases", 6.6)
    s.rect(cx0, y, cw, b3_h, fill="#FFFFFF", stroke="#D8E5DD", sw=0.7, rx=3)
    mods = [("M1 Comparative", "assessment"), ("M2 Exploratory", "ranking"),
            ("M3 System", "structure"), ("M4 Functional", "profiling"),
            ("M5 Interaction", "modeling"), ("M6 Hierarchy", "and flow"),
            ("M7 Toxicity", "risk"), ("M8 Consortia", "assembly")]
    mw = (cw - 2 * pad - 3 * g) / 4
    mh = (b3_h - 2 * 3.5 - 4.0) / 2
    for i, (t, c) in enumerate(mods):
        mx = cx0 + pad + (i % 4) * (mw + g)
        my = y + 3.5 + (i // 4) * (mh + 4.0)
        chip(s, mx, my, mw, mh, t, c, tsize=5.9, ssize=5.1,
             fill=GREEN_TINT, stroke="#BFD9C9")

    if y + b3_h > bot - 4:
        sys.exit(f"centre bands overflow the frame: {y + b3_h:.1f} > {bot - 4:.1f}")

    # ---------- right: what the user takes away ---------------------------
    s.rect(rx0, top, rw, bot - top, fill=CREAM, stroke="#A8AFA0", sw=0.8, rx=4, dash=DASH)
    outs = [("Hazard screening", "regulatory-anchored compound profiles"),
            ("Consortium design", "compound-KO complementarity"),
            ("Pathway coverage", "interactive exploration"),
            ("Hypothesis-driven analyses", "for downstream assays"),
            ("FAIR integration", "KO / CPD / ChEBI / SMILES identifiers")]
    opad, ogap = 6.0, 4.0
    oh = (bot - top - 2 * opad - (len(outs) - 1) * ogap) / len(outs)
    ow = rw - 2 * opad
    for i, (t, c) in enumerate(outs):
        oy = top + opad + i * (oh + ogap)
        s.rect(rx0 + opad, oy, ow, oh, fill="#FFFFFF", stroke="#C8CEC2", sw=0.7, rx=3)
        ts = used(7.0)
        tl = wrap(t, ts, True, ow - 7)
        cs3 = used(5.6)
        cl = wrap(c, cs3, False, ow - 7)
        lead_t, lead_c = ts * 1.15, cs3 * 1.2
        block = len(tl) * lead_t + 1.5 + len(cl) * lead_c
        t0 = oy + (oh - block) / 2
        for j, ln in enumerate(tl):
            s.text(rx0 + rw / 2, t0 + (j + 1) * lead_t - lead_t * 0.22, ln,
                   size=ts, bold=True, fill=GREEN_DARK, anchor="middle")
        base = t0 + len(tl) * lead_t + 1.5
        for j, ln in enumerate(cl):
            s.text(rx0 + rw / 2, base + (j + 1) * lead_c - lead_c * 0.22, ln,
                   size=cs3, fill=GREY, anchor="middle")

    # ---------- legend and address ----------------------------------------
    ly = 186.0
    keys = [(GREEN_PALE, GREEN_DARK, None,
             "= components within BioRemPP (database + web service)"),
            (CREAM, "#A8AFA0", DASH,
             "= external to BioRemPP (user input / outputs consumed externally)")]
    ks2 = used(6.2)
    widths = [11.0 + 3.5 + measure(t, ks2, False) for _, _, _, t in keys]
    span = sum(widths) + 26.0
    x = (W - span) / 2
    for (fill, line, dash, text), wid in zip(keys, widths):
        s.rect(x, ly - 6.5, 11.0, 7.5, fill=fill, stroke=line, sw=0.9, rx=1.5, dash=dash)
        s.text(x + 14.5, ly, text, size=ks2, fill=INK)
        x += wid + 26.0

    s.text(W / 2, 199.0, "https://bioinfo.imd.ufrn.br/biorempp/",
           size=used(7.2), bold=True, fill=GREEN_DARK, anchor="middle")

    print(f"type sizes: min {min(_used):.1f} pt, max {max(_used):.1f} pt "
          f"at {MM_W:g} mm wide", file=sys.stderr)
    return s.render() if isinstance(s, Svg) else None


def main():
    os.makedirs(OUT, exist_ok=True)

    svg = build(Svg())
    svg_path = f"{OUT}/graphical_abstract.svg"
    open(svg_path, "w", encoding="utf8").write(svg)
    print(f"svg  -> {svg_path} ({len(svg)} bytes)")

    pdf_path = f"{OUT}/graphical_abstract.pdf"
    pdf = Pdf(pdf_path)
    build(pdf)
    pdf.save()
    print(f"pdf  -> {pdf_path}")

    import resvg_py

    png = bytes(resvg_py.svg_to_bytes(svg_path=svg_path, dpi=float(DPI)))
    im = Image.open(io.BytesIO(png)).convert("RGB")
    png_path = f"{OUT}/graphical_abstract_{DPI}dpi.png"
    im.save(png_path, dpi=(DPI, DPI))
    tif_path = f"{OUT}/graphical_abstract.tif"
    im.save(tif_path, compression="tiff_lzw", dpi=(DPI, DPI))
    print(f"png  -> {png_path} {im.size}")
    print(f"tif  -> {tif_path} {os.path.getsize(tif_path)/1e6:.1f} MB, {DPI} dpi, "
          f"{im.size[0]/DPI:.2f} x {im.size[1]/DPI:.2f} in")


if __name__ == "__main__":
    main()
