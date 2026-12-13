# Sensibilidade a observações influentes: extended_v2

## Objetivo e dados

Esta extensão reavalia as dispersões de KOs BioRemPP e DCPIP por tratamento, comparando OLS, regressão robusta Huber, diagnósticos de influência e remoção leave-one-isolate-out (LOO). Foram usados 201 pares isolado-tratamento, mantendo os nulos ausentes; a figura de PP2 tem 48 observações.
As entradas são as médias isolado-tratamento já consolidadas em `results/extended/tables/dcpip_treatment_means_long.csv`. Portanto, esta análise avalia influência entre isolados, não a variação dentro das réplicas originais.

## Interpretação estatística

Um ponto distante do agrupamento pode ser extremo em DCPIP, ter alto leverage por sua contagem de KOs, ou ser influente na inclinação; esses conceitos não são equivalentes. Foram sinalizados separadamente resíduos studentizados |r|>3, Cook's distance >4/n, leverage >2p/n e |DFFITS|>2√(p/n), com p=2 parâmetros. Esses limites são regras de triagem, não critérios automáticos de exclusão.
No conjunto, 18 observações-tratamento ativaram pelo menos uma regra; 2 tiveram resíduo studentizado absoluto >3. A identidade e a métrica de cada alerta estão na tabela de diagnósticos.

## Resultados por tratamento

| Tratamento | n | OLS/DP (IC95%) | Huber/DP (IC95% bootstrap) | Spearman rho (q) | Alertas | Faixa das inclinações LOO |
|---|---:|---:|---:|---:|---:|---:|
| PL1 | 51 | -2.31 (-6.84, 2.21) | -2.95 (-7.34, 1.19) | -0.23 (q=0.137) | 6 | -3.83 a -1.69 |
| PL2 | 51 | -0.98 (-4.83, 2.87) | -2.19 (-4.90, 1.61) | -0.18 (q=0.203) | 4 | -2.81 a -0.48 |
| PP1 | 51 | -2.85 (-8.01, 2.31) | -3.80 (-9.50, 1.77) | -0.33 (q=0.034) | 4 | -4.86 a -2.23 |
| PP2 | 48 | -8.11 (-13.96, -2.26) | -7.90 (-12.48, -4.05) | -0.44 (q=0.008) | 4 | -9.19 a -7.49 |

OLS/DP e Huber/DP são mudanças esperadas em pontos percentuais de DCPIP por um desvio-padrão de riqueza KO. A comparação da inclinação robusta com OLS e a distribuição LOO indicam se o sinal depende de observações individuais; Spearman verifica associação monotônica sem exigir linearidade.
A presença de alertas não justifica apagar amostras. Uma associação que muda de magnitude, direção ou inferência entre OLS, Huber e LOO deve ser relatada como sensível. Quando métodos concordam em direção e magnitude aproximada, isso reduz a preocupação com influência pontual, mas não remove confundimento por táxon, tamanho/completude do genoma, crescimento ou lote experimental.

## Implicações para os resultados anteriores

Na análise estendida original, a associação mais evidente ocorreu em PP2, enquanto as inclinações OLS de PL1, PL2 e PP1 têm intervalos que incluem zero. A inspeção da figura identifica em PL1 três respostas baixas afastadas do agrupamento principal: BD161 (20.96), BD95 (23.89) e BD2 (27.15). Em PL2, BD147 (77 KOs; DCPIP 78.86) é um ponto de alto leverage no extremo inferior de KOs, enquanto BD2 (147 KOs; 29.48) tem resíduo studentizado -3.85 e Cook's distance 0.63. Para PP1, BD2 (147 KOs; 11.99) também tem resíduo studentizado -3.10 e Cook's distance 0.45; a amplitude vertical continua alta. Os critérios indicam influência, não erro de medição.
Na sensibilidade, OLS e Huber mantêm inclinações negativas nos quatro tratamentos. Em PP2, as estimativas são próximas (OLS -8.11; Huber -7.90 pontos por DP de KOs), Spearman rho=-0.44 (q=0.008) e as inclinações LOO permanecem entre -9.19 e -7.49. Portanto, a associação de PP2 não parece depender de um único isolado. Em PP1, Spearman é -0.33 (q=0.034), mas OLS/Huber têm IC incluindo zero; isso sugere associação monotônica exploratória, não efeito linear robusto confirmado. Para PL1 e PL2, Spearman também é negativo, mas não significativo após BH. A diferença entre testes reflete forma da relação, dispersão e tamanho amostral, e merece reavaliação em réplica independente.

## Proposta de repetição experimental

1. **Auditoria antes da repetição:** conferir identificadores, transcrição, normalização e associação entre amostras e tratamentos para todos os pontos sinalizados; verificar registros de placa, lote, inóculo, biomassa, tempo e controles. Excluir somente erros técnicos documentados, preservando o valor original e justificativa.
2. **Repetição balanceada:** priorizar os isolados sinalizados e controles próximos ao centro do agrupamento; incluir todos os quatro tratamentos (PL1, PL2, PP1, PP2) no mesmo desenho balanceado, distribuídos aleatoriamente entre placas/lotes. Usar réplicas biológicas independentes e replicação técnica aninhada, registrando-as separadamente.
3. **Medidas adicionais:** medir crescimento/biomassa e DCPIP em série temporal, incluir controles abióticos e positivo, e padronizar concentração de óleo, inóculo e leitura. Quando a hipótese for degradação, incluir desaparecimento químico de hidrocarbonetos (por exemplo, GC) como desfecho direto; DCPIP é resposta redox indireta.
4. **Plano analítico prévio:** manter todas as observações válidas na análise principal; ajustar modelo pareado/misto com isolado e lote, reportar estimativa e IC, e definir Huber/Spearman/LOO como sensibilidades. Não selecionar ou excluir isolados apenas porque alteram o p-valor. Confirmar a natureza das triplicatas antes de especificar a estrutura de erro.
5. **Critério para avançar:** tratar associação como reproduzível se direção e ordem de magnitude forem consistentes em lotes independentes, com incerteza aceitável, e se a relação aparecer também no desfecho químico direto. Uma associação isolada em PP2 não deve ser generalizada aos outros tratamentos sem evidência de interação replicada.

## Figuras e tabelas

- `../figures/01_scatter_robust_influence.png`: dispersões com ajuste OLS, Huber e alertas diagnósticos identificados.
- `../figures/02_ols_vs_huber_slopes.png`: inclinações por tratamento com intervalos de confiança/bootstrap.
- `../figures/03_leave_one_out_sensitivity.png`: distribuição da inclinação ao remover um isolado por vez.
- `../tables/outlier_robustness_by_treatment.csv`: resumo OLS/Huber/Spearman por tratamento.
- `../tables/influence_diagnostics_by_isolate.csv`: estatísticas de influência e regras acionadas para cada observação.
- `../tables/leave_one_isolate_out_slopes.csv`: estimativas após cada remoção individual.

## Reprodutibilidade

Script: `../../scripts/analyze_dcpip_outlier_sensitivity.py`. Bootstrap Huber: 1000 reamostragens por tratamento; semente fixa 142026. A execução usa exclusivamente outputs consolidados da análise `extended` e escreve nesta pasta, sem substituir os resultados anteriores.
