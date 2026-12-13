# Extended V8 — KOs compartilhados e exclusivos

## Pergunta e definições
Esta análise explora se a resposta DCPIP acompanha (a) a riqueza de KOs BioRemPP compartilhados por todos os isolados com DCPIP válido e anotação em cada aba, ou (b) a riqueza de KOs presentes em um isolado e ausentes em todos os demais isolados da mesma aba. Os conjuntos de Júlia e José foram definidos separadamente; não se misturaram fontes/lotes.
A análise foi calculada por classe BioRemPP: total, Aliphatic, Aromatic e Polyaromatic. Um KO é contado uma vez por isolado e classe. Foram mantidos somente resultados DCPIP positivos válidos, seguindo o parser Extended V8. As réplicas e blocos foram resumidos em uma média por isolado × tratamento para impedir pseudorreplicação.

## Limitação do core compartilhado
Por definição, todo KO no core está presente em todos os isolados do conjunto. Logo, o número de KOs compartilhados é constante entre isolados (também dentro de cada classe) e não existe variação de preditor para estimar uma correlação com DCPIP. As figuras core mostram os pontos sobre a contagem constante, com pequeno jitter horizontal apenas para separar pontos sobrepostos; a linha tracejada marca o valor real. Não se ajustou tendência e a correlação é reportada como não estimável, não como correlação zero.
Contagem de KOs do core por fonte e classe:
| Fonte | Total | Aliphatic | Aromatic | Polyaromatic |
|---|---:|---:|---:|---:|
| Julia | 44 | 9 | 3 | 6 |
| Jose | 22 | 5 | 0 | 3 |
A parte de KOs exclusivos testa uma hipótese correlacional estimável: se maior riqueza funcional exclusiva por isolado está associada a DCPIP maior ou menor. Exclusividade é relativa ao conjunto analisado, portanto muda se a composição de isolados incluídos mudar.

## Figuras
- `figures/02_julia_shared_core_dcpip_biorempp.png` — core compartilhado, Júlia.
- `figures/02_julia_isolate_unique_dcpip_biorempp.png` — KOs exclusivos, Júlia.
- `figures/02_jose_shared_core_dcpip_biorempp.png` — core compartilhado, José.
- `figures/02_jose_isolate_unique_dcpip_biorempp.png` — KOs exclusivos, José.

## Tabelas
- `tables/shared_unique_ko_membership.csv`: identidade de cada KO core ou exclusivo, por fonte, isolado e classe.
- `tables/shared_unique_ko_counts.csv`: contagens core/exclusivas por isolado e classe.
- `tables/shared_unique_dcpip_correlations.csv`: Spearman por tratamento e classe; p-values não ajustados, exploratórios.
- `tables/shared_unique_cohorts.csv`: isolados usados para definir cada universo.
- `tables/{source}_{partition}_dcpip_points.csv`: pontos usados nos gráficos; um ponto por isolado e tratamento.

## Interpretação
Uma associação com KOs exclusivos pode indicar que funções anotadas restritas a determinados isolados acompanham diferenças de DCPIP, mas não demonstra que esses KOs causam a resposta nem que os genes são expressos. KOs compartilhados podem ser biologicamente importantes como capacidade basal comum, mas sua contagem não explica diferenças de DCPIP dentro do conjunto; para testá-los seriam necessários dados de expressão/atividade ou variação de presença/ausência em outra coorte.
## Resultado exploratório dos KOs exclusivos
O menor p-value entre os 32 testes estimáveis foi para Jose–PL1, Aliphatic KOs: ρ=-0.45, p=0.031, q-BH=0.994 (n=23 isolados). Nenhuma associação permaneceu abaixo de q<0,05 após correção de Benjamini–Hochberg. Assim, o sinal nominal é uma hipótese para acompanhamento, não evidência robusta nesta análise.
Os testes de Spearman são descritivos; os p-values foram ajustados por Benjamini–Hochberg conjuntamente nos 32 testes de KOs exclusivos (2 fontes × 4 tratamentos × 4 métricas). O DCPIP é um indicador redox do ensaio e não comprova, sozinho, remoção química de hidrocarbonetos.

Planilha DCPIP: `DCPIP .xlsx`. Tabela de anotação: `BioRemPP_Results (9).csv`.
