"""Testes dirigidos de filtros, paginação e enriquecimento após o piloto."""

from datetime import datetime, timedelta, timezone
from concurrent.futures import ThreadPoolExecutor

import json

from coletar import BASE, CFG, COMPRAS, MOD, PNCP, ROTAS, Coleta


def compras(cliente):
    parametros = {"dataPublicacaoPncpInicial": CFG["inicio"], "dataPublicacaoPncpFinal": CFG["fim"],
                  "codigoModalidade": 5, "unidadeOrgaoUfSigla": CFG["uf"], "tamanhoPagina": 500}
    for pagina in range(1, CFG["teto_paginas_lote"] + 1):
        dados, _ = cliente.get(COMPRAS + MOD + ROTAS["contratacao"], dict(parametros, pagina=pagina),
                              "recorte_corrigido/contratacao")
        if not isinstance(dados, dict) or pagina >= (dados.get("totalPaginas") or 1):
            break
    chave = CFG["alvo"]
    cnpj = chave.split("-")[0]
    for entidade, campo, dia in (("item", "dataInclusaoPncp", "2025-05-02"),
                                 ("resultado", "dataResultadoPncp", "2025-06-18")):
        fim = (datetime.fromisoformat(dia) + timedelta(days=1)).date().isoformat()
        for pagina in range(1, CFG["teto_paginas_lote"] + 1):
            dados, _ = cliente.get(COMPRAS + MOD + ROTAS[entidade], {campo + "Inicial": dia, campo + "Final": fim,
                                  "orgaoEntidadeCnpj": cnpj, "pagina": pagina, "tamanhoPagina": 100},
                                  f"lote_ampliado/{entidade}", chave)
            if not isinstance(dados, dict) or pagina >= (dados.get("totalPaginas") or 1):
                break
    # Repetição com a mesma paginação diminuta para conferir o filtro e a data final.
    cliente.get(COMPRAS + MOD + ROTAS["contratacao"], dict(parametros, pagina=1, tamanhoPagina=2,
                dataPublicacaoPncpInicial="2025-05-02", dataPublicacaoPncpFinal="2025-05-02"), "limite_data/compras")
    # O piloto observou HTTP 400 para tamanhos inferiores a 10 nesses endpoints.
    cliente.get(COMPRAS + "/modulo-uasg/2.1_consultarOrgao_CSV", {"pagina": 1, "tamanhoPagina": 10}, "csv", "orgao")
    cliente.get(COMPRAS + "/modulo-servico/6_consultarItemServico", {"tamanhoPagina": 10}, "complementar/catser")
    cliente.get(COMPRAS + "/modulo-pesquisa-preco/1_consultarMaterial", {"tipo":"codigoItemCatalogo", "codigo":150515, "tamanhoPagina":10}, "complementar/precos")
    cliente.get(COMPRAS + "/modulo-pesquisa-preco/1.1_consultarMaterial_CSV", {"tipo":"codigoItemCatalogo", "codigo":150515, "tamanhoPagina":10}, "csv", "pesquisa_material")
    cliente.get(COMPRAS + "/modulo-fornecedor/1_consultarFornecedor", {"cnpj":"05778325000547", "ativo":"true", "tamanhoPagina":10}, "complementar/fornecedor")
    cliente.get(COMPRAS + "/modulo-ocds/1_releases", {"buyerID":"BR-48198725000162", "releaseStartDate":"2025-05-01", "releaseEndDate":"2025-05-10", "offSet":10}, "complementar/ocds")


def pncp(cliente):
    url = PNCP + "/consulta/v1/contratacoes/publicacao"
    params = {"dataInicial": CFG["inicio"].replace("-", ""), "dataFinal": CFG["fim"].replace("-", ""),
              "codigoModalidadeContratacao": CFG["modalidade"], "uf": CFG["uf"], "tamanhoPagina": 50}
    # Retomar páginas ausentes do piloto, sem refazer as já capturadas.
    paginas = set()
    teto = 34
    for log in (BASE / "brutos").glob("*piloto/pncp/requisicoes.jsonl"):
        for linha in log.read_text(encoding="utf-8").splitlines():
            m = json.loads(linha)
            if m["etapa"] == "recorte/contratacao" and m["http"] == 200 and m.get("arquivo"):
                dados = json.loads((log.parent / m["arquivo"]).read_bytes())
                paginas.add(m["params"]["pagina"])
                teto = min(dados["totalPaginas"], 40)
    for pagina in sorted(set(range(1, teto+1)) - paginas):
        dados, _ = cliente.get(url, dict(params, pagina=pagina), "recorte_continuacao/contratacao")
    chave = CFG["alvo"]
    rota = PNCP + "/pncp/v1/orgaos/48198725000162/compras/2025/52/itens"
    for pagina in (1, 2, 3):
        cliente.get(rota, {"pagina": pagina, "tamanhoPagina": 2}, "paginacao/item", chave)
    cliente.get(PNCP + "/consulta/v1/contratacoes/atualizacao", {"dataInicial": "20250618",
                "dataFinal": "20250618", "codigoModalidadeContratacao": 6, "cnpj": chave.split("-")[0],
                "pagina": 1, "tamanhoPagina": 2}, "incremental/contratacao", chave)


def executar(pasta, rotina):
    cliente = Coleta(pasta, rotina.__name__)
    try:
        rotina(cliente)
    finally:
        cliente.session.close()


if __name__ == "__main__":
    pasta = BASE / "brutos" / (datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S_%fZ_") + "sondas")
    print(pasta, flush=True)
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(lambda rotina: executar(pasta, rotina), (compras, pncp)))
