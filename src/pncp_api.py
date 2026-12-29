"""Consulta publicações, itens e resultados na API pública do PNCP.

Contém os filtros da coleta, paginação de itens, intervalo entre chamadas
e novas tentativas para HTTP 429, timeout e falhas de conexão.
A coleta completa delega a persistência ao pipeline sem confirmar a transação.
"""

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
    """Consultar uma página de publicações usando os filtros do módulo.

    Parameters
    ----------
    pagina : int
        Número da página de publicações a consultar, a partir de 1.
    count : int, optional
        Contador interno de novas tentativas; iniciar em 0.

    Returns
    -------
    dict
        Resposta PNCP com a lista data e os metadados de paginação.

    Raises
    ------
    requests.RequestException
        Se ocorrer erro HTTP ou se as tentativas de conexão se esgotarem.
    requests.exceptions.JSONDecodeError
        Se a resposta não contiver JSON válido.

    Notes
    -----
    Aguarda INTERVALO_REQUISICAO antes de cada chamada e usa timeout=10.
    Com count=0, realiza até três tentativas para HTTP 429, timeout
    ou erro de conexão, com esperas de 2 e 4 segundos entre tentativas.
    Outros erros HTTP não são repetidos. Erros de JSON são propagados.
    Altera params_publicacao["pagina"]. tupla_params_publicacao é criada
    na importação e não acompanha alterações posteriores no dicionário.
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
    """Consultar e reunir as páginas de itens de uma contratação.

    Parameters
    ----------
    cnpj : str
        CNPJ do órgão, preservado como texto, inclusive zeros iniciais.
    ano : int
        Ano da compra no PNCP.
    sequencial : int
        Sequencial da compra no PNCP, dentro do órgão e ano.

    Returns
    -------
    list of dict
        Itens acumulados de todas as páginas consultadas.

    Raises
    ------
    requests.RequestException
        Se ocorrer erro HTTP ou se as tentativas de conexão se esgotarem.
    requests.exceptions.JSONDecodeError
        Se a resposta não contiver JSON válido.
    RuntimeError
        Se o laço de tentativas terminar sem uma resposta utilizável.

    Notes
    -----
    Consulta páginas de 50 itens até receber uma lista com menos de 50.
    Aguarda INTERVALO_REQUISICAO e usa timeout=10 em cada chamada.
    Por página, realiza até três tentativas para HTTP 429, timeout ou
    erro de conexão, com esperas de 2 e 4 segundos. Outros erros HTTP
    não são repetidos. A resposta de cada página deve ser uma lista.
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

        # Uma página cheia pode ter continuação; a última precisa ter menos de 50 itens.
        if len(dados) < 50:
            break
        pagina += 1
    return total_itens

def buscar_resultado_itens(cnpj: str, ano: int, sequencial: int, numero_item: int, count:int = 0)-> list:
    """Consultar os resultados publicados para um item da contratação.

    Parameters
    ----------
    cnpj : str
        CNPJ do órgão, preservado como texto, inclusive zeros iniciais.
    ano : int
        Ano da compra no PNCP.
    sequencial : int
        Sequencial da compra no PNCP, dentro do órgão e ano.
    numero_item : int
        Número do item dentro da contratação.
    count : int, optional
        Contador interno de novas tentativas; iniciar em 0.

    Returns
    -------
    list of dict
        Lista bruta de resultados recebida; pode ser vazia.

    Raises
    ------
    requests.RequestException
        Se ocorrer erro HTTP ou se as tentativas de conexão se esgotarem.
    requests.exceptions.JSONDecodeError
        Se a resposta não contiver JSON válido.

    Notes
    -----
    Aguarda INTERVALO_REQUISICAO antes de cada chamada e usa timeout=10.
    Com count=0, realiza até três tentativas para HTTP 429, timeout
    ou erro de conexão, com esperas de 2 e 4 segundos entre tentativas.
    Outros erros HTTP não são repetidos. Erros de JSON são propagados.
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
    """Consultar itens e resultados e persistir a contratação completa.

    Parameters
    ----------
    cursor : sqlite3.Cursor
        Cursor da conexão SQLite; a transação é controlada pelo chamador.
    contratacao : dict
        Registro bruto de contratação retornado pelo PNCP.

    Returns
    -------
    int
        ID interno da contratação retornado pelo pipeline.

    Raises
    ------
    requests.RequestException
        Se ocorrer erro HTTP ou se as tentativas de conexão se esgotarem.
    requests.exceptions.JSONDecodeError
        Se a resposta não contiver JSON válido.
    ValueError
        Se uma identificação obrigatória estiver ausente ou None.
    KeyError
        Se um item retornado não possuir numeroItem.
    sqlite3.Error
        Se a persistência falhar.

    Notes
    -----
    Pula a consulta de resultados apenas quando temResultado é exatamente False.
    Ausência desse campo ou None não impede a consulta. Todos os dados
    são consultados antes de chamar o pipeline. Não executa commit ou rollback.
    """
    
    orgao_dados = transformacao.extrair_orgao(contratacao)
    contratacao_dados = transformacao.extrair_contratacao(contratacao)
    cnpj = orgao_dados["cnpj"]
    ano = contratacao_dados["ano"]
    sequencial = contratacao_dados["sequencial"]
    dados_itens = buscar_itens_contratacao(cnpj, ano, sequencial)
    resultados_por_item = {}
    for item in dados_itens:
        numero_item = item["numeroItem"]
        # Só o False explícito dispensa a consulta; campo ausente não significa ausência de resultado.
        if item.get("temResultado") is False:
            resultados_por_item[numero_item] = []
            continue
        dados_resultados = buscar_resultado_itens(cnpj, ano, sequencial, numero_item) 
        resultados_por_item[numero_item] = dados_resultados
    contratacao_id = pipeline.salvar_contratacao_completa(cursor, contratacao, dados_itens, resultados_por_item)
    return contratacao_id
