# 08 — Workflow de Edição no VS Code (Claude Code + Codex)

**Objetivo:** guia prático de como organizar o trabalho de edição do manuscrito R2 no VS Code com apoio de Claude Code e Codex.

---

## 🗂️ Estrutura de Diretório Sugerida

```
biorempp-nar-r2/
├── docs/                          ← esta pasta de documentação
│   ├── README.md
│   ├── 00_PROJECT_CONTEXT.md
│   ├── 01_NAR_R2_REVIEWERS_VERBATIM.md
│   ├── 02_NAR_R2_PRIORITY_MATRIX.md
│   ├── 03_NAR_R2_CHECKLIST.md
│   ├── 04_NAR_FORMATTING_GUIDELINES.md
│   ├── 05_EXPERIMENTAL_DATA_DOUGLAS.md
│   ├── 06_ESTJHM_PARALLEL_TRACK.md
│   ├── 07_PENDING_DECISIONS.md
│   └── 08_EDITING_WORKFLOW.md (este arquivo)
│
├── manuscript/
│   ├── current_R1.docx            ← base de edição (backup!)
│   ├── current_R1_BACKUP.docx     ← intocável
│   ├── R2_marked.docx             ← cópia MARCADA (red text) — WIP
│   └── R2_clean.docx              ← cópia LIMPA (gerada ao final)
│
├── experimental_data/
│   ├── EXPERIMENTAL_FIGURE.pdf
│   ├── EXPERIMENTL_EDITORIAL.docx
│   ├── raw_data/                  ← dados brutos (se tiver)
│   └── figures/
│       └── fig_prospective_validation.tiff  ← nova figura composta
│
├── figures/                       ← figuras do manuscript
│   ├── fig1_current.tiff
│   ├── fig2_current.tiff
│   ├── ...
│   └── graphical_abstract_v2.tiff ← novo graphical abstract
│
├── references/
│   ├── references.bib             ← ⚠️ se usar BibTeX
│   └── decision_NAR_R1.pdf        ← parecer original
│
├── response_letter/
│   └── response_to_reviewers.md   ← rascunho da response letter
│
├── supplementary/
│   └── (arquivos SI)
│
└── .vscode/
    ├── settings.json
    └── extensions.json
```

---

## 🛠️ Extensões VS Code Recomendadas

### Essenciais

- **vscode-office** — preview de docx/xlsx/pptx inline
- **Markdown All in One** — para os arquivos .md
- **Code Spell Checker + Portuguese + English** — ortografia

### Para trabalhar com AI

- **Claude Code** — agente principal
- **Codex** — complemento (ou GitHub Copilot alternativo)
- **Anthropic / Claude** — se tiver extensão oficial

### Para referências (se usar LaTeX/BibTeX)

- **LaTeX Workshop**
- **Citation Picker for Zotero**

---

## 🔄 Workflow Padrão por Sessão de Trabalho

### 1. Início da sessão

```
1. Abrir VS Code no diretório biorempp-nar-r2/
2. Abrir docs/03_NAR_R2_CHECKLIST.md (checklist executável)
3. Identificar item do dia (seguir matriz de prioridade)
4. Abrir manuscript/R2_marked.docx no preview (vscode-office)
5. Fazer git commit do estado atual (se usar git)
```

### 2. Durante a edição

```
Para cada item do checklist:
1. Ler contexto no doc correspondente (04, 05, etc.)
2. Preparar prompt para Claude Code com:
   - Arquivos relevantes em contexto (@docs, @manuscript)
   - Objetivo específico ("aplicar P0 item 1: nova subsection")
   - Restrições (red text, NAR guidelines)
3. Deixar Claude Code aplicar mudanças
4. Verificar no preview docx se layout está correto
5. Ajustar manualmente se necessário
6. Marcar item como done em 03_NAR_R2_CHECKLIST.md
7. Commit no git
```

### 3. Final da sessão

```
1. Daily standup entry em 03_NAR_R2_CHECKLIST.md (opcional)
2. Status update em métricas de progresso
3. Git commit + push
4. Fechar VS Code
```

---

## 🤖 Prompts Sugeridos para Claude Code

### Prompt 1: Aplicar nova subsection (Item P0 #1)

