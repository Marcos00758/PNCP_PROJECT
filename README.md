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

The database stores procurement data in `orgao`, `contratacao`, `item`,
`fornecedor` and `resultado`. The `progresso` table tracks completed publication
pages for each combination of state, date range and procurement modality.

Internal integer IDs are used as primary keys.

## Source modules

The following module reference describes the current implementation.

| File | Responsibility | Main functions or behavior |
| --- | --- | --- |
| [`src/__init__.py`](src/__init__.py) | Marks `src` as an importable package. | Contains package documentation; no collection or persistence logic. |
| [`src/main.py`](src/main.py) | Runs the collection and controls transactions, logging and resumption. | Reads publication pages, calls `coletar_contratacao_completa`, commits each successful procurement and updates `progresso` when permitted. Contains executable top-level code, not a `main()` function. |
| [`src/pncp_api.py`](src/pncp_api.py) | Accesses the public PNCP API and coordinates collection of a complete procurement. | `buscar_pagina_contratacao`, `buscar_itens_contratacao`, `buscar_resultado_itens` and `coletar_contratacao_completa`. Defines request filters, intervals and retry behavior. |
| [`src/pipeline.py`](src/pipeline.py) | Connects raw-record extraction to database persistence. | `salvar_orgao`, `salvar_contratacao`, `salvar_item`, `salvar_fornecedor`, `salvar_resultado` and `salvar_contratacao_completa`. Supplies internal IDs and links related entities. |
| [`src/transformacao.py`](src/transformacao.py) | Maps PNCP field names to persistence arguments and validates required identifiers. | `extrair_orgao`, `extrair_contratacao`, `extrair_item`, `extrair_resultado`, `extrair_fornecedor` and `converter_valor_centavos`. |
| [`src/db.py`](src/db.py) | Executes parameterized SQLite statements. | `inserir_*`, `buscar_*_id` and `obter_ou_inserir_*` for the five entities; `buscar_progresso_coleta` and `atualizar_progresso_coleta` for resumption. |
| [`src/normalizacao.py`](src/normalizacao.py) | Prepares text, unit labels, tokens and measurements for analysis. | `remover_acentos`, `normalizar_unidade_medida`, `normalizar_texto`, `tokenizar` and `extrair_medidas`. Operates independently of collection and database writes. |

### Collection and persistence flow

`main.py` requests publications from `pncp_api.py`. For each procurement,
`coletar_contratacao_completa` retrieves items and their results, then delegates
to `pipeline.py`. The pipeline calls `transformacao.py` to extract fields and
`db.py` to reuse or insert the related records. `main.py` owns `commit` and
`rollback`; neither the pipeline nor the database helpers confirm transactions.

Run collection from the project root with `python -m src.main`. Before running,
the configured SQLite database must contain the required tables and the `logs`
directory must exist. The database path is currently absolute in `main.py`.
Importing `src.main` also starts collection because it has top-level executable
code. Prefer importing the individual helper modules in notebooks and tests.

Each API call waits `INTERVALO_REQUISICAO` (currently 0.2 seconds) and uses
`timeout=10`. HTTP 429, timeout and connection failures receive up to three
attempts by default, with waits of 2 and 4 seconds. Other HTTP errors propagate
without retry. Item queries fetch pages of 50 records until a shorter page is
received. Result queries are skipped only when an item's `temResultado` is
explicitly `False`.

`buscar_progresso_coleta` returns 1 when no progress exists, or the saved page
plus 1. In `main.py`, an HTTP failure stops collection; another processing
failure rolls back that procurement and continues. Once `houve_falha` becomes
True, it remains True for the rest of that run, preventing later progress
updates. Successful procurements still commit. `MODO_TESTE` only disables
progress updates; it does not disable writes. `LIMITE_CONTRATACOES` applies per
page. The filter tuple used for progress is created when `pncp_api` is imported;
it is not automatically refreshed if `params_publicacao` is changed afterward.

The database's get-or-insert helpers reuse existing IDs without updating their
fields. Direct insert helpers do not check for duplicates. SQLite constraints
remain responsible for enforcing uniqueness and relationships.

### Text and measurement normalization

`remover_acentos` decomposes Unicode with NFD and removes combining marks.
`normalizar_texto` also lowercases text, trims/collapses whitespace and inserts
a space between numbers and the unit abbreviations recognized by its regex.
`tokenizar` splits that normalized text by whitespace; it keeps punctuation
and repeated tokens.

