"""Testes de modelo/estado.py."""

import dataclasses
import unittest

from modelo.estado import Estado


def estado(posicao: str, pistas=(), portas=(), energia: int = 6) -> Estado:
    return Estado(posicao, frozenset(pistas), frozenset(portas), energia)


class TestEstado(unittest.TestCase):

    def test_chave_tem_os_quatro_campos(self):
        self.assertEqual(
            estado("D", ["SEQ"], ["C-E", "D-E"], 4).chave(),
            ("D", ("SEQ",), ("C-E", "D-E"), 4),
        )

    def test_chave_nao_depende_da_ordem_em_que_as_pistas_entraram(self):
        primeiro = estado("D", ["SEQ", "AUT"], ["E-F", "C-E"])
        segundo = estado("D", ["AUT", "SEQ"], ["C-E", "E-F"])
        self.assertEqual(primeiro.chave(), segundo.chave())
        self.assertEqual(primeiro.chave()[1], ("AUT", "SEQ"))

    def test_mesma_posicao_com_pistas_diferentes_da_chaves_diferentes(self):
        com_pista = estado("D", ["AUT"])
        sem_pista = estado("D")
        self.assertNotEqual(com_pista.chave(), sem_pista.chave())

    def test_mesma_posicao_com_energia_diferente_da_chaves_diferentes(self):
        self.assertNotEqual(estado("A", energia=6).chave(), estado("A", energia=4).chave())

    def test_mesma_posicao_com_portas_diferentes_da_chaves_diferentes(self):
        self.assertNotEqual(estado("D", portas=["C-E"]).chave(), estado("D").chave())

    def test_estados_iguais_tem_a_mesma_chave(self):
        self.assertEqual(estado("B", ["SEQ"], energia=5), estado("B", ["SEQ"], energia=5))
        self.assertEqual(estado("B", ["SEQ"], energia=5).chave(), estado("B", ["SEQ"], energia=5).chave())

    def test_chaves_sao_comparaveis_entre_si(self):
        # A AVL precisa de "menor que" entre chaves: tuplas comparam campo a campo.
        self.assertLess(estado("A").chave(), estado("B").chave())
        self.assertLess(estado("A", energia=4).chave(), estado("A", energia=6).chave())
        self.assertLess(estado("D").chave(), estado("D", ["AUT"]).chave())

    def test_estado_e_imutavel(self):
        inicial = estado("A")
        with self.assertRaises(dataclasses.FrozenInstanceError):
            inicial.energia = 99


if __name__ == "__main__":
    unittest.main()
