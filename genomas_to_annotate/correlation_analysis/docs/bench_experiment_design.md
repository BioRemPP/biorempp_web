# Proposta de desenho experimental de bancada

## Objetivo

Validar a relacao entre anotacao funcional, atividade indicada por DCPIP e remocao direta de hidrocarbonetos, separando efeitos de tipo/origem do petroleo, crescimento e isolado.

## Fase 1: confirmacao DCPIP em isolados

- Incluir os 51 isolados com BioRemPP/KO utilizavel.
- Usar desenho fatorial por isolado: PL1, PL2, PP1 e PP2, com tres replicatas biologicas independentes por condicao. Isso corresponde a 612 culturas inoculadas (51 x 4 x 3), antes dos controles.
- Padronizar meio, concentracao e lote de petroleo, inoculo inicial, temperatura, agitacao e tempo de incubacao. Randomizar posicoes/ordem e registrar lote ou dia como bloco.
- Medir DCPIP em serie temporal e crescimento (OD ou CFU) nas mesmas culturas. Definir antecipadamente uma metrica primaria de atividade temporal, preferencialmente AUC ou taxa de mudanca, e manter o endpoint final como secundario.
- Incluir branco abiotico por combinacao de petroleo/lote para controlar alteracao quimica nao biologica, controle positivo de atividade, controle de crescimento sem petroleo e controle de meio/reagente. Executar controles em triplicata por bloco.
- Modelar DCPIP com tipo de petroleo, origem, KOs e interacoes pre-especificadas; incluir isolado e bloco experimental como efeitos de agrupamento. Tratar as leituras sucessivas do mesmo frasco como medidas repetidas, nao como replicatas independentes.

## Fase 2: confirmacao quimica direcionada

- Usar `../results/tables/uc83_compound_candidate_ranking.csv`, ordenado por desvio-padrao do score entre isolados, prevalencia de anotacao e ordem alfabetica. Revisar os candidatos nessa ordem e selecionar os tres primeiros de cada classe que passem por verificacao de identidade/estrutura, pertinencia como substrato relacionado ao petroleo e disponibilidade de padrao analitico. Se menos de tres por classe passarem, executar somente os elegiveis e registrar o motivo; nao substituir por um composto sem pertinencia confirmada.
- Para cada composto elegivel, escolher quatro isolados: dois no extremo superior e dois no inferior do score UC-8.3, incluindo score zero quando esse for o extremo inferior observado. Formar primeiro pares alto/baixo do mesmo genero; dentro desse criterio, minimizar a diferenca de riqueza KO total e desempatar pelo codigo do isolado. Se nao for possivel parear no mesmo genero, usar os isolados mais proximos em riqueza KO total e documentar a diferenca taxonomica.
- Medir o composto residual por GC-MS ou metodo cromatografico validado, junto com DCPIP e crescimento. Usar tres replicatas biologicas por isolado-composto e controles abioticos de substrato e controles de crescimento sem substrato.
- A medida cromatografica de desaparecimento do substrato e o desfecho confirmatorio de degradacao; DCPIP e crescimento sao desfechos complementares.

## Fase 3: consorcios

- Comparar cada consorcio candidato com suas monoculturas e controles, usando as mesmas condicoes relevantes para sua classe-alvo.
- Medir DCPIP, crescimento e remocao quimica direta. Avaliar o efeito da mistura contra a resposta esperada a partir das monoculturas para distinguir complementaridade de simples adicao de biomassa.
- Executar esta fase depois da confirmacao individual, para evitar atribuir a um consorcio um sinal que possa ser explicado por um membro dominante.

## Analise e controles de qualidade

- Confirmar identificacao dos isolados e padronizar densidade do inoculo antes da incubacao.
- Manter a unidade experimental como cultura biologica independente. Leituras em multiplos tempos e replicatas tecnicas permanecem aninhadas nessa cultura.
- Ajustar tipo/origem do petroleo, anotacao KO e interacoes; incluir bloco experimental e efeito de isolado. Controlar multiplicidade nos testes de KOs/compostos e relatar intervalos de confianca e tamanhos de efeito.
- Planejar repeticao ou balanceamento adicional caso haja falha de crescimento, contaminacao, sinal fora da faixa ou perda de amostras. Ausencias nao devem ser substituidas por zero.

## Limites de planejamento

O ranking UC-8.3 mede cobertura anotacional no conjunto BioRemPP e nao prediz sozinho biodegradabilidade ou disponibilidade do composto. A selecao final depende de disponibilidade de padroes analiticos e da validacao do metodo cromatografico. Confirmar tambem que cada isolado pode ser cultivado e que as designacoes taxonomicas estao suficientemente resolvidas para os pareamentos planejados.
