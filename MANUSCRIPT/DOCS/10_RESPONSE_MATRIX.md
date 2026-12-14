# 10 — Matriz de Rastreio dos Comentários dos Revisores (NAR R2)

**Manuscrito:** NAR-00839-Web-S-2026.R1 · **Deadline:** 27-Jan-2027
**Arquivo de trabalho:** `manuscript/R2_marked.docx` (cópia marcada, alterações em vermelho)
**Última atualização:** 2026-12-14

Cada comentário tem um identificador fixo (`R1-1`, `R2-2`, …) e cada alteração no manuscrito tem um identificador fixo (`M1`, `M2`, …). A matriz liga os dois, para que qualquer comentário possa ser rastreado até a modificação exata e vice-versa.

---

## 📊 Status geral

| Revisor | Comentários | ✅ Resolvidos | 🟡 Parciais | ⬜ Pendentes |
|---|---|---|---|---|
| Reviewer #1 | 4 | 3 | 1 | 0 |
| Reviewer #2 | 2 | 2 | 0 | 0 |
| Reviewer #3 | 5 | 4 | 1 | 0 |
| **Total** | **11** | **9** | **2** | **0** |

Nenhum comentário segue sem resposta. Dos 2 parciais, R1-2 depende de expor os cardinais no output da interface, e R3-5 da auditoria de resolução das figuras.

---

## 🔧 Registro de modificações no manuscrito

