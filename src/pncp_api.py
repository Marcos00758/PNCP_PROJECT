import requests as rqs

url_contratacao = "https://pncp.gov.br/api/consulta/v1/contratacoes/publicacao"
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
    params_publicacao["pagina"] = pagina
    try:
        response = rqs.get(url_contratacao, params=params_publicacao, timeout=10)
        response.raise_for_status()
        dados_publicacao = response.json() 
    except rqs.RequestException as erro:
        raise rqs.RequestException(f"Chamado da página {pagina} gerou o erro {erro}") from erro
        
    return dados_publicacao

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

    url_itens = f"https://pncp.gov.br/api/consulta/v1/orgaos/{cnpj}/compras/{ano}/{sequencial}/itens"
    try:
        response = rqs.get(url_itens, timeout=10)
        response.raise_for_status()
        dados_itens = response.json()
    except rqs.RequestException as erro:
        raise rqs.RequestException(f"Chamado de itens do cnpj {cnpj}, ano {ano} e sequencial {sequencial} gerou o erro {erro}") from erro

    return dados_itens

def buscar_resultado_itens(cnpj: str, ano: int, sequencial: int, numero_item: int)-> list:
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
    url_resultado = f"https://pncp.gov.br/api/consulta/v1/orgaos/{cnpj}/compras/{ano}/{sequencial}/itens/{numero_item}/resultados"
    try:
        response = rqs.get(url_resultado, timeout=10)
        response.raise_for_status()
        dados_resultado = response.json()
    except rqs.RequestException as erro:
        raise rqs.RequestException(f"Chamado de resultado referente ao cnpj {cnpj}, ano {ano} \
            ,sequencial {sequencial} e numero do item {numero_item} gerou o erro {erro}") from erro
    
    return dados_resultado

def converter_valor_centavos(valor: float|None)->int|None:
    if isinstance(valor, float):
        return int(round(valor*100))
    return None

def inserir_orgao(cursor, cnpj: str, razao_social:str, poder_id:str, esfera_id:str) -> int:
    """docstring"""
    cursor.execute(
        """INSERT INTO orgao (cnpj, razao_social, poder_id, esfera_id)
        VALUES(?,?,?,?);""", (cnpj, razao_social, poder_id, esfera_id))
    return cursor.lastrowid

def buscar_orgao_id(cursor, cnpj:str) -> int|None:
    """docstring"""
    cursor.execute("SELECT id FROM orgao WHERE cnpj = ?;", (cnpj,))
    resultado = cursor.fetchone()
    if resultado is None:
        return None
    return resultado[0]

def obter_ou_inserir_orgao(cursor, cnpj: str, razao_social:str, poder_id:str, esfera_id:str) -> int:
    """docstring"""
    resultado = buscar_orgao_id(cursor, cnpj)
    if resultado is None:
        return inserir_orgao(cursor, cnpj, razao_social, poder_id, esfera_id)
    return resultado

def inserir_contratacao(cursor, orgao_id: int, ano: int, sequencial: int, numero_controle_pncp: str, numero_compra: str, processo: str,
    objeto_compra: str, valor_total_estimado_centavos: int | None, valor_total_homologado_centavos: int | None, modalidade_id: int,
    modalidade_nome: str, data_publicacao: str) -> int:
    """docstring"""
    cursor.execute("""INSERT INTO contratacao (orgao_id, ano, sequencial, numero_controle_pncp, numero_compra, processo, objeto_compra,
    valor_total_estimado_centavos, valor_total_homologado_centavos, modalidade_id, modalidade_nome, data_publicacao)
    VALUES(?,?,?,?,?,?,?,?,?,?,?,?);""", (orgao_id, ano, sequencial, numero_controle_pncp, numero_compra, processo, objeto_compra, 
                                         valor_total_estimado_centavos, valor_total_homologado_centavos, modalidade_id, 
                                         modalidade_nome, data_publicacao))
    return cursor.lastrowid

def buscar_contratacao(cursor, orgao_id: int, ano: int, sequencial: int)->int|None:
    """docstring"""
    cursor.execute("SELECT id FROM contratacao WHERE orgao_id = ? AND ano = ? AND sequencial = ?;", (orgao_id, ano, sequencial))
    resultado = cursor.fetchone()
    if resultado is None:
        return None
    return resultado[0]

def obter_ou_inserir_contratacao(cursor, orgao_id: int, ano: int, sequencial: int, numero_controle_pncp: str, numero_compra: str, processo: str,
    objeto_compra: str, valor_total_estimado_centavos: int | None, valor_total_homologado_centavos: int | None, modalidade_id: int,
    modalidade_nome: str, data_publicacao: str) -> int:
    resultado = buscar_contratacao(cursor, orgao_id, ano, sequencial)
    if resultado is None:
        return inserir_contratacao(cursor, orgao_id, ano, sequencial, numero_controle_pncp, numero_compra, processo, objeto_compra, 
                                   valor_total_estimado_centavos, valor_total_homologado_centavos, modalidade_id, modalidade_nome, data_publicacao)
    return resultado