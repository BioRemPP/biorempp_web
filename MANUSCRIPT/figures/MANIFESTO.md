# Figuras para submissão — NAR-00839-Web-S-2026.R1

Gerado em 2026-12-15. Tudo nesta pasta é cópia ou derivado dos masters em
`MANUSCRIPT/figures/` e `MANUSCRIPT/supplementary/`; nenhum arquivo de origem foi
alterado.

## Estrutura

Uma pasta por formato. Dentro de `SVG/` e `TIFF/`, os compostos ficam na raiz e os
painéis em `paineis_individuais/`; o nome do arquivo é o mesmo nas duas pastas.

```
FIGURAS/
├── SVG/                        9 masters vetoriais
│   └── paineis_individuais/    18 painéis
├── TIFF/                       8 rasters 600 dpi LZW
│   └── paineis_individuais/    18 painéis
└── PDF/                        2 masters editáveis
```

`PDF/` tem só `Figure_5.pdf` e `Graphical_Abstract.pdf`: são as duas únicas figuras
cujo master de origem já é PDF. As demais nasceram em SVG, e converter SVG para PDF
acrescentaria um passo de renderização sem ganho — a NAR aceita o vetorial como
está. Se o sistema de submissão exigir PDF para todas, dá para gerar.

## Procedência

| Arquivo | Origem |
|---|---|
| `Figure_1` | `figures/Figure1/build/figure1.*` |
| `Figure_2` | `figures/figure2/build/figure2.*` |
| `Figure_3` | `figures/figure3/build/figure3.*` |
| `Figure_4` | `figures/figure4/build/figure4.*` |
| `Figure_5` | `EXPERIMENTAL_FIGURE.pdf` (master vetorial original) |
| `Graphical_Abstract` | `figures/GA/graphical_abstract.*` |
| `Supplementary_Figure_S1` | `supplementary/uc81_aliphatic_official_style.svg` |
| `Supplementary_Figure_S2` | `supplementary/uc81_polyaromatic_official_style.svg` |
| `paineis_individuais/Figure_NX` | recortados do master composto |

Os 18 painéis individuais (Figura 1 A–E, Figura 2 A–F, Figura 3 A–C, Figura 4 A–D)
foram **recortados do master composto**, e não re-renderizados a partir dos SVG de
painel soltos em `figures/*/`. É o caminho correto: os arquivos soltos ainda trazem
o que veio do exportador — `figures/Figure1/A.svg`, por exemplo, declara
`font-family="'Times New Roman', Times, serif"` — e é o script de composição que
normaliza tipografia, cor e layout. Recortar do composto garante que cada painel
entregue seja idêntico ao que aparece na figura publicada, em Arial, com a mesma
letra de painel que o master atribui.

Reprodução: `tools/extract_panels.py` (recorte), `tools/render_panels.py` (TIFF dos
painéis), `tools/make_supplementary_figs.py` (S1/S2), `tools/audit_figures.py`
(auditoria abaixo).

## Conformidade com as diretrizes NAR

Verificado por `tools/audit_figures.py`, que percorre cada master vetorial
acumulando a escala através dos `<svg>` aninhados e dos `transform`, de modo que o
corpo de letra relatado é o corpo que o leitor vê na largura entregue.

**Em conformidade em tudo que é geometria e formato:**

| Critério | Resultado |
|---|---|
| Largura de página inteira, 180 mm | Figuras 1–5 e graphical abstract: 180,0 mm exatos |
| Resolução | Todos os TIFF a 600 dpi |
| Compressão | LZW em todos os TIFF |
| Modo de cor | RGB |
| Master vetorial | SVG para todas; PDF editável também para Figura 5 e graphical abstract |
| Fonte | Arial em todas as figuras principais e no graphical abstract |
| Proporção do graphical abstract | 180 × 72 mm = 2,5:1, acima do mínimo de 127 × 50,8 mm |
| Altura | maior é a Figura 1, 184,6 mm, dentro da caixa de página |

**Duas não conformidades, nenhuma delas introduzida por esta entrega:**

### 1. Corpo de letra abaixo do mínimo nas Figuras 1–4

Na largura de 180 mm, o texto dentro dos painéis fica assim:

| Figura | Menor corpo | O que está nesse corpo |
|---|---|---|
| Figura 1 | 1,8 pt | rótulos do heatmap do painel D |
| Figura 2 | 1,4 pt | nomes de composto nos painéis |
| Figura 3 | 2,5 pt (há um rótulo isolado a 0,7 pt) | rótulos de classe |
| Figura 4 | 2,3 pt | rótulos de endpoint do painel A |
| Figura 5 | 5,7 pt | nomes de isolado nos eixos |
| Graphical abstract | 4,9 pt | legenda secundária |

A Figura 5 é o caso brando: ela vem de um master vetorial próprio, desenhado a
284 mm de largura com Arial de 9 a 20 pt, e só fica em 5,7 pt porque é reduzida
para os 180 mm da página. Está a meio ponto do mínimo, e não a um quarto dele
como as outras. Observe ainda que no `R2_marked.docx` ela está inserida a 155 mm,
o que leva o menor corpo a 4,9 pt; subir a inserção para 180 mm já ganha quase
um ponto.

A NAR pede que nenhum letreiro fique abaixo de cerca de 6 pt no tamanho final, e
12 pt no graphical abstract. A causa é estrutural, não de exportação: cada painel
é uma captura de interface do BioRemPP a 1200–7200 px de largura, colocada em uma
célula de 50–90 mm. Figura 2, por exemplo, acomoda seis dashboards completos em
180 × 81 mm; a redução é de cerca de 1:5, e nenhum reprocessamento de arquivo
recupera isso. As letras de painel (A, B, C…), essas sim, estão a 13 pt.

Isto é exatamente a Ressalva 5 do Reviewer #3 (*clarity of all figures*). A carta
de resposta, depois da sua edição, afirma conformidade sem ressalva. Saídas
possíveis, nenhuma delas feita aqui porque muda a figura: cortar painéis para
material suplementar e deixar menos por figura; recompor os painéis críticos a
partir dos dados em vez de capturas de tela; ou ampliar os painéis densos a uma
figura inteira cada.

### 2. Supplementary S1 e S2: fonte e largura

As duas foram exportadas pelo matplotlib com **DejaVu Sans**, não Arial, e com o
texto já convertido em curvas — por isso a auditoria marca `outlined`. Texto em
curvas não é problema para submissão (elimina qualquer risco de substituição de
fonte); a família errada é desvio da diretriz, e corrigir exige reexportar pelo
app, que não tem script neste repositório.

Sobre a largura: entrego as duas no **tamanho nativo** (541,8 × 255,9 mm e
484,9 × 194,1 mm), e não a 180 mm. O corpo de letra nelas é 7–8 pt no espaço
próprio do arquivo; forçadas a 180 mm cairiam para cerca de 2,5 pt. Material
suplementar vai em PDF separado e não está preso à largura de página do artigo,
então o tamanho nativo é a escolha que preserva a legibilidade. **Atenção:** no
`supplementary_information.docx` elas estão inseridas a 160 mm de largura, ou seja,
hoje estão ilegíveis dentro do documento. Vale colocá-las em páginas em paisagem
ou como anexos de página inteira.
