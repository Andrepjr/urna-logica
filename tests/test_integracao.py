"""Testes de integração: o solver e o modo manual obedecem às mesmas regras,
e uma auditoria completa (Fase 5) é fechada de ponta a ponta."""

import unittest

from dados.carregador import carregar_mapa, carregar_triagem
from estruturas.avl import ArvoreAVL
from jogo.fase2 import ACEITAR, DESCARTAR, RECUPERAR, RETER
from jogo.fase3 import ALGORITMOS_DE_BUSCA, ExploracaoDoMapa, resolver
from jogo.fase5 import AuditoriaFinal, preparar_cenario_grande
from jogo.progresso import Progresso
from jogo.regras_mapa import percorrer

SOLUCAO_DA_TRIAGEM = [RETER, ACEITAR, DESCARTAR, ACEITAR, DESCARTAR, RECUPERAR, ACEITAR]
INDICE_DA_CHAVE_DA_AUDITORIA = 3


def nova_auditoria() -> AuditoriaFinal:
    evidencias, capacidade = carregar_triagem()
    return AuditoriaFinal(2042, carregar_mapa(), evidencias, capacidade)


class TestSolverEManual(unittest.TestCase):

    def conferir(self, mapa) -> None:
        """Cada passo do caminho do solver é aceito como jogada manual, até o mesmo estado final."""
        for indice, (nome, _) in enumerate(ALGORITMOS_DE_BUSCA):
            with self.subTest(algoritmo=nome):
                resultado = resolver(mapa, indice, ArvoreAVL())
                exploracao = ExploracaoDoMapa(mapa)
                for destino in resultado.caminho[1:]:
                    moveu, mensagem = exploracao.mover(destino)
                    self.assertTrue(moveu, mensagem)
                self.assertTrue(exploracao.chegou())
                self.assertEqual(exploracao.caminho(), resultado.caminho)
                self.assertEqual(exploracao.custo(), resultado.custo)
                self.assertEqual(exploracao.estado, percorrer(mapa, resultado.caminho))
                # O estado final do jogador é o último estado que o solver expandiu.
                self.assertEqual(exploracao.estado.chave(), resultado.ordem_visita[-1])

    def test_caminho_do_solver_refeito_a_mao_no_mapa_de_veridia(self):
        self.conferir(carregar_mapa())

    def test_caminho_do_solver_refeito_a_mao_no_cenario_grande(self):
        self.conferir(preparar_cenario_grande(2042))

    def test_jogada_que_o_manual_recusa_o_solver_nunca_usa(self):
        mapa = carregar_mapa()
        exploracao = ExploracaoDoMapa(mapa)
        exploracao.mover("C")
        self.assertFalse(exploracao.mover("E")[0])      # porta SEQ fechada
        for indice in range(len(ALGORITMOS_DE_BUSCA)):
            resultado = resolver(mapa, indice, ArvoreAVL())
            for chave_filho, chave_pai in resultado.arvore.items():
                if chave_pai is not None and chave_pai[0] == "C" and chave_filho[0] == "E":
                    self.assertIn("SEQ", chave_pai[1])


class TestAuditoriaCompleta(unittest.TestCase):

    def test_partida_manual_completa_gera_relatorio_consistente(self):
        auditoria = nova_auditoria()
        progresso = Progresso(2042)

        # Etapa 1: ordenar o lote pela chave da auditoria com Merge Sort.
        ordenacao = auditoria.ordenar(INDICE_DA_CHAVE_DA_AUDITORIA, 1)
        self.assertTrue(ordenacao.aprovado)
        self.assertTrue(auditoria.lote_aceito())

        # Etapa 2: triagem.
        for tipo in SOLUCAO_DA_TRIAGEM:
            self.assertTrue(auditoria.triagem.executar(tipo)[0])
        self.assertTrue(auditoria.custodia_completa())

        # Etapa 3: percurso manual, validado pela BFS.
        for destino in "BDEF":
            self.assertTrue(auditoria.exploracao.mover(destino)[0])
        validacao = auditoria.registrar_caminho_manual()
        self.assertEqual(validacao.movimentos_a_mais, 0)

        # Etapa 4: relatório.
        relatorio = auditoria.relatorio()
        self.assertEqual([v.passou for v in relatorio.verificacoes], [True] * 5)
        self.assertTrue(relatorio.consistente)
        self.assertEqual(relatorio.caminho, list("ABDEF"))
        self.assertEqual(relatorio.origem_do_caminho, "manual")
        self.assertEqual(relatorio.custo, 4)
        self.assertEqual(relatorio.estados_expandidos, 25)

        # O quinto selo, somado aos outros quatro, abre o Cofre de Verificação.
        for fase in (1, 2, 3, 4):
            progresso.conceder_selo(fase)
        self.assertFalse(progresso.cofre_aberto())
        progresso.conceder_selo(5)
        self.assertTrue(progresso.cofre_aberto())

    def test_partida_com_o_solver_gera_relatorio_consistente(self):
        for indice, (nome, _) in enumerate(ALGORITMOS_DE_BUSCA):
            with self.subTest(algoritmo=nome):
                auditoria = nova_auditoria()
                auditoria.ordenar(INDICE_DA_CHAVE_DA_AUDITORIA, 2)
                for tipo in SOLUCAO_DA_TRIAGEM:
                    auditoria.triagem.executar(tipo)
                resultado = auditoria.pedir_caminho_ao_solver(indice)
                relatorio = auditoria.relatorio()
                self.assertTrue(relatorio.consistente)
                self.assertEqual(relatorio.origem_do_caminho, nome)
                self.assertEqual(relatorio.caminho, resultado.caminho)
                self.assertEqual(relatorio.custo, resultado.custo)
                self.assertEqual(relatorio.estados_expandidos, resultado.estados_expandidos)

    def test_uma_etapa_faltando_deixa_a_trilha_inconsistente(self):
        # Tudo feito, menos a triagem.
        auditoria = nova_auditoria()
        auditoria.ordenar(INDICE_DA_CHAVE_DA_AUDITORIA, 0)
        auditoria.pedir_caminho_ao_solver(0)
        relatorio = auditoria.relatorio()
        self.assertFalse(relatorio.consistente)
        self.assertEqual([v.passou for v in relatorio.verificacoes], [True, True, False, True, True])

    def test_lote_ordenado_pelo_criterio_errado_deixa_a_trilha_inconsistente(self):
        auditoria = nova_auditoria()
        auditoria.ordenar(2, 0)                         # zona e seção, sem o horário
        for tipo in SOLUCAO_DA_TRIAGEM:
            auditoria.triagem.executar(tipo)
        auditoria.pedir_caminho_ao_solver(0)
        relatorio = auditoria.relatorio()
        self.assertFalse(relatorio.consistente)
        self.assertEqual([v.passou for v in relatorio.verificacoes], [False, True, True, True, True])

    def test_refazer_a_etapa_que_falhou_conserta_o_relatorio(self):
        auditoria = nova_auditoria()
        auditoria.ordenar(0, 0)
        for tipo in SOLUCAO_DA_TRIAGEM:
            auditoria.triagem.executar(tipo)
        auditoria.pedir_caminho_ao_solver(0)
        self.assertFalse(auditoria.relatorio().consistente)
        auditoria.ordenar(INDICE_DA_CHAVE_DA_AUDITORIA, 0)
        self.assertTrue(auditoria.relatorio().consistente)


if __name__ == "__main__":
    unittest.main()
