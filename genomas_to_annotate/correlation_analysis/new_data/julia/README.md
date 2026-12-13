# DCPIP da aba Júlia

Este conjunto transcreve os resultados percentuais de todos os blocos presentes na aba `Júlia` do arquivo `../DCPIP .xlsx`. Conforme orientacao do usuario, todos os registros dessa aba foram atribuidos a origem Júlia, mesmo quando um subtitulo interno do bloco cita outra identificacao. Os subtitulos internos e as linhas/celulas de origem ficam preservados nos metadados e registros para auditoria.

## Arquivos

- `julia_dcpip_measurements_normalized.json`: medidas em formato normalizado compativel com o schema DCPIP do projeto.
- `build_julia_dcpip_json.py`: script reprodutivel que le a aba `Júlia` e gera o JSON.
- `requirements.txt`: dependencia necessaria para ler o arquivo XLSX.

## Regras aplicadas

- Foram usados os tres valores percentuais de cada isolado e tratamento (`PL1`, `PL2`, `PP1`, `PP2`). Leituras decimais brutas e a coluna-resumo `média` nao foram adicionadas como replicatas.
- Linhas `controle` definem os blocos, mas nao sao consideradas isolados.
- Celulas vazias, resultados iguais ou inferiores a zero, erros de formula (por exemplo, `#VALUE!`) e outros valores nao numericos foram omitidos, sem substituicao por zero. As quantidades excluidas por categoria estao nos metadados do JSON.
- Blocos diferentes e linhas repetidas para o mesmo isolado foram mantidos separados pelo campo `source_block`.
- Taxonomia nao informada na planilha foi deixada como `null`; taxons existentes na transcricao DCPIP anterior foram reaproveitados sem reinterpretacao.
- A execucao atual reteve 1.331 replicatas de 108 isolados em seis blocos; omitiu 25 celulas vazias, 30 resultados nao positivos e 6 erros de formula/celula.

Com `openpyxl` instalado (`python -m pip install -r requirements.txt`), execute `python build_julia_dcpip_json.py` para regenerar o JSON. A planilha-fonte e os arquivos DCPIP existentes nao sao modificados.
