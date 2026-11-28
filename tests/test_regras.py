"""Testes das regras do mapa: jogo/regras_mapa.py, jogo/fase3.py e dados/mapa_veridia.json."""

import dataclasses
import json
import unittest

from algoritmos.busca import SemControle, bfs
from dados.carregador import CAMINHO_MAPA, carregar_mapa, montar_mapa
from estruturas.avl import ArvoreAVL
from jogo.fase3 import ALGORITMOS_DE_BUSCA, ExploracaoDoMapa, resolver
from jogo.regras_mapa import (
    Acao,
    MovimentoInvalidoError,
    acoes_validas,
    aplicar,
    estado_inicial,
    explicar_bloqueio,
    portas_da_pista,
)
from jogo.regras_mapa import percorrer as percorrer_caminho
from modelo.estado import Estado
from modelo.grafo import Mapa


def mapa_com_energia(energia: int) -> Mapa:
    """O mapa de Verídia com outra energia inicial."""
    return dataclasses.replace(carregar_mapa(), energia_inicial=energia)


def mapa_sem_pista_seq() -> Mapa:
    """Variante do mapa em que o Arquivo Norte (B) não guarda a pista SEQ."""
    with open(CAMINHO_MAPA, encoding="utf-8") as arquivo:
        dados = json.load(arquivo)
    for vertice in dados["vertices"]:
        if vertice["id"] == "B":
            vertice["pista"] = None
    return montar_mapa(dados)


def percorrer(mapa: Mapa, caminho: str) -> Estado:
    """Atalho para percorrer um caminho escrito como "ABDEF"."""
    return percorrer_caminho(mapa, list(caminho))


BFS, DFS_RECURSIVA, DFS_ITERATIVA = 0, 1, 2


def destinos(acoes: list[Acao]) -> list[str]:
    return [acao.destino for acao in acoes]


class TestMapaDeVeridia(unittest.TestCase):

    def setUp(self):
        self.mapa = carregar_mapa()
        self.grafo = self.mapa.grafo

    def test_tem_9_vertices_e_12_conexoes(self):
        self.assertEqual(self.grafo.vertices(), list("ABCDEFGHI"))
        self.assertEqual(self.grafo.total_de_arestas(), 12)

    def test_dados_de_partida(self):
        self.assertEqual(self.mapa.inicio, "A")
        self.assertEqual(self.mapa.destino, "F")
        self.assertEqual(self.mapa.energia_inicial, 6)
        self.assertEqual(self.grafo.nome("A"), "Central de Auditoria")

    def test_pistas_ficam_em_b_e_d(self):
        com_pista = {v: self.grafo.pista(v) for v in self.grafo.vertices() if self.grafo.pista(v)}
        self.assertEqual(com_pista, {"B": "SEQ", "D": "AUT"})

    def test_r3_3_toda_aresta_que_chega_em_e_tem_porta_seq(self):
        for aresta in self.grafo.vizinhos("E"):
            if aresta.destino != "F":
                self.assertEqual(self.grafo.aresta(aresta.destino, "E").porta, "SEQ")

    def test_r3_4_toda_aresta_que_chega_em_f_tem_porta_aut(self):
        for aresta in self.grafo.vizinhos("F"):
            self.assertEqual(self.grafo.aresta(aresta.destino, "F").porta, "AUT")

    def test_mapa_dirigido_e_recusado(self):
        with open(CAMINHO_MAPA, encoding="utf-8") as arquivo:
            dados = json.load(arquivo)
        dados["dirigido"] = True
        with self.assertRaises(ValueError):
            montar_mapa(dados)

    def test_portas_de_cada_pista(self):
        self.assertEqual(portas_da_pista("SEQ", self.grafo), ["C-E", "D-E"])
        self.assertEqual(portas_da_pista("AUT", self.grafo), ["E-F", "F-I"])


