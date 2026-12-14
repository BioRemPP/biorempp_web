# R1-2 / R2-1 — Score transparency and Supplementary Note S1

**Date:** 2026-12-13
**File edited:** `manuscript/R2_marked.docx` (red font = new text)
**Source of truth:** `supplementary/supplementary_information.docx` (Supplementary Note S1, Equations S1–S5)

## Concern addressed

- **R1-2** — "the compliance/completeness scores are opaque; the reader cannot tell what the
  numerator and denominator are, and 100% is reported without stating what it is 100% *of*."
  Reviewer #1 explicitly rejected a declarative fix: *"The revision adds textual caveats that these
  scores are 'exploratory' … This is a downgrading of the claims, not a solution to the transparency
  problem."*
- **R2-1** — request for a formal definition of the scoring functions in supplementary material.

## What the supplementary material establishes

Note S1 defines five scores. The decisive point, which the R1 manuscript left implicit, is
that **every denominator is the KO (or compound) universe *observed in the loaded dataset*, not a
canonical KEGG list**:

| Score | Target | Formula |
|---|---|---|
| S1 | chemical class | `CSclass(s,c) = 100 × |K(s,c)| / |U(c)|` |
| S2 | compound | analogous, compound-level |
| S3 | HADEG pathway | analogous |
| S4 | KEGG pathway | analogous; "UC-8.5 does not impose a complete canonical KEGG pathway KO list" |
| S5 | regulatory agency | `CSregulatory(s,a) = 100 × |C(s) ∩ A(a)| / |A(a)|` — list overlap, **not** legal compliance |

Conventions: a sample/target pair with no KOs scores 0%; an empty universe is omitted; an empty
agency list returns 0.

## Changes applied

### 1. Methods — formal definition (new paragraph)

Inserted after the paragraph beginning *"Input data undergoes preprocessing, including
deduplication…"* (`tools/spec_scores2.json`):

> Annotation coverage scores are computed as set ratios over the loaded dataset. For a sample s and
> a target t, which may be a chemical class, a compound, or a HADEG or KEGG pathway, the score is
> the number of distinct KOs associated with both s and t, divided by the number of distinct KOs
> associated with t across all samples of the analysed dataset, expressed as a percentage. The
> denominator is therefore the KO universe observed for that target in the dataset rather than an
> exhaustive canonical pathway list, and a value of 100% indicates that a sample carries every KO
> observed for that target in the analysed data rather than a complete canonical pathway. The
> regulatory score reported in UC-1.5 is a distinct quantity, namely the fraction of the compound
> list of a given agency that is also associated with the sample, which measures list overlap and
> not legal compliance or demonstrated removal. Formal definitions for each use case, the notation,
> the conventions adopted for empty universes, and worked examples are provided in Supplementary
> Note S1 (Equations S1-S5).

### 2. Two passages specified more precisely (`tools/spec_scores.json`)

> **Tom da carta:** nenhum revisor apontou estas duas passagens. Na resposta elas são apresentadas como
> *especificação do que o score mede*, nunca como correção de erro.

**Paragraph 68 (platform description).** The R1 text described UC-1.5 / Figure 1D as KO
"completeness scoring"; the quantity is in fact a compound-list overlap. Replaced with:

> Compliance heatmaps display, for each sample and agency, the fraction of the compound list of that
> agency that is also associated with the sample (Figure 1D; Supplementary Note S1, Equation S5).
> This quantity is an overlap between annotation-derived compound sets and regulatory lists; it does
> not express legal compliance or demonstrated removal of a contaminant.

**Paragraph 90 (Results and Discussion).** The R1 text said the percentage was computed "relative to
reference pathways"; Note S1 defines the denominator as the observed universe. Replaced with:

> … quantify KO annotation coverage as the percentage of the distinct KOs observed for a given
> chemical class, compound or pathway across the analysed dataset that are also present in a given
> sample (Supplementary Note S1, Equations S1-S4). … A value of 100% therefore indicates that a
> sample carries every KO observed for that target in the analysed data, and not that a canonical
> reference pathway is complete.

### 3. Mandatory NAR declaration (`tools/spec_suppl.json`)

A search confirmed the R1 manuscript contained **no** supplementary-data statement. Added a
`Supplementary data` heading and the required sentence after the Data availability section, before
References:

> Supplementary Data are available at NAR Online.

## Verification

- Paragraph diff `R1_BACKUP.docx` vs `R2_marked.docx`: **21 inserted, 0 deleted**; all replaced
  blocks correspond to edits logged in this and earlier changelogs.
- `zipfile.testzip()` → `None`; `anchors: 0`; `drawings: 5`; `tblpPr: 0` (layout fixes intact).
- Red colour marks: **72**; `make_clean.py` removed all 72 → `manuscript/R2_clean.docx`.

## Still open on R1-2

The reviewer asked for the **cardinals to be visible in the output itself** ("X of Y KOs"), not only
in prose. `src/domain/plot_strategies/charts/heatmap_scored_strategy.py` has no `hovertemplate` and
no `customdata`, so the interface still renders the percentage alone. Making the numerator and
denominator visible on hover is a code change that has **not** been made. Until it is, R1-2 is
answered in the text and the supplement but not in the software.
