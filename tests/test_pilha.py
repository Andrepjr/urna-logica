"""Testes da Pilha (estruturas/pilha.py)."""

import unittest

from estruturas.erros import EstruturaVaziaError
from estruturas.pilha import Pilha


class TestPilha(unittest.TestCase):

    def test_pilha_nova_esta_vazia(self):
        pilha = Pilha()
        self.assertTrue(pilha.esta_vazia())
        self.assertEqual(len(pilha), 0)
        self.assertEqual(list(pilha), [])

    def test_um_elemento(self):
        pilha = Pilha()
        pilha.push("E1")
        self.assertFalse(pilha.esta_vazia())
        self.assertEqual(len(pilha), 1)
        self.assertEqual(pilha.topo(), "E1")
        self.assertEqual(pilha.pop(), "E1")
        self.assertTrue(pilha.esta_vazia())
        self.assertEqual(len(pilha), 0)

    def test_varios_push_e_pop_saem_em_ordem_lifo(self):
        pilha = Pilha()
        for item in [1, 2, 3, 4, 5]:
            pilha.push(item)
        self.assertEqual(len(pilha), 5)
        retirados = []
        while not pilha.esta_vazia():
            retirados.append(pilha.pop())
        self.assertEqual(retirados, [5, 4, 3, 2, 1])

    def test_push_e_pop_intercalados(self):
        pilha = Pilha()
        pilha.push("a")
        pilha.push("b")
        self.assertEqual(pilha.pop(), "b")
        pilha.push("c")
        self.assertEqual(pilha.pop(), "c")
        self.assertEqual(pilha.pop(), "a")
        self.assertTrue(pilha.esta_vazia())

    def test_topo_nao_remove(self):
        pilha = Pilha()
        pilha.push("a")
        pilha.push("b")
        self.assertEqual(pilha.topo(), "b")
        self.assertEqual(pilha.topo(), "b")
        self.assertEqual(len(pilha), 2)

    def test_pop_em_vazia_levanta_erro(self):
        pilha = Pilha()
        with self.assertRaises(EstruturaVaziaError):
            pilha.pop()
        self.assertEqual(len(pilha), 0)

    def test_topo_em_vazia_levanta_erro(self):
        pilha = Pilha()
        with self.assertRaises(EstruturaVaziaError):
            pilha.topo()

    def test_pop_depois_de_esvaziar_levanta_erro(self):
        pilha = Pilha()
        pilha.push(1)
        pilha.pop()
        with self.assertRaises(EstruturaVaziaError):
            pilha.pop()
        self.assertEqual(len(pilha), 0)

    def test_pilha_pode_ser_reusada_depois_de_esvaziar(self):
        pilha = Pilha()
        pilha.push(1)
        pilha.pop()
        pilha.push(2)
        self.assertEqual(pilha.topo(), 2)
        self.assertEqual(len(pilha), 1)

    def test_iteracao_vai_do_topo_para_a_base_sem_alterar(self):
        pilha = Pilha()
        for item in [1, 2, 3]:
            pilha.push(item)
        self.assertEqual(list(pilha), [3, 2, 1])
        self.assertEqual(len(pilha), 3)
        self.assertEqual(pilha.topo(), 3)


if __name__ == "__main__":
    unittest.main()
