# 00 — Contexto Completo do Projeto BioRemPP

## 🎯 Resumo em 30 segundos

Douglas Felipe (doutorando LBMG/UFRN sob supervisão da Dra. Lucymara Agnez-Lima) está preparando **dois manuscritos paralelos** sobre o BioRemPP:

1. **Manuscrito A (NAR R2)** — Web server paper em revisão maior (R2)
2. **Manuscrito B (ES&T → JHM)** — Database/explorer paper rejeitado no ES&T, sendo reposicionado para JHM

Esta documentação foca prioritariamente no **Manuscrito A (NAR R2)** por conta do deadline de 27-Jan-2027.

---

## 📄 Manuscrito A: NAR Web Server Paper (foco atual)

### Identificação

- **Título:** *"BioRemPP: a compound-centric framework for bioremediation potential profiling"*
- **Journal:** Nucleic Acids Research — Web Server Issue
- **Manuscript ID:** NAR-00839-Web-S-2026.R1
- **Submissão R1:** data anterior a 31-Jul-2026
- **Decision R1:** 31-Jul-2026 — Major revision requested
- **Deadline R2:** 27-Jan-2027
- **Executive Editor:** Dr Dominik Seelow

### Status editorial

- Round 2 de peer review
- 3 reviewers ativos
- Reviewer #1 particularmente crítico (recomenda rejeitar sem validação experimental)
- Reviewer #2 e Reviewer #3 colaborativos

### Estrutura do paper (em alto nível)

- Compound-centric framework
- 384 priority pollutants/compounds
- 1,541 KO annotations (número reportado na R1)
- Chemical classifications
- Predicted toxicity integration
- Web interface para exploração
- Compliance scores (bioremediation potential)

---

## 📄 Manuscrito B: DBX Paper (track paralelo, pausado)

### Identificação

- **Título atual:** *"BioRemPP: a compound-centric curated database and web explorer integrating functional annotations and toxicity predictions for environmental priority contaminants"*
- **Journal original:** Environmental Science & Technology (ES&T)
- **Status ES&T:** Rejeitado em 22-Nov-2026 (desk rejection)
- **Journal alvo refatorado:** Journal of Hazardous Materials (JHM)
- **Scope fit JHM:** verificado — precedentes AQUA Tox (2025), super-learner (2024)

### Status da refatoração

- ✅ Abstract JHM (245 words) — aprovado
- ✅ Introduction (730 words, hazard-first) — aprovado
- ✅ M.1 Compound Curation from Regulatory and Prioritization Sources — aprovado
- ✅ M.2 Toxicity Prediction Integration — aprovado
- ✅ M.3 Functional Annotation Integration (KEGG + HADEG) — aprovado
- ⏸️ M.4 em diante — pausado para focar na NAR R2

### Diferença conceitual entre os dois manuscritos

- **Manuscrito A (NAR):** foco no WEB SERVER como ferramenta operacional
- **Manuscrito B (ES&T→JHM):** foco na DATABASE + explorer como recurso curado

Ambos descrevem o mesmo sistema BioRemPP, mas com ênfase editorial diferente.

---

## 🧪 Dados experimentais recém-adicionados (MANUSCRIPT\EXPERIMENTAL_FIGURE.pdf
MANUSCRIPT\EXPERIMENTL_EDITORIAL.docx

### O que esses dados representam

Experimentos **prospectivos** de validação dos consórcios microbianos **projetados com base em outputs do BioRemPP**, para atender à exigência central do Reviewer #1 do NAR.

### Destaque

- Consórcio aromático (BD120+BD54+BD117): resiliência vs controle, **p < 0.0001**
- Consórcio alifático (BD127+E7+BD117): sinergismo, OD600 2.1 → 5.2 em 48h
- Biodegradação 50-65% para isolados individuais, 60-62% para consórcio alifático
- Controle negativo não-degradador (BD2+BD161+BD147) documentado

Estes dados são o **ativo central** da resposta à R2. Detalhamento completo em `05_EXPERIMENTAL_DATA_DOUGLAS.md`.

---

## 👥 Autoria

### Autores do Manuscrito A (NAR R1 atual)

- **Douglas F. L. Silva** (D.F.L.S.) — Conceptualization, Methodology, Software, Data Curation, Formal Analysis, Writing – Original Draft
- **Lucymara F. Agnez-Lima** (L.F.A.-L.) — Conceptualization, Supervision, Project Administration, Funding Acquisition, Writing – Review & Editing

### ⚠️ Pergunta pendente de decisão

Os novos experimentos (Douglas_1/2) podem precisar de **novos co-autores** se envolveram outros estudantes ou pesquisadores do LBMG. Verificar em `07_PENDING_DECISIONS.md`.