class TestRegras(unittest.TestCase):

    def setUp(self):
        self.mapa = carregar_mapa()
        self.grafo = self.mapa.grafo
        self.inicial = estado_inicial(self.mapa)

    def test_estado_inicial(self):
        self.assertEqual(self.inicial, Estado("A", frozenset(), frozenset(), 6))

    def test_acoes_validas_no_inicio(self):
        self.assertEqual(destinos(acoes_validas(self.inicial, self.grafo)), ["B", "C"])

    def test_jogada_valida_gasta_energia_e_muda_a_posicao(self):
        novo = aplicar(self.inicial, Acao("C"), self.grafo)
        self.assertEqual(novo, Estado("C", frozenset(), frozenset(), 5))

    def test_jogada_valida_nao_altera_o_estado_de_origem(self):
        aplicar(self.inicial, Acao("B"), self.grafo)
        self.assertEqual(self.inicial, Estado("A", frozenset(), frozenset(), 6))

    def test_pista_coletada_ao_entrar_no_vertice(self):
        em_b = aplicar(self.inicial, Acao("B"), self.grafo)
        self.assertEqual(em_b.pistas, frozenset({"SEQ"}))
        self.assertEqual(em_b.portas, frozenset({"C-E", "D-E"}))
        em_d = aplicar(em_b, Acao("D"), self.grafo)
        self.assertEqual(em_d.pistas, frozenset({"SEQ", "AUT"}))
        self.assertEqual(em_d.portas, frozenset({"C-E", "D-E", "E-F", "F-I"}))

    def test_voltar_a_um_vertice_com_pista_nao_muda_as_pistas(self):
        estado = percorrer(self.mapa, "ABAB")
        self.assertEqual(estado.pistas, frozenset({"SEQ"}))
        self.assertEqual(estado.energia, 3)

    def test_jogada_invalida_sem_conexao(self):
        with self.assertRaises(MovimentoInvalidoError) as contexto:
            aplicar(self.inicial, Acao("F"), self.grafo)
        self.assertIn("não há conexão de A para F", str(contexto.exception))

    def test_jogada_invalida_para_local_inexistente(self):
        with self.assertRaises(MovimentoInvalidoError) as contexto:
            aplicar(self.inicial, Acao("Z"), self.grafo)
        self.assertIn("não existe", str(contexto.exception))

    def test_porta_bloqueada_sem_a_pista(self):
        em_c = aplicar(self.inicial, Acao("C"), self.grafo)
        self.assertEqual(
            explicar_bloqueio(em_c, "E", self.grafo),
            "bloqueado: a passagem para E exige a pista SEQ",
        )
        self.assertEqual(destinos(acoes_validas(em_c, self.grafo)), ["A", "G"])

    def test_forcar_a_c_e_sem_seq_e_recusado_e_o_estado_nao_muda(self):
        em_c = aplicar(self.inicial, Acao("C"), self.grafo)
        copia = Estado(em_c.posicao, em_c.pistas, em_c.portas, em_c.energia)
        with self.assertRaises(MovimentoInvalidoError) as contexto:
            aplicar(em_c, Acao("E"), self.grafo)
        self.assertEqual(str(contexto.exception), "bloqueado: a passagem para E exige a pista SEQ")
        self.assertEqual(em_c, copia)

    def test_porta_abre_depois_de_coletar_a_pista(self):
        estado = percorrer(self.mapa, "ABAC")
        self.assertIn("E", destinos(acoes_validas(estado, self.grafo)))
        self.assertEqual(aplicar(estado, Acao("E"), self.grafo).posicao, "E")

    def test_centro_de_validacao_exige_a_pista_aut(self):
        # Em E com SEQ mas sem AUT: a passagem para F continua fechada.
        estado = percorrer(self.mapa, "ABACE")
        self.assertEqual(
            explicar_bloqueio(estado, "F", self.grafo),
            "bloqueado: a passagem para F exige a pista AUT",
        )

    def test_energia_insuficiente(self):
        sem_energia = Estado("A", frozenset(), frozenset(), 0)
        self.assertEqual(acoes_validas(sem_energia, self.grafo), [])
        with self.assertRaises(MovimentoInvalidoError) as contexto:
            aplicar(sem_energia, Acao("B"), self.grafo)
        self.assertIn("energia insuficiente", str(contexto.exception))

    def test_energia_acaba_no_meio_do_caminho(self):
        mapa = mapa_com_energia(3)
        estado = percorrer(mapa, "ABDE")
        self.assertEqual(estado.energia, 0)
        self.assertIn("energia insuficiente", explicar_bloqueio(estado, "F", mapa.grafo))

    def test_movimento_permitido_nao_tem_bloqueio(self):
        self.assertEqual(explicar_bloqueio(self.inicial, "B", self.grafo), "")

    def test_toda_acao_valida_e_aceita_por_aplicar(self):
        """Percorre todos os estados alcançáveis: o que acoes_validas oferece, aplicar aceita."""
        vistos = {self.inicial}
        pendentes = [self.inicial]
        while pendentes:
            estado = pendentes.pop()
            for acao in acoes_validas(estado, self.grafo):
                novo = aplicar(estado, acao, self.grafo)
                self.assertEqual(novo.energia, estado.energia - 1)
                if novo not in vistos:
                    vistos.add(novo)
                    pendentes.append(novo)
        self.assertEqual(len(vistos), 66)

    def test_o_que_acoes_validas_nao_oferece_aplicar_recusa(self):
        em_c = aplicar(self.inicial, Acao("C"), self.grafo)
        oferecidos = destinos(acoes_validas(em_c, self.grafo))
        for vertice in self.grafo.vertices():
            if vertice not in oferecidos:
                with self.assertRaises(MovimentoInvalidoError):
                    aplicar(em_c, Acao(vertice), self.grafo)


