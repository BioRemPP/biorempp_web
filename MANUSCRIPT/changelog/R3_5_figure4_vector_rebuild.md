# Figura 4 — recomposição programática

**Concern atendido:** R3-#5 (resolução e legibilidade das figuras). Mesmo
pipeline das Figuras [1](R3_5_figure1_vector_rebuild.md),
[2](R3_5_figure2_vector_rebuild.md) e [3](R3_5_figure3_vector_rebuild.md).

## O que mudou

Os quatro painéis já eram exports Plotly em SVG, então **não há nada redesenhado
aqui** — ao contrário das Figuras 1 e 3, onde um painel era captura de tela ou
tinha rótulos irrecuperáveis. O trabalho foi a passagem de reparo
compartilhada, o código de cores do consórcio e uma legenda única.

| Painel | Conteúdo | Tratamento |
|---|---|---|
| A | Heatmap facetado de toxicidade (composto × endpoint) | título removido, títulos de faceta limitados |
| B | Resposta genética a compostos de alto risco | título removido, isolados coloridos, fonte ×2,20 |
| C | Visualização mínima por grupo: Polyaromatic | título removido, isolados coloridos, fonte ×1,48 |
| D | Scorecard de completude por classe química | título removido, isolados coloridos, fonte ×1,99 |

## Ferramenta

```
tools/figure4/make_figure4.py
```

Reutiliza `tools/figure1/svgkit.py`, `tools/figure2/relayout.py` e
`tools/consortium.py`. Reconstrução:

```
uv run --no-project --with pillow --with numpy --with resvg-py \
    python tools/figure4/make_figure4.py
```

## Saídas

`figures/figure4/build/` — `figure4.svg` (mestre autocontido), `figure4.tif`
(4252×2884 px, 600 dpi, LZW) e `figure4.png`. Dimensões **180,0 × 122,1 mm**,
incluindo a faixa de legenda no rodapé. Layout 2×2, como no painel publicado.

## Tamanho dos rótulos

Não existe aqui um painel desenhado à mão para servir de referência, como o C da
Figura 2 ou o A da Figura 3. Em vez disso os painéis são empurrados em direção a
`TARGET_PT = 5.0` e cada um para onde o próprio espaçamento manda — o teto por
trilha de `relayout.scale_fonts`.

| Painel | fator | rótulo renderizado |
|---|---|---|
| A | ×2,00 | 2,69 pt |
| B | ×2,20 | 4,99 pt |
| C | ×1,48 | 5,11 pt |
| D | ×1,99 | 4,99 pt |

B, C e D chegam aos **5 pt** pedidos. O painel A para em 2,69 pt: são 34 nomes
de composto no eixo y e 31 endpoints rotacionados no eixo x dentro de meia
coluna; qualquer aumento além disso faz os rótulos colidirem. É densidade
herdada do export, não algo introduzido aqui.

### Correção: fator que disparava

A primeira versão deste laço pedia a cada passada a diferença até o alvo, sem
verificar se o painel havia de fato crescido. O painel A, cujas trilhas de tick
já estavam no teto, **não respondia** — mas o fator continuava sendo
multiplicado, chegando a ×37. O texto que não pertence a nenhuma trilha (títulos
de faceta, título da barra de cor) não tem teto e seguia o fator, então esses
títulos saíram gigantes, cobrindo o painel.

`build()` agora congela um painel assim que uma passada deixa de aumentar o
tamanho renderizado em pelo menos 1%, voltando ao último fator que surtiu
efeito, e há um teto absoluto de ×6.

## Correções no `relayout.py` que a Figura 4 revelou

Ambas valem para todas as figuras; 1, 2 e 3 foram reconstruídas e saíram
idênticas.

**1. Painéis facetados eram invisíveis para o posicionamento de títulos.**
`_ticks()` casava só `class="xtick"` / `"ytick"`, mas o Plotly numera os eixos
de cada faceta (`x2tick`, `x3tick`, `x4tick`). Em painéis como o A e o C da
Figura 4, os rótulos das facetas 2 em diante não entravam no cálculo de
extensão, então `place_titles()` posicionava o título do eixo sobre eles. O
padrão agora é `x\d*tick` / `y\d*tick`.

**2. Títulos de faceta sem teto.** `scale_fonts()` limita cada trilha de tick
pelo espaçamento medido, mas uma anotação não está em trilha nenhuma e recebia o
fator inteiro. Em painel facetado é justamente esse o texto que encosta no
vizinho, porque as facetas são estreitas e os títulos são palavras, não números.
`cap_annotations()` mede a largura real de cada anotação, agrupa por linha e
encolhe todas pelo pior par — uniformemente, para que os títulos de faceta
continuem do mesmo tamanho entre si.

## Realce dos isolados por consórcio

Mesma paleta global, de `tools/consortium.py`, com legenda única no rodapé.
O painel **A não participa**: é um heatmap composto × endpoint e não nomeia
isolado nenhum.

O painel **C mostra 5 dos 8 isolados** (BD117, BD127, BD161, BD54, E7) porque
plota apenas os grupos polyaromatic. `check_samples()` trata subconjunto como
legítimo e só alerta se aparecer um nome que não seja um dos oito — a verificação
anterior, de igualdade estrita, daria falso positivo aqui.

## Inserção no manuscrito

`manuscript/R2_marked.docx`, parágrafo 352: o JPEG de baixa resolução
(`image8.jpeg`) foi substituído por `figure4_r2.png`, com a largura de coluna já
em uso (159,2 mm) e altura recalculada pela proporção real — **159,2 × 108,0 mm**,
o que dá ~678 dpi efetivos. O JPEG original continua no pacote; nada foi apagado.