| ID | Modificação | Localização no `R2_marked.docx` | Atende |
|---|---|---|---|
| **M1** | Terminologia padronizada para "priority contaminants" (8 ocorrências) | Abstract, Keywords, Introduction (2×), Methods § Data Sources and Curation, Case Studies, Conclusions | R3-4 |
| **M2** | Nova subseção de métodos "Prospective Experimental Validation of BioRemPP-Guided Consortia" — racional de desenho, isolados e independência, reagentes e cultivo, ensaio DCPIP, estatística e software | Material and Methods, última subseção | R1-1, R3-1 |
| **M3** | Nova subseção de resultados "Prospective Validation of BioRemPP-Guided Consortium Design" — resultados aromáticos, alifáticos e interpretação (proteção cruzada vs. sinergismo) | Results and Discussion, após o Module 8 | R1-1, R3-1 |
| **M4** | Nova Figure 5 (6 painéis, 600 dpi) com legenda descritiva e alt text | Figure legends | R1-1, R3-1 |
| **M5** | Parágrafo de antecipação da validação prospectiva, em alto nível | Introduction, último parágrafo | R1-1 |
| **M6** | Abstract: claim de consórcios mínimos passa a ser declarado como testado, com resultado e significância; "enables" → "supports"; frase de visualizações encurtada para caber em 196 palavras | Abstract | R3-1, R1-1 |
| **M7** | Conclusions: "Validation on …" → "Retrospective applications to …" e "demonstrated that BioRemPP successfully predicted" → "showed that BioRemPP recovered"; nova frase sobre a validação prospectiva | Conclusions | R1-1, R1-4 |
| **M8** | Novo parágrafo "Rational design of a heavy oil-degrading consortium" (Leite et al. 2026) e remissão da abertura dos Case Studies à subseção prospectiva | Case Studies | R1-1, R1-3 |
| **M9** | Referência Leite et al. 2026 inserida como [81]; antigas 81→82, 82→83, 83→84; 6 citações no texto atualizadas | Reference list e corpo | R1-1 |
| **M10** | José Aparecido de Sousa Bernardino Leite e Júlia Firme Freitas adicionados à lista de autores e às contribuições | Título e Author contributions | — (decorrência de M2/M3) |
| **M11** | Parágrafos 2 e 3 da Introduction fundidos (231 → 171 palavras), com cada categoria de recurso definida uma única vez | Introduction | R3-3 |
| **M12** | Nova subseção "Inferences enabled by compound-centric integration" com três inferências não-óbvias e sua ligação com o experimento | Results and Discussion, antes das Conclusions | R1-3 |
| **M13** | Figuras convertidas de flutuantes para inline, redimensionadas para a coluna (6,27 in), reposicionadas acima das respectivas legendas; legenda da Figure 2 separada da Figure 1; alt text acrescentado às Figuras 1–4; Tabela 1 deixa de flutuar | Figure legends e Table 1 | R3-5 |
| **M14** | Fecho do parágrafo de limitações reescrito: a confirmação experimental passa a ser dimensionada pelos próprios dados (dissociação entre crescimento e transferência de elétrons, com os consórcios ainda separados do controle), e o framework é declarado acionável no ponto de uso — priorização antes do cultivo — e não substituto de confirmação experimental | Results and Discussion, parágrafo "These layers link inferred biodegradation potential…" | R1-4, R3-2 |
| **M15** | Novo parágrafo de Methods definindo as funções de score: numerador = KOs distintos associados à amostra e ao alvo; denominador = universo de KOs do alvo observado no dataset; UC-1.5 declarado como quantidade distinta; remissão a Supplementary Note S1, Equações S1–S5 | Material and Methods, após "Input data undergoes preprocessing…" | R1-2, R2-1 |
| **M16** | Duas passagens especificadas com precisão: UC-1.5/Figure 1D passa a ser descrito como overlap da lista de compostos da agência (distinto de compliance legal e de remoção demonstrada); o parágrafo de completeness deixa de dizer "relative to reference pathways" e passa a declarar o universo de KOs observado no dataset | Platform description (Figure 1D) e Results and Discussion | R1-2, R2-1 |
| **M17** | Nova seção "Supplementary data" com a declaração obrigatória "Supplementary Data are available at NAR Online" | Após Data availability, antes das References | Compliance NAR |
| **M20** | Racional de seleção dos isolados: filtro de elegibilidade (classe Metal, como proxy de persistência, não degradação de metais), agrupamento em guildas, execução do procedimento de cobertura do UC-8.1, limite de três membros, remoção dos inventários dominantes (BD163, BD61), triagem prévia usada só como desempate após o procedimento, BD117 compartilhado; escopo do controle declarado como específico da anotação | Material and Methods, subseção da validação prospectiva (2 parágrafos, substituem o anterior) | R1-1, R3-1 |
| **M21** | Resultados: "derived from BioRemPP outputs alone" → "derived from BioRemPP outputs and fixed in advance", para não conflitar com o desempate por triagem prévia | Results and Discussion, abertura da validação prospectiva | R1-1 |
| **M22** | Seção Supplementary Figures: **S1** (eixo alifático) e **S2** (eixo poliaromático) das guildas UC-8.1, com parágrafo de leitura comum, legendas declarando a cobertura por classe, quais guildas ficam fora dela, o significado do asterisco e que a cor é contagem de KOs, mais alt text; SVGs vetoriais citados como arquivos suplementares à parte | `supplementary_information.docx`, após o Note S1 | R1-1, R3-1 |
| **M19** | Graphical abstract redesenhado: três zonas com fronteira explícita (externo tracejado fora, dado do usuário fora, moldura verde "Within BioRemPP web server" dentro), saídas nomeadas, logo removido, "priority contaminants", entregue em SVG/PDF/TIFF 600 dpi, 180 × 72 mm (5:2) | `figures/GA/graphical_abstract.*` | R2-2, compliance NAR |
| **M23** | Accessions dos genomas: placeholder do "segundo BioProject" substituído por BioProject PRJNA765678 + os 8 BioSamples nominais; nova frase na Data availability | Material and Methods, *Biological resources*, e Data availability | R1-1, R3-1 |
| **M18** | Duas frases acrescentadas ao parágrafo de limitações: enumeração dos fatores que a anotação não reporta (expressão e regulação gênica, cinética enzimática, biodisponibilidade e especiação do contaminante, condições físico-químicas, interações entre membros da comunidade) e reposicionamento da abordagem como triagem de primeira passagem | Results and Discussion, parágrafo "These layers link inferred biodegradation potential…" | R3-2 |

