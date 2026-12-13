# Relatório de resultados: KOs funcionais e DCPIP

## Escopo e leitura

A integração reuniu 51 isolados anotados em BioRemPP, KEGG e HADEG. Foram analisadas 201 médias isolado-tratamento; as réplicas foram agregadas e os valores ausentes permaneceram ausentes. DCPIP maior foi interpretado como maior atividade do ensaio.
DCPIP em petróleo bruto não é uma medição direta de desaparecimento de hidrocarbonetos. Os resultados indicam associações entre anotação funcional e resposta redox, não causalidade nem degradação de um composto específico. As triplicatas não foram tratadas como unidades independentes porque sua natureza não está documentada.

## Síntese dos resultados

No GEE, PP2 apresentou inclinação -7.45 pontos de DCPIP por desvio-padrão de KOs (IC95% -12.72 a -2.18; q=0.0223; n=48). A heterogeneidade conjunta entre os quatro tratamentos não atingiu o limiar convencional (Wald χ²(3)=7.26; p=0.064), portanto não se deve generalizar a inclinação de PP2 para os demais ensaios.
Os modelos ajustados identificaram 9 combinações de função-tratamento com q<0,05. Exemplos com menores q: HADEG_path::E_Mannosylerythritol_lipids_MEL em PP2 (efeito=4.83, q=3.29e-10); KEGG::alkane_alkene_KO_count em PP2 (efeito=10.46, q=8.04e-05); KEGG_path::Cl. alkane and Cl.alkene em PP2 (efeito=10.46, q=8.04e-05); KEGG_path::Bisphenol em PP1 (efeito=-2.98, q=0.000193); HADEG_path::C_2-Methylnaphthalene_degradation em PP1 (efeito=-4.86, q=0.000193). São hipóteses funcionais observacionais, não validação de atividade enzimática.
Nas correlações parciais de vias, 0 vias permaneceram com q<0,05; o maior sinal nominal foi KEGG_path::Cl. alkane and Cl.alkene versus PP_mean: rho parcial=0.35, q=0.925. Para classes BioRemPP, 0 combinações classe-desfecho permaneceram com q<0,05; o maior sinal foi Halogenated versus PP_mean: rho parcial=0.22, q=0.799.
A análise de KO individual encontrou 6 linhas fonte-KO-tratamento com q<0,05. As categorias de anotação são redundantes entre bancos e os KOs associados são pouco prevalentes; não são replicações independentes. A comparação alto/baixo DCPIP encontrou: Sulfur-containing/BioRemPP em PP2 (alto-baixo=-6.08 KOs/isolado, q=0.037).
Na validação cruzada, os melhores R² por condição foram PL1=-0.02; PL2=-0.02; PP1=0.03; PP2=0.10. O desempenho preditivo é fraco; os coeficientes Ridge servem apenas para priorização exploratória.

## Interpretação de cada figura

### Figura 01 — Riqueza KO por tratamento
[Ver figura](../figures/01_total_ko_by_treatment.png). Os quatro painéis mostram a dispersão individual e a tendência linear bruta. O padrão descendente é mais evidente em PP2; PL1, PL2 e PP1 têm maior incerteza e não exibem uma relação visual igualmente clara. A inclinação de cada painel é descritiva e não controla as medidas pareadas nem fatores taxonômicos.

### Figura 02 — Inclinações GEE
[Ver figura](../figures/02_repeated_model_slopes.png). O GEE agrupa as quatro medidas do mesmo isolado. Em PP2, a inclinação é -7.45 (IC95% -12.72 a -2.18; q=0.0223); os intervalos das demais condições incluem zero. Isso aponta uma associação específica de PP2, não um efeito uniforme de riqueza KO.

### Figura 03 — Variação entre tratamentos
[Ver figura](../figures/03_treatment_interaction.png). As inclinações separadas por condição sugerem que PP2 pode diferir, mas o teste conjunto das interações foi p=0.064. A evidência para heterogeneidade entre PL/PP e origem é inconclusiva neste tamanho amostral.

