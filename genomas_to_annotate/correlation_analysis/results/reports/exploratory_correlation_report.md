# Exploração: KOs BioRemPP e DCPIP

## Objetivo e escopo

Avaliou-se a associação entre riqueza/completude de KOs por isolado e DCPIP em petróleo leve e pesado. A análise principal integrou 51 isolados com anotação BioRemPP e medidas DCPIP. DCPIP é interpretado como resposta redox do ensaio, não como medida direta e exclusiva de degradação de petróleo.

As definições de UC-8.2 e UC-8.3 foram aplicadas ao arquivo bruto BioRemPP: completude de KOs por classe e por composto, respectivamente. Os scores são propriedades derivadas das mesmas anotações e não evidências biológicas independentes.

## Tratamento dos dados

- As três réplicas de cada tratamento foram resumidas por isolado e tratamento.
- `PL_mean` representa a media das medias PL1 e PL2; `PP_mean`, a media das medias PP1 e PP2.
- A unidade das correlações é o isolado. Foram calculadas correlações de Spearman e Pearson; os valores-p de Spearman foram ajustados por Benjamini-Hochberg por desfecho primário.
- O DCPIP repetido foi analisado em separado como sensibilidade, agregando registros do mesmo isolado.
- UC-8.2: KOs distintos do isolado na classe divididos pelo universo de KOs distintos daquela classe.
- UC-8.3: score por composto calculado como KOs do composto no isolado dividido pelo universo de KOs do composto; o resumo da classe é a média não ponderada sobre todos os compostos da classe, incluindo score zero quando não há KO anotado no isolado.

## Resultado principal

- `unique_ko_count` vs `PP_mean`: rho=-0.429 (IC95% bootstrap -0.648 a -0.181), n=51, q=0.01177.

### Maiores associacoes nominais

- `PL_mean`: unique_ko_count: rho=-0.23, p=0.0994; Polyaromatic_unique_ko_count: rho=-0.20, p=0.149; Polyaromatic_uc82_completeness_pct: rho=-0.20, p=0.149
- `PP_mean`: unique_ko_count: rho=-0.43, p=0.00168; Polyaromatic_unique_ko_count: rho=-0.31, p=0.0279; Polyaromatic_uc82_completeness_pct: rho=-0.31, p=0.0279

## Separação por origem do petróleo

- `unique_ko_count` vs `PP2`: rho=-0.437, n=48, q=0.01328.
- `Polyaromatic_unique_ko_count` vs `PP2`: rho=-0.390, n=48, q=0.01418.
- `Polyaromatic_uc82_completeness_pct` vs `PP2`: rho=-0.390, n=48, q=0.01418.
- `Polyaromatic_uc83_mean_compound_completeness_pct` vs `PP2`: rho=-0.343, n=48, q=0.02972.
- `Aliphatic_uc82_completeness_pct` vs `PP2`: rho=-0.294, n=48, q=0.0498.
- `Aliphatic_unique_ko_count` vs `PP2`: rho=-0.294, n=48, q=0.0498.
As associações que permaneceram após o ajuste aparecem apenas em PP2, origem Patricia. A associação agregada para petróleo pesado deve ser interpretada considerando a heterogeneidade entre as duas origens.

## Sensibilidade com DCPIP repetido

- `PL_mean`: Aliphatic_uc83_mean_compound_completeness_pct: rho=0.17, n=23, p=0.427; Aliphatic_unique_ko_count: rho=-0.13, n=23, p=0.54
- `PP_mean`: unique_ko_count: rho=-0.32, n=23, p=0.131; Aliphatic_unique_ko_count: rho=-0.29, n=23, p=0.18

## Interpretacao

Uma associação positiva indica que isolados com maior valor anotacional tendem a apresentar DCPIP maior; uma associação negativa indica tendência inversa. Isso não identifica genes causais nem separa efeitos de taxonomia, crescimento, qualidade de montagem ou diferenças de origem do petróleo. A quantidade de KOs também pode refletir tamanho/qualidade do genoma e abrangência da anotação.

As completudes UC-8.2 e UC-8.3 não devem ser contadas como confirmações independentes da riqueza KO: ambas reutilizam as anotações BioRemPP e seus denominadores são definidos pelo conjunto analisado. A verificação por origem PL1/PL2 e PP1/PP2 é relevante porque a média por tipo de petróleo pode ocultar respostas divergentes.

## Arquivos gerados

- `../tables/isolate_analysis_dataset.csv`: tabela integrada por isolado.
- `../tables/annotation_metrics_by_isolate.csv`: riqueza KO, UC-8.2 e resumos UC-8.3.
- `../tables/dcpip_by_isolate.csv`: medias por tratamento e por tipo de petroleo.
- `../tables/correlations_primary.csv`: correlacoes principais, IC bootstrap e q-values.
- `../tables/correlations_by_treatment.csv`: analise complementar por origem do petroleo.
- `../tables/correlations_repeated_dcpip.csv`: sensibilidade no conjunto DCPIP repetido.
- `../tables/uc82_class_scores.csv` e `uc83_*_compound_scores.csv`: scorecards derivados.
- `../figures/`: graficos de dispersao para cada preditor e desfecho.

BioRemPP bruto: 50,321 linhas; 51 isolados anotados. DCPIP principal: 53 isolados; BD78 e BD130 ficaram fora das correlações por ausência de anotação. Valores ausentes não foram convertidos em zero.
