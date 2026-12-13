# 06 — Track Paralelo: ES&T → JHM (Manuscrito B)

**Status:** ⏸️ PAUSADO (foco atual = NAR R2)

Este documento registra onde parou a refatoração do manuscrito B (DBX) para retomada futura, sem perder contexto.

---

## 🎯 Contexto

Manuscrito B = **"BioRemPP: a compound-centric curated database and web explorer integrating functional annotations and toxicity predictions for environmental priority contaminants"**

- **Submetido a:** Environmental Science & Technology (ES&T) — ACS
- **Decisão ES&T:** 22-Nov-2026, desk rejection
- **Razões:** scope fit (muito específico para audiência generalista), falta de "broader environmental implications" no framing
- **Journal alvo refatorado:** **Journal of Hazardous Materials (JHM)** — Elsevier
- **Impact factor JHM 2025:** 11.67 (equivalente/superior a ES&T)

---

## 📊 Status da Refatoração

### ✅ Completo e aprovado

| Seção | Status | Palavras |
|---|---|---|
| **Abstract JHM** (6 blocos de framing) | ✅ Aprovado | 245 |
| **Introduction** (3 parágrafos hazard-first) | ✅ Aprovado | 730 |
| **M.1 Compound Curation from Regulatory and Prioritization Sources** | ✅ Aprovado | 210 |
| **M.2 Toxicity Prediction Integration** | ✅ Aprovado | 215 |
| **M.3 Functional Annotation Integration (KEGG + HADEG)** | ✅ Aprovado | 375 |

### ⏸️ Pendente (retomar após NAR R2)

| Seção | Status | Referência |
|---|---|---|
| M.4 Data Integration Model | ⏸️ Não iniciada | Plano em `06_structural_plan.md` da conversa original |
| M.5 Reproducible Build Pipeline and Validation | ⏸️ Fundir M.2 + M.4 atuais do manuscript | |
| M.6 Web-based Database Explorer Architecture | ⏸️ Reusar conteúdo existente | |
| R.1 a R.7 (Results reorganizados) | ⏸️ 7 subseções | |
| Conclusions (nova seção obrigatória JHM) | ⏸️ ~200 words | |
| Highlights (3-5 bullets ≤85 chars) | ⏸️ Rascunhos prontos | |
| Graphical abstract para JHM | ⏸️ 531×1,328 px | |

---

## 🔑 Princípios editoriais acordados (persistem para ambos manuscritos)

1. **BioRemPP não prediz nada** — predições são do toxCSM (QSAR). BioRemPP **integra, organiza, consulta**.
2. **Não limitar a microorganismos** — framework funciona para bactérias, fungos, arqueias, consortia sintéticos
3. **"Seven regulatory and prioritization sources"** — manter decomposição
4. **"Two validation layers"** — manter esta formulação
5. **12 chemical classes** — mencionar como escala estrutural
6. **Zero palavra "anticipate"** — substituir por "support hypothesis-driven analyses" / "guide bioremediation"
7. **FAIR + multiomics** — framing obrigatório
8. **Identidade tripla do BioRemPP:** database + reproducible pipeline + web explorer

---

## 📋 Guidelines JHM (resumo quick-reference)

| Elemento | Spec JHM |
|---|---|
| Abstract | ≤ 250 words, single paragraph |
| Research Article | 7,000-10,000 words |
| Highlights | 3-5 bullets, ≤ 85 chars each |
| Graphical abstract | 531 × 1,328 px, 300+ dpi |
| Figures | Arial/Helvetica 8-12pt, 90mm (single-col) ou 190mm (double-col) |
| References | 40-60 ideal, Elsevier numbered style |
| Keywords | 4-6 |
| Submission | Elsevier Editorial Manager |
| APC (Gold OA) | ~US$4,290-4,900 |
| Acceptance rate | ~14% |

---

## 🎯 Hazard Relevance Test JHM (3 checks)

Para reactivar este track depois da NAR R2:

1. **Check 1:** substância genuinamente hazardous?
2. **Check 2:** condições ambientalmente realistas?
3. **Check 3:** hazard é central ao paper?

Aplicação ao BioRemPP:
- ✅ 384 contaminantes de 7 sources regulatórios
- ✅ Case study em óleo pesado real (Leite 2026 ou Douglas_1/2 adaptados)
- ✅ Framing hazard-first já implementado

---

## 📚 Precedentes identificados em JHM

Tool/database papers publicados em JHM que servem como modelo:

| Paper | Journal | Volume | Ano | Framing |
|---|---|---|---|---|
| **AQUA Tox** | J. Hazard. Mater. | 492, 138050 | 2025 | Web tool, QSAR, hazard-first |
| **Super-learner acute toxicity** | J. Hazard. Mater. | 480, 136311 | 2024 | ML ensemble, applicability domain |
| **q-RASAR Danio rerio** | J. Hazard. Mater. | 497, 139710 | 2025 | QSAR integration + risk assessment |

**AQUA Tox é o precedente-chave** — mesmo padrão editorial que o BioRemPP seguirá.

---

## 🔄 Workflow de retomada

Quando voltar a este track (após 27-Jan-2027):

1. Reler `00_PROJECT_CONTEXT.md` para calibrar
2. Reler os princípios editoriais acima
3. Retomar de M.4 (Data Integration Model)
4. Seguir plano estrutural das 7 subseções de Results
5. Fechar com Conclusions + Highlights + Graphical Abstract
6. Compliance pass contra JHM guidelines
7. Cover letter específico para JHM citando AQUA Tox como precedente

---

## 💾 Arquivos auxiliares deste track

Se precisar recuperar os textos aprovados:

- Abstract JHM 245 words — salvar em `/manuscript_B/abstract_jhm.md`
- Introduction 730 words — salvar em `/manuscript_B/introduction_jhm.md`
- M.1 / M.2 / M.3 — salvar cada em `/manuscript_B/methods_m1.md`, `methods_m2.md`, `methods_m3.md`

Os textos estão preservados no histórico da conversa original até 2026-12-01.

---

## ⚠️ Nota de prioridade

**Não retomar este track antes de concluir a NAR R2.** O deadline de 27-Jan-2027 é inegociável e tem precedência sobre qualquer trabalho no manuscrito B.

Após submissão NAR R2, **janela útil para retomar:** fevereiro-março 2027.

---

## 🧩 Possíveis sinergias entre os dois manuscritos

Cuidado para **não duplicar conteúdo** que possa configurar self-plagiarism:

| Elemento | Manuscrito A (NAR) | Manuscrito B (JHM) | Risco de duplicação |
|---|---|---|---|
| Methods Snakemake | Resumido | Detalhado | ⚠️ Rewrite diferente |
| Methods Compound Curation | Resumido | Detalhado | ⚠️ Rewrite diferente |
| Figuras (coverage UpSet) | Presente | Presente | ⚠️ Permitido com cross-reference |
| Case study Leite/Douglas | Presente (A tem Douglas) | Pode ter Leite | ⚠️ Separar casos |
| Introduction | Hazard framing | Hazard framing | ✅ Diferentes paper, overlap OK |

**Regra geral:** cross-cite entre os dois quando saírem. "As presented in [Silva & Agnez-Lima, NAR 2027]..." e vice-versa.
