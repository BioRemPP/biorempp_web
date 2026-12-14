# Identificação de espécie dos isolados

**Concern atendido:** R1-#1 / R3-#1 (caracterização dos isolados usados na
validação prospectiva). Complementa [R1_1_R3_1_isolate_rationale.md](R1_1_R3_1_isolate_rationale.md).

## O que mudou

O manuscrito introduzia os oito isolados apenas pelos códigos de coleção
(BD2, BD54, …, E7). A identificação taxonômica foi acrescentada na **primeira
citação**, em Materials and Methods, onde os isolados são apresentados como
conjunto.

**Antes**

> The eight bacterial isolates used in these assays, designated BD2, BD54,
> BD117, BD120, BD127, BD147, BD161 and E7, were recovered from
> petroleum-associated environments…

**Depois**

> The eight bacterial isolates used in these assays — *Staphylococcus hominis*
> BD2, *Acinetobacter baumannii* subsp. *oleumficedula* BD54 and E7,
> *Micrococcus luteus* BD117, *Bacillus subtilis* BD120, *Achromobacter* sp.
> BD127, *Cellulomonas* sp. BD147 and *Rossellomorea* sp. BD161, referred to
> below by their short designations — were recovered from petroleum-associated
> environments…

Os códigos curtos seguem em uso no restante do texto e nas legendas, sem
alteração; a cláusula "referred to below by their short designations" dá a
licença para isso.

## Fonte

Cabeçalhos dos genomas anotados em `ISOLATES_GENOMES/`:

| Isolado | Espécie | Arquivo |
|---|---|---|
| BD2 | *Staphylococcus hominis* | `negative_control_consortium.txt` |
| BD54 | *Acinetobacter baumannii* subsp. *oleumficedula* | `polyaromatic_consortium.txt` |
| BD117 | *Micrococcus luteus* | `aliphatic_` e `polyaromatic_consortium.txt` |
| BD120 | *Bacillus subtilis* | `polyaromatic_consortium.txt` |
| BD127 | *Achromobacter* sp. | `aliphatic_consortium.txt` |
| BD147 | *Cellulomonas* sp. | `negative_control_consortium.txt` |
| BD161 | *Rossellomorea* sp. | `negative_control_consortium.txt` |
| E7 | *Acinetobacter baumannii* subsp. *oleumficedula* | `aliphatic_consortium.txt` |

Normalizações aplicadas na transcrição dos cabeçalhos:

- `Celullomnoas_BD147` → *Cellulomonas* sp. (erro de digitação no cabeçalho).
- `Acinetobacter_Baumannii_…_E7` → epíteto específico em minúscula, *baumannii*.
- `oleum_ficedula` → `subsp. oleumficedula`, a forma já usada no parágrafo do
  manuscrito que cita a referência [83], que descreve a subespécie.
- Gêneros sem epíteto específico no cabeçalho (`Achromobacter_BD127`,
  `Rossellomorea_BD161`, `Celullomnoas_BD147`) receberam `sp.`, em redondo,
  com o gênero em itálico.

## Marcação e rastreio

- Trecho em fonte vermelha FF0000, com os nomes de espécie em itálico
  (9 runs itálicos, parágrafo já pertencente ao bloco novo da revisão).
- Comentário **M23** ancorado no parágrafo, para a supervisora.
- `R2_clean.docx` regenerado: 95 marcas vermelhas, 46 comment ranges e
  23 comment references removidos.
- Backup pré-edição em
  `C:/Users/Douglas/AppData/Local/Temp/claude/s/784761606586/scratchpad/R2_before_species.docx`.

## Ferramenta

`tools/docx_replace_text.py` ganhou suporte a itálico: texto entre
`_underscores_` no campo `new` vira run itálico, como já ocorria em
`docx_insert.py`. Asteriscos continuam intocados, por marcarem limiares de
significância. Spec em `tools/spec_species.json`.

## Pendência a confirmar

O manuscrito grafa a subespécie de duas formas:

- parágrafo dos casos de uso (ref. [83]): `Acinetobacter baumannii subsp. oleumficedula`
- parágrafo do consórcio de óleo pesado (ref. [81]): `Acinetobacter baumannii subsp. oleum ficedula`

Adotei a forma de uma palavra, `oleumficedula`, por ser a grafia válida para um
epíteto subespecífico. Falta uniformizar o outro parágrafo.
