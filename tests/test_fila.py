"""Testes da Fila (estruturas/fila.py)."""

import unittest

from estruturas.erros import EstruturaVaziaError
from estruturas.fila import Fila


class TestFila(unittest.TestCase):

    def test_fila_nova_esta_vazia(self):
        fila = Fila()
        self.assertTrue(fila.esta_vazia())
        self.assertEqual(len(fila), 0)
        self.assertEqual(list(fila), [])

    def test_um_elemento(self):
        fila = Fila()
        fila.enqueue("E1")
        self.assertFalse(fila.esta_vazia())
        self.assertEqual(len(fila), 1)
        self.assertEqual(fila.frente(), "E1")
        self.assertEqual(fila.dequeue(), "E1")
        self.assertTrue(fila.esta_vazia())
        self.assertEqual(len(fila), 0)

    def test_varios_enqueue_e_dequeue_saem_em_ordem_fifo(self):
        fila = Fila()
        for item in [1, 2, 3, 4, 5]:
            fila.enqueue(item)
        self.assertEqual(len(fila), 5)
        retirados = []
        while not fila.esta_vazia():
            retirados.append(fila.dequeue())
        self.assertEqual(retirados, [1, 2, 3, 4, 5])

    def test_enqueue_e_dequeue_intercalados(self):
        fila = Fila()
        fila.enqueue("a")
        fila.enqueue("b")
        self.assertEqual(fila.dequeue(), "a")
        fila.enqueue("c")
        self.assertEqual(fila.dequeue(), "b")
        self.assertEqual(fila.dequeue(), "c")
        self.assertTrue(fila.esta_vazia())

    def test_frente_nao_remove(self):
        fila = Fila()
        fila.enqueue("a")
        fila.enqueue("b")
        self.assertEqual(fila.frente(), "a")
        self.assertEqual(fila.frente(), "a")
        self.assertEqual(len(fila), 2)

    def test_dequeue_em_vazia_levanta_erro(self):
        fila = Fila()
        with self.assertRaises(EstruturaVaziaError):
            fila.dequeue()
        self.assertEqual(len(fila), 0)

    def test_frente_em_vazia_levanta_erro(self):
        fila = Fila()
        with self.assertRaises(EstruturaVaziaError):
            fila.frente()

    def test_dequeue_depois_de_esvaziar_levanta_erro(self):
        fila = Fila()
        fila.enqueue(1)
        fila.dequeue()
        with self.assertRaises(EstruturaVaziaError):
            fila.dequeue()
        self.assertEqual(len(fila), 0)

    def test_fila_pode_ser_reusada_depois_de_esvaziar(self):
        fila = Fila()
        fila.enqueue(1)
        fila.dequeue()
        fila.enqueue(2)
        fila.enqueue(3)
        self.assertEqual(list(fila), [2, 3])
        self.assertEqual(fila.dequeue(), 2)
        self.assertEqual(fila.dequeue(), 3)

    def test_iteracao_vai_da_frente_para_o_fim_sem_alterar(self):
        fila = Fila()
        for item in [1, 2, 3]:
            fila.enqueue(item)
        self.assertEqual(list(fila), [1, 2, 3])
        self.assertEqual(len(fila), 3)
        self.assertEqual(fila.frente(), 1)


if __name__ == "__main__":
    unittest.main()
