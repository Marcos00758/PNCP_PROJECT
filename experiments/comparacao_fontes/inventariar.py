"""Gera a tabela de endpoints a partir de OpenAPI e dos logs HTTP locais."""

from collections import Counter
import json
import re

from analisar import gravar_csv, ler_evidencias
from coletar import BASE, COMPRAS, PNCP


PREFIXOS = {
    "modulo-contratacoes": ("Contratações, itens e resultados da Lei 14.133", "Coleta principal ou complementar", "publicação / compras / itens / resultados"),
    "modulo-contratos": ("Contratos, itens, empenhos e cobranças", "Analisar instrumentos posteriores à homologação", "contratos / instrumentoscobranca; sem par único para todos"),
    "modulo-material": ("CATMAT, PDM, grupo, classe, características e unidades", "Enriquecer identificação de materiais", "Sem equivalente de catálogo completo nos endpoints atuais"),
    "modulo-servico": ("CATSER e respectiva classificação", "Enriquecer identificação de serviços", "Sem equivalente de catálogo completo nos endpoints atuais"),
    "modulo-pesquisa-preco": ("Preços consultáveis por catálogo", "Fonte complementar para referências de preço e CSV", "Resultado homologado via compra/item, sem filtro equivalente de catálogo"),
    "modulo-fornecedor": ("Cadastro e agregações de fornecedores", "Enriquecer PJ, CNAE e localização", "niFornecedor no resultado; cadastro separado"),
    "modulo-ocds": ("Releases OCDS", "Investigar vínculos de etapas e versões", "Sem equivalente OCDS direto nas rotas auditadas"),
    "modulo-uasg": ("Órgãos e unidades SIASG", "Enriquecer vínculos de unidades compradoras", "Unidade em orgaoEntidade/unidadeOrgao"),
    "modulo-legado": ("Compras e pregões de bases legadas", "Investigar cobertura histórica; chave própria", "Sem equivalência presumida com 14.133"),
    "modulo-arp": ("Atas, itens e adesões", "Distinguir registros de preço de contratos firmados", "atas / atualização de atas"),
}


def rotas():
    for nome, origem in (("compras", COMPRAS), ("pncpConsulta", PNCP+"/consulta"), ("pncpGestao", PNCP+"/pncp")):
        spec = json.loads((BASE / "evidencias" / f"{nome}_openapi.json").read_text(encoding="utf-8"))
        for path, methods in spec["paths"].items():
            operacao = methods.get("get")
            if not operacao:
                continue
            modulo = path.split("/")[1]
            if nome == "compras":
                if modulo not in PREFIXOS:
                    continue
                entidade, finalidade, par = PREFIXOS[modulo]
            elif not re.search(r"/contratacoes/|/contratos(?:/atualizacao)?$|/atas(?:/atualizacao)?$|/instrumentoscobranca/|/compras(/\{ano\}/\{sequencial\}(/itens.*|/historico(?:/quantidade)?)?)?$",path):
                continue
            else:
                entidade = operacao.get("summary", "Compra, item ou resultado PNCP")
                finalidade = "Consultar ou reconciliar dados PNCP"
                par = "Consultar módulos de contratações, contratos ou ARP do Compras.gov.br, conforme entidade"
            yield nome, origem+path, operacao, spec["components"]["schemas"], entidade, finalidade, par


def campos_resposta(schema, schemas):
    if "$ref" in schema:
        schema = schemas.get(schema["$ref"].split("/")[-1], {})
    if schema.get("type")=="array":
        return campos_resposta(schema.get("items",{}), schemas)
    props = schema.get("properties", {})
    for envelope in ("resultado", "data"):
        if props.get(envelope, {}).get("type")=="array":
            return campos_resposta(props[envelope], schemas)
    return [k for k in props if re.search(r"id|codigo|cnpj|controle|sequencial|numeroitem", k, re.I)]


def main():
    logs = [m for m,_ in ler_evidencias()]
    rows = []
    for fonte,url,op,schemas,entidade,finalidade,par in rotas():
        regex = re.sub(r"\\\{[^}]*\\\}", "[^/]+", re.escape(url))
        observadas = Counter(str(m["http"] or m["erro"]) for m in logs if re.fullmatch(regex, m["url"]))
        params = op.get("parameters", [])
        def descrever(p):
            s = p.get("schema",{})
            extra = s.get("enum") or p.get("description") or s.get("format") or s.get("type")
            return str(p["name"]) + (f" ({extra})" if extra else "")
        pg = next((p.get("schema",{}) for p in params if p["name"] in ("tamanhoPagina", "offSet")),{})
        retornos = op.get("responses",{}).get("200",{}).get("content",{})
        ids = sorted({k for v in retornos.values() for k in campos_resposta(v.get("schema",{}), schemas)})
        rows.append({"fonte":fonte,"url":url,"entidade":entidade,"finalidade":finalidade,"correspondencia":par,
                     "obrigatorios":" | ".join(descrever(p) for p in params if p.get("required")),
                     "opcionais":" | ".join(descrever(p) for p in params if not p.get("required")),
                     "formato_documentado":" | ".join(t + " " + (s.get("schema",{}).get("$ref") or s.get("schema",{}).get("type","")) for t,s in retornos.items()),
                     "pagina_min":pg.get("minimum"),"pagina_max":pg.get("maximum"),"pagina_padrao":pg.get("default"),
                     "limite_periodo":"não declarado nos parâmetros OpenAPI; sem teste de stress",
                     "identificadores_documentados":" | ".join(ids),"status_observados":dict(observadas) or "não testado"})
    gravar_csv(BASE / "resultados" / "endpoints.csv", rows)
    print(f"{len(rows)} endpoints inventariados.")


if __name__ == "__main__":
    main()
