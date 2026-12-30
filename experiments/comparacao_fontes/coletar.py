"""Coleta evidências da auditoria, sem escrever no SQLite do projeto."""

import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import datetime, timezone
from decimal import Decimal
from email.utils import parsedate_to_datetime
from hashlib import sha256
import json
from pathlib import Path
import random
import re
import sqlite3
import time

import requests


BASE = Path(__file__).resolve().parent
RAIZ = BASE.parents[1]
CFG = json.loads((BASE / "config.json").read_text(encoding="utf-8"))
PNCP = "https://pncp.gov.br/api"
COMPRAS = "https://dadosabertos.compras.gov.br"
MOD = "/modulo-contratacoes/"
ROTAS = {
    "contratacao": "1_consultarContratacoes_PNCP_14133",
    "item": "2_consultarItensContratacoes_PNCP_14133",
    "resultado": "3_consultarResultadoItensContratacoes_PNCP_14133",
}


def decodificar(body):
    return json.loads(body, parse_float=Decimal)


def salvar_json(path, dados):
    path.write_text(json.dumps(dados, ensure_ascii=False, indent=2, default=str) + "\n", encoding="utf-8")


def registros(dados):
    if isinstance(dados, dict):
        dados = dados.get("resultado", dados.get("data"))
    return dados if isinstance(dados, list) and all(isinstance(r, dict) for r in dados) else None


class Coleta:
    def __init__(self, pasta, fonte):
        self.pasta = pasta / fonte
        self.pasta.mkdir(parents=True)
        self.fonte = fonte
        self.session = requests.Session()
        self.session.headers["User-Agent"] = "PNCP_PROJECT/1.0 (auditoria academica de dados publicos)"
        self.contagem = 0
        self.log = []
        self.liberado_em = 0.0

    def get(self, url, params, etapa, chave="", headers=None, teto_bytes=None):
        teto_bytes = teto_bytes or CFG["teto_bytes_resposta"]
        for tentativa in range(1, CFG["tentativas"] + 1):
            if self.contagem >= CFG["teto_consultas_por_fonte"]:
                return None, None
            espera = max(CFG["intervalo_segundos"], self.liberado_em - time.monotonic())
            if espera > CFG["espera_maxima_retry"]:
                return None, None
            time.sleep(espera)
            self.contagem += 1
            meta = {"n": self.contagem, "fonte": self.fonte, "etapa": etapa, "chave": chave,
                    "url": url, "params": params, "tentativa": tentativa, "headers_pedido": headers,
                    "utc": datetime.now(timezone.utc).isoformat(), "http": None, "erro": None}
            inicio = time.perf_counter()
            dados = None
            retry = False
            try:
                with self.session.get(url, params=params, headers=headers, stream=True,
                                      timeout=(CFG["timeout_conexao"], CFG["timeout_leitura"])) as r:
                    meta.update(http=r.status_code, tipo=r.headers.get("Content-Type"),
                                retry_after=r.headers.get("Retry-After"),
                                content_length=r.headers.get("Content-Length"),
                                content_range=r.headers.get("Content-Range"))
                    retry = r.status_code in (429, 500, 502, 503, 504)
                    body = bytearray()
                    for parte in r.iter_content(16384):
                        body.extend(parte)
                        if len(body) > teto_bytes:
                            meta["erro"] = "limite_de_bytes"
                            break
                    meta["bytes_corpo"] = len(body)
                    if meta["erro"] is None:
                        nome = f"{self.contagem:04d}.body"
                        (self.pasta / nome).write_bytes(body)
                        meta.update(arquivo=nome, sha256=sha256(body).hexdigest())
                        if r.status_code == 200 and etapa != "csv":
                            try:
                                dados = decodificar(body)
                            except (ValueError, UnicodeError):
                                meta["erro"] = "json_invalido"
            except requests.RequestException as erro:
                meta["erro"] = type(erro).__name__
                if isinstance(erro, requests.Timeout) or "timed out" in str(erro).lower():
                    meta["timeout"] = True
                retry = isinstance(erro, (requests.Timeout, requests.ConnectionError))
            meta["segundos"] = round(time.perf_counter() - inicio, 6)
            self.log.append(meta)
            with (self.pasta / "requisicoes.jsonl").open("a", encoding="utf-8") as f:
                f.write(json.dumps(meta, ensure_ascii=False) + "\n")
            if retry:
                header = meta.get("retry_after")
                atraso = 2 ** tentativa
                if header:
                    try:
                        segundos = int(header) if header.isdigit() else (
                            parsedate_to_datetime(header) - datetime.now(timezone.utc)).total_seconds()
                        atraso = max(atraso, segundos)
                    except (ValueError, TypeError, OverflowError):
                        pass
                self.liberado_em = time.monotonic() + atraso
            if not retry or tentativa == CFG["tentativas"]:
                return dados, meta
        return None, None


