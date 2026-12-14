"""Insert an image as a new inline paragraph before a given paragraph.

Adds the file to word/media, registers an image relationship, and inserts a
centred inline drawing sized to a target width in inches.

Usage:
  uv run --no-project --with lxml tools/docx_add_image.py IN.docx OUT.docx \
      image.png "Anchor paragraph prefix" 6.1
"""
import os
import re
import shutil
import sys
import tempfile
import zipfile

from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
PIC = "http://schemas.openxmlformats.org/drawingml/2006/picture"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
RELS = "http://schemas.openxmlformats.org/package/2006/relationships"
EMU_PER_INCH = 914400


def q(tag):
    return f"{{{W}}}{tag}"


def ptext(p):
    return "".join(t.text or "" for t in p.iter(q("t")))


def png_size(path):
    with open(path, "rb") as fh:
        head = fh.read(33)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("only PNG is supported")
    return int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")


def drawing_xml(rid, cx, cy, name):
    return f"""<w:p xmlns:w="{W}"><w:pPr><w:jc w:val="center"/></w:pPr><w:r><w:drawing
      xmlns:wp="{WP}"><wp:inline distT="0" distB="0" distL="0" distR="0">
      <wp:extent cx="{cx}" cy="{cy}"/><wp:effectExtent l="0" t="0" r="0" b="0"/>
      <wp:docPr id="1005" name="{name}" descr="{name}"/>
      <wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="{A}" noChangeAspect="1"/></wp:cNvGraphicFramePr>
      <a:graphic xmlns:a="{A}"><a:graphicData uri="{PIC}">
        <pic:pic xmlns:pic="{PIC}">
          <pic:nvPicPr><pic:cNvPr id="0" name="{name}"/><pic:cNvPicPr/></pic:nvPicPr>
          <pic:blipFill><a:blip xmlns:r="{R}" r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>
          <pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>
          <a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>
        </pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>"""


def main():
    src, dst, img, anchor_prefix, width_in = sys.argv[1:6]
    width_in = float(width_in)
    px_w, px_h = png_size(img)
    cx = int(width_in * EMU_PER_INCH)
    cy = int(cx * px_h / px_w)
    media_name = "media/" + os.path.basename(img)

    with zipfile.ZipFile(src) as zin:
        rels = etree.fromstring(zin.read("word/_rels/document.xml.rels"))
        used = {int(m.group(1)) for r in rels for m in [re.match(r"rId(\d+)", r.get("Id"))] if m}
        rid = f"rId{max(used) + 1}"
        rel = etree.SubElement(rels, f"{{{RELS}}}Relationship")
        rel.set("Id", rid)
        rel.set("Type", f"{R}/image")
        rel.set("Target", media_name)

        root = etree.fromstring(zin.read("word/document.xml"))
        hits = [p for p in root.iter(q("p")) if ptext(p).strip().startswith(anchor_prefix)]
        if len(hits) != 1:
            raise SystemExit(f"anchor matched {len(hits)} paragraphs")
        anchor = hits[0]
        new_p = etree.fromstring(drawing_xml(rid, cx, cy, os.path.basename(img)))
        anchor.getparent().insert(anchor.getparent().index(anchor), new_p)

        # [Content_Types].xml must declare the png extension or Word rejects the file
        CT = "http://schemas.openxmlformats.org/package/2006/content-types"
        ctypes = etree.fromstring(zin.read("[Content_Types].xml"))
        exts = {d.get("Extension") for d in ctypes.findall(f"{{{CT}}}Default")}
        if "png" not in exts:
            default = etree.Element(f"{{{CT}}}Default")
            default.set("Extension", "png")
            default.set("ContentType", "image/png")
            ctypes.insert(0, default)
        ctypes_xml = etree.tostring(ctypes, xml_declaration=True, encoding="UTF-8", standalone=True)

        doc_xml = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
        rels_xml = etree.tostring(rels, xml_declaration=True, encoding="UTF-8", standalone=True)
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".docx")
        tmp.close()
        with zipfile.ZipFile(tmp.name, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                if item.filename == "word/document.xml":
                    zout.writestr(item, doc_xml)
                elif item.filename == "word/_rels/document.xml.rels":
                    zout.writestr(item, rels_xml)
                elif item.filename == "[Content_Types].xml":
                    zout.writestr(item, ctypes_xml)
                else:
                    zout.writestr(item, zin.read(item))
            zout.write(img, "word/" + media_name)
    shutil.move(tmp.name, dst)
    print(f"inserted {img} as {rid} ({width_in}in x {cy / EMU_PER_INCH:.2f}in) before {anchor_prefix!r}")


if __name__ == "__main__":
    main()
