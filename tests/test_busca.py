"""Testes de algoritmos/busca.py no grafo de 6 vértices do enunciado.

Ligações: A-B, A-C, B-D, C-D, C-E, D-F, E-F. Vizinhos em ordem alfabética:
A: B C | B: A D | C: A D E | D: B C F | E: C F | F: D E

Ordens de visita calculadas à mão, de A até F:

BFS (fila, da frente para o fim, depois de cada passo):
  tira A  -> [B C]
  tira B  -> [C A D]
  tira C  -> [A D A D E]
  tira A  (repetido)
  tira D  -> [A D E B C F]        maior fila: 6
  tira A, D (repetidos); tira E -> [B C F C F]
  tira B, C (repetidos); tira F: objetivo
  ordem A B C D E F, 5 repetidos, caminho A-B-D-F

DFS (sempre o primeiro vizinho ainda não visto):
  A -> B -> (A repetido) D -> (B repetido) C -> (A, D repetidos) E -> (C repetido) F
  ordem A B D C E F, 5 repetidos, caminho A-B-D-C-E-F
"""

import unittest

from algoritmos.busca import ResultadoBusca, SemControle, bfs, dfs_iterativa, dfs_recursiva
from estruturas.avl import ArvoreAVL
from tests.apoio_busca import Local, montar_grafo, objetivo, sucessores_do_grafo

LIGACOES_DO_ENUNCIADO = ["A-B", "A-C", "B-D", "C-D", "C-E", "D-F", "E-F"]


def buscar(algoritmo, origem: str, destino: str, ligacoes=LIGACOES_DO_ENUNCIADO,
           vertices: str = "ABCDEF") -> ResultadoBusca:
    grafo = montar_grafo(vertices, ligacoes)
    return algoritmo(Local(origem), objetivo(destino), sucessores_do_grafo(grafo), ArvoreAVL())


def posicoes(chaves: list[tuple]) -> str:
    return "".join(chave[0] for chave in chaves)


class TestBfs(unittest.TestCase):

    def setUp(self):
        self.resultado = buscar(bfs, "A", "F")

    def test_ordem_de_visita(self):
        self.assertEqual(posicoes(self.resultado.ordem_visita), "ABCDEF")

    def test_caminho_tem_o_menor_numero_de_arestas(self):
        self.assertEqual(self.resultado.caminho, ["A", "B", "D", "F"])
        self.assertEqual(self.resultado.custo, 3)

    def test_contadores(self):
        self.assertEqual(self.resultado.estados_expandidos, 6)
        self.assertEqual(self.resultado.estados_repetidos, 5)
        self.assertEqual(self.resultado.max_fronteira, 6)
        self.assertGreaterEqual(self.resultado.tempo_ms, 0.0)

    def test_arvore_de_busca_guarda_o_pai_de_cada_estado(self):
        self.assertEqual(self.resultado.arvore, {
            ("A",): None,
            ("B",): ("A",),
            ("C",): ("A",),
            ("D",): ("B",),
            ("E",): ("C",),
            ("F",): ("D",),
        })

    def test_barrados_registram_pai_e_estado_repetido(self):
        self.assertEqual(self.resultado.barrados, [
            (("B",), ("A",)),
            (("C",), ("A",)),
            (("C",), ("D",)),
            (("D",), ("B",)),
            (("D",), ("C",)),
        ])


class TestDfs(unittest.TestCase):

    def test_ordem_de_visita_e_caminho_da_recursiva(self):
        resultado = buscar(dfs_recursiva, "A", "F")
        self.assertEqual(posicoes(resultado.ordem_visita), "ABDCEF")
        self.assertEqual(resultado.caminho, ["A", "B", "D", "C", "E", "F"])
        self.assertEqual(resultado.custo, 5)
        self.assertEqual(resultado.estados_expandidos, 6)
        self.assertEqual(resultado.estados_repetidos, 5)

    def test_profundidade_maxima_da_recursao(self):
        # O caminho A-B-D-C-E-F tem 6 estados: 6 chamadas empilhadas.
        self.assertEqual(buscar(dfs_recursiva, "A", "F").max_fronteira, 6)

    def test_iterativa_visita_na_mesma_ordem_da_recursiva(self):
        recursiva = buscar(dfs_recursiva, "A", "F")
        iterativa = buscar(dfs_iterativa, "A", "F")
        self.assertEqual(iterativa.ordem_visita, recursiva.ordem_visita)
        self.assertEqual(iterativa.caminho, recursiva.caminho)
        self.assertEqual(iterativa.custo, recursiva.custo)
        self.assertEqual(iterativa.estados_expandidos, recursiva.estados_expandidos)
        self.assertEqual(iterativa.estados_repetidos, recursiva.estados_repetidos)
        self.assertEqual(iterativa.arvore, recursiva.arvore)

    def test_tamanho_maximo_da_pilha_da_iterativa(self):
        # Pilha (base -> topo): [A] -> [C B] -> [C D A] -> [C F C B]
        # -> [C F E D A] (5 itens) -> [C F F C] -> objetivo.
        self.assertEqual(buscar(dfs_iterativa, "A", "F").max_fronteira, 5)

    def test_dfs_nao_garante_o_caminho_mais_curto(self):
        largura = buscar(bfs, "A", "F")
        profundidade = buscar(dfs_recursiva, "A", "F")
        self.assertLess(len(largura.caminho), len(profundidade.caminho))


