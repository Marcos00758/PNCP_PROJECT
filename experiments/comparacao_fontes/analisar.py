"""Análise reproduzível das respostas capturadas e do SQLite em modo leitura."""

from collections import Counter, defaultdict
from contextlib import closing
import csv
from decimal import Decimal, InvalidOperation
from datetime import date
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import sqlite3
from statistics import mean, median

from coletar import BASE, RAIZ, CFG, amostrar, decodificar, registros, salvar_json


ENTIDADES = ("contratacao", "item", "resultado")
FONTES = ("pncp", "compras")
CONTROLE = re.compile(r"\d{14}-1-\d{6}/\d{4}")

# (entidade, PNCP, Compras.gov.br, SQLite, classe, reserva semântica)
MAPA = []
def campos(entidade, pares):
    for linha in pares.strip().splitlines():
        p, c, db, *notas = [x.strip() for x in linha.split("|")]
        classe = notas[0] if notas else "equivalente"
        nota = notas[1] if len(notas) > 1 else ""
        MAPA.append((entidade, p, c, db, classe, nota))


campos("contratacao", """
numeroControlePNCP|numeroControlePNCP|contratacao.numero_controle_pncp
anoCompra|anoCompraPncp|contratacao.ano
sequencialCompra|sequencialCompraPncp|contratacao.sequencial
|idCompra||exclusivo Compras|Identificador local à fonte
orgaoEntidade.cnpj|orgaoEntidadeCnpj|orgao.cnpj
orgaoEntidade.razaoSocial|orgaoEntidadeRazaoSocial|orgao.razao_social
orgaoEntidade.poderId|orgaoEntidadePoderId|orgao.poder_id
orgaoEntidade.esferaId|orgaoEntidadeEsferaId|orgao.esfera_id
unidadeOrgao.ufSigla|unidadeOrgaoUfSigla|
unidadeOrgao.municipioNome|unidadeOrgaoMunicipioNome|
unidadeOrgao.codigoIbge|unidadeOrgaoCodigoIbge|
unidadeOrgao.codigoUnidade|unidadeOrgaoCodigoUnidade|
unidadeOrgao.nomeUnidade|unidadeOrgaoNomeUnidade|
modalidadeId|modalidadeIdPncp|contratacao.modalidade_id
|codigoModalidade||exclusivo Compras|Domínio distinto do PNCP
modalidadeNome|modalidadeNome|contratacao.modalidade_nome
modoDisputaId|modoDisputaIdPncp|
numeroCompra|numeroCompra|contratacao.numero_compra
processo|processo|contratacao.processo
objetoCompra|objetoCompra|contratacao.objeto_compra
informacaoComplementar|informacaoComplementar|
valorTotalEstimado|valorTotalEstimado|contratacao.valor_total_estimado_centavos
valorTotalHomologado|valorTotalHomologado|contratacao.valor_total_homologado_centavos
srp|srp|
situacaoCompraId|situacaoCompraIdPncp|
situacaoCompraNome|situacaoCompraNomePncp|
dataPublicacaoPncp|dataPublicacaoPncp|contratacao.data_publicacao
dataInclusao|dataInclusaoPncp|
dataAtualizacao|dataAtualizacaoPncp||ambiguo|Confirmar evento e versão de origem
dataAtualizacaoGlobal|||exclusivo PNCP|Disponível no esquema de publicação
linkSistemaOrigem|||exclusivo PNCP|Preservar fonte publicadora
usuarioNome|||exclusivo PNCP|Preservar como metadado quando apropriado
|contratacaoExcluida||complementar|Flag explícita além da situação
""")
campos("item", """
numeroItem|numeroItemPncp|item.numero_item
|idCompraItem||exclusivo Compras|Preservar chave de origem
|numeroItemCompra||exclusivo Compras|Não substituir numeroItemPncp
descricao|descricaoResumida|item.descricao|ambiguo|PNCP descreve o item sem par resumido/detalhado
informacaoComplementar|descricaodetalhada||complementar|Proveniência textual distinta
materialOuServico|materialOuServico|item.material_ou_servico
catalogoCodigoItem|codItemCatalogo||ambiguo|Identificar namespace do catálogo antes de equiparar
catalogo.id|||complementar|Contexto do código
categoriaItemCatalogo.id|||complementar|Contexto do código
|codigoPdm||exclusivo Compras
|nomePdm||exclusivo Compras
|codigoClasse||exclusivo Compras
|codigoGrupo||exclusivo Compras
ncmNbsCodigo|codigoNCM||ambiguo|PNCP também prevê NBS
ncmNbsDescricao|descricaoNCM||ambiguo|PNCP também prevê NBS
quantidade|quantidade|item.quantidade
unidadeMedida|unidadeMedida|item.unidade_medida
orcamentoSigiloso|orcamentoSigiloso|
situacaoCompraItem|situacaoCompraItem||ambiguo|Normalizar tipo e checar domínio do código
situacaoCompraItemNome|situacaoCompraItemNome|
criterioJulgamentoId|criterioJulgamentoIdPncp|
criterioJulgamentoNome|criterioJulgamentoNome|
valorUnitarioEstimado|valorUnitarioEstimado|item.valor_unitario_estimado_centavos
valorTotal|valorTotal|item.valor_total_estimado_centavos
temResultado|temResultado|
|valorUnitarioResultado||complementar|Resumo do item; investigar quando há vários resultados
|valorTotalResultado||complementar|Resumo do item; investigar quando há vários resultados
|quantidadeResultado||complementar|Resumo do item; investigar quando há vários resultados
dataInclusao|dataInclusaoPncp|
dataAtualizacao|dataAtualizacaoPncp||ambiguo|Confirmar versão de origem
""")
campos("resultado", """
numeroControlePNCPCompra|numeroControlePNCPCompra|
numeroItem|numeroItemPncp|
sequencialResultado|sequencialResultado|resultado.sequencial_resultado
niFornecedor|niFornecedor|fornecedor.ni_fornecedor
tipoPessoa|tipoPessoa|fornecedor.tipo_pessoa
nomeRazaoSocialFornecedor|nomeRazaoSocialFornecedor|fornecedor.razao_social
codigoPais|codigoPais|fornecedor.codigo_pais
localidadeFornecedor.ufSigla|ufFornecedor||complementar|Estrutura PNCP varia; preservar o objeto
porteFornecedorId|porteFornecedorId|fornecedor.porte_id
porteFornecedorNome|porteFornecedorNome|fornecedor.porte_nome
naturezaJuridicaId|naturezaJuridicaId|fornecedor.natureza_juridica_id
naturezaJuridicaNome|naturezaJuridicaNome|fornecedor.natureza_juridica_nome
quantidadeHomologada|quantidadeHomologada|resultado.quantidade
valorUnitarioHomologado|valorUnitarioHomologado|resultado.valor_unitario_homologado_centavos
valorTotalHomologado|valorTotalHomologado|resultado.valor_total_homologado_centavos
percentualDesconto|percentualDesconto|resultado.percentual_desconto
situacaoCompraItemResultadoId|situacaoCompraItemResultadoId|resultado.situacao_resultado_id
situacaoCompraItemResultadoNome|situacaoCompraItemResultadoNome|resultado.situacao_resultado_nome
motivoCancelamento|motivoCancelamento|
dataCancelamento|dataCancelamentoPncp|
dataResultado|dataResultadoPncp|resultado.data_resultado|equivalente|Comparar por dia; armazenar valor bruto
dataInclusao|dataInclusaoPncp|
dataAtualizacao|dataAtualizacaoPncp||ambiguo|Confirmar versão de origem
""")

