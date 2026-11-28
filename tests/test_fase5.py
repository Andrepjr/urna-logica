"""Testes de jogo/fase5.py: verificações do relatório, cenário grande e comparação de buscas."""

import dataclasses
import unittest

from dados.carregador import carregar_mapa, carregar_triagem
from estruturas.avl import ArvoreAVL
from jogo.fase1 import chave_auditoria, preparar_lote
from jogo.fase2 import ACEITAR, DESCARTAR, RECUPERAR, RETER, Triagem
from jogo.fase3 import resolver
from jogo.fase5 import (
    AuditoriaFinal,
    comparar_buscas,
    limite_de_estados,
    preparar_cenario_grande,
    verificar_caminho,
    verificar_custodia,
    verificar_lote_integro,
    verificar_lote_ordenado,
    verificar_pistas,
)
from jogo.regras_mapa import percorrer
from tests.apoio_busca import descrever_mapa

SOLUCAO_DA_TRIAGEM = [RETER, ACEITAR, DESCARTAR, ACEITAR, DESCARTAR, RECUPERAR, ACEITAR]


def nova_triagem() -> Triagem:
    evidencias, capacidade = carregar_triagem()
    return Triagem(evidencias, capacidade)


def nova_auditoria(seed: int = 2042) -> AuditoriaFinal:
    evidencias, capacidade = carregar_triagem()
    return AuditoriaFinal(seed, carregar_mapa(), evidencias, capacidade)


class TestVerificacoesDoLote(unittest.TestCase):

    def setUp(self):
        self.lote = preparar_lote(2042)
        self.ordenado = sorted(self.lote, key=chave_auditoria)

    def test_lote_em_ordem_passa(self):
        self.assertTrue(verificar_lote_ordenado(self.ordenado).passou)

    def test_lote_embaralhado_falha_e_diz_a_posicao(self):
        verificacao = verificar_lote_ordenado(self.lote)
        self.assertFalse(verificacao.passou)
        self.assertIn("posição", verificacao.detalhe)

    def test_lote_nao_ordenado_ainda_falha(self):
        self.assertFalse(verificar_lote_ordenado(None).passou)
        self.assertFalse(verificar_lote_integro(self.lote, None).passou)

    def test_integridade_passa_com_os_mesmos_registros(self):
        self.assertTrue(verificar_lote_integro(self.lote, self.ordenado).passou)

    def test_integridade_falha_com_registro_perdido_ou_duplicado(self):
        self.assertFalse(verificar_lote_integro(self.lote, self.ordenado[:-1]).passou)
        duplicado = self.ordenado[:-1] + [self.ordenado[0]]
        self.assertFalse(verificar_lote_integro(self.lote, duplicado).passou)


class TestVerificacaoDaCustodia(unittest.TestCase):

    def test_triagem_concluida_passa(self):
        triagem = nova_triagem()
        for tipo in SOLUCAO_DA_TRIAGEM:
            triagem.executar(tipo)
        verificacao = verificar_custodia(triagem)
        self.assertTrue(verificacao.passou)
        self.assertIn("E2, E4, E1, E6", verificacao.detalhe)

    def test_triagem_incompleta_falha(self):
        triagem = nova_triagem()
        self.assertFalse(verificar_custodia(triagem).passou)
        for tipo in SOLUCAO_DA_TRIAGEM[:-1]:
            triagem.executar(tipo)
        self.assertFalse(verificar_custodia(triagem).passou)