class TestCasosLimite(unittest.TestCase):

    def test_inicio_ja_e_o_objetivo(self):
        for algoritmo in (bfs, dfs_recursiva, dfs_iterativa):
            with self.subTest(algoritmo=algoritmo.__name__):
                resultado = buscar(algoritmo, "A", "A")
                self.assertEqual(resultado.caminho, ["A"])
                self.assertEqual(resultado.custo, 0)
                self.assertEqual(resultado.estados_expandidos, 1)
                self.assertEqual(resultado.estados_repetidos, 0)

    def test_objetivo_inalcancavel_esgota_o_que_da_para_alcancar(self):
        for algoritmo in (bfs, dfs_recursiva, dfs_iterativa):
            with self.subTest(algoritmo=algoritmo.__name__):
                resultado = buscar(algoritmo, "A", "Z", vertices="ABCDEFZ")
                self.assertIsNone(resultado.caminho)
                self.assertEqual(resultado.custo, 0)
                self.assertEqual(resultado.estados_expandidos, 6)
                self.assertEqual(len(resultado.arvore), 6)

    def test_cada_vertice_e_expandido_uma_unica_vez(self):
        for algoritmo in (bfs, dfs_recursiva, dfs_iterativa):
            with self.subTest(algoritmo=algoritmo.__name__):
                resultado = buscar(algoritmo, "A", "Z", vertices="ABCDEFZ")
                visitados = posicoes(resultado.ordem_visita)
                self.assertEqual(sorted(visitados), list("ABCDEF"))

    def test_custo_soma_os_custos_das_arestas(self):
        grafo = montar_grafo("ABC", [])
        grafo.adicionar_aresta("A", "B", custo=2)
        grafo.adicionar_aresta("B", "C", custo=5)
        for algoritmo in (bfs, dfs_recursiva, dfs_iterativa):
            with self.subTest(algoritmo=algoritmo.__name__):
                resultado = algoritmo(Local("A"), objetivo("C"), sucessores_do_grafo(grafo), ArvoreAVL())
                self.assertEqual(resultado.caminho, ["A", "B", "C"])
                self.assertEqual(resultado.custo, 7)

    def test_bfs_minimiza_arestas_e_nao_custo(self):
        # A-C direto custa 10; A-B-C custa 2. A BFS escolhe o de menos arestas.
        grafo = montar_grafo("ABC", [])
        grafo.adicionar_aresta("A", "C", custo=10)
        grafo.adicionar_aresta("A", "B", custo=1)
        grafo.adicionar_aresta("B", "C", custo=1)
        resultado = bfs(Local("A"), objetivo("C"), sucessores_do_grafo(grafo), ArvoreAVL())
        self.assertEqual(resultado.caminho, ["A", "C"])
        self.assertEqual(resultado.custo, 10)


class TestControleDeVisitados(unittest.TestCase):

    def test_a_avl_termina_com_uma_chave_por_estado_expandido(self):
        grafo = montar_grafo("ABCDEF", LIGACOES_DO_ENUNCIADO)
        visitados = ArvoreAVL()
        resultado = bfs(Local("A"), objetivo("F"), sucessores_do_grafo(grafo), visitados)
        self.assertEqual(len(visitados), resultado.estados_expandidos)
        self.assertEqual(visitados.em_ordem(), sorted(resultado.ordem_visita))

    def test_nenhum_estado_e_expandido_duas_vezes(self):
        for algoritmo in (bfs, dfs_recursiva, dfs_iterativa):
            with self.subTest(algoritmo=algoritmo.__name__):
                resultado = buscar(algoritmo, "A", "Z", vertices="ABCDEFZ")
                self.assertEqual(len(set(resultado.ordem_visita)), len(resultado.ordem_visita))

    def test_avl_ja_preenchida_barra_o_estado_inicial(self):
        grafo = montar_grafo("ABCDEF", LIGACOES_DO_ENUNCIADO)
        visitados = ArvoreAVL()
        visitados.inserir(("A",))
        resultado = bfs(Local("A"), objetivo("F"), sucessores_do_grafo(grafo), visitados)
        self.assertIsNone(resultado.caminho)
        self.assertEqual(resultado.estados_expandidos, 0)
        self.assertEqual(resultado.estados_repetidos, 1)

    def test_sem_controle_aceita_chave_repetida(self):
        livre = SemControle()
        self.assertTrue(livre.inserir(("A",)))
        self.assertTrue(livre.inserir(("A",)))

    def test_sem_controle_expande_estados_repetidos(self):
        # Árvore sem ciclo de volta: A leva a B e C, e os dois levam a D (sem retorno).
        def sucessores(local):
            destinos = {"A": "BC", "B": "D", "C": "D", "D": ""}[local.posicao]
            return [(Local(destino), 1) for destino in destinos]

        com_avl = bfs(Local("A"), objetivo("Z"), sucessores, ArvoreAVL())
        sem_controle = bfs(Local("A"), objetivo("Z"), sucessores, SemControle())
        self.assertEqual(posicoes(com_avl.ordem_visita), "ABCD")
        self.assertEqual(com_avl.estados_repetidos, 1)
        self.assertEqual(posicoes(sem_controle.ordem_visita), "ABCDD")
        self.assertEqual(sem_controle.estados_repetidos, 0)


if __name__ == "__main__":
    unittest.main()