class TestCaminhos(unittest.TestCase):

    def test_rota_valida_mais_curta_chega_com_as_duas_pistas(self):
        final = percorrer(carregar_mapa(), "ABDEF")
        self.assertEqual(final.posicao, "F")
        self.assertEqual(final.energia, 2)
        self.assertEqual(final.pistas, frozenset({"SEQ", "AUT"}))

    def test_rota_alternativa_por_h_e_i(self):
        final = percorrer(carregar_mapa(), "ABDHIF")
        self.assertEqual(final.posicao, "F")
        self.assertEqual(final.energia, 1)

    def test_caminho_mais_curto_em_arestas_e_invalido(self):
        # A-C-E-F tem 3 movimentos, mas a porta C-E exige SEQ.
        with self.assertRaises(MovimentoInvalidoError):
            percorrer(carregar_mapa(), "ACEF")

    def test_variante_sem_seq_so_chega_por_h_e_i(self):
        mapa = mapa_sem_pista_seq()
        with self.assertRaises(MovimentoInvalidoError):
            percorrer(mapa, "ABDEF")
        final = percorrer(mapa, "ABDHIF")
        self.assertEqual(final.posicao, "F")
        self.assertEqual(final.pistas, frozenset({"AUT"}))


class TestExploracaoManual(unittest.TestCase):

    def setUp(self):
        self.exploracao = ExploracaoDoMapa(carregar_mapa())

    def andar(self, caminho: str) -> None:
        for destino in caminho:
            moveu, mensagem = self.exploracao.mover(destino)
            self.assertTrue(moveu, mensagem)

    def test_comeca_no_inicio(self):
        self.assertEqual(self.exploracao.estado.posicao, "A")
        self.assertEqual(self.exploracao.caminho(), ["A"])
        self.assertEqual(self.exploracao.custo(), 0)
        self.assertFalse(self.exploracao.chegou())

    def test_movimento_aceito(self):
        moveu, mensagem = self.exploracao.mover("C")
        self.assertTrue(moveu)
        self.assertIn("movimento aceito", mensagem)
        self.assertEqual(self.exploracao.caminho(), ["A", "C"])
        self.assertEqual(self.exploracao.custo(), 1)

    def test_mensagem_avisa_da_pista_coletada(self):
        _, mensagem = self.exploracao.mover("B")
        self.assertIn("pista SEQ coletada", mensagem)
        self.assertIn("C-E, D-E", mensagem)

    def test_movimento_recusado_nao_altera_nada(self):
        self.andar("C")
        antes = self.exploracao.estado
        moveu, mensagem = self.exploracao.mover("E")
        self.assertFalse(moveu)
        self.assertEqual(mensagem, "bloqueado: a passagem para E exige a pista SEQ")
        self.assertEqual(self.exploracao.estado, antes)
        self.assertEqual(self.exploracao.caminho(), ["A", "C"])

    def test_conclusao_ao_chegar_em_f(self):
        self.andar("BDE")
        self.assertFalse(self.exploracao.chegou())
        self.andar("F")
        self.assertTrue(self.exploracao.chegou())
        self.assertEqual(self.exploracao.caminho(), ["A", "B", "D", "E", "F"])
        self.assertEqual(self.exploracao.custo(), 4)

    def test_desfazer_volta_um_movimento(self):
        self.andar("BD")
        desfez, mensagem = self.exploracao.desfazer()
        self.assertTrue(desfez)
        self.assertIn("B", mensagem)
        self.assertEqual(self.exploracao.estado, Estado("B", frozenset({"SEQ"}), frozenset({"C-E", "D-E"}), 5))
        self.assertEqual(self.exploracao.caminho(), ["A", "B"])

    def test_desfazer_devolve_a_energia_e_tira_a_pista(self):
        self.andar("B")
        self.exploracao.desfazer()
        self.assertEqual(self.exploracao.estado, Estado("A", frozenset(), frozenset(), 6))

    def test_desfazer_sem_movimentos(self):
        desfez, mensagem = self.exploracao.desfazer()
        self.assertFalse(desfez)
        self.assertIn("não há movimento", mensagem)
        self.assertEqual(self.exploracao.caminho(), ["A"])

    def test_reinicio_volta_ao_estado_inicial(self):
        self.andar("BDH")
        self.exploracao.reiniciar()
        self.assertEqual(self.exploracao.estado, Estado("A", frozenset(), frozenset(), 6))
        self.assertEqual(self.exploracao.caminho(), ["A"])
        self.assertFalse(self.exploracao.desfazer()[0])

    def test_sem_saida_quando_a_energia_acaba_fora_do_destino(self):
        self.andar("CACACA")
        self.assertEqual(self.exploracao.estado.energia, 0)
        self.assertTrue(self.exploracao.sem_saida())
        self.exploracao.desfazer()
        self.assertFalse(self.exploracao.sem_saida())

    def test_chegar_ao_destino_sem_energia_nao_e_beco(self):
        exploracao = ExploracaoDoMapa(mapa_com_energia(4))
        for destino in "BDEF":
            exploracao.mover(destino)
        self.assertTrue(exploracao.chegou())
        self.assertFalse(exploracao.sem_saida())


