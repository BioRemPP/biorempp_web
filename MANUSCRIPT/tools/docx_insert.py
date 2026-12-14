"""Insert new red-marked paragraphs into a .docx, cloning local paragraph styles.

Reads a JSON spec:
[
  {"anchor": "text that starts the anchor paragraph (matched by prefix, must be unique)",
   "where": "after" | "before",
   "paragraphs": [{"kind": "heading"|"body"|"same", "text": "... _italic_ ..."}]}
]

`kind` picks which existing paragraph is used as the formatting template
(heading = a bold sub-heading, body = an indented justified paragraph), so the
new text inherits the manuscript's fonts, spacing and indentation exactly.
Every inserted run is coloured red (FF0000) per the NAR marked-copy rule;
text wrapped in _underscores_ becomes italic (asterisks are left alone, since
they are used for significance thresholds).

Usage: uv run --no-project --with lxml tools/docx_insert.py IN.docx OUT.docx spec.json
"""
import json
import re
import shutil
import sys
import tempfile
import zipfile
from copy import deepcopy

from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"


def q(tag):
    return f"{{{W}}}{tag}"


def ptext(p):
    return "".join(t.text or "" for t in p.iter(q("t")))


def find_templates(paras):
    """Pick a bold sub-heading and a normal body paragraph as style templates."""
    heading = body = None
    for p in paras:
        t = ptext(p).strip()
        if heading is None and t == "Data Sources and Curation":
            heading = p
        if body is None and t.startswith("The BioRemPP database was developed"):
            body = p
    if heading is None or body is None:
        raise SystemExit("style templates not found")
    return {"heading": heading, "body": body}


def build_paragraph(template, text):
    p = etree.Element(q("p"), nsmap=template.nsmap)
    tpl_ppr = template.find(q("pPr"))
    if tpl_ppr is not None:
        p.append(deepcopy(tpl_ppr))
    tpl_run = template.find(q("r"))
    tpl_rpr = tpl_run.find(q("rPr")) if tpl_run is not None else None
    for chunk in re.split(r"(_[^_]+_)", text):
        if not chunk:
            continue
        italic = chunk.startswith("_") and chunk.endswith("_") and len(chunk) > 2
        if italic:
            chunk = chunk[1:-1]
        r = etree.SubElement(p, q("r"))
        rpr = deepcopy(tpl_rpr) if tpl_rpr is not None else etree.Element(q("rPr"))
        for c in rpr.findall(q("color")):
            rpr.remove(c)
        if italic and rpr.find(q("i")) is None:
            rpr.append(etree.Element(q("i")))
        if not italic:
            for tag in ("i", "iCs"):
                for e in rpr.findall(q(tag)):
                    rpr.remove(e)
        color = etree.Element(q("color"))
        color.set(q("val"), "FF0000")
        rpr.append(color)
        r.append(rpr)
        t = etree.SubElement(r, q("t"))
        t.text = chunk
        t.set(XML_SPACE, "preserve")
    return p


def main():
    src, dst, spec_path = sys.argv[1:4]
    spec = json.loads(open(spec_path, encoding="utf8").read())
    with zipfile.ZipFile(src) as zin:
        root = etree.fromstring(zin.read("word/document.xml"))
        paras = [p for p in root.iter(q("p"))]
        tpl = find_templates(paras)
        for block in spec:
            anchor_text = block["anchor"]
            hits = [p for p in root.iter(q("p")) if ptext(p).strip().startswith(anchor_text)]
            if len(hits) != 1:
                raise SystemExit(f"anchor matched {len(hits)} paragraphs: {anchor_text!r}")
            anchor = hits[0]
            parent = anchor.getparent()
            base = parent.index(anchor) + (1 if block.get("where", "after") == "after" else 0)
            for off, item in enumerate(block["paragraphs"]):
                # kind "same" clones the anchor paragraph's own formatting
                template = anchor if item["kind"] == "same" else tpl[item["kind"]]
                parent.insert(base + off, build_paragraph(template, item["text"]))
            print(f"inserted {len(block['paragraphs'])} paragraph(s) at {anchor_text[:50]!r}")
        out = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".docx")
        tmp.close()
        with zipfile.ZipFile(tmp.name, "w") as zout:
            for item in zin.infolist():
                data = out if item.filename == "word/document.xml" else zin.read(item)
                zout.writestr(item, data)
    shutil.move(tmp.name, dst)


if __name__ == "__main__":
    main()
