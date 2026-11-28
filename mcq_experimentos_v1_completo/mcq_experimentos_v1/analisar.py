"""Ajustes descritivos de curvas e gráficos reproduzíveis dos CSVs."""
import argparse, csv
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from comum import SAIDA, csv_out
from heuristicas import METODOS

def ler(p):
    with p.open(encoding='utf-8',newline='') as f: return list(csv.DictReader(f))

def modelo(x,nome):
    if nome=='constante': return np.ones_like(x)
    if nome=='linear': return x
    if nome=='n_log_n': return x*np.log2(x)
    if nome=='quadratica': return x*x
    raise ValueError(nome)

def ajuste(x,y,nome):
    z=modelo(x,nome)
    if nome=='constante': a,b=float(np.mean(y)),0.
    else:
        a,b=np.linalg.lstsq(np.column_stack([np.ones(len(z)),z]),y,rcond=None)[0]
        # Coeficientes não negativos: avaliar também fronteiras da solução.
        c=[(max(0.,float(np.mean(y))),0.),(0.,max(0.,float(z@y/(z@z))))]
        if min(a,b)>=0: c.append((float(a),float(b)))
        a,b=min(c,key=lambda ab:np.sum((y-ab[0]-ab[1]*z)**2))
    pred=a+b*z; sse=float(np.sum((y-pred)**2)); sst=float(np.sum((y-y.mean())**2))
    return a,b,pred,float(np.sqrt(sse/len(y))), (1-sse/sst if sst else (1. if not sse else 0.))

def salvar(fig,p):
    fig.tight_layout(); fig.savefig(p.with_suffix('.png'),dpi=180,bbox_inches='tight'); fig.savefig(p.with_suffix('.svg'),bbox_inches='tight'); plt.close(fig)

def executar(out=SAIDA):
    r=ler(out/'desempenho_resumo.csv'); acc=ler(out/'acuracia_resumo.csv'); figuras=out/'figuras'; figuras.mkdir(exist_ok=True); fits=[]; ratios=[]
    for eixo in ('k','L','lote'):
        fig,ax=plt.subplots(figsize=(8,5)); fig2,ax2=plt.subplots(figsize=(8,5)); fig3,ax3=plt.subplots(figsize=(8,5)); fig4,ax4=plt.subplots(figsize=(8,5))
        for m in METODOS:
            a=sorted([v for v in r if v['eixo']==eixo and v['metodo']==m],key=lambda v:int(v['tamanho'])); x=np.array([float(v['L_medio'] if eixo=='L' else v['tamanho']) for v in a]); y=np.array([float(v['tempo_mediana_ns']) for v in a]); q1=np.array([float(v['tempo_q1_ns']) for v in a]); q3=np.array([float(v['tempo_q3_ns']) for v in a]); mem=np.array([float(v['pico_mediana_bytes']) for v in a]); op=np.array([float(v['varreduras_mediana']) for v in a]);
            esperado='linear' if eixo=='lote' or m!='H0' else 'constante'
            if eixo=='k' and m=='H5': esperado='quadratica'
            candidatos=[]
            for nome in ('constante','linear','n_log_n','quadratica'):
                intercepto,coef,pred,rmse,r2=ajuste(x,y,nome)
                candidatos.append(dict(eixo=eixo,metodo=m,modelo=nome,intercepto_ns=intercepto,coeficiente=coef,rmse_ns=rmse,rmse_relativo=rmse/y.mean(),r2=r2,esperado=nome==esperado))
            best=min(candidatos,key=lambda v:v['rmse_ns'])['modelo']
            slope=float(np.polyfit(np.log(x),np.log(y),1)[0])
            for c in candidatos: fits.append(dict(**c,melhor_rmse=c['modelo']==best,inclinacao_loglog=slope))
            _,_,pred,_,_=ajuste(x,y,esperado)
            line=ax.plot(x,y/1000,marker='o',label=m)[0]; ax.fill_between(x,q1/1000,q3/1000,color=line.get_color(),alpha=.12)
            l=ax2.plot(x,y/1000,marker='o',label=m)[0]; ax2.plot(x,pred/1000,linestyle='--',color=l.get_color()); ax3.plot(x,mem,marker='o',label=m); ax4.plot(x,op,marker='o',label=m)
            for i in range(1,len(x)): ratios.append(dict(eixo=eixo,metodo=m,x_anterior=x[i-1],x_atual=x[i],razao_tamanho=x[i]/x[i-1],razao_tempo=y[i]/y[i-1]))
        label={'k':'Número de alternativas (k)','L':'Caracteres totais médios (L)','lote':'Número de questões no lote'}[eixo]
        for aa in (ax,ax2,ax3,ax4): aa.set_xlabel(label); aa.legend(ncol=3); aa.grid(alpha=.25); aa.set_xscale('log',base=2)
        for aa in (ax,ax2): aa.set_yscale('log'); aa.set_ylabel('Tempo por lote (µs)')
        ax.set_title('Tempo mediano e intervalo interquartil'); ax2.set_title('Tempo observado e ajuste teórico (tracejado)'); ax3.set_ylabel('Pico mediano de alocação Python (bytes)'); ax3.set_yscale('log'); ax4.set_ylabel('Número de varreduras de alternativas'); ax4.set_yscale('symlog',linthresh=1)
        for f,n in [(fig,'tempo'),(fig2,'ajuste'),(fig3,'memoria'),(fig4,'operacoes')]: salvar(f,figuras/f'{n}_{eixo}')
    csv_out(out/'ajustes_curvas.csv',fits); csv_out(out/'razoes_tempos.csv',ratios)
    for campo,nome,grps in [('origem','acuracia_origem',['institucional','ia']),('fonte','acuracia_fonte',['POSCOMP','ENADE','Gemini','Claude'])]:
        fig,ax=plt.subplots(figsize=(9,5)); x=np.arange(len(METODOS)); width=.8/len(grps)
        for i,g in enumerate(grps):
            a=[next(v for v in acc if v['grupo']==campo and v['valor']==g and v['metodo']==m) for m in METODOS]; y=np.array([float(v['acuracia'])*100 for v in a]); lo=np.array([float(v['ic95_inf'])*100 for v in a]); hi=np.array([float(v['ic95_sup'])*100 for v in a]); ax.bar(x+(i-(len(grps)-1)/2)*width,y,width,label=g,yerr=np.maximum(0,[y-lo,hi-y]),capsize=2)
        ax.axhline(20,linestyle='--',color='gray',label='Baseline 20%'); ax.set_xticks(x,METODOS); ax.set_ylim(0,100); ax.set_ylabel('Acurácia esperada (%)'); ax.legend(); ax.grid(axis='y',alpha=.2); salvar(fig,figuras/nome)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--saida',type=Path,default=SAIDA); a=p.parse_args(); executar(a.saida)
