# Extended V8 — figura inicial DCPIP × BioRemPP

## Escopo
Foram geradas somente as figuras iniciais de dispersão, uma para a aba Júlia e outra para a aba José. Cada figura contém os quatro tratamentos (PL1, PL2, PP1, PP2) e quatro medidas de riqueza: KOs BioRemPP totais, Aliphatic, Aromatic e Polyaromatic.

## Método de integração
Os valores de DCPIP foram lidos diretamente das abas correspondentes de `DCPIP .xlsx`. Replicatas em branco, erro, não numéricas ou menores/iguais a zero foram excluídas. Para cada isolado, tratamento e bloco experimental, foi calculada a média aritmética das replicatas positivas disponíveis. Blocos distintos foram mantidos como observações separadas; a figura não os trata como novos isolados independentes.
A contagem BioRemPP foi calculada como número de KOs distintos por isolado, usando a tabela `BioRemPP_Results (9).csv`. Contagens de classe são interseções do isolado e KO distinto com a classe BioRemPP exata. Isolados sem correspondência na tabela BioRemPP foram excluídos; ausência de KO de uma classe para um isolado anotado corresponde a contagem zero.

## Figuras e tabelas
- `figures/01_julia_dcpip_vs_biorempp_ko_counts.png`
- `figures/01_jose_dcpip_vs_biorempp_ko_counts.png`
- `tables/*_figure1_scatter_points.csv`: pontos por isolado, tratamento e bloco, incluindo as quatro contagens KO.
- `tables/*_figure1_replicates_matched.csv`: medições de réplica válidas após correspondência BioRemPP.
- `tables/*_figure1_summary.csv`: n, número de isolados e correlação de Spearman descritiva por painel. Os testes são não ajustados e exploratórios; pontos repetidos de blocos não constituem observações independentes.

## Proveniência e cobertura

| Fonte | Aba | Blocos detectados | Réplicas válidas na aba | Réplicas excluídas sem match | Réplicas com match | Isolados com match |
|---|---|---:|---:|---:|---:|---:|
| Julia | `Júlia` | 6 | 1331 | 850 | 481 | 35 |
| Jose | `José` | 6 | 378 | 15 | 363 | 23 |

Os intervalos sombreados das retas são IC de 95% do ajuste linear simples, apresentados para visualização e não como inferência confirmatória. A correlação de Spearman resume monotonicidade, mas os blocos repetidos podem incluir o mesmo isolado; resultados devem ser interpretados como triagem exploratória. DCPIP é indicador redox do ensaio e não demonstra, por si só, remoção química dos hidrocarbonetos.

### Rastreabilidade
Planilha de origem: `DCPIP .xlsx`. BioRemPP: `BioRemPP_Results (9).csv`. O script registra contagens de valores excluídos por planilha e preserva bloco, linha, tratamento e réplica nos arquivos de dados.
