"""Testes da ListaDupla (estruturas/lista_ligada.py)."""

import unittest

from estruturas.erros import EstruturaVaziaError
from estruturas.lista_ligada import ListaDupla


def lista_com(itens: list) -> ListaDupla:
    """Monta uma ListaDupla com os itens na ordem dada."""
    lista = ListaDupla()
    for item in itens:
        lista.inserir_fim(item)
    return lista


class TestListaDupla(unittest.TestCase):

    def conferir(self, lista: ListaDupla, esperado: list) -> None:
        """Confere tamanho e os dois sentidos de percurso de uma vez.

        O percurso reverso exercita os ponteiros `anterior`, que o percurso
        normal não usa; por isso os dois são conferidos após cada operação.
        """
        self.assertEqual(len(lista), len(esperado))
        self.assertEqual(list(lista), esperado)
        self.assertEqual(list(lista.reverso()), esperado[::-1])

    # --- lista vazia ---

    def test_lista_nova_esta_vazia(self):
        lista = ListaDupla()
        self.assertTrue(lista.esta_vazia())
        self.conferir(lista, [])

    def test_operacoes_em_vazia_levantam_erro(self):
        lista = ListaDupla()
        with self.assertRaises(EstruturaVaziaError):
            lista.remover_inicio()
        with self.assertRaises(EstruturaVaziaError):
            lista.remover_fim()
        with self.assertRaises(EstruturaVaziaError):
            lista.inicio()
        with self.assertRaises(EstruturaVaziaError):
            lista.fim()
        self.conferir(lista, [])

    def test_buscar_e_remover_em_vazia(self):
        lista = ListaDupla()
        self.assertEqual(lista.buscar("x"), -1)
        self.assertFalse(lista.remover("x"))

    # --- inserção ---

    def test_inserir_inicio(self):
        lista = ListaDupla()
        lista.inserir_inicio("c")
        lista.inserir_inicio("b")
        lista.inserir_inicio("a")
        self.assertFalse(lista.esta_vazia())
        self.conferir(lista, ["a", "b", "c"])

    def test_inserir_fim(self):
        lista = ListaDupla()
        lista.inserir_fim("a")
        lista.inserir_fim("b")
        lista.inserir_fim("c")
        self.conferir(lista, ["a", "b", "c"])

    def test_inserir_nas_duas_pontas(self):
        lista = ListaDupla()
        lista.inserir_fim("b")
        lista.inserir_inicio("a")
        lista.inserir_fim("c")
        self.conferir(lista, ["a", "b", "c"])
        self.assertEqual(lista.inicio(), "a")
        self.assertEqual(lista.fim(), "c")

    def test_inserir_em_no_meio(self):
        lista = lista_com(["a", "b", "d"])
        lista.inserir_em(2, "c")
        self.conferir(lista, ["a", "b", "c", "d"])

    def test_inserir_em_posicao_zero(self):
        lista = lista_com(["b", "c"])
        lista.inserir_em(0, "a")
        self.conferir(lista, ["a", "b", "c"])
        self.assertEqual(lista.inicio(), "a")

    def test_inserir_em_posicao_igual_ao_tamanho(self):
        lista = lista_com(["a", "b"])
        lista.inserir_em(2, "c")
        self.conferir(lista, ["a", "b", "c"])
        self.assertEqual(lista.fim(), "c")

    def test_inserir_em_lista_vazia(self):
        lista = ListaDupla()
        lista.inserir_em(0, "a")
        self.conferir(lista, ["a"])

    def test_inserir_em_posicao_invalida_nao_altera_a_lista(self):
        lista = lista_com(["a", "b"])
        with self.assertRaises(IndexError):
            lista.inserir_em(3, "x")
        with self.assertRaises(IndexError):
            lista.inserir_em(-1, "x")
        self.conferir(lista, ["a", "b"])

    # --- remoção ---

    def test_remover_inicio(self):
        lista = lista_com(["a", "b", "c"])
        self.assertEqual(lista.remover_inicio(), "a")
        self.conferir(lista, ["b", "c"])
        self.assertEqual(lista.inicio(), "b")

    def test_remover_fim(self):
        lista = lista_com(["a", "b", "c"])
        self.assertEqual(lista.remover_fim(), "c")
        self.conferir(lista, ["a", "b"])
        self.assertEqual(lista.fim(), "b")

    def test_remover_item_do_meio(self):
        lista = lista_com(["a", "b", "c"])
        self.assertTrue(lista.remover("b"))
        self.conferir(lista, ["a", "c"])

    def test_remover_item_que_esta_no_inicio(self):
        lista = lista_com(["a", "b", "c"])
        self.assertTrue(lista.remover("a"))
        self.conferir(lista, ["b", "c"])
        self.assertEqual(lista.inicio(), "b")

    def test_remover_item_que_esta_no_fim(self):
        lista = lista_com(["a", "b", "c"])
        self.assertTrue(lista.remover("c"))
        self.conferir(lista, ["a", "b"])
        self.assertEqual(lista.fim(), "b")

    def test_remover_tira_so_a_primeira_ocorrencia(self):
        lista = lista_com(["a", "b", "a"])
        self.assertTrue(lista.remover("a"))
        self.conferir(lista, ["b", "a"])

    def test_remover_inexistente_devolve_false_e_nao_altera(self):
        lista = lista_com(["a", "b"])
        self.assertFalse(lista.remover("x"))
        self.conferir(lista, ["a", "b"])

    def test_remover_o_unico_item_deixa_a_lista_vazia(self):
        for remover in ("inicio", "fim", "item"):
            with self.subTest(remover=remover):
                lista = lista_com(["a"])
                if remover == "inicio":
                    self.assertEqual(lista.remover_inicio(), "a")
                elif remover == "fim":
                    self.assertEqual(lista.remover_fim(), "a")
                else:
                    self.assertTrue(lista.remover("a"))
                self.assertTrue(lista.esta_vazia())
                self.conferir(lista, [])
                with self.assertRaises(EstruturaVaziaError):
                    lista.inicio()
                with self.assertRaises(EstruturaVaziaError):
                    lista.fim()

    def test_lista_pode_ser_reusada_depois_de_esvaziar(self):
        lista = lista_com(["a"])
        lista.remover_fim()
        lista.inserir_fim("b")
        lista.inserir_inicio("a")
        self.conferir(lista, ["a", "b"])

    # --- busca e consulta ---

    def test_buscar_devolve_a_posicao(self):
        lista = lista_com(["a", "b", "c"])
        self.assertEqual(lista.buscar("a"), 0)
        self.assertEqual(lista.buscar("b"), 1)
        self.assertEqual(lista.buscar("c"), 2)

    def test_buscar_devolve_a_primeira_ocorrencia(self):
        lista = lista_com(["a", "b", "b"])
        self.assertEqual(lista.buscar("b"), 1)

    def test_buscar_inexistente_devolve_menos_um(self):
        lista = lista_com(["a", "b"])
        self.assertEqual(lista.buscar("x"), -1)

    def test_inicio_e_fim_nao_removem(self):
        lista = lista_com(["a", "b", "c"])
        self.assertEqual(lista.inicio(), "a")
        self.assertEqual(lista.fim(), "c")
        self.conferir(lista, ["a", "b", "c"])

    # --- percurso ---

    def test_percurso_nos_dois_sentidos(self):
        lista = lista_com([1, 2, 3, 4])
        self.assertEqual(list(lista), [1, 2, 3, 4])
        self.assertEqual(list(lista.reverso()), [4, 3, 2, 1])

    def test_percursos_continuam_coerentes_depois_de_varias_operacoes(self):
        lista = lista_com([2, 4])
        lista.inserir_inicio(1)
        lista.inserir_em(2, 3)
        lista.inserir_fim(5)
        self.conferir(lista, [1, 2, 3, 4, 5])
        lista.remover(3)
        lista.remover_inicio()
        lista.remover_fim()
        self.conferir(lista, [2, 4])


if __name__ == "__main__":
    unittest.main()
