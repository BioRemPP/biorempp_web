# Racional de seleção dos isolados (M20) e ajuste de redação nos Resultados (M21)

**Date:** 2026-12-13
**Files edited:** `manuscript/R2_marked.docx` (vermelho) e `supplementary/supplementary_information.docx` (sem marcação)
**Source:** `ISOLATES_GENOMES/isolate_selection_rationale.md`, `genomas_to_annotate/cons_model/technical_consortia_selection_report CURADO.tex`

## Concern addressed

**R1-1** e **R3-1** — a validação prospectiva precisa explicar **por que estes oito isolados e não
outros**. O parágrafo anterior resolvia isso em três frases genéricas ("compound-centric queries…
members were then combined so that annotated functions complemented one another"), que não dizem
nada sobre critério de elegibilidade, limite de tamanho, desempate ou escopo do controle.

## O que foi feito

O parágrafo de abertura da subseção `Prospective Experimental Validation of BioRemPP-Guided
Consortia` (inserido na rodada P0-1) foi **substituído por dois parágrafos**. Como o parágrafo
removido era texto meu da própria R2, o diff contra o `R1_BACKUP.docx` continua **0 deletado**.

### Parágrafo 1 — como os consórcios foram montados

Registra, em ordem:

1. composição derivada de saídas do BioRemPP e **fixada antes dos ensaios de consórcio**;
2. universo de **68 genomas** anotados com KOs;
3. **filtro de elegibilidade**: perfil anotado na classe química Metal, como proxy de persistência
   sob coexposição a metais e hidrocarbonetos — com a ressalva explícita de que **não implica
   degradação de metais**;
4. consultas centradas em compostos para delimitar os KOs dos alvos alifáticos e poliaromáticos;
5. agrupamento em **guildas funcionais** (isolados com perfil de compostos idêntico), de modo que a
   complementaridade seja avaliada entre guildas e não entre inventários redundantes;
6. execução do **procedimento de cobertura do UC-8.1** por classe-alvo, acrescentando guildas por
   ganho marginal de compostos cobertos, com remissão à **Supplementary Figure S1**;
7. **limite de três isolados** por consórcio;
8. **remoção deliberada dos inventários dominantes** (BD163 no eixo alifático, BD61 no
   poliaromático), mantidos no universo de comparação;
9. **desempate**: resultados de triagem de transferência de elétrons já disponíveis foram
   consultados **somente depois** de rodado o procedimento, e **somente** para desempatar candidatos
   de cobertura equivalente — resposta a petróleo leve no eixo alifático, a petróleo pesado no
   poliaromático;
10. composições resultantes, com **BD117 compartilhado** pelos dois consórcios;
11. declaração de que a cobertura é uma **solução gulosa**, não um ótimo combinatório.

### Parágrafo 2 — escopo do controle

Declara que "non-degrading" é **específico da anotação**: os isolados do controle não são
biologicamente inertes, e os próprios ensaios registram atividade de transferência de elétrons para
eles. O controle é a referência sob condições idênticas, não uma alegação de inatividade metabólica.
Isso também protege o manuscrito contra a leitura de que o controle teria sido escolhido para
produzir o contraste desejado.

### M21 — ajuste de redação nos Resultados

O parágrafo de resultados dizia *"composition was derived from BioRemPP outputs **alone**"*. Como a
triagem prévia foi consultada no desempate, "alone" deixaria de ser exato; passou a
*"derived from BioRemPP outputs and fixed in advance"*. A ordem dos fatos — procedimento primeiro,
desempate depois — fica declarada nos Métodos, o que afasta a leitura de circularidade.

## Material suplementar

`supplementary/supplementary_information.docx` ganhou, ao fim do Supplementary Note S1, uma seção
**Supplementary Figures** com:

- um parágrafo de introdução comum, que define guilda, explica a leitura dos painéis (cada painel é
  uma guilda; colunas são os isolados da guilda, linhas são os compostos da classe, um ponto marca
  associação anotada), declara o universo (48 isolados e 20 guildas candidatas por classe, após
  remover os três isolados do controle), explica o asterisco e avisa que a cor é **contagem de KOs**,
  não expressão, atividade enzimática nem remoção demonstrada;
- **Supplementary Figure S1** — eixo alifático: 6 guildas / 10 isolados cobrem os 59 compostos da
  classe; E7 (Group 1) e BD117 (Group 14) estão na cobertura, e a guilda de BD127 (Group 7) é o
  sétimo painel, fora dela;
- **Supplementary Figure S2** — eixo poliaromático: 4 guildas / 6 isolados cobrem os 44 compostos;
  apenas BD117 (Group 4) está na cobertura, e as guildas de BD54 (Group 1) e BD120 (Group 5) são
  painéis adicionais, fora dela. A legenda declara explicitamente que **nenhum dos dois consórcios é
  apresentado como a cobertura mínima da sua classe**, porque os membros também tinham de satisfazer
  o filtro de elegibilidade e o limite de três, e porque a cobertura é solução gulosa;
- **alt text** para cada figura, seguindo a mesma convenção das figuras do corpo.

As imagens embutidas foram **rasterizadas a partir dos próprios SVG** com `resvg` a 300 dpi
(6399 × 3023 px e 5727 × 2292 px), e conferidas contra os PNG de origem: idênticas. As versões
vetoriais `uc81_aliphatic_official_style.svg` e `uc81_polyaromatic_official_style.svg` ficam em
`supplementary/` para serem submetidas como arquivos suplementares à parte, e são citadas nominalmente
no parágrafo de introdução das figuras.

No corpo do manuscrito a remissão passou a ser: *"…adding guilds in order of marginal gain in covered
compounds, and the guild structure in which the consortia were composed is shown in Supplementary
Figures S1 and S2."* A formulação é deliberada: as figuras mostram a **estrutura de guildas em que os
consórcios foram compostos**, e não uma alegação de que os trios sejam a solução de cobertura.

Conforme a convenção da cópia marcada, **o suplementar não leva vermelho**: `tools/docx_insert_plain.py`
foi escrito para isso (mesmo formato de spec do `docx_insert.py`, sem cor e com templates de estilo
nomeados no próprio spec, já que os do manuscrito são fixos).

## Pontos de exatidão resolvidos na redação

- **Sem algoritmo inventado.** O texto não atribui função-objetivo nem limiar de KO, e declara a
  cobertura como solução gulosa.
- **Filtro Metal.** Escrito como proxy de persistência sob coexposição, com negação explícita de
  degradação de metais — a leitura errada era fácil.
- **BD158 não aparece.** O relatório técnico curado propõe o poliaromático como BD120+BD158+BD117 e
  controle BD2+BD161; a bancada usou BD54 e incluiu BD147. O manuscrito segue a bancada, que é o
  registro experimental efetivo.
- **Números de cobertura omitidos.** Os 59 compostos alifáticos e 44 poliaromáticos vêm da
  reexecução posterior do UC-8.1 para contextualizar os isolados de bancada; naquela execução as
  guildas de BD127, BD120 e BD54 ficaram fora da cobertura global selecionada. Citá-los como se
  tivessem guiado a escolha seria falso, então ficaram só na legenda da figura suplementar, no
  escopo correto.

## Verificação

- Diff de parágrafos `R1_BACKUP.docx` vs `R2_marked.docx`: **22 inseridos, 0 deletados**.
- `testzip()` → `None`; `anchors: 0`; `drawings: 5`; `tblpPr: 0`.
- Comentários: 22 referências, 22 `commentRangeStart`, 22 `commentRangeEnd`, 22 `w:comment`, ids
  coincidentes.
- "Supplementary Figures S1 and S2" citado no corpo do manuscrito: sim.
- Suplementar: `testzip()` → `None`, **0 runs vermelhos**, `Default Extension="png"` declarado,
  2 drawings, 2 arquivos em `word/media`, rIds sem pendências.
- `R2_clean.docx` regerado: 75 marcas vermelhas, 44 ranges e 22 referências de comentário removidas.

---

## M23 — Genome accessions resolved

The Methods carried `[SECOND BIOPROJECT ACCESSION - TO BE COMPLETED]`, written on the
assumption that the eight isolates were split over two BioProjects. `DOCS/ASSESION_CATALOG.MD`
holds the laboratory's deposit catalogue: one BioProject, **PRJNA765678**, and one BioSample
per isolate. There is no second BioProject, so the placeholder was removed rather than filled.

| Isolate | Species in the manuscript | BioSample | Public at NCBI |
|---|---|---|---|
| BD2 | *Staphylococcus hominis* | SAMN55267912 | no |
| BD54 | *Acinetobacter baumannii* subsp. *oleumficedula* | SAMN29151907 | yes |
| BD117 | *Micrococcus luteus* | SAMN55196913 | no |
| BD120 | *Bacillus subtilis* | SAMN53471653 | yes |
| BD127 | *Achromobacter* sp. | SAMN55249331 | no |
| BD147 | *Cellulomonas* sp. | SAMN55249733 | no |
| BD161 | *Rossellomorea* sp. | SAMN55249545 | no |
| E7 | *Acinetobacter baumannii* subsp. *oleumficedula* | SAMN21897459 | yes |

**Changed.** Methods, *Biological resources*: the placeholder became "with genome sequences
deposited in NCBI under BioProject PRJNA765678 and BioSample accessions SAMN55267912 (BD2),
… and SAMN21897459 (E7)". Data availability: a new closing sentence states that the genome
sequences of the eight isolates are deposited under PRJNA765678, with the per-isolate
accession given in Methods — NAR expects sequence accessions in that statement, and it held
only the code and database DOIs. Both marked red. Response letter updated in the replies to
R1-1 and R3-1.

### Two things the check turned up

**Five of the eight BioSamples are not public.** Each accession was resolved against the NCBI
E-utilities. SAMN29151907 (BD54), SAMN53471653 (BD120) and SAMN21897459 (E7) return full
records under PRJNA765678. The other five — all in the SAMN55xxxxxx block, which is the most
recent submission — return no public record, so they are registered but still held. A reviewer
who follows the accessions will find nothing there. They must be released, or the hold date
brought forward, before the revision is submitted. Flagged in the letter.

**Two registrations disagree with the manuscript.** SAMN53471653 is registered at NCBI as
*Bacillus stercoris*, while the manuscript calls BD120 *Bacillus subtilis* (the laboratory
catalogue also says *subtilis*). SAMN29151907 is registered as *Acinetobacter* sp. BD54, while
the manuscript calls it *A. baumannii* subsp. *oleumficedula*. *B. stercoris* and *B. subtilis*
are distinct species of the same group, so this is not a transcription slip; it is a call
somebody made at deposit time, or afterwards by NCBI's own taxonomy check. Either the records
or the manuscript needs to change so that the two agree. Not altered here: it is a
determination, not an editorial matter. Flagged in the letter.

---

## M24 — Supplementary Figures S1 and S2: legends refactored

The legends described the panels in the order they were discovered rather than in the
order they were computed, which inverted the message. S1 ended "the guild containing
BD127, Group 7, **is displayed as a seventh panel** and is not part of the cover", and S2
"the guilds containing BD54 and BD120 **are displayed as additional panels** and are not
part of the cover". Read plainly, that says panels were appended to accommodate the
isolates that had already been chosen — results fitted to the figure. The procedure ran
the other way round: the coverage structure was computed first and the composition was
drawn from it under stated constraints.

Both legends now lead with the optimised structure and locate the consortium inside it.
They open "Optimised UC-8.1 guild structure for the … class", state what the procedure
returns — a cover of six guilds over all 59 aliphatic compounds, four guilds over all 44
polyaromatic compounds — and then say that the panels **are** that structure together with
the guilds the consortium was composed from. Each member is placed: E7 from Group 1 and
BD117 from Group 14 within the aliphatic cover, BD127 from Group 7; BD117 from Group 4
within the polyaromatic cover, BD54 and BD120 from Groups 1 and 5. Where a member comes
from outside the cover, the legend gives the reason already stated in Methods — the
three-member cap, and the dominant inventory (BD163 on the aliphatic axis, BD61 on the
polyaromatic axis) deliberately set aside — instead of noting the panel as an extra.

The qualification was kept and moved to the end of S2, where it now reads as a bound on
the claim rather than as a disclaimer about the figure: the cover is greedy and not a
proven combinatorial optimum, and neither consortium is the cover itself, since
composition was additionally constrained by the eligibility filter and the cap.

The introductory paragraph was aligned in one phrase: "within the UC-8.1 guild structure
of their target compound class" became "within the **optimised** UC-8.1 guild structure
**computed for** their target compound class".

Nothing is marked red: the supplementary material is new in its entirety and carries no
red marking. The alt texts were not touched — "seven panels" and "six panels" remain
correct. State before the change kept in
`supplementary/supplementary_information.before_S1S2.docx`.
