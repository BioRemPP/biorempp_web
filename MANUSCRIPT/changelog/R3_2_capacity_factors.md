# R3-2 — Fatores que governam a capacidade de biorremediação (M18)

**Date:** 2026-12-13
**File edited:** `manuscript/R2_marked.docx` (red font = new text)
**Spec:** `tools/spec_r3_2.json` (via `tools/docx_replace_text.py`)

## Concern addressed

**R3-2** — *"The authors mention that the assessment of bioremediation function is based on gene
presence/absence and KO annotation; however, bioremediation capacity is influenced by a variety of
factors. Is this reasonable?"*

## Where

Results and Discussion, paragraph beginning *"These layers link inferred biodegradation potential to
regulatory frameworks and predicted hazard profiles."* — the same paragraph that carries M14. No new
section and no new subheading: two sentences inserted immediately after the existing clause
*"…limiting interpretation to potential capability rather than demonstrated activity [56]."*

## Text added

> Realised capacity depends on further factors that annotation does not report, among them gene
> expression and its regulation, enzyme kinetics, contaminant bioavailability and speciation,
> physicochemical conditions such as temperature, pH, salinity and electron acceptor availability,
> and interactions between community members. The compound-centric profiles reported here are
> accordingly intended as a first-pass screen that narrows a large candidate space to a set small
> enough to be assayed, rather than as a prediction of performance in situ.

The reviewer's question is "is this reasonable?", so the answer has to do two things: concede the
premise and then state the scope within which the approach still holds. The first sentence concedes;
the second bounds the claim. The paragraph already continues with *"Consequently, transcriptomic,
proteomic, or metabolomic validation may be required…"* and with the prospective-assay evidence
added in M14, so the concession lands on data rather than on a further caveat — which is what
Reviewer #1 objected to in R1-2.

## Verification

- Paragraph diff `R1_BACKUP.docx` vs `R2_marked.docx`: **21 inserted, 0 deleted** (unchanged — this
  edit is inside an existing paragraph, not a new one).
- `zipfile.testzip()` → `None`; `anchors: 0`; `drawings: 5`; `tblpPr: 0`.
- The new text is a red (`FF0000`) run — confirmed by inspecting the run that contains "Realised
  capacity". Total red runs remains 72 because the replacement absorbed an adjacent red run from
  M14; the count is not additive here.
- `make_clean.py` → `manuscript/R2_clean.docx`, 72 marks removed.
