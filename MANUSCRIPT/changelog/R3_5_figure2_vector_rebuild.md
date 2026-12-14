# Figura 2 — reconstrução programática e vetorial

**Concern atendido:** R3-#5 (resolução e legibilidade das figuras) e requisito de
reprodutibilidade do painel. Mesmo pipeline da
[Figura 1](R3_5_figure1_vector_rebuild.md).

## O que mudou

| Painel | Antes | Agora |
|---|---|---|
| A | `a.png`, 1397×972 captura de tela | `A.svg`, interface redesenhada em vetor |
| B | `b.svg` (export Plotly) | mesmo vetor, fonte normalizada para Arial |
| C | `c.svg` — **dataset errado** (ver abaixo) | `C_generated.svg`, recalculado dos genomas |
| D | `d.svg` (export Plotly) | mesmo vetor, fonte normalizada |
| E | `e_aromatic.svg` (export Plotly) | mesmo vetor, fonte normalizada |
| F | `f.svg` (export Plotly) | mesmo vetor, fonte normalizada |

## Ferramentas

```
tools/figure2/panel_a.py       tela de resultados do UC-2.1
tools/figure2/panel_c.py       heatmap de similaridade funcional
tools/figure2/make_figure2.py  compõe A–F e renderiza as saídas
```

Reutilizam `tools/figure1/svgkit.py`. Reconstrução completa:

```
uv run --no-project --with pillow --with numpy --with resvg-py \
    python tools/figure2/make_figure2.py
```

## Saídas

`figures/figure2/build/` — `figure2.svg` (mestre autocontido), `figure2.tif`
(4252×1910 px, 600 dpi, LZW) e `figure2.png`. Dimensões **180,0 × 80,9 mm**,
incluindo a faixa de legenda no rodapé.

## Painel A: valores vêm da fonte, não da imagem

As alturas das barras não foram traçadas do pixel: são o número de KOs de cada
isolado que casam com a base BioRemPP, recalculados de `ISOLATES_GENOMES/all.txt`
contra `src/data/databases/biorempp_db.csv`.

| Amostra | KOs em BioRemPP |
|---|---|
| BD127 | 233 |
| BD54 | 221 |
| E7 | 221 |
| BD120 | 217 |
| BD161 | 187 |
| BD117 | 153 |
| BD2 | 147 |
| BD147 | 77 |

BD127 = 233 coincide com o máximo do slider exibido na captura. Verificação:

```
uv run --no-project --with pillow python tools/figure2/panel_a.py --verify
```

Resultado atual: 8 de 8 valores conferem.

## Painel C: o export estava de outro dataset

`c.svg` chegou em dois estados defeituosos:

1. Inicialmente era **cópia byte a byte de `b.svg`** (o PCA) — o heatmap não
   tinha sido exportado.
2. Substituído durante este trabalho por um export real, mas do **dataset de
   exemplo**: rotulava `Aspergillus_nidulans_ani`, `Chlorella_variabilis_cvr`,
   `Pseudomonas_aeruginosa_pae` etc., enquanto A, B, D, E e F rotulam os oito
   isolados BD.

`make_figure2.py` agora detecta os dois casos e cai para `C_generated.svg`,
reportando o motivo. Também checa os rótulos de amostra de **todos** os painéis
e emite WARNING se algum divergir, de modo que um export desatualizado não entre
na figura em silêncio.

### Método do `C_generated.svg`

Cada amostra é um vetor binário de presença/ausência sobre a união dos KOs que
os oito isolados compartilham com a base BioRemPP (**424 KOs**); a célula é a
correlação de Pearson entre dois desses vetores. Paleta RdBu_r de −1 a 1, como
no original.

A estrutura é coerente com o dendrograma do painel D: BD120/BD161/BD2 formam um
bloco (0,70 / 0,53 / 0,52) e BD54 e E7 têm correlação **1,00** — compartilham
exatamente o mesmo conjunto de KOs no BioRemPP, o que também explica o empate em
221 no painel A e é coerente com serem ambos *Acinetobacter baumannii* subsp.
*oleumficedula*.

> **Se o aplicativo calcular a similaridade de outro modo**, basta reexportar o
> heatmap para os isolados BD, salvar como `c.svg` e rodar o make de novo: a
> checagem passa a aceitar o export e o arquivo gerado deixa de ser usado.

## Realce dos isolados por consórcio

Cada nome de isolado nos eixos e nas legendas internas é colorido conforme o
consórcio de que participa, em **todos** os seis painéis, com **uma única
legenda** no rodapé da figura.

| Cor | Grupo | Isolados |
|---|---|---|
| `#1F6FB2` azul | Aliphatic consortium | BD127, E7 |
| `#C8461E` laranja-vermelho | Polyaromatic consortium | BD120, BD54 |
| `#7A4FA3` roxo | Both consortia | BD117 |
| `#5B6670` cinza | Non-degrading control | BD2, BD161, BD147 |