ABSENTE = object()


def campo(row, path):
    valor = row
    for chave in path.split("."):
        if not isinstance(valor, dict) or chave not in valor:
            return ABSENTE
        valor = valor[chave]
    return valor


def preenchido(v):
    return v is not ABSENTE and v is not None and (not isinstance(v, (str, list, dict)) or bool(v.strip() if isinstance(v, str) else v))


def decimal(v):
    if isinstance(v, bool) or not isinstance(v, (Decimal, int, str, float)):
        return None
    try:
        n = Decimal(str(v))
    except InvalidOperation:
        return None
    return n if n.is_finite() else None


def ler_evidencias():
    for arquivo in sorted((BASE / "brutos").glob("*/*/requisicoes.jsonl")):
        for linha in arquivo.read_text(encoding="utf-8").splitlines():
            meta = json.loads(linha)
            meta["rodada"] = arquivo.parent.parent.name
            dados = None
            if meta.get("arquivo"):
                corpo = (arquivo.parent / meta["arquivo"]).read_bytes()
                if sha256(corpo).hexdigest() != meta["sha256"]:
                    raise ValueError(f"Corpo alterado em {arquivo.parent / meta['arquivo']}")
                if meta["http"] == 200 and meta["etapa"] != "csv":
                    try:
                        dados = decodificar(corpo)
                    except (ValueError, UnicodeError):
                        pass
            yield meta, dados


def linhas(entidade, fonte, chave, dados):
    if fonte == "pncp" and entidade == "contratacao" and isinstance(dados, dict):
        return [dados] if dados.get("numeroControlePNCP") == chave else None
    return registros(dados)


def id_entidade(entity, data, fonte, chave):
    if entity == "contratacao":
        controle = data.get("numeroControlePNCP")
        return (controle,) if isinstance(controle, str) and CONTROLE.fullmatch(controle) else None
    numero = data.get("numeroItem" if fonte == "pncp" else "numeroItemPncp")
    controle = data.get("numeroControlePNCPCompra", chave if fonte == "pncp" else None)
    if controle != chave or type(numero) is not int or numero < 1:
        return None
    if entity == "item":
        return chave, numero
    seq = data.get("sequencialResultado")
    return (chave, numero, seq) if type(seq) is int and seq > 0 else None


def indexar(rows, entity, fonte, chave):
    indices = defaultdict(list)
    for row in rows:
        indices[id_entidade(entity, row, fonte, chave)].append(row)
    # Colapsar repetições idênticas. Chaves com conteúdo conflitante ficam fora do pareamento.
    unicos = {k: v[0] for k, v in indices.items() if k is not None and all(r == v[0] for r in v)}
    return unicos, sum(len(v)-1 for k, v in indices.items() if k is not None), len(indices[None])


