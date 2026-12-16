import pncp_api as pncp
import requests as rqs
import sqlite3 as sql

conn = sql.connect(r"C:\Users\cida3\OneDrive\Documentos\ProjetoGoverno\database\pncp.sqlite3")
cursor = conn.cursor()

cursor.execute("PRAGMA foreign_keys = ON;")

LIMITE_CONTRATACOES = 3

LIMITE_PAGINA = 15

for pagina in range(1, LIMITE_PAGINA+1):
    dados_pagina = pncp.buscar_pagina_contratacao(pagina)
    for contratacao in dados_pagina["data"][:LIMITE_CONTRATACOES]:
        try:
            contratacao_id = pncp.coletar_contratacao_completa(cursor, contratacao)
            conn.commit()
        except rqs.RequestException:
            conn.rollback()
            raise
        except Exception as erro:
            conn.rollback()
            print(f"Erro ao processar contratação: {erro}")
            continue
conn.close()
        

