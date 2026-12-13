# Extended V8 — modelos por bloco, influência e comparação entre abas

## Escopo e unidade de análise
A análise usa as réplicas técnicas positivas já agregadas por isolado × tratamento × bloco experimental (média das replicatas válidas). Os blocos permanecem identificados. Nos modelos, o DCPIP é a resposta, os KOs são preditores padronizados por desvio-padrão, tratamento e bloco são efeitos fixos; o GEE Gaussiano usa estrutura de trabalho independente e erro-padrão robusto agrupado por isolado. As correlações principais e análises de influência usam uma média por isolado × tratamento, evitando que repetições do mesmo isolado aumentem artificialmente o n.
As abas Júlia e José são tratadas como fontes/execuções distintas. A comparação pareada é apenas para isolados e tratamentos observados em ambas; não pressupõe protocolos idênticos.

## GEE ajustado por tratamento e bloco
A inclinação reportada é a variação esperada de DCPIP (%) por 1 DP na contagem de KO, específica por tratamento, com ajuste por bloco e erro agrupado por isolado. É análise exploratória; os q-values corrigem os 32 efeitos (2 fontes × 4 tratamentos × 4 preditores).

| Fonte | Tratamento | Preditor | Isolados | Inclinação/DP KO (IC95%) | p robusto | q BH |
|---|---|---|---:|---:|---:|---:|
| Jose | PL1 | Aliphatic | 23 | -4.38 (-7.22, -1.54) | 0.003 | 0.035 |
| Jose | PL2 | Aliphatic | 23 | -2.95 (-4.86, -1.04) | 0.002 | 0.035 |
| Jose | PP1 | Aliphatic | 23 | -0.59 (-2.93, +1.74) | 0.618 | 0.760 |
| Jose | PP2 | Aliphatic | 23 | -0.95 (-3.02, +1.13) | 0.370 | 0.515 |
| Jose | PL1 | Aromatic | 23 | -3.52 (-6.42, -0.62) | 0.017 | 0.065 |
| Jose | PL2 | Aromatic | 23 | -3.25 (-5.82, -0.67) | 0.013 | 0.065 |
| Jose | PP1 | Aromatic | 23 | +0.55 (-1.93, +3.03) | 0.662 | 0.769 |
| Jose | PP2 | Aromatic | 23 | -0.86 (-3.15, +1.42) | 0.459 | 0.613 |
| Jose | PL1 | Polyaromatic | 23 | -1.35 (-3.67, +0.97) | 0.255 | 0.430 |
| Jose | PL2 | Polyaromatic | 23 | -3.32 (-6.07, -0.56) | 0.018 | 0.065 |
| Jose | PP1 | Polyaromatic | 23 | -0.03 (-2.11, +2.04) | 0.976 | 0.984 |
| Jose | PP2 | Polyaromatic | 23 | -2.81 (-5.51, -0.12) | 0.041 | 0.101 |
| Jose | PL1 | KOs totais | 23 | -3.73 (-6.22, -1.24) | 0.003 | 0.035 |
| Jose | PL2 | KOs totais | 23 | -2.74 (-4.69, -0.80) | 0.006 | 0.037 |
| Jose | PP1 | KOs totais | 23 | -0.05 (-2.58, +2.49) | 0.971 | 0.984 |
| Jose | PP2 | KOs totais | 23 | -2.12 (-5.04, +0.79) | 0.154 | 0.289 |
| Julia | PL1 | Aliphatic | 35 | +3.51 (+1.02, +6.01) | 0.006 | 0.037 |
| Julia | PL2 | Aliphatic | 35 | +3.00 (+0.12, +5.87) | 0.041 | 0.101 |
| Julia | PP1 | Aliphatic | 35 | +3.37 (-0.41, +7.15) | 0.080 | 0.160 |
| Julia | PP2 | Aliphatic | 35 | -2.22 (-4.53, +0.09) | 0.060 | 0.128 |
| Julia | PL1 | Aromatic | 35 | +2.86 (+0.57, +5.15) | 0.014 | 0.065 |
| Julia | PL2 | Aromatic | 35 | +3.04 (+0.33, +5.75) | 0.028 | 0.089 |
| Julia | PP1 | Aromatic | 35 | +3.51 (+0.20, +6.82) | 0.038 | 0.101 |
| Julia | PP2 | Aromatic | 35 | -1.02 (-4.33, +2.29) | 0.546 | 0.699 |
| Julia | PL1 | Polyaromatic | 35 | +0.03 (-2.75, +2.80) | 0.984 | 0.984 |
| Julia | PL2 | Polyaromatic | 35 | +1.25 (-1.28, +3.79) | 0.333 | 0.488 |
| Julia | PP1 | Polyaromatic | 35 | +0.14 (-3.47, +3.76) | 0.938 | 0.984 |
| Julia | PP2 | Polyaromatic | 35 | -1.32 (-3.79, +1.14) | 0.292 | 0.468 |
| Julia | PL1 | KOs totais | 35 | +1.35 (-1.40, +4.11) | 0.336 | 0.488 |
| Julia | PL2 | KOs totais | 35 | +2.17 (-1.11, +5.44) | 0.194 | 0.346 |
| Julia | PP1 | KOs totais | 35 | +0.90 (-3.30, +5.11) | 0.673 | 0.769 |
| Julia | PP2 | KOs totais | 35 | -2.99 (-6.04, +0.06) | 0.054 | 0.124 |