def amostrar():
    caminho = (RAIZ / "database/pncp.sqlite3").resolve()
    sql = """
        SELECT c.id, c.numero_controle_pncp AS controle, o.cnpj, o.esfera_id AS esfera,
               c.ano, c.sequencial, COUNT(DISTINCT i.id) AS itens,
               COUNT(DISTINCT r.id) AS resultados,
               MAX(CASE WHEN i.material_ou_servico = 'M' THEN 1 ELSE 0 END) AS material,
               MAX(CASE WHEN i.material_ou_servico = 'S' THEN 1 ELSE 0 END) AS servico
        FROM contratacao c JOIN orgao o ON o.id = c.orgao_id
        LEFT JOIN item i ON i.contratacao_id = c.id LEFT JOIN resultado r ON r.item_id = i.id
        GROUP BY c.id ORDER BY c.numero_controle_pncp, c.id
    """
    with closing(sqlite3.connect(caminho.as_uri() + "?mode=ro", uri=True)) as conn:
        conn.row_factory = sqlite3.Row
        universo = [dict(r) for r in conn.execute(sql)]
    estratos = defaultdict(list)
    rng = random.Random(CFG["semente"])
    for r in universo:
        if r["controle"] == CFG["alvo"] or not re.fullmatch(r"\d{14}-1-\d{6}/\d{4}", r["controle"] or ""):
            continue
        tamanho = "0-5" if r["itens"] <= 5 else "6-20" if r["itens"] <= 20 else "21+"
        tipo = "MS" if r["material"] and r["servico"] else "S" if r["servico"] else "M" if r["material"] else "?"
        estratos[(r["esfera"] or "?", tamanho, tipo, bool(r["resultados"]))].append(r)
    grupos = sorted(estratos)
    rng.shuffle(grupos)
    for grupo in grupos:
        rng.shuffle(estratos[grupo])
    amostra = []
    while grupos and len(amostra) < CFG["amostra"]:
        for grupo in grupos[:]:
            amostra.append(estratos[grupo].pop())
            if not estratos[grupo]:
                grupos.remove(grupo)
            if len(amostra) == CFG["amostra"]:
                break
    return universo, amostra


def pncp_compra(cliente, chave, grupo):
    cnpj, _, sufixo = chave.split("-", 2)
    seq, ano = sufixo.split("/")
    rota = f"/v1/orgaos/{cnpj}/compras/{ano}/{int(seq)}"
    cliente.get(PNCP + "/consulta" + rota, {}, f"{grupo}/contratacao", chave)
    itens = []
    for pagina in range(1, CFG["teto_paginas_itens_pncp"] + 1):
        dados, _ = cliente.get(PNCP + "/pncp" + rota + "/itens", {"pagina": pagina, "tamanhoPagina": 50},
                              f"{grupo}/item", chave)
        lote = registros(dados)
        if lote is None:
            break
        itens.extend(lote)
        if len(lote) < 50:
            break
    ativos = [r for r in itens if r.get("temResultado") is not False and type(r.get("numeroItem")) is int]
    teto = CFG["teto_resultados_por_compra_pncp"]
    for item in ativos[:teto]:
        numero = item["numeroItem"]
        cliente.get(PNCP + "/pncp" + rota + f"/itens/{numero}/resultados", {}, f"{grupo}/resultado", chave)
    return itens


def compras_compra(cliente, chave, grupo):
    coletado = {}
    for entidade, rota in ROTAS.items():
        detalhe = rota.replace("_", ".1_", 1) + "_Id"
        dados, _ = cliente.get(COMPRAS + MOD + detalhe, {"tipo": "numeroControlePNCPCompra", "codigo": chave},
                              f"{grupo}/{entidade}", chave)
        coletado[entidade] = registros(dados) or []
    return coletado


def publicacoes(cliente, fonte):
    if fonte == "pncp":
        url = PNCP + "/consulta/v1/contratacoes/publicacao"
        params = {"dataInicial": CFG["inicio"].replace("-", ""), "dataFinal": CFG["fim"].replace("-", ""),
                  "codigoModalidadeContratacao": CFG["modalidade"], "uf": CFG["uf"], "tamanhoPagina": 50}
        teto = 25
    else:
        url = COMPRAS + MOD + ROTAS["contratacao"]
        params = {"dataPublicacaoPncpInicial": CFG["inicio"], "dataPublicacaoPncpFinal": CFG["fim"],
                  "codigoModalidade": CFG["modalidade"], "unidadeOrgaoUfSigla": CFG["uf"], "tamanhoPagina": 500}
        teto = CFG["teto_paginas_lote"]
    for pagina in range(1, teto + 1):
        dados, _ = cliente.get(url, dict(params, pagina=pagina), "recorte/contratacao")
        if not isinstance(dados, dict) or pagina >= (dados.get("totalPaginas") or 1):
            break


