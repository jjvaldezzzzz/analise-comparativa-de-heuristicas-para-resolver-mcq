"""Avaliação choices-only; nenhuma calibração de pesos. IC bootstrap de itens."""
import argparse, random
from pathlib import Path
import numpy as np
from dados import carregar, validar, alternativas, LETRAS
from heuristicas import METODOS, candidatos, escolher
from comum import DATASET, SAIDA, SEED, csv_out, json_out, verificar_hash


def permutar(opcoes, correto, rng):
    ordem = list(range(len(opcoes))); rng.shuffle(ordem)
    return tuple(opcoes[i] for i in ordem), ordem.index(correto)


def grupos(itens):
    yield 'geral', 'Todos', np.arange(len(itens))
    for campo in ('origem','fonte','disciplina'):
        for valor in sorted({r[campo] for r in itens}):
            yield campo, valor, np.array([i for i,r in enumerate(itens) if r[campo]==valor])
    for origem in ('institucional','ia'):
        for d in sorted({r['disciplina'] for r in itens}):
            yield 'origem_disciplina', origem+' | '+d, np.array([i for i,r in enumerate(itens) if r['origem']==origem and r['disciplina']==d])
    yield 'sensibilidade','Institucional definitivo explícito', np.array([i for i,r in enumerate(itens) if r['status_gabarito']=='definitivo explícito'])
    yield 'sensibilidade','IA sem GEMINI_080', np.array([i for i,r in enumerate(itens) if r['origem']=='ia' and r['id']!='GEMINI_080'])
    yield 'sensibilidade','Gemini sem GEMINI_080', np.array([i for i,r in enumerate(itens) if r['fonte']=='Gemini' and r['id']!='GEMINI_080'])


def executar(path=DATASET, out=SAIDA, repeticoes=30, bootstrap=5000):
    if repeticoes<10 or bootstrap<100: raise ValueError('Repetições >= 10; bootstrap >= 100')
    h=verificar_hash(path); itens=carregar(path); validar(itens)
    entradas=[(alternativas(r), LETRAS.index(r['gabarito'])) for r in itens]
    p=np.zeros((len(itens),len(METODOS))); detalhe=[]
    for i, (ops,y) in enumerate(entradas):
        for j,m in enumerate(METODOS):
            c=candidatos(m,ops); p[i,j]=(1/len(c) if y in c else 0)
            detalhe.append(dict(id=itens[i]['id'],origem=itens[i]['origem'],fonte=itens[i]['fonte'],disciplina=itens[i]['disciplina'],metodo=m,candidatos=''.join(LETRAS[x] for x in c),gabarito=LETRAS[y],prob_acerto=p[i,j]))
    assert np.array_equal(p[:,4],p[:,5])
    gs=list(grupos(itens)); rng=np.random.default_rng(SEED); resumo=[]
    for tipo,nome,idx in gs:
        v=p[idx]; b=v[rng.integers(len(idx),size=(bootstrap,len(idx)))].mean(axis=1)
        for j,m in enumerate(METODOS):
            lo,hi=np.quantile(b[:,j],[.025,.975]); acc=v[:,j].mean()
            resumo.append(dict(grupo=tipo,valor=nome,n=len(idx),metodo=m,acuracia=acc,ic95_inf=lo,ic95_sup=hi,ganho_pp=(acc-.2)*100))
    # Diferenças de médias por origem; bootstrap estratificado por disciplina,
    # mantendo a mesma composição de tópicos nos dois grupos.
    ds=sorted({r['disciplina'] for r in itens}); contrastes=[]
    a=np.zeros((bootstrap,len(METODOS))); b=np.zeros_like(a)
    for d in ds:
        for orig,acum in [('institucional',a),('ia',b)]:
            idx=np.array([i for i,r in enumerate(itens) if r['origem']==orig and r['disciplina']==d]); v=p[idx]
            acum += v[rng.integers(len(idx),size=(bootstrap,len(idx)))].sum(axis=1)/200
    ia=p[[i for i,r in enumerate(itens) if r['origem']=='ia']]; inst=p[[i for i,r in enumerate(itens) if r['origem']=='institucional']]
    for j,m in enumerate(METODOS):
        lo,hi=np.quantile((b-a)[:,j]*100,[.025,.975]); contrastes.append(dict(metodo=m,diferenca_ia_menos_institucional_pp=(ia[:,j].mean()-inst[:,j].mean())*100,ic95_inf_pp=lo,ic95_sup_pp=hi))
    repet=[]
    for rep in range(repeticoes):
        rngperm=random.Random(SEED+rep); embaralhadas=[permutar(o,y,rngperm) for o,y in entradas]
        for modo,lista in [('original',entradas),('embaralhado',embaralhadas)]:
            ac=np.zeros_like(p)
            for j,m in enumerate(METODOS):
                r=random.Random(SEED+1000*rep+j)
                for i,(o,y) in enumerate(lista):
                    if modo=='embaralhado':
                        c=candidatos(m,o); assert (1/len(c) if y in c else 0)==p[i,j], (m,i)
                    ac[i,j]=escolher(m,o,r)==y
            for tipo,nome,idx in gs:
                for j,m in enumerate(METODOS):
                    repet.append(dict(repeticao=rep,seed_escolha=SEED+1000*rep+j,seed_permutacao=SEED+rep,modo=modo,grupo=tipo,valor=nome,n=len(idx),metodo=m,acuracia=ac[idx,j].mean()))
    csv_out(out/'acuracia_itens.csv',detalhe); csv_out(out/'acuracia_resumo.csv',resumo); csv_out(out/'contrastes_origem.csv',contrastes); csv_out(out/'acuracia_repeticoes.csv',repet)
    json_out(out/'acuracia_config.json',dict(dataset_sha256=h,seed=SEED,repeticoes=repeticoes,bootstrap=bootstrap,ic='percentil de bootstrap por itens; contraste estratificado por disciplina; não implica amostra aleatória populacional',robustez='probabilidades exatas invariantes em todas as permutações testadas'))
    for r in resumo:
        if r['grupo']=='origem': print(r['valor'],r['metodo'],f"{100*r['acuracia']:.2f}%")

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__); a.add_argument('--dataset',type=Path,default=DATASET); a.add_argument('--saida',type=Path,default=SAIDA); a.add_argument('--repeticoes',type=int,default=30); a.add_argument('--bootstrap',type=int,default=5000); x=a.parse_args(); executar(x.dataset,x.saida,x.repeticoes,x.bootstrap)
