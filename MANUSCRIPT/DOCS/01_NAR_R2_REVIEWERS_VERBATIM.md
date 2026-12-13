# 01 — NAR R2 Reviewers Comments (Verbatim + Análise)

**Fonte:** Decision Letter NAR-00839-Web-S-2026.R1 recebida em 31-Jul-2026
**Status geral:** Major revision — 11 concerns totais distribuídos em 3 reviewers

---

## 📬 Carta do Editor (verbatim)

> *"Dear Dr Agnez-Lima,*
>
> *Thank you for giving us the opportunity to consider your manuscript.*
>
> *The referees have raised substantial criticisms, which are detailed below. We will consider publishing your manuscript only if you can accommodate their suggestions in a revised version or explain satisfactorily why their comments are invalid."*
>
> *You MUST upload a graphical abstract with your revised manuscript.*
>
> *The due date for your revised manuscript is 27-Jan-2027."*
>
> *— Dr Dominik Seelow, Executive Editor*

---

## 🔴 Reviewer #1 (Round 2) — crítico e potencial bloqueador

### Posicionamento geral
> *"I find that the most critical concerns I raised have not been substantively addressed. The revisions remain largely cosmetic and declarative, while the fundamental gaps in validation and result transparency persist. I therefore maintain my recommendation to reject the manuscript."*

### Concern R1-#1: Validação experimental prospectiva ausente (Major comments 4 e 5)

**Verbatim:**
> *"This was the single most critical requirement in my initial review, particularly for the minimal microbial consortium design module, which the authors themselves position as a major innovation. The response confirms that all case studies presented are retrospective demonstrations using previously characterized strains and consortia. **No de novo prediction, environmental screening, or laboratory validation specifically designed to test BioRemPP's predictive power has been performed and included in this manuscript.**"*

**Sobre a citação a Leite et al. 2026:**
> *"The authors attempt to compensate for this gap by citing a separate, unpublished manuscript (Leite et al., 2026, submitted). **This is not acceptable as validation evidence for the current submission.** A manuscript under review elsewhere has not undergone peer review for this context, cannot be examined by me, and does not constitute part of the scientific record supporting the present claims. Moreover, the authors' description suggests that this other work uses BioRemPP as an auxiliary layer within a broader experimental pipeline; **it is not a controlled, prospective validation experiment designed to test the predictive accuracy of this web server. This is a category error: integrating a tool into a study is not equivalent to validating the tool itself.** The requirement for validation specific to BioRemPP remains entirely unmet."*

**Sobre uso interno em 60+ isolados:**
> *"The authors also describe extensive internal use of the analytical rationale on more than 60 isolates. While this may demonstrate utility within their own laboratory, it is not a substitute for a rigorous, transparently reported validation experiment in the manuscript. For a resource article targeting a high-impact journal, the absence of such validation is a decisive weakness."*

**Análise:**
- 🔴 Status: BLOQUEADOR DE ACEITAÇÃO
- 🎯 Solução disponível: Dados Douglas_1/2 atendem exatamente esta exigência
- ✅ Ativo: NAR Web Server guidelines explicitamente requerem *"validation on new data not used in training"*

---

### Concern R1-#2: Opacidade dos pathway-level completeness metrics

**Verbatim:**
> *"Beyond the validation deficit, the revision does not address a core usability problem that severely limits the platform's value. **The manuscript and interface still do not enable a user to evaluate what proportion of a given biodegradation pathway is actually covered by the input KEGG Orthologs.** The bioremediation potential scoring and compliance scores introduced in Fig. 1D are described as exploratory metrics based on 'completeness and coverage,' yet **the outputs themselves do not visually or numerically convey pathway completeness. A user is left with a final score that remains a black box**: they cannot judge whether a high score reflects near-complete pathway coverage or merely a partial match that happens to satisfy the scoring threshold."*

