# Arquitetura do PNCP_PROJECT

| Caminho | Responsabilidade |
| --- | --- |
| `data/bronze/pncp/` | Dados brutos obtidos diretamente do PNCP. |
| `data/bronze/comprasgov/` | Arquivos brutos de Compras.gov.br, organizados por conjunto de dados. |
| `data/bronze/comprasnet_contratos/` | Conjuntos de dados brutos do Comprasnet Contratos. |
| `data/silver/` | Dados tratados e reconciliados. |
| `data/gold/` | Conjuntos de dados preparados para análise. |
| `database/pncp.sqlite3` | Banco usado pela coleta e pelas análises atuais. |
| `database/schema.sql` | DDL das tabelas e restrições do SQLite, extraído do banco existente. |
| `src/` | Coleta, transformação, normalização, persistência, similaridade e bloqueio. |
| `notebooks/` | Exploração e reconciliação. |
| `notebooks/comparacao_fontes/` | Auditoria das fontes, com scripts, resultados e evidências da execução original. |
| `tests/`, `logs/` e `docs/` | Verificações, registros de execução e documentação. |

Os notebooks de exploração e reconciliação leem os ZIPs de maio de 2025 em
`data/bronze/comprasgov/<conjunto>/2025/05/`, nos conjuntos `compra`,
`compra_item` e `item_resultado`. Os demais conjuntos do Compras.gov.br e
os do Comprasnet Contratos estão reservados para coleta futura.

Os arquivos da Bronze ficam no armazenamento local. O Git rastreia apenas os
`.gitkeep` dessa camada para preservar a estrutura de pastas.

As pastas `data/bronze/pncp/`, `data/silver/` e
`data/gold/` estão reservadas para as respectivas etapas. As evidências brutas
da auditoria histórica ficam junto aos scripts que as reproduzem.

Use `database/schema.sql` para inicializar um banco novo. A coleta de integração
aplica esse esquema a um banco em memória.
