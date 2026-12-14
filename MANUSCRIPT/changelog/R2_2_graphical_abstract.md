# R2-2 — Graphical abstract redesenhado (M19)

**Date:** 2026-12-13
**Generator:** `tools/make_graphical_abstract.py` (um comando reconstrói tudo)
**Outputs:** `figures/GA/graphical_abstract.{svg,pdf,tif}` + `_600dpi.png` para conferência

## Concern addressed

**R2-2** — *"The new graphical abstract is simple and easy to understand, but I do not think it
clearly conveys the advantages of BioRemPP. In my view, one of the strengths of BioRemPP is its
integration of existing resources for bioremediation prediction. Therefore, it should be clarified
whether the second module from the left is included in BioRemPP. Similarly, is the rightmost module
also part of BioRemPP?"*

A carta do editor torna a entrega obrigatória: *"You MUST upload a graphical abstract with your
revised manuscript."*

## Decisão de design (escolhida pelo usuário: opção B + saídas nomeadas da opção C)

Três zonas, e a fronteira é a mensagem:

```
┌ User input ┐  ┌ EXTERNAL RESOURCES — not part of BioRemPP ──────────┐
│ >Sample1   │  │ [KEGG] [ChEBI] [HADEG] [toxCSM] [9 agencies]        │
│ K00031 …   │  └──────────────────────┬──────────────────────────────┘
└─────┬──────┘                         ↓
╔═════▼═════════════════════════════════════════════════════════════════╗
║ BioRemPP web server                       compound-centric integration ║  <- barra verde
╟───────────────────────────────────────────────────────────────────────╢
║ ▪ 384 priority contaminants        │  [ Consortium design          ]   ║
║ ▪ 1,541 KEGG Orthologs             │  [ Risk prioritisation        ]   ║
║ ▪ 8 analytical modules · 56 cases  │  [ Knowledge-gap discovery    ]   ║
╚═══════════════════════════════════════════════════════════════════════╝
```

- **Pergunta 1 do revisor** (os bancos de dados, segundo painel da esquerda): são **externos**, agora
  desenhados fora da moldura, tracejados, sob um rótulo que diz que são integrados.
- **Pergunta 2** (painel mais à direita): as aplicações são **produzidas pelo BioRemPP** e estão
  dentro da moldura.
- **A força que o revisor apontou** — a integração — passa a ser o texto central da moldura, e não
  mais um painel entre quatro.

## Três não-conformidades do GA anterior, corrigidas

1. **Logo removido.** As diretrizes da NAR proíbem imagens e logos protegidos no graphical abstract;
   o exemplo que eles dão é "você pode escrever UniProt, mas não usar o logo". O GA anterior tinha o
   logo do BioRemPP no centro do terceiro painel — risco de devolução pela produção, independente do
   parecer dos revisores.
2. **"Priority Pollutants" → "priority contaminants"**, alinhando ao M1 (R3-4).
3. **Formato.** O arquivo anterior era PNG, que não consta entre os aceitos (TIF, EPS ou PDF
   editável). Agora saem PDF editável e TIFF.

## Specs NAR atendidas

| Requisito | Entregue |
|---|---|
| Aspect ratio 5:2, landscape | 510,24 × 204,09 pt = **2,500** exato |
| ≥ 127 × 50,8 mm (5 × 2 in) | **180 × 72 mm** (7,09 × 2,83 in) — largura de página inteira da NAR |
| 300–600 dpi | TIFF 4252 × 1701 px a **600 dpi** |
| Formato | **PDF editável** (vetor, Arial embutida) e **TIFF LZW** |
| Sans serif 12–16 pt | Arial **13, 14 e 15 pt** |
| Texto esparso | 13 elementos de texto (o anterior tinha ~40) |
| Sem logos | nenhum |
| Nome do arquivo | `graphical_abstract.*` |

O canvas é declarado em milímetros e o viewBox é o mesmo tamanho em pontos, de modo que **uma unidade
de usuário é um ponto na página**: `font-size="13"` no SVG é 13 pt quando a figura é reproduzida a
180 mm. A conformidade de fonte fica verificável lendo o arquivo.

**Por que 180 mm e não os 127 mm mínimos.** Na primeira versão desenhei no mínimo da NAR, e o
resultado ficou mal diagramado: com piso de 12 pt num canvas de 127 mm cabem ~42 caracteres por
linha, o texto ocupa quase toda a área e não sobra espaço para hierarquia, respiro ou alinhamento.
A 180 mm — largura de página inteira da revista, bem acima do mínimo — o mesmo corpo de 13–15 pt
ocupa proporcionalmente menos, o que permitiu barra de título, duas colunas, divisória e margens
regulares. O arquivo continua conforme: 5:2, acima do tamanho mínimo, 600 dpi e fonte dentro da
faixa.

## Pipeline técnico

Nada de Inkscape, ImageMagick ou potrace — nenhum está instalado na máquina. O que funciona:

| Etapa | Ferramenta | Nota |
|---|---|---|
| Layout e medição de texto | `pillow` (`ImageFont.getlength` sobre `arial.ttf`/`arialbd.ttf`) | o script **aborta** se qualquer texto estourar a caixa |
| SVG master | emissor próprio | legível e versionável |
| SVG → PNG/TIFF | `resvg-py` | passar `dpi=600.0`; `width=` falha com "SVG has an invalid size" |
| SVG → PDF editável | **`reportlab` direto**, backend `Pdf` com a mesma API de desenho | ver abaixo |