```
Preciso adicionar a nova subsection "Prospective Experimental Validation 
of BioRemPP-Guided Consortia" ao manuscript R2 do NAR.

Contexto (@-mention para Claude Code ler):
- @docs/01_NAR_R2_REVIEWERS_VERBATIM.md (concern R1-#1 verbatim)
- @docs/04_NAR_FORMATTING_GUIDELINES.md (compliance NAR)
- @docs/05_EXPERIMENTAL_DATA_DOUGLAS.md (dados + rascunho preliminar)
- @manuscript/R2_marked.docx (arquivo a editar)

Requisitos:
1. Posicionar após seção "Results" ou dentro de "Case Studies"
2. Usar red font RGB (255, 0, 0) em TODO o conteúdo novo
3. Incluir sub-headings NAR: Reagents / Biological resources / 
   Statistics / Software / Websites
4. Caption + Alt text para a nova figura
5. Remover todas as menções a "Leite 2026 submitted" como validação

Entrega:
- docx editado em manuscript/R2_marked.docx
- Changelog em changelog/item_P0_1.md
```

### Prompt 2: Terminologia global (Item P3 #9, warm-up)

```
Preciso padronizar terminologia no manuscript R2.

Contexto:
- @docs/01_NAR_R2_REVIEWERS_VERBATIM.md (concern R3-#4)
- @manuscript/R2_marked.docx

Ação:
- Decidir termo canônico: "priority contaminants" (confirmed em docs/07)
- Find-replace global com red font:
  - "priority pollutants" → "priority contaminants"
  - "priority compounds" → "priority contaminants"
- APENAS os termos MUDADOS ficam em red (não contaminar o restante)

Entrega:
- docx editado
- Lista de localizações mudadas em changelog/item_P3_9.md
```

### Prompt 3: Nova visualização pathway coverage (Item P0 #2)

```
Preciso implementar a transparência de pathway completeness que 
Reviewer #1-#2 e #2-#1 pediram.

Contexto:
- @docs/01_NAR_R2_REVIEWERS_VERBATIM.md (concerns R1-#2, R2-#1)
- @docs/05_EXPERIMENTAL_DATA_DOUGLAS.md
- @docs/07_PENDING_DECISIONS.md (DECISÃO 9: fórmula compliance score)

Dado o compliance score definido em DECISÃO 9:
1. Adicionar nova subsection em Methods: "Compliance Score Definition"
2. Fórmula matemática explícita com numerador/denominador
3. Exemplo trabalhado com números
4. Referência à nova figura ou supplementary figure com breakdown

Entrega:
- docx editado com red text
- Especificação da nova figura em figures/fig_compliance_breakdown_spec.md
```

---

## 🎨 Convenções de Red Font

### Regra de Ouro

> **Red = mudado em resposta a reviewer**
> **Preto = já estava igual na R1**

### Como Claude Code aplica red font

Usando `python-docx`:

```python
from docx import Document
from docx.shared import RGBColor

doc = Document('manuscript/R2_marked.docx')
para = doc.add_paragraph()
run = para.add_run('Novo texto em vermelho')
run.font.color.rgb = RGBColor(0xFF, 0x00, 0x00)
doc.save('manuscript/R2_marked.docx')
```

### Casos especiais

- **Novo parágrafo inteiro:** tudo em vermelho
- **Frase inserida dentro de parágrafo existente:** só a frase nova em vermelho
- **Palavra substituída:** nova palavra em vermelho (velha fica removida do docx)
- **Caption modificada:** só a parte mudada em vermelho
- **Supplementary files:** ❌ NUNCA em vermelho (regra NAR)

---

## 📸 Verificação Visual

### Durante a edição

Use `vscode-office` para preview inline:

- Confira que red font está aplicado corretamente
- Confira que layout não quebrou (tabelas, figuras)
- Confira que estilos de parágrafo não mudaram

### Antes de submeter

Abra o docx no Microsoft Word real:

- Verifique se todas as fontes estão embebidas
- Rode spell check final
- Verifique se referências ainda funcionam (field codes)
- Imprima em PDF para preview final do layout

---

## 🔁 Workflow de Geração da Clean Copy

**No final do processo, você precisa de DUAS cópias:**

1. **R2_marked.docx** (com red text) — você já tem após edições
2. **R2_clean.docx** (sem red text) — precisa ser gerada

### Script Python para gerar clean copy

```python
# gerar_clean_copy.py
from docx import Document
from docx.shared import RGBColor

marked = Document('manuscript/R2_marked.docx')
for para in marked.paragraphs:
    for run in para.runs:
        if run.font.color.rgb == RGBColor(0xFF, 0x00, 0x00):
            run.font.color.rgb = RGBColor(0x00, 0x00, 0x00)  # trocar para preto

# Mesmo tratamento para tabelas
for table in marked.tables:
    for row in table.rows:
        for cell in row.cells:
            for para in cell.paragraphs:
                for run in para.runs:
                    if run.font.color.rgb == RGBColor(0xFF, 0x00, 0x00):
                        run.font.color.rgb = RGBColor(0x00, 0x00, 0x00)

marked.save('manuscript/R2_clean.docx')
```

