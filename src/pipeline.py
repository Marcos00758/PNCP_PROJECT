from src import transformacao
from src import db

def salvar_orgao(cursor, contratacao:dict)-> int:
    """Save a procurement and its organization into the database."""
    dados_orgao = transformacao.extrair_orgao(contratacao)
    orgao_id = db.obter_ou_inserir_orgao(cursor, **dados_orgao)
    return orgao_id


def salvar_contratacao(cursor, contratacao:dict)-> int:
    """Save a procurement and its organization into the database."""
    orgao_id = salvar_orgao(cursor, contratacao)
    dados_contratacao = transformacao.extrair_contratacao(contratacao)
    contratacao_id = db.obter_ou_inserir_contratacao(cursor, orgao_id, **dados_contratacao)
    return contratacao_id

def salvar_item(cursor, item:dict, contratacao_id:int)-> int:
    """Save an item and its organization into the database."""
    dados_item = transformacao.extrair_item(item)
    item_id = db.obter_ou_inserir_item(cursor, contratacao_id, **dados_item)
    return item_id

def salvar_fornecedor(cursor, resultado:dict)-> int:
    """Save a supplier and its organization into the database."""
    dados_fornecedor = transformacao.extrair_fornecedor(resultado)
    fornecedor_id = db.obter_ou_inserir_fornecedor(cursor, **dados_fornecedor)
    
    return fornecedor_id

def salvar_resultado(cursor, resultado:dict, item_id:int)-> int:
    """Save a result and its organization into the database."""
    fornecedor_id = salvar_fornecedor(cursor, resultado)
    dados_resultado = transformacao.extrair_resultado(resultado)
    resultado_id = db.obter_ou_inserir_resultado(cursor, item_id, fornecedor_id, **dados_resultado)
    return resultado_id

def salvar_contratacao_completa(cursor, contratacao: dict, itens: list[dict], 
                                resultados_por_item: dict[int, list[dict]]) -> int:
    """docstring"""
    contratacao_id = salvar_contratacao(cursor, contratacao)
    for item in itens:
        item_id = salvar_item(cursor, item, contratacao_id)
        numero_item = item["numeroItem"]
        for resultado in resultados_por_item.get(numero_item, []):
            salvar_resultado(cursor, resultado, item_id)
    return contratacao_id
