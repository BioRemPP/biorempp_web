# Análises condicionais a DCPIP > 50% — extended_v4

## Filtro aplicado

Foram excluídas de todas as análises treatment-level as observações com DCPIP <=50%; somente DCPIP estritamente >50% foi retido. Não há grupo comparador <=50% nesta versão. Os arquivos originais e os outputs extended, extended_v2 e extended_v3 não foram alterados.
O filtro condiciona a amostra ao próprio desfecho. Portanto, correlações, efeitos e predições descrevem apenas a faixa selecionada acima do cutoff; podem sofrer viés de seleção/restrição de faixa e não estimam quais isolados têm maior chance de ultrapassar 50%.

Contagem de inclusão: PL1: 39 incluídos, 12 excluídos; PL2: 46 incluídos, 5 excluídos; PP1: 30 incluídos, 21 excluídos; PP2: 29 incluídos, 19 excluídos. Total retido=144 observações isolado-tratamento de 201 disponíveis na integração. Para UC-8.2/8.3, PL_mean e PP_mean foram filtrados separadamente em >50%.

## Síntese dos resultados

Após BH, permaneceram 2 associações de features, 1 associações de vias, 0 associações de classes BioRemPP e 15 contrastes KO-presente/ausente com q<0,05 dentro das coortes filtradas. Os n reduzidos, a seleção pelo próprio DCPIP e a colinearidade entre anotações limitam inferência.
A seleção diminui o peso dos pontos baixos vistos anteriormente, mas não os corrige nem permite avaliar por que falharam o cutoff. Os resultados devem ser lidos em conjunto com as análises sem filtro, que preservam toda a variação do ensaio.

## Figuras (15)

1. 01_filtered_scatter.png: dispersões após remover DCPIP <=50%.
2. 02_filtered_total_ko_slopes.png: inclinações OLS entre os valores retidos, com IC95%.
3. 03_filtered_gee.png: modelo GEE repetido contínuo dentro da faixa retida.
4. 04_filtered_functional_features.png: associações parciais de features funcionais ajustadas por riqueza KO.
5. 05_filtered_pathways.png: associações parciais para vias KEGG/HADEG.
6. 06_filtered_biorempp_classes.png: associações parciais por classe BioRemPP.
7. 07_filtered_uc82.png: scores UC-8.2 apenas nos isolados cuja média PL/PP excede 50%.
8. 08_filtered_uc83_aliphatic.png: correlações de scores UC-8.3 Aliphatic nas coortes PL/PP retidas.
9. 09_filtered_uc83_polyaromatic.png: análise UC-8.3 Polyaromatic correspondente.
10. 10_filtered_ko_associations.png: diferença de DCPIP entre presença/ausência de KO na coorte selecionada.
11. 11_filtered_source_summary.png: distribuição dos sinais por banco de anotação.
12. 12_filtered_cv.png: validação cruzada Ridge para prever DCPIP contínuo apenas nos retidos.
13. 13_filtered_ridge_stability.png: estabilidade de coeficientes KO entre folds.
14. 14_filtered_taxon.png: correlações por gênero com n>=5 depois do filtro.
15. 15_filtered_functional_pcoa.png: PCoA de KOs em coortes separadas PL_mean>50% e PP_mean>50%.

## Limites de interpretação

O corte foi definido pelo usuário como regra operacional, não como limiar biologicamente validado. A exclusão por DCPIP reduz n e a amplitude do desfecho, sobretudo PP2. As relações estimadas são condicionais aos valores que passaram o cutoff; não comparar suas magnitudes diretamente com os coeficientes de análises completas como se fossem a mesma população. DCPIP não substitui quantificação química de hidrocarbonetos.
Para estudar preditores de sucesso acima de 50%, deve-se manter também o grupo <=50% e usar modelos binários; esta extended_v4 responde a uma pergunta diferente: associações entre variáveis somente entre os resultados acima do limite.

## Reprodução

Execute primeiro explore_functional_dcpip_hypotheses.py e depois analyze_dcpip_filtered_extended_v4.py. O segundo script cria tabelas, report e 15 figuras em results/extended_v4, filtrando antes da modelagem.