class TestPercorrerCaminho(unittest.TestCase):

    def test_reexecuta_o_caminho_e_devolve_o_estado_final(self):
        final = percorrer_caminho(carregar_mapa(), ["A", "B", "D", "E", "F"])
        self.assertEqual(final.posicao, "F")
        self.assertEqual(final.energia, 2)

    def test_caminho_de_um_vertice_e_o_estado_inicial(self):
        mapa = carregar_mapa()
        self.assertEqual(percorrer_caminho(mapa, ["A"]), estado_inicial(mapa))

    def test_recusa_caminho_que_viola_uma_porta(self):
        with self.assertRaises(MovimentoInvalidoError):
            percorrer_caminho(carregar_mapa(), ["A", "C", "E", "F"])

    def test_recusa_caminho_vazio_ou_que_nao_comeca_no_inicio(self):
        mapa = carregar_mapa()
        with self.assertRaises(MovimentoInvalidoError):
            percorrer_caminho(mapa, [])
        with self.assertRaises(MovimentoInvalidoError):
            percorrer_caminho(mapa, ["B", "D"])


class TestCenariosDoSolver(unittest.TestCase):
    """Tabela de cenários da seção 7 da arquitetura."""

    def test_energia_6_bfs(self):
        resultado = resolver(mapa_com_energia(6), BFS, ArvoreAVL())
        self.assertEqual(resultado.caminho, list("ABDEF"))
        self.assertEqual(resultado.custo, 4)
        self.assertEqual(resultado.estados_expandidos, 25)

    def test_energia_6_dfs_recursiva(self):
        resultado = resolver(mapa_com_energia(6), DFS_RECURSIVA, ArvoreAVL())
        self.assertEqual(resultado.caminho, list("ABABDEF"))
        self.assertEqual(resultado.custo, 6)
        self.assertEqual(resultado.estados_expandidos, 18)

    def test_energia_6_dfs_iterativa_repete_a_recursiva(self):
        recursiva = resolver(mapa_com_energia(6), DFS_RECURSIVA, ArvoreAVL())
        iterativa = resolver(mapa_com_energia(6), DFS_ITERATIVA, ArvoreAVL())
        self.assertEqual(iterativa.caminho, recursiva.caminho)
        self.assertEqual(iterativa.ordem_visita, recursiva.ordem_visita)
        self.assertEqual(iterativa.estados_expandidos, 18)
        self.assertEqual(iterativa.estados_repetidos, recursiva.estados_repetidos)

    def test_energia_4_bfs_e_dfs(self):
        for indice, (nome, _) in enumerate(ALGORITMOS_DE_BUSCA):
            with self.subTest(algoritmo=nome):
                resultado = resolver(mapa_com_energia(4), indice, ArvoreAVL())
                self.assertEqual(resultado.caminho, list("ABDEF"))
                self.assertEqual(resultado.custo, 4)

    def test_energia_3_nao_tem_solucao(self):
        for indice, (nome, _) in enumerate(ALGORITMOS_DE_BUSCA):
            with self.subTest(algoritmo=nome):
                resultado = resolver(mapa_com_energia(3), indice, ArvoreAVL())
                self.assertIsNone(resultado.caminho)
                self.assertEqual(resultado.estados_expandidos, 17)

    def test_mapa_variante_sem_a_pista_seq(self):
        for indice, (nome, _) in enumerate(ALGORITMOS_DE_BUSCA):
            with self.subTest(algoritmo=nome):
                resultado = resolver(mapa_sem_pista_seq(), indice, ArvoreAVL())
                self.assertEqual(resultado.caminho, list("ABDHIF"))
                self.assertEqual(resultado.custo, 5)

    def test_todo_caminho_do_solver_e_aceito_por_aplicar(self):
        mapas = [mapa_com_energia(6), mapa_com_energia(5), mapa_com_energia(4), mapa_sem_pista_seq()]
        for mapa in mapas:
            for indice, (nome, _) in enumerate(ALGORITMOS_DE_BUSCA):
                with self.subTest(energia=mapa.energia_inicial, algoritmo=nome):
                    resultado = resolver(mapa, indice, ArvoreAVL())
                    final = percorrer_caminho(mapa, resultado.caminho)
                    self.assertEqual(final.posicao, mapa.destino)
                    self.assertEqual(mapa.energia_inicial - final.energia, resultado.custo)

    def test_solver_nunca_aceita_caminho_que_viola_as_portas(self):
        # O caminho mais curto em arestas, A-C-E-F, não pode aparecer.
        for indice in range(len(ALGORITMOS_DE_BUSCA)):
            resultado = resolver(carregar_mapa(), indice, ArvoreAVL())
            self.assertNotEqual(resultado.caminho, list("ACEF"))
            self.assertLess(resultado.caminho.index("D"), resultado.caminho.index("F"))


