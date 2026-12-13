# Extended V9 — Atividades enzimáticas, KOs e resposta DCPIP

## Pergunta e escopo
Investigar se a diversidade anotada de atividades enzimáticas no BioRemPP se associa à resposta DCPIP e se acrescenta informação além da riqueza de KOs. Júlia, José, JSON principal e JSON repetido foram analisados como fontes separadas; o JSON repetido não é tratado como validação independente.

## Dados e método
Foram usados 118 rótulos enzyme_activity válidos. Cobertura integrada: Júlia: 35 isolados; José: 23 isolados; JSON principal: 51 isolados; JSON repetido: 23 isolados. A unidade para as associações simples é um isolado por tratamento, com medições/blocos agregados por média. Nos modelos repetidos, erros sao agrupados por isolado e blocos da planilha sao controlados quando disponiveis. O JSON repetido nao identifica lotes independentes: record_id identifica o isolado e nao foi tratado como bloco. Valores ausentes, inválidos e DCPIP ≤0 não são convertidos em zero; DCPIP positivos foram mantidos, conforme o critério das análises anteriores.
Contagens UC-4.9/4.10 foram deduplicadas por (isolado, enzyme_activity, genesymbol); em paralelo, KOs foram deduplicados por (isolado, enzyme_activity, KO). Rótulos de atividade foram preservados como anotados, sem fundir sinônimos. Atividades com menos de cinco isolados positivos ou sem variação foram mantidas em tabelas descritivas e excluídas dos testes inferenciais; testes binários também exigiram cinco isolados negativos.
P-values de cada família analítica foram corrigidos por Benjamini–Hochberg. DCPIP é resposta redox do ensaio, não quantificação química direta de petróleo removido.

## Síntese iterativa dos achados
- Associações não ajustadas genes-symbols × DCPIP com q<0,05: 0.
- Associações de contagem de KOs por atividade × DCPIP com q<0,05: 0.
- Associações parciais após controle de riqueza KO e grupo taxonômico com q<0,05: 0.
- Efeitos GEE ajustados com q<0,05: 12.
- Atividade-presença/ausência com q<0,05: 0.
- Associações classe BioRemPP × atividade com q<0,05: 0.
- Interações atividade × tratamento com q<0,05: 50.

## Resultados ajustados prioritários
| Fonte | Atividade | Métrica | Efeito GEE por DP (IC95%) | p | q | n isolados |
|---|---|---|---:|---:|---:|---:|
| Júlia | peptidase | KOs_per_activity | +5.87 (+3.14, +8.59) | 2.47e-05 | 0.00273 | 35 |
| Júlia | peptidase | gene_symbols | +5.87 (+3.14, +8.59) | 2.47e-05 | 0.00273 | 35 |
| Júlia | endo-1,4-beta-xylanase [EC:3.2.1.8] | KOs_per_activity | +5.87 (+3.14, +8.59) | 2.47e-05 | 0.00273 | 35 |
| Júlia | endo-1,4-beta-xylanase [EC:3.2.1.8] | gene_symbols | +5.87 (+3.14, +8.59) | 2.47e-05 | 0.00273 | 35 |
| Júlia | cytochrome P450 | KOs_per_activity | +6.08 (+2.76, +9.41) | 0.000337 | 0.0152 | 35 |
| Júlia | cytochrome P450 | gene_symbols | +6.08 (+2.76, +9.41) | 0.000337 | 0.0152 | 35 |
| JSON repetido | gamma-glutamyltransferase | KOs_per_activity | +2.76 (+1.23, +4.29) | 0.000413 | 0.0152 | 23 |
| JSON repetido | gamma-glutamyltransferase | gene_symbols | +2.76 (+1.23, +4.29) | 0.000413 | 0.0152 | 23 |
| JSON repetido | phosphodiesterase | KOs_per_activity | +2.74 (+1.22, +4.26) | 0.000413 | 0.0152 | 23 |
| JSON repetido | peptidase | KOs_per_activity | +2.74 (+1.22, +4.26) | 0.000413 | 0.0152 | 23 |
| JSON repetido | peptidase | gene_symbols | +2.74 (+1.22, +4.26) | 0.000413 | 0.0152 | 23 |
| JSON repetido | phosphodiesterase | gene_symbols | +2.74 (+1.22, +4.26) | 0.000413 | 0.0152 | 23 |
| Júlia | gamma-glutamyltransferase | KOs_per_activity | +5.76 (+2.10, +9.43) | 0.00206 | 0.0652 | 35 |
| Júlia | gamma-glutamyltransferase | gene_symbols | +5.76 (+2.10, +9.43) | 0.00206 | 0.0652 | 35 |
| Júlia | S-transferase | KOs_per_activity | -5.03 (-8.37, -1.70) | 0.00306 | 0.0845 | 35 |

