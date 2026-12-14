"""Split one paragraph in two at a given text marker.

Everything from the marker onwards moves into a new paragraph that keeps the
original's formatting. Used where two figure legends were typed into a single
paragraph. Nothing is recoloured: the text was already there.

Usage:
  uv run --no-project --with lxml tools/docx_split_paragraph.py IN.docx OUT.docx \
      "Anchor paragraph prefix" "Marker text that starts the new paragraph"
"""
import shutil
import sys
import tempfile
import zipfile
from copy import deepcopy

from lxml import etree

sys.path.insert(0, "tools")
from docx_redline import q  # noqa: E402

XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"


def ptext(p):
    return "".join(t.text or "" for t in p.iter(q("t")))


def main():
    src, dst, anchor_prefix, marker = sys.argv[1:5]
    with zipfile.ZipFile(src) as zin:
        root = etree.fromstring(zin.read("word/document.xml"))
        hits = [p for p in root.iter(q("p")) if ptext(p).strip().startswith(anchor_prefix)]
        if len(hits) != 1:
            raise SystemExit(f"anchor matched {len(hits)} paragraphs")
        p = hits[0]

        # locate the run holding the marker
        target = None
        for run in p.findall(q("r")):
            ts = run.findall(q("t"))
            if len(ts) == 1 and ts[0].text and marker in ts[0].text:
                target = (run, ts[0])
                break
        if target is None:
            raise SystemExit(f"marker not found inside a single run: {marker!r}")
        run, t = target
        cut = t.text.index(marker)

        new_p = etree.Element(q("p"), nsmap=p.nsmap)
        ppr = p.find(q("pPr"))
        if ppr is not None:
            new_p.append(deepcopy(ppr))

        if cut > 0:  # keep the text before the marker in the original paragraph
            head_text, t.text = t.text[:cut], t.text[cut:]
            head_run = deepcopy(run)
            head_t = head_run.findall(q("t"))[0]
            head_t.text = head_text
            head_t.set(XML_SPACE, "preserve")
            p.insert(p.index(run), head_run)

        for node in list(p)[p.index(run):]:
            p.remove(node)
            new_p.append(node)
        p.addnext(new_p)
        print(f"split: {ptext(p)[-60:]!r}  ||  {ptext(new_p)[:60]!r}")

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
