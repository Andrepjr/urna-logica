"""Testes de modelo/grafo.py."""

import unittest

from algoritmos.busca import bfs, dfs_recursiva
from modelo.grafo import Aresta, Grafo
from tests.apoio_busca import Local, VisitadosEmLista, montar_grafo, objetivo, sucessores_do_grafo


def destinos(grafo: Grafo, vertice: str) -> list[str]:
    return [aresta.destino for aresta in grafo.vizinhos(vertice)]


class TestConstrucao(unittest.TestCase):

    def test_grafo_vazio(self):
        grafo = Grafo()
        self.assertEqual(grafo.vertices(), [])
        self.assertEqual(grafo.total_de_arestas(), 0)
        self.assertFalse(grafo.tem_vertice("A"))

    def test_vertice_isolado_nao_tem_vizinhos(self):
        grafo = montar_grafo("ABZ", ["A-B"])
        self.assertTrue(grafo.tem_vertice("Z"))
        self.assertEqual(grafo.vizinhos("Z"), [])

    def test_aresta_vale_nos_dois_sentidos(self):
        grafo = montar_grafo("AB", ["A-B"])
        self.assertEqual(destinos(grafo, "A"), ["B"])
        self.assertEqual(destinos(grafo, "B"), ["A"])
        self.assertEqual(grafo.total_de_arestas(), 1)

    def test_vizinhos_ficam_em_ordem_alfabetica(self):
        grafo = montar_grafo("ABCD", ["A-D", "A-B", "A-C"])
        self.assertEqual(destinos(grafo, "A"), ["B", "C", "D"])

    def test_aresta_duplicada_nao_gera_vizinho_repetido(self):
        grafo = montar_grafo("AB", ["A-B", "A-B", "B-A"])
        self.assertEqual(destinos(grafo, "A"), ["B"])
        self.assertEqual(destinos(grafo, "B"), ["A"])
        self.assertEqual(grafo.total_de_arestas(), 1)

    def test_aresta_duplicada_mantem_a_primeira(self):
        grafo = montar_grafo("AB", [])
        grafo.adicionar_aresta("A", "B", custo=2, porta="SEQ")
        grafo.adicionar_aresta("A", "B", custo=9)
        self.assertEqual(grafo.aresta("A", "B"), Aresta("B", 2, "SEQ"))

    def test_vertice_repetido_nao_apaga_as_arestas(self):
        grafo = montar_grafo("AB", ["A-B"])
        grafo.adicionar_vertice("A")
        self.assertEqual(destinos(grafo, "A"), ["B"])
        self.assertEqual(grafo.vertices(), ["A", "B"])

    def test_aresta_guarda_custo_e_porta(self):
        grafo = montar_grafo("AB", [])
        grafo.adicionar_aresta("A", "B", custo=3, porta="AUT")
        self.assertEqual(grafo.aresta("A", "B"), Aresta("B", 3, "AUT"))
        self.assertEqual(grafo.aresta("B", "A"), Aresta("A", 3, "AUT"))

    def test_aresta_padrao_custa_um_e_nao_tem_porta(self):
        aresta = Aresta("B")
        self.assertEqual(aresta.custo, 1)
        self.assertIsNone(aresta.porta)

    def test_aresta_inexistente(self):
        grafo = montar_grafo("ABC", ["A-B"])
        self.assertIsNone(grafo.aresta("A", "C"))

    def test_vertice_desconhecido_levanta_erro(self):
        grafo = montar_grafo("A", [])
        with self.assertRaises(ValueError):
            grafo.vizinhos("X")
        with self.assertRaises(ValueError):
            grafo.adicionar_aresta("A", "X")
        with self.assertRaises(ValueError):
            grafo.aresta("X", "A")

    def test_laco_no_proprio_vertice_e_recusado(self):
        grafo = montar_grafo("A", [])
        with self.assertRaises(ValueError):
            grafo.adicionar_aresta("A", "A")
        self.assertEqual(grafo.vizinhos("A"), [])

    def test_vizinhos_devolve_copia(self):
        grafo = montar_grafo("AB", ["A-B"])
        grafo.vizinhos("A").clear()
        self.assertEqual(destinos(grafo, "A"), ["B"])


class TestGrafoComBusca(unittest.TestCase):

    def test_destino_inalcancavel(self):
        grafo = montar_grafo("ABCZ", ["A-B", "B-C"])
        resultado = bfs(Local("A"), objetivo("Z"), sucessores_do_grafo(grafo), VisitadosEmLista())
        self.assertIsNone(resultado.caminho)
        self.assertEqual(resultado.estados_expandidos, 3)

    def test_ciclo_nao_prende_a_busca(self):
        grafo = montar_grafo("ABCD", ["A-B", "B-C", "C-A", "C-D"])
        for busca in (bfs, dfs_recursiva):
            with self.subTest(busca=busca.__name__):
                resultado = busca(Local("A"), objetivo("D"), sucessores_do_grafo(grafo), VisitadosEmLista())
                self.assertEqual(resultado.caminho[0], "A")
                self.assertEqual(resultado.caminho[-1], "D")
                self.assertLessEqual(resultado.estados_expandidos, 4)

    def test_caminhos_alternativos(self):
        # De A a D há dois caminhos: A-B-D (2 arestas) e A-C-E-D (3 arestas).
        grafo = montar_grafo("ABCDE", ["A-B", "B-D", "A-C", "C-E", "E-D"])
        largura = bfs(Local("A"), objetivo("D"), sucessores_do_grafo(grafo), VisitadosEmLista())
        self.assertEqual(largura.caminho, ["A", "B", "D"])
        # Sem a ligação B-D, sobra só o caminho longo.
        grafo = montar_grafo("ABCDE", ["A-B", "A-C", "C-E", "E-D"])
        largura = bfs(Local("A"), objetivo("D"), sucessores_do_grafo(grafo), VisitadosEmLista())
        self.assertEqual(largura.caminho, ["A", "C", "E", "D"])


if __name__ == "__main__":
    unittest.main()
