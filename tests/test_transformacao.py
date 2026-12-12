from src import transformacao

orgao_json = {
    "orgaoEntidade": {
        "cnpj": "48198725000162",
        "razaoSocial": "CAMARA MUNICIPAL DE MOGI GUACU",
        "poderId": "L",
        "esferaId": "M"
    }
}

dados = transformacao.extrair_orgao(orgao_json)

assert dados["cnpj"] == "48198725000162"
assert dados["poder_id"] == "L"