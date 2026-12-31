"""Normaliza textos e unidades e extrai medidas para análise de itens.

As funções retornam novos valores e não modificam o banco.
A padronização textual não garante equivalência comercial entre produtos.
"""

import unicodedata
import re
import math
from decimal import Decimal

# Usar normalizar_unidade_medida antes de consultar este dicionário.
# quantidade_padronizada = quantidade_original * fator; preços não são convertidos aqui.
CONVERSAO_MEDIDAS = {
    # Massa em gramas. mg e mcg podem produzir frações de g.
    "t": ("g", 1_000_000),
    "kg": ("g", 1_000),
    "g": ("g", 1),
    "mg": ("g", 0.001),
    "mcg": ("g", 0.000001),
    # Volume em mililitros; não converter massa em volume sem conhecer a densidade.
    "m3": ("ml", 1_000_000),
    "l": ("ml", 1_000),
    "ml": ("ml", 1),
    # Comprimento e área são grandezas distintas, com fatores próprios.
    "m": ("mm", 1_000),
    "cm": ("mm", 10),
    "mm": ("mm", 1),
    "m2": ("mm2", 1_000_000),
    "mm2": ("mm2", 1),
    "h": ("min", 60),
    "min": ("min", 1),
    # Meses não têm duração fixa; as demais unidades não informam conteúdo da embalagem.
    "mes": ("mes", 1),
    "un": ("un", 1),
    "ampola": ("ampola", 1),
    "caixa": ("caixa", 1),
    "comprimido": ("comprimido", 1),
    "capsula": ("capsula", 1),
    "dragea": ("dragea", 1),
    "conjunto": ("conjunto", 1),
    "frasco": ("frasco", 1),
    "jogo": ("jogo", 1),
    "pacote": ("pacote", 1),
    "peca": ("peca", 1),
    "folha": ("folha", 1),
    "rolo": ("rolo", 1),
    "seringa": ("seringa", 1),
    "servico": ("servico", 1),
}


def remover_acentos(texto:str)-> str:
    """Remover marcas combinantes após decomposição Unicode NFD.

    Parameters
    ----------
    texto : str
        Texto a processar; a função espera uma string, não None.

    Returns
    -------
    str
        Texto sem as marcas combinantes, preservando caixa e espaços.

    Notes
    -----
    Não remove todos os caracteres não ASCII nem converte sobrescritos como ².
    Não modifica o texto original.
    """
    texto = unicodedata.normalize("NFD", texto)

    texto = "".join(
        caractere for caractere in texto
        if not unicodedata.combining(caractere)
    )
    return texto


def normalizar_unidade_medida(texto: str) -> str:
    """Padronizar uma unidade por limpeza textual e equivalências conhecidas.

    Parameters
    ----------
    texto : str
        Texto a processar; a função espera uma string, não None.

    Returns
    -------
    str
        Rótulo padronizado ou texto limpo quando não houver correspondência.

    Notes
    -----
    Remove acentos, converte para minúsculas e reduz espaços consecutivos.
    O dicionário compara o rótulo inteiro: capacidades de embalagens
    são preservadas. Não converte quantidades ou preços.
    """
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

    # A correspondência é do rótulo inteiro: não remover capacidades como "ampola 5,00 ml".
    return correspondencias.get(texto, texto)

def normalizar_texto(texto:str)-> str:
    """Limpar uma descrição e separar números de unidades reconhecidas.

    Parameters
    ----------
    texto : str
        Texto a processar; a função espera uma string, não None.

    Returns
    -------
    str
        Texto sem acentos, em minúsculas, com espaços normalizados.

    Notes
    -----
    Insere um espaço entre dígito e unidade reconhecida pela expressão
    regular. Não expande abreviações nem garante identidade de produtos.
    """
    texto = remover_acentos(texto)
    texto = texto.strip().lower()
    texto = re.sub(
        r"(\d)\s*(kg|mg|mcg|g|ml|l|mm|cm|m|t|ton|m2|m²|m3|m³)\b",
        r"\1 \2",texto)
    texto = re.sub(r"\s+", " ", texto)
    return texto

def tokenizar(texto:str)-> list[str]:
    """Normalizar uma descrição e separá-la pelos espaços.

    Parameters
    ----------
    texto : str
        Texto a processar; a função espera uma string, não None.

    Returns
    -------
    list of str
        Tokens em ordem de ocorrência; texto vazio gera uma lista vazia.

    Notes
    -----
    Usa normalizar_texto. Pontuação não é removida e tokens repetidos são mantidos.
    """
    texto = normalizar_texto(texto)
    tokens = texto.split()
    return tokens