def consultas_complementares(cliente, dados):
    chave = CFG["alvo"]
    cnpj = chave.split("-")[0]
    itens = dados["item"]
    resultados = dados["resultado"]
    for entidade, linhas, campo, inicio, fim in (
        ("item", itens, "dataInclusaoPncp", "dataInclusaoPncpInicial", "dataInclusaoPncpFinal"),
        ("resultado", resultados, "dataResultadoPncp", "dataResultadoPncpInicial", "dataResultadoPncpFinal"),
    ):
        datas = sorted({r[campo][:10] for r in linhas if r.get(campo)})
        # Sem dados pelo ID, consulta as datas já conhecidas do exemplo do projeto.
        datas = datas or (["2025-05-02"] if entidade == "item" else ["2025-06-18"])
        for pagina in range(1, CFG["teto_paginas_lote"] + 1):
            payload, _ = cliente.get(COMPRAS + MOD + ROTAS[entidade], {
                "orgaoEntidadeCnpj": cnpj, inicio: datas[0], fim: datas[-1], "pagina": pagina,
                "tamanhoPagina": 100}, f"lote/{entidade}", chave)
            if not isinstance(payload, dict) or pagina >= (payload.get("totalPaginas") or 1):
                break
    codigo = next((r["codItemCatalogo"] for r in itens if r.get("materialOuServico") == "M" and r.get("codItemCatalogo")), None)
    # Caso municipal sem registros na fonte: código público usado como sonda, validado pela resposta.
    codigo = codigo or 150515
    cliente.get(COMPRAS + "/modulo-material/4_consultarItemMaterial", {"codigoItem": codigo}, "complementar/catmat")
    cliente.get(COMPRAS + "/modulo-material/7_consultarMaterialCaracteristicas", {"codigoItem": codigo}, "complementar/caracteristicas")
    cliente.get(COMPRAS + "/modulo-servico/6_consultarItemServico", {"tamanhoPagina": 2}, "complementar/catser")
    cliente.get(COMPRAS + "/modulo-pesquisa-preco/1_consultarMaterial", {"tipo": "codigoItemCatalogo", "codigo": codigo, "tamanhoPagina": 5}, "complementar/precos")
    cliente.get(COMPRAS + "/modulo-pesquisa-preco/1.1_consultarMaterial_CSV", {"tipo": "codigoItemCatalogo", "codigo": codigo, "tamanhoPagina": 5}, "csv")
    fornecedor = next((r["niFornecedor"] for r in resultados if r.get("tipoPessoa") == "PJ" and re.fullmatch(r"\d{14}", r.get("niFornecedor") or "")), "05778325000547")
    cliente.get(COMPRAS + "/modulo-fornecedor/1_consultarFornecedor", {"cnpj": fornecedor, "ativo": "true", "tamanhoPagina": 2}, "complementar/fornecedor")
    compra_interna = next((r.get("idCompra") for r in dados["contratacao"] if r.get("idCompra")), None)
    if compra_interna:
        for rota in ("1.1_consultarContratos_Id", "2.1_consultarContratosItem_Id"):
            cliente.get(COMPRAS + "/modulo-contratos/" + rota, {"tipo": "idCompra", "codigo": compra_interna}, "complementar/contratos")
    cliente.get(COMPRAS + "/modulo-ocds/1_releases", {"buyerID": "BR-" + cnpj, "releaseStartDate": CFG["inicio"],
                "releaseEndDate": CFG["fim"], "offSet": 2}, "complementar/ocds")


def executar_fonte(pasta, fonte, chaves, fase):
    cliente = Coleta(pasta, fonte)
    inicio = time.perf_counter()
    try:
        if fase == "piloto":
            publicacoes(cliente, fonte)
            for rodada in ("conhecida1", "conhecida2"):
                if fonte == "pncp":
                    pncp_compra(cliente, CFG["alvo"], rodada)
                else:
                    dados = compras_compra(cliente, CFG["alvo"], rodada)
            if fonte == "compras":
                consultas_complementares(cliente, dados)
        else:
            coletar = pncp_compra if fonte == "pncp" else compras_compra
            for indice, chave in enumerate(chaves, 1):
                coletar(cliente, chave, "amostra")
                if indice % 5 == 0:
                    print(f"{fonte}: {indice}/{len(chaves)} compras, {cliente.contagem} requisições", flush=True)
                if cliente.contagem >= CFG["teto_consultas_por_fonte"]:
                    break
    finally:
        cliente.session.close()
        salvar_json(cliente.pasta / "execucao.json", {"segundos": round(time.perf_counter() - inicio, 6),
                                                     "tentativas": cliente.contagem})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fase", choices=("piloto", "amostra"))
    args = parser.parse_args()
    universo, amostra = amostrar()
    pasta = BASE / "brutos" / (datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S_%fZ_") + args.fase)
    pasta.mkdir(parents=True)
    salvar_json(pasta / "config.json", CFG)
    salvar_json(pasta / "amostra.json", amostra)
    print(pasta, f"população={len(universo)}, amostra={len(amostra)}", flush=True)
    with ThreadPoolExecutor(max_workers=2) as pool:
        tarefas = [pool.submit(executar_fonte, pasta, fonte, [r["controle"] for r in amostra], args.fase)
                   for fonte in ("pncp", "compras")]
        for tarefa in tarefas:
            tarefa.result()


if __name__ == "__main__":
    main()
