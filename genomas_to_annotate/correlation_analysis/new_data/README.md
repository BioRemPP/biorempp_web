# Dados DCPIP adicionais: tabela de Jose

Este diretorio contem uma transcricao independente dos resultados percentuais de DCPIP mostrados na tabela de Jose, recebida como imagem. O arquivo segue a estrutura normalizada utilizada nos demais dados DCPIP do projeto.

## Arquivos

- `jose_dcpip_measurements_normalized.json`: medidas por isolado, tratamento e replicata.
- `build_jose_dcpip_json.py`: script para reconstruir o JSON a partir das transcricoes-fonte existentes no projeto.

## Regras de transcricao

- Foram transcritas as tres replicatas percentuais de cada tratamento (`PL1`, `PL2`, `PP1`, `PP2`). A coluna-resumo rotulada como “média” nao foi adicionada como uma quarta observacao; ela e uma estatistica derivada das replicatas.
- Linhas de controle nao foram incluidas, pois nao representam isolados.
- Replicatas em branco e valores iguais ou inferiores a zero foram omitidos, nao convertidos em zero. As contagens excluidas estao registradas nos metadados do JSON.
- Os blocos da tabela original e da repeticao de 17/04/2025 permanecem identificados por `source_block`, para nao colapsar medidas repetidas do mesmo isolado.
- A origem foi registrada como “tabela de Jose”. Os valores percentuais foram mantidos em `%`; virgulas decimais foram convertidas para pontos decimais.

## Escopo e ressalva

O JSON inclui somente os isolados visiveis na imagem. A tabela apresenta tambem leituras decimais brutas, mas elas nao foram misturadas ao campo `value`: o schema utilizado neste projeto representa o percentual DCPIP, e a imagem nao identifica de modo inequívoco a unidade/nome dessas colunas brutas. Os valores percentuais coincidem com transcricoes ja presentes em `genomas_to_annotate/cons_model/dcpips`; este arquivo os separa por proveniencia e conserva o bloco de repeticao como registro distinto.

Execute `python build_jose_dcpip_json.py` para regenerar o JSON. O script nao altera as entradas.
