"""Testes de jogo/fase4.py."""

import unittest

from dados.carregador import carregar_mapa
from jogo.fase4 import CofreDosEstados, explicar_diferenca, montar_pares
from jogo.regras_mapa import percorrer
from modelo.estado import Estado

# Respostas esperadas para "são o mesmo estado?", conforme a seção 8 da arquitetura.
RESPOSTAS_CERTAS = [False, False, True]


def estado(posicao: str, pistas=(), portas=(), energia: int = 4) -> Estado:
    return Estado(posicao, frozenset(pistas), frozenset(portas), energia)


class TestPares(unittest.TestCase):

    def setUp(self):
        self.pares = montar_pares(carregar_mapa())

    def test_sao_tres_pares(self):
        self.assertEqual(len(self.pares), 3)

    def test_par_1_mesmo_local_e_energia_com_pistas_diferentes(self):
        primeira = self.pares[0].primeira.estado
        segunda = self.pares[0].segunda.estado
        self.assertEqual((primeira.posicao, segunda.posicao), ("G", "G"))
        self.assertEqual((primeira.energia, segunda.energia), (4, 4))
        self.assertEqual(primeira.pistas, frozenset({"SEQ"}))
        self.assertEqual(segunda.pistas, frozenset())
        self.assertNotEqual(primeira.chave(), segunda.chave())

    def test_par_2_mesmo_local_e_pistas_com_energias_diferentes(self):
        primeira = self.pares[1].primeira.estado
        segunda = self.pares[1].segunda.estado
        self.assertEqual(primeira, estado("B", ["SEQ"], ["C-E", "D-E"], 5))
        self.assertEqual(segunda, estado("B", ["SEQ"], ["C-E", "D-E"], 3))
        self.assertNotEqual(primeira.chave(), segunda.chave())

    def test_todas_as_situacoes_sao_alcancaveis_andando_pelo_mapa(self):
        """Nenhuma situação é montada à mão: cada descrição traz a trilha que leva até ela."""
        mapa = carregar_mapa()
        for par in self.pares:
            for configuracao in (par.primeira, par.segunda):
                trilha = configuracao.descricao.split("vindo por ")[1].split("-")
                self.assertEqual(percorrer(mapa, trilha), configuracao.estado)

    def test_par_3_caminhos_diferentes_levam_ao_mesmo_estado(self):
        par = self.pares[2]
        self.assertNotEqual(par.primeira.descricao, par.segunda.descricao)
        self.assertEqual(par.primeira.estado, par.segunda.estado)
        self.assertEqual(par.primeira.estado.chave(), par.segunda.estado.chave())
        self.assertEqual(par.primeira.estado.posicao, "D")
        self.assertEqual(par.primeira.estado.energia, 2)


class TestCofre(unittest.TestCase):

    def setUp(self):
        self.cofre = CofreDosEstados(carregar_mapa())

    def test_respostas_certas_dao_o_selo(self):
        for resposta in RESPOSTAS_CERTAS:
            self.assertFalse(self.cofre.terminou())
            veredito = self.cofre.responder(resposta)
            self.assertTrue(veredito.acertou)
        self.assertTrue(self.cofre.terminou())
        self.assertTrue(self.cofre.venceu())
        self.assertEqual(self.cofre.acertos, 3)

    def test_um_erro_impede_o_selo(self):
        self.assertFalse(self.cofre.responder(True).acertou)    # par 1: são diferentes
        self.cofre.responder(False)
        self.cofre.responder(True)
        self.assertTrue(self.cofre.terminou())
        self.assertFalse(self.cofre.venceu())
        self.assertEqual(self.cofre.acertos, 2)

    def test_estados_diferentes_geram_duas_insercoes_aceitas(self):
        veredito = self.cofre.responder(False)
        self.assertFalse(veredito.sao_iguais)
        self.assertTrue(veredito.primeira_inserida)
        self.assertTrue(veredito.segunda_inserida)
        self.assertEqual(len(self.cofre.arvore), 2)

    def test_estados_iguais_tem_a_segunda_insercao_recusada(self):
        self.cofre.responder(False)
        self.cofre.responder(False)
        veredito = self.cofre.responder(True)
        self.assertTrue(veredito.sao_iguais)
        self.assertTrue(veredito.primeira_inserida)
        self.assertFalse(veredito.segunda_inserida)
        self.assertEqual(len(self.cofre.arvore), 5)

    def test_a_resposta_errada_nao_muda_o_que_a_avl_faz(self):
        veredito = self.cofre.responder(True)
        self.assertFalse(veredito.acertou)
        self.assertTrue(veredito.segunda_inserida)

    def test_fase_nova_comeca_do_primeiro_par(self):
        self.cofre.responder(True)
        novo = CofreDosEstados(carregar_mapa())
        self.assertEqual(novo.indice, 0)
        self.assertEqual(novo.acertos, 0)
        self.assertEqual(len(novo.arvore), 0)
        self.assertFalse(novo.venceu())


class TestExplicacao(unittest.TestCase):

    def test_estados_iguais(self):
        texto = explicar_diferenca(estado("D", ["SEQ"]), estado("D", ["SEQ"]))
        self.assertIn("o caminho percorrido não faz parte do estado", texto)

    def test_aponta_cada_campo_diferente(self):
        self.assertIn("a posição", explicar_diferenca(estado("A"), estado("B")))
        self.assertIn("as pistas", explicar_diferenca(estado("D", ["AUT"]), estado("D")))
        self.assertIn("as portas", explicar_diferenca(estado("D", portas=["C-E"]), estado("D")))
        self.assertIn("a energia", explicar_diferenca(estado("A", energia=6), estado("A", energia=4)))

    def test_aponta_varios_campos_de_uma_vez(self):
        texto = explicar_diferenca(estado("D", ["AUT"], energia=6), estado("D", energia=4))
        self.assertIn("muda as pistas e a energia;", texto)
        texto = explicar_diferenca(estado("D", ["AUT"], ["E-F"], 6), estado("B", energia=4))
        self.assertIn("muda a posição, as pistas, as portas liberadas e a energia;", texto)


if __name__ == "__main__":
    unittest.main()