def metadados_coleta(evidencias):
    blocos = defaultdict(list)
    for meta, dados in evidencias:
        etapa = meta["etapa"]
        if etapa.split("/")[0] in ("conhecida1", "conhecida2", "amostra"):
            blocos[meta["fonte"], etapa.split("/")[0], meta["chave"], etapa.split("/")[1]].append((meta, dados))
    return blocos


def carregar_compra(blocos, fonte, grupo, chave):
    conjuntos = {}
    status = {}
    for entidade in ENTIDADES:
        payloads = blocos[fonte, grupo, chave, entidade]
        rows = []
        incompleto = False
        total = None
        sucessos = []
        # Para cada URL/página, considerar a última tentativa, incluindo falhas definitivas.
        ultimos = {(m["url"], json.dumps(m["params"], sort_keys=True)): (m, d) for m, d in payloads}
        for meta, dados in ultimos.values():
            a = linhas(entidade, fonte, chave, dados)
            if a is None and meta["http"] in (204, 404) and entidade == "contratacao":
                a = []
            if a is None and meta["http"] == 204 and entidade == "resultado":
                a = []
            if a is None:
                incompleto = True
                continue
            rows.extend(a)
            sucessos.append((meta, a))
            if isinstance(dados, dict) and dados.get("totalRegistros") is not None:
                total = dados["totalRegistros"]
        completo = bool(sucessos) and not incompleto and (total is None or len(rows) == total)
        if fonte == "pncp" and entidade == "item" and sucessos:
            completo = completo and len(sucessos[-1][1]) < 50
        if fonte == "pncp" and entidade == "resultado":
            esperados = {i["numeroItem"] for i in conjuntos["item"]
                         if i.get("temResultado") is not False and type(i.get("numeroItem")) is int}
            consultados = {int(m["url"].split("/")[-2]) for m, _ in sucessos}
            completo = status["item"]["completo"] and not incompleto and esperados <= consultados
        conjuntos[entidade] = rows
        status[entidade] = {"completo": completo, "linhas": len(rows), "total_api": total,
                            "http": [m["http"] for m, _ in ultimos.values()]}
    return conjuntos, status


def tipos_e_completude(rows, caminho):
    vs = [campo(row, caminho) for row in rows]
    return {"n": len(vs), "ausentes": sum(v is ABSENTE for v in vs), "nulos": sum(v is None for v in vs),
            "vazios": sum(isinstance(v, str) and not v.strip() for v in vs),
            "zeros": sum(isinstance(v, (Decimal, int)) and not isinstance(v, bool) and v == 0 for v in vs),
            "preenchidos": sum(preenchido(v) for v in vs),
            "percentual_preenchido": round(100*sum(preenchido(v) for v in vs)/len(vs), 2) if vs else None,
            "tipos": ",".join(sorted({type(v).__name__ for v in vs if preenchido(v)}))}


def formato_schema(obj, caminho, schemas):
    for parte in caminho.split("."):
        if "$ref" in obj:
            obj = schemas.get(obj["$ref"].split("/")[-1], {})
        obj = obj.get("properties", {}).get(parte, {})
    return ":".join(str(obj[k]) for k in ("type", "format") if k in obj) or (obj.get("$ref", "").split("/")[-1])


def numericos(rows, entidade):
    colunas = {"contratacao": ("valorTotalEstimado", "valorTotalHomologado"),
               "item": ("valorUnitarioEstimado", "valorTotal", "quantidade"),
               "resultado": ("valorUnitarioHomologado", "valorTotalHomologado", "quantidadeHomologada", "percentualDesconto")}[entidade]
    out = {}
    for nome in colunas:
        vals = [d for r in rows if (d := decimal(r.get(nome))) is not None]
        erros = [abs(v - Decimal(round(float(v)*100))/100) for v in vals] if nome.startswith("valor") else []
        relativas = [e/abs(v) for v, e in zip(vals, erros) if v != 0]
        out[nome] = {"n": len(vals), "invalidos": sum(preenchido(r.get(nome)) for r in rows)-len(vals),
                     "zeros": sum(v == 0 for v in vals), "negativos": sum(v < 0 for v in vals),
                     "fracionarios": sum(v != v.to_integral_value() for v in vals),
                     "casas_significativas_maior_2": sum(v != v.quantize(Decimal("0.01")) for v in vals),
                     "casas_lexicais_maior_2": sum(v.as_tuple().exponent < -2 for v in vals),
                     "perdas_pipeline": sum(e != 0 for e in erros), "perda_absoluta_max": max(erros, default=None),
                     "perda_absoluta_media": mean(erros) if erros else None, "perda_relativa_max": max(relativas, default=None),
                     "vira_zero": sum(v != 0 and round(float(v)*100) == 0 for v in vals) if erros else None}
    if entidade != "contratacao":
        desvios = []
        for row in rows:
            unitario, total, quantidade = (decimal(row.get(c)) for c in colunas[:3])
            if None not in (unitario, total, quantidade):
                desvios.append(abs(unitario * quantidade - total))
        out["quantidade_x_unitario"] = {"n": len(desvios), "delta_maior_centavo": sum(d > Decimal("0.01") for d in desvios),
                                       "delta_max": max(desvios, default=None)}
    return out


