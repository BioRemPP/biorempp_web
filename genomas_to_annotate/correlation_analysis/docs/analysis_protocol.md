# Protocolo da analise

## Hipotese exploratoria

Isolados com maior riqueza de KOs e maior completude anotacional para classes/compostos de hidrocarbonetos podem apresentar valores DCPIP diferentes daqueles com menor cobertura, separadamente para petroleo leve e pesado.

## Variaveis

Desfechos primarios: media DCPIP para petroleo leve (`PL_mean`) e pesado (`PP_mean`), definidas como a media entre as medias dos tratamentos de origem 1 e 2. As medias `PL1`, `PL2`, `PP1` e `PP2` permanecem disponiveis para examinar heterogeneidade entre origens.

Preditores: KOs globais distintos; contagem de KOs por classe; completude UC-8.2 por classe; media por classe dos scores UC-8.3 por composto.

## Analise estatistica

As unidades sao isolados. Para cada par preditor-desfecho, calcular correlacoes de Spearman e Pearson, IC bootstrap de 95% para rho de Spearman e valor-p bilateral. Aplicar Benjamini-Hochberg separadamente ao conjunto de preditores testado em cada desfecho primario. A correlacao e exploratoria, sem ajuste para taxonomia ou fatores de lote/origem.

## Sensibilidade

O JSON de repeticao DCPIP e processado separadamente. Se houver mais de um registro para o mesmo isolado, seus valores sao agregados por isolado antes da correlacao. A concordancia de direcao e magnitude e usada como verificacao, nao como replicacao independente de toda a populacao.
