"""Extract each panel of the composed figure masters as a standalone SVG.

The panels are cropped out of the composed master (not re-rendered from the raw
panel sources) so that every deliverable panel carries the same Arial type, the
same colours and the same final layout as the figure it belongs to.
"""
import io, os, re, sys
from lxml import etree

SVG = "http://www.w3.org/2000/svg"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "ENTREGAVEIS", "FIGURAS", "SVG", "paineis_individuais")
PAD = 3.0          # pt of white space kept around each panel
LABEL_UP = 15.0    # the panel letter sits this far above the panel box

FIGURES = [
    ("Figure_1", "figures/Figure1/build/figure1.svg"),
    ("Figure_2", "figures/figure2/build/figure2.svg"),
    ("Figure_3", "figures/figure3/build/figure3.svg"),
    ("Figure_4", "figures/figure4/build/figure4.svg"),
]


def boxes(tree):
    """(letter, x, y, w, h) per panel, taken from the master's own panel letters.

    Each bold single-letter label in the master is paired with the placement
    box whose top-left corner lies closest below and to the right of it, so the
    lettering of the deliverable always matches the lettering of the figure."""
    root = tree.getroot()
    rects, labels = [], []
    for el in root:
        if not isinstance(el.tag, str):
            continue
        tag = etree.QName(el).localname
        if tag == "text":
            txt = (el.text or "").strip()
            if len(txt) == 1 and txt.isalpha() and txt.isupper():
                labels.append((txt, float(el.get("x")), float(el.get("y"))))
            continue
        if tag not in ("svg", "image"):
            continue
        try:
            rects.append(tuple(float(el.get(k)) for k in ("x", "y", "width", "height")))
        except (TypeError, ValueError):
            continue
    out = []
    for letter, lx, ly in sorted(labels):
        near = min(rects, key=lambda r: (r[0] - lx) ** 2 + (r[1] - ly) ** 2)
        rects.remove(near)
        out.append((letter,) + near)
    return out


def crop(src, name):
    tree = etree.parse(src)
    root = tree.getroot()
    vb = [float(v) for v in root.get("viewBox").split()]
    mm_w = float(re.match(r"([\d.]+)", root.get("width")).group(1))
    scale = mm_w / vb[2]                       # mm per user unit
    written = []
    for letter, x, y, w, h in boxes(tree):
        x0, y0 = x - LABEL_UP - PAD, y - LABEL_UP - PAD
        cw, ch = w + LABEL_UP + 2 * PAD, h + LABEL_UP + 2 * PAD
        wrap = etree.Element("{%s}svg" % SVG, nsmap={None: SVG})
        wrap.set("version", "1.1")
        wrap.set("width", "%.2fmm" % (cw * scale))
        wrap.set("height", "%.2fmm" % (ch * scale))
        wrap.set("viewBox", "%.3f %.3f %.3f %.3f" % (x0, y0, cw, ch))
        bg = etree.SubElement(wrap, "{%s}rect" % SVG)
        bg.set("x", "%.3f" % x0); bg.set("y", "%.3f" % y0)
        bg.set("width", "%.3f" % cw); bg.set("height", "%.3f" % ch)
        bg.set("fill", "#ffffff")
        inner = etree.fromstring(etree.tostring(root))
        inner.set("x", "0"); inner.set("y", "0")
        inner.set("width", "%.3f" % vb[2]); inner.set("height", "%.3f" % vb[3])
        inner.set("viewBox", "%.3f %.3f %.3f %.3f" % tuple(vb))
        wrap.append(inner)
        dst = os.path.join(OUT, "%s%s.svg" % (name, letter))
        etree.ElementTree(wrap).write(dst, xml_declaration=True, encoding="utf-8")
        written.append((dst, cw * scale, ch * scale))
    return written


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, rel in FIGURES:
        for dst, w, h in crop(os.path.join(ROOT, rel), name):
            print("%-28s %6.1f x %5.1f mm" % (os.path.basename(dst), w, h))