def cnpj_valido(texto):
    if not isinstance(texto, str) or not re.fullmatch(r"\d{14}", texto) or len(set(texto)) == 1:
        return False
    for n, pesos in ((12, (5,4,3,2,9,8,7,6,5,4,3,2)), (13, (6,5,4,3,2,9,8,7,6,5,4,3,2))):
        resto = sum(int(x)*p for x,p in zip(texto, pesos)) % 11
        if int(texto[n]) != (0 if resto < 2 else 11-resto):
            return False
    return True


def ficha_qualidade(dados, fonte):
    itens = dados["item"]
    resultados = dados["resultado"]
    compras = dados["contratacao"]
    num = "numeroItem" if fonte == "pncp" else "numeroItemPncp"
    descricao = "descricao" if fonte == "pncp" else "descricaoResumida"
    codigo = "catalogoCodigoItem" if fonte == "pncp" else "codItemCatalogo"
    genericas = {"fruta", "cafe", "legume in natura", "verdura in natura", "material", "servico", "conforme edital", "unidade", "produto"}
    def gen(v):
        s = str(v or "").strip().lower().replace("é", "e").replace("ç", "c")
        return s in genericas or bool(re.fullmatch(r"(?:item|lote)\s*\d*", s))
    cat = {}
    for field in [codigo, descricao, "informacaoComplementar", "descricaodetalhada", "codigoPdm", "codigoClasse",
                  "codigoGrupo", "ncmNbsCodigo" if fonte == "pncp" else "codigoNCM"]:
        cat[field] = tipos_e_completude(itens, field)
    cat["codigo_nao_zero"] = sum(preenchido(i.get(codigo)) and str(i[codigo]).strip() not in {"0", "0.0"} for i in itens)
    for tipo in ("M", "S"):
        subset = [i for i in itens if str(i.get("materialOuServico")).upper() == tipo]
        cat[tipo] = {"n": len(subset), "codigo_nao_zero": sum(preenchido(i.get(codigo)) and str(i[codigo]).strip() not in {"0", "0.0"} for i in subset)}
    cat["genericas"] = sum(gen(i.get(descricao)) for i in itens)
    return {"contratacao_cnpj_invalido": sum(not cnpj_valido(c.get("orgaoEntidadeCnpj") if fonte == "compras" else (c.get("orgaoEntidade") or {}).get("cnpj")) for c in compras),
            "fornecedor_pj_cnpj_invalido": sum(not cnpj_valido(r.get("niFornecedor")) for r in resultados if r.get("tipoPessoa") == "PJ"),
            "resultado_sem_fornecedor": sum(not preenchido(r.get("niFornecedor")) for r in resultados),
            "fornecedor_tipo": Counter(r.get("tipoPessoa") for r in resultados),
            "quantidades_nao_positivas": {"item": sum(q is not None and q <= 0 for q in (decimal(i.get("quantidade")) for i in itens)),
                                         "resultado": sum(q is not None and q <= 0 for q in (decimal(i.get("quantidadeHomologada")) for i in resultados))},
            "item_flag_resultado": Counter(str(i.get("temResultado")) for i in itens),
            "catalogo": cat}


def comparar_valores(a, b, campo_a, campo_b):
    v, w = campo(a, campo_a), campo(b, campo_b)
    if not preenchido(v) or not preenchido(w):
        return "um_preenchido" if preenchido(v) != preenchido(w) else "ambos_sem_valor"
    if v == w or (isinstance(v, str) and isinstance(w, str) and v.strip() == w.strip()):
        return "igual"
    if campo_a.startswith("data") and campo_a in ("dataResultado", "dataCancelamento") and str(v)[:10] == str(w)[:10]:
        return "igual_data"
    if campo_a in ("situacaoCompraItem", "unidadeOrgao.codigoIbge") and decimal(v) is not None and decimal(v) == decimal(w):
        return "igual_formato"
    return "divergente"


def gravar_csv(path, rows):
    if not rows:
        return
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def desempenho(evidencias):
    grupos = defaultdict(list)
    for m, d in evidencias:
        grupos[m["rodada"], m["fonte"], m["etapa"].split("/")[0]].append((m, d))
    saida = []
    for (rodada, fonte, etapa), logs in grupos.items():
        tempos = sorted(m["segundos"] for m, _ in logs)
        # Parede estimada entre a primeira chamada e o fim da última, incluindo espera.
        from datetime import datetime
        parede = (datetime.fromisoformat(logs[-1][0]["utc"]) - datetime.fromisoformat(logs[0][0]["utc"])).total_seconds() + logs[-1][0]["segundos"]
        n = sum(len(registros(d) or []) + int(isinstance(d, dict) and "numeroControlePNCP" in d) for _, d in logs)
        if etapa == "csv":
            for m,_ in logs:
                if m["http"] == 200 and m.get("tipo", "").startswith("text/csv") and m.get("arquivo"):
                    corpo = (BASE / "brutos" / rodada / fonte / m["arquivo"]).read_text(encoding="utf-8-sig")
                    n += max(0, sum(bool(r) for r in csv.reader(corpo.splitlines(), delimiter=";")) - 1)
        saida.append({"rodada": rodada, "fonte": fonte, "etapa": etapa, "requisicoes": len(tempos), "segundos": round(parede, 3),
                      "media_s": round(mean(tempos), 3), "mediana_s": round(median(tempos), 3),
                      "p95_s": tempos[math.ceil(0.95*len(tempos))-1], "bytes_corpo": sum(m.get("bytes_corpo", 0) for m, _ in logs),
                      "falhas": sum(m["http"] not in (200, 204, 206) or bool(m["erro"]) for m, _ in logs),
                      "timeouts": sum(bool(m.get("timeout")) for m, _ in logs), "http429": sum(m["http"] == 429 for m, _ in logs),
                      "registros_entregues": n, "registros_por_s": round(n/parede, 3) if parede else None})
    return saida


