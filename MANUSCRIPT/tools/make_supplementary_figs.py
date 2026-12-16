"""Deliverables for Supplementary Figures S1 and S2.

The two UC-8.1 exports carry their type at 7-8 pt in their own coordinate
space, which is 541.8 mm (S1) and 485.0 mm (S2) wide. Forcing them to the
180 mm text width of the main figures would shrink that type to about 2.5 pt,
so they are delivered at their native size: supplementary files are a separate
PDF and are not bound by the page width of the article.
"""
import io, os, re
import resvg_py
from PIL import Image
Image.MAX_IMAGE_PIXELS = None

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "ENTREGAVEIS", "FIGURAS")
for sub in ("SVG", "TIFF"):
    os.makedirs(os.path.join(OUT, sub), exist_ok=True)
DPI = 600

JOBS = [("supplementary/uc81_aliphatic_official_style.svg", "Supplementary_Figure_S1"),
        ("supplementary/uc81_polyaromatic_official_style.svg", "Supplementary_Figure_S2")]

for rel, name in JOBS:
    src = os.path.join(ROOT, rel)
    txt = open(src, encoding="utf-8").read()
    m = re.search(r'<svg[^>]*?width="([\d.]+)pt"\s+height="([\d.]+)pt"', txt)
    w_pt, h_pt = float(m.group(1)), float(m.group(2))
    mm_w, mm_h = w_pt / 72 * 25.4, h_pt / 72 * 25.4
    svg = re.sub(r'(<svg[^>]*?)width="[\d.]+pt"\s+height="[\d.]+pt"',
                 r'\1width="%.2fmm" height="%.2fmm"' % (mm_w, mm_h), txt, count=1)
    open(os.path.join(OUT, "SVG", name + ".svg"), "w", encoding="utf-8").write(svg)
    png = bytes(resvg_py.svg_to_bytes(svg_path=src, dpi=float(DPI)))
    im = Image.open(io.BytesIO(png)).convert("RGB")
    im.save(os.path.join(OUT, "TIFF", name + ".tif"), compression="tiff_lzw", dpi=(DPI, DPI))
    print("%-26s %.1f x %.1f mm   %d x %d px" % (name, mm_w, mm_h, *im.size))