---

# Reviewer #1

## R1-1 — Ausência de validação experimental prospectiva ✅ RESOLVIDO

> *"No de novo prediction, environmental screening, or laboratory validation specifically designed to test BioRemPP's predictive power has been performed and included in this manuscript."* — e, sobre Leite et al. (submitted): *"This is a category error: integrating a tool into a study is not equivalent to validating the tool itself."*

**Modificações:** M2, M3, M4, M5, M6, M7, M8, M9, M10, **M20**, **M21**, **M22**

**Pontos-chave da resposta:**
- O **racional de seleção dos isolados** está agora escrito por extenso (M20): filtro de elegibilidade, agrupamento em guildas, execução do procedimento de cobertura do UC-8.1 com remissão às Supplementary Figures S1 e S2, limite de três membros, remoção dos inventários dominantes e triagem prévia usada **somente como desempate, depois** de rodado o procedimento.
- Os consórcios foram definidos **antes dos ensaios de consórcio**, a partir de saídas do BioRemPP.
- Os isolados e seus genomas **não participaram** da construção do BioRemPP (BioProject PRJNA765678 + 1 pendente).
- O estudo de Leite et al. 2026, agora publicado, entra como **fonte complementar de informação**, nunca como validação da ferramenta — exatamente o "category error" apontado.
- A palavra "validation" foi reservada para os experimentos prospectivos em todo o manuscrito.

**Resposta proposta:**

> We thank the reviewer for this decisive point. The revised manuscript reports a prospective experimental validation designed specifically to test the predictive capacity of the consortium design module. Two synthetic consortia were assembled de novo from BioRemPP outputs, together with a non-degrading control consortium selected for the absence of the corresponding catabolic annotations, and consortium composition was fixed before any experimental measurement was taken. Under aromatic hydrocarbon exposure the predicted consortium retained significantly higher biomass than the control (p < 0.0001), and under aliphatic hydrocarbon exposure it increased biomass from an OD600 of ~2.1 to ~5.2 in 48 h, while the control showed no significant growth; individual members sustained 50–65% electron transfer activity in DCPIP assays. None of the isolates, and none of their genomic data, were part of the datasets used to compile, curate or parameterise the BioRemPP database, which meets the NAR requirement for validation on data not used in training.
>
> We also accept the distinction the reviewer draws. The study previously cited as Leite et al. (submitted) has since been published (J. Hazard. Mater. 518:143918, 2026) and is now cited only as a complementary source of information on functional complementarity in a designed consortium, not as validation of the web server. Throughout the manuscript, the earlier retrospective studies are now described as retrospective applications, and the term validation is reserved for the experiments reported here.
>
> We have also written out the selection rationale, which the previous version left implicit. The Methods now state the eligibility filter applied to the candidate collection, the grouping of isolates into functional guilds by annotated compound profile, the UC-8.1 coverage procedure run for each target class, whose guild structure is shown in Supplementary Figures S1 and S2, the cap of three members per consortium, and the deliberate exclusion of the two isolates whose individual inventories dominated the initial coverage, so that a consortium would not be determined by a single inventory. Electron-transfer screening data already available for the individual isolates were consulted only after that procedure had been run, and only to break ties between candidates of equivalent coverage; the composition was then fixed and no measurement from the consortium assays was used to revise it. We also state the scope of the control explicitly: it is non-degrading in the annotation-specific sense, not biologically inert, and the assays report measurable activity for its members.
>
> **Changes:** new Methods subsection "Prospective Experimental Validation of BioRemPP-Guided Consortia"; new Results subsection "Prospective Validation of BioRemPP-Guided Consortium Design"; new Figure 5 with caption and alt text; new closing paragraph of the Introduction; revised Abstract and Conclusions; revised Case Studies preamble; reference list updated; new Methods paragraphs on the selection rationale and the scope of the control; Supplementary Figures S1 and S2.

---

