# Extended v6: BioRemPP por classe química e DCPIP

## Escopo

A análise usa DCPIP dos ensaios e anotações exclusivamente do BioRemPP para as classes Aliphatic, Aromatic e Polyaromatic. KEGG e HADEG não entram como preditores, categorias, KOs, amostras elegíveis nem como confirmação cruzada. O universo de amostras é definido pela interseção BioRemPP-DCPIP. A riqueza global de KOs BioRemPP permanece como referência/ajuste, enquanto análises funcionais e perfis de KO são limitados às três classes.
A entrada contém 51 isolados anotados, 201 médias isolado-tratamento e 48 valores PP2. Réplicas foram agregadas conforme o pipeline base; ausências não foram convertidas em zero. Não foi aplicado cutoff de DCPIP.
DCPIP maior é interpretado como maior atividade redox do ensaio, não como medição direta de remoção de hidrocarbonetos. As associações são exploratórias e não demonstram causalidade.

## Resultados

A associação parcial entre contagem de KOs por classe e DCPIP não teve menor q inferior a 0,05 (q mínimo entre classes/desfechos=0.631). Na triagem UC-8.3, o menor q entre compostos foi 0.0543; essa triagem não equivale a ensaio de degradação por composto.
Os testes de KO individual filtrados aos KOs associados às três classes tiveram q mínimo=0.0776. KOs raros, classes sobrepostas e coocorrência entre KOs podem produzir estimativas instáveis; as diferenças não constituem confirmação independente.
A validação cruzada avalia riqueza global como baseline, contagens das três classes e perfis de KO BioRemPP restritos às classes alvo (classes: Aliphatic, Aromatic, Polyaromatic; KOs distintos associados: 306). A métrica de desempenho e a estabilidade dos coeficientes são reportadas nas tabelas correspondentes; coeficientes Ridge são exploratórios, não efeitos causais.

O contraste de quartis mais forte foi Polyaromatic/PP2: alto-baixo=-6.92 KOs, q dentro de PP2=0.048; apÃ³s BH global nas 12 comparaÃ§Ãµes, q=0.192. Portanto, Ã© uma pista exploratÃ³ria, nÃ£o um resultado que sobrevive Ã  correÃ§Ã£o global.
## Figuras

1. `01_biorempp_richness_by_treatment.png`: associação bruta entre riqueza total BioRemPP e DCPIP em cada tratamento.
2. `02_biorempp_richness_gee.png`: inclinações GEE com medidas agrupadas por isolado.
3. `03_biorempp_treatment_interaction.png`: inclinações por tratamento e teste global de heterogeneidade.
4. `04_biorempp_class_adjusted_effects.png`: efeitos das contagens Aliphatic, Aromatic e Polyaromatic ajustados pela riqueza BioRemPP global.
5. `05_biorempp_class_associations.png`: correlações parciais classe–DCPIP para médias de petróleo leve e pesado.
6. `06_biorempp_uc82_three_classes.png`: completude UC-8.2 para as três classes.
7. `07_uc83_aliphatic.png`: completude UC-8.3 por composto Aliphatic.
8. `08_uc83_aromatic.png`: completude UC-8.3 por composto Aromatic.
9. `09_uc83_polyaromatic.png`: completude UC-8.3 por composto Polyaromatic.
10. `10_biorempp_uc83_compound_ranking.png`: compostos com maiores correlações UC-8.3 versus DCPIP por classe e tipo de petróleo.
11. `11_biorempp_class_ko_associations.png`: associações de presença de KOs BioRemPP pertencentes às três classes.
12. `12_biorempp_class_high_low.png`: diferenças de contagem de KOs por classe entre quartis de DCPIP.
13. `13_biorempp_class_cv.png`: desempenho de validação cruzada para riqueza, contagens por classe e KOs alvo.
14. `14_biorempp_class_ridge_stability.png`: coeficientes padronizados e estabilidade de sinal para KOs alvo.
15. `15_biorempp_class_pcoa.png`: PCoA Jaccard baseada apenas em KOs das três classes, colorida pelo DCPIP médio.

## Limites e leitura

