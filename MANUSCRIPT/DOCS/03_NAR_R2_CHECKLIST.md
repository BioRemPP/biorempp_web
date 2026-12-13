# 03 — NAR R2 Checklist Executável

**Formato:** Checklist markdown para acompanhamento diário
**Uso:** marque `[x]` conforme completar
**Status:** 0/XX itens completados

---

## 🔴 P0 — BLOQUEADORES (devem ser resolvidos primeiro)

### 📍 Item 1: Validação Experimental Prospectiva

**Deadline interno:** 10-Jan-2027
**Localização no manuscript:** Nova subsection após "Results" ou dentro de "Case Studies"

#### Setup
- [ ] Localizar o docx da versão R1 submetida ao NAR
- [ ] Criar backup do docx original (`manuscript_R1_backup.docx`)
- [ ] Decidir posição exata da nova subsection no manuscript

#### Redação da nova subsection
- [ ] Título: "Prospective Experimental Validation of BioRemPP-Guided Consortia"
- [ ] Abertura: declarar workflow prospectivo independente
- [ ] Framing-chave: *"Candidate consortia were designed de novo based solely on BioRemPP outputs, followed by independent laboratory validation"*
- [ ] Documentar o workflow: BioRemPP query → compound-centric prioritization → isolate selection → consortium assembly → experimental test

#### Methods (sub-section embedded)
- [ ] **Reagents:** Bushnell-Haas (BH) medium, Luria-Bertani (LB) broth, DCPIP (80 μg/mL), aromatic HCs (naphthalene, phenanthrene, pyrene, toluene), aliphatic HCs (mineral oil)
- [ ] **Biological resources:** declarar origem dos 8 isolados (BD2, BD54, BD117, BD120, BD127, BD147, BD161, E7)
  - **⚠️ PENDING:** verificar origem de cada isolado — publicações anteriores ou novos?
- [ ] **Statistics:** test statístico usado, software (GraphPad Prism?), thresholds (p < 0.0001)
- [ ] **Software:** BioRemPP outputs, versões usadas
- [ ] **Websites:** URL BioRemPP referenciada
- [ ] Protocolo: pre-culture LB broth → centrifugation → BH resuspension → OD600 = 1.0 → inoculação em flasks 50 mL → 37°C, 180 rpm, 48h
- [ ] Hidrocarbonetos aromáticos: naphthalene + phenanthrene (15 mg/L each), pyrene (7 mg/L), toluene (1% v/v) + 500 μL LB
- [ ] Hidrocarbonetos alifáticos: mineral oil 1% v/v
- [ ] Consórcios: mix de volumes iguais de cell suspensions (OD600 = 1.0)
- [ ] Consórcio controle negativo: BD2+BD161+BD147 (non-degrading)
- [ ] Biodegradation assay: DCPIP reduction, final volume 500 μL (250 μL bacterial suspension + 190 μL BH medium + 50 μL DCPIP + HCs), 37°C, 180 rpm, 48h
- [ ] Medição: absorbance 609 nm after centrifugation (3,500 × g, 10 min)
- [ ] Formula: `Biodegradation (%) = [1 – (OD test / OD abiotic control)] × 100`
- [ ] Abiotic controls declarados: medium + HCs + DCPIP without bacterial inoculum

#### Results
- [ ] Biomass variation aromatic HCs (Figura painel A): isolados individuais com redução significativa (p < 0.0001)
- [ ] Aromatic consortium vs control (Figura painel B): consórcio aromático (BD120+BD54+BD117) mantém OD600 ~1.4 vs controle que cai ~0.85, p < 0.0001
- [ ] DCPIP biodegradation aromatic (Figura painel C): isolados BD161, BD54, BD117, BD120 = 50-65% biodegradação
- [ ] Biomass variation aliphatic HCs (Figura painel D): E7 e BD117 aumentam biomassa (~1.8 e ~2.8), demais variável
- [ ] Aliphatic consortium vs control (Figura painel E): consórcio alifático (BD127+E7+BD117) com sinergismo marcado, OD600 2.1 → 5.2 (p < 0.0001)
- [ ] DCPIP biodegradation aliphatic (Figura painel F): BD127, E7, BD117 individuais 60-62% biodegradação
- [ ] Nota sobre dissociação entre crescimento e atividade metabólica (DCPIP)
- [ ] Nota sobre efeito "proteção cruzada/estabilidade metabólica" do consórcio aromático

#### Discussion (dentro ou após a nova subsection)
- [ ] Interpretar sinergismo no consórcio alifático
- [ ] Interpretar resiliência no consórcio aromático
- [ ] Posicionar como proof-of-concept da capacidade preditiva do BioRemPP
- [ ] Reconhecer que validação adicional em outras matrizes seria valiosa (limites)
- [ ] Linkar com applicability domain do framework

#### Nova Figura (composta multipanel A-F)
- [ ] Alta resolução (≥300 dpi)
- [ ] Multi-panel em uma imagem composta
- [ ] Labels A, B, C, D, E, F consistentes
- [ ] Legenda estatística (*p<0.05, **p<0.01, ***p<0.001, ****p<0.0001)
- [ ] Caption descritiva com detalhes de cada painel
- [ ] Alt text obrigatório logo abaixo do caption (iniciar com "Alt text:")

