"""Pipeline integral, com diretório isolado para preservar resultados publicados."""
import argparse
from datetime import datetime, timezone
from pathlib import Path
import subprocess
import sys
from comum import BASE, DATASET, verificar_hash


def comandos(dataset, saida, repeticoes_acuracia, bootstrap, repeticoes_tempo):
    return [
        ['-m', 'unittest', 'discover', '-s', 'tests', '-v'],
        ['acuracia.py', '--dataset', str(dataset), '--saida', str(saida),
         '--repeticoes', str(repeticoes_acuracia), '--bootstrap', str(bootstrap)],
        ['desempenho.py', '--saida', str(saida), '--repeticoes', str(repeticoes_tempo)],
        ['analisar.py', '--saida', str(saida)],
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset', type=Path, default=DATASET)
    parser.add_argument('--saida', type=Path, help='Diretório novo ou vazio; padrão: execucoes/<UTC>')
    parser.add_argument('--repeticoes-acuracia', type=int, default=30)
    parser.add_argument('--bootstrap', type=int, default=5000)
    parser.add_argument('--repeticoes-tempo', type=int, default=12)
    args = parser.parse_args()
    if args.repeticoes_tempo < 10 or args.repeticoes_acuracia < 1 or args.bootstrap < 1:
        parser.error('Use pelo menos 10 repetições de tempo e valores positivos para acurácia/bootstrap.')
    dataset = args.dataset.resolve()
    verificar_hash(dataset)
    saida = (args.saida or BASE / 'execucoes' / datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')).resolve()
    if saida.exists() and (not saida.is_dir() or any(saida.iterdir())):
        parser.error(f'Destino não está vazio: {saida}. Escolha outro para preservar os resultados.')
    saida.mkdir(parents=True, exist_ok=True)
    print(f'Resultados em: {saida}', flush=True)
    for cmd in comandos(dataset, saida, args.repeticoes_acuracia, args.bootstrap, args.repeticoes_tempo):
        subprocess.run([sys.executable, *cmd], cwd=BASE, check=True)


if __name__ == '__main__':
    main()
