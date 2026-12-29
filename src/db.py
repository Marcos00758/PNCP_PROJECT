"""Acesso SQLite às entidades e ao progresso da coleta.

As funções usam SQL parametrizado e não executam commit nem rollback.
As rotinas obter_ou_inserir reutilizam registros existentes sem atualizá-los.
"""

def inserir_orgao(cursor, cnpj: str, razao_social:str, poder_id:str, esfera_id:str) -> int:
    """Inserir um registro de órgão e retornar seu ID interno.

    Parameters
    ----------
    cursor : sqlite3.Cursor
        Cursor da conexão SQLite; a transação é controlada pelo chamador.
    cnpj : str
        CNPJ do órgão, preservado como texto, inclusive zeros iniciais.
    razao_social : str or None
        Nome do órgão ou fornecedor conforme o registro de origem.
    poder_id : str or None
        Código do poder informado pelo PNCP.
    esfera_id : str or None
        Código da esfera administrativa informado pelo PNCP.

    Returns
    -------
    int
        ID atribuído pelo SQLite ao registro inserido (lastrowid).

    Raises
    ------
    sqlite3.Error
        Se houver erro SQL, de conexão ou violação de restrições.

    Notes
    -----
    Não verifica duplicatas antes do INSERT e não confirma a transação.
    """
    cursor.execute(
        """INSERT INTO orgao (cnpj, razao_social, poder_id, esfera_id)
        VALUES(?,?,?,?);""", (cnpj, razao_social, poder_id, esfera_id))
    return cursor.lastrowid

def buscar_orgao_id(cursor, cnpj:str) -> int|None:
    """Buscar o ID de órgão por cnpj.

    Parameters
    ----------
    cursor : sqlite3.Cursor
        Cursor da conexão SQLite; a transação é controlada pelo chamador.
    cnpj : str
        CNPJ do órgão, preservado como texto, inclusive zeros iniciais.

    Returns
    -------
    int or None
        ID do registro encontrado, ou None quando a busca não retorna linha.

    Raises
    ------
    sqlite3.Error
        Se houver erro SQL, de conexão ou violação de restrições.

    Notes
    -----
    Executa apenas uma consulta SELECT.
    """
    cursor.execute("SELECT id FROM orgao WHERE cnpj = ?;", (cnpj,))
    resultado = cursor.fetchone()
    if resultado is None:
        return None
    return resultado[0]

def obter_ou_inserir_orgao(cursor, cnpj: str, razao_social:str, poder_id:str, esfera_id:str) -> int:
    """Reutilizar ou inserir um registro de órgão, usando cnpj.

    Parameters
    ----------
    cursor : sqlite3.Cursor
        Cursor da conexão SQLite; a transação é controlada pelo chamador.
    cnpj : str
        CNPJ do órgão, preservado como texto, inclusive zeros iniciais.
    razao_social : str or None
        Nome do órgão ou fornecedor conforme o registro de origem.
    poder_id : str or None
        Código do poder informado pelo PNCP.
    esfera_id : str or None
        Código da esfera administrativa informado pelo PNCP.

    Returns
    -------
    int
        ID interno do registro existente ou recém-inserido.

    Raises
    ------
    sqlite3.Error
        Se houver erro SQL, de conexão ou violação de restrições.

    Notes
    -----
    Dados de registros existentes não são atualizados. Não confirma a transação.
    A consulta seguida de inserção não substitui as restrições UNIQUE do banco.
    """
    resultado = buscar_orgao_id(cursor, cnpj)
    if resultado is None:
        return inserir_orgao(cursor, cnpj, razao_social, poder_id, esfera_id)
    return resultado

