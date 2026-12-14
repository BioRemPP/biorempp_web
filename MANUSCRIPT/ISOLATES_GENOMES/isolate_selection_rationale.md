# Racional de seleção dos isolados

## Objetivo e escopo

Este documento registra o racional para os tres subconjuntos de isolados preparados em `MANUSCRIPT/ISOLATES_GENOMES`. Os arquivos contêm os registros de KO dos isolados selecionados, extraídos do conjunto de 68 isolados em `genomas_to_annotate/eggnog 68 isolados ko.txt`; não são arquivos de sequência genômica bruta.

A seleção experimental foi orientada por consultas centradas em compostos no BioRemPP e pela complementaridade dos perfis de KO anotados. Os ensaios de bancada são evidência complementar; a composição modelada no relatório técnico e a composição experimental registrada não são idênticas e são distinguidas abaixo.

## Racional técnico curado

O arquivo `genomas_to_annotate/cons_model/technical_consortia_selection_report CURADO.tex` descreve a seleção dos consórcios candidatos. A elegibilidade foi restringida aos isolados com perfil na classe Metal do UC-8.1; esse filtro representa resistência potencial em ambientes com coexposição a metais e hidrocarbonetos, não degradação de metais. A figura UC-8.1 de hidrocarbonetos compara os perfis de compostos das guilds e mantém visíveis os demais isolados de cada guild.

A escolha integrou cobertura de compostos, complementaridade funcional e DCPIP, limitando cada consórcio a três isolados. Os isolados de contribuição inicial dominante foram retirados da composição final para reduzir redundância e evitar que o consórcio fosse determinado por um inventário único: BD163 no eixo alifático e BD61 no poliaromático. Eles permanecem no universo de comparação, mas não são membros destacados dos consórcios finais.

Quando havia candidatos de cobertura equivalente, o DCPIP serviu como critério de desempate: `PL_mean` priorizou petróleo leve no grupo alifático, e `PP_mean` priorizou petróleo pesado no grupo poliaromático; `overall_mean` foi suporte adicional. E7 foi escolhido na guilda E7/BD48/BD54 pelo maior `PL_mean` (82,91). BD120 foi escolhido em relação a BD126 pelo maior `PP_mean` (81,81 versus 39,05). A composição técnica final indicada no objetivo do relatório é:

- **Alifático:** BD127, E7 e BD117.
- **Poliaromático:** BD120, BD158 e BD117.
- **Controle proposto:** BD2 e BD161; não incluído nas figuras UC-8.1 desta execução.

As figuras em `genomas_to_annotate/cons_model/UC_8.1/FINAL_TEST_CONSORTIA` seguem essas composições técnicas. O relatório curado tem conteúdo detalhado remanescente com BD163 e BD61 nas versões anteriores; as figuras usam as composições de três membros do objetivo e a decisão metodológica de remoção descrita na seção de metodologia.

## Distinção em relação à bancada

O registro experimental em `MANUSCRIPT/DOCS/05_EXPERIMENTAL_DATA_DOUGLAS.md` informa BD54 no grupo aromático/poliaromático e inclui BD147 no controle, enquanto o objetivo do relatório técnico propõe BD158 e o controle BD2 + BD161. Assim, o poliaromático com BD158 nas figuras representa a seleção técnica curada, não a composição de bancada descrita nesse registro. Os arquivos TXT já preparados refletem o registro experimental; não foram alterados nesta análise.

## Guilds UC-8.1 dos consórcios de bancada

Para contextualizar os isolados experimentais no universo BioRemPP, a análise UC-8.1 foi refeita a partir dos três TXT. BD2, BD161 e BD147 foram excluídos do universo antes de agrupar os perfis; os demais isolados foram agrupados quando compartilhavam o mesmo conjunto de compostos anotados. A cobertura foi calculada separadamente para as classes `Aliphatic` e `Polyaromatic`, usando seleção gulosa por ganho marginal de cobertura. Portanto, o resultado reproduz a lógica do caso de uso, mas não constitui prova de um ótimo combinatório global.

