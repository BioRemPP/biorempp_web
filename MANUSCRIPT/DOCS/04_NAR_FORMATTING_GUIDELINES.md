# 04 — NAR Web Server Issue — Formatting Guidelines Compliance

**Fonte:** Author Guidelines + NAR Web Server Issue specific rules + Formatting Requirements consolidated (acessado 2026-12-13)
**Aplicação:** Manuscript A (NAR R2) — este manuscrito

---

## 🎯 Descoberta decisiva: validação prospectiva é EXIGÊNCIA oficial NAR

> **NAR Web Server Issue guidelines:**
> *"Predictive tools need validation on new data not used in training. N-fold cross-validation alone won't be considered sufficient."*

Este é um ponto de alavancagem crítico para a response letter — confirma que o Reviewer #1 estava aplicando política editorial oficial, e que os dados Douglas_1/2 atendem exatamente esta exigência.

---

## 📐 Especificações Mandatórias

### Comprimento e Estrutura

| Elemento | Especificação NAR Web Server |
|---|---|
| **Tamanho impresso típico** | 4-5 páginas impressas |
| **Abstract** | 1 parágrafo não-estruturado, **máximo 200 words** |
| **URL do servidor no Abstract** | ✅ **OBRIGATÓRIO** (exceção à regra geral de não-URLs) |
| **Key Points** | Até 3 bullets curtas (no submission form, não no manuscript) |
| **Methods antes de Results** | ✅ Obrigatório |
| **Sub-headings obrigatórios em Methods** | reagents, biological resources, statistics, software, websites |
| **Paginação** | Todas as páginas numeradas |
| **Numeração de linha** | ❌ PROIBIDA |

### Formato do manuscript (.docx)

| Parâmetro | Valor NAR |
|---|---|
| Colunas | **Coluna única** (single-column) |
| Espaçamento | **Simples** (single-spaced) |
| Fontes | **TrueType embedded** |
| Caracteres especiais | **Symbol font** |
| Template Word NAR | Encorajado (disponível no OUP library) |

### Figuras

| Parâmetro | Valor NAR |
|---|---|
| **Numeração** | Sequencial em ordem de citação |
| **Multi-panel** | Submeter como **uma imagem composta**, cada painel rotulado |
| **Caption** | Descritiva (não interpretativa), deve permitir entender painéis sem main text |
| **Alt text** | Obrigatório logo abaixo do caption, iniciar com `Alt text:` |
| **Resolução** | Alta, 300-600 dpi típico |
| **Cor** | **Liberada (color is free)** |
| **Ajustes de imagem** | Brightness/contrast/color aplicam à imagem inteira. Ajustes não-lineares (gamma) **declarados no caption** |
| **BioRender** | Precisa licença acadêmica paga + crédito linha + versão pública no BioRender |
| **Home page do servidor como figura** | ❌ **PROIBIDO** salvo se precisar ser explicada |
| **Imagens de fontes diferentes** | Agrupadas com dividing lines + declaradas no legend |

### Tabelas

| Parâmetro | Valor NAR |
|---|---|
| Formato | **Editável** (Word/Excel/PowerPoint), **NÃO imagem** |
| Posição | Embedded no texto COM caption |
| Título | Claro, curto, descritivo |
| Abreviações/símbolos | Definidos em **footnotes** da tabela |
| Unidades | Nos **headers**, não no corpo |
| Cor/shading | **Evitar** |
| Tab-spaced alignment | **Evitar** |
| Citação no texto | ✅ Toda tabela deve ser citada |

### Referências (⚠️ estilo específico NAR)