**Por que não `svglib`.** A versão 2.5.0 tem um bug de herança: o `font-weight` do primeiro elemento
`<text>` vaza para todos os seguintes, e o figure inteiro sai em negrito. Reproduzido em caso mínimo,
e nem o atributo `font-weight="normal"` nem `style="font-weight:normal"` contornam. A solução foi
escrever um backend ReportLab com os mesmos métodos (`rect`, `text`, `line`, `poly`, `arrow_*`), de
forma que **o mesmo código de layout** alimenta os dois formatos. Verificado: o PDF usa `ArialMT` e
`Arial-BoldMT` nos lugares certos.

`cairosvg` instala mas não importa nesta máquina (falta `libcairo-2.dll`).

## Logo vetorizado (não usado no GA, mas disponível)

`figures/GA/image.png` é raster 1024 × 1024 com fundo preto. Foi separado por máscara de cor e
vetorizado com `vtracer` para `figures/GA/build/logo_traced.svg` — **um único path**, 40 KB, fundo
transparente, fiel ao original e escalável. Não entra no graphical abstract (proibido), mas serve
para a figura de arquitetura, slides ou o site.

## Verificação

- SVG e PDF renderizados e comparados lado a lado: idênticos.
- PDF: `Rect(0, 0, 510.24, 204.09)`, proporção **2,500**, texto **vetorial e selecionável**, fontes
  `ArialMT` e `Arial-BoldMT` nos tamanhos 13, 14 e 15.
- TIFF: 4252 × 1701 px, **600 dpi**, 7,09 × 2,83 in, LZW, 0,5 MB, RGB.
- O gerador aborta com mensagem explícita se qualquer texto estourar sua caixa, se as pílulas
  externas ficarem com menos de 5 pt de respiro, ou se as colunas passarem da moldura.

---

## Layout 2.0 — rebuilt from the refactored design

A refactored graphical abstract (`figures/GA/GA_2.0.png`) was supplied with a
richer layout than the first build: a three-column reading order, three labelled
bands inside the BioRemPP frame, and a named output per application. The design
is better; the file was not. It had been composed outside this repository, with
no generator, and the type was placed by eye.

### Defects in the supplied file

| Defect | Cause |
|---|---|
| `eggNOG-mapper` ran off the left edge of the canvas | the caption of the input box was set as one line and never wrapped to the box |
| the subtitle *Compound-centric web server…* was half-covered by the title bar | the subtitle was drawn inside the header band instead of under it |
| `QSAR toxicity` and `ATSDR, EPA, IARC…` printed on top of each other | the agency list was placed in the same row as the four resource chips, in a box too narrow to hold it |
| the agency list overflowed its own box to the right | same cause |
| `USER OUTPUTS` and the right-hand box were clipped by the canvas edge | the right column was positioned past the drawing area |

### What was rebuilt

The layout was reimplemented in `tools/make_graphical_abstract.py`, which already
measured every string against the real Arial outlines for the first version.
Nothing is positioned by eye: each label is measured, shrunk until it fits its
box, or wrapped across lines, and the build aborts if a band overflows the frame.
Word wrapping now also breaks at hyphens, so a strip narrower than
`Compound-centric` no longer drags the whole band down to a smaller size — the
three band labels are computed together and share one size.

The agency list moved to a full-width chip of its own under the four resource
chips, which removes the overlap and lets the list be read. The subtitle sits
below the header bar. The input caption wraps inside its box. The three columns
and the legend are laid out from the canvas margins, so nothing is clipped.

**The `PROSPECTIVELY VALIDATED` callout was removed**, as requested. Claiming the
validation inside the graphical abstract pre-empts a result that the manuscript
reports and the reader has not yet reached, and it was the widest single element
in the bottom band; removing it let the eight module chips spread evenly across
two rows.

Outputs, all regenerated: `graphical_abstract.svg` (master),
`graphical_abstract.pdf` (editable, vector, Arial embedded),
`graphical_abstract.tif` (600 dpi, LZW) and `graphical_abstract_600dpi.png`
(4252 × 1701 px). The PDF is drawn by the same code through ReportLab and was
rasterised and compared against the SVG render: they agree.

### Type sizes — the open point

At 180 × 72 mm the build reports **4.9 pt minimum, 13 pt maximum**. The NAR
guidelines ask for 12–16 pt sans serif in the graphical abstract. Only the title
and the column headings meet that; the module captions sit at 4.9 pt and the
band captions between 5 and 7 pt.

This is a property of the design, not of the build: the 2.0 layout carries
roughly four times the text of the first version in the same 5:2 canvas, and no
arrangement makes that text 12 pt at this size. The options are to cut content —
the eight module chips and the agency list are the obvious candidates, since
both are enumerations the reader does not need in an abstract — or to accept
small type on the grounds that graphical abstracts are consumed on screen at
roughly 1000 px wide, where 4.9 pt at 180 mm renders at about 10 px and stays
legible. **Not resolved; flagged for the author's decision.**