def extrair_medidas(texto:str)-> list[tuple[str, str]]:
    """Extrair pares de número e unidade presentes em uma descrição normalizada.

    Parameters
    ----------
    texto : str
        Texto a processar; a função espera uma string, não None.

    Returns
    -------
    list of tuple of (str, str)
        Pares em ordem de ocorrência, preservando repetições; [] se não houver medidas.

    Notes
    -----
    Reconhece kg, mg, mcg, g, ml, l, mm, cm, m, t, ton, m2, m², m3 e m³.
    Aceita milhares com vírgula (1,000,000.50) ou ponto (1.000.000,50),
    além de inteiros e decimais simples. Números permanecem strings,
    preservando os separadores; formatos ambíguos como 1,500 não são convertidos.
    Não converte unidades, não interpreta frações ou intervalos e não
    substitui uma análise semântica da descrição.
    """
    texto = normalizar_texto(texto)
    padrao_medida = (
        r"(?<![\d.,])"
        r"(\d{1,3}(?:,\d{3})+(?:\.\d+)?|"
        r"\d{1,3}(?:\.\d{3})+(?:,\d+)?|"
        r"\d+(?:[.,]\d+)?)"
        r"\s*(kg|mg|mcg|g|ml|l|mm|cm|m|t|ton|m2|m²|m3|m³)\b"
    )
    medidas = re.findall(padrao_medida, texto)
    return medidas

def converter_numero(valor: str) -> float | None:
    valor = valor.strip()

    # Identifica formatos potencialmente ambíguos
    if re.fullmatch(r"\d{1,3}[.,]\d{3}", valor):
        return None

    # Aceita inteiros e decimais simples
    if re.fullmatch(r"\d+(?:[.,]\d+)?", valor):
        return float(valor.replace(",", "."))

    return None

def converter_medida(valor:str, unidade:str)->tuple[float, str]|None:
    valor = converter_numero(valor)
    if valor is None:
        return None
    unidade = normalizar_unidade_medida(unidade)
    if unidade in CONVERSAO_MEDIDAS:
        nova_unidade = CONVERSAO_MEDIDAS[unidade][0]
        novo_valor = valor*CONVERSAO_MEDIDAS[unidade][1]
        return (novo_valor, nova_unidade)
    return None

def padronizar_medidas(medidas: list[tuple[str, str]]) -> list[tuple[float, str] | None]:
    resultado = []
    for valor, unidade in medidas:
        resultado.append(converter_medida(valor, unidade))
    return resultado

def comparar_medidas(texto1:str, texto2:str)->str:
    medida1 = padronizar_medidas(extrair_medidas(texto1))
    medida2 = padronizar_medidas(extrair_medidas(texto2))
    if all(medida1) and all(medida2) and bool(medida1) and bool(medida2) and len(medida1) == len(medida2):
        for tupla1, tupla2 in zip(medida1,medida2):
            if tupla1[1] != tupla2[1]:
                return "indeterminado"
        for tupla1, tupla2 in zip(medida1,medida2):
            if not math.isclose(tupla1[0], tupla2[0]):
                return "diferentes"
        return "iguais"
            
    return "indeterminado"

FATOR_MONETARIO = 10_000
MAX_INT64 = (1 << 63) - 1
MIN_INT64 = -(1 << 63)


def converter_valor_escalado(valor: str | None) -> int | None:
    if valor is None:
        return None

    decimal_valor = Decimal(valor)

    if not decimal_valor.is_finite():
        raise ValueError("Valor monetário não finito")

    resultado = decimal_valor * FATOR_MONETARIO

    if resultado != resultado.to_integral_value():
        raise ValueError("Perda de precisão na representação decimal")

    if not MIN_INT64 <= resultado <= MAX_INT64:
        raise ValueError("Valor fora dos limites de 64 bits")

    return int(resultado)

def recuperar_valor_original(valor: int | None) -> Decimal | None:
    if valor is None:
        return None

    if not MIN_INT64 <= valor <= MAX_INT64:
        raise ValueError("Valor fora dos limites de 64 bits")

    return Decimal(valor) / FATOR_MONETARIO

