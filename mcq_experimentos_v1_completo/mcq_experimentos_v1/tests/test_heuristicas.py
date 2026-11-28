import random
import unittest
from heuristicas import METODOS, candidatos, escolher, estatisticas, probabilidade_acerto


class TestHeuristicas(unittest.TestCase):
    def test_tokenizacao(self):
        self.assertEqual(estatisticas('NUNCA, não! todos os itens.'), (5, True))
        self.assertEqual(estatisticas('semanalmente, contudo'), (2, False))
        self.assertEqual(estatisticas('sempremente'), (1, False))

    def test_regras(self):
        a = ['sempre uma frase muito extensa', 'um termo', 'uma opção clara']
        self.assertEqual(candidatos('H0', a), [0, 1, 2])
        self.assertEqual(candidatos('H1', a), [0])
        self.assertEqual(candidatos('H2', a), [1, 2])
        self.assertEqual(candidatos('H3', a), [2])
        self.assertEqual(candidatos('H4', a), [2])
        self.assertEqual(candidatos('H5', a), [2])

    def test_fallback(self):
        a = ['nunca', 'sempre duas palavras', 'todos']
        self.assertEqual(candidatos('H2', a), [0, 1, 2])
        self.assertEqual(candidatos('H3', a), [1])

    def test_empates(self):
        a = ['um termo', 'outro termo', 'palavra']
        self.assertEqual(candidatos('H4', a), [0, 1])
        self.assertEqual(probabilidade_acerto('H5', a, 1), 0.5)
        self.assertEqual(probabilidade_acerto('H1', a, 2), 0.0)
        for seed in range(50):
            self.assertIn(escolher('H5', a, random.Random(seed)), [0, 1])

    def test_reprodutibilidade(self):
        a = ['um', 'dois', 'três']
        for metodo in METODOS:
            x, y = random.Random(42), random.Random(42)
            self.assertEqual([escolher(metodo, a, x) for _ in range(10)],
                             [escolher(metodo, a, y) for _ in range(10)])

    def test_tamanho_variavel_e_vazio(self):
        for metodo in METODOS:
            self.assertEqual(escolher(metodo, ['termo'], random.Random(1)), 0)
            with self.assertRaises(ValueError):
                escolher(metodo, [], random.Random(1))

    def test_h4_h5_mesmos_vencedores(self):
        a = ['sempre um texto extremamente longo e com várias palavras', 'termo', 'outro termo']
        self.assertEqual(candidatos('H4', a), [0])
        for seed in range(10):
            self.assertEqual(escolher('H5', a, random.Random(seed)), 0)


if __name__ == '__main__':
    unittest.main()