### Figura 04 — Funções ajustadas pela riqueza global
[Ver figura](../figures/04_adjusted_functional_effects.png). Cada barra representa a associação de uma contagem funcional com DCPIP após ajuste pela riqueza KO global; a cor destaca q<0,05. Houve 9 efeitos corrigidos. Os maiores sinais incluem HADEG_path::E_Mannosylerythritol_lipids_MEL em PP2 (efeito=4.83, q=3.29e-10); KEGG::alkane_alkene_KO_count em PP2 (efeito=10.46, q=8.04e-05); KEGG_path::Cl. alkane and Cl.alkene em PP2 (efeito=10.46, q=8.04e-05); KEGG_path::Bisphenol em PP1 (efeito=-2.98, q=0.000193); HADEG_path::C_2-Methylnaphthalene_degradation em PP1 (efeito=-4.86, q=0.000193). A associação entre KOs e anotação pode refletir sobreposição de funções e precisa ser interpretada com o VIF e a prevalência da função.

### Figura 05 — Vias KEGG/HADEG
[Ver figura](../figures/05_pathway_associations.png). O eixo mostra correlação parcial de Spearman entre contagem de KOs da via e DCPIP médio, controlando riqueza global. Nenhuma via passou q<0,05. A via KEGG de alkane/alkene teve rho parcial nominal de 0,35 para PP_mean, mas q=0.925; portanto, não é resultado confirmado após múltiplos testes.

### Figura 05b — Classes químicas BioRemPP
[Ver figura](../figures/05b_biorempp_compoundclass_associations.png). Esta é a análise equivalente à figura de vias, usando a contagem distinta de KOs por `compoundclass`, DCPIP médio leve/pesado e ajuste pela riqueza KO global. 0 associações passaram q<0,05. O maior sinal nominal foi Halogenated versus PP_mean: rho parcial=0.22, q=0.799; observar o q-value antes de priorizar qualquer classe.

### Figura 06 — UC-8.2 por classe
[Ver figura](../figures/06_uc82_class_heatmap.png). O mapa resume a fração do universo de KOs da classe detectada em cada isolado. Médias de completude: Aliphatic=34.5%; Polyaromatic=42.2%. A cor descreve cobertura anotacional, não expressão gênica nem desempenho experimental.

### Figura 07 — UC-8.3 Aliphatic
[Ver figura](../figures/06_uc83_aliphatic_heatmap.png). A cobertura por composto varia entre isolados; colunas esparsas indicam compostos com poucos KOs no universo BioRemPP. Scores zero significam ausência de KO atribuído na anotação, não prova de incapacidade de degradar o composto.

### Figura 08 — UC-8.3 Polyaromatic
[Ver figura](../figures/06_uc83_polyaromatic_heatmap.png). O mapa evidencia perfis heterogêneos de completude entre compostos e isolados. Assim como no alifático, não representa atividade nem confirma que os compostos estejam presentes no petróleo do ensaio.

### Figura 09 — Ranking de compostos UC-8.3
[Ver figura](../figures/07_uc83_compound_rankings.png). O gráfico prioriza correlações nominais entre score anotacional e DCPIP; nenhum composto passou a correção BH (q mínimo=0.0543). Vários compostos podem compartilhar os mesmos KOs e devem passar por triagem química antes de qualquer interpretação específica.

### Figura 10 — KOs BioRemPP
[Ver figura](../figures/08_ko_associations_biorempp.png). A posição horizontal é o efeito ajustado da presença do KO sobre DCPIP e a cor/tamanho informa significância corrigida e prevalência. Achados BioRemPP com q<0,05: K01914 em PL1 (efeito=+15.1; n=6); K01914 em PL2 (efeito=+10.2; n=6); K14048 em PL2 (efeito=+11.3; n=9). KOs raros podem produzir efeitos instáveis.

