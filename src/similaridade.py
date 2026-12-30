from rapidfuzz.distance import Levenshtein
from src import normalizacao
import pandas as pd
from itertools import combinations

def similaridade_levenshtein(texto1: str, texto2: str) -> float:
    texto1_normalizado = normalizacao.normalizar_texto(texto1)
    texto2_normalizado = normalizacao.normalizar_texto(texto2)
    similaridade = Levenshtein.normalized_similarity(texto1_normalizado, texto2_normalizado)
    return similaridade

def similaridade_jaccard(texto1: str, texto2: str) -> float:
    texto1_tokesn = set(normalizacao.tokenizar(texto1))
    texto2_tokens = set(normalizacao.tokenizar(texto2))
    uniao = texto1_tokesn.union(texto2_tokens)
    intersecao = texto1_tokesn.intersection(texto2_tokens)
    return len(intersecao) / len(uniao) if len(uniao) > 0 else 0.0

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def matriz_tfidf(descricoes: list[str]) -> pd.DataFrame:
    vectorizer = TfidfVectorizer(
        tokenizer=str.split,
        token_pattern=None
    )
    matriz = vectorizer.fit_transform(descricoes)
    nomes = vectorizer.get_feature_names_out()
    return pd.DataFrame(matriz.toarray(), columns=nomes, index=descricoes)
def matriz_similaridade(descricoes: list[str], descricao_comparar: list[str]|None = None,
                        analyzer: str = "word", ngram_range: tuple[int, int] = (1, 1)) -> pd.DataFrame:
    vectorizer = TfidfVectorizer(
        tokenizer=str.split,
        analyzer=analyzer,
        ngram_range=ngram_range,
        token_pattern=None
    ) 
    matriz = vectorizer.fit_transform(descricoes)
    if descricao_comparar is not None:
        matriz_comparar = vectorizer.transform(descricao_comparar)
        similaridade = cosine_similarity(matriz_comparar, matriz)
        return pd.DataFrame(similaridade, index=descricao_comparar, columns=descricoes)
    similaridade = cosine_similarity(matriz)
    return pd.DataFrame(similaridade, index=descricoes, columns=descricoes)

def comparar_par(texto1: str, texto2: str, alpha: float = 0.5) -> dict[str, str|float]:
    dicionario = {}
    levenshtein = similaridade_levenshtein(texto1, texto2)
    jaccard = similaridade_jaccard(texto1, texto2)
    similaridade_textual = levenshtein*(1-alpha) + jaccard*alpha
    comparacao_medidas = normalizacao.comparar_medidas(texto1, texto2)
    dicionario["descricao1"] = texto1
    dicionario["descricao2"] = texto2
    dicionario["levenshtein"] = levenshtein
    dicionario["jaccard"] = jaccard
    dicionario["similaridade_textual"] = similaridade_textual
    dicionario["comparacao_medidas"] = comparacao_medidas
    return dicionario

