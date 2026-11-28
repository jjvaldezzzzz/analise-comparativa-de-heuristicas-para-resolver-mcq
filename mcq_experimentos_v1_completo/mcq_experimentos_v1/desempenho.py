"""Tempo, pico de memória e contagem de varreduras (medidos separadamente)."""
import argparse, random, time, gc, tracemalloc, statistics
from pathlib import Path
from unittest.mock import patch
import heuristicas as h
from gerar_instancias import configuracoes, lote
from comum import SAIDA, SEED, ambiente, csv_out, json_out

def executar_lote(m, batch, rng):
    for ops in batch: h.escolher(m,ops,rng)

def contar(m,batch,seed):
    original=h.estatisticas; chamadas=chars=tokens=0
    def observar(s):
        nonlocal chamadas,chars,tokens
        a=original(s); chamadas+=1; chars+=len(s); tokens+=a[0]; return a
    with patch.object(h,'estatisticas',observar): executar_lote(m,batch,random.Random(seed))
    return chamadas,chars,tokens

def executar(out=SAIDA,repeticoes=12):
    if repeticoes<10: raise ValueError('Mínimo 10 repetições')
    linhas=[]; configs=list(configuracoes()); rng_ordem=random.Random(SEED); gc.collect()
    for rep in range(repeticoes):
        jobs=[(i,m) for i in range(len(configs)) for m in h.METODOS]; rng_ordem.shuffle(jobs)
        batches={i:lote(k,t,n,SEED+rep*100000+i*1000) for i,(_,_,k,t,n) in enumerate(configs)}
        for i,m in jobs:
            eixo,tam,k,t,n=configs[i]; batch=batches[i]; seed=SEED+rep*100000+i*1000
            L=sum(len(s) for ops in batch for s in ops); r=random.Random(seed)
            executar_lote(m,batch,r) # warmup
            t0=time.perf_counter_ns(); executar_lote(m,batch,r); piloto=max(1,time.perf_counter_ns()-t0)
            loops=max(1,min(4000,2_000_000//piloto))
            r=random.Random(seed); gc_on=gc.isenabled(); gc.disable()
            try:
                t0=time.perf_counter_ns()
                for _ in range(loops): executar_lote(m,batch,r)
                elapsed=time.perf_counter_ns()-t0
            finally:
                if gc_on: gc.enable()
            r=random.Random(seed); tracemalloc.start()
            try:
                executar_lote(m,batch,r); _,pico=tracemalloc.get_traced_memory()
            finally: tracemalloc.stop()
            chamadas,chars,tokens=contar(m,batch,seed)
            linhas.append(dict(eixo=eixo,tamanho=tam,k=k,tokens_por_alternativa=t,n_questoes=n,L_total=L,metodo=m,repeticao=rep,seed=seed,loops=loops,tempo_ns=elapsed/loops,pico_bytes=pico,varreduras_alternativas=chamadas,caracteres_varridos=chars,tokens_varridos=tokens))
        print(f'Desempenho: repetição {rep+1}/{repeticoes}',flush=True)
    csv_out(out/'desempenho_bruto.csv',linhas)
    resumo=[]
    for eixo,tam,k,t,n in configs:
        for m in h.METODOS:
            a=[x for x in linhas if x['eixo']==eixo and x['tamanho']==tam and x['metodo']==m]; tempos=[x['tempo_ns'] for x in a]; med=statistics.median(tempos)
            resumo.append(dict(eixo=eixo,tamanho=tam,k=k,tokens_por_alternativa=t,n_questoes=n,L_medio=statistics.mean(x['L_total'] for x in a),metodo=m,repeticoes=len(a),tempo_mediana_ns=med,tempo_media_ns=statistics.mean(tempos),tempo_dp_ns=statistics.stdev(tempos),tempo_q1_ns=statistics.quantiles(tempos,n=4,method='inclusive')[0],tempo_q3_ns=statistics.quantiles(tempos,n=4,method='inclusive')[2],pico_mediana_bytes=statistics.median(x['pico_bytes'] for x in a),varreduras_mediana=statistics.median(x['varreduras_alternativas'] for x in a),caracteres_varridos_mediana=statistics.median(x['caracteres_varridos'] for x in a),tokens_varridos_mediana=statistics.median(x['tokens_varridos'] for x in a)))
    csv_out(out/'desempenho_resumo.csv',resumo); json_out(out/'ambiente.json',dict(**ambiente(),repeticoes=repeticoes,alvo_bloco_ns=2000000,tempo='por lote, sem geração, I/O, instrumentação ou criação RNG; inclui loop Python',memoria='pico de alocações Python durante uma execução do lote; não RSS; RNG e entrada pré-alocados',operacoes='chamadas de estatisticas e caracteres/tokens de entrada examinados; não contagem de todas as instruções',instancias='semente por repetição/configuração; mesmos lotes entre métodos'))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--saida',type=Path,default=SAIDA); p.add_argument('--repeticoes',type=int,default=12); a=p.parse_args(); executar(a.saida,a.repeticoes)