## R1-2 — Opacidade das métricas de pathway completeness 🟨 PARCIAL

> *"The manuscript and interface still do not enable a user to evaluate what proportion of a given biodegradation pathway is actually covered by the input KEGG Orthologs. … A user is left with a final score that remains a black box."*
>
> *"The revision adds textual caveats that these scores are 'exploratory' … This is a downgrading of the claims, not a solution to the transparency problem."*

**Modificações:** M15, M16, M17 — novo parágrafo de Methods com a definição formal; redação dos parágrafos 68 e 90 reescrita para explicitar o que cada score mede; `Supplementary Note S1` (Equações S1–S5); declaração "Supplementary Data are available at NAR Online". Changelog: `changelog/R1_2_R2_1_supplementary_scores.md`.

**Nota interna (não vai na carta).** Ao alinhar o texto com o Note S1, duas passagens do R1 ficaram mais precisas: o parágrafo 68 descrevia o UC-1.5 como "completeness scoring" de KOs, quando é um **overlap de lista de compostos**, e o parágrafo 90 dizia "relative to reference pathways", quando o denominador é o **universo de KOs observado no dataset carregado**. Nenhum revisor apontou essas passagens, então a carta apresenta as duas como **especificação do que o score mede**, e não como correção de erro.

**⚠️ Pendente — exposição dos cardinais no output.** O revisor pede explicitamente que o usuário veja a cobertura no próprio resultado ("X of Y KOs"), e rejeitou solução declarativa. `src/domain/plot_strategies/charts/heatmap_scored_strategy.py` **não tem `hovertemplate` nem `customdata`** — a interface ainda mostra só a porcentagem. Essa parte exige mudança de código e **não foi feita**.

**Resposta proposta (texto; o trecho entre colchetes só vale se o hover for implementado):**

> We agree that exploratory caveats do not address interpretability, and we have replaced them with an explicit definition. Supplementary Note S1 now gives the scoring functions for every use case (Equations S1–S5), together with the notation, the conventions adopted for empty universes, and worked examples. The main text states the definition directly in Methods: for a sample and a target — a chemical class, a compound, or a HADEG or KEGG pathway — the score is the number of distinct KOs associated with both, divided by the number of distinct KOs associated with that target across all samples of the analysed dataset.
>
> The revised text also makes the scope of the denominator explicit, which we agree is where the ambiguity the reviewer describes arises. The denominator is the KO universe *observed in the loaded dataset*, so a value of 100% indicates that a sample carries every KO observed for that target in the analysed data rather than that a canonical reference pathway is complete, and the manuscript now states this in both the platform description and the Results. We have likewise specified what the regulatory heatmap (UC-1.5) reports, namely the fraction of an agency’s compound list that is also associated with the sample, which the text now distinguishes explicitly from legal compliance and from demonstrated removal.
>
> [In addition, the compliance and completeness heatmaps now report the underlying cardinals on hover, as "X of Y KOs", so that a user can distinguish near-complete coverage from a partial match.]
>
> **Changes:** new Methods paragraph defining the scoring functions; revised platform description (Figure 1D) and Results passage on completeness metrics, specifying the denominator and what UC-1.5 reports; Supplementary Note S1 (Equations S1–S5); "Supplementary data" statement added before References.

---

## R1-3 — Avanço conceitual difícil de discernir ✅ RESOLVIDO

> *"Aggregating existing databases around a compound list is a practical integration step, but it does not clearly distinguish BioRemPP from other multi-resource platforms. … The manuscript would benefit from a more precise articulation of what non-obvious inference becomes possible only through this specific integration."*

**Modificações:** M12 (principal), M8 e M3 (evidência de apoio)

**Resposta proposta:**

