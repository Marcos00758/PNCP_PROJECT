from src import normalizacao
def first_token(texto: str) -> str | None:
    resultado = normalizacao.tokenizar(texto)
    if resultado is None:
        return None
    return resultado[0]

def criar_blocos(descricoes: list[str]) -> dict[str, list[str]]:
    blocos = {}
    for descricao in descricoes:
        if descricao is None:
            continue
        ftoken = first_token(descricao)
        blocos.setdefault(ftoken, []).append(descricao)
    return blocos