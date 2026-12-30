# Auditoria técnica e empírica do PNCP e do Compras.gov.br

## 1. Resumo executivo

**Recomendação.** Manter o PNCP como referência de cobertura e usar o Compras.gov.br para enriquecer e acelerar a coleta quando houver correspondência por identificador nacional. Avaliar primeiro os CSVs mensais do Compras.gov.br para cargas históricas. Manter as APIs para checagem, complementação e recortes incrementais.

| Evidência observada em 30/12/2026 | Resultado |
| --- | --- |
| Pregão eletrônico, SP, publicação de 1 a 10/05/2025 | 1.683 controles PNCP. Dos 868 controles elegíveis retornados pelo Compras.gov.br, todos estavam no PNCP. |
| Amostra de 32 compras do SQLite | 19 presentes nas duas fontes, 13 apenas no PNCP, zero apenas no Compras.gov.br. |
| Itens nas 19 compras comuns | 300/300 chaves presentes nas duas fontes após colapsar 20 repetições idênticas do Compras.gov.br. |
| Resultados com coleta completa nas duas fontes | 109/109 nas 17 compras comuns completas. Houve 169 pares ao incluir as partes recuperadas de compras maiores. |
| Catálogo nos 300 itens correspondentes | 0 códigos em `catalogoCodigoItem` do PNCP e 278 em `codItemCatalogo` do Compras.gov.br. |
| Compra conhecida | Compras.gov.br retornou todos os cinco resultados em uma chamada. O PNCP consultou os cinco itens individualmente para obter os resultados. |
| Precisão | Em 214/1.062 preços unitários estimados do PNCP, casas após o centavo carregavam informação. Um preço homologado de R$ 0,0001 virou zero no SQLite. |
| CSVs oficiais | Os quatro arquivos mensais sondados aceitaram intervalo de bytes e forneceram cabeçalhos legíveis. O teste foi de acesso parcial. |

## 2. Metodologia, data e condições da coleta

Os experimentos começaram às 16h13 de 30/12/2026, horário de São Paulo. O fim, os tempos por tentativa e o hash do SQLite estão no [resumo quantitativo](../experiments/comparacao_fontes/resultados/resumo.json). A consulta foi realizada em Windows, a partir desta estação, com conexão HTTPS aos serviços públicos. Cada execução criou uma pasta datada com configuração, URLs e parâmetros, status, tentativa, duração, bytes de corpo e SHA-256 da resposta. Os corpos recebidos foram preservados localmente. O volume é de corpo HTTP decodificado pela biblioteca, sem contabilizar cabeçalhos e compressão na rede.

O script usa `requests.Session` por serviço, sem paralelizar chamadas dentro da mesma sessão. PNCP e Compras.gov.br foram executados em paralelo entre si. A espera mínima entre chamadas foi de 0,4 s, timeout de conexão/leitura de 6/18 s e até duas tentativas em HTTP 429, falhas de conexão, timeout e HTTP 5xx transitório. `Retry-After` numérico ou em data é respeitado. Uma espera acima de 30 s interrompe a tentativa em vez de antecipar o próximo pedido. Cada fase tem teto de 550 chamadas por fonte e corpo de até 4 MB, com limite de 64 KiB para as sondas do repositório.

A amostra parte das 310 contratações do SQLite. Foram sorteadas 32 com semente 42 por rodízio entre estratos de esfera, tamanho do conjunto de itens, material/serviço e presença de resultado local. A compra conhecida foi reservada ao piloto. O sorteio inclui grupos pequenos e grandes e privilegia diversidade, portanto suas proporções não estimam cobertura nacional. Foram 12 municipais, 10 estaduais, 6 federais e 4 com código `N`, mantido como categoria separada. Havia 22 compras só de materiais, 10 só de serviços, 20 com resultados locais e 12 sem. Por tamanho, 17 tinham até cinco itens, 7 tinham de seis a vinte e 8 tinham mais de vinte. A ausência de uma compra mista na amostra e a falta de estratificação por categoria de catálogo são limites de representatividade. As esferas-alvo estavam presentes. [Seleção reproduzível](../experiments/comparacao_fontes/resultados/amostra.csv)

O pareamento usa `numeroControlePNCP` na contratação, controle + `numeroItem`/`numeroItemPncp` no item e os dois campos + `sequencialResultado` no resultado. Fornecedores são comparados por tipo de pessoa e identificador original. Registros idênticos numa chave foram colapsados depois de contados. Chaves com conteúdo conflitante ficam fora da junção. Descrições, valores e nomes de fornecedores foram atributos de comparação. As contagens de ausência só usam respostas conclusivas. Totais de itens e resultados completos excluem compras com páginas faltantes ou consultas limitadas pela amostragem.

## 3. Auditoria do pipeline e da base atual

