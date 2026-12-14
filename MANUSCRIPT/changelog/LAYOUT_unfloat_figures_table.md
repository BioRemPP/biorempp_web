# Layout fix — floating figures and table

**Reported:** Table 1 appeared on top of references 82–84, and figures looked displaced/duplicated in the VS Code Office viewer.

## Diagnosis

The content was intact. Comparing `R2_marked.docx` with `R1_BACKUP.docx` showed the same structure: one table, the four original figures, same anchors, same paragraph text. The cause was layout, and it was inherited from the R1 file:

- **All four original figures were floating objects** (`wp:anchor`), not inline. Floating objects keep a position on the page rather than a place in the text, so they stay put while the text moves around them.
- **Table 1 was a floating table** (`tblPr/tblpPr`), which is why reference text wrapped around it.
- **Three of the four figures were wider than the text column** — 7.2 to 7.7 in against a usable width of 6.27 in on A4 with 1 in margins — so they overflowed into the margins.

Adding the new subsection pushed the text down, and the floating objects, which did not move with it, ended up over the reference list. The apparent duplication is the viewer rendering floating objects twice; the file contains five drawings, one per figure.

## Fix applied (`tools/docx_unfloat.py`)

- All four anchored figures converted to inline drawings, in place, so each now sits in the text flow with its legend.
- Every figure scaled proportionally to 6.27 in wide: Figure 1 6.27 × 5.56 in, Figure 2 6.27 × 3.29 in, Figure 3 6.27 × 1.98 in, Figure 4 6.27 × 4.18 in. Figure 5 was already inline at 6.1 in.
- Table 1 is no longer floating, so text no longer wraps around it.

Verified: paragraph text byte-identical before and after (347 paragraphs), zero anchors left, zero `tblpPr` left, package valid.

## Pre-existing problem found, needs the author

**There is no legend for Figure 2.** The body cites Figure 2A–F, and the figure itself is present, but the "Figure legends" section only contains legends for Figures 1, 3, 4 (and now 5). This is in the submitted R1 as well, so it is not something the revision introduced — but NAR requires a descriptive caption plus alt text for every figure, and Reviewer #3 asked for figure clarity, so it should be written for R2. Each figure also still needs an `Alt text:` line; only Figure 5 has one so far.

## OLD_REFERENCES.bib

87 entries against 84 references in the manuscript, and the order does not match the numbering in the text, so it cannot be dropped in as-is. It is useful for the final reference pass: checking DOIs, Chemical Abstracts journal abbreviations, and the "first three authors + et al." rule that several current entries do not follow. The Leite et al. 2026 entry is not in it and would need adding if the file is kept in sync.