class TestSolverEAVL(unittest.TestCase):

    def test_avl_guarda_uma_chave_por_estado_expandido(self):
        visitados = ArvoreAVL()
        resultado = resolver(carregar_mapa(), BFS, visitados)
        self.assertEqual(len(visitados), resultado.estados_expandidos)
        self.assertEqual(len(set(resultado.ordem_visita)), resultado.estados_expandidos)

    def test_repetidos_sao_barrados_e_contados(self):
        resultado = resolver(carregar_mapa(), BFS, ArvoreAVL())
        self.assertEqual(resultado.estados_repetidos, 9)
        self.assertEqual(len(resultado.barrados), 9)
        for chave_pai, chave in resultado.barrados:
            self.assertIn(chave, resultado.arvore)
            self.assertIn(chave_pai, resultado.arvore)

    def test_sem_controle_de_visitados_o_solver_expande_mais(self):
        for indice, (nome, _) in enumerate(ALGORITMOS_DE_BUSCA):
            with self.subTest(algoritmo=nome):
                com_avl = resolver(carregar_mapa(), indice, ArvoreAVL())
                sem_controle = resolver(carregar_mapa(), indice, SemControle())
                self.assertGreater(sem_controle.estados_expandidos, com_avl.estados_expandidos)
                self.assertEqual(sem_controle.estados_repetidos, 0)
                self.assertEqual(sem_controle.caminho, com_avl.caminho)

    def test_espaco_de_estados_com_energia_6(self):
        """66 estados alcançáveis; 42 distintos gerados pela BFS até achar o objetivo."""
        mapa = carregar_mapa()
        gerados = {estado_inicial(mapa).chave()}

        def sucessores(estado):
            proximos = []
            for acao in acoes_validas(estado, mapa.grafo):
                novo = aplicar(estado, acao, mapa.grafo)
                gerados.add(novo.chave())
                proximos.append((novo, 1))
            return proximos

        resultado = bfs(estado_inicial(mapa), lambda e: e.posicao == mapa.destino, sucessores, ArvoreAVL())
        self.assertEqual(resultado.estados_expandidos, 25)
        self.assertEqual(len(gerados), 42)

        # Sem objetivo, a BFS só para quando esgota tudo o que é alcançável.
        esgotada = bfs(estado_inicial(mapa), lambda e: False, sucessores, ArvoreAVL())
        self.assertEqual(esgotada.estados_expandidos, 66)

    def test_modo_manual_avisa_configuracao_repetida(self):
        exploracao = ExploracaoDoMapa(carregar_mapa())
        _, primeira_vez = exploracao.mover("B")
        self.assertNotIn("já esteve", primeira_vez)
        exploracao.desfazer()
        _, segunda_vez = exploracao.mover("B")
        self.assertIn("você já esteve nesta mesma configuração", segunda_vez)

    def test_modo_manual_nao_confunde_mesma_posicao_com_energia_diferente(self):
        exploracao = ExploracaoDoMapa(carregar_mapa())
        exploracao.mover("C")
        _, mensagem = exploracao.mover("A")     # A de novo, mas com energia 4
        self.assertNotIn("já esteve", mensagem)

    def test_reiniciar_mantem_a_memoria_de_configuracoes(self):
        exploracao = ExploracaoDoMapa(carregar_mapa())
        exploracao.mover("C")
        exploracao.reiniciar()
        _, mensagem = exploracao.mover("C")
        self.assertIn("já esteve", mensagem)


if __name__ == "__main__":
    unittest.main()