**Ou mais simples:** no Word nativo:

1. Abrir R2_marked.docx
2. Save As R2_clean.docx
3. Select All (Ctrl+A)
4. Font Color → Automatic (preto)
5. Save

---

## 🧪 Pre-submission Technical Check

Antes de submeter na ScholarOne:

### 1. Paperpal Preflight

NAR usa esta ferramenta — rodar antes para evitar issues formais.

### 2. Checklist visual

- [ ] Marked copy: TODAS as mudanças em vermelho corretamente
- [ ] Clean copy: sem vermelho, sem riscados, sem balões
- [ ] Response letter: endereça TODOS os 11 concerns
- [ ] Graphical abstract: 5:2 landscape, 300+ dpi, no logos
- [ ] Supplementary: zero red marks
- [ ] References: estilo NAR correto
- [ ] Code Zenodo DOI linkado

### 3. Dry-run de upload

Faça um dry-run do upload no ScholarOne (não submit final) para:

- Verificar que todos os arquivos passam no technical check
- Identificar campos obrigatórios que precisa preencher
- Confirmar que PDF gerado pelo sistema está correto

---

## 💡 Dicas Práticas

### Git commits semanticos

```bash
git commit -m "P0-1: add prospective validation subsection (Douglas_1/2 data)"
git commit -m "P0-2: formalize compliance score with explicit numerator/denominator"
git commit -m "P1-6: redesign graphical abstract — mark BioRemPP vs external modules"
git commit -m "P3-9: standardize terminology to 'priority contaminants' globally"
```

### Branches sugeridas

```
main            ← última versão estável
├─ dev-p0-1     ← trabalho em Item 1 (validação prospectiva)
├─ dev-p0-2     ← trabalho em Item 2 (pathway completeness)
├─ dev-p1-6     ← trabalho em Item 6 (graphical abstract)
└─ submit-R2    ← branch final pré-submissão
```

### Backup frequente

```bash
# Snapshot diário
cp manuscript/R2_marked.docx manuscript/R2_marked_$(date +%Y%m%d).docx
```

---

## 🧭 Fluxo Geral de Decisão

```
┌─────────────────────────────────────────────┐
│ Começar sessão do dia                       │
└──────────────────┬──────────────────────────┘
                   ↓
┌─────────────────────────────────────────────┐
│ Abrir 03_NAR_R2_CHECKLIST.md                │
│ Próximo item com [ ] (não marcado)          │
└──────────────────┬──────────────────────────┘
                   ↓
         ┌─────────┴─────────┐
         ↓                   ↓
   É P0 ou P1?          É P2 ou P3?
         │                   │
         ↓                   ↓
┌──────────────────┐  ┌──────────────────┐
│ Abrir doc        │  │ Abrir doc        │
│ específico       │  │ específico       │
│ (05, 04, 01)     │  │ (01, 04)         │
│ para contexto    │  │ para contexto    │
└────────┬─────────┘  └────────┬─────────┘
         ↓                     ↓
┌─────────────────────────────────────────────┐
│ Formular prompt para Claude Code com:       │
│ - @docs relevantes                          │
│ - @manuscript atual                         │
│ - Objetivo específico                       │
│ - Restrições (NAR, red font, ...)           │
└──────────────────┬──────────────────────────┘
                   ↓
┌─────────────────────────────────────────────┐
│ Claude Code aplica mudanças ao docx         │
└──────────────────┬──────────────────────────┘
                   ↓
┌─────────────────────────────────────────────┐
│ Verificar visualmente no vscode-office      │
│ Ajustar manualmente se necessário           │
└──────────────────┬──────────────────────────┘
                   ↓
┌─────────────────────────────────────────────┐
│ Marcar item como [x] em 03_CHECKLIST.md     │
│ Git commit com mensagem semântica           │
└─────────────────────────────────────────────┘
```

---

## 🚀 Próximo passo imediato

1. **Preencha** `07_PENDING_DECISIONS.md` com as decisões 1-5 (bloqueadores)
2. **Organize** os arquivos no diretório conforme sugerido acima
3. **Faça commit inicial** no git (se usar) para ter baseline
4. **Comece pelo warm-up** (Item P3 #9, terminologia) para validar o pipeline
5. **Passe ao Item P0 #1** (validação prospectiva) assim que o pipeline estiver testado
