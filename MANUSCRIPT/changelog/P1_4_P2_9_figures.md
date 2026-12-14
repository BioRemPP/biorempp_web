# P2-9 (Introduction merge), P1-4 (conceptual advance) and the figure legends

**File:** `manuscript/R2_marked.docx`, new and rewritten text in red.

## P2-9 — Introduction paragraphs merged (R3-#3)

Reviewer #3: *"The second and third paragraphs in the Introduction are highly redundant. The second paragraph has already introduced the functions of various types of databases and tools, while the third paragraph repeats these definitions just to introduce specific databases and tools."*

The two paragraphs (98 + 133 = 231 words) became one of 171 words. Each category of resource is now defined once, with its named example attached: pathway databases with KEGG [13] and MetaCyc [14], chemical resources with ChEBI [15], specialized repositories with HADEG [16], toxicity prediction with toxCSM [17]. The "no current platform integrates…" statement, previously the opening of the third paragraph, now closes the merged one as the gap statement. Citation order [12]–[17] is unchanged.

## P1-4 — Conceptual advance articulated (R1-#3)

Reviewer #1: *"The manuscript would benefit from a more precise articulation of what non-obvious inference becomes possible only through this specific integration."*

New subsection "Inferences enabled by compound-centric integration", placed after Case Studies and before Conclusions. It opens by conceding that the individual data layers are available from their sources, then names three inferences that the component resources cannot produce separately:

1. **Catabolic coverage separated from residual hazard.** For a given organism or community, the platform tells apart compounds that are regulatory priorities with high predicted toxicity *and* lack any annotated catabolic route, from those where a route exists. Pathway databases answer only half of this, toxicity predictors the other half, and neither is indexed by regulatory relevance.
2. **Actionable knowledge gaps.** Contaminants recurring across regulatory frameworks that have no functional evidence in any integrated resource. These are visible only when the organizing axis is the regulated compound rather than the pathway, and they mark where bioprospecting or curation would pay off.
3. **Consortium assembly from compound-KO complementarity** rather than taxonomic or phenotypic similarity — the inference actually tested in this revision.

A second paragraph ties this to the experiments: consortium members were chosen in a single analytical session instead of reconciling four resources by hand, and the predicted consortia behaved differently from the control in both assays, which is evidence that the ranking is informative at the point of use, before any strain is cultured. The claim is deliberately bounded — no quantified time saving is asserted, since none was measured.

## Figure legends — correction to an earlier note

My earlier changelog said Figure 2 had no legend. That was wrong: **the legend existed, typed into the same paragraph as Figure 1's**, which is why it did not appear as a legend of its own. The paragraph was split at "Figure 2.", so both legends now stand separately. No wording was changed and nothing is marked red, because the text was already in the manuscript.

### Figures repositioned

Each image had been anchored to whatever paragraph the author was in, which was invisible while the figures floated. Once inline, Figure 1 sat beside the "Figure legends" heading and Figure 2 beside Figure 1's legend. Image-to-figure identity was confirmed by extracting and viewing each image, then each was moved into a centred paragraph of its own, directly above its legend. The section now reads: image, legend, alt text — five times over.

### Alt text added

NAR requires alt text under every caption. Figures 1–4 had none; each now carries an `Alt text:` paragraph describing the panels, their chart types and what the encodings mean. Figure 5 already had one.

## Pre-existing issue found, not changed

In Methods (Data Sources and Curation), **reference [29] is cited before [28]**: "…IARC classifications, including Groups 1, 2A, and 2B [29], the Priority Substances List (PSL) [28]…". NAR requires sequential numbering by order of appearance, so this is a compliance defect — but it is present in the submitted R1 and is unrelated to the revision. Fixing it means swapping the two in-text citations and the two entries in the reference list. Worth doing in the final reference pass, together with the "first three authors + et al." rule and Chemical Abstracts journal abbreviations.

Aside from this pair, first-appearance order across the body is strictly sequential, 1 through 84.

## Correction: embedded alt text was missing on Figure 4