| Arquivo | Comportamento verificado no código |
| --- | --- |
| `src/pncp_api.py` | Consulta `/api/consulta/v1/contratacoes/publicacao`. Busca `/api/pncp/v1/orgaos/{cnpj}/compras/{ano}/{sequencial}/itens` em páginas de 50 e encerra na página curta. Consulta `/itens/{numeroItem}/resultados` quando `temResultado` é diferente de `False`. Faz até três tentativas para 429, timeout e conexão, com esperas de 2 e 4 s e intervalo básico de 0,2 s. Usa timeout 10 e não lê `Retry-After`. |
| `src/transformacao.py` | Mapeia campos PNCP em dicionários. Exige CNPJ, ano e sequencial, número do item, sequencial do resultado e NI do fornecedor conforme a entidade. Chave ausente e `null` convergem em `ValueError` quando obrigatórios. As chaves opcionais ausentes se tornam `None`. Valores monetários passam por `int(round(valor * 100))` com `float` vindo do parser atual. |
| `src/pipeline.py` | Persiste órgão e contratação, depois itens, fornecedores e resultados. O chamador controla a transação. |
| `src/db.py` | Faz `SELECT` seguido de `INSERT` por chave natural. Se o registro já existe, reutiliza o ID e ignora novos valores. Atualiza o checkpoint por UF, datas e modalidade. |
| `src/main.py` | Retoma pela página seguinte à última registrada. Grava por contratação. Falha de API interrompe a rodada. Falha de processamento reverte a contratação, registra no log, continua e impede avanço do checkpoint pelo resto da rodada. Importar o módulo inicia a coleta. |
| `database/Query.sql` | No snapshot auditado, contém `DELETE FROM resultado`. O DDL confiável desta auditoria foi lido de `sqlite_master`. O teste de coleta que usa esse arquivo como DDL não inicializa um banco vazio. |
| Notebooks 01 e 02 e módulos analíticos | O 01 explora campos, valores e gráficos. O 02 explora normalização, medidas, catálogos, agrupamento por primeiro token e similaridade. `normalizacao.py`, `similaridade.py` e `blocking.py` dão suporte à análise. Texto parecido ou medida extraída igual não é uma chave de produto. |

O custo atual por contratação é aproximadamente `páginas_de_itens + itens_consultados_para_resultado + fração_de_uma_página_de_publicações`. Uma compra de 5 itens, todos com resultado, custa 6 chamadas de detalhe no coletor atual. Uma compra com exatamente 50 itens pode pedir uma página extra para descobrir o término. A estimativa histórica informada pelo projeto, de 30 min para cerca de 310 compras, equivale a 5,8 s por compra naquele lote. As medições desta auditoria usam um coletor equivalente no encadeamento, com sessão, timeouts e pausas próprios.

| Tabela | Linhas | PK / unicidade | FKs e campos persistidos |
| --- | ---: | --- | --- |
| `orgao` | 135 | `id` / `cnpj` | Razão social, esfera e poder. |
| `contratacao` | 310 | `id` / órgão, ano, sequencial | `orgao_id`. Controle PNCP, número da compra, processo, objeto, totais em centavos, modalidade e publicação. O número de controle não tem `UNIQUE` próprio. |
| `item` | 4.583 | `id` / contratação, número do item | `contratacao_id`. Descrição, material/serviço, quantidade, unidade e estimativas unitária e total em centavos. |
| `fornecedor` | 554 | `id` / `ni_fornecedor` | Razão social, tipo de pessoa, porte, natureza jurídica e país. O mesmo NI é reutilizado sem versão. |
| `resultado` | 2.520 | `id` / item, sequencial do resultado | `item_id`, `fornecedor_id`. Quantidade homologada em `quantidade`, preços em centavos, desconto, situação e data. A declaração `quantidade homologada REAL` cria a coluna `quantidade` com tipo declarado `homologada REAL`. |
| `progresso` | 1 | `id` / UF, datas e modalidade | Última página concluída. |

`PRAGMA quick_check` retornou `ok` e não houve violações de FK. A afinidade de `item.quantidade` é `INTEGER`. SQLite pode armazenar frações como `REAL` nessa coluna quando necessário, embora as 4.583 quantidades locais estejam como `integer`. As 2.520 quantidades do resultado estão como `real`. Nem a anotação Python nem a afinidade garantem precisão decimal arbitrária.

O pipeline descarta datas de inclusão/atualização, situação e exclusão da contratação, sistema de origem, detalhes de unidade e município, registro de preços, critérios de julgamento, sigilo, `temResultado`, catálogo, NCM/NBS, detalhes complementares, localização do fornecedor e datas e motivos de cancelamento. Versionamento e payload bruto não fazem parte da coleta atual. O checkpoint por página pode perder estabilidade se o conjunto for alterado entre retomadas. Buscas seguidas de inserção dependem das restrições de unicidade diante de concorrência.

## 4. Endpoints e limites

