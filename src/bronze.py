import hashlib
from pathlib import Path
from datetime import datetime, timezone
import json
import shutil

def calcular_hash_arquivo( path: Path,tamanho_bloco: int = 1024**2) -> str:
    hash_objeto = hashlib.sha256()
    with open(path, "rb") as arquivo:
        while True:
            bloco = arquivo.read(tamanho_bloco)

            if not bloco:
                break

            hash_objeto.update(bloco)

        return hash_objeto.hexdigest()

def registrar_metadados(path: Path, fonte: str, conjunto_dados: str, periodo_referencia: str,
                        url_origem: str, data_aquisicao: str) -> Path:
    sha256 = calcular_hash_arquivo(path)
    tamanho_bytes = path.stat().st_size
    dicionario = {"fonte": fonte, "conjunto_dados": conjunto_dados, "periodo_referencia": periodo_referencia,
                  "nome_arquivo": path.name, "url_origem": url_origem, "data_aquisicao": data_aquisicao,
                  "tamanho_bytes": tamanho_bytes, "sha256": sha256}
    path_metadados = path.parent / f"{path.name}.metadados.json"
    with open(path_metadados, "w", encoding="utf-8") as arquivo:
        json.dump(
            dicionario,
            arquivo,
            indent=4,
            ensure_ascii=False
        )
    return path_metadados

def armazenar_arquivo(path_origem: Path, raiz_bronze: Path, fonte: str, conjunto_dados: str,
                      periodo_referencia: str, url_origem: str, data_aquisicao: str) -> Path:
    sha256 = calcular_hash_arquivo(path_origem)
    diretorio_versao = (raiz_bronze / fonte / conjunto_dados / periodo_referencia / sha256)
    path_destino = diretorio_versao / path_origem.name
    path_metadados = diretorio_versao / f"{path_origem.name}.metadados.json"
    if path_destino.is_file() and path_metadados.is_file():
        return path_destino
    diretorio_versao.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(path_origem, path_destino)
    registrar_metadados(path_destino, fonte, conjunto_dados, periodo_referencia, url_origem, 
                        data_aquisicao)
    return path_destino