#### Remoção de Leite 2026 (submitted) como validação
- [ ] Buscar todas as menções a "Leite et al., 2026" ou "Leite 2026 submitted"
- [ ] Se Leite 2026 foi publicado em J. Hazard. Mater., citar como referência publicada
- [ ] Se continua submitted, remover do reference list E das claims de validação
- [ ] Substituir pelas referências Douglas_1/2

#### Response letter — resposta a R1-#1 e R3-#1
- [ ] Rascunhar parágrafo de resposta a R1-#1 citando a nova subsection
- [ ] Rascunhar parágrafo de resposta a R3-#1 citando a mesma subsection
- [ ] Citar diretriz oficial NAR: *"Predictive tools need validation on new data not used in training"*

---

### 📍 Item 2: Pathway-Level Completeness + Compliance Score Transparente

**Deadline interno:** 15-Jan-2027
**Localização:** Methods + nova figura/supp figure + web interface

#### No manuscript
- [ ] Nova subsection em Methods: "Compliance Score Definition"
- [ ] Explicitar numerador: # KOs do input matched ao pathway alvo
- [ ] Explicitar denominador: # KOs totais do pathway no KEGG/HADEG
- [ ] Explicitar fórmula completa com símbolos matemáticos
- [ ] Exemplo trabalhado (worked example):
  - Pathway X com N KOs totais
  - Input Y com M KOs matched
  - Compliance score = (M/N) × 100 = Z%
- [ ] Thresholds explícitos (se houver): o que conta como "alto" vs "baixo"
- [ ] Normalizações: há? por tamanho de pathway?
- [ ] Caveats: sobrelap em pathways, KOs compartilhados, hierarquia

#### Nova visualização numérica/visual
- [ ] Decidir: nova Figura principal ou Supplementary Figure?
- [ ] Mostrar pathway coverage breakdown para alguns pathways exemplares
- [ ] Barras ou donut chart com fração coberta/não-coberta
- [ ] Atualizar descrição da Figura 1D com detalhes de cálculo

#### No web interface (BioRemPP DBX)
- [ ] Adicionar visualização: "X of Y KOs covered in pathway Z (%)"
- [ ] Tooltip ou disclosure para cada score
- [ ] Opcional: donut chart por pathway com KOs matched vs missing
- [ ] Deploy da nova versão + atualizar URL se mudar

#### Response letter — resposta a R1-#2 e R2-#1
- [ ] Rascunhar parágrafo citando nova visualização + fórmula explícita
- [ ] Linkar para nova figura/supp figure
- [ ] Citar alteração do web interface

---

## 🟠 P1 — CRÍTICOS

### 📍 Item 4: Conceptual Advance Articulation

**Deadline interno:** 12-Jan-2027
**Localização:** Discussion

- [ ] Rascunhar parágrafo de contribuição
- [ ] Listar 2-3 inferências não-óbvias que SÓ BioRemPP permite:
  - [ ] Inferência A: _____________________________ (preencher)
  - [ ] Inferência B: _____________________________ (preencher)
  - [ ] Inferência C: _____________________________ (preencher)
- [ ] Usar o próprio case study (Item 1) como prova
- [ ] Quantificar economia de tempo/esforço vs análise manual (se possível)
- [ ] Rascunhar resposta a R1-#3

---

### 📍 Item 6: Graphical Abstract Redesign

**Deadline interno:** 18-Jan-2027

- [ ] Decidir ferramenta (BioRender se tiver licença, ou Inkscape/Figma)
- [ ] Specs NAR:
  - [ ] Aspect ratio 5:2 landscape
  - [ ] Dimensões ≥127×50 mm
  - [ ] Resolução ≥300 dpi (600 preferível)
  - [ ] Fonte Arial 12-16 pt
  - [ ] Formato TIFF, EPS, ou editable PDF
  - [ ] Nome do arquivo: `graphical_abstract.tif` (ou .eps/.pdf)
- [ ] Design:
  - [ ] Marcar visualmente "Within BioRemPP" (box/background diferente)
  - [ ] Marcar "External inputs" (databases externas)
  - [ ] Marcar "External outputs/applications"
  - [ ] Fluxo: Input → BioRemPP processing → Output
- [ ] Rascunhar resposta a R2-#2

---

## 🟡 P2 — IMPORTANTES

### 📍 Item 7: Limitations vs Value Proposition

**Deadline interno:** 15-Jan-2027
**Localização:** Discussion

- [ ] Reescrever Discussion para posicionar como "hypothesis-generating + experimentally validated"
- [ ] Usar os dados Douglas_1/2 como prova de que output É actionable
- [ ] Remover tensão com limitations
- [ ] Rascunhar resposta a R1-#4

---

### 📍 Item 8: Gene/KO Reasonableness

**Deadline interno:** 12-Jan-2027
**Localização:** Discussion

