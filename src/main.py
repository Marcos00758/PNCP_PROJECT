import pncp_api as pncp
import sqlite3 as sql

conn = sql.connect(r"C:\Users\cida3\OneDrive\Documentos\ProjetoGoverno\database\pncp.sqlite3")
cursor = conn.cursor()

cursor.execute("PRAGMA foreign_keys = ON;")
cursor.execute("PRAGMA foreign_keys;")

resultado = cursor.fetchone()
print(resultado)

dados_publicacao = pncp.buscar_pagina_contratacao(pncp.pagina)
total_paginas = dados_publicacao["totalPaginas"]

for pagina in range(1, total_paginas + 1):
    if pagina != 1:
        dados_publicacao = pncp.buscar_pagina_contratacao(pagina)
    
    for indice, contratacao in enumerate(dados_publicacao["data"], start=1):
        cnpj = contratacao["orgaoEntidade"]["cnpj"]
        ano_compra = contratacao["anoCompra"]
        sequencial = contratacao["sequencialCompra"]
        razao_social = contratacao["orgaoEntidade"]["razaoSocial"]
        municipio_nome = contratacao["unidadeOrgao"]["municipioNome"]
        objeto_compra = contratacao["objetoCompra"]
        valor_total_estimado = contratacao['valorTotalEstimado']
        valor_total_homologado = contratacao["valorTotalHomologado"]

        dict_de_dados = {
        "cnpj": cnpj,
        "ano_compra": ano_compra,
        "sequencial": sequencial,
        "razao_social": razao_social,
        "municipio": municipio_nome,
        "objeto_compra": objeto_compra,
        "valor_total_estimado": valor_total_estimado,
        "valor_total_homologado": valor_total_homologado
    }
        print(pagina,".", indice, ": ")
        for chave, item in dict_de_dados.items():
            if item is None:
                print(f"{chave} esta vazio na contratação {indice} da pagina {pagina}")
            else:
                print(item)
        # dados_itens = pncp.buscar_itens_contratacao(cnpj, ano_compra, sequencial)
        # print(f"Itens referentes a contratação número {indice}, da pagina {pagina}")
        # print(dados_itens)