| Parâmetro | Valor NAR |
|---|---|
| **Estilo de citação** | **Sequential number** em ordem de aparição |
| **Lista de referências** | Ordem numérica (não alfabética) |
| **Múltiplas refs em um número** | ❌ **PROIBIDO** (ex: não pode `[1-3]` sob mesmo número) |
| **Page spans sob um número** | ❌ Proibido |
| **Autores (≥4)** | Primeiros 3 + "et al." |
| **Journal names** | Abbreviados em **Chemical Abstracts style** |
| **Full article titles** | ✅ Obrigatório |
| **Restriction enzyme names** | **NÃO italicizar** |
| **Não entram na lista** (só citar no texto): | Personal communications, unpublished results, submitted manuscripts, software, statistical packages, websites |
| **DOI e PubMed Central links** | Incluir quando disponíveis |
| **Zotero style** | [NAR Web Server Issue style](https://www.zotero.org/styles/nucleic-acids-research-web-server-issue) |

**Exemplo canônico NAR:**
```
Schmitt E, Panvert M, Blanquet S and Mechulam Y... Nucleic Acids Res. 1995; 23: 4793–4798.
```

**🚨 Implicação para Leite 2026 (submitted):** não pode entrar na lista de referências. Reviewer #1 já objetou a isto, portanto **remover todas as menções a Leite 2026 como evidência**.

---

## 🖼️ Graphical Abstract — Specs Técnicas

**Aplicação direta para resolver Reviewer #2:**

| Parâmetro | Valor NAR |
|---|---|
| **Aspect ratio** | **5:2** (landscape) |
| **Dimensões mínimas** | **127 × 50 mm** ou **5 × 2 in** |
| **Resolução mínima** | **300-600 dpi** |
| **Formatos aceitos** | TIF, EPS, ou editable PDF |
| **Orientação** | Landscape |
| **Fonte** | **Sans serif** (Arial recomendado), **12-16 pt** |
| **Nome do arquivo** | `graphical_abstract` |
| **Uso de texto** | **Esparso** (sparingly) |
| **Originalidade** | Obrigatória — não pode ser figura existente do paper |
| **Logos/trademarks** | ❌ Proibidos |
| **Prazo** | Due com first revision (pode vir desde a initial submission) |

**Para resolver crítica Reviewer #2:** redesenhar deixando explícito **quais módulos são do BioRemPP** (via border, background color, ou agrupador visual) vs **external inputs/outputs**.

---

## 🔴 Protocolo de Revisão (CRÍTICO para R2)

### Dois arquivos obrigatórios na resubmissão

**1. Cópia MARCADA (red copy)**
- Mudanças em resposta aos reviewers em **texto vermelho** (RGB 255, 0, 0)
- Formato: **.docx, .rtf ou LaTeX** (❌ NÃO PDF)

**2. Cópia LIMPA (clean copy)**
- Mesma versão sem marcas vermelhas
- Todas as mudanças aceitas/invisíveis
- Mesmo formato (.docx/.rtf/LaTeX)

### Regras de Marcação em Vermelho

| Regra | Status |
|---|---|
| Red text **SOMENTE** em mudanças em resposta a reviewers/editor | ✅ |
| Red text **APENAS** na marked copy, nunca na clean copy | ✅ |
| Supplementary files **NUNCA** usam red marks | ❌ Mudanças no SI descritas na response letter |
| Track Changes nativo? | Guidelines usam "red text", não exigem Track Changes. Red font simples é compliant |

### Outros Requisitos da R2

| Item | Spec |
|---|---|
| Response letter | Addressing cada comentário + lista de todas as mudanças |
| Upload R2 | PDF não aceito — só editable formats |
| Deletar arquivos antigos | Deletar cada file modificado e subir versão nova no mesmo slot |
| Source files | Formato editável nativo |
| Graphical abstract hi-res | Obrigatório no revision stage |
| Prazo recomendado | 30-60 dias (você tem até 27-Jan-2027) |

---

## 📦 Supplementary Materials

| Item | Spec |
|---|---|
| Formato | Arquivos separados, **preferencialmente PDF** |
| Typeset | ❌ **Não são typeset** — publicados como submetidos |
| Red marks | **PROIBIDOS** em SI (descrever changes na response letter) |
| Citação no main text | Toda item do SI deve ser citado |
| Declaração obrigatória | `"Supplementary Data are available at NAR Online"` quando há SI |
| Datasets grandes | Depositar em repositórios públicos |
| **Code** | **DOI versionado obrigatório** (Zenodo/Figshare). GitHub sozinho **não é suficiente** |

**Status BioRemPP:** Zenodo DOI 10.5281/zenodo.20788707 ✅ compliant. Confirmar versão atual.

---

## 🔍 Pre-submission Technical Check

NAR usa **Paperpal Preflight** (parceria com Cactus) para technical check pré-submissão.

- [ ] Rodar antes de submeter final
- [ ] Corrigir issues identificados pela ferramenta

---

## 🧪 Submissão de Dados e Padronização

### Data Deposition
- Deposit all data and code **before submission**
- FAIR-aligned framework
- Data Availability Statement obrigatório

### Novel Sequences (se aplicável)
- Depositar em EMBL, GenBank, ou DDBJ antes da submissão

### Para BioRemPP
- ✅ Zenodo DOI já existe (10.5281/zenodo.20788707)
- ✅ Source code em GitHub
- ⚠️ Verificar que Data Availability Statement está completo

---

## 🎯 Impacto Direto na Edição do Docx

### ✅ Aplicar ao editar

| Mudança | Ação técnica no docx |
|---|---|
| Red text para novos trechos | Character formatting: `RGBColor(255, 0, 0)` nos novos runs |
| Novas subsections | Heading Level + red color no título E conteúdo |
| Alt text sob cada nova caption | Parágrafo com prefixo `Alt text:` logo abaixo |
| Sub-headings obrigatórios em Methods | Garantir: reagents, biological resources, statistics, software, websites |
| Caption sem red se figura não mudou | Apenas texto modificado fica vermelho |
| Tabelas em texto editável (não imagem) | Manter tabelas nativas do Word |
| Nova figura experimental | Composite multipanel, caption + Alt text + embedded |

### ❌ NÃO fazer

| Proibição | Razão |
|---|---|
| Usar Track Changes nativo em paralelo com red font | Pode gerar conflito visual; usar apenas red font |
| Marcar supplementary em vermelho | Guideline explícita: SI não leva marcas |
| Citar Leite 2026 submitted | Reviewer #1 já objetou + NAR proíbe "submitted" na reference list |
| Deixar page numbers off | Obrigatórios |
| Usar line numbering | NAR proíbe |
| Usar home page do servidor como figura | Mostrar resultado de computação típica |
| Submeter PDF como revised manuscript | Deve ser .docx/.rtf/LaTeX |

---

## 📋 Checklist Final de Compliance NAR R2

```markdown
### Documents to submit
- [ ] Marked copy (.docx with red text)
- [ ] Clean copy (.docx no red)
- [ ] Response letter (point-by-point)
- [ ] Graphical abstract redone (5:2 ratio, 300+ dpi, sans serif 12-16pt)
- [ ] Supplementary files (PDF, no red marks)

### Manuscript formatting
- [ ] Abstract ≤ 200 words with server URL
- [ ] Single column, single spacing
- [ ] Page numbers on
- [ ] Line numbers OFF
- [ ] TrueType fonts embedded
- [ ] Methods before Results
- [ ] Methods sub-headings: reagents / biological resources / statistics / software / websites

### Figures
- [ ] Multi-panel composed as single image
- [ ] Captions descriptive (not interpretive)
- [ ] Alt text under each caption
- [ ] No server home page as a figure (unless explained)
- [ ] High-resolution files (300+ dpi)
- [ ] Image adjustments disclosed in captions if non-linear

### Tables
- [ ] Editable (not images)
- [ ] Units in headers
- [ ] No heavy color/shading
- [ ] Every table cited in text

### References
- [ ] Sequential numbers
- [ ] No grouped citations under one number
- [ ] First 3 authors + et al. (if ≥4)
- [ ] Chemical Abstracts style journal abbreviations
- [ ] Full article titles
- [ ] DOI/PMC links included
- [ ] Leite 2026 (submitted) REMOVED from reference list
- [ ] "Supplementary Data are available at NAR Online" statement included

### Supplementary
- [ ] No red marks in SI
- [ ] Changes to SI described in response letter
- [ ] Zenodo DOI linked
- [ ] Code DOI versioned (10.5281/zenodo.20788707)

### Revision-specific
- [ ] Red text: RGB (255, 0, 0)
- [ ] Red only in marked copy
- [ ] All changed files re-uploaded
- [ ] Run through Paperpal Preflight before final submit
```

---

## 🔗 Links Oficiais NAR

- [NAR Author Guidelines](https://academic.oup.com/nar/pages/author-guidelines)
- [Revision Submission (section 13-5)](https://academic.oup.com/nar/pages/author-guidelines#section-13-5)
- [Graphical Abstract Specs (section 13-6-3)](https://academic.oup.com/nar/pages/author-guidelines#section-13-6-3)
- [Open Access Charges (section 10-2-1)](https://academic.oup.com/nar/pages/author-guidelines#section-10-2-1)
- [Web Server Submission Instructions](https://dbpia.nl.go.kr/nar/pages/Submission_Webserver)
- [Zotero NAR Web Server style](https://www.zotero.org/styles/nucleic-acids-research-web-server-issue)
- [ScholarOne Manuscripts](https://mc.manuscriptcentral.com/nar)

## 📊 Estatísticas NAR (2025)

- **Impact Factor:** 15.0
- **5-Year IF:** 17.6
- **CiteScore:** 29.8
- **h5-index:** 233
- **Rank:** 14/328 Biochemistry & Molecular Biology
- **Median days submission → first decision:** 18 days
- **Median days submission → final decision:** 23 days
