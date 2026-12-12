import requests as rqs
from src import pipeline
from src import transformacao

pagina = 1
params_publicacao = {"dataInicial": 20250501,
                     "dataFinal": 20250510,
                     "codigoModalidadeContratacao": 6,
                     "uf": "SP",
                     "pagina": pagina}


def buscar_pagina_contratacao(pagina: int) -> dict:
    """Request for the PNCP API all procurements of a specific page filtred by params_publicacao.

    Parameters
    ---------------
    pagina: int
        The specific page from which the procurements will made.

    Returns
    ----------------
    dict:
        JSON response returned by the PNCP API.
    
    Raises
    --------------
    rqs.RequestException:
        If the HTTPS request fails.
    """
    url_contratacao = "https://pncp.gov.br/api/consulta/v1/contratacoes/publicacao"
    params_publicacao["pagina"] = pagina
    try:
        response = rqs.get(url_contratacao, params=params_publicacao, timeout=10)
        response.raise_for_status()
        dados_publicacao = response.json() 
    except rqs.RequestException as erro:
        raise rqs.RequestException(f"Chamado da página {pagina} gerou o erro {erro}") from erro
        
    return dados_publicacao

def buscar_itens_contratacao(cnpj: str, ano: int, sequencial: int) -> dict:
    """Request all items from a specific procurement from the PNCP API.

    Parameters
    ----------
    cnpj : str
        CNPJ of the public organization responsible for the procurement.
    ano : int
        Year of the procurement.
    sequencial : int
        Sequential number of the procurement in PNCP.

    Returns
    -------
    list
        List of procurement items returned by the PNCP API.

    Raises
    ------
    rqs.RequestException
        If the HTTP request fails.
    """

    url_itens = f"https://pncp.gov.br/api/pncp/v1/orgaos/{cnpj}/compras/{ano}/{sequencial}/itens"
    try:
        response = rqs.get(url_itens, timeout=10)
        response.raise_for_status()
        dados_itens = response.json()
    except rqs.RequestException as erro:
        raise rqs.RequestException(f"Chamado de itens do cnpj {cnpj}, ano {ano} e sequencial {sequencial} gerou o erro {erro}") from erro

    return dados_itens

def buscar_resultado_itens(cnpj: str, ano: int, sequencial: int, numero_item: int)-> dict:
    """Request the results of a specific procurement item.

    Parameters
    ----------
    cnpj : str
        CNPJ of the public organization.
    ano : int
        Year of the procurement.
    sequencial : int
        Sequential number of the procurement.
    numero_item : int
        Item number inside the procurement.

    Returns
    -------
    list
        Results returned for the requested item.

    Raises
    ------
    rqs.RequestException
        If the HTTP request fails.
    """
    url_resultado = f"https://pncp.gov.br/api/pncp/v1/orgaos/{cnpj}/compras/{ano}/{sequencial}/itens/{numero_item}/resultados"
    try:
        response = rqs.get(url_resultado, timeout=10)
        response.raise_for_status()
        dados_resultado = response.json()
    except rqs.RequestException as erro:
        raise rqs.RequestException(f"Chamado de resultado referente ao cnpj {cnpj}, ano {ano} \
            ,sequencial {sequencial} e numero do item {numero_item} gerou o erro {erro}") from erro
    
    return dados_resultado

def coletar_contratacao_completa(cursor, contratacao:dict)-> int:
    """docstring"""
    
    orgao_dados = transformacao.extrair_orgao(contratacao)
    contratacao_dados = transformacao.extrair_contratacao(contratacao)
    cnpj = orgao_dados["cnpj"]
    ano = contratacao_dados["ano"]
    sequencial = contratacao_dados["sequencial"]
    dados_itens = buscar_itens_contratacao(cnpj, ano, sequencial)
    itens = dados_itens["itens"]
    resultados_por_item = {}
    for item in itens:
        numero_item = item["numeroItem"]
        dados_resultados = buscar_resultado_itens(cnpj, ano, sequencial, numero_item) 
        resultados_por_item[numero_item] = dados_resultados["listaResultados"]
    contratacao_id = pipeline.salvar_contratacao_completa(cursor, contratacao, itens, resultados_por_item)
    return contratacao_id


