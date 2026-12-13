# Extended v5: reavaliação de hipóteses funcionais e DCPIP

## Pergunta e hipótese nominada

A análise reavalia, sem corte de DCPIP, o sinal exploratório previamente observado em PP2 para a contagem KEGG de KOs associados a alkane/alkene. A hipótese foi nominada a partir da extended_v4 e, portanto, esta rodada é uma análise de sensibilidade/reavaliação, não uma validação independente.

## Dados e método

A integração contém 201 linhas isolado-tratamento, com 51 isolados. PP2 tem 48 observações disponíveis. Nenhum valor foi removido por cutoff nesta análise principal. Foram testadas sete contagens funcionais pré-especificadas em quatro tratamentos (quando variáveis), usando Spearman parcial por ranks, ajustado pela riqueza KO total e gênero; q-values BH foram calculados globalmente sobre a família de testes. ICs foram estimados por bootstrap estratificado por gênero para a hipótese nominada.

## Resultado da hipótese nominada

Em PP2 sem filtro, a associação ajustada foi rho=0.538, p=0.001246, q=0.0349, n=48, IC95% bootstrap [0.248, 0.795].
Como sensibilidade, dentro de DCPIP >50%, PP2 apresentou rho=0.737, p=0.0004819, n=29. A comparação permite avaliar quanto o filtro alterou o sinal; não deve ser usada como evidência independente.
Na análise leave-one-genus-out, rho variou de 0.094 a 0.631 após excluir um gênero por vez.
Dentro de Bacillus em PP2, rho parcial=0.683, p=0.0006462, q=0.0006462, n=22.
Em Bacillus, retirar um isolado por vez manteve rho entre 0.645 e 0.771; fração de estimativas positivas=1.00.
No subconjunto com quatro tratamentos completos, PP2 teve rho=0.538, p=0.001246, n=48; esse subconjunto não é validação independente.

## Figuras

- `01_nominated_alkane_alkene_partial_association.png`: resíduos rankeados após ajuste por riqueza KO e gênero, sem excluir DCPIP baixo.
- `02_nominated_alkane_alkene_effects.png`: efeito parcial por tratamento com IC bootstrap estratificado por gênero.

- `03_pp2_bacillus_alkane_alkene.png`: associação bruta dentro de Bacillus em PP2; estimativa anotada ajusta riqueza KO.

## Interpretação e limites

O resultado mais plausível é específico: em PP2, a contagem KEGG alkane/alkene associa-se positivamente ao DCPIP mesmo sem cutoff, após ajuste por riqueza KO e gênero, com q<0,05 e IC bootstrap acima de zero. Dentro de Bacillus, a associação também é positiva e permanece ao excluir cada isolado individualmente. Entretanto, a estimativa enfraquece fortemente quando Bacillus é removido; portanto, não deve ser generalizada aos demais gêneros nem apresentada como assinatura universal dos isolados.
Há ainda discordância entre fontes: a contagem HADEG de Alkanes se associa negativamente ao DCPIP em PP2 (rho=-0,499; q=0,0435). Como as classificações podem abranger conjuntos de KOs diferentes, isso não é uma replicação concordante e requer auditoria de quais KOs compõem cada contagem. A hipótese KEGG é biologicamente plausível para priorização, mas ainda provisória.
As análises são exploratórias e a hipótese foi nominada após observar a extended_v4; esta reavaliação não é validação independente. Contagens anotacionais representam potencial, não expressão gênica nem remoção química. Confirmação exige validação independente e medida direta dos hidrocarbonetos.

## Reprodução

Execute `python scripts/analyze_dcpip_hypotheses_extended_v5.py`. Os arquivos de entrada e as versões anteriores não são modificados.
