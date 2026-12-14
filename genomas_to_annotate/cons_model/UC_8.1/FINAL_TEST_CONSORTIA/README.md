# UC-8.1 para os consorcios de teste

Esta pasta contém uma reprodução do agrupamento mínimo de UC-8.1 para as classes **Aliphatic** e **Polyaromatic**, com os isolados de teste do objetivo de `technical_consortia_selection_report CURADO.tex` destacados em vermelho nos eixos X. A elegibilidade foi definida como presença de perfil na classe Metal; em seguida, as guilds de hidrocarbonetos foram reconstruídas nesse conjunto. Todos os membros das guilds exibidas permanecem visíveis, com exceção dos isolados designados como controles.

## Composições usadas

- Aliphatic: BD127, E7 e BD117.
- Polyaromatic: BD120, BD158 e BD117.
- Controles excluídos: BD2 e BD161, conforme o relatório curado, e BD147, também identificado como controle no registro experimental.

O cálculo parte de `TABLE_RESULTS/BioRemPP_Results (9).csv`, mantém todos os isolados com perfil Metal (não apenas os membros da cobertura mínima Metal), agrupa perfis idênticos de compostos por classe e reproduz a cobertura gulosa do UC-8.1. Os 48 isolados não-controle do arquivo têm perfil Metal; por isso, o filtro de elegibilidade não reduz essa coorte. A solução mínima Metal, registrada separadamente, contém 4 guilds e 17 isolados. BD127 tem perfil Metal, mas não integra essa solução mínima; restringir a coorte aos 17 membros excluiria um isolado do consórcio alifático final. Os facets incluem os grupos selecionados para a cobertura global mínima de cada classe de hidrocarboneto e, quando necessário, os grupos das guilds dos isolados de teste que não entraram nessa cobertura. Os pontos representam a presença de cada composto por isolado; a cor corresponde ao número de KOs distintos associados ao composto no conjunto elegível da classe.

## Racional da seleção

- **Elegibilidade ambiental:** o perfil da classe Metal foi usado como critério de robustez potencial em cenários de coexposição a metais e hidrocarbonetos, não como evidência de degradação de metais.
- **Cobertura e complementaridade:** os três membros por consórcio representam guilds e contribuições de cobertura distintas. BD163 no grupo alifático e BD61 no poliaromático permanecem no universo de comparação, mas não são destacados como membros finais porque sua contribuição inicial dominante aumentaria a redundância e reduziria a interpretabilidade do teste.
- **Desempate experimental:** quando havia candidatos com cobertura equivalente, o relatório priorizou `PL_mean` para alifáticos e `PP_mean` para poliaromáticos, usando `overall_mean` como suporte. E7 foi favorecido na guilda alifática em relação a BD48 e BD54; BD120 foi favorecido em relação a BD126 na guilda poliaromática.
- **Controle:** BD2 e BD161 são excluídos da figura, assim como BD147, identificado como controle no registro experimental.

As figuras descrevem a presença anotada de compostos e a representação de KOs no BioRemPP; elas não representam expressão gênica, atividade enzimática nem remoção química medida em bancada.

## Saídas

- `uc81_aliphatic_test_consortia.png`
- `uc81_polyaromatic_test_consortia.png`
- `uc81_test_isolate_guilds.csv`: guild e estatísticas de cada isolado de teste.
- `uc81_displayed_guilds.csv`: todos os membros e compostos das guilds exibidas.
- `uc81_test_consortia_summary.csv`: tamanho da coorte, número de guilds e cobertura por classe.

O script reprodutível está em `../run_uc81_test_consortia.py`.

## Escopo e divergências documentais

As composições usadas aqui seguem a lista final do objetivo do relatório curado. A seção detalhada do mesmo `.tex` ainda contém versões anteriores com BD163 e BD61; esses isolados não foram tratados como membros dos consórcios finais. O documento de resultados experimentais também registra BD54 no grupo aromático e BD147 no controle, enquanto o relatório curado propõe BD158 para o grupo poliaromático e lista BD2 + BD161 como controle. Por isso, esta execução representa a **seleção técnica curada**, não uma recodificação dos grupos de bancada. A classe Aromatic não foi plotada separadamente: a análise solicitada mantém Polyaromatic como classe-alvo distinta.
