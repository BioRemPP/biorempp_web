# Comentários de revisão no `R2_marked.docx` (M1–M18)

**Date:** 2026-12-13
**Tool:** `tools/docx_add_comments.py` · **Spec:** `tools/spec_comments.json`
**Author field:** `D. F. L. Silva` (`DFLS`)

## Propósito

Tornar explícito, para a leitura da supervisora, o que foi feito em cada ponto do manuscrito e a
qual comentário do PDF dos revisores aquilo responde. Os comentários **não reproduzem conteúdo**: são
uma linha, no formato

```
M<n> - <o que foi feito> (Reviewer #<x>, comment <y>)
```

A numeração `Reviewer #x, comment y` é a do PDF dos pareceres, transcrita em
`DOCS/01_NAR_R2_REVIEWERS_VERBATIM.md`.

## Os 19 comentários

| # | Ancorado em | Modificação | Comentário do revisor |
|---|---|---|---|
| 0 | Lista de autores | M10 | R1-1, R3-1 |
| 1 | Abstract | M6 | R3-1, R1-1 |
| 2 | Keywords | M1 | R3-4 |
| 3 | Introduction, parágrafo fundido | M11 | R3-3 |
| 4 | Introduction, último parágrafo | M5 | R1-1 |
| 5 | Methods, "Annotation coverage scores…" | M15 | R2-1, R1-2 |
| 6 | Methods, subseção da validação prospectiva | M2 | R1-1, R3-1 |
| 7 | R&D, "These layers link inferred…" | M14 | R1-4 |
| 8 | R&D, mesmo parágrafo | M18 | R3-2 |
| 9 | R&D, "The platform maps KO-associated compounds…" | M16 | R2-1, R1-2 |
| 10 | R&D, "Functional completeness metrics…" | M16 | R1-2, R2-1 |
| 11 | R&D, subseção de resultados prospectivos | M3 | R1-1, R3-1 |
| 12 | Case Studies, "Rational design…" | M8 | R1-1 |
| 13 | Subseção "Inferences enabled…" | M12 | R1-3 |
| 14 | Conclusions | M7 | R1-1, R1-4 |
| 15 | Seção "Supplementary data" | M17 | R2-1, R1-2 |
| 16 | Referência 81 (Leite et al. 2026) | M9 | R1-1 |
| 17 | "Figure legends" | M13 | R3-5 |
| 18 | Legenda da Figure 5 | M4 | R1-1, R3-1 |

São 19 para 18 modificações porque **M16 toca dois trechos** e recebeu um comentário em cada.

## Detalhe de implementação

Cada comentário cobre o parágrafo inteiro do trecho (`commentRangeStart` logo após o `pPr`,
`commentRangeEnd` e o run de `commentReference` no fim), de modo que nenhum run existente é
modificado — o texto do manuscrito não muda. O pacote recebeu `word/comments.xml`, o relationship
correspondente em `word/_rels/document.xml.rels` e o override em `[Content_Types].xml`.

## `make_clean.py` atualizado

A cópia limpa não pode levar esses comentários para a revista, então `tools/make_clean.py` agora faz
duas coisas: remove as marcas vermelhas **e** remove os comentários — `word/comments.xml`, o
relationship, o override, e no corpo os `commentRangeStart`/`End` e os runs de `commentReference`.

## Verificação

- `R2_marked.docx`: `testzip()` → `None`; 19 `commentReference`, 19 `commentRangeStart`,
  19 `commentRangeEnd`, 19 `w:comment` — os quatro conjuntos de ids coincidem; relationship e
  content-type presentes.
- Diff de parágrafos contra `R1_BACKUP.docx`: **21 inseridos, 0 deletados** (inalterado — comentários
  não criam parágrafos no corpo); `anchors: 0`, `drawings: 5`.
- `R2_clean.docx` regerado: 72 marcas vermelhas, 38 ranges e 19 referências removidas;
  `word/comments.xml` ausente; `testzip()` → `None`; 357 parágrafos e 5 figuras preservados.