Na varredura GEE completa, 5 inclinações permanecem abaixo de q<0,05: Jose Aliphatic–PL1 (inclinação=-4.38, q=0.035); Jose Aliphatic–PL2 (inclinação=-2.95, q=0.035); Jose KOs totais–PL1 (inclinação=-3.73, q=0.035); Jose KOs totais–PL2 (inclinação=-2.74, q=0.037); Julia Aliphatic–PL1 (inclinação=+3.51, q=0.037). A associação positiva Júlia–Aliphatic–PL1 também cruza esse limiar no modelo ajustado, embora a correlação Spearman por isolado seja menor e incerta. A diferença entre métodos mostra sensibilidade ao estimando e ao ajuste; interpretar como evidência exploratória, não confirmação.

Ajustar por bloco e cluster de isolado preserva a estrutura de repetição, mas não elimina confundimento por lote, táxon, crescimento ou composição do petróleo. Erros-padrão GEE com 23–35 clusters são aproximados; interpretar estimativas e intervalos, não só p-values. Nenhum efeito deve ser chamado de confirmatório sem validação independente.

## Leave-one-isolate-out e leave-one-genus-out
`leave_one_isolate_out.csv` recalcula Spearman após remover cada isolado individualmente; `leave_one_genus_out.csv` repete a análise removendo cada gênero. Os arquivos preservam os nomes removidos, n restante, rho completo, rho após remoção e mudança de sinal. Como os grupos taxonômicos disponíveis são coarsos e alguns raros, leave-one-genus-out é diagnóstico de dependência taxonômica, não teste de efeito causal do gênero.

## Comparação pareada Júlia–José
Foram encontrados 7 isolados com medidas e anotação compartilhadas nas duas abas: BD107, BD120, BD132, BD137, BD139, CB13, E7. A tabela `shared_isolate_dcpip_by_treatment.csv` mostra, por tratamento, os pares disponíveis, diferença Júlia−José, correlação entre fontes e Wilcoxon pareado com BH nos quatro tratamentos. `shared_isolate_ko_dcpip_direction.csv` compara a direção KO–DCPIP em cada fonte usando o mesmo conjunto pareado por tratamento/classe.

| Tratamento | Pares | Média Júlia | Média José | Diferença média | Spearman entre abas | Wilcoxon p | q BH |
|---|---:|---:|---:|---:|---:|---:|---:|
| PL1 | 7 | 74.5 | 65.3 | +9.3 | -0.07 | 0.375 | 0.688 |
| PL2 | 6 | 78.5 | 77.7 | +0.8 | +0.20 | 0.562 | 0.688 |
| PP1 | 7 | 69.9 | 72.3 | -2.4 | +0.36 | 0.688 | 0.688 |
| PP2 | 7 | 59.0 | 68.2 | -9.2 | +0.57 | 0.375 | 0.688 |
Nenhuma diferença pareada de DCPIP entre as abas permanece significativa após BH nos quatro tratamentos (q Wilcoxon >0,05). PL1 mostra média Júlia−José de +9,3 pontos percentuais e PP2 de −9,2, mas cada comparação tem apenas 6–7 pares e alta incerteza.

Na comparação restrita aos pares, a direção da associação KO–DCPIP coincide entre as abas em 10 de 16 combinações avaliáveis. Com poucos isolados compartilhados, estes sinais têm baixa resolução e não substituem a análise em cada aba.

A comparação pareada tem amostra pequena e pode refletir diferenças de data, lote, operador, inóculo ou protocolo. Correlação entre abas mede concordância de ranking, enquanto diferença pareada mede deslocamento médio; são perguntas distintas. Não combinar as duas abas como se fossem réplicas intercambiáveis sem confirmar o desenho laboratorial.

