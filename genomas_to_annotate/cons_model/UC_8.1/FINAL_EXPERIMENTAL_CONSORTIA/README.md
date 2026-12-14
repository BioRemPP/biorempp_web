# UC-8.1 — consórcios experimentais

Reprodução do estilo de `FULL_UNIVERSE_BD1_BD54_BD61/uc81_aliphatic_official_style.png` com os membros dos consórcios experimentais lidos diretamente dos arquivos TXT em `MANUSCRIPT/ISOLATES_GENOMES`. Os controles desses TXT foram excluídos antes de formar as guilds. Todos os membros das guilds exibidas são mantidos; os isolados do consórcio aparecem em vermelho e negrito. Guilds de teste que não entram na cobertura mínima global são adicionadas ao fim e marcadas com `*`.

## Composições usadas

- Alifático: BD127, E7 e BD117.
- Poliaromático: BD120, BD54 e BD117.
- Controles excluídos: BD2, BD161 e BD147.

O universo analisado parte de `TABLE_RESULTS/BioRemPP_Results (9).csv`, exclui os isolados do TXT de controle e calcula a cobertura UC-8.1 separadamente para Aliphatic e Polyaromatic. A escala de cor indica o número de KOs distintos associados a cada composto no universo não-controle. Os dados são de anotação BioRemPP, não de expressão nem de remoção experimental do composto.

## Saídas

- `uc81_aliphatic_official_style.png`
- `uc81_aliphatic_official_style.svg`
- `uc81_polyaromatic_official_style.png`
- `uc81_polyaromatic_official_style.svg`
- `uc81_experimental_summary.csv`
- `uc81_experimental_test_isolate_guilds.csv`
- `uc81_experimental_displayed_guilds.csv`

O script reproduzível é `../run_uc81_experimental_consortia.py`. Não foi encontrado no workspace um script que grave especificamente o PNG de referência; o novo script reproduz o fluxo e o desenho facetado de `../run_uc81_target_guild_facets.py`, usando como seleção dos alvos os TXT efetivamente usados para os testes.

## Distinção do relatório técnico

O relatório curado propõe BD158 no consórcio poliaromático e BD2 + BD161 como controle. Os TXT, coerentes com `MANUSCRIPT/DOCS/05_EXPERIMENTAL_DATA_DOUGLAS.md`, registram BD54 e BD147 na composição de bancada. Esta pasta representa os grupos experimentais dos TXT; a figura de seleção técnica curada está separada em `../FINAL_TEST_CONSORTIA`.
