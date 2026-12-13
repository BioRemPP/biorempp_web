# 09 — Material Suplementar — Specs Completas NAR

**Escopo:** formatação de figuras migradas, fórmulas matemáticas, tabelas suplementares, notes textuais, e cross-referencing do SI no main text.

**Base regulatória:** NAR Author Guidelines (seção 13-5), Web Server Issue specific rules, consolidado 2026-12-13.

---

## 🎯 Regras-de-ouro do SI em NAR (ler primeiro)

| Regra                                    | Status                                                            |
| ---------------------------------------- | ----------------------------------------------------------------- |
| Formato preferencial                     | **PDF**                                                     |
| SI é typeset?                           | ❌ **NÃO** — publicado como submetido                     |
| Red marks em SI?                         | ❌ **PROIBIDOS** — mudanças descritas na response letter  |
| Tudo do SI deve ser citado no main text? | ✅ **Obrigatório**                                         |
| Declaração obrigatória no main text   | `"Supplementary Data are available at NAR Online"`              |
| Datasets grandes                         | Depositar em repositório público (Zenodo/Figshare)              |
| Code                                     | **DOI versionado obrigatório** (GitHub sozinho não basta) |

**🚨 Implicação direta:** como SI não leva red marks, **toda mudança feita no SI entre R1 e R2 vai ser descrita na response letter** (e não visualmente marcada no arquivo).

---

## 📁 Estrutura de arquivos SI recomendada

```
supplementary/
├── supplementary_information.pdf        ← arquivo principal consolidado
├── supplementary_data_01_isolate_metadata.xlsx  ← se tiver tabela grande
├── supplementary_data_02_full_ko_list.csv       ← se tiver dataset
└── sources/                             ← fontes editáveis (opcional)
    ├── supplementary_information.docx
    └── figures_source/
        ├── fig_S1_snakemake_dag.svg
        ├── fig_S2_compliance_breakdown.svg
        └── ...
```

**Convenções de nomenclatura NAR:**

- Figuras: `Figure S1`, `Figure S2`, ...
- Tabelas: `Table S1`, `Table S2`, ...
- Equações: `Equation S1`, `Equation S2`, ...
- Notes: `Note S1`, `Note S2`, ...

---


## 🔢 Formatação de Fórmulas Matemáticas

**Contexto crítico:** você vai escrever fórmulas em resposta à:

- **R1-#2 + R2-#1:** compliance score e pathway completeness opacos
- **R3-#2:** reasonableness do gene presence/absence + KO (pode precisar de fórmulas de agregação)
- **Use cases (UC1-UC8):** lógica de query pode precisar de notação formal

### Opção A — Fórmulas no main text (recomendada para 1-2 principais)

**Use quando:**

- Fórmula central ao argumento
- Resumida e autocontida
- Pode ser lida sem detalhes adicionais

**Exemplo — Compliance Score:**

```
Compliance Score (CS) for pathway P given a KO set K:

        | K ∩ KO(P) |
CS(P,K) = ─────────── × 100
          | KO(P) |

where KO(P) is the set of KOs annotated in pathway P
in the reference database (KEGG or HADEG),
and K is the input KO set under evaluation.
```

### Opção B — Fórmulas no SI com derivações completas (recomendada para o resto)

**Use quando:**

- Derivações matemáticas longas
- Múltiplas variantes/edge cases
- Pseudocódigo extensivo
- Casos de uso UC1-UC8 em notação formal

### Como escrever fórmulas em .docx (Word)

**Opções técnicas (em ordem de qualidade):**

1. **MS Equation Editor** (Insert → Equation) — ⭐ RECOMENDADO

   - Renderiza nativamente no Word
   - Exporta corretamente para PDF
   - Editável pelo usuário
   - Compatible com padrão Office Math (OOXML)
2. **LaTeX inline convertido via Unicode Math** — se tiver habilidade LaTeX

   - Usar notação `\frac{...}{...}`, `\sum_{...}`, `\int`, etc.
   - No Word recente: digitar LaTeX + Space para converter
3. **Imagens de equações renderizadas** — último recurso

   - Use só se nenhuma das opções acima funcionar
   - Resolução ≥ 300 dpi
   - PNG transparente preferido

### Notation standards (NAR)

NAR não impõe convenção rígida, mas por norma científica:

| Elemento                 | Convenção                                        |
| ------------------------ | -------------------------------------------------- |
| Variáveis               | Itálico (ex: *x*, *K*, *P*)                 |
| Vetores                  | Negrito itálico (ex: ***v***)             |
| Conjuntos                | Maiúscula (ex: K, KO(P))                          |
| Operadores               | Reto normal (ex: ×, ÷, ∑, ∏, ∪, ∩)           |
| Funções                | Reto normal (ex: log, sin, max)                    |
| Numeração de equação | Alinhada à direita com parênteses (ex: `(S1)`) |

### Template de bloco de equação

```markdown
### Equation S1 — Compliance Score Definition

Given a biodegradation pathway P annotated with a reference set of 
KEGG Orthology identifiers KO(P), and an input set K of KOs (derived 
from genome, metagenome, or transcriptome annotation), the Compliance 
Score (CS) is defined as:

┌──────────────────────────────────────────┐
│                                          │
│                |K ∩ KO(P)|               │
│   CS(P, K) = ────────────── × 100     (S1)
│                 |KO(P)|                  │
│                                          │
└──────────────────────────────────────────┘

where:
- |·| denotes set cardinality
- K ∩ KO(P) is the intersection between the input KO set and the 
  reference KO set for pathway P
- The score ranges from 0 to 100, representing the percentage of 
  pathway-annotated KOs recovered in the input

Worked example:
Pathway P (KEGG map00624, Polycyclic aromatic hydrocarbon degradation)
has |KO(P)| = 43 annotated KOs in KEGG Release 118.0+. Given an input 
K that matches 17 of these 43 KOs, the Compliance Score is:

   CS = (17 / 43) × 100 = 39.5%

This value indicates that the input covers 39.5% of the reference 
pathway annotation, which is interpreted as a partial coverage. 
Threshold interpretation is provided in Note S1.
```

### Para os Use Cases UC1-UC8

Cada UC pode ter sua própria fórmula/pseudocódigo no SI. Template:

```markdown
### Note S2 — Use Case Query Logic

**UC1 — Compound Ranking by Functional Coverage**

Input: compound_class (optional), regulatory_source (optional)
Output: ordered list of compounds by ko_count

Query logic:
    rank(c) = |KO(c)|, for each compound c in filtered set
    sort descending by rank(c)
    tiebreaker: lexicographic order of cpd_id

Formal expression:
       ∀ c ∈ C_filtered:
          score(c) = |{ ko : (c, ko) ∈ compound_ko_table }|

       ranked = sort(C_filtered, key=score, descending=True)

Interpretation: higher score indicates broader functional 
annotation coverage within the integrated database. This does not 
reflect catalytic activity or biodegradation performance.

---

**UC2 — Toxicity Ranking**
[... repetir estrutura ...]
```

---

## 📊 Tabelas Suplementares

### Quando criar Table S1, S2...

- Full lists que seriam disruptivas no main text (ex: todos os 384 compostos, todos os 1,543 KOs)
- Metadata extensiva (ex: origem e caracterização dos 8 isolados Douglas_1/2)
- Validation reports (ex: Great Expectations output completo)
- Statistical test outputs completos

### Formato recomendado

| Elemento               | Spec NAR                                      |
| ---------------------- | --------------------------------------------- |
| Formato                | Editable (não image)                         |
| Posição              | Dentro do PDF do SI OU arquivo .xlsx separado |
| Headers                | Units nos headers, não no body               |
| Footnotes              | Para abreviações e símbolos                |
| Color/shading          | Evitar                                        |
| Citação no main text | ✅ Toda tabela SI deve ser citada             |

### Para o manuscript R2 — tabelas SI sugeridas