## Validação preditiva
| Fonte | Modelo com menor MAE | R² OOF | MAE |
|---|---|---:|---:|
| JSON repetido | KO_baseline / PL1 | -0.036 | 6.06 |
| José | Gene_symbol_only / PP2 | 0.039 | 8.30 |
| JSON principal | KO_baseline / PL2 | -0.191 | 11.91 |
| Júlia | Gene_symbol_only / PL2 | -0.321 | 12.41 |

## 15 análises e figuras
1. `01_enzyme_annotation_coverage.png` — cobertura/prevalência das atividades por fonte.
2. `02_isolate_enzyme_profiles.png` — diversidade anotada de atividades por isolado.
3. `03_uc410_enzyme_diversity_bubbles.png` — UC-4.10, matriz de gene-symbol diversity. Figura suplementar `09_gene_symbol_ko_concordance.png` compara as contagens de genes e KOs por atividade.
4. `04_gene_symbol_activity_associations.png` — correlação não ajustada genes-symbols–DCPIP.
5. `05_activity_ko_count_associations.png` — correlação não ajustada KOs por atividade–DCPIP.
6. `06_activity_presence_absence.png` — contraste de DCPIP por presença/ausência.
7. `07_class_conditioned_enzyme_associations.png` — atividade estratificada por classe BioRemPP.
8. `08_partial_activity_associations.png` — Spearman parcial, controlando riqueza KO e grupo taxonômico.
9. `09_activity_effect_adjusted_gee.png` — modelo GEE ajustado por KO, tratamento, bloco e gênero.
10. `10_enzyme_linked_ko_associations.png` — KOs associados a DCPIP, rotulados por atividade.
11. `11_enzyme_linked_pathway_associations.png` — KOs de atividade cruzados com vias KEGG/HADEG.
12. `12_grouped_cv_incremental_prediction.png` — ganho preditivo de atividades sobre o baseline KO.
13. `13_treatment_interaction_tests.png` — heterogeneidade dos efeitos entre tratamentos.
14. `14_cross_source_concordance.png` — concordância de DCPIP em isolados compartilhados.
15. `15_activity_signal_robustness.png` — leave-one-isolate/group dos sinais selecionados.

## Interpretação e limitações
Os termos enzyme_activity são rótulos anotados; atividades amplas como dehydrogenase, oxidase ou transferase não identificam, isoladamente, uma reação específica de degradação. A presença de genes não demonstra expressão, fluxo metabólico ou causalidade. As quatro fontes podem compartilhar isolados e condições, portanto concordância não equivale a replicação independente. A seleção das atividades mais associadas é exploratória e a correção múltipla reduz, mas não remove, viés de seleção.
A confirmação de degradação requer medição química de hidrocarbonetos residuais, idealmente junto a crescimento/biomassa e série temporal. Resultados preditivos com R² OOF negativo indicam que o modelo não supera a média fora da amostra.

Atividades com os mesmos KOs podem gerar métricas e estimativas idênticas; os rótulos do BioRemPP foram mantidos separados e não representam evidências independentes. Resultados por atividade são hipóteses exploratórias, sujeitas a sobreposição funcional e confundimento taxonômico. Ausência no contraste significa ausência de anotação no BioRemPP, não prova de ausência biológica do gene/atividade. A contagem de KO por atividade também é parte da riqueza total; efeitos ajustados por riqueza total são associações condicionais, não efeitos causais independentes.

## Rastreabilidade
BioRemPP: `BioRemPP_Results (9).csv`; planilha: `DCPIP .xlsx`; JSONs: `dcpips_measurements_normalized.json`, `dcpips_repeated_consolidated_measurements_normalized.json`; KEGG: `KEGG_Results (1).csv`; HADEG: `HADEG_Results (4).csv`. Scripts: `scripts/analyze_dcpip_enzyme_extended_v9.py`.
Tabelas CSV detalhadas, critérios de elegibilidade e exclusões ficam em `tables/`.
