import requests as rqs
from src import pipeline
from src import transformacao
import time

pagina = 1
params_publicacao = {"dataInicial": 20250501,
                     "dataFinal": 20250510,
                     "codigoModalidadeContratacao": 6,
                     "uf": "SP",
                     "pagina": pagina}
tupla_params_publicacao = (params_publicacao["uf"], params_publicacao["dataInicial"], params_publicacao["dataFinal"],
                           params_publicacao["codigoModalidadeContratacao"])

INTERVALO_REQUISICAO = 0.2


def buscar_pagina_contratacao(pagina: int, count: int = 0) -> dict:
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
        time.sleep(INTERVALO_REQUISICAO)
        response = rqs.get(url_contratacao, params=params_publicacao, timeout=10)
        codigo = response.status_code

        if codigo == 429:
            if count >=2: 
                response.raise_for_status()

            time.sleep(2 ** (count+1))
            return buscar_pagina_contratacao(pagina, count+1)

        response.raise_for_status()
        return response.json() 

    except (rqs.exceptions.Timeout, rqs.exceptions.ConnectionError):
        if count >=2:
            raise

        time.sleep(2 ** (count+1))
        return buscar_pagina_contratacao(pagina, count + 1)

def buscar_itens_contratacao(cnpj: str, ano: int, sequencial: int) -> list:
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
    total_itens = []
    pagina = 1
    while True:
        for tentativa in range(3):
            try:
                time.sleep(INTERVALO_REQUISICAO)
                response = rqs.get(url_itens,params={"pagina": pagina, "tamanhoPagina": 50} ,timeout=10)
                codigo = response.status_code
                if codigo == 429:
                    if tentativa == 2:
                        response.raise_for_status()
                    time.sleep(2 ** (tentativa+1))
                    continue
                response.raise_for_status()
                break
            except (rqs.exceptions.Timeout, rqs.exceptions.ConnectionError):
                if tentativa == 2:
                    raise
                time.sleep(2 ** (tentativa+1))
                continue
        else:
            raise RuntimeError("Nenhuma tentativa com sucesso.")
            
        dados = response.json() 
        total_itens.extend(dados)

        if len(dados) < 50:
            break
        pagina += 1
    return total_itens

def buscar_resultado_itens(cnpj: str, ano: int, sequencial: int, numero_item: int, count:int = 0)-> list:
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
        time.sleep(INTERVALO_REQUISICAO)
        response = rqs.get(url_resultado, timeout=10)
        codigo = response.status_code

        if codigo == 429:
            if count >=2: 
                response.raise_for_status()

            time.sleep(2 ** (count+1))
            return buscar_resultado_itens(cnpj, ano, sequencial, numero_item, count+1)
        
        response.raise_for_status()
        return response.json() 
        
    except (rqs.exceptions.Timeout, rqs.exceptions.ConnectionError):
        if count >=2:
            raise

        time.sleep(2 ** (count+1))
        return buscar_resultado_itens(cnpj, ano, sequencial, numero_item, count+1)

def coletar_contratacao_completa(cursor, contratacao:dict)-> int:
    """docstring"""
    
    orgao_dados = transformacao.extrair_orgao(contratacao)
    contratacao_dados = transformacao.extrair_contratacao(contratacao)
    cnpj = orgao_dados["cnpj"]
    ano = contratacao_dados["ano"]
    sequencial = contratacao_dados["sequencial"]
    dados_itens = buscar_itens_contratacao(cnpj, ano, sequencial)
    resultados_por_item = {}
    for item in dados_itens:
        numero_item = item["numeroItem"]
        if item.get("temResultado") is False:
            resultados_por_item[numero_item] = []
            continue
        dados_resultados = buscar_resultado_itens(cnpj, ano, sequencial, numero_item) 
        resultados_por_item[numero_item] = dados_resultados
    contratacao_id = pipeline.salvar_contratacao_completa(cursor, contratacao, dados_itens, resultados_por_item)
    return contratacao_id
