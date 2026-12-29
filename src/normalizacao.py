import unicodedata
import re

def remover_acentos(texto:str)-> str:
    texto = unicodedata.normalize("NFD", texto)

    texto = "".join(
        caractere for caractere in texto
        if not unicodedata.combining(caractere)
    )
    return texto


def normalizar_unidade_medida(texto: str) -> str:
    """Standardize known unit aliases while preserving package sizes and unknown units."""
    texto = remover_acentos(texto).strip().lower()
    texto = re.sub(r"\s+", " ", texto)

    correspondencias = {
        "unidade": "un",
        "unidades": "un",
        "und": "un",
        "unid": "un",
        "quilograma": "kg",
        "quilogramas": "kg",
        "quilo": "kg",
        "quilos": "kg",
        "kilo": "kg",
        "kilograma": "kg",
        "grama": "g",
        "gramas": "g",
        "gr": "g",
        "litro": "l",
        "litros": "l",
        "lt": "l",
        "mililitro": "ml",
        "mililitros": "ml",
        "metro quadrado": "m2",
        "metros quadrados": "m2",
        "m²": "m2",
        "metro cubico": "m3",
        "metros cubicos": "m3",
        "m³": "m3",
        "metro": "m",
        "metros": "m",
        "tonelada": "t",
        "toneladas": "t",
        "ton": "t",
        "amp": "ampola",
        "ampolas": "ampola",
        "cx": "caixa",
        "caixas": "caixa",
        "comp": "comprimido",
        "comprimidos": "comprimido",
        "capsulas": "capsula",
        "drageas": "dragea",
        "cj": "conjunto",
        "conjuntos": "conjunto",
        "fr": "frasco",
        "frascos": "frasco",
        "jg": "jogo",
        "jogos": "jogo",
        "pct": "pacote",
        "pacotes": "pacote",
        "pc": "peca",
        "pecas": "peca",
        "fl": "folha",
        "fls": "folha",
        "folhas": "folha",
        "rl": "rolo",
        "rol": "rolo",
        "rolos": "rolo",
        "ser": "seringa",
        "seringas": "seringa",
        "serv": "servico",
        "servicos": "servico",
        "srv": "servico",
        "sv": "servico",
        "hora": "h",
        "horas": "h",
        "hr": "h",
        "minuto": "min",
        "minutos": "min",
        "meses": "mes",
        "mes / meses": "mes",
    }

    return correspondencias.get(texto, texto)

def normalizar_texto(texto:str)-> str:
    texto = remover_acentos(texto)
    texto = texto.strip().lower()
    texto = re.sub(
        r"(\d)\s*(kg|mg|mcg|g|ml|l|mm|cm|m|t|ton)\b",
        r"\1 \2",texto)
    return texto
