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
        cnpj = contratacao["orgaoEntidade"]["cnpj"]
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
        sequencial = contratacao["sequencialCompra"]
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
