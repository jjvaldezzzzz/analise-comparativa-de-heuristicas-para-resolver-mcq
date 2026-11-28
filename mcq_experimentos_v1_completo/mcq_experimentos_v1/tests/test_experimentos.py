import random, unittest
from acuracia import permutar
from gerar_instancias import gerar, lote, configuracoes
from desempenho import contar
from heuristicas import METODOS, candidatos, estatisticas
from comum import DATASET, verificar_hash
from dados import carregar, validar

class TestExperimentos(unittest.TestCase):
    def test_hash_cotas(self):
        verificar_hash(DATASET); validar(carregar(DATASET))
    def test_permutacao(self):
        a=('um termo','sempre outra palavra','três termos distintos','não'); y=2
        for seed in range(20):
            b,z=permutar(a,y,random.Random(seed)); self.assertEqual(a[y],b[z])
            for m in METODOS: self.assertEqual({a[i] for i in candidatos(m,a)},{b[i] for i in candidatos(m,b)})
    def test_gerador(self):
        a=gerar(7,12,42); self.assertEqual(a,gerar(7,12,42)); self.assertEqual(len(a),7); self.assertTrue(all(estatisticas(s)[0]==12 for s in a)); self.assertEqual(len(list(configuracoes())),18)
    def test_operacoes(self):
        for k in (1,4,8):
            b=lote(k,3,1,42); self.assertEqual(contar('H0',b,42)[0],0); self.assertEqual(contar('H1',b,42)[0],k)
            self.assertEqual(contar('H5',b,42)[0],k+sum(range(2,k+1)))
if __name__=='__main__': unittest.main()
