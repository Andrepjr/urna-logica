"""Testes do ponto de entrada: `python main.py` e `python -m metricas.benchmark` na linha de comando."""

import os
import subprocess
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def rodar(argumentos: list[str], entrada: str = "") -> tuple[int, str]:
    """Executa o comando na raiz do projeto e devolve (código de saída, tudo o que foi escrito)."""
    execucao = subprocess.run(
        [sys.executable, *argumentos], cwd=RAIZ, input=entrada, capture_output=True, text=True,
        encoding="utf-8", timeout=60, env=dict(os.environ, PYTHONIOENCODING="utf-8"),
    )
    return execucao.returncode, execucao.stdout + execucao.stderr


class TestTerminal(unittest.TestCase):

    def test_abre_o_menu_e_sai(self):
        codigo, saida = rodar(["main.py"], "\n0\n")
        self.assertEqual(codigo, 0)
        self.assertIn("[seed 2042]", saida)
        for entrada_do_menu in ("1. Jogar", "2. Resolver", "3. Instruções", "4. Resultados", "0. Sair"):
            self.assertIn(entrada_do_menu, saida)

    def test_seed_pela_linha_de_comando(self):
        codigo, saida = rodar(["main.py", "--seed", "5"], "0\n")
        self.assertEqual(codigo, 0)
        self.assertIn("[seed 5]", saida)

    def test_entrada_que_acaba_no_meio_encerra_sem_erro(self):
        codigo, saida = rodar(["main.py"], "\n1\n2\n")
        self.assertEqual(codigo, 0)
        self.assertIn("Partida encerrada.", saida)
        self.assertNotIn("Traceback", saida)

    def test_lixo_no_lugar_da_seed_e_das_opcoes_nao_derruba_o_jogo(self):
        codigo, saida = rodar(["main.py"], "²\nabc\n-3\n7\n9\nx\n²\n0\n")
        self.assertEqual(codigo, 0)
        self.assertNotIn("Traceback", saida)
        self.assertIn("[seed 7]", saida)
        self.assertIn("Valor inválido", saida)
        self.assertIn("Opção inválida", saida)


class TestArgumentosInvalidos(unittest.TestCase):

    def test_argumento_invalido_e_recusado_com_mensagem(self):
        casos = [["--seed", "abc"], ["--seed", "-5"], ["--seed", "9999999"], ["--porta", "abc"],
                 ["--web", "--porta", "99999"], ["--web", "--porta", "-1"], ["--nada"]]
        for argumentos in casos:
            with self.subTest(argumentos=argumentos):
                codigo, saida = rodar(["main.py", *argumentos], "0\n")
                self.assertNotEqual(codigo, 0)
                self.assertNotIn("Traceback", saida)

    def test_ajuda_lista_as_opcoes(self):
        codigo, saida = rodar(["main.py", "--help"])
        self.assertEqual(codigo, 0)
        for opcao in ("--web", "--seed", "--porta"):
            self.assertIn(opcao, saida)

    def test_benchmark_recusa_seed_que_nao_e_numero(self):
        codigo, saida = rodar(["-m", "metricas.benchmark", "abc"])
        self.assertNotEqual(codigo, 0)
        self.assertNotIn("Traceback", saida)
        self.assertIn("seed", saida)


if __name__ == "__main__":
    unittest.main()
