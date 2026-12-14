"""Insert paragraphs into a .docx without any colour mark, cloning local styles.

The manuscript's marked copy uses red runs; the supplementary information must
not, so this is the plain counterpart of docx_insert.py. Style templates are
named in the spec rather than hard-coded, so the tool works on any document.

Reads a JSON spec:
[
  {"templates": {"heading": "prefix of a paragraph to copy heading style from",
                 "body": "prefix of a paragraph to copy body style from"},
   "anchor": "prefix of the anchor paragraph",
   "where": "after" | "before" | "end",
   "paragraphs": [{"kind": "heading"|"body"|"same", "text": "... _italic_ ..."}]}
]

Usage:
  uv run --no-project --with lxml tools/docx_insert_plain.py IN.docx OUT.docx spec.json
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


def only(paras, prefix, what):
    hits = [p for p in paras if ptext(p).strip().startswith(prefix)]
    if len(hits) != 1:
        raise SystemExit(f"{what} matched {len(hits)} paragraphs: {prefix[:60]!r}")
    return hits[0]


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
        if italic and rpr.find(q("i")) is None:
            rpr.append(etree.Element(q("i")))
        if not italic:
            for tag in ("i", "iCs"):
                for e in rpr.findall(q(tag)):
                    rpr.remove(e)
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
        for block in spec:
            paras = list(root.iter(q("p")))
            tpl = {k: only(paras, v, f"template {k}")
                   for k, v in block["templates"].items()}
            where = block.get("where", "after")
            if where == "end":
                anchor = paras[-1]
                parent = anchor.getparent()
                base = parent.index(anchor) + 1
            else:
                anchor = only(paras, block["anchor"], "anchor")
                parent = anchor.getparent()
                base = parent.index(anchor) + (1 if where == "after" else 0)
            for off, item in enumerate(block["paragraphs"]):
                template = anchor if item["kind"] == "same" else tpl[item["kind"]]
                parent.insert(base + off, build_paragraph(template, item["text"]))
            print(f"inserted {len(block['paragraphs'])} paragraph(s) "
                  f"{where} {ptext(anchor).strip()[:40]!r}")
        out = etree.tostring(root, xml_declaration=True, encoding="UTF-8",
                             standalone=True)
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".docx")
        tmp.close()
        with zipfile.ZipFile(tmp.name, "w") as zout:
            for item in zin.infolist():
                data = out if item.filename == "word/document.xml" else zin.read(item)
                zout.writestr(item, data)
    shutil.move(tmp.name, dst)


if __name__ == "__main__":
    main()
