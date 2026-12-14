# P0-1 — Prospective experimental validation (R1-#1, R1-#3 partial, R3-#1)

**Concerns:** Reviewer #1 comment 1 ("No de novo prediction … designed to test BioRemPP's predictive power has been performed and included in this manuscript") and Reviewer #3 comment 1 (validation "should be based solely on the output results of BioRemPP").

**Source material:** `EXPERIMENTL_EDITORIAL.docx` (author's text, used as instructed), `EXPERIMENTAL_FIGURE.pdf`, `Artigo_JOSE.pdf`.

**File:** `manuscript/R2_marked.docx`. All new text in red (RGB 255,0,0). 20 new paragraphs, no text deleted.

## What was added

| Location | Content |
|---|---|
| Introduction, after the closing paragraph | One paragraph previewing the prospective evaluation at a high level, with headline results (biomass retention under aromatic exposure, biomass increase under aliphatic exposure, 50–65% electron transfer activity). |
| Material and Methods, new final subsection "Prospective Experimental Validation of BioRemPP-Guided Consortia" | Five flowing paragraphs, no labelled sub-headings: design rationale (composition fixed before any measurement); isolates and their independence from the database; culture conditions and growth assays; the DCPIP biodegradation assay and its formula; software, statistics and significance thresholds. |
| Results and Discussion, new subsection "Prospective Validation of BioRemPP-Guided Consortium Design" (after Module 8, before Case Studies) | Three paragraphs: aromatic results (Figure 5A–C), aliphatic results (Figure 5D–F), and interpretation — cross-protection/metabolic stabilisation vs. metabolic synergism, with the scope limits stated. |
| Case Studies, after the MC1 paragraphs | "Rational design of a heavy oil-degrading consortium" — the Leite et al. 2026 study as an additional source of information, 77% of 16° API heavy oil in 15 days, pH buffering, phenol mitigation, cross-feeding. |
| Author list and Author contributions | José Aparecido de Sousa Bernardino Leite and Júlia Firme Freitas added; CRediT roles left as placeholders. |
| Figure legends | Figure 5 caption plus the mandatory `Alt text:` line; the figure itself inserted as a 600 dpi PNG, 6.1 in wide (`figures/figure5_prospective_validation.png`, rasterised from `EXPERIMENTAL_FIGURE.pdf`). |

## Framing of Leite et al. 2026

Cited as reference [81], as a complementary source of information: strain selection there also drew on the BioRemPP analytical rationale, and its detoxification findings inform the interpretation of the cross-protection seen in the aromatic consortium. It is **not** presented as validation of the web server — the validation claim rests on the assays reported in this manuscript, which keeps the response clear of the "category error" Reviewer #1 described.

Full entry: Leite, J.A.S.B., Freitas, J.F., de Araújo, P.V. et al. Functional complementarity in a heavy oil-degrading consortium through cross-feeding, detoxification, pH stability, and transcriptional relief. J. Hazard. Mater., 518:143918, 2026. doi: 10.1016/j.jhazmat.2026.143918.

## Reference renumbering

NAR requires sequential numbers in order of appearance. The new reference is first cited in Results, ahead of the former 81–83, so the group was renumbered (changed numbers in red):

- Leite et al. 2026 → **81** (entry moved to the head of the group)
- Freitas et al. (Ochrobactrum) 81 → **82**
- Freitas et al. (A. baumannii) 82 → **83**
- Silva-Portela et al. 83 → **84**

Six in-text citations updated. Verified: first-appearance order in the body is now 80, 81, 82, 83, 84.

## Isolate provenance

*Biological resources* states that the eight isolates were recovered from petroleum-associated environments, are held in the LBMG/UFRN culture collection, and that their genomes were generated under BioProject **PRJNA765678** plus a second accession still to be identified. The independence statement ("neither the isolates nor their genomic data contributed to the compilation, curation or parameterisation of the BioRemPP database") is written, per Decision 7.

## Placeholders for the author to fill

- `[SECOND BIOPROJECT ACCESSION - TO BE COMPLETED]` — Methods, *Biological resources*.
- `[STATISTICAL TEST - TO BE COMPLETED]`, `[POST HOC TEST - TO BE COMPLETED]`, `[NUMBER OF REPLICATES - TO BE COMPLETED]`, `[SOFTWARE AND VERSION - TO BE COMPLETED]` — Methods, *Statistics* and *Software and websites*.
- `[CONTRIBUTION - TO BE COMPLETED]` for both new authors — Author contributions, written as "José Aparecido de Sousa Bernardino Leite (JASBL): …; Júlia Firme Freitas (JFF): …".

## NAR Methods sub-headings

NAR's Web Server instructions expect reagents, biological resources, statistics, software and websites as sub-headings in Methods. The text is continuous prose, so rather than cutting it into short labelled fragments, four combined sub-headings sit above paragraphs that each stay substantial:

| Sub-heading | Covers | NAR terms satisfied |
|---|---|---|
| *Biological resources* | isolates, collection, BioProjects, independence statement | biological resources |
| *Reagents and culture conditions* | media, hydrocarbon mixtures, DCPIP, growth assay protocol | reagents |
| *Biodegradation assay* | DCPIP reduction, abiotic controls, formula | — |
| *Statistics, software and websites* | BioRemPP version and URL, statistical test, replicates, thresholds | statistics, software, websites |

The opening paragraph (design rationale) sits directly under the subsection title, with no label.

## Note on opening the file in the VS Code viewer

While `R2_marked.docx` was open in the editor's Office viewer, the file on disk was rewritten: the media parts were duplicated (image1–4 plus copies image5–9), the paragraph "Software and websites" was lost, and a stray space was introduced in "All scientific content" in the Acknowledgments. Both were repaired and the subsection was reinserted. **Close the file in the viewer before asking for further edits**, and treat any save prompt from the viewer as something to decline. The duplicated media left the file at ~8 MB; it can be slimmed before submission if ScholarOne objects.

## Open points for author review

- **Author order** was set to Silva, Leite, Freitas, Agnez-Lima. Confirm, and add ORCID identifiers for the two new authors if the submission form requires them.
- **Abstract not yet touched.** R3-#1 objects specifically to the consortium-design claim in the Abstract; adding a validation clause there needs the 200-word limit checked. Pending.
- **Conclusions** still describe validation only in terms of the earlier retrospective studies; a sentence on the prospective assays would reinforce the response. Pending.
- **Reference style:** the new entry uses "first three authors + et al." per NAR. Several existing entries list all authors, which does not follow that rule; worth a sweep at final polish.
- The figure is a 600 dpi raster of a vector PDF. If NAR requests vector or TIFF source, the original PDF can be supplied as the figure source file.

## Draft response

**To R1-#1 and R3-#1:** The revised manuscript reports a prospective experimental validation performed specifically to test the predictive capacity of the consortium design module (Material and Methods, "Prospective Experimental Validation of BioRemPP-Guided Consortia"; Results and Discussion, "Prospective Validation of BioRemPP-Guided Consortium Design"; new Figure 5). Two synthetic consortia were assembled de novo from BioRemPP outputs, together with a non-degrading control consortium selected for the absence of the corresponding catabolic annotations, and consortium composition was fixed before any experimental measurement. None of the isolates, and none of their genomic data, were part of the datasets used to build the resource, in line with the NAR requirement for validation on new data not used in training.
