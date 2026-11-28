"""Gera alternativas artificiais de carga, sem perguntas nem gabaritos."""
import random, argparse, json
from comum import SEED
VOCAB=('sistema','dados','rede','processo','memória','algoritmo','estrutura','arquivo','controle','execução','modelo','entrada','saída','valor','tempo','recurso','conjunto','função','tarefa','resultado','sempre','nunca','todos','nenhum')
# Comprimento em tokens fixado por alternativa. Variação textual sem casos especiais
# gerados a partir das questões reais. Instâncias não são itens do corpus.
def gerar(k, tokens, seed):
    if min(k,tokens)<1: raise ValueError('Tamanhos positivos')
    r=random.Random(seed)
    return tuple(' '.join(r.choices(VOCAB,k=tokens)) for _ in range(k))

def configuracoes():
    for k in (4,8,16,32,64,128): yield 'k',k,k,16,1
    for t in (8,16,32,64,128,256): yield 'L',t,5,t,1
    for n in (1,2,4,8,16,32): yield 'lote',n,5,16,n

def lote(k,t,n,seed): return [gerar(k,t,seed+i) for i in range(n)]
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--k',type=int,default=5); p.add_argument('--tokens',type=int,default=16); p.add_argument('--n',type=int,default=1); p.add_argument('--seed',type=int,default=SEED); a=p.parse_args(); print(json.dumps(lote(a.k,a.tokens,a.n,a.seed),ensure_ascii=False))