As especificações oficiais foram consultadas em 30/12/2026. A tabela de [86 endpoints](../experiments/comparacao_fontes/resultados/endpoints.csv) contém URLs, todos os parâmetros obrigatórios e opcionais, esquemas de resposta, identificadores, finalidade, correspondência e status observados. [OpenAPI do Compras.gov.br](https://dadosabertos.compras.gov.br/v3/api-docs) · [PNCP Consulta](https://pncp.gov.br/api/consulta/swagger-ui/index.html) · [PNCP Gestão](https://pncp.gov.br/api/pncp/swagger-ui/index.html) · [Manual do Compras.gov.br](https://www.gov.br/compras/pt-br/acesso-a-informacao/manuais/manual-dados-abertos/manual-api-compras.pdf)

No quadro abaixo, os caminhos `1` a `3.1` estão sob `https://dadosabertos.compras.gov.br/modulo-contratacoes/`. Os três endpoints de lista documentam `pagina` e `tamanhoPagina` opcionais, padrão 10 e faixa 10–500, com envelope `resultado`, `totalRegistros`, `totalPaginas` e `paginasRestantes`. Os três endpoints de detalhe também retornaram esse envelope, mas não oferecem `pagina` nem `tamanhoPagina` no OpenAPI. Não foi verificado limite absoluto de períodos nem ausência de truncamento acima do maior volume observado.

| Endpoint do módulo 07 | Obrigatórios e filtros principais | Observado e correspondência PNCP |
| --- | --- | --- |
| `1_consultarContratacoes_PNCP_14133` | `dataPublicacaoPncpInicial`, `dataPublicacaoPncpFinal`, `codigoModalidade`; opcionais CNPJ, órgão, unidade, UF, IBGE, `dataAualizacaoPncp` conforme a grafia documentada, exclusão, objeto e amparo | HTTP 200, páginas de até 500. Corresponde a `contratacoes/publicacao` com harmonização do domínio de modalidade e das datas. |
| `1.1_consultarContratacoes_PNCP_14133_Id` | `tipo` (`idCompra` ou `numeroControlePNCPCompra`) e `codigo`; opcional `dataAtualizacaoPncp` | HTTP 200 para o caso conhecido e os 32 IDs. Corresponde ao detalhe `/orgaos/{cnpj}/compras/{ano}/{sequencial}`. |
| `2_consultarItensContratacoes_PNCP_14133` | `dataInclusaoPncpInicial/Final`; opcionais CNPJ, unidade, material/serviço, situação, classe, grupo, catálogo, PDM, NCM, fornecedor, resultado, margem e atualização | HTTP 200. A inclusão do item é o relógio do filtro. Lista de itens do PNCP também existe por compra. |
| `2.1_consultarItensContratacoes_PNCP_14133_Id` | `tipo`, `codigo`; opcionais `idCompraItem`, `dataAtualizacaoPncp` | HTTP 200, devolveu inclusive 120 linhas e identificadores `idCompraItem`/`numeroItemPncp`. Corresponde a `/itens` do PNCP. |
| `3_consultarResultadoItensContratacoes_PNCP_14133` | `dataResultadoPncpInicial/Final`; opcionais CNPJ, unidade, fornecedor, porte, natureza jurídica, situação, valores e margens | HTTP 200. O recorte distingue data de resultado de data de publicação. |
| `3.1_consultarResultadoItensContratacoes_PNCP_14133_Id` | `tipo`, `codigo`; opcionais `idCompraItem`, `dataAtualizacaoPncp` | HTTP 200, devolveu todos os resultados conhecidos da compra em uma chamada, inclusive uma lista de 120 linhas na amostra. Substitui o fan-out de `/itens/{numeroItem}/resultados` para chaves cobertas, sujeito a reconciliação. |

No PNCP, `contratacoes/publicacao` documenta modalidade, datas `YYYYMMDD` e página obrigatórias, com tamanho de 10–50. Itens e resultados são listas JSON da API de gestão. A sonda do item com tamanho 2 retornou 2, 2 e 1 linhas nas páginas 1–3. A consulta PNCP de atualização global respondeu HTTP 200 com uma compra em uma janela de setembro após aplicar tamanho mínimo 10. A janela de junho testada retornou 204. No Compras.gov.br, filtros opcionais de atualização nos endpoints de detalhe voltaram vazios para as datas testadas, mesmo com registros acessíveis pelo ID. Tratar a semântica exata da atualização como questão aberta.

| Módulo complementar | Disponibilidade e utilidade |
| --- | --- |
| Contratos, itens, empenhos e instrumentos de cobrança | `1.1` encontrou envelope vazio pelo `idCompra` conhecido. `2.1` encerrou com dois timeouts nessa chave. Empenhos e cobranças aceitam número de controle do contrato, sem validação experimental nesta rodada. As entidades correspondentes não são os resultados homologados. |
| CATMAT e CATSER | CATMAT retornou 1 registro para o código 602741 e declarou 12 características, com 10 na primeira página. CATSER retornou 10 registros na sonda sem código. |
| Pesquisa de preços | Consulta de material por código retornou 10 registros na primeira página. Sua variante CSV respondeu `text/csv` após usar tamanho 10. O CSV de órgãos em `/modulo-uasg/2.1_consultarOrgao_CSV` respondeu 404 na sonda. |
| Cadastro de fornecedores | A sonda pelo CNPJ de um fornecedor PJ ativo retornou 1 cadastro, com UF, município e CNAE. Usar atributos cadastrais com carimbo da coleta. |
| OCDS | `buyerID=BR-<CNPJ>`, início e fim são obrigatórios conforme OpenAPI. Primeira sonda com `offSet=2` respondeu 400. Com `offSet=10`, respondeu 200 com envelope OCDS e zero `releases` na janela. A disponibilidade do endpoint foi verificada, a cobertura não. |
| Legado, atas e unidades | Foram inventariados como extensões úteis para história de compras e vínculos, sem coleta dedicada de entidades nesta rodada. |

## 5. Contratação conhecida

Chave `48198725000162-1-000052/2025`. Câmara Municipal de Mogi Guaçu, publicação em 02/05/2025 e resultados de 18/06/2025. As duas fontes retornaram a compra e os mesmos cinco itens e cinco resultados. Os cinco resultados têm situação `Informado` e sequencial 1. Os fornecedores PJ por resultado, as quantidades e os valores da tabela coincidiram. Descrições resumidas e unidades foram preservadas. O PNCP retornou lista simples para itens e resultados. O Compras.gov.br trouxe IDs internos, chaves achatadas, código de catálogo e textos técnicos.

| Item | Descrição resumida | Quantidade / unidade | Estimado un. / total (R$) | Homologado un. / total (R$) | Catálogo Compras.gov.br |
| ---: | --- | --- | ---: | ---: | --- |
| 1 | Microcomputador | 10 / unidade | 7.400,67 / 74.006,70 | 7.400,00 / 74.000,00 | CATMAT 618577 |
| 2 | Microcomputador | 1 / unidade | 16.049,33 / 16.049,33 | 16.049,00 / 16.049,00 | CATMAT 620336 |
| 3 | Notebook | 14 / unidade | 8.995,22 / 125.933,08 | 8.995,00 / 125.930,00 | CATMAT 480493 |
| 4 | Servidor | 2 / unidade | 26.058,50 / 52.117,00 | 23.500,00 / 47.000,00 | CATMAT 602741 |
| 5 | Licenciamento de software para servidor | 65 / unidade | 386,63 / 25.130,95 | 386,00 / 25.090,00 | CATSER 27464 |

Há quatro códigos NCM/NBS `8471` nas duas fontes. O mesmo NCM e PDM (`6661`) dos microcomputadores não distinguem os itens 1 e 2. O detalhe do primeiro menciona gabinete compacto e monitor de 21 a 29 polegadas. O segundo especifica gabinete em torre, 32 GB de RAM e ausência de monitor. Os dois códigos CATMAT separam características que não aparecem na descrição PNCP `Microcomputador`.

O parâmetro `tipo=numeroControlePNCPCompra` e o `codigo` completo funcionaram em `2.1` e `3.1`. A busca em lote pelo CNPJ e uma janela de inclusão entre 02 e 03/05 recuperou os cinco itens dessa chave. A janela de 02/05 a 02/05 retornou zero. Para resultados, a janela de 18 a 18/06 já retornou os cinco. O comportamento das fronteiras depende do endpoint. Uma janela ampliada seguida de filtro local por chave torna o teste mais robusto.

## 6. Cobertura e correspondência empírica

No Compras.gov.br, a mesma compra tem `modalidadeIdPncp=6` e `codigoModalidade=5`. Testar `codigoModalidade=6` no recorte retornou 702 registros de `modalidadeIdPncp=8`, que ficaram fora da comparação de pregão eletrônico. `codigoModalidade=5` retornou também um registro de `modalidadeIdPncp=7`, excluído pelo filtro local. Para verificar as fronteiras, foi consultada a janela de 30/04 a 11/05 e aplicado localmente o filtro por publicação de 01–10/05, UF SP e modalidade PNCP 6. As três páginas continham 1.096 linhas brutas e 868 chaves ficaram no recorte. A consulta oficial PNCP entregou as 34 páginas, com 1.683 chaves distintas. Problemas intermediários de conexão exigiram retomar páginas ausentes.

| Esfera publicada | PNCP | Compras.gov.br | % do PNCP no recorte |
| --- | ---: | ---: | ---: |
| Municipal (`M`) | 966 | 175 | 18,1% |
| Estadual (`E`) | 630 | 628 | 99,7% |
| Federal (`F`) | 40 | 39 | 97,5% |
| Código `N` | 47 | 26 | 55,3% |
| Total | 1.683 | 868 | 51,6% |

O cruzamento do recorte deu 868 chaves em ambas, 815 exclusivamente no PNCP e zero exclusivamente no Compras.gov.br. A diferença municipal é a maior em números absolutos. **Hipótese:** a dependência de compras integradas com o ecossistema Compras.gov.br contribui para essa diferença. O padrão por sistema de origem, por modalidade adicional ou em outros meses permanece aberto. As 310 compras antigas compõem um subconjunto histórico útil para amostragem, não o total atual do recorte.

| Medida na amostra | PNCP | Compras.gov.br | Correspondência |
| --- | ---: | ---: | --- |
| Compras presentes | 32 | 19 | 19/32 (59,4%) |
| Itens observados, incluindo compras incompletas e repetições | 1.062 | 320 | Totais de aquisição, com escopos diferentes |
| Itens, compras completas nas duas fontes | 662 | 300 | 300/662 (45,3%) ao incluir compras ausentes no Compras.gov.br |
| Itens, apenas 19 compras comuns completas | 300 | 300 | 300/300 (100%) |
| Resultados observados, incluindo coletas limitadas | 242 | 279 | 169 chaves comuns, incluindo partes coletadas |
| Resultados, compras completas nas duas fontes | 122 | 109 | 109/122 (89,3%) ao incluir compras ausentes no Compras.gov.br |
| Resultados, apenas 17 compras comuns completas | 109 | 109 | 109/109 (100%) |
| Fornecedores nos 169 pares de resultado | 30 distintos | 30 distintos | 30/30 e NI/tipo coincidentes nos 169 pares |

Um teto de 30 chamadas de resultado por compra deixou quatro compras PNCP com resultados parciais. Uma dessas compras também atingiu oito páginas de itens, com 400 linhas consultadas. Foram observadas 20 chaves de item com mais de um resultado em cada fonte dentro das respectivas compras completas. A relação item → resultado é um para muitos, e fornecedor → resultado também. Não reduzir todos os vencedores de um item a um único campo resumido. Selecionar a população pela data de **publicação da compra**, então buscar os filhos pelo controle e pelas chaves subordinadas. Dos resultados com datas comparáveis, 105/242 no PNCP e 114/279 no Compras.gov.br caíram em um mês posterior à publicação.

## 7. Comparação de esquemas e qualidade

O CSV de [correspondência de 90 campos](../experiments/comparacao_fontes/resultados/correspondencia_campos.csv) registra campos equivalentes, complementares, exclusivos e ambíguos, tipo documentado e observado, SQLite, contagens de presença, divergências, significado, relevância e recomendação. A presença é calculada sobre o conjunto observado da entidade em cada fonte, que inclui chamadas parciais. O catálogo pareado desta seção usa um denominador comum de 300 itens. Para campos de cadastro de fornecedor, a unidade de observação é a sonda cadastral separada de um PJ.

| Tema | Observação | Decisão recomendada |
| --- | --- | --- |
| Chaves nacionais e internas | `idCompra`, `idCompraItem` e `numeroItemCompra` pertencem ao Compras.gov.br. O item nacional é `numeroItemPncp`. | Preservar os dois espaços de identidade e tabelar a correspondência. |
| Modalidade, organização, UF e município | PNCP aninha órgão e unidade. Compras.gov.br achata os campos e tem `codigoModalidade` próprio. IBGE pode ter tipos diferentes. | Preservar os IDs com domínio, UF e município/IBGE, tratando códigos como identificadores. |
| Estado, versão e origem | PNCP retorna situação e metadados de atualização/origem. Compras.gov.br publica `contratacaoExcluida` e datas próprias. | Preservar cada campo e a versão bruta. Atribuir equivalência só após validar o evento representado. |
| Descrições, catálogo e classificação | `descricaoResumida` coincide no caso conhecido. `descricaodetalhada` adiciona especificações. Nem todo código corresponde ao mesmo namespace. | Guardar descrição original, detalhada, código e namespace, PDM, classe/grupo, NCM/NBS e versão consultada. |
| Preços, quantidade e sigilo | Valores numéricos podem repetir-se com escalas diferentes. `orcamentoSigiloso` contextualiza zeros e ausências. | Preservar flags e distingui-las de nulidade, zero e estimativas efetivas. |
| Resultado e fornecedor | `dataResultado` é data e `dataResultadoPncp` veio como datetime. NI, tipo e dados do fornecedor aparecem nos resultados. CNAE e localização enriquecida vieram do cadastro. | Comparar a data no nível do dia, conservar a forma original e versionar enriquecimento cadastral. |

| Indicador da amostra | PNCP | Compras.gov.br |
| --- | ---: | ---: |
| Chaves de negócio inválidas ou ausentes nas entidades recuperadas | 0 | 0 |
| CNPJ de órgão e fornecedor PJ inválido no teste de dígitos verificadores | 0 | 0 |
| Repetições de item além da primeira ocorrência | 0 | 20 |
| Resultados órfãos de item nas compras com itens completos | 0 | 0 após colapsar repetições idênticas |
| Resultado sem NI do fornecedor | 0/242 | 0/279 |
| Quantidade de item ou resultado não positiva | 0 | 0 |
| Resultado anterior à publicação, entre datas comparáveis | 0/242 | 0/279 |
| Valor unitário estimado zero | 250/1.062 | 30/320 |
| `temResultado` nulo no item | 0/1.062 | 41/320 |

As 20 repetições vieram da compra `48031918000124-1-000936/2025`, com 41 linhas para 21 chaves. As linhas repetidas eram idênticas no JSON, inclusive `idCompraItem`. O caso é evidência de duplicação na resposta. A origem, como um efeito de junção com resultados, fica como hipótese. A concordância foi alta para valores unitários dos itens e resultados pareados. No agregado das contratações, houve 2 diferenças em 19 estimados e 1 diferença entre os 14 pares com total homologado em ambas. Zeros são contabilizados como valores presentes. Nulos, ausências de chave, strings vazias, zero e tipos observados têm colunas distintas no CSV. Não aplicabilidade só pode ser atribuída quando a regra do campo ou a situação dá evidência suficiente. Concordância entre fontes relacionadas não mede fidelidade ao mundo real.

Nos 169 resultados pareados, coincidiram preços, situação, desconto e dia do resultado. Motivo e data de cancelamento estavam preenchidos e coincidiram em 20 pares. Em 149 pares ambos não tinham valor nesses campos. Nos 300 itens comuns, `temResultado` coincidiu em 259 e ficou nulo apenas no Compras.gov.br em 41. Tratar a flag nula como desconhecida evita confundi-la com `False`. O PNCP preencheu `linkSistemaOrigem` em 27/32 compras na amostra. Para verificar cobertura por sistema, é preciso identificar publicadores e analisar o cruzamento de chaves após separar períodos e modalidades. O diretório de CSVs PNCP do ComprasGov mostra partições entre 2021 e 2026. A cobertura histórica dentro de cada partição não foi medida. [Diretório oficial PNCP](https://repositorio.dados.gov.br/seges/comprasgov/pncp/)

## 8. Precisão numérica e divergências concretas

Usei `Decimal` ao ler números do JSON e simulei separadamente a regra de centavos do pipeline. Casas significativas são aquelas cuja remoção muda o valor. Por exemplo, `7400.0000` e `7400.00000000` têm escalas lexicais diferentes e o mesmo valor.

| Indicador | PNCP | Compras.gov.br |
| --- | ---: | ---: |
| Unitário estimado com mais de 2 casas significativas | 214/1.062 (20,2%) | 38/320 (11,9%) |
| Total estimado do item com mais de 2 casas | 67/1.062 (6,3%) | 0/320 |
| Unitário homologado com mais de 2 casas | 17/242 (7,0%) | 6/279 (2,2%) |
| Total homologado do resultado com mais de 2 casas | 8/242 (3,3%) | 6/279 (2,2%) |
| Quantidade fracionária, item / resultado | 0/1.062 e 0/242 | 0/320 e 0/279 |
| `abs(quantidade × unitário − total) > R$ 0,01` em itens | 6/1.062 | 6/320 |
| Mesma verificação em resultados | 0/242 | 0/279 |

A maior perda absoluta simulada no unitário estimado foi R$ 0,0050 no PNCP e R$ 0,0033 no Compras.gov.br, com médias de R$ 0,000603 e R$ 0,000392 sobre todos os valores observados de cada fonte. Os máximos relativos estimados foram 8,81% e 0,00687%, sobre os valores não zero. Para unitários homologados, a perda máxima absoluta foi R$ 0,0050 e R$ 0,0042, respectivamente, e houve perda relativa de 100% num caso. Os perfis das fontes têm denominadores e misturas diferentes. A maior diferença entre quantidade vezes unitário estimado e total já veio das fontes, com máximo de R$ 27,47 em ambas. A multiplicação é um teste de consistência, não uma justificativa para substituir o total oficial.

- `46377800000127-1-001784/2025`, item 5, resultado 1. Unitário e total de R$ 0,0001 estão nas duas APIs. O SQLite guarda zero centavos. A perda está demonstrada no arredondamento do pipeline. O total homologado da própria compra é R$ 722.523,23 no PNCP e R$ 722.523,2284 no Compras.gov.br. Esses valores coincidem em centavos.
- `00394429018581-1-000038/2025`. Total estimado PNCP de R$ 890.602,25 frente a R$ 893.175,45. `46374500000194-1-003442/2025` tem zero no PNCP frente a R$ 9.602.500,00 no Compras.gov.br. As duas divergências já existem no JSON contemporâneo e não são explicadas por arredondamento. A causa exata, como publicação, versões ou regras de exposição, permanece aberta.
- Entre os unitários estimados PNCP com chave e valores comparáveis ao SQLite, 214/1.067 diferem do valor em centavos quando lidos sem arredondar e 1.067/1.067 conferem quando aplicada a regra atual. O denominador inclui cinco itens do piloto. Para unitários homologados foram 17/247 diferenças em relação ao original e 247/247 valores arredondados conferentes. O snapshot local não prova a versão vigente dos registros.

Manter o decimal original como texto canônico, ou inteiros escalonados com escala explícita e validação de faixa. `Decimal` no processamento preserva fatores, unidades e quantidades. Centavos continuam úteis como coluna derivada para apresentação. Conservar as casas significativas e a unidade comercial no cálculo de preços unitários e estabelecer política explícita de arredondamento, incluindo casos de empate.

## 9. Catálogo e comparabilidade de produtos

| Campo nos 300 itens pareados | PNCP | Compras.gov.br |
| --- | ---: | ---: |
| Código de catálogo não zero | 0 (0%) | 278 (92,7%) |
| Código de material nos 166 itens M | 0 | 145 (87,3%) |
| Código de serviço nos 134 itens S | 0 | 133 (99,3%) |
| Descrição detalhada / informação complementar na variável candidata | 0 | 278 descrições detalhadas (92,7%) |
| PDM / classe | Campos ausentes | 145 cada (48,3%) |
| Grupo | Campo ausente | 133 (44,3%) |
| NCM/NBS ou NCM | 5 (1,7%) | 5 (1,7%) |
| Código nulo / zero | 300 / 0 | 22 / 0 |
| Descrição resumida genérica por regra lexical conservadora | 11 (3,7%) | 11 (3,7%) |

A regra de descrições genéricas usa valores explícitos como `fruta`, `cafe`, `conforme edital`, `item` e `lote` com número opcional. Ela é uma estimativa inferior. Por exemplo, mesmo `Microcomputador` pode ser insuficiente para comparar preços, sem entrar nessa lista curta. A sonda CATMAT 602741 confirmou a disponibilidade de detalhes adicionais. Para enriquecer itens em escala, reutilizar o código de catálogo e a versão da consulta, com cache de CATMAT e CATSER. Em códigos iguais observados na amostra, não foram encontradas unidades comerciais textualmente distintas após limpeza básica entre os itens auditados. Isso testa apenas uma condição de comparabilidade. PDM, NCM e códigos compartilhados podem agrupar variantes. Verificar embalagem, quantidade efetiva, apresentação, especificação e uso. Similaridade e blocking servem para sugerir candidatos. A comparação comercial requer avaliação humana dos casos de fronteira.

## 10. Desempenho, atualização e arquivos CSV

| Estratégia e execução | Requisições | Tempo (s) | Média / mediana / p95 HTTP (s) | Registros / s | Bytes de corpo | Falhas / timeouts / 429 |
| --- | ---: | ---: | --- | ---: | ---: | --- |
| A. PNCP, conhecida, primeira | 7 | 12,727 | 1,474 / 0,030 / 10,142 | 11 / 0,864 | 13.575 | 0 / 0 / 0 |
| A. PNCP, conhecida, repetição | 7 | 4,597 | 0,312 / 0,038 / 1,982 | 11 / 2,393 | 13.575 | 0 / 0 / 0 |
| B. Compras.gov.br por ID, conhecida, primeira | 3 | 4,331 | 1,176 / 0,190 / 3,227 | 11 / 2,540 | 18.881 | 0 / 0 / 0 |
| B. Compras.gov.br por ID, conhecida, repetição | 3 | 0,880 | 0,026 / 0,021 / 0,037 | 11 / 12,495 | 18.881 | 0 / 0 / 0 |
| A. PNCP, 32 alvos | 302 | 413,578 | 0,964 / 0,029 / 7,367 | 1.336 / 3,230 | 1.542.477 | 1 / 1 / 0 |
| B. Compras.gov.br, 32 alvos | 96 | 236,317 | 2,064 / 0,390 / 8,377 | 618 / 2,615 | 1.000.993 | 0 / 0 / 0 |
| C. Compras.gov.br em lote, itens e resultados da conhecida | 2 | 12,553 | 6,076 / 6,076 / 11,395 | 10 / 0,797 | 16.635 | 0 / 0 / 0 |
| C. Lista de compras, janela ampliada | 3 | 1,721 | 0,306 / 0,327 / 0,449 | 1.096 / 636,962 | 2.431.445 | 0 / 0 / 0 |
| D. Repositório CSV, quatro cabeçalhos ZIP via Range | 4 | 1,979 | 0,171 / 0,076 / 0,469 | Cabeçalhos apenas | 262.144 | 0 / 0 / 0 |

Cada tempo mede da primeira chamada ao fim da última no respectivo grupo e inclui as esperas internas. A comparação do caso conhecido inclui um detalhe de compra, cinco itens e cinco resultados em ambas as fontes. Em C, as duas requisições cronometradas recuperam somente os 10 filhos. O preço em tempo da listagem de compras vem da medição separada. Na amostra, A e B entregam conjuntos diferentes. Os 68% a menos de chamadas em B não implicaram a mesma redução de tempo, e parte da redução decorre da cobertura. A mediana de resposta foi baixa em ambas durante parte da sessão, mas o p95 e as repetições mostram oscilação. A execução do recorte PNCP acumulou 56 tentativas de publicação para 34 páginas distintas, com 633 e depois 183 linhas em rodadas de continuação que repetiram páginas. As tabelas de [desempenho](../experiments/comparacao_fontes/resultados/desempenho.csv) e [sondas](../experiments/comparacao_fontes/resultados/sondas.csv) preservam a separação das rodadas.

| Escala | A, requisições / horas ilustrativas | B, requisições / horas ilustrativas | C, teto teórico mínimo de páginas de compras com páginas cheias |
| ---: | ---: | ---: | ---: |
| 1.000 alvos | 9.438 / 3,6 h | 3.000 / 2,1 h | 2 |
| 10.000 alvos | 94.375 / 35,9 h | 30.000 / 20,5 h | 20 |
| 100.000 alvos | 943.750 / 359,0 h | 300.000 / 205,1 h | 200 |

As colunas A e B extrapolam linearmente as tentativas e o tempo da amostra por alvo solicitado. Limites locais de resultados, retries, cache, cobertura, densidade de itens e taxa disponível podem mudar essas estimativas. A coluna C usa `ceil(N/500)` como piso de páginas de **compras**, antes de janelas, deduplicação e filtro local. Somar páginas de itens por data de inclusão e de resultados por data de homologação. Não estimei horas para C ou D em cargas completas porque o volume de filhos dependente do período torna uma extrapolação deste piloto inadequada. A carga CSV de maio anunciava 6.086.594 bytes de compras, 29.494.352 de itens e 9.508.315 de resultados, aproximadamente 45 MB comprimidos, além de um ZIP de propostas com 90.239.665 bytes. Esses números medem tamanho anunciado, independentemente de quantas contratações do recorte seriam usadas.

Os arquivos oficiais foram localizados pela página do governo e pela listagem mensal. Cada requisição com `Range: bytes=0-65535` devolveu HTTP 206, `Content-Range` e bytes suficientes para descompactar o cabeçalho. Os três CSVs de PNCP no repositório pertencem à fonte ComprasGov e são agrupados **pelo mês de publicação da compra**, inclusive itens e resultados. Os readmes oficiais preveem atualização semanal e substituição de arquivos históricos. O teste demonstra acesso e formato. Completude e velocidade de download integral, ingestão e reconciliação de chaves continuam pendentes. [Portal oficial](https://www.gov.br/compras/pt-br/cidadao/portal-de-dados-abertos) · [Catálogo dados.gov.br](https://dados.gov.br/dados/conjuntos-dados/compras-publicas-do-governo-federal) · [Arquivos de maio](https://repositorio.dados.gov.br/seges/comprasgov/pncp/2025/05/) · [Particionamento oficial](https://repositorio.dados.gov.br/seges/comprasgov/pncp/LEIAME.md) · [Cabeçalhos observados](../experiments/comparacao_fontes/resultados/repositorio_csv.json)

Para atualização incremental, separar watermarks por fonte e entidade, usar janela de sobreposição para versões tardias, verificar chaves retomadas e fazer recontagem por página ou arquivo. Em caso de ausência ou página curta inesperada, conferir metadados de paginação, histórico e filtros. O PNCP limita páginas de publicação a 50 registros e o Compras.gov.br a 500 no módulo 07. Para `*_Id`, monitorar `totalRegistros` contra o tamanho de `resultado`. As sondas de atualização e as 34 páginas completas não demonstram estabilidade futura nem exclusão global. Conservar timestamps originais e registrar o momento de observação em UTC.

## 11. Relevância para os quatro eixos

| Eixo | PNCP | Compras.gov.br e CSVs | Pergunta ainda aberta |
| --- | --- | --- | --- |
| Anomalias de preços | Boa base de cobertura no recorte, estimativas e resultados por item. | Enriquecimento de catálogo, preço pesquisável, dados em lote e candidatos a referência de preço. | Identificar sobrepreço exige comparabilidade, contexto temporal, quantidade, apresentação e referencial externo. |
| Concentração de fornecedores | Resultados mostram fornecedores vinculados, situação e valores homologados. | Enriquece cadastro PJ e oferece propostas por item homologado em arquivos separados. Contratos, empenhos e cobrança têm identificadores próprios. | Participantes que não apresentaram proposta válida, concorrência em itens sem homologação e liquidação/pagamento completo exigem outras fontes ou testes. |
| Qualidade de dados | Útil para validar publicação, montantes e cobertura. | Segunda representação para reconciliação, com duplicação e diferenças semânticas observadas. | Determinar causa de divergências ou acurácia perante o mundo real exige evidência independente. |
| Produtos comparáveis | Descrições e unidades, com poucos campos de catálogo preenchidos na amostra. | Códigos e descrições técnicas melhoram o filtro e apoiam revisão e pesquisa de preços. | Equivalência comercial permanece dependente de versão, unidade, embalagem e características. |

**Documentado.** O arquivo `propostas-2025-05.csv.zip` usa o mês de inclusão do item e tem linhas de propostas para itens homologados, com classificação. O cabeçalho foi recuperado por Range. Propostas permitem estudar posições não vencedoras e contar fornecedores por item onde a cobertura for validada. Contar resultados homologados mede outra população. As rotas de propostas abertas do PNCP listam contratações ainda abertas. Um contrato formalizado, um empenho, um instrumento de cobrança e um pagamento são eventos separados. O OCDS pode materializar etapas numa estrutura comum, mas a consulta vazia desta rodada não validou disponibilidade desses dados. [Documentação oficial das propostas](https://repositorio.dados.gov.br/seges/comprasgov/propostas/LEIAME.md)

## 12. Arquitetura recomendada e próximas etapas

| Alternativa | Cobertura e riqueza | Desempenho e confiabilidade | Complexidade e reprodutibilidade |
| --- | --- | --- | --- |
| A. PNCP principal, isolado | Maior cobertura observada, poucos códigos de catálogo. | Fan-out por item, exposição a timeouts. | Menor implementação, exige snapshots e versionamento para pesquisa. |
| B. Compras.gov.br principal, isolado | Mais atributos e menor presença municipal no recorte. | Busca por controle e lote com menos chamadas. | Simplifica a carga de dados dos sistemas abrangidos, amplia risco de viés de cobertura. |
| C. Duas APIs | PNCP define população. Compras.gov.br acrescenta códigos, detalhes e contexto. | Permite busca por compra com fallback PNCP, duas dependências externas. | Requer mapeamento e reconciliação. Facilita auditoria se conservar ambas as versões. |
| D. Lote e APIs de complemento | Carga de Compras.gov.br particionada por mês, com PNCP preenchendo lacunas. | Acesso ao ZIP confirmado em amostras binárias. Custo e integridade da carga integral pendentes. | Exige hash de arquivo, versionamento de partições e reprocessamento idempotente. |

Adotar C como arquitetura de referência, com trilha D condicionada a um piloto estritamente delimitado de ingestão mensal. O desenho proposto tem duas camadas. Primeiro, `raw/fonte/entidade/data_coleta/` com respostas, parâmetros, status, hash, versão da especificação e manifestos. Segundo, registros derivados com chave nacional, chave local da fonte, versão de origem, instante de coleta e indicador de conflito. Na mesma chave, deduplicar payloads idênticos por hash e manter versões distintas para conteúdo diferente. Para comparar duas fontes, manter os dois valores e registrar a regra de precedência de cada derivado. Capturar alterações de status e exclusão como eventos e validar lacunas por novo pedido antes de substituir um estado.

No SQLite futuro, considerar tabelas de coleta, versão e referência de origem, unicidade explícita de `numero_controle_pncp`, índices de chaves subordinadas, CPF/CNPJ com tipo e proveniência, texto numérico decimal ou escala explícita e campos de catálogo e tempo separados. Preservar status, exclusão, modificações, código IBGE, publicação/inclusão/homologação, fonte publicadora, especificações e flags de sigilo. Resultados devem manter a relação um para muitos com item. Propostas e contratos exigem entidades separadas e chaves validadas.

1. Validar uma partição menor ou uma janela mensal autorizada, com conferência de volume, chaves distintas e evidência de histórico. Avaliar propostas com uma compra coberta e definir o denominador de concorrência.
2. Confirmar os filtros de atualização e exclusão com amostra de registros alterados, retomada idempotente e comparação de timestamps. Repetir o recorte em outros meses e modalidades para estimar cobertura por origem.
3. Criar testes de contrato para envelopes, chaves, páginas repetidas ou faltantes, 429 com `Retry-After`, timeout e resposta incompleta. Incluir duplicata idêntica versus conflitante, subtotais, cancelamento e mudança de versão.
4. Testar arredondamento de subcentavos, quantidades fracionárias, valores nulos e zeros sigilosos em fixtures. Validar ingestão em memória, retomada com checkpoint e rollback de contratação.
5. Formalizar protocolo de amostragem e anotação de comparabilidade, estratificando materiais e serviços por unidade e catálogo. Comparar códigos, descrições e embalagens como atributos complementares.

## Informações essenciais para continuidade do projeto

- A população nacional no recorte auditado está melhor representada pelo PNCP. Em SP e no período de maio estudado, foram 1.683 controles PNCP e 868 controles do Compras.gov.br, todos contidos no primeiro conjunto. O maior déficit observado foi municipal, 175 de 966. A conclusão é local ao recorte.
- Use `modalidadeIdPncp=6` para a entidade PNCP. Na lista Compras.gov.br, o filtro operacional observado para pregão é `codigoModalidade=5`, seguido de filtro local por `modalidadeIdPncp=6`. O mesmo número em campos com domínios diferentes muda a população.
- `2.1` e `3.1` funcionaram com `tipo=numeroControlePNCPCompra` e `codigo` completo. A compra conhecida recuperou 5 itens e 5 resultados em uma chamada por entidade no Compras.gov.br. Datas de publicação, inclusão e resultado pertencem a universos diferentes. Obtenha os filhos por chave de compra ou partição de publicação do CSV, especialmente quando resultados são posteriores.
- Pareamento por controle, número de item PNCP e sequencial de resultado. Dos 32 alvos, 19 estavam em ambas as fontes. Nelas, 300/300 itens correspondem após 20 repetições idênticas. Dos resultados, 109/109 correspondem nas 17 compras comuns completas. Há 169 pares nas consultas completas ou parciais, com 30 fornecedores distintos correspondentes. A coleta PNCP teve limites amostrais em quatro compras grandes.
- `codItemCatalogo` e descrição detalhada preencheram 278/300 itens comuns no Compras.gov.br. O campo de catálogo PNCP ficou nulo nos 300. Enriquecimento técnico é útil para produtos e preços. Os casos de microcomputadores comprovam que o rótulo e o NCM podem coincidir entre especificações diferentes.
- Centavos inteiros ocultam preços pequenos e arredondam 214 unitários estimados do PNCP. Um resultado de R$ 0,0001 nas duas fontes ficou zero no banco. Preservar `Decimal` ou escala de precisão original. Zeros já presentes na fonte requerem contexto, como sigilo.
- O repositório mensal funcionou por HTTP Range para compras, itens, resultados e propostas. A carga integral, limites superiores de janela, histórico de cancelamentos, equivalência de versão, concorrência em propostas e pontualidade do refresh ainda exigem testes. O CSV oficial rastreia compras do ComprasGov publicadas no PNCP.
- Artefatos para reuso: [configuração e comandos](../experiments/comparacao_fontes/README.md), [resumo](../experiments/comparacao_fontes/resultados/resumo.json), [compras auditadas](../experiments/comparacao_fontes/resultados/compras_auditadas.csv), [campos](../experiments/comparacao_fontes/resultados/correspondencia_campos.csv), [endpoints](../experiments/comparacao_fontes/resultados/endpoints.csv) e [notebook](../experiments/comparacao_fontes/03_auditoria_fontes.ipynb). As respostas originais e logs por tentativa ficam no diretório local `brutos/`, ignorado pelo Git.
