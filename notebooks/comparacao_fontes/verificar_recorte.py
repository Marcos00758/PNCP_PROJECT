"""Conclui páginas faltantes e valida a janela de publicação por intervalo ampliado."""

from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone

from analisar import ler_evidencias
from coletar import BASE, CFG, COMPRAS, MOD, PNCP, ROTAS, Coleta


def pncp(pasta):
    capturadas = {}
    for meta, dados in ler_evidencias():
        if meta["fonte"] == "pncp" and meta["etapa"] in ("recorte/contratacao", "recorte_continuacao/contratacao") and isinstance(dados, dict):
            capturadas[meta["params"]["pagina"]] = dados
    limite = min(40, max((dados["totalPaginas"] for dados in capturadas.values()), default=0))
    cliente = Coleta(pasta,"pncp")
    try:
        for pagina in sorted(set(range(1, limite+1))-capturadas.keys()):
            cliente.get(PNCP+"/consulta/v1/contratacoes/publicacao", {
                "dataInicial":CFG["inicio"].replace("-",""), "dataFinal":CFG["fim"].replace("-",""),
                "codigoModalidadeContratacao":6, "uf":CFG["uf"], "pagina":pagina,"tamanhoPagina":50},
                "recorte_continuacao/contratacao")
    finally:
        cliente.session.close()


def atualizacao_pncp(pasta):
    cliente = Coleta(pasta,"pncp")
    try:
        for inicio, fim in (("20250618", "20250618"), ("20250916", "20250917")):
            cliente.get(PNCP+"/consulta/v1/contratacoes/atualizacao", {
                "dataInicial":inicio,"dataFinal":fim,"codigoModalidadeContratacao":6,
                "cnpj":CFG["alvo"].split("-")[0],"pagina":1,"tamanhoPagina":10},
                "incremental/contratacao",CFG["alvo"])
    finally:
        cliente.session.close()


def compras(pasta):
    cliente = Coleta(pasta,"compras")
    try:
        inicio = (date.fromisoformat(CFG["inicio"]) - timedelta(days=1)).isoformat()
        fim = (date.fromisoformat(CFG["fim"]) + timedelta(days=1)).isoformat()
        for pagina in range(1,CFG["teto_paginas_lote"]+1):
            dados,_ = cliente.get(COMPRAS+MOD+ROTAS["contratacao"], {"pagina":pagina,"tamanhoPagina":500,
                "dataPublicacaoPncpInicial":inicio,"dataPublicacaoPncpFinal":fim,
                "codigoModalidade":5,"unidadeOrgaoUfSigla":CFG["uf"]},"recorte_janela_ampliada/contratacao")
            if not isinstance(dados,dict) or pagina >= (dados.get("totalPaginas") or 1):
                break
        # Confere o filtro de data para itens e resultados por ID, com a data efetivamente observada.
        for rota,dia,entidade in (("2.1_consultarItensContratacoes_PNCP_14133_Id","2025-09-16","item"),
                                  ("3.1_consultarResultadoItensContratacoes_PNCP_14133_Id","2025-06-18","resultado")):
            cliente.get(COMPRAS+MOD+rota,{"tipo":"numeroControlePNCPCompra","codigo":CFG["alvo"],
                        "dataAtualizacaoPncp":dia},f"incremental/{entidade}",CFG["alvo"])
    finally:
        cliente.session.close()


if __name__ == "__main__":
    pasta = BASE/"brutos"/(datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S_%fZ_")+"recorte")
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(lambda f:f(pasta),(pncp,compras)))
    atualizacao_pncp(pasta.with_name(pasta.name+"_atualizacao"))
