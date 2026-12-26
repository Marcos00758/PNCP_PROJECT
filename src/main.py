from src import pncp_api as pncp
from src import db
import requests as rqs
import sqlite3 as sql
import logging

MODO_TESTE = True
conn = sql.connect(r"C:\Users\cida3\OneDrive\Documentos\ProjetoGoverno\database\pncp.sqlite3")

conn.execute("PRAGMA foreign_keys = ON;")

LIMITE_CONTRATACOES = 3
LIMITE_PAGINA = 15

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[logging.FileHandler("coleta.log", encoding="utf-8"), logging.StreamHandler()])

try:
    cursor = conn.cursor()
    pagina_inicial = db.buscar_progresso_coleta(cursor, *pncp.tupla_params_publicacao)
    houve_falha = False
    for pagina in range(pagina_inicial, LIMITE_PAGINA + 1):

        try:
            dados_pagina = pncp.buscar_pagina_contratacao(pagina)
        except rqs.RequestException:
            logging.exception("Falha ao bucar a pagina %s pela API", pagina)
            raise

        logging.info("Iniciando processamento da página %s", pagina)
        for contratacao in dados_pagina["data"][:LIMITE_CONTRATACOES]:

            identificador = contratacao["numeroControlePNCP"]

            try:
                contratacao_id = pncp.coletar_contratacao_completa(cursor, contratacao)

                conn.commit()
                logging.info("Contratação %s salva com ID %s", identificador, contratacao_id)

            except rqs.RequestException:
                conn.rollback()
                logging.exception("Falha ao realizar a conexão com a API.")
                raise

            except Exception as erro:
                conn.rollback()
                logging.exception("Falha ao processar contratação %s: %s", identificador, erro)
                houve_falha = True
                continue
        if not houve_falha and not MODO_TESTE:
            db.atualizar_progresso_coleta(cursor, *pncp.tupla_params_publicacao, pagina)
            conn.commit()
            logging.info("Progresso da pagina %s salvo.", pagina)
finally:
    conn.close()
    logging.info("Execução da coleta encerrada.")