`normalizar_unidade_medida` cleans the label and maps known aliases through a
dictionary, such as `unidade`/`und` to `un`, `amp` to `ampola` and
`metro quadrado`/`m²` to `m2`. Unknown labels remain as cleaned text. The mapping
matches the entire label, preserving differences such as `ampola 2,00 ml` and
`ampola 5,00 ml`. It does not convert quantities or prices.

`CONVERSAO_MEDIDAS` maps canonical unit labels to `(target_unit, factor)`.
Normalize the source label with `normalizar_unidade_medida` before lookup,
then multiply the numeric quantity by the factor. Mass uses `g`, volume `ml`
(including `m3`), length `mm`, area `mm2`, and fixed-duration time `min`.
For example, `kg` maps to `("g", 1000)` and `h` to `("min", 60)`.
The dictionary covers all canonical labels produced by the alias dictionary,
plus `mg`, `mcg`, `cm`, `mm` and the target `mm2` used in measurement handling.
Months and commercial units such as boxes, ampoules and tablets retain their
own unit with factor 1; package contents and calendar durations are not inferred.
Smaller target units reduce common fractions but do not eliminate them: `mg`
and `mcg` still yield fractions of a gram. The dictionary uses ordinary Python
numeric factors and does not parse numeric strings, convert prices or apply
conversions automatically in the existing functions. Unknown or capacity-bearing
labels (such as `ampola 5,00 ml`) require explicit handling before conversion.

`extrair_medidas` returns ordered `(number, unit)` string pairs from normalized
text, preserving decimal separators and repeated measurements. It recognizes
`kg`, `mg`, `mcg`, `g`, `ml`, `l`, `mm`, `cm`, `m`, `t`, `ton`, `m2`, `m²`,
`m3` and `m³`; text with no match returns `[]`. For example,
`extrair_medidas("tubo 20 cm 5 mm")` returns `[("20", "cm"), ("5", "mm")]`.
Numbers may use comma-grouped thousands (`1,000`, `1,000,000.50`) or
dot-grouped thousands (`1.000`, `1.000.000,50`), as well as simple decimals
(`1,5` or `1.5`). The original separators are preserved in the returned string;
ambiguous values such as `1,500` are not interpreted or converted.
These helpers expect strings, not null values. Normalization and matching
descriptions do not establish commercial equivalence between products.

### Documentation convention

Source functions use NumPy-style docstrings in Portuguese: a summary followed
by `Parameters`, `Returns`, and, where relevant, `Raises` and `Notes` sections.
Module docstrings state each file's purpose and side effects. Comments explain
specific decisions, such as pagination termination and transaction boundaries.
Docstrings describe actual behavior and limitations; they do not add validation
or change execution. `main.py` and `__init__.py` have module documentation
because they define no functions.

## Manual insertion check

`src/transformacao.py` provides `extrair_contratacao` to map a PNCP procurement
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
`database/pncp.sqlite3` database with its tables already initialized.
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

## Collection integration check

For a direct API check, run `python -m tests.test_api`. It calls the existing
publication, item and result query functions and checks their response structure
using `assert`. Item and result checks use procurement 52/2025 of CAMARA
MUNICIPAL DE MOGI GUACU, item 1. Each query is attempted even if another fails;
any failure causes a nonzero exit status. This requires internet access and
does not use the database or pipeline saving functions. A failure may indicate
a network problem, a changed response format or changed published data; it
does not by itself establish a PNCP-wide outage.

Run `python -m tests.test_coleta` from the project root. This script uses
`assert` checks and the real PNCP API for procurement 52/2025 of CAMARA
MUNICIPAL DE MOGI GUACU. It checks the returned procurement ID, organization
link, saved items, item 1 results and supplier links, and foreign key integrity.
The test creates an in-memory database and executes `database/Query.sql` before
collection; the local database is not modified. Internet access and a working
`pipeline.salvar_contratacao_completa` implementation are required.
Network errors or changes to published PNCP records can cause this test to fail.

Currently `database/Query.sql` contains `DELETE FROM resultado;`, not table
definitions. Consequently, `test_coleta` cannot initialize its empty in-memory
database with that file and will fail before collection. Do not execute that
SQL file against a populated database just to initialize or inspect it: it
deletes result records. Schema setup and query maintenance are separate from
the source documentation described here.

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