**Sobre caveats adicionados:**
> *"The revision adds textual caveats that these scores are 'exploratory' and do not represent experimental evidence. **This is a downgrading of the claims, not a solution to the transparency problem.** It informs the reader that the output should be doubted, but it does not empower the reader to independently assess the basis for that doubt. For a decision-support platform, this lack of interpretability is a severe limitation that should be addressed at the level of data presentation, not merely in disclaimers."*

**Análise:**
- 🔴 Status: BLOQUEADOR DE ACEITAÇÃO
- 🎯 Solução necessária: Nova visualização numérica/visual de pathway coverage + explicação explícita do numerador/denominador do compliance score

---

### Concern R1-#3: Conceptual advance difícil de discernir

**Verbatim:**
> *"The revised framing presents the compound-centric organization as the primary conceptual advance, while regulatory frameworks and analytical modules are described as supporting layers. **Even after this re-organization, the contribution remains incremental.** Aggregating existing databases around a compound list is a practical integration step, but it does not clearly distinguish BioRemPP from other multi-resource platforms. The rephrasing does not introduce a new analytical capability or novel biological insight; it restructures the description of already presented elements. **The manuscript would benefit from a more precise articulation of what non-obvious inference becomes possible only through this specific integration.**"*

**Análise:**
- 🟠 Status: CRÍTICO
- 🎯 Solução: Articular 2-3 inferências não-óbvias que SÓ são possíveis via BioRemPP

---

### Concern R1-#4: Limitation statements não compensam gaps estruturais

**Verbatim:**
> *"The addition of limitations sections in the web interface and documentation is a positive step, but **it cannot remediate the absence of validation or the opacity of pathway coverage metrics.** Declaring that results should be interpreted as hypothesis-generating and not as definitive confirmation is appropriate, but the platform is still presented as a tool for guiding bioremediation decisions. **If its outputs require extensive independent verification to be actionable, the practical value proposition is substantially weakened.** This tension is not resolved by adding caveats."*

**Fecho:**
> *"In summary, the revised manuscript does not meet the fundamental requirements that I outlined in the first round. The core module remains unvalidated by prospective experiments within this work, and key outputs lack the transparency needed for informed interpretation. **I see no path to acceptance without entirely new experimental data and a redesign of how pathway-level evidence is communicated.**"*

**Análise:**
- 🟡 Status: IMPORTANTE
- 🎯 Solução: Reframing editorial once R1-#1 e R1-#2 estejam resolvidos

---

## 🟠 Reviewer #2 — colaborativo, 2 concerns

### Posicionamento geral
> *"The authors have revised the manuscript in accordance with the reviewers' comments, and the readability has improved."*

### Concern R2-#1: Compliance score opaco

**Verbatim:**
> *"The explanation of how the compliance score is calculated remains difficult to understand. It would be helpful to **add information on the numerator and denominator used in the completeness calculation** so that readers can better understand the meaning of the score."*

**Análise:**
- 🟠 Status: CRÍTICO
- 🎯 Solução: Fórmula explícita com numerador/denominador no main text e no web interface

### Concern R2-#2: Graphical abstract não comunica vantagens do BioRemPP

**Verbatim:**
> *"The new graphical abstract is simple and easy to understand, but **I do not think it clearly conveys the advantages of BioRemPP.** In my view, one of the strengths of BioRemPP is its integration of existing resources for bioremediation prediction. Therefore, **it should be clarified whether the second module from the left is included in BioRemPP. Similarly, is the rightmost module also part of BioRemPP?**"*

**Análise:**
- 🟠 Status: CRÍTICO
- 🎯 Solução: Redesenhar graphical abstract marcando visualmente "Within BioRemPP" vs "External"

---

## 🟡 Reviewer #3 — colaborativo, 5 concerns

### Posicionamento geral
> *"This manuscript introduces a web server platform called BioRemPP, which innovatively adopts a compound-centric architecture and integrates 384 priority pollutants, 1,541 functional genomic annotations, chemical classifications, and predicted toxicity into a unified analytical framework. **This approach is innovative and holds significant practical value and application potential.**"*

### Concern R3-#1: Claim de "minimal microbial consortia" sem evidência independente

