"""Testes dos leitores de entrada de interface/menu.py, com o teclado simulado."""

import unittest
from unittest import mock

from interface import menu


def digitando(*respostas: str):
    """Faz `input` devolver as respostas na ordem, como se o jogador as digitasse."""
    return mock.patch("builtins.input", side_effect=list(respostas))


class TestLerInteiro(unittest.TestCase):

    def ler(self, *respostas: str) -> tuple[int, int]:
        """Devolve (valor lido, quantas mensagens de erro foram mostradas)."""
        with digitando(*respostas), mock.patch("builtins.print") as mostrar:
            valor = menu.ler_inteiro("seed: ", 0, 999999, 2042)
        return valor, mostrar.call_count

    def test_numero_valido(self):
        self.assertEqual(self.ler("7"), (7, 0))
        self.assertEqual(self.ler("  42  "), (42, 0))
        self.assertEqual(self.ler("0"), (0, 0))
        self.assertEqual(self.ler("999999"), (999999, 0))

    def test_enter_devolve_o_padrao(self):
        self.assertEqual(self.ler(""), (2042, 0))
        self.assertEqual(self.ler("   "), (2042, 0))

    def test_entrada_que_nao_e_numero_e_recusada_e_a_pergunta_se_repete(self):
        for lixo in ("abc", "1.5", "²", "½", "1e3", "0x1", "1 1", "é", "-", "x" * 400):
            with self.subTest(entrada=lixo):
                self.assertEqual(self.ler(lixo, "5"), (5, 1))

    def test_numero_fora_da_faixa_e_recusado(self):
        self.assertEqual(self.ler("-1", "1000000", "3"), (3, 2))

    def test_varias_entradas_ruins_seguidas(self):
        self.assertEqual(self.ler("a", "²", "-9", "", ), (2042, 3))


class TestLerOpcao(unittest.TestCase):

    def ler(self, *respostas: str) -> tuple[str, int]:
        with digitando(*respostas), mock.patch("builtins.print") as mostrar:
            valor = menu.ler_opcao("> ", ["1", "2", "d", "0"])
        return valor, mostrar.call_count

    def test_opcao_valida(self):
        self.assertEqual(self.ler("2"), ("2", 0))
        self.assertEqual(self.ler(" 0 "), ("0", 0))

    def test_letra_maiuscula_vale_como_minuscula(self):
        self.assertEqual(self.ler("D"), ("d", 0))

    def test_opcao_invalida_repete_a_pergunta(self):
        self.assertEqual(self.ler("9", "", "abc", "²", "1 2", "1"), ("1", 5))

    def test_fim_da_entrada_sobe_para_o_main_encerrar_a_partida(self):
        with mock.patch("builtins.input", side_effect=EOFError), mock.patch("builtins.print"):
            with self.assertRaises(EOFError):
                menu.ler_opcao("> ", ["1"])


class TestEscolherItem(unittest.TestCase):

    def test_devolve_o_indice_a_partir_de_zero(self):
        with digitando("5", "2"), mock.patch("builtins.print"):
            self.assertEqual(menu.escolher_item("Algoritmo:", ["Bubble", "Merge", "Quick"]), 1)


if __name__ == "__main__":
    unittest.main()
