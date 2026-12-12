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
        "valor_total_estimado_centavos": (
            int(round(valor_total_estimado * 100)) if valor_total_estimado is not None else None
        ),
        "valor_total_homologado_centavos": (
            int(round(valor_total_homologado * 100)) if valor_total_homologado is not None else None
        ),
        "modalidade_id": modalidade_id,
        "modalidade_nome": modalidade_nome,
        "data_publicacao": data_publicacao,
    }