def cobertura(evidencias):
    grupos = {"pncp": {"recorte/contratacao", "recorte_continuacao/contratacao"},
              "compras": {"recorte_corrigido/contratacao", "recorte_janela_ampliada/contratacao"}}
    saida, ids = {}, {}
    for fonte, etapas in grupos.items():
        if fonte == "compras" and any(m["etapa"] == "recorte_janela_ampliada/contratacao" and isinstance(d,dict) for m,d in evidencias):
            etapas = {"recorte_janela_ampliada/contratacao"}
        paginas, totais = {}, set()
        for meta, dados in evidencias:
            if meta["fonte"] == fonte and meta["etapa"] in etapas and isinstance(dados, dict):
                paginas[meta["params"]["pagina"]] = dados
                totais.add(dados.get("totalRegistros"))
        brutos = [row for d in paginas.values() for row in (registros(d) or [])]
        rows = [r for r in brutos
                if CFG["inicio"] <= str(r.get("dataPublicacaoPncp") or "")[:10] <= CFG["fim"]
                and r.get("modalidadeIdPncp" if fonte == "compras" else "modalidadeId") == CFG["modalidade"]
                and (r.get("unidadeOrgaoUfSigla") if fonte == "compras" else (r.get("unidadeOrgao") or {}).get("ufSigla")) == CFG["uf"]]
        ids[fonte] = {r["numeroControlePNCP"] for r in rows if CONTROLE.fullmatch(r.get("numeroControlePNCP") or "")}
        teto = max((d.get("totalPaginas",0) for d in paginas.values()), default=0)
        saida[fonte] = {"totais_declarados": sorted(t for t in totais if t is not None), "paginas_declaradas": teto,
                        "paginas_lidas": sorted(paginas), "paginas_faltantes": sorted(set(range(1,teto+1))-paginas.keys()),
                        "linhas": len(rows), "linhas_brutas":len(brutos), "ids_validos_distintos": len(ids[fonte]),
                        "esferas": Counter(str(r.get("orgaoEntidadeEsferaId") if fonte == "compras" else (r.get("orgaoEntidade") or {}).get("esferaId")) for r in rows),
                        "modalidade_pncp_bruta": Counter(str(r.get("modalidadeIdPncp" if fonte == "compras" else "modalidadeId")) for r in brutos),
                        "datas": Counter(str(r.get("dataPublicacaoPncp"))[:10] for r in rows),
                        "excluidas": Counter(str(r.get("contratacaoExcluida")) for r in rows)}
    saida["intersecao_ids_capturados"] = len(ids["pncp"] & ids["compras"])
    saida["so_pncp_ids_capturados"] = len(ids["pncp"] - ids["compras"])
    saida["so_compras_ids_capturados"] = len(ids["compras"] - ids["pncp"])
    return saida


def sqlite_snapshot():
    path = (RAIZ / "database/pncp.sqlite3").resolve()
    with closing(sqlite3.connect(path.as_uri()+"?mode=ro", uri=True)) as conn:
        conn.row_factory = sqlite3.Row
        tabelas = {r[0]: r[1] for r in conn.execute("SELECT name,sql FROM sqlite_master WHERE type='table'")}
        metadados = {"quantidades": {nome: conn.execute(f'SELECT COUNT(*) FROM "{nome}"').fetchone()[0] for nome in tabelas},
                    "schema": tabelas, "quick_check": conn.execute("PRAGMA quick_check").fetchone()[0],
                    "violacoes_fk": len(conn.execute("PRAGMA foreign_key_check").fetchall()),
                    "tipo_quantidades": {t: dict(conn.execute(f"SELECT typeof(quantidade), COUNT(*) FROM {t} GROUP BY 1").fetchall()) for t in ("item", "resultado")}}
        consultas = {
            "contratacao": "SELECT numero_controle_pncp AS controle, c.* FROM contratacao c",
            "item": "SELECT numero_controle_pncp AS controle, i.* FROM item i JOIN contratacao c ON i.contratacao_id=c.id",
            "resultado": "SELECT numero_controle_pncp AS controle, i.numero_item, r.* FROM resultado r JOIN item i ON i.id=r.item_id JOIN contratacao c ON c.id=i.contratacao_id",
        }
        ajustes = {"contratacao": [], "item": ["numero_item"], "resultado": ["numero_item", "sequencial_resultado"]}
        local = {ent: {(r["controle"], *(r[k] for k in ajustes[ent])): dict(r) for r in conn.execute(sql)} for ent, sql in consultas.items()}
    metadados["sha256"] = sha256(path.read_bytes()).hexdigest()
    return metadados, local