| Classe BioRemPP | Isolado do consórcio | Guild e demais membros | Relação com a cobertura global |
|---|---|---|---|
| Aliphatic | BD127 | Group 7: BD127 | Guild adicionada para manter o alvo visível; fora da cobertura global selecionada. |
| Aliphatic | E7 | Group 1: E7, BD48, BD54 | Guild selecionada, na 3ª etapa da cobertura. |
| Aliphatic | BD117 | Group 14: BD117 | Guild selecionada, na 5ª etapa. |
| Polyaromatic | BD120 | Group 5: BD120, BD126, BD81 | Guild adicionada para manter o alvo visível; fora da cobertura global selecionada. |
| Polyaromatic | BD54 | Group 1: E7, BD48, BD54 | Guild adicionada para manter o alvo visível; fora da cobertura global selecionada. |
| Polyaromatic | BD117 | Group 4: BD8, BD117 | Guild selecionada, na 3ª etapa da cobertura. |

No alifático, a cobertura global seleciona 6 guilds (10 isolados) para cobrir os 59 compostos; a figura mostra ainda a guild de BD127, resultando em 7 facetas. No poliaromático, 4 guilds (6 isolados) cobrem os 44 compostos; as guilds de BD120 e BD54 são acrescentadas para que os três membros do consórcio apareçam, totalizando 6 facetas. As adições para visualização não alteram a cobertura global calculada. Os nomes dos isolados-alvo estão destacados em vermelho; os demais membros de cada guild permanecem visíveis. A cor dos pontos representa a contagem de KOs distintos associados a cada composto no universo sem controles, não atividade enzimática nem degradação observada.

- [Figura UC-8.1 alifática (SVG)](../../genomas_to_annotate/cons_model/UC_8.1/FINAL_EXPERIMENTAL_CONSORTIA/uc81_aliphatic_official_style.svg)
- [Figura UC-8.1 poliaromática (SVG)](../../genomas_to_annotate/cons_model/UC_8.1/FINAL_EXPERIMENTAL_CONSORTIA/uc81_polyaromatic_official_style.svg)
- [Resumo numérico e guilds dos alvos (CSV)](../../genomas_to_annotate/cons_model/UC_8.1/FINAL_EXPERIMENTAL_CONSORTIA/uc81_experimental_test_isolate_guilds.csv)

## Consórcio alifático de bancada

**Composição:** BD127, E7 e BD117.  
**Arquivo:** [`aliphatic_consortium.txt`](./aliphatic_consortium.txt)

O trio foi selecionado para o eixo de hidrocarbonetos alifáticos, incluindo óleo mineral, a partir das funções catabólicas anotadas e da complementaridade dos perfis KO no BioRemPP. Os resultados experimentais reportados são coerentes com essa escolha: E7, BD117 e BD127 apresentaram respostas DCPIP individuais em torno de 60–62%; no ensaio de crescimento, a biomassa do consórcio aumentou de OD600 aproximada de 2,1 para 5,2 em 48 horas (*p* < 0,0001). O documento experimental descreve esse resultado como um efeito sinérgico no crescimento.

Esses dados dão suporte ao uso do trio como candidato alifático. O DCPIP indica transferência de elétrons nas condições do ensaio, enquanto o aumento de OD600 indica crescimento; isoladamente, nenhuma dessas medidas identifica quais compostos foram removidos.

## Consórcio poliaromático de bancada

**Composição:** BD120, BD54 e BD117.  
**Arquivo:** [`polyaromatic_consortium.txt`](./polyaromatic_consortium.txt)

Este grupo foi selecionado para hidrocarbonetos poliaromáticos (chamados de “aromáticos” no registro experimental), com base nas consultas por compostos-alvo no BioRemPP e na complementaridade anotacional dos três isolados. BD117 também integra o consórcio alifático; sua presença nos dois grupos é intencional e reflete seu uso como membro compartilhado entre os conjuntos de funções selecionados.

