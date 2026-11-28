"""Testes da geração de mapas em dados/gerador.py."""

import random
import unittest

from algoritmos.busca import bfs
from dados.gerador import gerar_mapa
from estruturas.avl import ArvoreAVL
from tests.apoio_busca import Local, descrever_mapa, objetivo, sucessores_do_grafo


class TestGerarMapa(unittest.TestCase):

    def test_mesma_seed_gera_o_mesmo_mapa(self):
        primeiro = gerar_mapa(random.Random(2042))
        segundo = gerar_mapa(random.Random(2042))
        self.assertEqual(descrever_mapa(primeiro), descrever_mapa(segundo))

    def test_seeds_diferentes_geram_mapas_diferentes(self):
        primeiro = gerar_mapa(random.Random(1))
        segundo = gerar_mapa(random.Random(2))
        self.assertNotEqual(descrever_mapa(primeiro), descrever_mapa(segundo))

    def test_tamanho_padrao(self):
        mapa = gerar_mapa(random.Random(5))
        self.assertEqual(len(mapa.grafo.vertices()), 16)
        self.assertEqual(mapa.inicio, "A")
        self.assertEqual(mapa.destino, "P")
        self.assertEqual(mapa.energia_inicial, 12)
        self.assertGreaterEqual(mapa.grafo.total_de_arestas(), 15)

    def test_tamanho_escolhido(self):
        mapa = gerar_mapa(random.Random(5), total_vertices=8, total_pistas=2, energia=9)
        self.assertEqual(mapa.grafo.vertices(), list("ABCDEFGH"))
        self.assertEqual(mapa.destino, "H")
        self.assertEqual(mapa.energia_inicial, 9)

    def test_tem_tres_pistas_fora_do_inicio_e_do_fim(self):
        for seed in range(20):
            mapa = gerar_mapa(random.Random(seed))
            grafo = mapa.grafo
            pistas = sorted(grafo.pista(v) for v in grafo.vertices() if grafo.pista(v) is not None)
            self.assertEqual(pistas, ["P1", "P2", "P3"])
            self.assertIsNone(grafo.pista(mapa.inicio))
            self.assertIsNone(grafo.pista(mapa.destino))

    def test_toda_ligacao_que_chega_ao_fim_exige_a_primeira_pista(self):
        for seed in range(20):
            mapa = gerar_mapa(random.Random(seed))
            chegadas = mapa.grafo.vizinhos(mapa.destino)
            self.assertGreater(len(chegadas), 0)
            for aresta in chegadas:
                self.assertEqual(aresta.porta, "P1")

    def test_sem_contar_as_portas_todo_local_se_liga_ao_inicio(self):
        for seed in range(20):
            mapa = gerar_mapa(random.Random(seed))
            # Busca de um destino que não existe: esgota tudo o que é alcançável.
            resultado = bfs(Local(mapa.inicio), objetivo("?"), sucessores_do_grafo(mapa.grafo), ArvoreAVL())
            self.assertEqual(resultado.estados_expandidos, 16)

    def test_parametros_invalidos(self):
        with self.assertRaises(ValueError):
            gerar_mapa(random.Random(1), total_vertices=27)
        with self.assertRaises(ValueError):
            gerar_mapa(random.Random(1), total_vertices=4, total_pistas=3)


if __name__ == "__main__":
    unittest.main()
