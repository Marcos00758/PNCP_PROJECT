"""Executa a coleta paginada e registra seu progresso no SQLite.

Executar da raiz do projeto com python -m src.main. Este módulo possui
efeitos imediatos também ao ser importado: abre o banco configurado,
configura logs e inicia consultas e gravações. O banco deve ter as tabelas
necessárias e o diretório logs deve existir.

Cada contratação bem-sucedida é confirmada separadamente. Falhas HTTP
interrompem a execução; outras falhas de processamento são registradas
e a coleta continua. O progresso só é salvo enquanto não houver falha de
processamento e MODO_TESTE for False. MODO_TESTE não impede gravações de
contratações; LIMITE_CONTRATACOES limita registros por página, não o total.
A conexão é encerrada no bloco finally.
"""

from src import pncp_api as pncp
from src import db
import requests as rqs
import sqlite3 as sql
import logging

MODO_TESTE = False
conn = sql.connect(r"C:\Users\cida3\OneDrive\Documentos\ProjetoGoverno\database\pncp.sqlite3")

conn.execute("PRAGMA foreign_keys = ON;")

LIMITE_CONTRATACOES = None
limite_pagina = 1

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[logging.FileHandler("logs/coleta.log", mode="a", encoding="utf-8"), logging.StreamHandler()])

try:
    cursor = conn.cursor()
    pagina_inicial = db.buscar_progresso_coleta(cursor, *pncp.tupla_params_publicacao)
    pagina = pagina_inicial
    houve_falha = False
    while True:
        try:
            dados_pagina = pncp.buscar_pagina_contratacao(pagina)
            limite_pagina = dados_pagina["totalPaginas"]
        except rqs.RequestException:
            logging.exception("Falha ao bucar a pagina %s pela API", pagina)
            raise

        logging.info("Iniciando processamento da página %s", pagina)
        for contratacao in dados_pagina["data"][:LIMITE_CONTRATACOES]:

            identificador = contratacao["numeroControlePNCP"]

            try:
                contratacao_id = pncp.coletar_contratacao_completa(cursor, contratacao)

                # Cada contratação é confirmada separadamente para preservar o trabalho já concluído.
                conn.commit()
                logging.info("Contratação %s salva com ID %s", identificador, contratacao_id)

            except rqs.RequestException:
                conn.rollback()
                logging.exception("Falha ao realizar a conexão com a API.")
                raise

            except Exception as erro:
                conn.rollback()
                logging.exception("Falha ao processar contratação %s: %s", identificador, erro)
                # A flag persiste nas páginas seguintes, impedindo avanço do progresso após uma falha.
                houve_falha = True
                continue
        if not houve_falha and not MODO_TESTE:
            db.atualizar_progresso_coleta(cursor, *pncp.tupla_params_publicacao, pagina)
            conn.commit()
            logging.info("Progresso da pagina %s salvo.", pagina)
        if pagina >= limite_pagina:
            break
        pagina += 1
finally:
    conn.close()
    logging.info("Execução da coleta encerrada.")
