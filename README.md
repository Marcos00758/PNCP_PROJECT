# PNCP_PROJECT

Trying to find out outiliers on PNCP gov data by doing exploratory data techinics.

I am using PNCP api to access governament data of reverse auction and i want to make a way of vizualize that data to create a way of bring the peaple closer to the reality of price gouging in these public procurements within the Brazil context.

## About the project

This project uses public procurement data from the Brazilian **PNCP (Portal Nacional de Contratações Públicas)**.

The main goal is to collect, organize and explore public procurement data in a simpler way. In the future, the project will try to identify unusual prices and other possible anomalies in public purchases.

An anomaly does not necessarily mean fraud or corruption. The goal is to highlight unusual cases that may deserve more investigation.

The idea is to understand how each part works.

## Data source

The data comes from the public PNCP API.

A procurement can contain many items and each item contains information such as:

- description
- quantity
- unit
- estimated unit price
- estimated total price

A result can contain information such as:

- supplier
- homologated quantity
- homologated unit price
- homologated total price

## Current database model

The first version of the database is being designed with the following tables: orgao, contratacao, item, fornecedor, resultado.

Internal integer IDs are used as primary keys.

## Current stage

The project is currently in its first development stages.

So far I am:

1. learning how the PNCP API works;
2. exploring procurement, item and result endpoints;
3. understanding how the different API objects are related;
4. designing the relational database;
5. learning SQL before connecting the database to Python.

More advanced data analysis and anomaly detection will be added later.

## Manual insertion check

`src/tranformacao.py` provides `extrair_contratacao` to map a PNCP procurement
record to the field names used by `db.py`. `anoCompra` and `sequencialCompra`
are required; missing keys raise `ValueError`. Other fields use `.get()` and
default to `None`. Monetary values are converted to integer cents, preserving
zero and `None`. The internal `orgao_id` must be supplied separately when saving.
Monetary conversion uses `converter_valor_centavos`, which accepts integers,
floats and `None`. `extrair_orgao` returns `cnpj`, `razao_social`, `poder_id`
and `esfera_id`; `orgaoEntidade` and its `cnpj` key are required.

`extrair_item` maps PNCP procurement item fields to the arguments used by
`obter_ou_inserir_item`. `numeroItem` is required; missing it raises `ValueError`.
Other fields use `.get()`: `unidadeMedida` maps to `unidade_medida`,
`materialOuServico` maps to `material_ou_servico`, and `valorUnitarioEstimado`
and `valorTotal` map to estimated values in cents. The internal
`contratacao_id` is supplied separately when saving and is not returned.

`extrair_fornecedor` and `extrair_resultado` read the same PNCP item result
record. `niFornecedor` is required for the supplier and `sequencialResultado`
is required for the result, following the lookup keys in `db.py`; missing keys
raise `ValueError`. Other fields use `.get()` and default to `None`.
The result's homologated unit and total values are converted to cents using
`converter_valor_centavos`; quantity and discount are preserved as supplied.
The returned dictionaries match the insertion arguments; `item_id` and
`fornecedor_id` are supplied separately when saving the result.

All five extraction functions reject `None` in required fields with the same
`ValueError` message used for a missing key. This also applies to
`orgaoEntidade` itself. The checks use `is None`, preserving zero values;
optional fields still accept `None`.

From the project root, run `python -m tests.test_insercao` with the existing
`database/pncp.sqlite3` database initialized using `database/Query.sql`.
The script keeps its current absolute database path; adjust it if the project is moved.

It calls the get-or-insert functions in this order: organization, procurement,
item, supplier and result, committing them together or rolling back on failure.
Running it again reuses existing IDs without duplicating these records.
Existing records are reused as stored; their fields are not updated.

The fixed example uses procurement 52/2025 of CAMARA MUNICIPAL DE MOGI GUACU
(CNPJ 48198725000162), item 1 (Microcomputador), and its result for supplier
E.R. SOLUCOES INFORMATICA LTDA (CNPJ 05778325000547).
Item and result data were checked on 2026-12-09 against the official PNCP
[items endpoint](https://pncp.gov.br/api/pncp/v1/orgaos/48198725000162/compras/2025/52/itens)
and [item 1 results endpoint](https://pncp.gov.br/api/pncp/v1/orgaos/48198725000162/compras/2025/52/itens/1/resultados).
Monetary values are stored in integer cents. The existing `resultado.quantidade`
column stores the value passed as `quantidade_homologada` to the Python function.

## Future ideas

Some possible future features are:

- download procurement data automatically from the PNCP API;
- store and update the data locally;
- compare prices of similar products;
- detect statistical outliers;
- analyze suppliers and public organizations;
- create visualizations and dashboards;
- make public procurement data easier to understand;
- explore supplier and procurement networks;
- investigate unusual purchasing patterns.

## Important note

A statistical outlier is not proof of fraud, corruption or price gouging.

The project aims to identify unusual patterns in public procurement data and make these cases easier to explore.

