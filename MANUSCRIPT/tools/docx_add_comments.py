"""Attach Word comments to whole paragraphs of a .docx.

Each spec entry anchors one comment over the full text of the paragraph whose
text starts with `anchor`. The comment range covers the paragraph, so the
reviewer-facing note points at the passage without altering it.

Creates word/comments.xml, its relationship and its content-type override when
the document has none; appends to them when it already has comments.

Reads a JSON spec:
[{"anchor": "paragraph prefix", "text": "comment body"}]

Usage:
  uv run --no-project --with lxml tools/docx_add_comments.py IN.docx OUT.docx spec.json \
      [--author "Name" --initials "NN" --date 2026-12-13T00:00:00Z]
"""
import json
import shutil
import sys
import tempfile
import zipfile

from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
CT = "http://schemas.openxmlformats.org/package/2006/content-types"
COMMENTS_REL = (
    "http://schemas.openxmlformats.org/officeDocument/2006/relationships/comments"
)
COMMENTS_CT = (
    "application/vnd.openxmlformats-officedocument."
    "wordprocessingml.comments+xml"
)


def q(tag):
    return f"{{{W}}}{tag}"


def ptext(p):
    return "".join(t.text or "" for t in p.iter(q("t")))


def make_comment(cid, author, initials, date, body):
    c = etree.Element(q("comment"), nsmap={"w": W})
    c.set(q("id"), str(cid))
    c.set(q("author"), author)
    c.set(q("initials"), initials)
    c.set(q("date"), date)
    p = etree.SubElement(c, q("p"))
    r = etree.SubElement(p, q("r"))
    etree.SubElement(r, q("annotationRef"))
    r2 = etree.SubElement(p, q("r"))
    t = etree.SubElement(r2, q("t"))
    t.text = body
    t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    return c


def anchor_paragraph(p, cid):
    """Wrap every run of `p` in a comment range and append the reference."""
    children = list(p)
    first = next(
        (i for i, el in enumerate(children) if el.tag != q("pPr")),
        len(children),
    )
    start = etree.Element(q("commentRangeStart"))
    start.set(q("id"), str(cid))
    p.insert(first, start)

    end = etree.SubElement(p, q("commentRangeEnd"))
    end.set(q("id"), str(cid))
    ref_run = etree.SubElement(p, q("r"))
    ref = etree.SubElement(ref_run, q("commentReference"))
    ref.set(q("id"), str(cid))


def main():
    src, dst, spec_path = sys.argv[1:4]
    args = sys.argv[4:]

    def opt(name, default):
        return args[args.index(name) + 1] if name in args else default

    author = opt("--author", "D. F. L. Silva")
    initials = opt("--initials", "DFLS")
    date = opt("--date", "2026-12-13T00:00:00Z")

    spec = json.loads(open(spec_path, encoding="utf8").read())

    with zipfile.ZipFile(src) as zin:
        names = zin.namelist()
        parts = {n: zin.read(n) for n in names}

    doc = etree.fromstring(parts["word/document.xml"])
    paras = list(doc.iter(q("p")))

    if "word/comments.xml" in parts:
        comments = etree.fromstring(parts["word/comments.xml"])
        next_id = 1 + max(
            (int(c.get(q("id"))) for c in comments.findall(q("comment"))),
            default=-1,
        )
    else:
        comments = etree.Element(q("comments"), nsmap={"w": W})
        next_id = 0

    for item in spec:
        anchor = item["anchor"]
        hits = [p for p in paras if ptext(p).strip().startswith(anchor)]
        if len(hits) != 1:
            raise SystemExit(
                f"anchor matched {len(hits)} paragraphs: {anchor[:60]!r}"
            )
        cid = next_id
        next_id += 1
        anchor_paragraph(hits[0], cid)
        comments.append(
            make_comment(cid, author, initials, date, item["text"])
        )
        print(f"comment {cid} -> {anchor[:50]!r}")

    parts["word/document.xml"] = etree.tostring(
        doc, xml_declaration=True, encoding="UTF-8", standalone=True
    )
    parts["word/comments.xml"] = etree.tostring(
        comments, xml_declaration=True, encoding="UTF-8", standalone=True
    )

    # relationship
    rels = etree.fromstring(parts["word/_rels/document.xml.rels"])
    ns = rels.nsmap[None]
    has = any(
        rel.get("Type") == COMMENTS_REL for rel in rels.findall(f"{{{ns}}}Relationship")
    )
    if not has:
        used = {rel.get("Id") for rel in rels.findall(f"{{{ns}}}Relationship")}
        n = 1
        while f"rId{n}" in used:
            n += 1
        rel = etree.SubElement(rels, f"{{{ns}}}Relationship")
        rel.set("Id", f"rId{n}")
        rel.set("Type", COMMENTS_REL)
        rel.set("Target", "comments.xml")
        parts["word/_rels/document.xml.rels"] = etree.tostring(
            rels, xml_declaration=True, encoding="UTF-8", standalone=True
        )

    # content type override
    types = etree.fromstring(parts["[Content_Types].xml"])
    declared = any(
        o.get("PartName") == "/word/comments.xml"
        for o in types.findall(f"{{{CT}}}Override")
    )
    if not declared:
        o = etree.SubElement(types, f"{{{CT}}}Override")
        o.set("PartName", "/word/comments.xml")
        o.set("ContentType", COMMENTS_CT)
        parts["[Content_Types].xml"] = etree.tostring(
            types, xml_declaration=True, encoding="UTF-8", standalone=True
        )

    tmp = tempfile.NamedTemporaryFile(suffix=".docx", delete=False)
    tmp.close()
    with zipfile.ZipFile(tmp.name, "w", zipfile.ZIP_DEFLATED) as zout:
        order = names + [n for n in parts if n not in names]
        for n in order:
            zout.writestr(n, parts[n])
    shutil.move(tmp.name, dst)
    print(f"wrote {dst}")


if __name__ == "__main__":
    main()