The `Alt text:` paragraphs below each caption were in place, but the **alt text attribute of the drawing itself** (`wp:docPr/@descr`, what Word's accessibility checker and any docx-to-text converter read) was not set uniformly. When the figures were re-inserted, Figures 1–3 received `descr="Figure 1|2|3"`, Figure 4 received none, and Figure 5 still carried the file name it was imported with.

A converter therefore rendered the legend block as `[Figure 1] … [Figure 2] … [Figure 3] … [] … [figure5_prospective_validation.png]`, with Figure 4 as an empty marker. The figure itself was never missing — `rId33` → `media/figure4_r2.png` resolved correctly the whole time; only the accessible name was blank.

All five drawings now carry `descr` (and the inner `pic:cNvPr/@descr`) set to `Figure 1` through `Figure 5`. The file name on Figure 5 was replaced for consistency, so the five markers now read alike. No visible text changed and nothing is marked red: this is document metadata, not manuscript content.

State before the change kept in `manuscript/R2_marked.before_alttext.docx`. `R2_clean.docx` regenerated.

## Verification: the Introduction still has the paragraph count it had in R1

A review note recorded the revised Introduction as having six paragraphs "vs R1", implying the merge had grown it. Counted from `R1_BACKUP.docx`, **the submitted R1 Introduction already had six paragraphs**:

| | R1 | R2 |
|---|---|---|
| P1 | Contamination, bioremediation, case for in silico screening (124 w) | unchanged (124 w) |
| P2 | Categories of databases and tools (98 w) | **merged pair**: categories, each with its named example, closing on the gap statement (171 w) |
| P3 | "No current platform integrates…" (133 w) | — |
| P4 | BioRemPP addresses this gap (82 w) | P3, unchanged (82 w) |
| P5 | Ecological diversity metrics and identifiers (65 w) | P4, unchanged (65 w) |
| P6 | Not a standalone database; the contribution (68 w) | P5, unchanged (68 w) |
| — | — | P6, **new**: prospective experimental evaluation (90 w) |

Six paragraphs before, six after; 570 words before, 600 after. R3-#3 named one redundant pair, P2 and P3, and that pair is now a single paragraph — the merge is real and is the only structural change, apart from the new validation paragraph that R1-#1 required. No consolidation to three paragraphs was requested by any reviewer.

**One residual point, inherited from R1 and outside R3-#3 — since resolved.** P4 (ecological diversity metrics and standardized identifiers) sat between two paragraphs that are both about BioRemPP itself — P3 "BioRemPP addresses this gap…" and P5 "BioRemPP was not developed as a standalone…" — interrupting that arc with a generic methodological aside.

## Introduction: the metrics paragraph moved one position down

At the author's request, the ecological-metrics paragraph was moved to sit **after** the positioning paragraph. The order is now:

| | R2 before | R2 now |
|---|---|---|
| P1 | Contamination and the case for in silico screening | same |
| P2 | Resource categories, each with its example, closing on the gap | same |
| P3 | BioRemPP addresses this gap: scope and numbers | same |
| P4 | Ecological diversity metrics and standardized identifiers | **BioRemPP is not a standalone database; the contribution** |
| P5 | BioRemPP is not a standalone database; the contribution | **Ecological diversity metrics and standardized identifiers** |
| P6 | Prospective experimental evaluation | same |

What this buys: P3 and P4 are now contiguous, so the claim about BioRemPP ("addresses this gap … 384 contaminants, 1,541 KOs, eight modules") runs straight into the claim about what the contribution *is not* and *is* — the reader meets the resource and its positioning as one movement, instead of being sent through richness metrics and FAIR identifiers in between. The metrics paragraph then lands immediately before P6, where it reads as the methodological basis of the inferences P6 goes on to test experimentally; "these compound-centric inferences" at the opening of P6 now follows the sentence about interoperability and downstream integration rather than a definition of FAIR.

No word was changed, only the position of one whole paragraph, so nothing is marked red — the same treatment given to the figure-legend split. First-appearance citation order was re-checked over the whole body afterwards: 1 through 84, sequential, with the single pre-existing exception of [29] cited before [28] in Methods. Nothing between P3 and P5 carried a citation, which is why moving the paragraph that holds [18]–[24] does not disturb the sequence.

State before the move kept in `manuscript/R2_marked.before_intro_move.docx`.
