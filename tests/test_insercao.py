from src import pncp_api
from src import db
import sqlite3 as sql

conn = sql.connect(r"C:\Users\cida3\OneDrive\Documentos\ProjetoGoverno\database\pncp.sqlite3")
cursor = conn.cursor()

cursor.execute("PRAGMA foreign_keys = ON;")
try:
    orgao_id = db.obter_ou_inserir_orgao(cursor, "48198725000162", "CAMARA MUNICIPAL DE MOGI GUACU", "L", "M")

    contratacao_id = db.obter_ou_inserir_contratacao(cursor, orgao_id, 2025, 52,
                                                      "48198725000162-1-000052/2025", "90001", "12/2025",
                                                        "Aquisição de microcomputadores para a Câmara Municipal de Mogi Guaçu.",
                                                         29323706, 28806900, 6, "Pregão - Eletrônico", "2025-05-02T07:16:01")

    # Item 1 e seu resultado na contratação 52/2025, consultados no PNCP em 09/12/2026.
    # Valores monetários em centavos, seguindo o padrão da contratação acima.
    item_id = db.obter_ou_inserir_item(cursor, contratacao_id, 1, "Microcomputador", "M", 10,
                                      "Unidade  ", 740067, 7400670)

    fornecedor_id = db.obter_ou_inserir_fornecedor(cursor, "05778325000547", "E.R. SOLUCOES INFORMATICA LTDA",
                                                  "PJ", 3, "Demais", "2062", "Sociedade Empresária Limitada", "BRA")

    resultado_id = db.obter_ou_inserir_resultado(cursor, item_id, fornecedor_id, 1, 10.0,
                                                740000, 7400000, 0.0, "2025-06-18", 1, "Informado")

    conn.commit()
    print(f"orgao id: {orgao_id}")
    print(f"contratacao id: {contratacao_id}")
    print(f"item id: {item_id}")
    print(f"fornecedor id: {fornecedor_id}")
    print(f"resultado id: {resultado_id}")
except Exception as erro:
    conn.rollback()
    raise erro
finally:
    conn.close()
