from src import pncp_api


def testar_publicacoes():
    dados = pncp_api.buscar_pagina_contratacao(1)
    assert isinstance(dados, dict), "Publicações devem retornar um dicionário."
    assert isinstance(dados.get("data"), list), "Publicações devem conter a lista data."
    assert dados["data"], "O período configurado deve retornar contratações."
    assert dados["numeroPagina"] == 1
    assert dados["totalPaginas"] >= 1
    for contratacao in dados["data"]:
        assert isinstance(contratacao, dict)
        assert contratacao["orgaoEntidade"]["cnpj"]
        assert contratacao["anoCompra"] is not None
        assert contratacao["sequencialCompra"] is not None
    print("Publicações: OK —", len(dados["data"]), "contratações na página 1.")


def testar_itens():
    itens = pncp_api.buscar_itens_contratacao("48198725000162", 2025, 52)
    assert isinstance(itens, list), "O endpoint de itens deve retornar uma lista."
    assert itens, "A contratação 52/2025 deve conter itens."
    for item in itens:
        assert isinstance(item, dict)
        assert item["numeroItem"] is not None
        assert item.get("descricao"), "O item deve ter descrição."
    assert any(item["numeroItem"] == 1 for item in itens)
    print("Itens: OK —", len(itens), "itens da contratação 52/2025.")


def testar_resultados():
    resultados = pncp_api.buscar_resultado_itens("48198725000162", 2025, 52, 1)
    assert isinstance(resultados, list), "O endpoint de resultados deve retornar uma lista."
    assert resultados, "O item 1 da contratação 52/2025 deve ter resultados."
    for resultado in resultados:
        assert isinstance(resultado, dict)
        assert resultado["sequencialResultado"] is not None
        assert resultado["niFornecedor"], "O resultado deve identificar o fornecedor."
        assert resultado["numeroItem"] == 1
    print("Resultados: OK —", len(resultados), "resultados do item 1.")


if __name__ == "__main__":
    falhas = []
    for teste in (testar_publicacoes, testar_itens, testar_resultados):
        try:
            teste()
        except Exception as erro:
            falhas.append(teste.__name__)
            print(f"{teste.__name__}: FALHOU — {type(erro).__name__}: {erro}")

    assert not falhas, f"Consultas que falharam: {', '.join(falhas)}"
    print("As três consultas à API do PNCP foram validadas.")
