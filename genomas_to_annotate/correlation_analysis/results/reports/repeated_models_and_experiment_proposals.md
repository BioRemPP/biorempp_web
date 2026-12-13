# Modelos de medidas repetidas e próximas hipóteses

## Escopo e desenho estatístico

Foram integrados 51 isolados anotados. As três réplicas DCPIP existentes foram resumidas por isolado e tratamento, pois sua natureza biológica/técnica não está documentada. O modelo usa até quatro médias por isolado (201 observações; PP2 observado em 48 isolados).

Foi ajustado GEE gaussiano com correlação exchangeable e variância robusta, agrupando medidas no isolado. A escala das variáveis KO foi padronizada por desvio-padrão. O modelo global testa interação entre riqueza KO, tipo de petróleo e origem; modelos adicionais testam contagens de classe ou média UC-8.3 por classe ajustadas pela riqueza global. UC-8.2 não foi duplicado como preditor porque é proporcional à contagem de KOs de classe.
Os intervalos são de 95% e os valores-p das quatro inclinações por condição são ajustados por Benjamini-Hochberg dentro de cada modelo. Os modelos de classe/UC-8.3 e as vias permanecem exploratórios; seus ajustes são reportados dentro das respectivas famílias.

## Resultado global por tratamento

Para PP2, a inclinação da riqueza global foi -7.58 pontos percentuais de DCPIP por desvio-padrão de KOs (IC95% -12.93 a -2.22; p=0.005578; q=0.02231; n=48). Como DCPIP maior foi definido como maior atividade, inclinação negativa indica atividade menor associada a maior riqueza KO nessa condição específica; isso não demonstra mecanismo causal.
As inclinações por tratamento e os modelos ajustados por KOs de classe estão em `../tables/repeated_model_treatment_slopes.csv` e `../tables/repeated_model_coefficients.csv`. Os scores UC-8.3 agregados não substituem medidas de consumo de compostos individuais.

## Diagnósticos e sensibilidade

- `global_ko_main`: convergiu=True; clusters=51; observações=201; RMSE=16.85; VIF máximo=3.89.
- `aliphatic_ko_adjusted_main`: convergiu=True; clusters=51; observações=201; RMSE=16.71; VIF máximo=6.74.
- `polyaromatic_ko_adjusted_main`: convergiu=True; clusters=51; observações=201; RMSE=16.88; VIF máximo=5.67.
- `aliphatic_uc83_adjusted_main`: convergiu=True; clusters=51; observações=201; RMSE=16.80; VIF máximo=4.04.
- `polyaromatic_uc83_adjusted_main`: convergiu=True; clusters=51; observações=201; RMSE=16.87; VIF máximo=5.60.
- DCPIP repetido, PP2: inclinação=-3.46 (IC95% -6.10 a -0.82), n=23, p=0.0102, q=0.0407. O subconjunto é pequeno/selecionado e usado apenas como sensibilidade, não como validação independente.
- Nas famílias de modelos secundários, nenhum efeito de contagem de classe ou média UC-8.3 permaneceu em q < 0,05 após ajuste das quatro condições dentro de cada modelo.
- Alguns modelos secundários apresentam VIF máximo de 6.74; os efeitos ajustados de KO de classe devem ser lidos com cautela por colinearidade com a riqueza global.
- Sensibilidade por gênero aplicada a grupos com pelo menos 3 isolados: Bacillus (22), Stutzerimonas (8), Brevibacillus (4), Ochrobactrum (3).
- Via `KEGG_alkane_alkene_unique_ko_count` vs `PP_mean`, ajustada por KOs totais: rho parcial=0.35, q=0.0486.

## Candidatos UC-8.3 pendentes de triagem química

- `Aliphatic`: Glu-P-1 (DP=50.5; presença=26/51); Vinyl fluoride (DP=49.7; presença=21/51); 4-(N-Nitrosomethylamino)-1-(3-pyridyl)-1-butanone (DP=48.8; presença=19/51)
- `Polyaromatic`: N,N'-Diacetylbenzidine (DP=50.4; presença=27/51); Fluoranthene (DP=50.3; presença=28/51); Ochratoxin A (DP=50.3; presença=23/51)
O ranking prioriza a variação entre isolados dos scores UC-8.3 e desempata por prevalência. Os nomes são candidatos computacionais da classe BioRemPP, não confirmação de componentes relevantes do petróleo. Antes de escolher substratos, revisar identidade/estrutura, pertinência ao petróleo e disponibilidade de padrão analítico; a tabela marca todos como ainda não liberados para bancada. As vias HADEG/KEGG associadas são apoio anotacional.

## Proposta de bancada

O documento `../../docs/bench_experiment_design.md` descreve a confirmação DCPIP padronizada nos 51 isolados, a validação química dirigida dos compostos priorizados e a etapa posterior de consórcios. Para degradação, o desfecho confirmatório proposto é a redução química do substrato medida por cromatografia, acompanhada de DCPIP e crescimento.

## Limites

A associação global é observacional. As anotações KO podem refletir tamanho/qualidade do genoma, e não há métricas de montagem no projeto para ajustar esse efeito. Os grupos taxonômicos são desbalanceados e diversos isolados têm identificação taxonômica ampla; a análise por gênero é apenas sensibilidade. DCPIP de petróleo bruto não permite atribuir atividade a um composto individual.

## Saídas

- `../tables/repeated_measures_long.csv`: quatro condições em formato longo, uma média por isolado-tratamento.
- `../tables/treatment_observation_counts.csv`: contagem de isolados observados/ausentes por condição.
- `../tables/repeated_model_coefficients.csv` e `repeated_model_treatment_slopes.csv`: coeficientes GEE e inclinações por tratamento, com IC e ajuste BH.
- `../tables/repeated_model_diagnostics.csv`: convergência, resíduos e VIF.
- `../tables/taxon_sensitivity_correlations.csv` e `pathway_partial_correlations.csv`: análises exploratórias.
- `../tables/uc83_compound_candidate_ranking.csv`: ranking de compostos e cruzamento com HADEG/KEGG.
- `../tables/repeated_dcpip_sensitivity_slopes.csv`: inclinações no DCPIP repetido.
- `model_analysis_validation.json`: validação de contagens, convergência e shortlist química.
- `../figures/repeated_model_treatment_slopes.png`: gráfico de inclinações por tratamento.
