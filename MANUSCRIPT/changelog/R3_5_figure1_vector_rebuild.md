# Figura 1 — reconstrução programática e vetorial

**Concern atendido:** R3-#5 (resolução e legibilidade das figuras) e requisito de
reprodutibilidade do painel.

## O que mudou

A Figura 1 deixou de ser uma montagem manual de PowerPoint (`Slide1.JPG`) e passou
a ser gerada por script. Os painéis B e C, que eram capturas raster, foram
reconstruídos como vetor.

| Painel | Antes | Agora |
|---|---|---|
| A | `A.svg` (vetor, fonte Times) | mesmo vetor, fonte normalizada para Arial |
| B | `B.png`, 3000×2000 raster | `B.svg`, redesenhado a partir dos dados |
| C | `C_PNG.png`, 1660×948 captura de tela | `C.svg`, interface redesenhada em vetor |
| D | `D.svg` (export Plotly) | mesmo vetor, fonte normalizada para Arial |
| E | `E.png`, 10171×3422 @600 dpi | mantido (raster já em 600 dpi) |

## Ferramentas

```
tools/figure1/svgkit.py        escritor de SVG + medição de texto em Arial real
tools/figure1/panel_b.py       UpSet de KOs (KEGG / HADEG / BioRemPP)
tools/figure1/panel_c.py       interface de resultados do BioRemPP
tools/figure1/make_figure1.py  compõe A–E e renderiza as saídas
```

Reconstrução completa:

```
uv run --no-project --with pillow --with resvg-py python tools/figure1/make_figure1.py
```

Cada gerador mede o texto contra as curvas reais do Arial e **aborta** se algum
rótulo ultrapassar sua caixa, de modo que um dado novo nunca produz silenciosamente
um painel com texto cortado.

## Saídas

`figures/Figure1/build/`

| Arquivo | Descrição |
|---|---|
| `figure1.svg` | mestre vetorial, autocontido (rasters embutidos como data URI) |
| `figure1.tif` | 4252×4202 px, 600 dpi, LZW — arquivo de submissão |
| `figure1.png` | pré-visualização, 600 dpi |

Dimensões finais: **180,0 × 177,9 mm** (largura de página inteira da NAR),
tipografia sans serif (Arial) em todos os painéis, 600 dpi.

## Dados do painel B

Interseções exclusivas, na ordem exibida:

| Conjuntos | KOs |
|---|---|
| BioRemPP | 1246 |
| KEGG Degradation | 181 |
| KEGG ∩ BioRemPP | 167 |
| HADEG | 142 |
| HADEG ∩ KEGG ∩ BioRemPP | 102 |
| HADEG ∩ KEGG | 67 |
| HADEG ∩ BioRemPP | 26 |

Totais derivados: BioRemPP 1541, KEGG Degradation 517, HADEG 337.

### Correção do HADEG

O painel B original (raster) rotulava a barra exclusiva do HADEG como **144**, o
que dava um total de 339 e conflitava com o `KO: 337 unique` declarado no painel A.

As contagens foram recalculadas a partir das bases de referência distribuídas com
a aplicação (`src/data/databases/hadeg_db.csv`, `kegg_degradation_db.csv`,
`biorempp_db.csv`), que são a fonte dos dois painéis:

| Conjuntos | painel original | base de dados |
|---|---|---|
| BioRemPP | 1246 | 1246 ✔ |
| KEGG Degradation | 181 | 181 ✔ |
| KEGG ∩ BioRemPP | 167 | 167 ✔ |
| **HADEG** | **144** | **142** ✘ |
| HADEG ∩ KEGG ∩ BioRemPP | 102 | 102 ✔ |
| HADEG ∩ KEGG | 67 | 67 ✔ |
| HADEG ∩ BioRemPP | 26 | 26 ✔ |

Ou seja, o erro estava no painel B, não no A: o valor correto é **142**, e com ele
o total do HADEG fecha em 142 + 102 + 67 + 26 = **337**, exatamente o que o painel
A sempre declarou. `panel_b.py` foi corrigido; `A.svg` não precisou de alteração.

`panel_b.py --verify` recalcula as sete interseções e os três totais a partir dos
CSVs e sai com código 1 em qualquer divergência:

```
uv run --no-project --with pillow python tools/figure1/panel_b.py --verify
```

Resultado atual: 10 de 10 valores conferem.

## Logo do HADEG no painel A

O card do HADEG no diagrama já continha o logo embutido, mas o data URI estava
declarado como `data:image/png` enquanto os bytes eram **JPEG**. O resvg confia no
MIME declarado, falha ao decodificar e descarta a imagem em silêncio — por isso o
logo não aparecia no painel renderizado, embora os logos do KEGG e do toxCSM
aparecessem.

O logo foi re-embutido em `A.svg` a partir de `src/assets/HADEG_LOGO.png` como PNG
real (21,5 KB, alfa achatado sobre a placa preta da marca). Backup do arquivo
anterior em `figures/Figure1/A.svg.bak`.

No mesmo passe foi corrigida a perda da família tipográfica no aninhamento: como
`nested_svg` reconstrói a tag raiz, o `font-family` do `A.svg` era descartado e o
painel caía no serif padrão do renderizador. `make_figure1.py` agora reafirma Arial
em cada painel aninhado.

## Nota

Os arquivos originais (`B.png`, `C_PNG.png`, `Slide1.JPG`) foram mantidos no
diretório para comparação; nada foi sobrescrito.

## Correção posterior: barra de cor do painel D

A escala `Compliance (%)` do painel D saía como um retângulo branco. Causa:
`svgkit.nested_svg` reescrevia referências a `id` apenas na forma `url(#id)`,
enquanto o Plotly grava o gradiente da barra de cor como `url('#id')`, com
aspas — a referência ficava pendurada após a prefixação dos ids e o retângulo
renderizava sem preenchimento. `nested_svg` agora cobre `url(#id)`, `url('#id')`,
`url("#id")`, `href="#id"` e `xlink:href="#id"`. Corrigido no rebuild; a mesma
falha afetava o painel E da Figura 2.

## Painel D: título removido, realce por consórcio e legenda própria

O painel D (*Regulatory Compliance Scorecard*) é o único da Figura 1 que nomeia
os isolados, então é o único que recebe o código de cores do consórcio — e,
por isso, a legenda fica **contida nele**, no rodapé do painel, em vez de uma
faixa que atravesse a figura inteira.

- O título interno foi removido (`relayout.strip_title`), que também devolve a
  faixa superior da `viewBox` ao gráfico. Como isso muda a proporção do painel,
  `make_figure1.py` passou a **medir** a razão de aspecto do SVG já reparado,
  em vez de usar o tamanho do export.
- Os nomes dos isolados no eixo y recebem a cor do consórcio, em negrito, pela
  mesma `colour_samples()` das Figuras 2 e 3.
- A legenda quebra em quantas linhas couberem na meia-coluna
  (`consortium.legend_rows`): aqui, duas linhas de duas entradas. A altura
  necessária é reservada dentro da caixa do painel D antes de posicionar o
  gráfico, de modo que a legenda nunca invade a área de dados.

Dimensões finais: **180,0 × 184,6 mm** (4252 × 4361 px, 600 dpi, LZW).