### Figura 11 — KOs HADEG
[Ver figura](../figures/08_ko_associations_hadeg.png). O teste por KO ajusta riqueza global e compara isolados com/sem anotação HADEG. Achados corrigidos: K10216 em PP1 (efeito=-20.3; n=6). A convergência com outros bancos para o mesmo KO não equivale a uma replicação experimental.

### Figura 12 — KOs KEGG
[Ver figura](../figures/08_ko_associations_kegg.png). Achados corrigidos: K10216 em PP1 (efeito=-20.3; n=6); K14048 em PL2 (efeito=+11.3; n=9). Efeitos de presença/ausência são associativos; confirmação requer anotação mais específica e evidência funcional.

### Figura 13 — Contraste alto/baixo DCPIP
[Ver figura](../figures/09_high_low_enrichment.png). A diferença é contagem média de KOs por isolado entre quartis extremos, com permutação e BH. Resultado corrigido: Sulfur-containing/BioRemPP em PP2 (alto-baixo=-6.08 KOs/isolado, q=0.037). A categoria sulfur-containing menor no grupo de DCPIP alto em PP2 é hipótese secundária; o corte em quartis perde informação e não substitui os modelos contínuos.

### Figura 14 — Desempenho preditivo
[Ver figura](../figures/10_cv_model_comparison.png). Compara riqueza global, contagens funcionais e perfis KO por validação cruzada de cinco folds. R² negativo significa desempenho inferior à previsão pela média; os valores observados indicam baixo poder de generalização para PL1, PL2 e PP1 e ganho apenas modesto em PP2.

### Figura 15 — Coeficientes Ridge
[Ver figura](../figures/11_ridge_feature_stability.png). São coeficientes médios padronizados entre folds para as características de maior magnitude. Sinais dependem de correlação entre KOs e regularização; não devem ser lidos como efeito causal, nem como biomarcadores confirmados. A tabela de estabilidade contém a concordância de sinal entre folds.

### Figura 16 — Sensibilidade por gênero
[Ver figura](../figures/12_taxon_sensitivity.png). Bacillus foi o grupo com maior tamanho amostral (n=22); para PP2, rho=-0.49, q=0.0653. Nenhum grupo/gênero manteve q<0,05; os demais grupos são pequenos e a estratificação não resolve completamente a confusão taxonômica.

### Figura 17 — Influência em PP2
[Ver figura](../figures/13_pp2_influence.png). A inclinação PP2 ao excluir um isolado por vez varia de -9.19 a -7.49 pontos por DP de KOs e permanece negativa. Isso sugere que o sinal não depende de um único isolado, mas não elimina confundimento, seleção ou viés anotacional.

### Figura 18 — Subconjunto DCPIP repetido
[Ver figura](../figures/14_repeat_subset.png). No subconjunto selecionado de 23 isolados, PP2 manteve direção negativa (-4.00; IC95% -7.83 a -0.16; p=0.041), com magnitude menor que na coorte principal. Como é um subconjunto selecionado, serve apenas como sensibilidade, não validação independente.

### Figura 19 — Ordenação dos perfis KO
[Ver figura](../figures/15_functional_pcoa.png). A PCoA usa distância Jaccard dos perfis BioRemPP; cor representa DCPIP e símbolo representa grupo taxonômico. O teste de distâncias foi fraco para PL_mean (rho=0.01, p=0.849) e PP_mean (rho=0.08, p=0.092); não há agrupamento funcional claro associado à resposta.

## Arquivos e reprodução

As tabelas usadas nas interpretações estão em `../tables/`. O teste novo por classe está em `../tables/biorempp_compoundclass_partial_associations.csv`; a figura correspondente é `../figures/05b_biorempp_compoundclass_associations.png`. O relatório foi gerado pelo script `../../scripts/explore_functional_dcpip_hypotheses.py`, sem modificar entradas ou saídas anteriores.
A validação registra 51 isolados anotados, 201 observações, 48 medidas PP2 e ausência de imputação de nulos. Os resultados não controlam tamanho/completude de montagem, crescimento ou variações experimentais não representadas nos arquivos.