def inserir_contratacao(cursor, orgao_id: int, ano: int, sequencial: int, numero_controle_pncp: str, numero_compra: str, processo: str,
    objeto_compra: str, valor_total_estimado_centavos: int | None, valor_total_homologado_centavos: int | None, modalidade_id: int,
    modalidade_nome: str, data_publicacao: str) -> int:
    """Inserir um registro de contratação e retornar seu ID interno.

    Parameters
    ----------
    cursor : sqlite3.Cursor
        Cursor da conexão SQLite; a transação é controlada pelo chamador.
    orgao_id : int
        Identificador interno do órgão na tabela orgao.
    ano : int
        Ano da compra no PNCP.
    sequencial : int
        Sequencial da compra no PNCP, dentro do órgão e ano.
    numero_controle_pncp : str or None
        Número de controle completo da contratação no PNCP.
    numero_compra : str or None
        Número da compra no sistema de origem.
    processo : str or None
        Identificador do processo administrativo.
    objeto_compra : str or None
        Descrição do objeto da contratação.
    valor_total_estimado_centavos : int or None
        Valor total estimado em centavos, ou None quando não informado.
    valor_total_homologado_centavos : int or None
        Valor total homologado em centavos, ou None quando não informado.
    modalidade_id : int or None
        Código da modalidade da contratação.
    modalidade_nome : str or None
        Nome da modalidade da contratação.
    data_publicacao : str or None
        Data de publicação no formato textual recebido do PNCP.

    Returns
    -------
    int
        ID atribuído pelo SQLite ao registro inserido (lastrowid).

    Raises
    ------
    sqlite3.Error
        Se houver erro SQL, de conexão ou violação de restrições.

    Notes
    -----
    Não verifica duplicatas antes do INSERT e não confirma a transação.
    """
    cursor.execute("""INSERT INTO contratacao (orgao_id, ano, sequencial, numero_controle_pncp, numero_compra, processo, objeto_compra,
    valor_total_estimado_centavos, valor_total_homologado_centavos, modalidade_id, modalidade_nome, data_publicacao)
    VALUES(?,?,?,?,?,?,?,?,?,?,?,?);""", (orgao_id, ano, sequencial, numero_controle_pncp, numero_compra, processo, objeto_compra, 
                                         valor_total_estimado_centavos, valor_total_homologado_centavos, modalidade_id, 
                                         modalidade_nome, data_publicacao))
    return cursor.lastrowid

def buscar_contratacao_id(cursor, orgao_id: int, ano: int, sequencial: int)->int|None:
    """Buscar o ID de contratação por orgao_id, ano e sequencial.

    Parameters
    ----------
    cursor : sqlite3.Cursor
        Cursor da conexão SQLite; a transação é controlada pelo chamador.
    orgao_id : int
        Identificador interno do órgão na tabela orgao.
    ano : int
        Ano da compra no PNCP.
    sequencial : int
        Sequencial da compra no PNCP, dentro do órgão e ano.

    Returns
    -------
    int or None
        ID do registro encontrado, ou None quando a busca não retorna linha.

    Raises
    ------
    sqlite3.Error
        Se houver erro SQL, de conexão ou violação de restrições.

    Notes
    -----
    Executa apenas uma consulta SELECT.
    """
    cursor.execute("SELECT id FROM contratacao WHERE orgao_id = ? AND ano = ? AND sequencial = ?;", (orgao_id, ano, sequencial))
    resultado = cursor.fetchone()
    if resultado is None:
        return None
    return resultado[0]

def obter_ou_inserir_contratacao(cursor, orgao_id: int, ano: int, sequencial: int, numero_controle_pncp: str, numero_compra: str, processo: str,
    objeto_compra: str, valor_total_estimado_centavos: int | None, valor_total_homologado_centavos: int | None, modalidade_id: int,
    modalidade_nome: str, data_publicacao: str) -> int:
    """Reutilizar ou inserir um registro de contratação, usando orgao_id, ano e sequencial.

    Parameters
    ----------
    cursor : sqlite3.Cursor
        Cursor da conexão SQLite; a transação é controlada pelo chamador.
    orgao_id : int
        Identificador interno do órgão na tabela orgao.
    ano : int
        Ano da compra no PNCP.
    sequencial : int
        Sequencial da compra no PNCP, dentro do órgão e ano.
    numero_controle_pncp : str or None
        Número de controle completo da contratação no PNCP.
    numero_compra : str or None
        Número da compra no sistema de origem.
    processo : str or None
        Identificador do processo administrativo.
    objeto_compra : str or None
        Descrição do objeto da contratação.
    valor_total_estimado_centavos : int or None
        Valor total estimado em centavos, ou None quando não informado.
    valor_total_homologado_centavos : int or None
        Valor total homologado em centavos, ou None quando não informado.
    modalidade_id : int or None
        Código da modalidade da contratação.
    modalidade_nome : str or None
        Nome da modalidade da contratação.
    data_publicacao : str or None
        Data de publicação no formato textual recebido do PNCP.

    Returns
    -------
    int
        ID interno do registro existente ou recém-inserido.

    Raises
    ------
    sqlite3.Error
        Se houver erro SQL, de conexão ou violação de restrições.

    Notes
    -----
    Dados de registros existentes não são atualizados. Não confirma a transação.
    A consulta seguida de inserção não substitui as restrições UNIQUE do banco.
    """
    resultado = buscar_contratacao_id(cursor, orgao_id, ano, sequencial)
    if resultado is None:
        return inserir_contratacao(cursor, orgao_id, ano, sequencial, numero_controle_pncp, numero_compra, processo, objeto_compra, 
                                   valor_total_estimado_centavos, valor_total_homologado_centavos, modalidade_id, modalidade_nome, data_publicacao)
    return resultado