class TestVerificacoesDoCaminho(unittest.TestCase):

    def setUp(self):
        self.mapa = carregar_mapa()

    def test_caminho_valido_passa(self):
        self.assertTrue(verificar_caminho(self.mapa, list("ABDEF")).passou)
        self.assertTrue(verificar_caminho(self.mapa, list("ABDHIF")).passou)

    def test_caminho_que_viola_uma_porta_falha_com_o_motivo(self):
        verificacao = verificar_caminho(self.mapa, list("ACEF"))
        self.assertFalse(verificacao.passou)
        self.assertIn("exige a pista SEQ", verificacao.detalhe)

    def test_caminho_que_nao_chega_ao_destino_falha(self):
        verificacao = verificar_caminho(self.mapa, list("ABD"))
        self.assertFalse(verificacao.passou)
        self.assertIn("termina em D", verificacao.detalhe)

    def test_sem_caminho_registrado_falha(self):
        self.assertFalse(verificar_caminho(self.mapa, None).passou)
        self.assertFalse(verificar_pistas(self.mapa, None).passou)

    def test_caminho_sem_energia_suficiente_falha(self):
        mapa = dataclasses.replace(self.mapa, energia_inicial=3)
        verificacao = verificar_caminho(mapa, list("ABDEF"))
        self.assertFalse(verificacao.passou)
        self.assertIn("energia insuficiente", verificacao.detalhe)

    def test_pistas_das_portas_atravessadas(self):
        verificacao = verificar_pistas(self.mapa, list("ABDEF"))
        self.assertTrue(verificacao.passou)
        self.assertEqual(verificacao.detalhe, "pistas SEQ, AUT")
        # Pelo caminho de H e I só a porta AUT é atravessada.
        self.assertEqual(verificar_pistas(self.mapa, list("ABDHIF")).detalhe, "pistas AUT")

    def test_pistas_em_caminho_sem_portas(self):
        verificacao = verificar_pistas(self.mapa, list("ABD"))
        self.assertTrue(verificacao.passou)
        self.assertEqual(verificacao.detalhe, "nenhuma porta atravessada")

    def test_pistas_em_caminho_invalido_falha(self):
        self.assertFalse(verificar_pistas(self.mapa, list("ACEF")).passou)


class TestCenarioGrande(unittest.TestCase):

    def test_mesma_seed_gera_o_mesmo_mapa(self):
        self.assertEqual(
            descrever_mapa(preparar_cenario_grande(2042)),
            descrever_mapa(preparar_cenario_grande(2042)),
        )

    def test_cenario_sempre_tem_solucao(self):
        for seed in range(15):
            mapa = preparar_cenario_grande(seed)
            for indice in range(3):
                resultado = resolver(mapa, indice, ArvoreAVL())
                self.assertIsNotNone(resultado.caminho, f"seed {seed}")
                final = percorrer(mapa, resultado.caminho)
                self.assertEqual(final.posicao, mapa.destino)

    def test_cenario_e_maior_que_o_mapa_de_veridia(self):
        grande = preparar_cenario_grande(2042)
        self.assertEqual(len(grande.grafo.vertices()), 16)
        self.assertGreater(grande.energia_inicial, carregar_mapa().energia_inicial)
        self.assertGreater(limite_de_estados(grande), limite_de_estados(carregar_mapa()))


class TestLimiteDeEstados(unittest.TestCase):

    def test_mapa_de_veridia(self):
        # 9 vértices x 2^2 combinações de pistas x 7 valores de energia (0 a 6).
        self.assertEqual(limite_de_estados(carregar_mapa()), 252)

    def test_cada_pista_dobra_o_limite(self):
        grande = preparar_cenario_grande(2042)
        self.assertEqual(limite_de_estados(grande), 16 * 2 ** 3 * 13)


