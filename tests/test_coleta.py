from pathlib import Path
import sqlite3 as sql

from src import pncp_api


contratacao_teste = {
    "orgaoEntidade": {
        "cnpj": "48198725000162",
        "razaoSocial": "CAMARA MUNICIPAL DE MOGI GUACU",
        "poderId": "L",
        "esferaId": "M",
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
    "dataPublicacaoPncp": "2025-05-02T07:16:01",
}

# Teste de integração: consulta a API real e salva apenas em memória.
conn = sql.connect(":memory:")

try:
    esquema = Path(__file__).resolve().parents[1] / "database" / "schema.sql"
    conn.executescript(esquema.read_text(encoding="utf-8"))
    conn.execute("PRAGMA foreign_keys = ON")
    cursor = conn.cursor()

    contratacao_id = pncp_api.coletar_contratacao_completa(cursor, contratacao_teste)

    assert isinstance(contratacao_id, int) and contratacao_id > 0
    cursor.execute(
        """SELECT orgao.cnpj, contratacao.ano, contratacao.sequencial
        FROM contratacao JOIN orgao ON orgao.id = contratacao.orgao_id
        WHERE contratacao.id = ?""",
        (contratacao_id,),
    )
    assert cursor.fetchone() == ("48198725000162", 2025, 52)

    cursor.execute("SELECT id, numero_item FROM item WHERE contratacao_id = ?", (contratacao_id,))
    itens = cursor.fetchall()
    assert itens, "A contratação deve conter itens salvos."
    assert len({numero_item for _, numero_item in itens}) == len(itens)

    # Esta contratação possui resultados publicados para o item 1.
    cursor.execute(
        """SELECT resultado.id, fornecedor.ni_fornecedor
        FROM resultado
        JOIN item ON item.id = resultado.item_id
        JOIN fornecedor ON fornecedor.id = resultado.fornecedor_id
        WHERE item.contratacao_id = ? AND item.numero_item = 1""",
        (contratacao_id,),
    )
    resultados = cursor.fetchall()
    assert resultados, "O item 1 deve ter resultado e fornecedor salvos."
    assert all(ni_fornecedor for _, ni_fornecedor in resultados)
    assert conn.execute("PRAGMA foreign_key_check").fetchall() == []

    conn.commit()
    print("Coleta validada. Contratação:", contratacao_id)
    print("Itens salvos:", len(itens))
    print("Resultados do item 1:", len(resultados))
except Exception:
    conn.rollback()
    raise
finally:
    conn.close()