def inserir_item(cursor, contratacao_id:int, numero_item:int, descricao:str, material_ou_servico:str, quantidade: float, 
                  unidade_medida:str, valor_unitario_estimado_centavos: int|None, valor_total_estimado_centavos:int|None) -> int:
    """Inserir um registro de item e retornar seu ID interno.

    Parameters
    ----------
    cursor : sqlite3.Cursor
        Cursor da conexão SQLite; a transação é controlada pelo chamador.
    contratacao_id : int
        Identificador interno da contratação na tabela contratacao.
    numero_item : int
        Número do item dentro da contratação.
    descricao : str or None
        Descrição original do item.
    material_ou_servico : str or None
        Classificação do item: material (M) ou serviço (S).
    quantidade : int or float or None
        Quantidade estimada do item, sem conversão de unidade.
    unidade_medida : str or None
        Unidade de medida original do item.
    valor_unitario_estimado_centavos : int or None
        Preço unitário estimado em centavos, ou None quando ausente.
    valor_total_estimado_centavos : int or None
        Valor total estimado em centavos, ou None quando não informado.

    Returns
    -------
    int
        ID atribuído pelo SQLite ao registro inserido (lastrowid).

    Raises
    ------
    sqlite3.Error
        Se houver erro SQL, de conexão ou violação de restrições.

    Notes
    -----
    Não verifica duplicatas antes do INSERT e não confirma a transação.
    """
    cursor.execute(
        """INSERT INTO item (contratacao_id, numero_item, descricao, material_ou_servico, quantidade, unidade_medida,
          valor_unitario_estimado_centavos, valor_total_estimado_centavos)
        VALUES(?,?,?,?,?,?,?,?);""", (contratacao_id, numero_item, descricao, material_ou_servico, quantidade, unidade_medida,
                                       valor_unitario_estimado_centavos, valor_total_estimado_centavos))
    return cursor.lastrowid

def buscar_item_id(cursor, contratacao_id:int, numero_item:int)->int|None:
    """Buscar o ID de item por contratacao_id e numero_item.

    Parameters
    ----------
    cursor : sqlite3.Cursor
        Cursor da conexão SQLite; a transação é controlada pelo chamador.
    contratacao_id : int
        Identificador interno da contratação na tabela contratacao.
    numero_item : int
        Número do item dentro da contratação.

    Returns
    -------
    int or None
        ID do registro encontrado, ou None quando a busca não retorna linha.

    Raises
    ------
    sqlite3.Error
        Se houver erro SQL, de conexão ou violação de restrições.

    Notes
    -----
    Executa apenas uma consulta SELECT.
    """
    cursor.execute("SELECT id FROM item WHERE contratacao_id = ? AND numero_item = ?", (contratacao_id, numero_item))
    resultado = cursor.fetchone()
    if resultado is None:
        return None
    return resultado[0]

def obter_ou_inserir_item(cursor, contratacao_id:int, numero_item:int, descricao:str, material_ou_servico:str, quantidade: int, 
                  unidade_medida:str, valor_unitario_estimado_centavos: int|None, valor_total_estimado_centavos:int|None) -> int:
    """Reutilizar ou inserir um registro de item, usando contratacao_id e numero_item.

    Parameters
    ----------
    cursor : sqlite3.Cursor
        Cursor da conexão SQLite; a transação é controlada pelo chamador.
    contratacao_id : int
        Identificador interno da contratação na tabela contratacao.
    numero_item : int
        Número do item dentro da contratação.
    descricao : str or None
        Descrição original do item.
    material_ou_servico : str or None
        Classificação do item: material (M) ou serviço (S).
    quantidade : int or float or None
        Quantidade estimada do item, sem conversão de unidade.
    unidade_medida : str or None
        Unidade de medida original do item.
    valor_unitario_estimado_centavos : int or None
        Preço unitário estimado em centavos, ou None quando ausente.
    valor_total_estimado_centavos : int or None
        Valor total estimado em centavos, ou None quando não informado.

    Returns
    -------
    int
        ID interno do registro existente ou recém-inserido.

    Raises
    ------
    sqlite3.Error
        Se houver erro SQL, de conexão ou violação de restrições.

    Notes
    -----
    Dados de registros existentes não são atualizados. Não confirma a transação.
    A consulta seguida de inserção não substitui as restrições UNIQUE do banco.
    """
    resultado = buscar_item_id(cursor, contratacao_id, numero_item)
    if resultado is None:
        return inserir_item(cursor, contratacao_id, numero_item, descricao, material_ou_servico, quantidade, unidade_medida,
                                       valor_unitario_estimado_centavos, valor_total_estimado_centavos)
    return resultado

