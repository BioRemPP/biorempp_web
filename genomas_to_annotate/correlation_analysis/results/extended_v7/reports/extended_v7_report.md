# Extended v7 — Hipóteses DCPIP, robustez taxonômica e convergência funcional

## Perguntas científicas

1. A resposta do mesmo isolado é consistente entre origens dentro de petróleo leve e pesado?
2. Associações entre DCPIP e riqueza/classe funcional permanecem após ajuste por gênero?
3. Os sinais para vias/compostos têm direção compatível entre tratamentos e bancos?
4. O sinal PP2 observado anteriormente depende de um gênero específico?
5. Perfis funcionais generalizam a resposta para gêneros ausentes do treino?

6. A diversidade de genes por atividade enzimática e os scores UC-8.3 acrescentam sinais específicos ao DCPIP?

## Método e universo

Integração de 51 isolados com BioRemPP, KEGG, HADEG e DCPIP; 201 médias isolado-tratamento (PL1=51, PL2=51, PP1=51, PP2=48).
As medidas do JSON foram agregadas por isolado e tratamento; valores ausentes foram mantidos ausentes. Não foi aplicado cutoff. O grupo taxonômico de ajuste preserva Bacillus e Stutzerimonas separadamente e agrega os gêneros restantes em Other.
GEE Gaussiano com correlação exchangeable por isolado estima inclinações por tratamento; associações parciais usam ranqueamento e ajuste por riqueza KO total e grupo taxonômico. A inferência por gênero limita-se a Bacillus e Stutzerimonas. Validação cruzada usa grupos de gênero inteiros fora do treino, padronização dentro de cada fold e Ridge com alpha=10.
Os valores q são BH dentro do tratamento para famílias analíticas indicadas nas tabelas. Convergência entre bases é robustez de anotação, não replicação independente, pois os bancos compartilham KOs e amostras.

## Resultados principais

No GEE ajustado por gênero, o efeito de riqueza total em PP2 foi -6.62 pontos de DCPIP por DP de KOs (IC95% -11.46 a -1.78; q=0.0632; n=48).
0 associações de features-alvo com DCPIP passaram q<0,05 no teste parcial ajustado; verificar os q-values e a prevalência nas tabelas, sem interpretar cada KO/via como evidência independente.
Dentro de Bacillus, a contagem de KOs Polyaromatic teve associação negativa com PP2 (rho=-0.60, q=0.0264, n=22) em BioRemPP::Polyaromatic, único sinal estratificado que passou q<0,05.
Nas triagens UC-4.9/4.10 por atividade enzimática e UC-8.3 por composto, q mínimos foram 0.565 e 0.132, respectivamente. São famílias exploratórias derivadas da mesma anotação e precisam de revisão funcional/química antes de priorização.
Entre os KOs compartilhados e testáveis, a concordância de sinal dos efeitos foi 1.00–1.00; 1.00–1.00 dos perfis de presença por isolado foram idênticos entre bancos. Essa identidade indica sobreposição das anotações/entradas e não constitui replicação independente; ver `shared_ko_database_concordance.csv`.
No leave-one-genus-out de PP2, a inclinação de riqueza permaneceu negativa em 15 dos 15 gêneros removidos; a figura e a tabela mostram magnitude e intervalos.
A concordância DCPIP entre origens foi rho=0.83 para petróleo leve (PL2-PL1=11.57; IC95% 9.03 a 14.11; q pareado=5.82e-12) e rho=0.34 para pesado (PP2-PP1=-2.75; IC95% -9.15 a 3.65; q pareado=0.391).
A validação cruzada por gênero não mostrou ganho consistente das features funcionais sobre o modelo de riqueza; R² negativo indica desempenho pior que a média de treino.

## Figuras

1. `01_paired_treatment_origin.png` — dispersões com linha de igualdade e Bland–Altman por tipo de petróleo.
2. `02_genus_adjusted_effects.png` — efeitos GEE da riqueza e classes BioRemPP, ajustados por grupo taxonômico.
3. `03_cross_database_feature_associations.png` — associações parciais das features BioRemPP/KEGG/HADEG por tratamento.
4. `04_cross_origin_direction_concordance.png` — compatibilidade direcional dos sinais entre origens.
5. `05_genus_stratified_associations.png` — correlações exploratórias dentro de Bacillus e Stutzerimonas.
6. `06_pp2_leave_one_genus_out.png` — sensibilidade da inclinação PP2 à remoção de cada gênero.
7. `07_genus_grouped_cv.png` — desempenho preditivo deixando gêneros inteiros fora do treino.

8. `08_enzyme_activity_associations.png` — top associações por atividade enzimática, ajustadas por riqueza e gênero.
9. `09_uc83_adjusted_compound_associations.png` — top associações dos scores UC-8.3 com DCPIP, ajustadas por riqueza e gênero.

10. `10_shared_ko_database_concordance.png` — fração de KOs compartilhados com perfil idêntico de presença por isolado entre bancos.

## Limitações

DCPIP é indicador redox do ensaio, não medida química direta de remoção de petróleo. As réplicas do JSON foram agregadas; sua natureza biológica ou técnica não está confirmada. Não há dados de expressão, biomassa, lote ou qualidade/tamanho de montagem para ajuste. O número de isolados por gênero é desigual; resultados em gêneros raros não sustentam inferência estratificada. Scores de completude e associações KO derivam das mesmas anotações; não contam como confirmação independente. Confirmação de degradação requer quantificação química direta.

## Reprodução

Execute `python scripts/analyze_dcpip_hypotheses_extended_v7.py` no ambiente definido por `requirements.txt`. Entradas e versões anteriores não são modificadas.
