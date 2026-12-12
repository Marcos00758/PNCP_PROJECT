def converter_valor_centavos(valor: int|float|None)->int|None:
    if isinstance(valor, (int, float)):
        return int(round(valor*100))
    return None

def extrair_orgao(contratacao: dict) -> dict:
    """
    Extract and normalize organization data
    from a PNCP procurement record.
    """
    try:
        if contratacao["orgaoEntidade"] is None:
            raise KeyError("orgaoEntidade")
        cnpj = contratacao["orgaoEntidade"]["cnpj"]
        if cnpj is None:
            raise KeyError("cnpj")
        razao_social = contratacao["orgaoEntidade"].get("razaoSocial")
        poder_id = contratacao["orgaoEntidade"].get("poderId")
        esfera_id = contratacao["orgaoEntidade"].get("esferaId")
    except KeyError as erro:
        raise ValueError(
            f"Campo obrigatório do órgão ausente: {erro}") from erro

    return {"cnpj": cnpj, "razao_social": razao_social, "poder_id": poder_id, "esfera_id": esfera_id}


def extrair_contratacao(contratacao: dict) -> dict:
    """Extract and normalize procurement data from PNCP."""
    try:
        ano = contratacao["anoCompra"]
        if ano is None:
            raise KeyError("anoCompra")
        sequencial = contratacao["sequencialCompra"]
        if sequencial is None:
            raise KeyError("sequencialCompra")
        numero_controle_pncp = contratacao.get("numeroControlePNCP")
        numero_compra = contratacao.get("numeroCompra")
        processo = contratacao.get("processo")
        objeto_compra = contratacao.get("objetoCompra")
        valor_total_estimado = contratacao.get("valorTotalEstimado")
        valor_total_homologado = contratacao.get("valorTotalHomologado")
        modalidade_id = contratacao.get("modalidadeId")
        modalidade_nome = contratacao.get("modalidadeNome")
        data_publicacao = contratacao.get("dataPublicacaoPncp")
    except KeyError as erro:
        raise ValueError(
            f"Campo obrigatório da contratação ausente: {erro}") from erro

    return {
        "ano": ano,
        "sequencial": sequencial,
        "numero_controle_pncp": numero_controle_pncp,
        "numero_compra": numero_compra,
        "processo": processo,
        "objeto_compra": objeto_compra,
        "valor_total_estimado_centavos": converter_valor_centavos(valor_total_estimado),
        "valor_total_homologado_centavos": converter_valor_centavos(valor_total_homologado),
        "modalidade_id": modalidade_id,
        "modalidade_nome": modalidade_nome,
        "data_publicacao": data_publicacao,
    }


def extrair_item(item: dict) -> dict:
    """Extract and normalize procurement item data from PNCP."""
    try:
        numero_item = item["numeroItem"]
        if numero_item is None:
            raise KeyError("numeroItem")
        descricao = item.get("descricao")
        material_ou_servico = item.get("materialOuServico")
        quantidade = item.get("quantidade")
        unidade_medida = item.get("unidadeMedida")
        valor_unitario_estimado = item.get("valorUnitarioEstimado")
        valor_total_estimado = item.get("valorTotal")
    except KeyError as erro:
        raise ValueError(
            f"Campo obrigatório do item ausente: {erro}") from erro

    return {
        "numero_item": numero_item,
        "descricao": descricao,
        "material_ou_servico": material_ou_servico,
        "quantidade": quantidade,
        "unidade_medida": unidade_medida,
        "valor_unitario_estimado_centavos": converter_valor_centavos(valor_unitario_estimado),
        "valor_total_estimado_centavos": converter_valor_centavos(valor_total_estimado),
    }


def extrair_resultado(resultado: dict) -> dict:
    """Extract and normalize procurement item result data from PNCP."""
    try:
        sequencial_resultado = resultado["sequencialResultado"]
        if sequencial_resultado is None:
            raise KeyError("sequencialResultado")
        quantidade_homologada = resultado.get("quantidadeHomologada")
        valor_unitario_homologado = resultado.get("valorUnitarioHomologado")
        valor_total_homologado = resultado.get("valorTotalHomologado")
        percentual_desconto = resultado.get("percentualDesconto")
        data_resultado = resultado.get("dataResultado")
        situacao_resultado_id = resultado.get("situacaoCompraItemResultadoId")
        situacao_resultado_nome = resultado.get("situacaoCompraItemResultadoNome")
    except KeyError as erro:
        raise ValueError(
            f"Campo obrigatório do resultado ausente: {erro}") from erro

    return {
        "sequencial_resultado": sequencial_resultado,
        "quantidade_homologada": quantidade_homologada,
        "valor_unitario_homologado_centavos": converter_valor_centavos(valor_unitario_homologado),
        "valor_total_homologado_centavos": converter_valor_centavos(valor_total_homologado),
        "percentual_desconto": percentual_desconto,
        "data_resultado": data_resultado,
        "situacao_resultado_id": situacao_resultado_id,
        "situacao_resultado_nome": situacao_resultado_nome,
    }


def extrair_fornecedor(resultado: dict) -> dict:
    """Extract and normalize supplier data from a PNCP item result."""
    try:
        ni_fornecedor = resultado["niFornecedor"]
        if ni_fornecedor is None:
            raise KeyError("niFornecedor")
        razao_social = resultado.get("nomeRazaoSocialFornecedor")
        tipo_pessoa = resultado.get("tipoPessoa")
        porte_id = resultado.get("porteFornecedorId")
        porte_nome = resultado.get("porteFornecedorNome")
        natureza_juridica_id = resultado.get("naturezaJuridicaId")
        natureza_juridica_nome = resultado.get("naturezaJuridicaNome")
        codigo_pais = resultado.get("codigoPais")
    except KeyError as erro:
        raise ValueError(
            f"Campo obrigatório do fornecedor ausente: {erro}") from erro

    return {
        "ni_fornecedor": ni_fornecedor,
        "razao_social": razao_social,
        "tipo_pessoa": tipo_pessoa,
        "porte_id": porte_id,
        "porte_nome": porte_nome,
        "natureza_juridica_id": natureza_juridica_id,
        "natureza_juridica_nome": natureza_juridica_nome,
        "codigo_pais": codigo_pais,
    }