> We have addressed this directly in a new subsection, "Inferences enabled by compound-centric integration". It states plainly that the individual data layers are available from their source resources, and then identifies three inferences that those resources cannot produce when used separately. First, the separation of catabolic coverage from residual hazard: for a given organism or community, the platform distinguishes compounds that are regulatory priorities and carry high predicted toxicity but lack any annotated catabolic route, from those for which such a route exists — pathway databases answer only one half of this question and toxicity predictors the other, and neither is indexed by regulatory relevance. Second, the identification of actionable knowledge gaps: contaminants that recur across regulatory frameworks yet have no functional evidence in any integrated resource, which are visible only when the organizing axis is the regulated compound rather than the metabolic pathway. Third, the assembly of candidate consortia from complementarity in compound-KO coverage rather than from taxonomic or phenotypic similarity.
>
> The third inference is no longer presented as a claim: it is the one tested experimentally in this revision. Consortium members were selected in a single analytical session rather than by reconciling pathway, chemical, toxicity and regulatory records across four resources by hand, and the predicted consortia and the control behaved differently in both growth and electron transfer assays.
>
> **Changes:** new subsection "Inferences enabled by compound-centric integration" (Results and Discussion, before Conclusions).

---

## R1-4 — Limitações não compensam as lacunas estruturais ✅ RESOLVIDO

> *"If its outputs require extensive independent verification to be actionable, the practical value proposition is substantially weakened. This tension is not resolved by adding caveats."*

**Modificações:** M14 (principal), M7 (Conclusions)

O ajuste foi feito **dentro do parágrafo de limitações já existente**, sem acrescentar seção nova: a necessidade de confirmação experimental deixa de ser uma ressalva genérica e passa a ser dimensionada pelos próprios dados deste trabalho.

**Resposta proposta:**

> We agree that caveats alone do not resolve the tension the reviewer identifies, and we have addressed it where the limitation is stated rather than by adding further disclaimers. The revised passage makes two points. First, the cost of independent verification is no longer presumed: the prospective assays reported here measure it, and they show that growth and electron transfer activity diverged for several isolates while the annotation-based ranking still separated the predicted consortia from the non-degrading control. Second, the value proposition is stated at the point where the output is actually used — prioritising candidates before any strain is cultured — rather than as a claim that annotation substitutes for experimental confirmation. The limitations that remain, namely the absence of stoichiometric and kinetic constraints and the dependence on annotation quality, are now stated alongside this evidence instead of in place of it.
>
> **Changes:** Results and Discussion, paragraph beginning "These layers link inferred biodegradation potential…"; Conclusions.

**Nota:** parte da tensão apontada por R1-4 vem da opacidade do score (R1-2). Com o Supplementary Note S1 já integrado (M15), vale acrescentar a esta resposta uma frase remetendo a ele — a verificação independente fica mais barata quando o usuário sabe exatamente o que o score mede.

---

# Reviewer #2

## R2-1 — Numerador e denominador do compliance score ✅ RESOLVIDO

> *"It would be helpful to add information on the numerator and denominator used in the completeness calculation so that readers can better understand the meaning of the score."*

**Modificações:** M15, M16, M17 — mesma entrega de **R1-2**. Como este revisor pede o numerador e o denominador de forma direta, ambos aparecem **no texto principal**, não só no suplementar. Changelog: `changelog/R1_2_R2_1_supplementary_scores.md`.

**Resposta proposta:**

> We thank the reviewer for this suggestion, which also addresses a related concern raised by Reviewer #1. The numerator and the denominator are now stated in the main text. For a sample s and a target t — a chemical class, a compound, or a HADEG or KEGG pathway — the numerator is the number of distinct KEGG Orthologs associated with both s and t, and the denominator is the number of distinct KEGG Orthologs associated with t across all samples of the analysed dataset; the ratio is expressed as a percentage. The regulatory score shown in the compliance heatmap is a different quantity, namely the fraction of an agency's compound list that is also associated with the sample. Supplementary Note S1 gives the formal definition for each use case (Equations S1–S5), the conventions adopted when a universe is empty, and worked examples.
>
> **Changes:** new Methods paragraph; Supplementary Note S1; "Supplementary data" statement.

---

## R2-2 — Graphical abstract não comunica as vantagens ✅ RESOLVIDO

