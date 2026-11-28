"""Pipeline integral: validação, acurácia, benchmark isolado e gráficos."""
import subprocess, sys
from comum import BASE
if __name__=='__main__':
    for args in [['-m','unittest','discover','-s','tests','-v'],['acuracia.py'],['desempenho.py'],['analisar.py']]:
        subprocess.run([sys.executable,*args],cwd=BASE,check=True)