| Tabela             | Conteúdo                                                                                                                    |
| ------------------ | ---------------------------------------------------------------------------------------------------------------------------- |
| **Table S1** | Isolate metadata — origem, publicação prévia, GenBank accession, independência dos dados BioRemPP (CRÍTICO para R1-#1) |
| **Table S2** | Full list dos 384 priority contaminants com CAS, ChEBI, source codes                                                         |
| **Table S3** | Validation report completo (Great Expectations checkpoints, null reconciliation)                                             |
| **Table S4** | Statistical test outputs completos para Douglas_1/2 (ANOVA/t-test tables)                                                    |
| **Table S5** | Compliance score worked examples adicionais (3-5 compounds exemplo)                                                          |

---

## 📝 Supplementary Notes (textuais)

Use quando precisa de prosa explanatória extensa que não cabe no main text:

| Note              | Conteúdo sugerido                                                                                              |
| ----------------- | --------------------------------------------------------------------------------------------------------------- |
| **Note S1** | Compliance Score — thresholds de interpretação (alto/médio/baixo), edge cases, limitations                  |
| **Note S2** | Use Case Query Logic — fórmulas e pseudocódigo UC1-UC8                                                       |
| **Note S3** | KEGG ↔ HADEG integration — detalhes técnicos de merge, duplicates handling                                   |
| **Note S4** | Applicability domain QSAR (toxCSM) — detalhes dos 14 compounds (3.6%) fora do domínio                         |
| **Note S5** | Prospective validation — protocolo experimental completo com detalhes de reagents, BH medium composition, etc. |

---

## 🔗 Cross-Referencing SI ↔ Main Text

### Regras

1. **Toda citação de item SI** no main text deve usar prefixo "Supplementary":

   - `Supplementary Figure S1`
   - `Supplementary Table S2`
   - `Supplementary Note S3`
   - `Supplementary Equation S4`
   - OU abreviação: `Fig. S1`, `Table S2`, etc.
2. **Declaração obrigatória** no main text (geralmente ao final de Methods ou início de Results):

   > *"Supplementary Data are available at NAR Online."*
   >
3. **Red font para novas cross-references** (R2 marked copy):

   - Se uma figura antes era `Figure 1` e agora é `Figure S1`, a mudança `Figure 1 → Supplementary Figure S1` vai em vermelho

### Exemplo de parágrafo com cross-ref

**Main text (R2 marked):**

> *"The pipeline comprises ten processing stages executed in dependency order (**Supplementary Figure S1**). The compliance score for each pathway is defined as the ratio of input KOs matched to the total annotated KOs in the pathway reference set (Equation 1, with extended derivation in **Supplementary Note S1**). Worked examples for five representative pathways are provided in **Supplementary Table S5**."*

---

## 📋 Supplementary Information — Estrutura Sugerida para R2 (NAO CANONICA)

### Índice (table of contents do SI)

```markdown
Supplementary Information
=========================

Supplementary Equations
-----------------------
Equation S1. Compliance Score Definition
Equation S2. Pathway Completeness Metric
Equation S3. Multi-source overlap aggregation
[... additional as needed ...]

Supplementary References
------------------------
[Numbered list — same NAR style as main text]
```

---

## 🧮 Plano de Fórmulas para R2 (resolver R1-#2 + R2-#1)

Aqui o detalhamento das fórmulas que você precisa escrever (base do que Reviewer #1 + Reviewer #2 pediram):

### Fórmula 1 — Compliance Score (principal)

**Localização:** Equação principal (1) no main text + Note S1 no SI

```
            |K ∩ KO(P)|
CS(P, K) = ─────────── × 100
             |KO(P)|
```

### Fórmula 2 — Pathway Completeness (variante com normalização)

**Localização:** Equation S1 no SI

```
PC(P, K) = f(CS(P, K), size(P), avg_ks_in_corpus)
```

Onde `f` é uma normalização para corrigir viés por tamanho de pathway. **⚠️ você precisa definir a função exata se existir normalização.**

### Fórmula 3 — Score agregado por organismo/consortium

**Localização:** Equation S2 no SI (se aplicável aos UCs)

```
Organism Score = max over P of CS(P, K_organism)
Consortium Score = ∪ over organisms of unique KO contributions
```

### Fórmula 4 — Toxicity aggregation por categoria

**Localização:** Equation S3 no SI

```
Toxicity Category Score = aggregate over 31 endpoints
                          weighted by category membership
```

---

## 📸 Figuras Suplementares — specs técnicas

### Para todas as figuras SI

| Spec        | Valor                                           |
| ----------- | ----------------------------------------------- |
| Resolução | ≥ 300 dpi (600 preferível)                    |
| Formato     | TIFF, EPS, PDF embedded, ou PNG hi-res          |
| Fontes      | Arial/Helvetica 8-12pt (consistência com main) |
| Multi-panel | Composite image com labels A, B, C...           |
| Caption     | Extensa permitida (sem limite rígido)          |
| Alt text    | ✅ Obrigatório                                 |
| Cor         | Liberada                                        |

### Para a Figura S1 (Snakemake DAG) especificamente

Se mover a Figura 1 atual para Supplementary:

- Pode ganhar mais detalhes (não precisa economizar espaço)
- Expandir legenda para explicar cada stage detalhadamente
- Pode incluir fluxo de validação como sub-painel
- Mencionar versões de software usadas

---

## ❌ Erros Comuns a Evitar no SI

| Erro                                                                       | Consequência                                   |
| -------------------------------------------------------------------------- | ----------------------------------------------- |
| Red marks no SI                                                            | ❌ **Violação direta da guideline NAR** |
| SI com page numbers do main text                                           | Causa confusão — resetar numeração          |
| Citar item SI no main text sem o prefixo "Supplementary"                   | Perde rastreabilidade                           |
| Esquecer declaração `"Supplementary Data are available at NAR Online"` | Pode causar flag no technical check             |
| Incluir item SI que nunca é citado no main text                           | Potencial rejeição editorial                  |
| Tabelas como imagens em vez de editáveis                                  | Difícil acessibilidade e indexação           |
| Fórmulas como screenshots sem fonte editável                             | Renderização pode falhar                      |
| Datasets grandes diretamente no PDF                                        | Usar Zenodo/Figshare com DOI                    |
| Esquecer de linkar Zenodo DOI                                              | Falha de reproducibility                        |

---

## 🔁 Workflow de Preparação do SI

### Etapa 1 — Inventory

- [ ] Listar todas as figuras atuais do main text
- [ ] Marcar quais migrar para SI
- [ ] Listar todas as novas fórmulas a escrever
- [ ] Listar todas as novas tabelas a criar
- [ ] Listar todas as notes textuais necessárias

### Etapa 2 — Renumeração

- [ ] Renumerar figuras do main text após migração
- [ ] Criar numeração nova para itens SI (S1, S2, ...)
- [ ] Atualizar TODAS as cross-references no main text

### Etapa 3 — Montagem do SI

- [ ] Criar `supplementary_information.docx` (fonte editável)
- [ ] Inserir figuras com captions + alt text
- [ ] Inserir tabelas editáveis
- [ ] Inserir fórmulas (Equation Editor)
- [ ] Inserir notes textuais
- [ ] Inserir TOC com links internos
- [ ] Exportar para PDF final: `supplementary_information.pdf`

### Etapa 4 — Verificação

- [ ] Rodar checklist pré-submissão (próxima seção)
- [ ] Confirmar que SI não tem red marks
- [ ] Verificar que TODO item SI é citado no main text
- [ ] Confirmar Zenodo DOI linkado

### Etapa 5 — Response letter

- [ ] Descrever mudanças no SI entre R1 e R2 (já que não há red marks)
- [ ] Citar nova Figure S1, Table S1, etc. como responses a reviewers

---

## ✅ Checklist Pré-Submissão do SI

```markdown
### Formato
- [ ] PDF gerado (main file)
- [ ] Fontes embedded
- [ ] Imagens ≥300 dpi
- [ ] Sem red marks em nenhum lugar
- [ ] TOC com items numerados (S1, S2, ...)

### Cross-references
- [ ] Toda figura S1, S2... é citada no main text
- [ ] Toda tabela S1, S2... é citada no main text
- [ ] Toda note S1, S2... é citada no main text
- [ ] Toda equação S1, S2... é citada no main text
- [ ] Declaração "Supplementary Data are available at NAR Online" no main text

### Conteúdo específico R2
- [ ] Figure S1: Snakemake DAG (migrada do main)
- [ ] Figure S2+: outras migrações decididas
- [ ] Table S1: Isolate metadata com declaração de independência
- [ ] Note S1: Compliance score thresholds
- [ ] Note S2: Use case query logic
- [ ] Note S5: Extended protocol prospective validation
- [ ] Equation S1: Compliance Score (derivação completa)
- [ ] Equation S2+: pathway completeness variants

### Formulas
- [ ] Equation Editor usado (não screenshots)
- [ ] Notation consistente (itálico para variáveis, reto para operadores)
- [ ] Numeração (S1), (S2) alinhada à direita
- [ ] Worked examples incluídos

### Data & Code
- [ ] Zenodo DOI linkado (10.5281/zenodo.20788707)
- [ ] GitHub URL mencionado
- [ ] Dataset grande em repositório, não no PDF

### Technical
- [ ] PDF < 10 MB (se possível) para upload rápido
- [ ] Nome do arquivo: supplementary_information.pdf
- [ ] Sem senhas ou proteções
- [ ] Testado em viewers diferentes (Adobe Reader, browser)
```

---

## 💡 Dica Final

**SI bem feito é diferencial editorial.** Reviewer #1 e Reviewer #2 criticaram OPACIDADE. Um SI com:

- Compliance score formalmente definido com worked examples
- Note explicando thresholds
- Table com stats breakdown dos experimentos Douglas
- Figure com breakdown visual de pathway coverage

...sinaliza rigor científico e **antecipa perguntas futuras**. Isso vira ponto a favor na re-review.
