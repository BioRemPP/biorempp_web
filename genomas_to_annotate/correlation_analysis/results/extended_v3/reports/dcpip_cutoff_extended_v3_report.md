# Resultados com cutoff binário de DCPIP — extended_v3

## Definição do desfecho

DCPIP > 50% foi definido como resposta acima do cutoff. Valores <=50%, inclusive exatamente 50%, formam o grupo comparador; não foram descartados. O cutoff é operacional e não foi validado como limiar de degradação química. DCPIP é indicador redox, não medição direta de desaparecimento de hidrocarbonetos.
A unidade é a média por isolado e tratamento, não a réplica individual. Para UC-8.2/8.3, o status é calculado separadamente para PL_mean e PP_mean, usando a média disponível dos tratamentos do tipo de óleo. Ausências continuam ausências.

Taxas acima de 50%: PL1: 39/51 (76.5%); PL2: 46/51 (90.2%); PP1: 30/51 (58.8%); PP2: 29/48 (60.4%). PL2 possui apenas 5 isolados <=50%, portanto seus contrastes binários são especialmente frágeis.

## Síntese

Para a riqueza total de KOs em PP2, OR por DP=0.21 (IC95% 0.07–0.66; p=0.008; q=0.031). Esta estimativa depende da classificação 50% e não substitui a análise contínua.
Após BH, foram observadas 5 associações feature-tratamento, 4 associações de vias, 0 associações de classes BioRemPP e 1 associações KO-tratamento com q<0,05. Resultado nulo não demonstra ausência de associação; n e desequilíbrio entre classes limitam a potência.
Compostos UC-8.3 e classes UC-8.2 foram relacionados aos status baseados nas médias PL/PP. Os scores compartilham KOs e são evidência anotacional, não confirmação experimental independente.

## Figuras (15)

1. 01_cutoff_scatter.png: valores contínuos, separação >50% e linha de corte por tratamento.
2. 02_success_rates.png: proporções acima do limite e intervalos Wilson.
3. 03_gee_interaction.png: probabilidades GEE para status binário em função da riqueza KO e tratamento.
4. 04_functional_signatures.png: diferenças rank-biserial de contagens funcionais entre status.
5. 05_pathway_associations.png: comparações de vias KEGG/HADEG, com q-values.
6. 06_biorempp_compoundclass.png: contagens KO por classe BioRemPP e status.
7. 07_uc82_cutoff.png: completude UC-8.2 por classe e status de PL_mean/PP_mean.
8. 08_uc83_aliphatic.png: compostos Aliphatic UC-8.3 com maiores diferenças rank-biserial.
9. 09_uc83_polyaromatic.png: compostos Polyaromatic UC-8.3 com maiores diferenças.
10. 10_ko_presence_associations.png: odds ratios de Fisher para KOs por tratamento.
11. 11_annotation_source_enrichment.png: distribuição de efeitos por banco de anotação.
12. 12_cv_performance.png: ROC-AUC e balanced accuracy em validação cruzada repetida.
13. 13_ko_coefficient_stability.png: coeficientes regularizados e estabilidade entre folds.
14. 14_taxon_sensitivity.png: taxas por gênero, somente n>=5.
15. 15_functional_pcoa_cutoff.png: ordenação Jaccard dos perfis KO, colorida pelo status PL/PP.

## Sensibilidade e limites

A análise leave-one-isolate-out da regressão logística de riqueza KO foi salva em total_ko_logistic_leave_one_out.csv. Nenhum isolado foi removido da análise principal. A dicotomização perde a distância entre valores (por exemplo, 49% e 10% ficam na mesma classe) e pode tornar a inferência instável quando há poucos resultados <=50%. Os resultados contínuos de extended e extended_v2 devem ser considerados em conjunto.
As predições são exploratórias, com validação cruzada em n pequeno e features correlacionadas. Não há controle disponível para qualidade/tamanho do genoma, biomassa ou lote. Confirmar degradação requer repetição independente e medida química direta.

## Reprodução

Execute primeiro explore_functional_dcpip_hypotheses.py e depois analyze_dcpip_cutoff_extended_v3.py. O script lê tabelas da análise extended e cria tabelas, relatório e exatamente 15 figuras em results/extended_v3, sem substituir análises anteriores.
