contratacao_teste = {
    "orgaoEntidade": {
        "cnpj": "48198725000162",
        "razaoSocial": "CAMARA MUNICIPAL DE MOGI GUACU",
        "poderId": "L",
        "esferaId": "M"
    },
    "anoCompra": 2025,
    "sequencialCompra": 52,
    "numeroControlePNCP": "48198725000162-1-000052/2025",
    "numeroCompra": "90001",
    "processo": "12/2025",
    "objetoCompra": "Aquisição de microcomputadores.",
    "valorTotalEstimado": 293237.06,
    "valorTotalHomologado": 288069.00,
    "modalidadeId": 6,
    "modalidadeNome": "Pregão - Eletrônico",
    "dataPublicacaoPncp": "2025-05-02T07:16:01"
}

from src import pipeline
import sqlite3

conn = sqlite3.connect(
    r"C:\Users\cida3\OneDrive\Documentos\ProjetoGoverno\database\pncp.sqlite3"
)

conn.execute("PRAGMA foreign_keys = ON")

try:
    cursor = conn.cursor()

    contratacao_id = pipeline.salvar_contratacao(
        cursor,
        contratacao_teste
    )

    conn.commit()
    print("Contratação salva:", contratacao_id)

except Exception:
    conn.rollback()
    raise

finally:
    conn.close()