No ensaio com a mistura aromática, o consórcio manteve OD600 aproximada de 1,4 após 48 horas, partindo de cerca de 1,8. O controle caiu de aproximadamente 1,8 para 0,85; a diferença entre os grupos foi reportada como significativa (*p* < 0,0001). BD54, BD117 e BD120 também apresentaram respostas DCPIP individuais entre aproximadamente 50% e 66%. A interpretação registrada é de maior resiliência do consórcio frente à toxicidade da mistura, e não de sinergia metabólica demonstrada para cada composto.

## Consórcio-controle

**Composição:** BD2, BD161 e BD147.  
**Arquivo:** [`negative_control_consortium.txt`](./negative_control_consortium.txt)

O grupo foi montado como comparador negativo porque, segundo o racional documentado, esses isolados não apresentavam no BioRemPP as anotações catabólicas relevantes para os hidrocarbonetos-alvo considerados na seleção. A função do grupo é fornecer uma referência experimental sob as mesmas condições dos consórcios-alvo.

“Negativo” deve ser entendido nesse escopo anotacional e experimental, não como ausência universal de metabolismo ou de qualquer resposta ao petróleo. De fato, os dados reportados incluem resposta DCPIP de aproximadamente 30% para BD2, 55% para BD161 e 10% para BD147 no ensaio alifático; o consórcio-controle apresentou cerca de 45%. Portanto, o controle não deve ser descrito como biologicamente inerte. Ele representa um grupo com baixa ou ausente anotação catabólica relevante no BioRemPP para os alvos selecionados, cuja resposta medida deve ser comparada diretamente com a dos consórcios candidatos.

## Como interpretar a seleção

1. **Triagem funcional:** consultas por compostos no BioRemPP delimitaram os KOs associados aos alvos alifáticos e poliaromáticos.
2. **Composição dos grupos:** três isolados foram reunidos em cada consórcio-alvo considerando a complementaridade dos perfis KO anotados; BD117 foi mantido como membro compartilhado entre os dois grupos.
3. **Comparador:** BD2, BD161 e BD147 foram agrupados como controle com base na ausência documentada de anotações catabólicas relevantes para os alvos no BioRemPP.
4. **Avaliação experimental:** crescimento e resposta DCPIP foram usados para comparar o comportamento dos grupos. Os resultados apoiam a investigação dos consórcios, mas não provam, por si só, a remoção química de cada composto nem a expressão dos KOs anotados.

O relatório técnico descreve os critérios editoriais e experimentais, mas não especifica um algoritmo quantitativo de otimização, uma função-objetivo ou um limiar de KO que determine univocamente cada inclusão. Portanto, o racional deve ser apresentado como seleção guiada por cobertura, complementaridade e DCPIP, sem atribuir uma regra matemática não documentada.

## Arquivos e fontes

- [Subconjunto alifático](./aliphatic_consortium.txt)
- [Subconjunto poliaromático](./polyaromatic_consortium.txt)
- [Subconjunto-controle](./negative_control_consortium.txt)
- `genomas_to_annotate/eggnog 68 isolados ko.txt` — fonte dos registros de KO extraídos.
- `MANUSCRIPT/DOCS/05_EXPERIMENTAL_DATA_DOUGLAS.md` — composição dos consórcios, racional BioRemPP e resultados experimentais reportados.
- `MANUSCRIPT/DOCS/00_PROJECT_CONTEXT.md` — contexto dos experimentos prospectivos e composição dos grupos.
- `genomas_to_annotate/cons_model/technical_consortia_selection_report CURADO.tex` — critérios de elegibilidade, remoção de isolados dominantes e desempate por DCPIP.

## Cópias para KEGG Mapper

Os arquivos originais de KO permanecem inalterados. Cópias convertidas para o formato KEGG Mapper estão em [`KEGG_MAPPER_INPUTS`](./KEGG_MAPPER_INPUTS/): alifático, poliaromático e controle. Cada isolado aparece em um bloco `# nome_do_isolado`, seguido por pares `geneN<TAB>KO`; a numeração `geneN` reinicia em cada bloco e é um identificador substituto, pois os TXT de origem contêm KOs, não IDs de genes. Ocorrências repetidas de KO foram mantidas como entradas distintas. O script [`prepare_kegg_mapper_inputs.py`](./prepare_kegg_mapper_inputs.py) reproduz a conversão.