## Hipóteses focais
Foram selecionados cinco contrastes focais a partir da exploração inicial: Aliphatic × PL1/PP1 em Júlia; riqueza total e Aliphatic × PL1 em José; Polyaromatic × PP2 em José. Eles não foram pré-registrados. Os p-values Spearman são corrigidos entre os cinco candidatos; a tabela também mostra o q-value GEE corrigido no conjunto completo de 32 efeitos, mais conservador para interpretar estes dados exploratórios.

| Fonte | Tratamento | Preditor | n | ρ Spearman | p bruto | q focal | Inclinação GEE/DP (IC95%) | p GEE | q GEE 32 testes |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Julia | PL1 | Aliphatic | 35 | +0.24 | 0.162 | 0.202 | +3.51 (+1.02, +6.01) | 0.006 | 0.037 |
| Julia | PP1 | Aliphatic | 35 | +0.16 | 0.371 | 0.371 | +3.37 (-0.41, +7.15) | 0.080 | 0.160 |
| Jose | PL1 | KOs totais | 23 | -0.44 | 0.037 | 0.061 | -3.73 (-6.22, -1.24) | 0.003 | 0.035 |
| Jose | PL1 | Aliphatic | 23 | -0.46 | 0.028 | 0.061 | -4.38 (-7.22, -1.54) | 0.003 | 0.035 |
| Jose | PP2 | Polyaromatic | 23 | -0.49 | 0.017 | 0.061 | -2.81 (-5.51, -0.12) | 0.041 | 0.101 |

| Contraste focal | Faixa leave-one-isolate-out ρ | Isolado mais influente | Faixa leave-one-genus-out ρ | Gênero que mais atenua | Mudança de sinal? |
|---|---:|---|---:|---|---|
| Julia Aliphatic–PL1 | [+0.17, +0.32] | BD132 (Δρ=+0.08) | [+0.17, +0.40] | Staphylococcus, n=1 (ρ=+0.17) | não |
| Julia Aliphatic–PP1 | [+0.08, +0.24] | BD132 (Δρ=+0.08) | [+0.08, +0.37] | Staphylococcus, n=1 (ρ=+0.08) | não |
| Jose KOs totais–PL1 | [-0.55, -0.38] | BD161 (Δρ=-0.11) | [-0.55, -0.25] | Bacillus, n=11 (ρ=-0.25) | não |
| Jose Aliphatic–PL1 | [-0.56, -0.41] | BD161 (Δρ=-0.10) | [-0.56, -0.20] | Bacillus, n=11 (ρ=-0.20) | não |
| Jose Polyaromatic–PP2 | [-0.57, -0.43] | BD120 (Δρ=-0.08) | [-0.56, -0.43] | Enterobacter, n=1 (ρ=-0.43) | não |

Os contrastes foram escolhidos por serem sinais de maior interesse observados na primeira exploração; esta seleção a partir dos próprios dados pode inflar os efeitos. A correção focal reduz, mas não remove, esse viés de seleção. Para alegações sobre este conjunto, priorizar q GEE corrigido nos 32 efeitos, e não apenas q focal. O próximo passo adequado é confirmação em novos ensaios com isolados e desfechos definidos antes da análise.

## Leitura conjunta e próximos passos
Os resultados positivos de Júlia para Aliphatic em PL1/PP1 devem ser mantidos como hipóteses específicas da fonte, não generalizados. Os sinais negativos em José devem ser apresentados junto à discrepância entre abas e à pequena amostra pareada. Uma análise conjunta pode ser considerada depois de confirmar equivalência de protocolo e usar modelo com efeito de fonte/interação fonte×KO; com apenas sete isolados compartilhados, a estimativa de interação terá baixa potência.
Prioridades práticas: (1) repetir os contrastes focais com mesma origem de petróleo e desenho balanceado; (2) registrar biomassa/crescimento, lote, inóculo e controles; (3) manter triplicatas técnicas dentro da amostra experimental, sem tratá-las como isolados independentes; (4) medir desaparecimento de hidrocarbonetos por método químico, usando DCPIP como desfecho complementar; (5) validar os sinais em isolados escolhidos para cobrir contagens KO baixas/altas e diferentes táxons.

## Saídas reproduzíveis
- `tables/gee_block_adjusted_models.csv` — GEE por preditor/fonte com bloco fixo e cluster de isolado.
- `tables/leave_one_isolate_out.csv` e `tables/leave_one_genus_out.csv` — influência individual e taxonômica.
- `tables/shared_isolate_dcpip_by_treatment.csv` — comparação pareada de DCPIP por fonte.
- `tables/shared_isolate_ko_dcpip_direction.csv` — direção KO–DCPIP na interseção de isolados.
- `tables/focal_hypothesis_tests.csv` — hipóteses focais com correção BH.
- `figures/04_shared_isolates_julia_jose_paired_dcpip.png` — trajetórias pareadas por tratamento.