def main():
    out = BASE / "resultados"
    out.mkdir(exist_ok=True)
    evidencias = list(ler_evidencias())
    if not evidencias:
        raise SystemExit("Nenhuma resposta capturada em brutos/.")
    universo, amostra = amostrar()
    sqlite_info, local = sqlite_snapshot()
    blocos = metadados_coleta(evidencias)
    populacao = {"n":len(universo), "estratos": Counter(f"{r['esfera']}|{'M' if r['material'] else ''}{'S' if r['servico'] else ''}|{'com' if r['resultados'] else 'sem'} resultado" for r in universo)}
    todos = {f: {e: [] for e in ENTIDADES} for f in FONTES}
    comuns = {f: {e: [] for e in ENTIDADES} for f in FONTES}
    comparacoes = {e: Counter() for e in ENTIDADES}
    diagnostico = {f: {e: Counter() for e in ENTIDADES} for f in FONTES}
    por_campo = defaultdict(Counter)
    sqlite_cmp = defaultdict(Counter)
    amostra_status, exemplos, divergencias_catalogo, exemplos_precisao = [], [], [], []
    codigos_catalogo = defaultdict(list)
    comparacoes_em_compras_comuns = {e: Counter() for e in ENTIDADES}
    fornecedores = {f: set() for f in FONTES}
    presentes = Counter()
    for grupo, chave in [("conhecida1", CFG["alvo"])] + [("amostra", r["controle"]) for r in amostra]:
        colecoes, status, idx = {}, {}, {}
        for fonte in FONTES:
            colecoes[fonte], status[fonte] = carregar_compra(blocos, fonte, grupo, chave)
            idx[fonte] = {}
            for ent in ENTIDADES:
                rows = colecoes[fonte][ent]
                idx[fonte][ent], dup, invalido = indexar(rows, ent, fonte, chave)
                if grupo == "amostra":
                    todos[fonte][ent].extend(rows)
                    diagnostico[fonte][ent].update(duplicatas=dup, chave_invalida=invalido)
            if grupo == "amostra":
                resultados = idx[fonte]["resultado"]
                if status[fonte]["item"]["completo"]:
                    chaves_itens = {id_entidade("item", i, fonte, chave) for i in colecoes[fonte]["item"]}
                    diagnostico[fonte]["resultado"]["orfaos_do_item"] += sum(k[:2] not in chaves_itens for k in resultados)
                    diagnostico[fonte]["resultado"]["item_ambiguo"] += sum(k[:2] in chaves_itens and k[:2] not in idx[fonte]["item"] for k in resultados)
                if status[fonte]["resultado"]["completo"]:
                    vinculos = Counter(k[:2] for k in resultados)
                    diagnostico[fonte]["item"]["com_multiplos_resultados"] += sum(n > 1 for n in vinculos.values())
                    for k, r in idx[fonte]["item"].items():
                        flag = r.get("temResultado")
                        if type(flag) is bool and flag != (k in vinculos):
                            diagnostico[fonte]["item"]["flag_resultado_diverge"] += 1
                compra = next(iter(idx[fonte]["contratacao"].values()), {})
                publicacao = str(compra.get("dataPublicacaoPncp") or "")[:10]
                for r in resultados.values():
                    result_date = str(r.get("dataResultado" if fonte == "pncp" else "dataResultadoPncp") or "")[:10]
                    if publicacao and result_date:
                        try:
                            delta = (date.fromisoformat(result_date)-date.fromisoformat(publicacao)).days
                            diagnostico[fonte]["resultado"]["datas_comparadas"] += 1
                            diagnostico[fonte]["resultado"]["anterior_publicacao"] += delta < 0
                            diagnostico[fonte]["resultado"]["mes_posterior"] += result_date[:7] > publicacao[:7]
                        except ValueError:
                            diagnostico[fonte]["resultado"]["datas_invalidas"] += 1
        if grupo == "amostra":
            estados = []
            for fonte in FONTES:
                estados.append("presente" if (chave,) in idx[fonte]["contratacao"] else "ausente" if status[fonte]["contratacao"]["completo"] else "inconclusivo")
            presentes["/".join(estados)] += 1
        amostra_status.append({"grupo": grupo, "controle": chave, **{f"{s}_{e}_{k}": v for s in FONTES for e in ENTIDADES for k,v in status[s][e].items()}})
        for ent in ENTIDADES:
            a, b = [idx[f][ent] for f in FONTES]
            iguais = a.keys() & b.keys()
            ambos_completos = all(status[f][ent]["completo"] for f in FONTES)
            if grupo == "amostra" and ambos_completos:
                comparacoes[ent].update(compras_completas=1, pncp=len(a), compras=len(b), intersecao=len(iguais),
                                       uniao=len(a.keys()|b.keys()), so_pncp=len(a.keys()-b.keys()), so_compras=len(b.keys()-a.keys()))
                if all((chave,) in idx[f]["contratacao"] for f in FONTES):
                    comparacoes_em_compras_comuns[ent].update(compras_completas=1,pncp=len(a),compras=len(b),
                                                              intersecao=len(iguais),uniao=len(a.keys()|b.keys()))
            if ent == "item":
                for key,r in b.items():
                    codigo = r.get("codItemCatalogo")
                    if decimal(codigo) is not None and decimal(codigo)>0:
                        codigos_catalogo[(r.get("materialOuServico"),codigo)].append((key,r))
            for key in sorted(iguais):
                if grupo == "amostra":
                    for fonte in FONTES:
                        comuns[fonte][ent].append(idx[fonte][ent][key])
                if ent == "item" and b[key].get("codItemCatalogo") and not a[key].get("catalogoCodigoItem"):
                    if grupo == "conhecida1" or len(divergencias_catalogo) < 9:
                        divergencias_catalogo.append({"chave":key,"grupo":grupo,"codigo":b[key]["codItemCatalogo"],
                            "material_ou_servico":b[key].get("materialOuServico"),"pdm":b[key].get("codigoPdm"),
                            "descricao_pncp_caracteres":len(a[key].get("descricao") or ""),
                            "detalhe_compras_caracteres":len(b[key].get("descricaodetalhada") or "")})
                if ent == "resultado" and grupo == "amostra":
                    for fonte in FONTES:
                        r = idx[fonte][ent][key]
                        if r.get("niFornecedor") and r.get("tipoPessoa"):
                            fornecedores[fonte].add((r["tipoPessoa"], r["niFornecedor"]))
                    p1 = a[key].get("niFornecedor")
                    p2 = b[key].get("niFornecedor")
                    comparacoes[ent]["fornecedor_mesmo_ni_pares"] += bool(p1 and p2 and p1 == p2 and a[key].get("tipoPessoa") == b[key].get("tipoPessoa"))
                    comparacoes[ent]["pares_com_fornecedor_nas_duas"] += bool(p1 and p2)
                for e,p,c,db,classe,nota in MAPA:
                    if e != ent or not p or not c:
                        continue
                    resultado = comparar_valores(a[key], b[key], p,c)
                    if grupo == "amostra":
                        por_campo[e,p,c][resultado] += 1
                    permitido = re.search(r"valor|quantidade|data|situacao|catalogo|NCM|descricao",p,re.I) and p not in ("ncmNbsDescricao",)
                    if permitido and resultado in ("divergente", "um_preenchido") and len([x for x in exemplos if x["campo_pncp"]==p]) < 3:
                        vp, vc = campo(a[key],p), campo(b[key],c)
                        # Sem textos livres no artefato exportável, para evitar exposição de dados pessoais.
                        exemplos.append({"id": key, "grupo": grupo, "entidade": ent, "campo_pncp":p, "campo_compras":c,
                            "pncp": ("<texto>" if isinstance(vp,str) and re.search(r"descricao|complementar",p,re.I) else str(vp) if preenchido(vp) else None),
                            "compras": ("<texto>" if isinstance(vc,str) and re.search(r"descri",c,re.I) else str(vc) if preenchido(vc) else None), "tipo":resultado})
            for fonte in FONTES:
                for key, r in idx[fonte][ent].items():
                    velho = local[ent].get(key)
                    if not velho:
                        continue
                    for e,p,c,db,_,_ in MAPA:
                        if e != ent or not db.endswith("_centavos"):
                            continue
                        atual = decimal(campo(r,p if fonte=="pncp" else c))
                        anterior = decimal(velho.get(db.split(".")[-1]))
                        if atual is not None and anterior is not None:
                            stats = sqlite_cmp[fonte,ent,db]
                            stats["n"] += 1
                            stats["original_diferente"] += atual != anterior/100
                            stats["arredondado_confere"] += round(float(atual)*100)==anterior
                            stats["arredondado_diverge"] += round(float(atual)*100)!=anterior
                            if len(exemplos_precisao)<15 and atual != 0 and round(float(atual)*100)==0:
                                exemplos_precisao.append({"fonte":fonte,"chave":key,"campo":db,"original":atual,"sqlite_centavos":anterior})
    gravar_csv(out / "compras_auditadas.csv", amostra_status)
    gravar_csv(out / "amostra.csv", amostra)
    tempos = desempenho(evidencias)
    gravar_csv(out / "desempenho.csv", tempos)
    qualidade = {f: ficha_qualidade(todos[f], f) for f in FONTES}
    catalogo_comum = {f: ficha_qualidade(comuns[f], f)["catalogo"] for f in FONTES}
    schemas = {}
    nomes = {"pncp": ("pncpGestao", ["RecuperarCompraDTO", "RecuperarCompraItemSigiloDTO", "RecuperarCompraItemResultadoDTO"]),
             "compras": ("compras", ["VwFtPNCPCompraDTO", "VwFtPNCPCompraItemDTO", "VwDmPNCPItemResultadoDTO"])}
    for fonte,(trilha,nomes_schema) in nomes.items():
        spec = json.loads((BASE / "evidencias" / f"{trilha}_openapi.json").read_text(encoding="utf-8"))
        s = spec["components"]["schemas"]
        schemas[fonte] = s, {e: s.get(k, {}) for e,k in zip(ENTIDADES,nomes_schema)}
    correspondencias = []
    for e,p,c,db,classe,nota in MAPA:
        row = {"entidade": e, "campo_pncp":p, "campo_compras":c, "sqlite":db, "classe":classe,
               "significado_e_reserva": nota or f"Atributo {p or c} da entidade {e}",
               "relevancia": "alta" if re.search(r"codigo|valor|quantidade|^id|descricao|data|numero|Fornecedor", p or c,re.I) else "contexto",
               "armazenamento": "preservar original e derivado com proveniência" if classe!="equivalente" or not db else "preservar original e mapear à coluna atual"}
        for f, nome in zip(FONTES, (p,c)):
            s,m = schemas[f]
            row[f+"_tipo_documentado"] = formato_schema(m[e],nome,s) if nome else ""
            dados = tipos_e_completude(todos[f][e], nome) if nome else tipos_e_completude([], nome)
            row.update({f+"_"+k:v for k,v in dados.items()})
        row["comparacoes_amostra"] = json.dumps(por_campo[e,p,c],ensure_ascii=False)
        correspondencias.append(row)
    fornecedores_consultados = [r for m,d in evidencias if m["etapa"] == "complementar/fornecedor"
                                 for r in (registros(d) or [])]
    schema_compras, _ = schemas["compras"]
    schema_fornecedor = schema_compras.get("VwFtFornecedorDTO", {})
    for nome in ("codigoCnae", "nomeCnae", "ufSigla", "nomeMunicipio"):
        row = dict.fromkeys(correspondencias[0], "")
        row.update(entidade="fornecedor_cadastro", campo_compras=nome, classe="complementar",
                   significado_e_reserva="Sonda de cadastro PJ, separada da amostra de resultados",
                   relevancia="enriquecimento de fornecedores", armazenamento="atributo cadastral com data e proveniência",
                   compras_tipo_documentado=formato_schema(schema_fornecedor,nome,schema_compras))
        row.update({"compras_"+k:v for k,v in tipos_e_completude(fornecedores_consultados, nome).items()})
        correspondencias.append(row)
    gravar_csv(out / "correspondencia_campos.csv", correspondencias)
    sondas = []
    for m,d in evidencias:
        grupo = m["etapa"].split("/")[0]
        if grupo in ("amostra", "conhecida1", "conhecida2", "recorte", "recorte_continuacao", "recorte_corrigido", "recorte_janela_ampliada"):
            continue
        rows = registros(d) or []
        sondas.append({"fonte":m["fonte"], "etapa":m["etapa"], "url":m["url"], "http":m["http"], "erro":m["erro"],
                       "linhas":len(rows), "chave_alvo":sum(r.get("numeroControlePNCPCompra")==CFG["alvo"] for r in rows),
                       "tipo":m.get("tipo"), "bytes":m.get("bytes_corpo"), "total_registros":d.get("totalRegistros") if isinstance(d,dict) else None})
    gravar_csv(out / "sondas.csv", sondas)
    unidades_codigo = []
    for (tipo,codigo),linhas in codigos_catalogo.items():
        unidades = sorted({r["unidadeMedida"].strip().casefold() for _,r in linhas if r.get("unidadeMedida")})
        valores = [x for _,r in linhas if (x:=decimal(r.get("valorUnitarioEstimado"))) is not None]
        if len(unidades)>1:
            unidades_codigo.append({"tipo":tipo,"codigo":codigo,"n":len(linhas),"unidades":unidades,
                                    "preco_min":min(valores,default=None),"preco_max":max(valores,default=None)})
    resumo = {"periodo_utc": [min(m["utc"] for m,_ in evidencias),max(m["utc"] for m,_ in evidencias)],
              "sqlite":sqlite_info,"populacao":populacao,"presenca_amostra_pncp_compras":presentes,
              "amostra_n":len(amostra), "cobertura_recorte":cobertura(evidencias), "comparacao":comparacoes,
              "comparacao_em_compras_comuns":comparacoes_em_compras_comuns,
              "totais_amostra": {f:{e:len(todos[f][e]) for e in ENTIDADES} for f in FONTES},
              "fornecedores_resultados_pareados": {"pncp":len(fornecedores["pncp"]),"compras":len(fornecedores["compras"]),
                  "intersecao":len(fornecedores["pncp"] & fornecedores["compras"])},
              "diagnostico_chaves":diagnostico,"qualidade":qualidade,"catalogo_pareado":catalogo_comum,
              "precisao":{f:{e:numericos(todos[f][e],e) for e in ENTIDADES} for f in FONTES},
              "comparacao_sqlite": [{"fonte":f,"entidade":e,"coluna":c,**d} for (f,e,c),d in sqlite_cmp.items()],
              "desempenho":tempos,"sondas":sondas,"divergencias_exemplos":exemplos,
              "catalogo_enriquecimento":divergencias_catalogo,"catalogo_mesmo_codigo_unidades_distintas":unidades_codigo,
              "exemplos_precisao":exemplos_precisao}
    salvar_json(out / "resumo.json", resumo)
    print(json.dumps({"amostra": presentes, "comparacao": comparacoes, "cobertura":resumo["cobertura_recorte"]}, ensure_ascii=True))


if __name__ == "__main__":
    main()
