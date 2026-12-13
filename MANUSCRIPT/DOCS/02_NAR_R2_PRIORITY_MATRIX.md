# 02 — Matriz de Prioridade dos 11 Concerns

## 🎯 Síntese executiva

Dos **11 concerns** distribuídos nos 3 reviewers, **3 são bloqueadores de aceitação (P0)**. Resolver estes 3 primeiro destrava ~70% do caminho para aceitação.

---

## 📊 Matriz Completa de Prioridade

| ID | Reviewer | Concern (resumo) | Prioridade | Esforço | Impacto | Dados prontos? |
|---|---|---|---|---|---|---|
| **1** | R1-#1 + R3-#1 | Validação experimental prospectiva | 🔴 **P0** | **ALTO** | **DECISIVO** | ✅ Douglas_1/2 |
| **2** | R1-#2 + R2-#1 | Pathway-level completeness + compliance score transparentes | 🔴 **P0** | **MÉDIO** | **DECISIVO** | ⚠️ Precisa redefinir |
| **3** | R1-#3 | Conceptual advance não-óbvio | 🟠 **P1** | **MÉDIO** | **ALTO** | ⚠️ Reframing |
| **4** | R2-#2 | Graphical abstract clareza módulos | 🟠 **P1** | **BAIXO** | **ALTO** | ⚠️ Redesign |
| **5** | R1-#4 | Limitations vs value proposition | 🟡 **P2** | **MÉDIO** | **MÉDIO** | Reframing editorial |
| **6** | R3-#2 | Gene presence/absence + KO reasonableness | 🟡 **P2** | **BAIXO** | **MÉDIO** | Resposta científica |
| **7** | R3-#3 | Introduction P2/P3 redundantes | 🟡 **P2** | **BAIXO** | **MÉDIO** | Merge editorial |
| **8** | R3-#4 | Terminologia pollutants/compounds | 🟢 **P3** | **BAIXO** | **BAIXO** | Find-replace |
| **9** | R3-#5 | Clareza de todas as figuras | 🟢 **P3** | **MÉDIO** | **BAIXO** | Re-render |

**Convergências de solução:**
- Item 1 resolve R1-#1 + R3-#1 (2 concerns)
- Item 2 resolve R1-#2 + R2-#1 (2 concerns)

---

## 🔴 P0 — BLOQUEADORES DE ACEITAÇÃO

### 🥇 Item 1: Validação Experimental Prospectiva

**Concerns cobertos:** R1-#1, R3-#1
**Esforço:** ALTO (nova subsection + figura composta + metodologia + discussion)
**Impacto:** DECISIVO — sem isto, acceptance = 0%
**Dados disponíveis:** ✅ **Douglas_1.pdf + Douglas_2.pdf**

**Entregáveis macro:**
1. Nova subsection "Prospective Experimental Validation of BioRemPP-Guided Consortia"
2. Nova figura composta (6 painéis A-F de Douglas_2) como nova Figura 2 ou Figura 7
3. Methods: ensaios de crescimento + DCPIP + estatística
4. Results: números + significância
5. Discussion: interpretação + limites
6. **CRÍTICO:** declarar explicitamente *"designed de novo based solely on BioRemPP outputs, independently of prior published consortia"*
7. Remover todas as menções a "Leite et al., 2026 (submitted)" como evidência de validação

**Detalhamento:** ver `05_EXPERIMENTAL_DATA_DOUGLAS.md`

---

### 🥈 Item 2: Transparência de Pathway-Level Completeness

**Concerns cobertos:** R1-#2, R2-#1
**Esforço:** MÉDIO (redefinição matemática + nova visualização + atualização de interface)
**Impacto:** DECISIVO — sem isto, R1 mantém rejeição
**Dados disponíveis:** ⚠️ Precisa redefinir numerador/denominador

**Entregáveis macro:**
1. **No manuscript:**
   - Nova subsection explicitando compliance score com fórmula completa
   - Numerador: # KOs do input matched ao pathway
   - Denominador: # KOs totais do pathway no KEGG/HADEG
   - Thresholds e normalizações explícitos
   - Exemplo trabalhado (worked example) com números
2. **No web interface:**
   - Nova visualização "X of Y KOs covered" em cada pathway
   - Tooltip/disclosure em cada score com breakdown
3. **Nova figura ou Supplementary Figure** mostrando pathway coverage breakdown
4. Atualizar descrição da Figura 1D com detalhes de cálculo

---

### 🥉 Item 3: Claim "minimal consortia design" sem evidência (COBERTO por Item 1)

