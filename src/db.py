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

def inserir_item(cursor, contratacao_id:int, numero_item:int, descricao:str, material_ou_servico:str, quantidade: float, 
                  unidade_medida:str, valor_unitario_estimado_centavos: int|None, valor_total_estimado_centavos:int|None) -> int:
    """docstring"""
    cursor.execute(
        """INSERT INTO item (contratacao_id, numero_item, descricao, material_ou_servico, quantidade, unidade_medida,
          valor_unitario_estimado_centavos, valor_total_estimado_centavos)
        VALUES(?,?,?,?,?,?,?,?);""", (contratacao_id, numero_item, descricao, material_ou_servico, quantidade, unidade_medida,
                                       valor_unitario_estimado_centavos, valor_total_estimado_centavos))
    return cursor.lastrowid

def buscar_item_id(cursor, contratacao_id:int, numero_item:int)->int|None:
    """docstring"""
    cursor.execute("SELECT id FROM item WHERE contratacao_id = ? AND numero_item = ?", (contratacao_id, numero_item))
    resultado = cursor.fetchone()
    if resultado is None:
        return None
    return resultado[0]

def obter_ou_inserir_item(cursor, contratacao_id:int, numero_item:int, descricao:str, material_ou_servico:str, quantidade: int, 
                  unidade_medida:str, valor_unitario_estimado_centavos: int|None, valor_total_estimado_centavos:int|None) -> int:
    """docstring"""
    resultado = buscar_item_id(cursor, contratacao_id, numero_item)
    if resultado is None:
        return inserir_item(cursor, contratacao_id, numero_item, descricao, material_ou_servico, quantidade, unidade_medida,
                                       valor_unitario_estimado_centavos, valor_total_estimado_centavos)
    return resultado

def inserir_fornecedor(cursor, ni_fornecedor: str, razao_social: str | None, tipo_pessoa: str | None,
                        porte_id: int | None, porte_nome: str | None, natureza_juridica_id: str | None,
                          natureza_juridica_nome: str | None, codigo_pais: str | None)->int:
    """docstring"""
    cursor.execute(
            """INSERT INTO fornecedor (ni_fornecedor, razao_social, tipo_pessoa, porte_id, porte_nome,
              natureza_juridica_id, natureza_juridica_nome, codigo_pais)
            VALUES(?,?,?,?,?,?,?,?);""", (ni_fornecedor, razao_social, tipo_pessoa, porte_id, porte_nome, natureza_juridica_id,
                                           natureza_juridica_nome, codigo_pais))
    return cursor.lastrowid

def buscar_fornecedor_id(cursor, ni_fornecedor:str)->int|None:
    """docstring"""
    cursor.execute("SELECT id FROM fornecedor WHERE ni_fornecedor = ?", (ni_fornecedor,))
    resultado = cursor.fetchone()
    if resultado is None:
        return None
    return resultado[0]

def obter_ou_inserir_fornecedor(cursor, ni_fornecedor: str, razao_social: str | None, tipo_pessoa: str | None,
                        porte_id: int | None, porte_nome: str | None, natureza_juridica_id: str | None,
                          natureza_juridica_nome: str | None, codigo_pais: str | None)->int:
    """docstring"""
    resultado = buscar_fornecedor_id(cursor, ni_fornecedor)
    if resultado is None:
        return inserir_fornecedor(cursor, ni_fornecedor, razao_social, tipo_pessoa, porte_id, porte_nome, natureza_juridica_id,
                                 natureza_juridica_nome, codigo_pais)
    return resultado

def inserir_resultado(cursor, item_id:int, fornecedor_id:int, sequencial_resultado:int, quantidade_homologada:float,
                      valor_unitario_homologado_centavos:int|None, valor_total_homologado_centavos:int|None, percentual_desconto:float,
                        data_resultado:str, situacao_resultado_id:int, situacao_resultado_nome:str) -> int:
    """docstring"""
    cursor.execute(
            """INSERT INTO resultado (item_id, fornecedor_id, sequencial_resultado, quantidade,
            valor_unitario_homologado_centavos, valor_total_homologado_centavos, percentual_desconto, 
            data_resultado, situacao_resultado_id, situacao_resultado_nome)
            VALUES(?,?,?,?,?,?,?,?,?,?);""", (item_id, fornecedor_id, sequencial_resultado, quantidade_homologada,
                                               valor_unitario_homologado_centavos, valor_total_homologado_centavos,
                                                 percentual_desconto, data_resultado, situacao_resultado_id, situacao_resultado_nome))
    return cursor.lastrowid

def buscar_resultado_id(cursor, item_id:int, sequencial_resultado:int)->int|None:
    """docstring"""
    cursor.execute("SELECT id FROM resultado WHERE item_id = ? AND sequencial_resultado = ?", (item_id, sequencial_resultado))
    resultado = cursor.fetchone()
    if resultado is None:
        return None
    return resultado[0]

def obter_ou_inserir_resultado(cursor, item_id:int, fornecedor_id:int, sequencial_resultado:int, quantidade_homologada:float,
                      valor_unitario_homologado_centavos:int|None, valor_total_homologado_centavos:int|None, percentual_desconto:float,
                        data_resultado:str, situacao_resultado_id:int, situacao_resultado_nome:str) -> int:
    """docstring"""
    resultado = buscar_resultado_id(cursor, item_id, sequencial_resultado)
    if resultado is None:
        return inserir_resultado(cursor, item_id, fornecedor_id, sequencial_resultado, quantidade_homologada,
                                 valor_unitario_homologado_centavos, valor_total_homologado_centavos,
                                   percentual_desconto, data_resultado, situacao_resultado_id, situacao_resultado_nome)
    return resultado

def buscar_progresso_coleta(cursor, uf:str, data_inicial:int, data_final:int, 
                            codigo_modalidade_contratacao: int)-> int:
    cursor.execute("""SELECT ultima_pagina FROM progresso WHERE uf = ? AND data_inicial = ? AND 
                   data_final = ? AND codigo_modalidade_contratacao = ?""", (uf, data_inicial, data_final,
                                                                             codigo_modalidade_contratacao))
    resultado = cursor.fetchone()
    if resultado is None:
        return 1
    return resultado[0] + 1

def atualizar_progresso_coleta(cursor, uf:str, data_inicial:int, data_final:int, 
                            codigo_modalidade_contratacao: int, ultima_pagina: int)->None:
    cursor.execute("""SELECT ultima_pagina FROM progresso WHERE uf = ? AND data_inicial = ? AND 
                   data_final = ? AND codigo_modalidade_contratacao = ?""", (uf, data_inicial, data_final,
                                                                             codigo_modalidade_contratacao))
    if cursor.fetchone() is None:
        cursor.execute("""INSERT INTO progresso (uf, data_inicial, data_final, 
        codigo_modalidade_contratacao, ultima_pagina) VALUES (?,?,?,?,?)""", (uf, data_inicial, data_final,
                                                                              codigo_modalidade_contratacao, ultima_pagina))
    else:
        cursor.execute("""UPDATE progresso SET ultima_pagina = ? WHERE uf = ? AND data_inicial = ? AND 
                   data_final = ? AND codigo_modalidade_contratacao = ?""", (ultima_pagina, uf, data_inicial, data_final,
                                                                             codigo_modalidade_contratacao))