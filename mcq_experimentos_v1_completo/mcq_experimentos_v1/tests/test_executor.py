from pathlib import Path
import unittest
from mcq_experimentos_v1_completo.mcq_experimentos_v1.executar import comandos


class TestExecutor(unittest.TestCase):
    def test_diretorio_compartilhado(self):
        destino = Path('execucoes/teste')
        cmds = comandos(Path('dados/corpus.csv'), destino, 30, 5000, 12)
        self.assertEqual(len(cmds), 4)
        for cmd in cmds[1:]:
            self.assertEqual(cmd[cmd.index('--saida') + 1], str(destino))
        self.assertEqual(cmds[1][cmds[1].index('--dataset') + 1], str(Path('dados/corpus.csv')))
        self.assertIn('5000', cmds[1])
        self.assertIn('12', cmds[2])