def inserir_fornecedor(cursor, ni_fornecedor: str, razao_social: str | None, tipo_pessoa: str | None,
                        porte_id: int | None, porte_nome: str | None, natureza_juridica_id: str | None,
                          natureza_juridica_nome: str | None, codigo_pais: str | None)->int:
    """Inserir um registro de fornecedor e retornar seu ID interno.

    Parameters
    ----------
    cursor : sqlite3.Cursor
        Cursor da conexão SQLite; a transação é controlada pelo chamador.
    ni_fornecedor : str
        Identificação do fornecedor no PNCP, preservada como texto.
    razao_social : str or None
        Nome do órgão ou fornecedor conforme o registro de origem.
    tipo_pessoa : str or None
        Tipo de pessoa informado para o fornecedor, como PJ ou PF.
    porte_id : int or None
        Código do porte do fornecedor.
    porte_nome : str or None
        Descrição do porte do fornecedor.
    natureza_juridica_id : str or None
        Código da natureza jurídica do fornecedor.
    natureza_juridica_nome : str or None
        Descrição da natureza jurídica do fornecedor.
    codigo_pais : str or None
        Código do país do fornecedor conforme o PNCP.

    Returns
    -------
    int
        ID atribuído pelo SQLite ao registro inserido (lastrowid).

    Raises
    ------
    sqlite3.Error
        Se houver erro SQL, de conexão ou violação de restrições.

    Notes
    -----
    Não verifica duplicatas antes do INSERT e não confirma a transação.
    """
    cursor.execute(
            """INSERT INTO fornecedor (ni_fornecedor, razao_social, tipo_pessoa, porte_id, porte_nome,
              natureza_juridica_id, natureza_juridica_nome, codigo_pais)
            VALUES(?,?,?,?,?,?,?,?);""", (ni_fornecedor, razao_social, tipo_pessoa, porte_id, porte_nome, natureza_juridica_id,
                                           natureza_juridica_nome, codigo_pais))
    return cursor.lastrowid

def buscar_fornecedor_id(cursor, ni_fornecedor:str)->int|None:
    """Buscar o ID de fornecedor por ni_fornecedor.

    Parameters
    ----------
    cursor : sqlite3.Cursor
        Cursor da conexão SQLite; a transação é controlada pelo chamador.
    ni_fornecedor : str
        Identificação do fornecedor no PNCP, preservada como texto.

    Returns
    -------
    int or None
        ID do registro encontrado, ou None quando a busca não retorna linha.

    Raises
    ------
    sqlite3.Error
        Se houver erro SQL, de conexão ou violação de restrições.

    Notes
    -----
    Executa apenas uma consulta SELECT.
    """
    cursor.execute("SELECT id FROM fornecedor WHERE ni_fornecedor = ?", (ni_fornecedor,))
    resultado = cursor.fetchone()
    if resultado is None:
        return None
    return resultado[0]

def obter_ou_inserir_fornecedor(cursor, ni_fornecedor: str, razao_social: str | None, tipo_pessoa: str | None,
                        porte_id: int | None, porte_nome: str | None, natureza_juridica_id: str | None,
                          natureza_juridica_nome: str | None, codigo_pais: str | None)->int:
    """Reutilizar ou inserir um registro de fornecedor, usando ni_fornecedor.

    Parameters
    ----------
    cursor : sqlite3.Cursor
        Cursor da conexão SQLite; a transação é controlada pelo chamador.
    ni_fornecedor : str
        Identificação do fornecedor no PNCP, preservada como texto.
    razao_social : str or None
        Nome do órgão ou fornecedor conforme o registro de origem.
    tipo_pessoa : str or None
        Tipo de pessoa informado para o fornecedor, como PJ ou PF.
    porte_id : int or None
        Código do porte do fornecedor.
    porte_nome : str or None
        Descrição do porte do fornecedor.
    natureza_juridica_id : str or None
        Código da natureza jurídica do fornecedor.
    natureza_juridica_nome : str or None
        Descrição da natureza jurídica do fornecedor.
    codigo_pais : str or None
        Código do país do fornecedor conforme o PNCP.

    Returns
    -------
    int
        ID interno do registro existente ou recém-inserido.

    Raises
    ------
    sqlite3.Error
        Se houver erro SQL, de conexão ou violação de restrições.

    Notes
    -----
    Dados de registros existentes não são atualizados. Não confirma a transação.
    A consulta seguida de inserção não substitui as restrições UNIQUE do banco.
    """
    resultado = buscar_fornecedor_id(cursor, ni_fornecedor)
    if resultado is None:
        return inserir_fornecedor(cursor, ni_fornecedor, razao_social, tipo_pessoa, porte_id, porte_nome, natureza_juridica_id,
                                 natureza_juridica_nome, codigo_pais)
    return resultado

