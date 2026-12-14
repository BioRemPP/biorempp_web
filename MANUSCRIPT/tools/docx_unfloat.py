"""Stop figures and tables from floating, and fit figures to the text width.

Floating objects (wp:anchor drawings, tables with tblpPr) move with the text
flow and can land on top of unrelated paragraphs. This converts every anchored
drawing to an inline one in place, scales any drawing wider than the usable
text column down to it, and removes floating positioning from tables.

Usage: uv run --no-project --with lxml tools/docx_unfloat.py IN.docx OUT.docx
"""
import shutil
import sys
import tempfile
import zipfile
from copy import deepcopy

from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
EMU_PER_TWIP = 635


def q(tag, ns=W):
    return f"{{{ns}}}{tag}"


def usable_width(root):
    sect = next(root.iter(q("sectPr")))
    pg, mar = sect.find(q("pgSz")), sect.find(q("pgMar"))
    width = int(pg.get(q("w"))) - int(mar.get(q("left"))) - int(mar.get(q("right")))
    return width * EMU_PER_TWIP


def anchor_to_inline(anchor):
    """Build a wp:inline carrying the same picture and size as this wp:anchor."""
    inline = etree.Element(q("inline", WP), nsmap=anchor.nsmap)
    for attr in ("distT", "distB", "distL", "distR"):
        inline.set(attr, "0")
    for tag in ("extent", "effectExtent", "docPr", "cNvGraphicFramePr"):
        found = anchor.find(q(tag, WP))
        if found is not None:
            inline.append(deepcopy(found))
    graphic = anchor.find(q("graphic", A))
    if graphic is None:
        raise SystemExit("anchor without graphic")
    inline.append(deepcopy(graphic))
    return inline


def fit(drawing, max_cx):
    """Scale a drawing down proportionally if it is wider than the column."""
    extent = drawing.find(q("extent", WP))
    if extent is None:
        return False
    cx, cy = int(extent.get("cx")), int(extent.get("cy"))
    if cx <= max_cx:
        return False
    new_cy = int(cy * max_cx / cx)
    extent.set("cx", str(max_cx))
    extent.set("cy", str(new_cy))
    for ext in drawing.iter(q("ext", A)):
        ext.set("cx", str(max_cx))
        ext.set("cy", str(new_cy))
    return True


def main():
    src, dst = sys.argv[1:3]
    with zipfile.ZipFile(src) as zin:
        root = etree.fromstring(zin.read("word/document.xml"))
        max_cx = usable_width(root)
        print(f"usable text width: {max_cx / 914400:.2f} in")

        converted = scaled = 0
        for drawing in root.iter(q("drawing")):
            anchor = drawing.find(q("anchor", WP))
            if anchor is not None:
                inline = anchor_to_inline(anchor)
                drawing.remove(anchor)
                drawing.append(inline)
                converted += 1
            target = drawing.find(q("inline", WP))
            if target is not None and fit(target, max_cx):
                scaled += 1
        print(f"anchored drawings made inline: {converted} | scaled to fit: {scaled}")

        unfloated = 0
        for tbl in root.iter(q("tbl")):
            pr = tbl.find(q("tblPr"))
            if pr is None:
                continue
            for pos in pr.findall(q("tblpPr")):
                pr.remove(pos)
                unfloated += 1
            for overlap in pr.findall(q("tblOverlap")):
                pr.remove(overlap)
        print(f"floating tables made inline: {unfloated}")

        out = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".docx")
        tmp.close()
        with zipfile.ZipFile(tmp.name, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                data = out if item.filename == "word/document.xml" else zin.read(item)
                zout.writestr(item, data)
    shutil.move(tmp.name, dst)


if __name__ == "__main__":
    main()