- [ ] Rascunhar parágrafo reconhecendo complexidade
- [ ] Citar literatura mostrando annotation-based approaches válidos em screening
- [ ] Posicionar como "first-pass screening" seguido de validação
- [ ] Mencionar fatores adicionais (expression, env conditions, gene synergy) como limites
- [ ] Rascunhar resposta a R3-#2

---

### 📍 Item 9: Introduction P2/P3 Merge

**Deadline interno:** 10-Jan-2027
**Localização:** Introduction

- [ ] Localizar P2 e P3 no manuscript atual
- [ ] Identificar conteúdo redundante entre os dois
- [ ] Rascunhar versão consolidada
- [ ] Manter apenas uma definição por resource
- [ ] Fluxo lógico: contexto → gap → solução (BioRemPP)
- [ ] Rascunhar resposta a R3-#3

---

## 🟢 P3 — COSMÉTICOS

### 📍 Item 10: Terminologia

**Deadline interno:** 20-Jan-2027

- [ ] Decidir termo canônico (recomendação: **"priority contaminants"**)
- [ ] Find-replace global:
  - [ ] "priority pollutants" → "priority contaminants"
  - [ ] "priority compounds" → "priority contaminants"
- [ ] Verificar consistência em:
  - [ ] Abstract
  - [ ] Introduction
  - [ ] Methods
  - [ ] Results
  - [ ] Figures (captions)
  - [ ] Tables
  - [ ] Graphical Abstract
  - [ ] Supplementary
- [ ] Rascunhar resposta a R3-#4

---

### 📍 Item 11: Clareza das Figuras

**Deadline interno:** 22-Jan-2027

- [ ] Auditar cada figura:
  - [ ] Figura 1: resolução ≥300 dpi, fontes Arial/Helvetica 8-12pt, labels panels claros
  - [ ] Figura 2: idem
  - [ ] Figura 3: idem
  - [ ] Figura 4: idem
  - [ ] Figura 5: idem
  - [ ] Figura 6: idem
  - [ ] Figura nova do Item 1 (Douglas): idem
- [ ] Re-renderizar figuras que falhem auditoria
- [ ] Captions self-explanatory
- [ ] Alt text em todas as figuras
- [ ] Rascunhar resposta a R3-#5

---

## 📝 Response Letter — Montagem Final

**Deadline interno:** 26-Jan-2027

- [ ] Opening: agradecimento + resumo das major changes
- [ ] Formato: Reviewer comment → Our response → Changes in manuscript (com line numbers)
- [ ] Highlight: nova subsection de validação prospectiva como response central a R1-#1, R1-#3, R3-#1
- [ ] Highlight: nova visualização de pathway coverage como response a R1-#2 e R2-#1
- [ ] Highlight: novo graphical abstract como response a R2-#2
- [ ] Tom: respeitoso, assertivo onde houver dados, concessivo onde apropriado

### Estrutura sugerida
```markdown
Dear Dr Seelow,

[Opening — 1 paragraph]

Reviewer #1:
Comment 1: [verbatim]
Our response: [...]
Changes in manuscript: Section X, lines Y-Z

Comment 2: [verbatim]
...

Reviewer #2:
...

Reviewer #3:
...
```

---

## 📤 Submissão Final

**Deadline:** 27-Jan-2027 (não ultrapassar)

### Checklist pré-upload no ScholarOne
- [ ] Marked copy (.docx com mudanças em vermelho)
- [ ] Clean copy (.docx sem marcas)
- [ ] Response letter point-by-point
- [ ] Graphical abstract novo (5:2 landscape, 300+ dpi)
- [ ] Figuras em alta resolução (TIFF 300+ dpi + source vetorial)
- [ ] Supplementary materials atualizados (SEM red marks)
- [ ] Cover letter de resubmissão
- [ ] Formulário de author contributions atualizado
- [ ] CRediT inclui autores dos novos experimentos (se aplicável)
- [ ] Paperpal Preflight check rodado
- [ ] ORCID do corresponding author verificado
- [ ] Deletar arquivos antigos no slot correspondente antes de subir versões novas

### Confirmações finais
- [ ] Todos os 11 concerns respondidos no response letter
- [ ] Zero mencoes a "Leite et al., 2026 (submitted)" como validação
- [ ] Zenodo DOI linkado para code/data
- [ ] Server URL live e acessível
- [ ] Credenciais para reviewers se necessário

---

## 🎯 Métricas de progresso

Atualize conforme avançar:

```
Concerns resolvidos:     0 / 11
Bloqueadores P0:         0 / 3  (R1-#1+R3-#1, R1-#2+R2-#1)
Críticos P1:             0 / 3  (R1-#3, R2-#2, [R2-#1 em Item 2])
Importantes P2:          0 / 3  (R1-#4, R3-#2, R3-#3)
Cosméticos P3:           0 / 2  (R3-#4, R3-#5)

Dias restantes:          45 / 45
Status data interna:     43 / 43
```

---

## ⏱️ Daily Standup (opcional)

Formato sugerido para log diário:

```markdown
### 2026-12-14 (exemplo)
- Done: _____
- Doing: _____
- Blocked by: _____
- Next: _____
```
