"""Leitura e conferência estrutural do CSV; não executa heurísticas."""
from collections import Counter
from pathlib import Path
import argparse
import csv

LETRAS = 'ABCDE'
COTAS = {
    'Análise e Complexidade de Algoritmos': 18,
    'Arquitetura de Computadores': 5,
    'Banco de Dados': 7,
    'Engenharia de Software': 9,
    'Estruturas de Dados': 10,
    'Linguagens Formais e Compiladores': 9,
    'Redes de Computadores': 13,
    'Sistemas Distribuídos e Paralelos': 14,
    'Sistemas Operacionais': 13,
    'Teoria da Computabilidade': 2,
}


def carregar(caminho: str | Path) -> list[dict]:
    with open(caminho, encoding='utf-8-sig', newline='') as f:
        leitor = csv.DictReader(f)
        obrigatorios = {'id', 'origem', 'fonte', 'disciplina', 'enunciado', 'gabarito', *LETRAS}
        faltando = obrigatorios - set(leitor.fieldnames or [])
        if faltando:
            raise ValueError(f'Colunas ausentes: {sorted(faltando)}')
        return list(leitor)


def alternativas(item: dict) -> tuple[str, ...]:
    return tuple(item[letra] for letra in LETRAS)


def validar(itens: list[dict]) -> None:
    ids = set()
    cotas = Counter()
    for item in itens:
        id_ = item['id']
        if not id_.strip() or id_ in ids:
            raise ValueError(f'ID vazio ou duplicado: {id_!r}')
        ids.add(id_)
        opcoes = alternativas(item)
        if any(not x.strip() for x in opcoes) or len(set(x.strip() for x in opcoes)) != 5:
            raise ValueError(f'Alternativas vazias ou repetidas: {id_}')
        if not item['enunciado'].strip() or item['gabarito'] not in tuple(LETRAS):
            raise ValueError(f'Enunciado ou gabarito inválido: {id_}')
        if item['origem'] == 'institucional' and item['fonte'] in ('ENADE', 'POSCOMP'):
            grupo = 'institucional'
        elif item['origem'] == 'ia' and item['fonte'] in ('Claude', 'Gemini'):
            grupo = item['fonte']
        else:
            raise ValueError(f'Origem inválida: {id_}')
        cotas[grupo, item['disciplina']] += 1
    esperado = Counter({(g, d): n * (2 if g == 'institucional' else 1)
                        for g in ('institucional', 'Claude', 'Gemini') for d, n in COTAS.items()})
    if cotas != esperado:
        raise ValueError(f'Cotas divergentes. Faltas: {esperado - cotas}; excessos: {cotas - esperado}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv')
    args = parser.parse_args()
    itens = carregar(args.csv)
    validar(itens)
    print(f'{len(itens)} questões: estrutura e cotas conferidas. Não é validação conceitual.')
    print(dict(Counter(x['fonte'] for x in itens)))
