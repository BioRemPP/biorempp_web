# Figura 3 — reconstrução programática e vetorial

**Concern atendido:** R3-#5 (resolução e legibilidade das figuras) e requisito de
reprodutibilidade do painel. Mesmo pipeline das
[Figura 1](R3_5_figure1_vector_rebuild.md) e
[Figura 2](R3_5_figure2_vector_rebuild.md).

## O que mudou

| Painel | Antes | Agora |
|---|---|---|
| A | `a.svg` — export Plotly, rótulos sobrepostos | `A.svg`, diagrama de cordas redesenhado em vetor |
| B | `b.svg` (export Plotly) | mesmo vetor, moldura de eixo removida, fonte normalizada |
| C | `c.svg` (export Plotly Sankey) | `C_fixed.svg`, rótulos reposicionados e podados |

Os três exports originais foram mantidos; nada foi sobrescrito.

## Ferramentas

```
tools/figure3/panel_a.py       diagrama de cordas amostra / classe de composto
tools/figure3/panel_c.py       reparo do Sankey
tools/figure3/make_figure3.py  compõe A–C e renderiza as saídas
```

Reutilizam `tools/figure1/svgkit.py` e `tools/figure2/relayout.py`.
Reconstrução completa:

```
uv run --no-project --with pillow --with numpy --with resvg-py \
    python tools/figure3/make_figure3.py
```

## Saídas

`figures/figure3/build/` — `figure3.svg` (mestre autocontido), `figure3.tif`
(4252×1203 px, 600 dpi, LZW) e `figure3.png`. Dimensões **180,0 × 50,9 mm**,
incluindo a faixa de legenda no rodapé.

## Painel A: valores vêm da fonte, não da imagem

As larguras das fitas não foram traçadas do raster. O valor de cada ligação é o
**número de registros do BioRemPP** (pares KO × composto) que uma amostra
contribui para uma classe de composto, recalculado de
`ISOLATES_GENOMES/all.txt` contra `src/data/databases/biorempp_db.csv`.

Totais por amostra (registros):

| Amostra | Registros | | Classe | Registros |
|---|---|---|---|---|
| BD127 | 1162 | | Nitrogen-containing | 1966 |
| E7 | 1116 | | Chlorinated | 1153 |
| BD54 | 1116 | | Aromatic | 1060 |
| BD120 | 1077 | | Aliphatic | 1004 |
| BD161 | 978 | | Polyaromatic | 490 |
| BD117 | 695 | | Metal | 485 |
| BD2 | 591 | | Inorganic | 329 |
| BD147 | 328 | | Sulfur-containing | 221 |
| | | | Organometallic | 185 |
| | | | Organophosphorus | 136 |
| | | | Halogenated | 27 |
| | | | Organosulfur | 7 |

Verificação contra o export do painel C:

```
uv run --no-project --with pillow python tools/figure3/panel_a.py --verify
```

Resultado atual: **20 de 20** tamanhos de nó do Sankey conferem com as bases,
com erro máximo de 0,07 px — ou seja, o modelo de dados reconstruído é o mesmo
que o aplicativo usou para gerar os exports.

### Correção do overlap de rótulos

No export original os rótulos ficavam no ponto médio do arco, então as quatro
classes pequenas (Organosulfur = 7 registros, Halogenated = 27,
Organophosphorus = 136, Organometallic = 185) se empilhavam, e os dois nomes de
amostra mais longos colidiam no topo.

A versão vetorial dá a cada rótulo um **slot radial próprio**: o texto é rodado
para apontar para fora e empurrado ao longo do anel até que nenhum par fique a
menos de uma altura de linha de distância (`spread()`), com **linha-guia** ligando
o rótulo ao arco de origem sempre que ele precisou sair do lugar. A tela é
dimensionada depois do layout, a partir da extensão real dos rótulos, o que
mantém o painel quadrado — a proporção do painel publicado.

Classes pequenas recebem um arco mínimo de 1,1° para continuarem visíveis; o
custo é retirado proporcionalmente dos arcos grandes, de modo que o anel soma
exatamente 360°.

## Painel C: rótulos para fora, cauda podada

Três reparos, aplicados a uma cópia do export:

1. **Nomes dos isolados para fora, à esquerda.** Estavam *dentro* do diagrama,
   por cima das fitas. Passaram a `text-anchor="end"` à esquerda da coluna, e a
   `viewBox` cresce para a esquerda o bastante para contê-los **no tamanho
   final de impressão** — a margem é reservada já multiplicada pelo fator de
   fonte que o compositor vai aplicar depois.
