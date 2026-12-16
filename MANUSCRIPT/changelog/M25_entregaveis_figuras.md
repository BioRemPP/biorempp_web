# M25 — Pacote de figuras para submissão (`ENTREGAVEIS/FIGURAS`)

**Data:** 2026-12-15
**Pedido:** reunir todas as figuras, individuais e em painel, em SVG e TIFF, e
conferir limites, margens, fontes e diretrizes da NAR.

## O que foi montado

`MANUSCRIPT/ENTREGAVEIS/FIGURAS/` com 26 TIFF e 26 masters vetoriais:

- Figuras 1–5 e graphical abstract compostos, em SVG + TIFF; PDF editável também
  para a Figura 5 e para o graphical abstract.
- Supplementary S1 e S2, em SVG + TIFF.
- `paineis_individuais/`, com os 18 painéis (Fig. 1 A–E, Fig. 2 A–F, Fig. 3 A–C,
  Fig. 4 A–D) em SVG + TIFF.
- `MANIFESTO.md`, com a procedência de cada arquivo e a auditoria completa.

Nenhum master de origem foi alterado.

## Decisões

**Os painéis individuais saem do master composto, não dos SVG soltos.** Os
arquivos em `figures/*/` ainda trazem o que veio do exportador — `Figure1/A.svg`
declara `font-family="'Times New Roman', Times, serif"` — e é o script de
composição que normaliza tipografia e layout. `tools/extract_panels.py` recorta
cada painel do composto, pareando cada caixa de posicionamento com a letra de
painel que o próprio master atribui, de modo que a letra entregue é a letra
publicada. O pareamento por proximidade foi necessário: na Figura 1, C e D não
seguem a ordem de leitura por linha.

**Figura 5 ganhou master SVG e TIFF.** Existia só como PNG a 600 dpi, rasterizado
de `EXPERIMENTAL_FIGURE.pdf`. O PDF foi reaproveitado como master editável e dele
saíram o SVG (texto em curvas) e o TIFF a 180 mm.

**Supplementary S1 e S2 vão em tamanho nativo**, 541,8 × 255,9 mm e
484,9 × 194,1 mm, e não a 180 mm: o corpo de letra nelas é 7–8 pt no espaço do
próprio arquivo e cairia a cerca de 2,5 pt se forçado à largura de página.
Suplementar é PDF separado e não está preso a essa largura.

## Auditoria (`tools/audit_figures.py`)

O script percorre cada master acumulando escala através dos `<svg>` aninhados e
dos `transform`, então o corpo relatado é o corpo no tamanho entregue.

Conforme: 180,0 mm exatos nas figuras principais e no graphical abstract; 600 dpi
e LZW em todos os TIFF; RGB; Arial nas figuras principais; graphical abstract em
2,5:1, acima do mínimo NAR.

Duas não conformidades, ambas anteriores a esta entrega:

1. **Corpo de letra nas Figuras 1–4.** A 180 mm o texto dos painéis fica entre
   1,4 e 2,7 pt (Fig. 2: 1,4 pt; Fig. 3: 2,5 pt, com um rótulo isolado a 0,7 pt;
   Fig. 1: 1,8 pt; Fig. 4: 2,3 pt), contra o mínimo NAR de cerca de 6 pt. A causa
   é estrutural: cada painel é uma captura da interface a 1200–7200 px colocada em
   célula de 50–90 mm, redução de cerca de 1:5. Figura 5 fica em 5,7 pt e o
   graphical abstract em 4,9 pt. É a Ressalva 5 do Reviewer #3, e a carta de
   resposta hoje afirma conformidade sem ressalva.
2. **Supplementary S1 e S2 em DejaVu Sans**, não Arial, com texto já convertido em
   curvas. Reexportar exige o app; não há script no repositório.

Ver `ENTREGAVEIS/FIGURAS/MANIFESTO.md` para a tabela por arquivo.

## Scripts novos

| Script | Função |
|---|---|
| `tools/extract_panels.py` | recorta os painéis individuais do master composto |
| `tools/render_panels.py` | TIFF 600 dpi LZW de cada painel, no tamanho que ele ocupa na figura |
| `tools/make_supplementary_figs.py` | masters e TIFF de S1 e S2 em tamanho nativo |
| `tools/audit_figures.py` | auditoria de largura, corpo de letra, fonte, dpi e compressão |

## Atualização (2026-12-15, mesmo dia)

A pedido, o pacote passou a ser organizado por formato:

```
FIGURAS/
├── SVG/   (9 + 18 painéis)
├── TIFF/  (8 + 18 painéis)
└── PDF/   (2)
```

`PDF/` contém apenas `Figure_5.pdf` e `Graphical_Abstract.pdf`, as duas figuras
cujo master de origem já é PDF; as demais nasceram em SVG e não foram convertidas.

`tools/extract_panels.py`, `tools/render_panels.py`,
`tools/make_supplementary_figs.py` e `tools/audit_figures.py` foram ajustados para
escrever e ler nessa estrutura, de modo que uma reexecução reproduz o pacote no
lugar certo. Auditoria reexecutada depois da mudança: mesmos resultados.