---

## 🔗 Linhagem de trabalhos do grupo em petroleum bioremediation

O grupo tem track record consistente em bioremediation de hidrocarbonetos de petróleo:

| Referência          | Journal                  | Ano  | Tópico                                       |
| -------------------- | ------------------------ | ---- | --------------------------------------------- |
| Freitas et al.       | Microbiological Research | 2023 | Acinetobacter baumannii subsp. oleum ficedula |
| Silva-Portela et al. | J. Hazard. Mater.        | 2025 | Oily waste consortium transcriptomics         |
| Freitas et al.       | Process Biochemistry     | 2025 | Ochrobactrum species                          |
| Leite et al.         | J. Hazard. Mater.        | 2026 | BMC consortium heavy oil degradation          |

**Nota crítica:** Leite et al. 2026 foi citado no R1 do NAR como evidência de validação. Reviewer #1 rejeitou isso por ser manuscrito "submitted" na época. **Nesta R2, o Leite et al. 2026 pode ser:**

- (a) Citado como referência publicada se já saiu
- (b) Ou substituído inteiramente pelos experimentos Douglas_1/2

Ver `07_PENDING_DECISIONS.md` para esta decisão.

---

## 🏛️ Guidelines editoriais consolidadas até agora

### NAR Web Server Issue (para Manuscrito A)

- Abstract ≤ 200 words com server URL
- 4-5 páginas impressas típicas
- Methods antes de Results com sub-headings obrigatórios
- Revision: cópia MARCADA (red) + cópia LIMPA
- Graphical abstract 5:2, 300-600 dpi
- Validation on new data OBRIGATÓRIA para predictive tools
- Detalhes completos em `04_NAR_FORMATTING_GUIDELINES.md`

### JHM (para Manuscrito B, parado)

- Abstract ≤ 250 words
- Highlights 3-5 bullets ≤ 85 chars
- Figuras Arial/Helvetica 8-12pt, 90/190mm
- Hazard framing obrigatório
- Acceptance rate ~14%
- Detalhes em documentos anteriores da conversa (não reproduzidos aqui)

---

## 🗓️ Timeline macro

```
2026-07-31 ──── NAR R1 decision recebida (major revision)
2026-11-22 ──── ES&T desk rejection do Manuscrito B
2026-11-23 → 2026-12-02 ── Refatoração ES&T→JHM iniciada (pausada em M.3)
2026-12-13 ──── NAR R2 preparação ativada (deadline 27-Jan)
2026-12-14 → 2027-01-20 ──── Trabalho ativo de revisão
2027-01-20 → 2027-01-26 ──── Response letter + proof pass
2027-01-27 ──── Deadline NAR R2 (data limite)
```

---

## 🔄 Estratégia editorial unificada

### Princípios acordados (ao longo da conversa)

1. **BioRemPP não prediz nada** — predictions são do toxCSM (QSAR). BioRemPP **integra, organiza, consulta**.
2. **Não limitar a microorganismos** — framework funciona para bactérias, fungos, arqueias, consortia sintéticos
3. **"Seven regulatory and prioritization sources"** — manter decomposição (não "nine codes" como primário)
4. **"Two validation layers"** — manter esta formulação
5. **12 chemical classes** — mencionar como escala estrutural
6. **Zero palavra "anticipate"** — substituir por "support hypothesis-driven analyses" / "guide bioremediation"
7. **FAIR + multiomics** — framing obrigatório
8. **Identidade tripla do BioRemPP:** database + reproducible pipeline + web explorer

### Princípios específicos NAR

9. **Validation on new data** (Douglas_1/2) é o bloqueador principal
10. **Pathway completeness transparency** é o segundo bloqueador
11. **Compound-centric** é o advance conceitual, mas precisa ser articulado melhor
12. **Leite 2026 (submitted)** deve sair da R2 como evidência de validação

---

## 📂 Arquivos de contexto não incluídos nos .md

Estes arquivos ficam separados do pacote de docs por serem binários ou grandes:

| Arquivo                       | Finalidade            | Localização sugerida              |
| ----------------------------- | --------------------- | ----------------------------------- |
| Decisão NAR R1 (PDF)         | Reference verbatim    | `/references/decision_NAR_R1.pdf` |
| Manuscript atual R1 (.docx)   | Base para edição R2 | `/manuscript/current_R1.docx`     |
| Douglas_1.pdf + Douglas_2.pdf | Dados experimentais   | `/experimental_data/`             |
| Figuras atuais                | Reference             | `/figures/`                       |
| `.bib` file (se existir)    | Referências          | `/references/references.bib`      |

Ver `07_PENDING_DECISIONS.md` para localizar/criar o `.bib`.