2. **Só as 5 maiores atividades enzimáticas rotuladas.** A última coluna tem
   103 nós; em escala de figura os rótulos viram uma textura cinza ilegível.
   Ficaram `monooxygenase`, `dehydrogenase`, `synthase`, `dioxygenase` e
   `reductase` — os cinco maiores nós. Os outros 98 rótulos foram omitidos; os
   nós e as fitas continuam todos lá.
3. **Coluna do meio re-espaçada.** As quatro classes menores têm nós a poucos
   pixels de distância; ao ampliar o tipo para impressão os rótulos colidiam.
   `_spread()` desloca o rótulo do centro do seu nó o mínimo necessário para
   garantir o vão — o nó, que é quem carrega a quantidade, não se move.

### Recentralização das colunas da esquerda

O Plotly alinha as colunas curtas pela base contra a coluna de 103 enzimas, o
que deixava **todo o quadrante superior esquerdo vazio**. As duas colunas da
esquerda foram deslocadas para o centro vertical.

Isso exige reescrever as fitas, não só os nós. Na gramática de path do Plotly
(`M x0,y0 C xc,y0 xc,y1 x1,y1 L x1,y1' C xc,y1' xc,y0' x0,y0'Z`) cada
extremidade aparece em posições fixas: nas ligações coluna 1 → coluna 2 ambas
as pontas deslocam; nas ligações coluna 2 → coluna 3 só a ponta esquerda. As
449 fitas foram reescritas por essa regra, e o script falha explicitamente se
algum path não casar com a gramática esperada.

## Painel B: moldura de eixo removida

A rede gene–gene é um *force layout*: x e y são coordenadas arbitrárias do
algoritmo de disposição. Os eixos, os ticks e a moldura em L não carregavam
informação e só adicionavam tinta — foram removidos, como no painel publicado.

## Realce dos isolados por consórcio

Mesma paleta global das Figuras 1 e 2, com **uma única legenda** no rodapé:

| Cor | Grupo | Isolados |
|---|---|---|
| `#1F6FB2` azul | Aliphatic consortium | BD127, E7 |
| `#C8461E` laranja-vermelho | Polyaromatic consortium | BD120, BD54 |
| `#7A4FA3` roxo | Both consortia | BD117 |
| `#5B6670` cinza | Non-degrading control | BD2, BD161, BD147 |

No painel A o realce vai além do rótulo: o **arco** de cada amostra e as
**fitas** que saem dele levam a cor do consórcio, com variação de tom dentro do
grupo (`TINT`) para que amostras do mesmo consórcio continuem distinguíveis. No
painel C o realce cobre o rótulo e o retângulo do nó.

## Equalização do tamanho dos rótulos

O painel A é desenhado aqui, então o seu corpo de letra é parâmetro livre e
serve de referência; B e C são ampliados até imprimirem no mesmo tamanho. Como
ampliar a fonte muda a `viewBox` e portanto a escala do painel, `build()` itera
três passadas, regerando `C_fixed.svg` a cada uma (a margem esquerda depende do
fator).

| Painel | fator | rótulo renderizado |
|---|---|---|
| A | — | **2,46 pt** (referência) |
| B | ×1,66 | 2,46 pt |
| C | ×1,60 | 2,46 pt |

## Pendência: tamanho de fonte abaixo do mínimo

2,46 pt segue abaixo do mínimo da revista. Com três painéis densos lado a lado
em 180 mm, é o teto sem reintroduzir overlap — e a figura publicada original
imprime ainda menor (~1,4 pt). A reconstrução vetorial pelo menos mantém o
traço nítido em qualquer zoom do PDF.

As correções reais, em ordem de eficácia:

1. **Dividir o painel em duas linhas** (A e B em cima, C ocupando a largura
   toda embaixo) levaria o tipo a cerca de 4 pt. Isso muda a proporção em
   relação à figura publicada, então ficou como decisão editorial em aberto.
2. **Mover o painel B para o material suplementar** — é o painel que menos
   depende de rótulos, e sem ele A e C ficariam bem maiores.
3. **Reexportar B com canvas menor** (ou `font.size` maior), reduzindo o fator
   que o relayout precisa aplicar.

## Correção: nome do consórcio e fonte única da paleta

A legenda dizia **"Aromatic consortium"**, mas o consórcio é o
**polyaromatic** — o arquivo de origem é
`ISOLATES_GENOMES/polyaromatic_consortium.txt`. Pior: "Aromatic" também é o
nome de uma classe de composto nas Figuras 1 e 3, então a mesma palavra
significava duas coisas na mesma figura.

A causa foi duplicação: `CONSORTIUM`, `GROUP_COLOUR`, `LEGEND`,
`colour_samples()` e `draw_legend()` estavam copiados em cada
`make_figure*.py`, e as cópias divergiram. Agora vivem em **`tools/consortium.py`**,
importado pelas três figuras; a chave interna também passou de `aromatic` para
`polyaromatic`.
