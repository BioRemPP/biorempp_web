"""Move each figure into a centred paragraph of its own, just before its legend.

In the R1 file the images were anchored to whichever paragraph the author
happened to be in, which only worked while they floated. Once inline, Figure 1
sat next to the "Figure legends" heading and Figure 2 next to Figure 1's
legend. This maps each image relationship id to the legend it belongs to and
rehouses it.

Usage: uv run --no-project --with lxml tools/docx_place_figures.py IN.docx OUT.docx
"""
import shutil
import sys
import tempfile
import zipfile

from lxml import etree

sys.path.insert(0, "tools")
from docx_redline import q  # noqa: E402

R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"

PLACEMENT = {
    "rId24": "Figure 1.",
    "rId25": "Figure 2.",
    "rId26": "Figure 3.",
    "rId27": "Figure 4.",
}


def ptext(p):
    return "".join(t.text or "" for t in p.iter(q("t")))


def main():
    src, dst = sys.argv[1:3]
    with zipfile.ZipFile(src) as zin:
        root = etree.fromstring(zin.read("word/document.xml"))

        legends = {}
        for p in root.iter(q("p")):
            text = ptext(p).strip()
            for prefix in PLACEMENT.values():
                if text.startswith(prefix):
                    legends[prefix] = p

        for rid, prefix in PLACEMENT.items():
            legend = legends.get(prefix)
            if legend is None:
                raise SystemExit(f"legend not found: {prefix}")
            run = None
            for candidate in root.iter(q("r")):
                embeds = [b.get(f"{{{R}}}embed") for b in candidate.iter(f"{{{A}}}blip")]
                if rid in embeds:
                    run = candidate
                    break
            if run is None:
                raise SystemExit(f"drawing not found for {rid}")

            holder = run.getparent()
            holder.remove(run)
            new_p = etree.Element(q("p"), nsmap=legend.nsmap)
            ppr = etree.SubElement(new_p, q("pPr"))
            jc = etree.SubElement(ppr, q("jc"))
            jc.set(q("val"), "center")
            new_p.append(run)
            legend.addprevious(new_p)
            print(f"{rid} placed before {prefix} (was in: {ptext(holder)[:40]!r})")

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
