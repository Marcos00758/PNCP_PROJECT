"""Integra extração de dados e persistência SQLite.

Os IDs internos são encadeados entre órgão, contratação, item, fornecedor
e resultado. O chamador controla a transação e fornece os dados da API.
"""

from src import transformacao
from src import db

def salvar_orgao(cursor, contratacao:dict)-> int:
    """Extrair e obter ou inserir apenas o órgão de uma contratação.

    Parameters
    ----------
    cursor : sqlite3.Cursor
        Cursor da conexão SQLite; a transação é controlada pelo chamador.
    contratacao : dict
        Registro bruto de contratação retornado pelo PNCP.

    Returns
    -------
    int
        ID interno do órgão.

    Raises
    ------
    ValueError
        Se a extração encontrar uma identificação obrigatória ausente ou None.
    sqlite3.Error
        Se a persistência no banco falhar.

    Notes
    -----
    Reutiliza IDs existentes sem atualizar seus campos. O chamador controla commit e rollback.
    """
    dados_orgao = transformacao.extrair_orgao(contratacao)
    orgao_id = db.obter_ou_inserir_orgao(cursor, **dados_orgao)
    return orgao_id


def salvar_contratacao(cursor, contratacao:dict)-> int:
    """Obter ou inserir o órgão e a contratação associada.

    Parameters
    ----------
    cursor : sqlite3.Cursor
        Cursor da conexão SQLite; a transação é controlada pelo chamador.
    contratacao : dict
        Registro bruto de contratação retornado pelo PNCP.

    Returns
    -------
    int
        ID interno da contratação.

    Raises
    ------
    ValueError
        Se a extração encontrar uma identificação obrigatória ausente ou None.
    sqlite3.Error
        Se a persistência no banco falhar.

    Notes
    -----
    Reutiliza IDs existentes sem atualizar seus campos. O chamador controla commit e rollback.
    """
    orgao_id = salvar_orgao(cursor, contratacao)
    dados_contratacao = transformacao.extrair_contratacao(contratacao)
    contratacao_id = db.obter_ou_inserir_contratacao(cursor, orgao_id, **dados_contratacao)
    return contratacao_id

def salvar_item(cursor, item:dict, contratacao_id:int)-> int:
    """Extrair e obter ou inserir um item vinculado à contratação informada.

    Parameters
    ----------
    cursor : sqlite3.Cursor
        Cursor da conexão SQLite; a transação é controlada pelo chamador.
    item : dict
        Registro bruto de um item da contratação.
    contratacao_id : int
        Identificador interno da contratação na tabela contratacao.

    Returns
    -------
    int
        ID interno do item.

    Raises
    ------
    ValueError
        Se a extração encontrar uma identificação obrigatória ausente ou None.
    sqlite3.Error
        Se a persistência no banco falhar.

    Notes
    -----
    Reutiliza IDs existentes sem atualizar seus campos. O chamador controla commit e rollback.
    """
    dados_item = transformacao.extrair_item(item)
    item_id = db.obter_ou_inserir_item(cursor, contratacao_id, **dados_item)
    return item_id

def salvar_fornecedor(cursor, resultado:dict)-> int:
    """Extrair e obter ou inserir o fornecedor identificado em um resultado.

    Parameters
    ----------
    cursor : sqlite3.Cursor
        Cursor da conexão SQLite; a transação é controlada pelo chamador.
    resultado : dict
        Registro bruto do resultado, incluindo os dados do fornecedor.

    Returns
    -------
    int
        ID interno do fornecedor.

    Raises
    ------
    ValueError
        Se a extração encontrar uma identificação obrigatória ausente ou None.
    sqlite3.Error
        Se a persistência no banco falhar.

    Notes
    -----
    Reutiliza IDs existentes sem atualizar seus campos. O chamador controla commit e rollback.
    """
    dados_fornecedor = transformacao.extrair_fornecedor(resultado)
    fornecedor_id = db.obter_ou_inserir_fornecedor(cursor, **dados_fornecedor)
    
    return fornecedor_id

def salvar_resultado(cursor, resultado:dict, item_id:int)-> int:
    """Obter ou inserir o fornecedor e o resultado vinculado ao item.

    Parameters
    ----------
    cursor : sqlite3.Cursor
        Cursor da conexão SQLite; a transação é controlada pelo chamador.
    resultado : dict
        Registro bruto do resultado, incluindo os dados do fornecedor.
    item_id : int
        Identificador interno do item na tabela item.

    Returns
    -------
    int
        ID interno do resultado.

    Raises
    ------
    ValueError
        Se a extração encontrar uma identificação obrigatória ausente ou None.
    sqlite3.Error
        Se a persistência no banco falhar.

    Notes
    -----
    Reutiliza IDs existentes sem atualizar seus campos. O chamador controla commit e rollback.
    """
    fornecedor_id = salvar_fornecedor(cursor, resultado)
    dados_resultado = transformacao.extrair_resultado(resultado)
    resultado_id = db.obter_ou_inserir_resultado(cursor, item_id, fornecedor_id, **dados_resultado)
    return resultado_id

def salvar_contratacao_completa(cursor, contratacao: dict, itens: list[dict], 
                                resultados_por_item: dict[int, list[dict]]) -> int:
    """Persistir órgão, contratação, itens, fornecedores e resultados associados.

    Parameters
    ----------
    cursor : sqlite3.Cursor
        Cursor da conexão SQLite; a transação é controlada pelo chamador.
    contratacao : dict
        Registro bruto de contratação retornado pelo PNCP.
    itens : list of dict
        Itens brutos pertencentes à contratação.
    resultados_por_item : dict of int to list of dict
        Resultados brutos indexados pelo numeroItem da contratação.

    Returns
    -------
    int
        ID interno da contratação.

    Raises
    ------
    ValueError
        Se a extração encontrar uma identificação obrigatória ausente ou None.
    sqlite3.Error
        Se a persistência no banco falhar.

    Notes
    -----
    Reutiliza IDs existentes sem atualizar seus campos. O chamador controla commit e rollback.
    Itens sem entrada em resultados_por_item são salvos sem resultados.
    Não realiza requisições HTTP; todos os registros são fornecidos como argumentos.
    """
    contratacao_id = salvar_contratacao(cursor, contratacao)
    for item in itens:
        item_id = salvar_item(cursor, item, contratacao_id)
        numero_item = item["numeroItem"]
        for resultado in resultados_por_item.get(numero_item, []):
            salvar_resultado(cursor, resultado, item_id)
    return contratacao_id
