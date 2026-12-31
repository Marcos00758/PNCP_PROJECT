import hashlib
import json

import pytest

from src import bronze


METADADOS = {
    "fonte": "comprasgov",
    "conjunto_dados": "itens",
    "periodo_referencia": "2025-05",
    "url_origem": "https://example.com/itens.txt",
    "data_aquisicao": "2026-12-31T18:00:00+00:00",
}


def test_hash_arquivo(tmp_path):
    path = tmp_path / "teste.txt"
    conteudo = b"arroz"
    path.write_bytes(conteudo)
    hash_esperado = hashlib.sha256(conteudo).hexdigest()

    hash_obtido = bronze.calcular_hash_arquivo(path)

    assert hash_obtido == hash_esperado


def test_hash_conteudos_iguais(tmp_path):
    primeiro = tmp_path / "primeiro.txt"
    segundo = tmp_path / "segundo.txt"
    primeiro.write_bytes(b"arroz")
    segundo.write_bytes(b"arroz")

    hash_primeiro = bronze.calcular_hash_arquivo(primeiro)
    hash_segundo = bronze.calcular_hash_arquivo(segundo)

    assert hash_primeiro == hash_segundo


def test_hash_conteudos_diferentes(tmp_path):
    primeiro = tmp_path / "primeiro.txt"
    segundo = tmp_path / "segundo.txt"
    primeiro.write_bytes(b"arroz")
    segundo.write_bytes(b"feijao")

    hash_primeiro = bronze.calcular_hash_arquivo(primeiro)
    hash_segundo = bronze.calcular_hash_arquivo(segundo)

    assert hash_primeiro != hash_segundo


def test_hash_arquivo_inexistente(tmp_path):
    path = tmp_path / "inexistente.txt"

    with pytest.raises(FileNotFoundError):
        bronze.calcular_hash_arquivo(path)


def test_registrar_metadados(tmp_path):
    path = tmp_path / "teste.txt"
    conteudo = b"arroz"
    path.write_bytes(conteudo)
    esperados = {
        **METADADOS,
        "nome_arquivo": path.name,
        "tamanho_bytes": len(conteudo),
        "sha256": hashlib.sha256(conteudo).hexdigest(),
    }

    metadados = bronze.registrar_metadados(path, **METADADOS)

    assert metadados == tmp_path / "teste.txt.metadados.json"
    assert json.loads(metadados.read_text(encoding="utf-8")) == esperados


def test_armazenar_arquivo(tmp_path):
    origem = tmp_path / "teste.txt"
    conteudo = b"arroz"
    origem.write_bytes(conteudo)
    raiz = tmp_path / "bronze"
    sha256 = hashlib.sha256(conteudo).hexdigest()
    caminho_esperado = raiz / "comprasgov" / "itens" / "2025-05" / sha256 / origem.name

    destino = bronze.armazenar_arquivo(origem, raiz, **METADADOS)

    assert destino == caminho_esperado
    assert destino.read_bytes() == origem.read_bytes() == conteudo
    metadados = destino.with_name("teste.txt.metadados.json")
    assert json.loads(metadados.read_text(encoding="utf-8")) == {
        **METADADOS,
        "nome_arquivo": origem.name,
        "tamanho_bytes": len(conteudo),
        "sha256": sha256,
    }


def test_armazenamento_idempotente(tmp_path):
    origem = tmp_path / "teste.txt"
    origem.write_bytes(b"arroz")
    raiz = tmp_path / "bronze"

    primeiro = bronze.armazenar_arquivo(origem, raiz, **METADADOS)
    segundo = bronze.armazenar_arquivo(origem, raiz, **METADADOS)

    assert primeiro == segundo
    assert set(primeiro.parent.parent.iterdir()) == {primeiro.parent}
    assert set(primeiro.parent.iterdir()) == {
        primeiro,
        primeiro.with_name("teste.txt.metadados.json"),
    }


def test_armazenar_nova_versao(tmp_path):
    primeira_origem = tmp_path / "primeira" / "teste.txt"
    segunda_origem = tmp_path / "segunda" / "teste.txt"
    primeira_origem.parent.mkdir()
    segunda_origem.parent.mkdir()
    primeira_origem.write_bytes(b"arroz")
    segunda_origem.write_bytes(b"feijao")
    raiz = tmp_path / "bronze"

    primeiro = bronze.armazenar_arquivo(primeira_origem, raiz, **METADADOS)
    segundo = bronze.armazenar_arquivo(segunda_origem, raiz, **METADADOS)

    assert primeiro.name == segundo.name == "teste.txt"
    assert primeiro.parent != segundo.parent
    assert primeiro.parent.parent == segundo.parent.parent
    assert primeiro.read_bytes() == b"arroz"
    assert segundo.read_bytes() == b"feijao"