**Verbatim:**
> *"In the Abstract, the authors mentioned that 'BioRemPP enables the design of minimal microbial consortia for targeted degradation'. However, **there is no independent experimental evidence to support this predictive conclusion. If the MC1 microbial consortium used is from the authors' previous studies, it cannot serve as independent validation; instead, validation should be conducted through new, independent experiments, and these experiments should be based solely on the output results of BioRemPP.**"*

**Análise:**
- 🔴 Status: BLOQUEADOR DE ACEITAÇÃO (ecoa R1-#1)
- 🎯 Solução: Os dados Douglas_1/2 resolvem isso diretamente

### Concern R3-#2: Assessment baseado em gene presence/absence + KO annotation

**Verbatim:**
> *"The authors mention that the assessment of bioremediation function is based on gene presence/absence and KO annotation; however, bioremediation capacity is influenced by a variety of factors. **Is this reasonable?**"*

**Análise:**
- 🟡 Status: IMPORTANTE
- 🎯 Solução: Resposta científica reconhecendo complexidade mas posicionando como "first-pass screening"

### Concern R3-#3: Introduction P2 e P3 redundantes

**Verbatim:**
> *"The second and third paragraphs in the Introduction are **highly redundant.** The second paragraph has already introduced the functions of various types of databases and tools, while the third paragraph repeats these definitions just to introduce specific databases and tools."*

**Análise:**
- 🟡 Status: IMPORTANTE
- 🎯 Solução: Merge dos dois parágrafos em um único fluxo

### Concern R3-#4: Terminologia inconsistente

**Verbatim:**
> *"The Abstract refers to '384 priority pollutants', whereas the Introduction describes them as '384 priority compounds'. **Please use the same expression throughout the manuscript.**"*

**Análise:**
- 🟢 Status: COSMÉTICO
- 🎯 Solução: Decidir termo canônico (recomendo "priority contaminants") e find-replace global

### Concern R3-#5: Clareza das figuras

**Verbatim:**
> *"The clarity of **all figures** needs to be improved."*

**Análise:**
- 🟢 Status: COSMÉTICO (mas requer re-render)
- 🎯 Solução: Auditar todas as figuras: resolução, fontes, cores, labels

---

## 📊 Resumo quantitativo

| Reviewer | Concerns | Bloqueadores | Críticos | Importantes | Cosméticos |
|---|---|---|---|---|---|
| #1 | 4 | 2 (R1-#1, R1-#2) | 1 (R1-#3) | 1 (R1-#4) | 0 |
| #2 | 2 | 0 | 2 (R2-#1, R2-#2) | 0 | 0 |
| #3 | 5 | 1 (R3-#1) | 0 | 2 (R3-#2, R3-#3) | 2 (R3-#4, R3-#5) |
| **Total** | **11** | **3** | **3** | **3** | **2** |

---

## 🎯 Pontos de convergência entre reviewers

Observação importante: **múltiplos reviewers cobram a MESMA coisa** em alguns casos:

1. **Validação experimental prospectiva** — cobrada por R1-#1 E R3-#1 → resolver esta UMA vez resolve dois concerns
2. **Compliance score opaco** — cobrado por R1-#2 E R2-#1 → resolver com clareza matemática + visualização

Estas convergências significam que **~5 modificações bem feitas resolvem 8-9 dos 11 concerns totais**.

---

## 🔗 Links úteis NAR

- [Author Guidelines](https://academic.oup.com/nar/pages/author-guidelines)
- [Revision Submission Instructions (section 13-5)](https://academic.oup.com/nar/pages/author-guidelines#section-13-5)
- [Graphical Abstract Guidelines (section 13-6-3)](https://academic.oup.com/nar/pages/author-guidelines#section-13-6-3)
- [Open Access Charges (section 10-2-1)](https://academic.oup.com/nar/pages/author-guidelines#section-10-2-1)
- [ScholarOne Manuscripts](https://mc.manuscriptcentral.com/nar)
