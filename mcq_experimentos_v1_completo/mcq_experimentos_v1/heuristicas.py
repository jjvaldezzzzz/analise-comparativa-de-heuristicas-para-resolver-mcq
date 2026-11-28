"""Heurísticas pré-especificadas. Entrada: somente alternativas; saída: índice 0-based."""
from collections.abc import Sequence
import random
import re
import unicodedata

TERMOS_ABSOLUTOS = frozenset({'sempre', 'nunca', 'todos', 'nenhum'})
TOKEN = re.compile(r'[^\W_]+', re.UNICODE)
METODOS = ('H0', 'H1', 'H2', 'H3', 'H4', 'H5')


def estatisticas(texto: str) -> tuple[int, bool]:
    """Tokens alfanuméricos Unicode; mantém negações e acentos; sem stemming."""
    texto = unicodedata.normalize('NFC', texto).casefold()
    comprimento = 0
    absoluto = False
    for m in TOKEN.finditer(texto):
        comprimento += 1
        if m.group() in TERMOS_ABSOLUTOS:
            absoluto = True
    return comprimento, absoluto


def _maximos(indices, valores):
    melhor = None
    empatados = []
    for i, valor in zip(indices, valores):
        if melhor is None or valor > melhor:
            melhor, empatados = valor, [i]
        elif valor == melhor:
            empatados.append(i)
    return empatados


def _escore(comprimento: int, absoluto: bool, maior: int) -> int:
    # Equivalente a comprimento/maior - 0.5*absoluto, se maior > 0.
    # Usamos inteiros para não introduzir erros de empate em ponto flutuante.
    return 2 * comprimento - max(1, maior) * int(absoluto)


def candidatos(metodo: str, alternativas: Sequence[str]) -> list[int]:
    """Conjunto de vencedores possíveis, para probabilidade exata no desempate.

    H5 tem o mesmo conjunto de vencedores de H4 porque o escore é fixo.
    Não usar esta função para cronometrar a eliminação iterativa de H5.
    """
    k = len(alternativas)
    if k == 0:
        raise ValueError('É necessária pelo menos uma alternativa.')
    if metodo not in METODOS:
        raise ValueError(f'Método desconhecido: {metodo}')
    indices = list(range(k))
    if metodo == 'H0':
        return indices
    stats = [estatisticas(a) for a in alternativas]
    if metodo == 'H1':
        return _maximos(indices, (n for n, _ in stats))
    if metodo in ('H2', 'H3'):
        livres = [i for i, (_, abs_) in enumerate(stats) if not abs_]
        elegiveis = livres or indices
        if metodo == 'H2':
            return elegiveis
        return _maximos(elegiveis, (stats[i][0] for i in elegiveis))
    maior = max(n for n, _ in stats)
    return _maximos(indices, (_escore(n, abs_, maior) for n, abs_ in stats))


def _eliminacao(alternativas: Sequence[str], rng: random.Random) -> int:
    """H5: recalcula estatísticas a cada rodada; normalizador original fixo."""
    maior = max(estatisticas(a)[0] for a in alternativas)
    restantes = list(range(len(alternativas)))
    while len(restantes) > 1:
        piores = _maximos(restantes, (-_escore(*estatisticas(alternativas[i]), maior)
                                        for i in restantes))
        restantes.remove(rng.choice(piores))
    return restantes[0]


def escolher(metodo: str, alternativas: Sequence[str], rng: random.Random) -> int:
    """Apenas as alternativas são visíveis à heurística; RNG explícito."""
    if not alternativas:
        raise ValueError('É necessária pelo menos uma alternativa.')
    if metodo == 'H0':
        return rng.randrange(len(alternativas))
    if metodo == 'H5':
        return _eliminacao(alternativas, rng)
    return rng.choice(candidatos(metodo, alternativas))


def probabilidade_acerto(metodo: str, alternativas: Sequence[str], correto: int) -> float:
    """Função de avaliação externa: não participa da escolha da heurística."""
    if not 0 <= correto < len(alternativas):
        raise ValueError('Índice do gabarito inválido.')
    possiveis = candidatos(metodo, alternativas)
    return 1 / len(possiveis) if correto in possiveis else 0.0