def inserir_resultado(cursor, item_id:int, fornecedor_id:int, sequencial_resultado:int, quantidade_homologada:float,
                      valor_unitario_homologado_centavos:int|None, valor_total_homologado_centavos:int|None, percentual_desconto:float,
                        data_resultado:str, situacao_resultado_id:int, situacao_resultado_nome:str) -> int:
    """Inserir um registro de resultado e retornar seu ID interno.

    Parameters
    ----------
    cursor : sqlite3.Cursor
        Cursor da conexão SQLite; a transação é controlada pelo chamador.
    item_id : int
        Identificador interno do item na tabela item.
    fornecedor_id : int
        Identificador interno do fornecedor na tabela fornecedor.
    sequencial_resultado : int
        Sequencial do resultado dentro do item.
    quantidade_homologada : float or None
        Quantidade homologada; gravada na coluna resultado.quantidade.
    valor_unitario_homologado_centavos : int or None
        Preço unitário homologado em centavos, ou None quando ausente.
    valor_total_homologado_centavos : int or None
        Valor total homologado em centavos, ou None quando não informado.
    percentual_desconto : float or None
        Percentual de desconto original, sem recalcular a economia.
    data_resultado : str or None
        Data do resultado no formato textual recebido do PNCP.
    situacao_resultado_id : int or None
        Código da situação do resultado.
    situacao_resultado_nome : str or None
        Descrição da situação do resultado.

    Returns
    -------
    int
        ID atribuído pelo SQLite ao registro inserido (lastrowid).

    Raises
    ------
    sqlite3.Error
        Se houver erro SQL, de conexão ou violação de restrições.

    Notes
    -----
    Não verifica duplicatas antes do INSERT e não confirma a transação.
    quantidade_homologada é gravada na coluna física quantidade.
    """
    cursor.execute(
            """INSERT INTO resultado (item_id, fornecedor_id, sequencial_resultado, quantidade,
            valor_unitario_homologado_centavos, valor_total_homologado_centavos, percentual_desconto, 
            data_resultado, situacao_resultado_id, situacao_resultado_nome)
            VALUES(?,?,?,?,?,?,?,?,?,?);""", (item_id, fornecedor_id, sequencial_resultado, quantidade_homologada,
                                               valor_unitario_homologado_centavos, valor_total_homologado_centavos,
                                                 percentual_desconto, data_resultado, situacao_resultado_id, situacao_resultado_nome))
    return cursor.lastrowid

def buscar_resultado_id(cursor, item_id:int, sequencial_resultado:int)->int|None:
    """Buscar o ID de resultado por item_id e sequencial_resultado.

    Parameters
    ----------
    cursor : sqlite3.Cursor
        Cursor da conexão SQLite; a transação é controlada pelo chamador.
    item_id : int
        Identificador interno do item na tabela item.
    sequencial_resultado : int
        Sequencial do resultado dentro do item.

    Returns
    -------
    int or None
        ID do registro encontrado, ou None quando a busca não retorna linha.

    Raises
    ------
    sqlite3.Error
        Se houver erro SQL, de conexão ou violação de restrições.

    Notes
    -----
    Executa apenas uma consulta SELECT.
    """
    cursor.execute("SELECT id FROM resultado WHERE item_id = ? AND sequencial_resultado = ?", (item_id, sequencial_resultado))
    resultado = cursor.fetchone()
    if resultado is None:
        return None
    return resultado[0]

