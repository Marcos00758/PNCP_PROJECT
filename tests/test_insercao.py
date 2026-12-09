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

    conn.commit()
    print(f"orgao id: {orgao_id}")
    print(f"contratacao id: {contratacao_id}")
except Exception as erro:
    conn.rollback()
    raise erro
finally:
    conn.close()
