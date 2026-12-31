"""Verifica cabeçalhos de arquivos CSV oficiais por HTTP Range, com teto local."""

import struct
import zlib
from datetime import datetime, timezone

from coletar import BASE, Coleta, salvar_json


REPO = "https://repositorio.dados.gov.br/seges/comprasgov/"
ARQUIVOS = (
    "pncp/2025/05/compra_2025_05.csv.zip",
    "pncp/2025/05/compra_item_2025_05.csv.zip",
    "pncp/2025/05/item_resultado_2025_05.csv.zip",
    "propostas/2025/05/propostas-2025-05.csv.zip",
)


def cabecalho_zip(body):
    if len(body) < 30 or not body.startswith(b"PK\x03\x04"):
        return None
    metodo = struct.unpack_from("<H", body, 8)[0]
    nome, extra = struct.unpack_from("<HH", body, 26)
    payload = body[30+nome+extra:]
    if metodo == 8:
        payload = zlib.decompressobj(-15).decompress(payload, 65536)
    elif metodo != 0:
        return None
    return payload.split(b"\n",1)[0].decode("utf-8-sig").strip().split(";") if b"\n" in payload else None


def main():
    pasta = BASE / "brutos" / (datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S_%fZ_")+"csv")
    cliente = Coleta(pasta, "repositorio")
    sondas = []
    try:
        for arquivo in ARQUIVOS:
            _, meta = cliente.get(REPO + arquivo, {}, "csv_repositorio", headers={"Range":"bytes=0-65535"}, teto_bytes=65536)
            row = {k:v for k,v in meta.items() if k in {"url", "http", "content_range", "content_length", "segundos", "erro", "bytes_corpo", "sha256"}}
            if meta.get("arquivo") and meta["http"] in (200,206):
                try:
                    row["colunas"] = cabecalho_zip((cliente.pasta / meta["arquivo"]).read_bytes())
                except (UnicodeError, zlib.error):
                    row["colunas"] = None
            sondas.append(row)
    finally:
        cliente.session.close()
    out = BASE / "resultados"
    out.mkdir(exist_ok=True)
    salvar_json(out / "repositorio_csv.json", sondas)
    print(sondas)


if __name__ == "__main__":
    main()
