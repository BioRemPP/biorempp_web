# Correlacao entre anotacao KO e DCPIP

Projeto exploratorio para avaliar a associacao entre a quantidade e a completude de anotacoes KO por isolado e os resultados DCPIP em petroleo leve e pesado.

## Pergunta

Entre isolados com anotacao BioRemPP utilizavel, a riqueza global de KOs e a cobertura de KOs em classes/compostos se associam aos valores DCPIP observados em petroleo leve (PL) e pesado (PP)?

O DCPIP e tratado como resposta experimental indireta relacionada a atividade redox no ensaio. Esta analise mede associacao, nao demonstra degradacao causal nem substitui ensaios de consumo de hidrocarbonetos.

## Estrutura

```text
correlation_analysis/
  data/
    raw/          # referencias aos arquivos originais; eles nao sao copiados
    interim/      # reservado para transformacoes intermediarias
    processed/    # tabelas integradas por isolado
  docs/           # protocolo e notas metodologicas
  notebooks/      # reservado para exploracao interativa
  results/
    figures/      # graficos PNG
    tables/       # tabelas CSV de metricas e resultados estatisticos
    reports/      # relatorio gerado pela analise
  scripts/        # pipeline reproduzivel
```

## Entradas

- `../cons_model/TABLE_RESULTS/BioRemPP_Results (9).csv`
- `../cons_model/dcpips/dcpips_measurements_normalized.json` (analise principal)
- `../cons_model/dcpips/dcpips_repeated_consolidated_measurements_normalized.json` (sensibilidade, quando houver isolados em comum)
- `../cons_model/TABLE_RESULTS/HADEG_Results (4).csv` e `KEGG_Results (1).csv` (vias funcionais)
- Definicoes: `../../docs/use_cases/module8/uc_8.2.md` e `uc_8.3.md`

Os caminhos sao resolvidos pelo script a partir da localizacao deste projeto. As entradas permanecem intactas.

## Reproducao

Requer Python 3.10+ e os pacotes em `requirements.txt`.

```powershell
python genomas_to_annotate/correlation_analysis/scripts/analyze_ko_dcpip_correlations.py
python genomas_to_annotate/correlation_analysis/scripts/model_repeated_dcpip_associations.py
python genomas_to_annotate/correlation_analysis/scripts/explore_functional_dcpip_hypotheses.py
python genomas_to_annotate/correlation_analysis/scripts/analyze_dcpip_outlier_sensitivity.py
python genomas_to_annotate/correlation_analysis/scripts/analyze_dcpip_cutoff_extended_v3.py
python genomas_to_annotate/correlation_analysis/scripts/analyze_dcpip_filtered_extended_v4.py
```

Execute primeiro a analise base para produzir a integracao por isolado; em seguida rode o modelo de medidas repetidas e o ranking de hipoteses.
O terceiro comando gera uma extensao independente em `results/extended/` (tabelas, figuras, validacao e relatorio), sem sobrescrever os resultados anteriores.
O relatorio `results/extended/reports/functional_dcpip_exploratory_report.md` interpreta individualmente cada figura. A figura de vias tem uma analise paralela de `compoundclass` BioRemPP, com correlacao parcial de Spearman controlando KOs totais, em `results/extended/figures/05b_biorempp_compoundclass_associations.png` e sua tabela CSV correspondente.
O quarto comando exige que a analise estendida ja tenha sido executada e gera a sensibilidade a observacoes influentes em `results/extended_v2/`, sem substituir resultados anteriores.
O quinto comando tambem depende das tabelas de `extended` e gera 15 figuras, tabelas e relatorio binarios em `results/extended_v3/`, definindo sucesso como DCPIP estritamente acima de 50%.
O sexto comando filtra previamente todas as observacoes com DCPIP <=50% e executa as analises somente na coorte retida, salvando 15 figuras e tabelas em `results/extended_v4/`. Essa estimativa e condicional a selecao pelo proprio desfecho e nao deve ser generalizada aos isolados excluidos.

## Desenho analitico

- Cada isolado e uma observacao independente. As tres replicatas dentro de cada tratamento sao resumidas pela media; nao sao contadas como isolados independentes.
- `PL_mean` e a media de `PL1_mean` e `PL2_mean`; `PP_mean` e a media de `PP1_mean` e `PP2_mean`.
- Riqueza global: numero de KOs distintos por isolado no BioRemPP.
- UC-8.2: KOs unicos por classe e completude percentual calculada como KOs da classe no isolado / universo de KOs daquela classe no conjunto analisado.
- UC-8.3: para cada composto, completude percentual e KOs do composto no isolado / universo de KOs daquele composto. O resumo por classe e a media nao ponderada dos scores de todos os compostos daquela classe; compostos sem KO no isolado recebem zero, conforme a matriz amostra-composto.
- Classes-alvo: `Aliphatic` e `Polyaromatic`.
- Correlacoes de Spearman sao a leitura exploratoria principal por robustez a distribuicoes nao normais e valores extremos. Pearson e reportado como complemento. Valores-p sao ajustados por Benjamini-Hochberg dentro de cada desfecho.
- A tabela repetida e analisada separadamente como sensibilidade e agregada por isolado, sem combinar registros repetidos como observacoes independentes.
- O modelo complementar usa GEE gaussiano com correlacao exchangeable e erros-padrao robustos agrupados por isolado, usando uma media por isolado/tratamento.
- Modelos de KOs de classe e UC-8.3 sao separados e ajustados pela riqueza total; UC-8.2 nao entra como variavel concorrente por ser proporcional a contagem de classe.
- Vias HADEG/KEGG sao exploratorias e avaliadas por correlacao parcial de Spearman, controlando a riqueza total de KOs.
- O ranking UC-8.3 prioriza variacao do score entre isolados, desempata por prevalencia de anotacao e gera uma lista curta dos tres primeiros compostos por classe.

## Limites

As completudes UC-8.2 e UC-8.3 sao derivadas do mesmo arquivo BioRemPP e nao constituem validacoes biologicas independentes. A completude de UC-8.2 e uma transformacao da contagem de KOs da classe. Associacao com DCPIP nao estabelece causalidade; taxonomia, crescimento, variacao entre origens de petroleo e tamanho/qualidade de montagem podem influenciar as medidas.