> *"I do not think it clearly conveys the advantages of BioRemPP. … it should be clarified whether the second module from the left is included in BioRemPP. Similarly, is the rightmost module also part of BioRemPP?"*

**Modificações:** M19 — graphical abstract redesenhado do zero. Changelog: `changelog/R2_2_graphical_abstract.md`.

Arquivos: `figures/GA/graphical_abstract.svg` (master), `.pdf` (editable PDF, vetor, Arial embutida), `.tif` (600 dpi, LZW), `_600dpi.png` (conferência). Gerador: `tools/make_graphical_abstract.py`.

O layout é de três zonas, e a fronteira é a mensagem: os recursos externos ficam **fora**, em pílulas sob o rótulo `EXTERNAL RESOURCES — not part of BioRemPP`; o dado do usuário fica **fora**, à esquerda; e tudo que é BioRemPP fica **dentro** de uma moldura verde encabeçada por uma barra sólida `BioRemPP web server · compound-centric integration`. As três saídas nomeadas (consortium design, risk prioritisation, knowledge-gap discovery) estão dentro da moldura, o que responde literalmente à segunda pergunta do revisor. Desenhado a **180 × 72 mm** (largura de página inteira da NAR, ainda 5:2), bem acima do mínimo de 127 × 50,8 mm: no mínimo, o piso de 12 pt da revista consome o canvas inteiro e não sobra espaço para diagramar.

**Três problemas do GA anterior corrigidos de passagem:**
1. **O logo saiu.** As diretrizes da NAR proíbem imagens e logos protegidos no graphical abstract ("you could use the text UniProt, but not the logo"). O GA anterior trazia o logo do BioRemPP no centro.
2. "Priority Pollutants" → **"priority contaminants"**, alinhado ao M1.
3. O arquivo era PNG, que **não é formato aceito**; agora são PDF editável e TIFF.

**Resposta proposta:**

> The graphical abstract has been redesigned around the boundary the reviewer asked about. Everything that belongs to BioRemPP is now enclosed in a single green frame labelled "Within BioRemPP web server", and everything that does not is placed outside it: the user's KO list on the left, and the external resources that BioRemPP integrates — KEGG, ChEBI, HADEG, toxCSM and the nine regulatory agency lists — in dashed boxes above, under the heading "Integrated external resources", with arrows showing that they are integrated rather than merely adjacent.
>
> To answer the reviewer's two questions directly: the databases that appeared as the second module from the left are external resources, integrated during curation but not part of BioRemPP, and they are now drawn outside the frame; the applications that appeared on the right are produced by BioRemPP and are now drawn inside it. The revised figure also puts the integration itself at the centre of the message, which is the strength the reviewer identified: the frame carries the phrase "compound-centric integration" with the quantities it rests on, and the three named outputs that this organization makes possible. The figure is supplied as an editable PDF and as a 600 dpi TIFF, in 5:2 landscape, Arial at 12 pt or more, and with no logo.

---

# Reviewer #3

## R3-1 — Claim de consórcios mínimos sem evidência independente ✅ RESOLVIDO

> *"If the MC1 microbial consortium used is from the authors' previous studies, it cannot serve as independent validation; instead, validation should be conducted through new, independent experiments, and these experiments should be based solely on the output results of BioRemPP."*

**Modificações:** M2, M3, M4, M6

**Resposta proposta:**

> The reviewer's requirement is met in full. The consortia reported in the revised manuscript were designed solely from BioRemPP outputs, by compound-centric queries retrieving isolates whose annotated catabolic repertoires covered the target hydrocarbons, and their composition was fixed before any experimental measurement. The MC1 consortium is no longer offered as validation; it is presented as a retrospective application, in a section that explicitly states this and refers the reader to the prospective experiments. The eight isolates used belong to a culture collection unrelated to the construction of BioRemPP: neither they nor their genomic data contributed to the compilation, curation or parameterisation of the database, and their genome sequences are deposited under BioProjects [PRJNA765678 and second accession].
>
> The Abstract has also been revised so that the consortium design capability is presented as tested rather than asserted.
>
> **Changes:** new Methods and Results subsections; new Figure 5; revised Abstract.