def obter_ou_inserir_resultado(cursor, item_id:int, fornecedor_id:int, sequencial_resultado:int, quantidade_homologada:float,
                      valor_unitario_homologado_centavos:int|None, valor_total_homologado_centavos:int|None, percentual_desconto:float,
                        data_resultado:str, situacao_resultado_id:int, situacao_resultado_nome:str) -> int:
    """Reutilizar ou inserir um registro de resultado, usando item_id e sequencial_resultado.

    Parameters
    ----------
    cursor : sqlite3.Cursor
        Cursor da conexão SQLite; a transação é controlada pelo chamador.
    item_id : int
        Identificador interno do item na tabela item.
    fornecedor_id : int
        Identificador interno do fornecedor na tabela fornecedor.
    sequencial_resultado : int
        Sequencial do resultado dentro do item.
    quantidade_homologada : float or None
        Quantidade homologada; gravada na coluna resultado.quantidade.
    valor_unitario_homologado_centavos : int or None
        Preço unitário homologado em centavos, ou None quando ausente.
    valor_total_homologado_centavos : int or None
        Valor total homologado em centavos, ou None quando não informado.
    percentual_desconto : float or None
        Percentual de desconto original, sem recalcular a economia.
    data_resultado : str or None
        Data do resultado no formato textual recebido do PNCP.
    situacao_resultado_id : int or None
        Código da situação do resultado.
    situacao_resultado_nome : str or None
        Descrição da situação do resultado.

    Returns
    -------
    int
        ID interno do registro existente ou recém-inserido.

    Raises
    ------
    sqlite3.Error
        Se houver erro SQL, de conexão ou violação de restrições.

    Notes
    -----
    Dados de registros existentes não são atualizados. Não confirma a transação.
    A consulta seguida de inserção não substitui as restrições UNIQUE do banco.
    quantidade_homologada é gravada na coluna física quantidade.
    """
    resultado = buscar_resultado_id(cursor, item_id, sequencial_resultado)
    if resultado is None:
        return inserir_resultado(cursor, item_id, fornecedor_id, sequencial_resultado, quantidade_homologada,
                                 valor_unitario_homologado_centavos, valor_total_homologado_centavos,
                                   percentual_desconto, data_resultado, situacao_resultado_id, situacao_resultado_nome)
    return resultado

def buscar_progresso_coleta(cursor, uf:str, data_inicial:int, data_final:int, 
                            codigo_modalidade_contratacao: int)-> int:
    """Obter a próxima página a consultar para uma combinação de filtros.

    Parameters
    ----------
    cursor : sqlite3.Cursor
        Cursor da conexão SQLite; a transação é controlada pelo chamador.
    uf : str
        Sigla da unidade federativa usada no filtro da coleta.
    data_inicial : int
        Início do período da coleta, no formato AAAAMMDD.
    data_final : int
        Fim do período da coleta, no formato AAAAMMDD.
    codigo_modalidade_contratacao : int
        Código da modalidade usado no filtro da coleta.

    Returns
    -------
    int
        1 quando não existe progresso; caso contrário, ultima_pagina + 1.

    Raises
    ------
    sqlite3.Error
        Se a consulta ao progresso falhar.

    Notes
    -----
    O registro de progresso é identificado por UF, período e modalidade.
    """
    cursor.execute("""SELECT ultima_pagina FROM progresso WHERE uf = ? AND data_inicial = ? AND 
                   data_final = ? AND codigo_modalidade_contratacao = ?""", (uf, data_inicial, data_final,
                                                                             codigo_modalidade_contratacao))
    resultado = cursor.fetchone()
    if resultado is None:
        return 1
    return resultado[0] + 1

def atualizar_progresso_coleta(cursor, uf:str, data_inicial:int, data_final:int, 
                            codigo_modalidade_contratacao: int, ultima_pagina: int)->None:
    """Inserir ou atualizar a última página concluída para os filtros informados.

    Parameters
    ----------
    cursor : sqlite3.Cursor
        Cursor da conexão SQLite; a transação é controlada pelo chamador.
    uf : str
        Sigla da unidade federativa usada no filtro da coleta.
    data_inicial : int
        Início do período da coleta, no formato AAAAMMDD.
    data_final : int
        Fim do período da coleta, no formato AAAAMMDD.
    codigo_modalidade_contratacao : int
        Código da modalidade usado no filtro da coleta.
    ultima_pagina : int
        Última página considerada concluída pelo chamador.

    Returns
    -------
    None
        Atualiza o banco sem confirmar a transação.

    Raises
    ------
    sqlite3.Error
        Se a consulta, inserção ou atualização falhar.

    Notes
    -----
    O chamador decide se a página foi concluída e deve executar commit.
    """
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