class TestComparacao(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.linhas = comparar_buscas([
            ("pequeno", carregar_mapa()),
            ("grande", preparar_cenario_grande(2042)),
        ])

    def test_tem_tres_buscas_por_cenario(self):
        self.assertEqual(len(self.linhas), 6)
        nomes = sorted((linha.cenario, linha.algoritmo) for linha in self.linhas)
        self.assertEqual(nomes, sorted(
            (cenario, busca)
            for cenario in ("pequeno", "grande")
            for busca in ("BFS", "DFS recursiva", "DFS iterativa")
        ))

    def test_tabela_sai_ordenada_por_estados_expandidos(self):
        expandidos = [linha.estados_expandidos for linha in self.linhas]
        self.assertEqual(expandidos, sorted(expandidos))

    def test_linhas_do_cenario_pequeno_batem_com_os_cenarios_da_arquitetura(self):
        pequeno = {linha.algoritmo: linha for linha in self.linhas if linha.cenario == "pequeno"}
        self.assertEqual(pequeno["BFS"].estados_expandidos, 25)
        self.assertEqual(pequeno["BFS"].custo, 4)
        self.assertEqual(pequeno["BFS"].caminho, list("ABDEF"))
        self.assertEqual(pequeno["DFS recursiva"].estados_expandidos, 18)
        self.assertEqual(pequeno["DFS recursiva"].custo, 6)

    def test_bfs_nunca_custa_mais_que_a_dfs(self):
        for cenario in ("pequeno", "grande"):
            linhas = {linha.algoritmo: linha for linha in self.linhas if linha.cenario == cenario}
            self.assertLessEqual(linhas["BFS"].custo, linhas["DFS recursiva"].custo)

    def test_linha_traz_a_altura_da_avl(self):
        for linha in self.linhas:
            self.assertGreater(linha.altura_avl, 0)


class TestAuditoria(unittest.TestCase):

    def test_auditoria_nova_tem_tudo_pendente(self):
        auditoria = nova_auditoria()
        self.assertFalse(auditoria.lote_aceito())
        self.assertFalse(auditoria.custodia_completa())
        self.assertFalse(auditoria.caminho_registrado())
        relatorio = auditoria.relatorio()
        self.assertFalse(relatorio.consistente)
        self.assertEqual(len(relatorio.verificacoes), 5)
        self.assertEqual([v.passou for v in relatorio.verificacoes], [False] * 5)
        self.assertIsNone(relatorio.caminho)

    def test_lote_da_auditoria_vem_da_seed_escolhida(self):
        self.assertEqual(nova_auditoria(7).lote, preparar_lote(7))
        self.assertNotEqual(nova_auditoria(7).lote, nova_auditoria(8).lote)

    def test_criterio_errado_deixa_o_lote_recusado(self):
        auditoria = nova_auditoria()
        auditoria.ordenar(1, 0)
        self.assertFalse(auditoria.lote_aceito())
        self.assertFalse(auditoria.relatorio().verificacoes[0].passou)

    def test_validacao_do_caminho_manual_minimo(self):
        auditoria = nova_auditoria()
        for destino in "BDEF":
            auditoria.exploracao.mover(destino)
        validacao = auditoria.registrar_caminho_manual()
        self.assertEqual(validacao.custo_do_jogador, 4)
        self.assertEqual(validacao.custo_minimo, 4)
        self.assertEqual(validacao.movimentos_a_mais, 0)
        self.assertEqual(auditoria.caminho, list("ABDEF"))

    def test_validacao_do_caminho_manual_mais_longo(self):
        auditoria = nova_auditoria()
        for destino in "BDHIF":
            auditoria.exploracao.mover(destino)
        validacao = auditoria.registrar_caminho_manual()
        self.assertEqual(validacao.custo_do_jogador, 5)
        self.assertEqual(validacao.custo_minimo, 4)
        self.assertEqual(validacao.movimentos_a_mais, 1)

    def test_caminho_pedido_ao_solver_fica_registrado(self):
        auditoria = nova_auditoria()
        resultado = auditoria.pedir_caminho_ao_solver(1)
        self.assertEqual(auditoria.caminho, resultado.caminho)
        self.assertEqual(auditoria.origem_do_caminho, "DFS recursiva")
        self.assertTrue(auditoria.caminho_registrado())
        relatorio = auditoria.relatorio()
        self.assertEqual(relatorio.custo, 6)
        self.assertEqual(relatorio.estados_expandidos, 18)


if __name__ == "__main__":
    unittest.main()