**Nota:** Este concern (R3-#1) já é resolvido pelo Item 1. Mantido aqui para rastreabilidade.

---

## 🟠 P1 — CRÍTICOS

### Item 4: Articular Conceptual Advance Não-Óbvio

**Concern:** R1-#3
**Esforço:** MÉDIO
**Impacto:** ALTO

**Entregáveis:**
1. Reescrever parágrafo de contribuição na Discussion
2. Identificar 2-3 inferências não-óbvias que SÓ são possíveis via BioRemPP:
   - **Opção A:** Cross-referenciar regulatory priority ↔ catabolic potential ↔ predicted toxicity simultaneamente para um único composto em uma única query
   - **Opção B:** Identificar compounds no universo regulatório que carecem de evidência funcional (knowledge gaps acionáveis)
   - **Opção C:** Pré-screening de consortium members via overlap compound-KO antes de bancada (metodologia validada pelos dados Douglas)
3. Usar o próprio case study (Douglas_1/2) como prova deste advance
4. Quantificar tempo/esforço economizado vs análise manual tradicional

---

### Item 5: Explicar Compliance Score Matemática

**Concern:** R2-#1 (já coberto parcialmente pelo Item 2)
**Esforço:** BAIXO
**Impacto:** ALTO

**Entregáveis:**
- Nova subsection em Methods: "Compliance Score Definition"
- Fórmula explícita com numerador/denominador
- Exemplo trabalhado com números
- Caveats sobre thresholds e normalizações

---

### Item 6: Redesenhar Graphical Abstract

**Concern:** R2-#2
**Esforço:** BAIXO
**Impacto:** ALTO

**Entregáveis:**
- Marcar visualmente quais módulos SÃO do BioRemPP vs resources externos
- Legenda clara: "Within BioRemPP" (highlighted) vs "External input/output"
- Workflow mostrando: Input → BioRemPP processing → Output
- Specs NAR: 5:2 landscape, 127×50mm minimum, 300-600 dpi, Arial 12-16pt
- Novo arquivo conforme [guidelines NAR](https://academic.oup.com/nar/pages/author-guidelines#section-13-6-3)

---

## 🟡 P2 — IMPORTANTES

### Item 7: Reframe Limitations vs Value Proposition

**Concern:** R1-#4
**Esforço:** MÉDIO
**Impacto:** MÉDIO

**Entregáveis:**
- Reescrever Discussion para posicionar BioRemPP como "hypothesis-generating + experimentally validated"
- Usar os dados Douglas_1/2 como evidência de que output É actionable
- Remover tensão: *"the outputs were validated by independent experiments documented here"*

---

### Item 8: Justificar Gene Presence/Absence + KO Approach

**Concern:** R3-#2
**Esforço:** BAIXO
**Impacto:** MÉDIO

**Entregáveis:**
- Adicionar parágrafo em Discussion reconhecendo complexidade
- Citar literatura mostrando que annotation-based approaches são validadas em contexto exploratório
- Posicionar como "first-pass screening" seguido de validação (que agora inclui os dados Douglas)
- Mencionar fatores adicionais (expression, environmental conditions, gene synergy) como limitações conhecidas

---

### Item 9: Consolidar Introduction P2/P3

**Concern:** R3-#3
**Esforço:** BAIXO
**Impacto:** MÉDIO

**Entregáveis:**
- Mergear os dois parágrafos em um único fluxo
- Eliminar redundância entre functions dos databases
- Manter apenas uma definição por resource

---

## 🟢 P3 — COSMÉTICOS

### Item 10: Padronizar Terminologia

**Concern:** R3-#4
**Esforço:** BAIXO
**Impacto:** BAIXO

**Entregáveis:**
- Decidir termo canônico — **recomendação: "priority contaminants"**
- Find-replace global no manuscrito:
  - "priority pollutants" → "priority contaminants"
  - "priority compounds" → "priority contaminants"
- Verificar consistência entre Abstract, Introduction, Methods, Results, Figures, Graphical Abstract

---

### Item 11: Clareza das Figuras

**Concern:** R3-#5
**Esforço:** MÉDIO (requer re-render)
**Impacto:** BAIXO

**Entregáveis:**
- Auditar todas as figuras: resolução ≥300 dpi
- Fontes Arial/Helvetica 8-12pt
- Cores WCAG-compliant
- Labels panels (A, B, C...) consistentes
- Captions self-explanatory
- Re-render das figures identificadas como low-clarity

---

## 🗓️ Sequenciamento temporal (45 dias disponíveis)

```
Semana 1-2 (13-27 Dez 2026) ──── Blocos conceituais
├─ Item 1: Validação prospectiva (principal entrega)
├─ Item 4: Articulação conceptual advance
└─ Item 9: Consolidação Introduction

Semana 3 (28 Dez - 3 Jan 2027) ──── Transparência técnica
├─ Item 2: Pathway completeness + visualização
├─ Item 5: Compliance score (sub-task de Item 2)
└─ Item 8: Gene/KO reasonableness

Semana 4 (4-10 Jan 2027) ──── Visual
├─ Item 6: Graphical abstract redesign
└─ Item 11: Figures polish

Semana 5 (11-17 Jan 2027) ──── Reframing editorial
├─ Item 7: Limitations vs value
└─ Item 10: Terminologia

Semana 6 (18-24 Jan 2027) ──── Montagem final
├─ Response letter point-by-point
├─ Changes em vermelho (consolidar)
└─ Review integral do manuscript

Semana 7 (25-27 Jan 2027) ──── Submissão + buffer
├─ Paperpal Preflight check
└─ Submit NAR R2
```

---

## 🧭 Regra de decisão por tipo de dia

- **Dia de execução profunda (focus)**: trabalhar Item 1 ou Item 2
- **Dia fragmentado (reuniões, orientações)**: trabalhar Items P2/P3 (texto incremental)
- **Dia final (polish)**: Item 11 + Paperpal

---

## 📈 Métricas de progresso (para acompanhamento)

| Métrica | Meta | Status atual |
|---|---|---|
| Concerns resolvidos | 11/11 | 0/11 |
| Bloqueadores P0 resolvidos | 3/3 | 0/3 |
| Dias restantes até deadline | 45 | 45 |
| Dias até data interna de submissão (25-Jan) | 43 | 43 |

Atualizar este status conforme progresso.

---

## ⚠️ Riscos monitorados

- [ ] **Risco de reject final**: Reviewer #1 explicitou "I see no path to acceptance without entirely new experimental data" — ⚠️ **Mitigação:** dados Douglas são exatamente isso
- [ ] **Risco de nova rodada de revisão**: scores still black box se visualização de pathway coverage não for convincente
- [ ] **Risco de conflito com Leite 2026**: evitar menção como validação
- [ ] **Risco de deadline**: 45 dias são apertados — buffer de 2 dias no final
- [ ] **Risco de co-autoria**: novos experimentos podem exigir novos co-autores (ver `07_PENDING_DECISIONS.md`)