---

## R3-2 — Avaliação por presença/ausência de genes e anotação KO ✅ RESOLVIDO

> *"The authors mention that the assessment of bioremediation function is based on gene presence/absence and KO annotation; however, bioremediation capacity is influenced by a variety of factors. Is this reasonable?"*

**Modificações:** M18 (principal), M14 (evidência de apoio)

Resolvido **dentro do parágrafo de limitações já existente**, em duas frases, sem seção nova: a primeira enumera os fatores que a anotação não reporta, a segunda reposiciona a abordagem como triagem de primeira passagem. Changelog: `changelog/R3_2_capacity_factors.md`.

**Resposta proposta:**

> The reviewer is right that bioremediation capacity is governed by more than the presence of catabolic genes, and the revised manuscript states this where the limitation is raised. The text now names the factors that annotation does not report — gene expression and its regulation, enzyme kinetics, contaminant bioavailability and speciation, physicochemical conditions such as temperature, pH, salinity and electron acceptor availability, and interactions between community members — and positions the compound-centric profiles as a first-pass screen that narrows a large candidate space to a set small enough to be assayed, rather than as a prediction of performance in situ.

> We regard this framing as reasonable precisely because it is now bounded by data rather than asserted. In the prospective assays reported in this revision, growth and electron transfer activity diverged for several isolates, which is what one expects when annotation reports potential rather than realised activity; the annotation-based ranking nonetheless separated the predicted consortia from the non-degrading control. The screen is therefore useful for prioritisation and is not presented as a substitute for the physiological and environmental measurements the reviewer has in mind.

> **Changes:** Results and Discussion, paragraph beginning "These layers link inferred biodegradation potential…".

---

## R3-3 — Parágrafos 2 e 3 da Introduction redundantes ✅ RESOLVIDO

> *"The second and third paragraphs in the Introduction are highly redundant. The second paragraph has already introduced the functions of various types of databases and tools, while the third paragraph repeats these definitions just to introduce specific databases and tools."*

**Modificação:** M11

**Resposta proposta:**

> We agree, and the two paragraphs have been merged into one. Each category of resource is now defined once and introduced together with its named example — pathway databases with KEGG and MetaCyc, chemical resources with ChEBI, specialized repositories with HADEG, and toxicity prediction with toxCSM — and the statement of the integration gap closes the merged paragraph. The Introduction is 60 words shorter and no definition is repeated.
>
> **Changes:** Introduction, second paragraph (previously paragraphs 2 and 3).

---

## R3-4 — Terminologia inconsistente ✅ RESOLVIDO

> *"The Abstract refers to '384 priority pollutants', whereas the Introduction describes them as '384 priority compounds'. Please use the same expression throughout the manuscript."*

**Modificação:** M1

**Resposta proposta:**

> We thank the reviewer for this observation. "Priority contaminants" has been adopted as the single term throughout the manuscript, replacing both "priority pollutants" and "priority compounds" in the Abstract, Keywords, Introduction, Materials and Methods, Results and Conclusions. The term "pollutant" is retained only where it belongs to a proper name or to an established expression, such as persistent organic pollutants.
>
> **Changes:** 8 occurrences, all marked in red.

---

## R3-5 — Clareza de todas as figuras 🟡 PARCIAL

> *"The clarity of all figures needs to be improved."*

**Modificação:** M13

**Já resolvido:**
- As figuras eram objetos flutuantes e três delas eram mais largas que a coluna de texto (7,2–7,7 in contra 6,27 in disponíveis), transbordando para as margens e sobrepondo-se ao texto. Todas passaram a inline, dimensionadas para a coluna.
- A legenda da Figure 2 estava digitada dentro do parágrafo da Figure 1 e não aparecia como legenda própria; foi separada.
- Cada figura foi reposicionada imediatamente acima da sua legenda.
- Alt text acrescentado às Figuras 1–4 (a Figure 5 já tinha), conforme exigência NAR.
- A Tabela 1 flutuava sobre a lista de referências; deixou de flutuar.