As análises UC-8.2/8.3 são scores derivados da própria anotação BioRemPP, e não evidências independentes da contagem de KOs. As três classes não necessariamente têm o mesmo universo de compostos ou tamanho de anotação. Classes ou compostos com scores semelhantes podem compartilhar KOs; por isso, rankings e coeficientes individuais devem ser tratados como geradores de hipótese. Não há ajuste por tamanho/completude de montagem, crescimento ou lote experimental nos arquivos disponíveis. Confirmação de degradação requer medida química direta e validação experimental independente.

## Reprodução

Execute `python scripts/analyze_biorempp_classes_extended_v6.py`. As saídas são escritas em `results/extended_v6`; as entradas e versões anteriores permanecem inalteradas.
## Interpretação das figuras

### Figura 1 — Riqueza BioRemPP
A tendência bruta é descritiva. Consulte a figura 2 para inclinações que consideram o pareamento do mesmo isolado entre tratamentos.

### Figura 2 — GEE de riqueza
As inclinações estimam a associação da riqueza global BioRemPP com cada tratamento, agrupando medidas por isolado. Os intervalos e q-values estão em `repeated_richness_gee_slopes.csv`; a estimativa não é específica de nenhuma classe química.

### Figura 3 — Diferenças entre tratamentos
O teste global de interação teve p=0.064. Uma inclinação visualmente diferente em um tratamento não comprova heterogeneidade quando o teste global não dá suporte.

### Figura 4 — Efeitos ajustados por classe
0 combinações classe-tratamento permaneceram com q<0,05 após ajuste por riqueza global e correção BH. Portanto, os efeitos exibidos devem ser lidos como tendências exploratórias, não diferenças confirmadas.

### Figura 5 — Associação parcial de classes
Nenhuma das seis associações entre classe e PL/PP_mean passou q<0,05 (q mínimo=0.631). A direção e magnitude por classe estão na tabela `biorempp_class_partial_associations.csv`.

### Figura 6 — Completude UC-8.2
Aliphatic: média 34.5%; Aromatic: média 31.1%; Polyaromatic: média 42.2%. O mapa representa fração do universo de KOs BioRemPP detectada em cada isolado, não atividade medida.

### Figura 7 — UC-8.3 Aliphatic
O scorecard cobre 59 compostos; a média isolado-composto foi 34.5%. Scores baixos ou zero indicam poucos KOs BioRemPP associados no universo anotacional, não ausência demonstrada de degradação.

### Figura 8 — UC-8.3 Aromatic
O scorecard cobre 61 compostos; a média isolado-composto foi 30.1%. Scores baixos ou zero indicam poucos KOs BioRemPP associados no universo anotacional, não ausência demonstrada de degradação.

### Figura 9 — UC-8.3 Polyaromatic
O scorecard cobre 44 compostos; a média isolado-composto foi 39.7%. Scores baixos ou zero indicam poucos KOs BioRemPP associados no universo anotacional, não ausência demonstrada de degradação.

### Figura 10 — Ranking UC-8.3
Nenhuma associação composto-desfecho passou q<0,05 (menor q=0.0543). Os pontos priorizados foram selecionados pelo tamanho absoluto de rho dentro de cada classe e tratamento; isso é uma triagem, não evidência de degradação de compostos específicos.

### Figura 11 — KOs individuais
Nenhum KO individual passou q<0,05 (menor q=0.0776). KOs que ocorrem juntos ou aparecem em múltiplos compostos não são evidências independentes.

### Figura 12 — Quartis de DCPIP
Nenhuma classe diferiu entre os quartis extremos após BH global nas 12 comparações. A categorização perde informação contínua e serve apenas para gerar hipóteses.

### Figura 13 — Validação cruzada
PL1: melhor R²=-0.01; PL2: melhor R²=-0.02; PP1: melhor R²=-0.00; PP2: melhor R²=0.09. R² negativo significa desempenho abaixo do baseline de média; a comparação indica se as features de classe acrescentam capacidade preditiva à riqueza global.

### Figura 14 — Ridge
Os coeficientes padronizados priorizam features que ajudam o ajuste regularizado. Estabilidade de sinal entre folds não é significância, e KOs correlacionados podem trocar ou compartilhar peso.

### Figura 15 — PCoA funcional
PL_mean: rho de distâncias=0.01, p permutacional=0.887; PP_mean: rho de distâncias=0.05, p permutacional=0.382. A ordenação mostra semelhança entre perfis de KO das três classes; proximidade visual não equivale a associação estatística nem a sinergia.

