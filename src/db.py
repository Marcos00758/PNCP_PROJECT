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

def buscar_contratacao_id(cursor, orgao_id: int, ano: int, sequencial: int)->int|None:
    """docstring"""
    cursor.execute("SELECT id FROM contratacao WHERE orgao_id = ? AND ano = ? AND sequencial = ?;", (orgao_id, ano, sequencial))
    resultado = cursor.fetchone()
    if resultado is None:
        return None
    return resultado[0]

def obter_ou_inserir_contratacao(cursor, orgao_id: int, ano: int, sequencial: int, numero_controle_pncp: str, numero_compra: str, processo: str,
    objeto_compra: str, valor_total_estimado_centavos: int | None, valor_total_homologado_centavos: int | None, modalidade_id: int,
    modalidade_nome: str, data_publicacao: str) -> int:
    resultado = buscar_contratacao_id(cursor, orgao_id, ano, sequencial)
    if resultado is None:
        return inserir_contratacao(cursor, orgao_id, ano, sequencial, numero_controle_pncp, numero_compra, processo, objeto_compra, 
                                   valor_total_estimado_centavos, valor_total_homologado_centavos, modalidade_id, modalidade_nome, data_publicacao)
    return resultado