BD117 integra **os dois** consórcios projetados, então recebeu categoria própria
em vez de ser forçado em um dos dois; isso mantém a legenda fiel à composição
descrita em Methods.

O realce é aplicado na composição, por `colour_samples()` em `make_figure2.py`,
não nos arquivos de origem: ele reescreve o `fill` de todo `<text>` cujo
conteúdo seja exatamente um nome de isolado, tanto na forma `style="fill: ..."`
(exports Plotly) quanto no atributo `fill="..."` (painéis gerados aqui), e
coloca o rótulo em negrito. Reexportar qualquer painel preserva o realce.

## Correção: barras de cor em branco

A escala de cor do painel E (`Unique KO Count`) saía **toda branca** na figura
composta, embora aparecesse corretamente ao abrir o SVG isolado.

Causa: `svgkit.nested_svg` prefixa os `id` de cada SVG aninhado para evitar
colisão, e reescrevia as referências na forma `url(#id)` — mas o Plotly grava o
gradiente da barra de cor como `url('#id')`, **com aspas**. A referência ficava
pendurada e o retângulo renderizava sem preenchimento.

`nested_svg` agora reescreve `url(#id)`, `url('#id')`, `url("#id")`, `href="#id"`
e `xlink:href="#id"`. A mesma falha atingia a barra `Compliance (%)` do painel D
da **Figura 1**, que também foi corrigida no rebuild.

## Títulos removidos e relayout dos exports Plotly

Os títulos internos (`<g class="g-gtitle">`) foram **removidos de todos os
painéis**: a informação já está na legenda da figura, e cada título consumia a
faixa superior do canvas. `tools/figure2/relayout.py` faz o reparo pós-export,
sem tocar nos arquivos de origem:

| Função | O que faz |
|---|---|
| `strip_title` | apaga o título e recorta o topo liberado da `viewBox` |
| `space_legend` | re-espaça as entradas da legenda e cresce o `rect`/`clipPath` |
| `scale_fonts` | amplia as fontes com teto por trilha de rótulos |
| `fit_legend` | alarga o fundo da legenda até a largura real do texto |
| `place_titles` | reposiciona os títulos de eixo fora dos ticks |
| `grow` | expande a `viewBox` só nos lados onde algo passou a sobrar |
| `place_colorbar_title` / `fit_colorbar_title` | sobe e, se preciso, encolhe o título da barra de cor |

`scale_fonts` limita o aumento ao espaço disponível em cada trilha
(`min(gaps)/1.25`, com folga √2 para rótulos a 45°), que é o que elimina o
overlap entre nomes vizinhos em vez de apenas empurrá-lo para a borda.

## Equalização do tamanho dos rótulos

Os eixos de **B, D, E e F** foram ampliados até o tamanho renderizado dos
rótulos de isolado do painel **C**, que serve de referência. A medida é feita no
tamanho final em pt (fonte do SVG × escala do painel na composição), não no
tamanho nominal do arquivo — por isso `label_size()`/`rendered_pt()` medem só os
`<text>` que contêm nome de isolado.

Como ampliar a fonte muda a `viewBox` (via `grow`), que muda a escala do painel,
`build()` itera: três passadas convergem.

| Painel | largura final | fator | rótulo renderizado |
|---|---|---|---|
| A | 56,0 mm | — | 2,8 pt |
| B | 42,0 mm | ×1,60 | 2,82 pt |
| C | 56,9 mm | — | **2,82 pt** (referência) |
| D | 47,2 mm | ×2,71 | 2,83 pt |
| E | 47,4 mm | ×2,67 | 2,82 pt |
| F | 60,3 mm | ×1,99 | 2,83 pt |

Antes do ajuste a dispersão era 1,1–2,5 pt entre painéis; agora os seis estão
dentro de 0,02 pt um do outro.

## Pendência: tamanho de fonte ainda abaixo do mínimo

2,8 pt é o teto do que o layout permite sem overlap: seis painéis em 180 mm de
largura não comportam fonte maior com esta densidade de rótulos. Isso é herdado
do painel original, não introduzido aqui — e a reconstrução vetorial mantém o
traço nítido em qualquer zoom do PDF —, mas segue abaixo do mínimo da revista.

Rearranjar não resolve: um layout 2×3 ocupando a página inteira (180 × 184 mm)
só leva o intervalo a cerca de 3,5 pt. A causa é a razão entre o número de
rótulos e a largura disponível.

As correções reais, em ordem de eficácia:

1. **Reduzir o conteúdo** — menos compostos no painel E (hoje ~30 nomes no eixo
   y), menos símbolos de gene no painel F.
2. **Dividir em duas figuras**, ou mover o painel A para o material suplementar.
3. **Reexportar os painéis Plotly em canvas menor** (ou com `font.size` maior),
   o que reduz o fator que `scale_fonts` precisa aplicar e deixa mais folga.

## Nota

Os arquivos originais (`a.png`, `b.svg`, `c.svg`, `d.svg`, `e_aromatic.svg`,
`f.svg`) foram mantidos no diretório; nada foi sobrescrito.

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