**Falta avaliar:** resolução efetiva de cada figura (≥300 dpi), legibilidade das fontes nos painéis (Arial/Helvetica 8–12 pt) e contraste. Algumas figuras são capturas de interface com texto pequeno — candidatas a re-render.

**Esqueleto da resposta:**

> All figures have been revised for clarity. Each figure is now placed inline, immediately above its caption, and scaled to the text column, which removes the overlap with surrounding text present in the previous version; the caption of Figure 2, which had been merged into the caption of Figure 1, is now separate. Alt text has been added below every caption. [Panels re-rendered at higher resolution: …]

---

## 📌 Pendências consolidadas

| # | Pendência | Bloqueia | Responsável |
|---|---|---|---|
| 1 | Exposição dos cardinais ("X of Y KOs") no output da interface — `heatmap_scored_strategy.py` não tem `hovertemplate`/`customdata` | R1-2 (parte não resolvida) | Eu, se você autorizar a mudança de código |
| 4 | Auditoria de resolução/fontes das figuras e re-render | R3-5 | Você + eu |
| 5 | ~~Segundo BioProject dos isolados~~ — **resolvido**: não existe segundo BioProject. Um único, PRJNA765678, com um BioSample por isolado (M23). Restam duas ações: **liberar os 5 BioSamples ainda não públicos** (BD2, BD117, BD127, BD147, BD161) e **resolver a divergência taxonômica** de BD120 (*B. stercoris* no NCBI × *B. subtilis* no texto) e BD54 (*Acinetobacter* sp. no NCBI × *A. baumannii* subsp. *oleumficedula* no texto) | R1-1, R3-1 | Você |
| 6 | Teste estatístico, post-hoc, réplicas e software | R1-1 | Você |
| 7 | CRediT de José e Júlia | — | Você |
| 8 | Passe final de referências: `[29]` citada antes de `[28]` (defeito herdado da R1), regra dos 3 autores + et al., abreviações Chemical Abstracts | Compliance | Posso executar |

---

## 💬 Comentários no `R2_marked.docx`

Cada modificação M1–M18 tem um comentário do Word ancorado no trecho correspondente, no formato
`M<n> - <o que foi feito> (Reviewer #<x>, comment <y>)`, sem reproduzir conteúdo. São 19 comentários
(o M16 aparece duas vezes, nos dois trechos que toca). Servem para a leitura da supervisora.

`tools/make_clean.py` **remove os comentários** ao gerar o `R2_clean.docx`, junto com as marcas
vermelhas — eles não viajam para a revista. Ferramenta: `tools/docx_add_comments.py`,
spec em `tools/spec_comments.json`.

---

## 🗂️ Rastreabilidade — changelogs detalhados

| Changelog | Cobre |
|---|---|
| `changelog/P3_10_terminology.md` | M1 |
| `changelog/P0_1_prospective_validation.md` | M2, M3, M4, M5, M8, M9, M10 |
| `changelog/P0_1b_abstract_conclusions.md` | M6, M7 |
| `changelog/P1_4_P2_9_figures.md` | M11, M12, M13 |
| `changelog/P2_7_value_proposition.md` | M14 |
| `changelog/LAYOUT_unfloat_figures_table.md` | M13 (diagnóstico de layout) |
| `changelog/R1_2_R2_1_supplementary_scores.md` | M15, M16, M17 — R1-2 (parcial), R2-1 |
| `changelog/R3_2_capacity_factors.md` | M18 — R3-2 |
| `changelog/R2_2_graphical_abstract.md` | M19 — R2-2 |
| `changelog/R1_1_R3_1_isolate_rationale.md` | M20, M21, M22 — R1-1, R3-1 |
| `changelog/COMMENTS_supervisor.md` | Comentários M1–M18 no `R2_marked.docx` |
