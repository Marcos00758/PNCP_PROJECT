# Experimentos de comparação de fontes

O relatório principal está em [docs/auditoria_pncp_vs_comprasgov.md](../../docs/auditoria_pncp_vs_comprasgov.md). O notebook deste diretório lê os artefatos quantitativos, sem abrir o banco ou chamar endpoints.

| Arquivo | Uso |
| --- | --- |
| `config.json` | Semente, recorte, amostra e orçamento de requisições. |
| `coletar.py` | Piloto da compra conhecida e amostra estratificada. |
| `sondas.py` | Modalidade, lote, paginação e endpoints complementares. |
| `verificar_recorte.py` | Janela ampliada, continuação do recorte e sondas incrementais. |
| `sondar_csv.py` | Verifica ZIPs oficiais por intervalos de 64 KiB e extrai cabeçalhos. |
| `analisar.py` | Valida hashes, pareia registros e produz CSVs e JSON de síntese. |
| `inventariar.py` | Extrai parâmetros, modelos e status observados dos endpoints. |

Executar na raiz do projeto, com `requests` no ambiente e o SQLite existente disponível. As chamadas de rede são opt-in pelos comandos abaixo. O recálculo usa as respostas em `brutos/` e abre o SQLite em modo de leitura. Use uma cópia do snapshot original se o banco tiver sido atualizado desde a auditoria. O hash desse snapshot está em `resultados/resumo.json`.

```powershell
python experiments/comparacao_fontes/coletar.py piloto
python experiments/comparacao_fontes/coletar.py amostra
python experiments/comparacao_fontes/sondas.py
python experiments/comparacao_fontes/verificar_recorte.py
python experiments/comparacao_fontes/sondar_csv.py
python experiments/comparacao_fontes/analisar.py
python experiments/comparacao_fontes/inventariar.py
```

As coletas criam pastas datadas. Para reproduzir uma execução específica, deixe em `brutos/` somente as rodadas que pertencem àquela auditoria. `analisar.py` agrega evidências de todas as rodadas presentes. O nome da rodada em cada linha do CSV de desempenho identifica o conjunto temporizado.

Os arquivos `evidencias/*_openapi.json` são cópias estruturadas das três especificações consultadas. Em outro checkout, obtenha os JSONs das URLs abaixo, mantendo os nomes indicados.

| Arquivo | Origem oficial |
| --- | --- |
| `compras_openapi.json` | [Compras.gov.br](https://dadosabertos.compras.gov.br/v3/api-docs) |
| `pncpConsulta_openapi.json` | [PNCP Consulta](https://pncp.gov.br/api/consulta/v3/api-docs) |
| `pncpGestao_openapi.json` | [PNCP Gestão](https://pncp.gov.br/api/pncp/v3/api-docs) |

As respostas originais, os trechos binários, os logs por requisição e as cópias das especificações ficam em diretórios ignorados pelo Git. Os corpos incluem dados que exigem triagem antes de qualquer compartilhamento. A presença de um hash ou de uma resposta bem-sucedida na amostra registra a evidência daquela consulta e data.
