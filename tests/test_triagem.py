"""Testes da Fase 2: jogo/regras_triagem.py, jogo/fase2.py e a carga de dados/triagem.json."""

import unittest

from dados.carregador import carregar_triagem
from estruturas.lista_ligada import ListaDupla
from estruturas.pilha import Pilha
from jogo.fase2 import ACEITAR, DESCARTAR, RECUPERAR, RETER, TIPOS_DE_ACAO, Acao, Triagem
from jogo.regras_triagem import pode_custodiar, pode_descartar, pode_reter
from modelo.evidencia import CONFERIDA, DIVERGENTE, Evidencia

# Solução de referência da seção 6 da arquitetura. Só existe aqui, como valor esperado.
SOLUCAO_DE_REFERENCIA = [RETER, ACEITAR, DESCARTAR, ACEITAR, DESCARTAR, RECUPERAR, ACEITAR]


def nova_triagem() -> Triagem:
    """Monta a fase com os dados reais de dados/triagem.json."""
    evidencias, capacidade = carregar_triagem()
    return Triagem(evidencias, capacidade)


def triagem_apos(acoes: list[str]) -> Triagem:
    """Monta a fase e executa a sequência de ações dada."""
    triagem = nova_triagem()
    for tipo in acoes:
        triagem.executar(tipo)
    return triagem


class TestCargaDaTriagem(unittest.TestCase):

    def test_le_as_seis_evidencias_na_ordem_de_chegada(self):
        evidencias, capacidade = carregar_triagem()
        self.assertEqual([e.codigo for e in evidencias], ["E1", "E2", "E3", "E4", "E5", "E6"])
        self.assertEqual(capacidade, 2)
        self.assertEqual(evidencias[0], Evidencia("E1", CONFERIDA, 3))
        self.assertEqual(evidencias[2], Evidencia("E3", DIVERGENTE, 0))


class TestValidadores(unittest.TestCase):

    def test_pode_custodiar_aceita_conferida_em_lista_vazia(self):
        permitido, _ = pode_custodiar(ListaDupla(), Evidencia("E1", CONFERIDA, 3))
        self.assertTrue(permitido)

    def test_pode_custodiar_aceita_lacre_maior_que_o_ultimo(self):
        lista = ListaDupla()
        lista.inserir_fim(Evidencia("E2", CONFERIDA, 1))
        permitido, _ = pode_custodiar(lista, Evidencia("E4", CONFERIDA, 2))
        self.assertTrue(permitido)

    def test_pode_custodiar_recusa_lacre_menor_ou_igual(self):
        lista = ListaDupla()
        lista.inserir_fim(Evidencia("E1", CONFERIDA, 3))
        permitido, mensagem = pode_custodiar(lista, Evidencia("E2", CONFERIDA, 1))
        self.assertFalse(permitido)
        self.assertIn("E2", mensagem)
        self.assertIn("lacre", mensagem)
        permitido, _ = pode_custodiar(lista, Evidencia("EX", CONFERIDA, 3))
        self.assertFalse(permitido)

    def test_pode_custodiar_recusa_divergente(self):
        permitido, mensagem = pode_custodiar(ListaDupla(), Evidencia("E3", DIVERGENTE, 0))
        self.assertFalse(permitido)
        self.assertIn("DIVERGENTE", mensagem)

    def test_pode_custodiar_nao_altera_a_lista(self):
        lista = ListaDupla()
        lista.inserir_fim(Evidencia("E1", CONFERIDA, 3))
        pode_custodiar(lista, Evidencia("E6", CONFERIDA, 4))
        pode_custodiar(lista, Evidencia("E2", CONFERIDA, 1))
        self.assertEqual(len(lista), 1)

    def test_pode_reter_aceita_enquanto_ha_espaco(self):
        pilha = Pilha()
        evidencia = Evidencia("E1", CONFERIDA, 3)
        self.assertTrue(pode_reter(pilha, evidencia, 2)[0])
        pilha.push(evidencia)
        self.assertTrue(pode_reter(pilha, evidencia, 2)[0])

    def test_pode_reter_recusa_pilha_cheia(self):
        pilha = Pilha()
        pilha.push(Evidencia("E1", CONFERIDA, 3))
        pilha.push(Evidencia("E2", CONFERIDA, 1))
        permitido, mensagem = pode_reter(pilha, Evidencia("E3", DIVERGENTE, 0), 2)
        self.assertFalse(permitido)
        self.assertIn("E3", mensagem)
        self.assertEqual(len(pilha), 2)

    def test_pode_descartar_aceita_divergente(self):
        self.assertTrue(pode_descartar(Evidencia("E3", DIVERGENTE, 0))[0])

    def test_pode_descartar_recusa_conferida(self):
        permitido, mensagem = pode_descartar(Evidencia("E4", CONFERIDA, 2))
        self.assertFalse(permitido)
        self.assertEqual(mensagem, "E4 não pode ser descartada: está CONFERIDA")


class TestAcoes(unittest.TestCase):

    def test_estado_inicial(self):
        triagem = nova_triagem()
        self.assertEqual(
            triagem.retrato(),
            (("E1", "E2", "E3", "E4", "E5", "E6"), (), (), ()),
        )
        self.assertFalse(triagem.venceu())
        self.assertTrue(triagem.historico.esta_vazia())

    def test_consultar_nao_altera_nada(self):
        triagem = nova_triagem()
        antes = triagem.retrato()
        conseguiu, mensagem = triagem.consultar()
        self.assertTrue(conseguiu)
        self.assertIn("E1", mensagem)
        self.assertEqual(triagem.retrato(), antes)
        self.assertTrue(triagem.historico.esta_vazia())

    def test_cada_acao_move_o_item_certo(self):
        triagem = nova_triagem()
        self.assertTrue(triagem.executar(RETER)[0])
        self.assertEqual(triagem.retrato(), (("E2", "E3", "E4", "E5", "E6"), ("E1",), (), ()))
        self.assertTrue(triagem.executar(ACEITAR)[0])
        self.assertEqual(triagem.retrato(), (("E3", "E4", "E5", "E6"), ("E1",), ("E2",), ()))
        self.assertTrue(triagem.executar(DESCARTAR)[0])
        self.assertEqual(triagem.retrato(), (("E4", "E5", "E6"), ("E1",), ("E2",), ("E3",)))
        self.assertTrue(triagem.executar(ACEITAR)[0])
        self.assertTrue(triagem.executar(DESCARTAR)[0])
        self.assertTrue(triagem.executar(RECUPERAR)[0])
        self.assertEqual(triagem.retrato(), (("E6",), (), ("E2", "E4", "E1"), ("E3", "E5")))

    def test_recuperar_tira_sempre_o_topo_da_pilha(self):
        # Pilha: E4 (topo, lacre 2), E1 (lacre 3). Custódia: E2 (lacre 1).
        triagem = triagem_apos([RETER, ACEITAR, DESCARTAR, RETER])
        self.assertTrue(triagem.executar(RECUPERAR)[0])
        self.assertEqual(triagem.retrato(), (("E5", "E6"), ("E1",), ("E2", "E4"), ("E3",)))
        self.assertTrue(triagem.executar(RECUPERAR)[0])
        self.assertEqual(triagem.retrato(), (("E5", "E6"), (), ("E2", "E4", "E1"), ("E3",)))

    def test_acao_valida_entra_no_historico(self):
        triagem = triagem_apos([RETER, ACEITAR])
        self.assertEqual(len(triagem.historico), 2)
        self.assertEqual(triagem.historico.topo(), Acao(ACEITAR, Evidencia("E2", CONFERIDA, 1)))

    def test_tipo_desconhecido_levanta_erro(self):
        with self.assertRaises(ValueError):
            nova_triagem().executar("EXPLODIR")

    def test_solucao_de_referencia_leva_a_vitoria(self):
        triagem = nova_triagem()
        for tipo in SOLUCAO_DE_REFERENCIA:
            executou, mensagem = triagem.executar(tipo)
            self.assertTrue(executou, mensagem)
        self.assertTrue(triagem.venceu())
        self.assertEqual(triagem.retrato(), ((), (), ("E2", "E4", "E1", "E6"), ("E3", "E5")))

    def test_custodia_final_esta_em_ordem_crescente_de_lacre(self):
        triagem = triagem_apos(SOLUCAO_DE_REFERENCIA)
        lacres = [e.ordem_custodia for e in triagem.custodia]
        self.assertEqual(lacres, [1, 2, 3, 4])
        self.assertEqual([e.codigo for e in triagem.custodia.reverso()], ["E6", "E1", "E4", "E2"])

    def test_nao_ha_vitoria_antes_da_ultima_acao(self):
        triagem = nova_triagem()
        for tipo in SOLUCAO_DE_REFERENCIA[:-1]:
            triagem.executar(tipo)
            self.assertFalse(triagem.venceu())


class TestRecusas(unittest.TestCase):

    def conferir_recusa(self, triagem: Triagem, tipo: str, trecho: str) -> None:
        """A ação é recusada com o motivo esperado e nada muda, nem o histórico."""
        antes = triagem.retrato()
        historico_antes = len(triagem.historico)
        executou, mensagem = triagem.executar(tipo)
        self.assertFalse(executou)
        self.assertIn(trecho, mensagem)
        self.assertEqual(triagem.retrato(), antes)
        self.assertEqual(len(triagem.historico), historico_antes)

    def test_descartar_conferida(self):
        self.conferir_recusa(nova_triagem(), DESCARTAR, "E1 não pode ser descartada: está CONFERIDA")

    def test_aceitar_com_lacre_menor(self):
        # E1 (lacre 3) aceita; E2 (lacre 1) não pode vir depois.
        self.conferir_recusa(triagem_apos([ACEITAR]), ACEITAR, "E2 não pode entrar na custódia")

    def test_aceitar_divergente(self):
        self.conferir_recusa(triagem_apos([RETER, ACEITAR]), ACEITAR, "está DIVERGENTE")

    def test_reter_com_pilha_cheia(self):
        self.conferir_recusa(triagem_apos([RETER, RETER]), RETER, "já está cheia")

    def test_recuperar_com_pilha_vazia(self):
        self.conferir_recusa(nova_triagem(), RECUPERAR, "a pilha de retenção está vazia")

    def test_recuperar_item_com_lacre_menor_que_o_ultimo(self):
        # Pilha: E2 (topo, lacre 1), E1. Custódia: E4 (lacre 2). E2 não entra mais.
        triagem = triagem_apos([RETER, RETER, DESCARTAR, ACEITAR])
        self.assertEqual(triagem.retrato(), (("E5", "E6"), ("E2", "E1"), ("E4",), ("E3",)))
        self.conferir_recusa(triagem, RECUPERAR, "E2 não pode entrar na custódia")

    def test_recuperar_divergente_retida(self):
        # E3 divergente pode ser retida, mas nunca recuperada.
        triagem = triagem_apos([RETER, ACEITAR, RETER])
        self.conferir_recusa(triagem, RECUPERAR, "está DIVERGENTE")

    def test_acoes_com_fila_vazia(self):
        triagem = triagem_apos(SOLUCAO_DE_REFERENCIA)
        for tipo in (ACEITAR, RETER, DESCARTAR):
            self.conferir_recusa(triagem, tipo, "a fila de entrada está vazia")
        conseguiu, mensagem = triagem.consultar()
        self.assertFalse(conseguiu)
        self.assertIn("vazia", mensagem)


class TestDesfazer(unittest.TestCase):

    def test_desfazer_sem_historico(self):
        triagem = nova_triagem()
        antes = triagem.retrato()
        desfez, mensagem = triagem.desfazer()
        self.assertFalse(desfez)
        self.assertIn("não há ação", mensagem)
        self.assertEqual(triagem.retrato(), antes)

    def test_desfazer_restaura_o_estado_anterior_apos_cada_tipo_de_acao(self):
        for quantidade in range(1, len(SOLUCAO_DE_REFERENCIA) + 1):
            with self.subTest(acoes=quantidade):
                triagem = triagem_apos(SOLUCAO_DE_REFERENCIA[:quantidade])
                esperado = triagem_apos(SOLUCAO_DE_REFERENCIA[:quantidade - 1])
                desfez, _ = triagem.desfazer()
                self.assertTrue(desfez)
                self.assertEqual(triagem.retrato(), esperado.retrato())
                self.assertEqual(len(triagem.historico), quantidade - 1)

    def test_desfazer_varias_vezes_volta_ao_inicio(self):
        triagem = triagem_apos(SOLUCAO_DE_REFERENCIA)
        for _ in SOLUCAO_DE_REFERENCIA:
            self.assertTrue(triagem.desfazer()[0])
        self.assertEqual(triagem.retrato(), nova_triagem().retrato())
        self.assertTrue(triagem.historico.esta_vazia())
        self.assertFalse(triagem.desfazer()[0])

    def test_desfaz_primeiro_a_acao_mais_recente(self):
        triagem = triagem_apos([RETER, ACEITAR])
        _, mensagem = triagem.desfazer()
        self.assertIn("ACEITAR E2", mensagem)
        _, mensagem = triagem.desfazer()
        self.assertIn("RETER E1", mensagem)

    def test_pode_continuar_jogando_depois_de_desfazer(self):
        # Entra no beco aceitando E1, desfaz e segue pela solução.
        triagem = triagem_apos([ACEITAR])
        triagem.desfazer()
        for tipo in SOLUCAO_DE_REFERENCIA:
            self.assertTrue(triagem.executar(tipo)[0])
        self.assertTrue(triagem.venceu())

    def test_recusa_nao_entra_no_historico_nem_atrapalha_o_desfazer(self):
        triagem = triagem_apos([RETER, DESCARTAR, ACEITAR])   # DESCARTAR E2 é recusada
        self.assertEqual(len(triagem.historico), 2)
        triagem.desfazer()
        self.assertEqual(triagem.retrato(), triagem_apos([RETER]).retrato())


class TestReinicio(unittest.TestCase):

    def test_reiniciar_volta_ao_estado_inicial_e_limpa_o_historico(self):
        triagem = triagem_apos([RETER, ACEITAR, DESCARTAR])
        triagem.reiniciar()
        self.assertEqual(triagem.retrato(), nova_triagem().retrato())
        self.assertTrue(triagem.historico.esta_vazia())
        self.assertFalse(triagem.desfazer()[0])


class TestBecos(unittest.TestCase):

    def test_aceitar_e1_primeiro_e_valido_mas_leva_a_um_beco(self):
        # E1 (lacre 3) na custódia: E2 e E4 não entram mais. Retendo as duas,
        # a pilha enche; E3 é descartada e depois nada mais é aceito.
        triagem = triagem_apos([ACEITAR, RETER, DESCARTAR, RETER])
        self.assertEqual(triagem.retrato(), (("E5", "E6"), ("E4", "E2"), ("E1",), ("E3",)))
        self.assertFalse(triagem.sem_saida())      # ainda dá para descartar E5
        triagem.executar(DESCARTAR)
        triagem.executar(ACEITAR)                  # E6, lacre 4
        self.assertTrue(triagem.sem_saida())
        self.assertFalse(triagem.venceu())
        self.assertEqual(triagem.acoes_possiveis(), [])

    def test_estado_inicial_e_vitoria_nao_sao_becos(self):
        self.assertFalse(nova_triagem().sem_saida())
        self.assertFalse(triagem_apos(SOLUCAO_DE_REFERENCIA).sem_saida())

    def test_acoes_possiveis_no_inicio(self):
        self.assertEqual(nova_triagem().acoes_possiveis(), [ACEITAR, RETER])


class TestEspacoDeEstados(unittest.TestCase):
    """Confere os números da seção 6 da arquitetura explorando todas as jogadas.

    A exploração usa só `executar`, o mesmo motor do modo manual. O `set` e
    o `dict` daqui são gabarito de teste, não fazem parte do jogo.
    """

    @classmethod
    def setUpClass(cls):
        inicio = nova_triagem()
        cls.passos = {inicio.retrato(): 0}       # retrato -> menor número de ações
        cls.becos = set()
        cls.vitorias = set()
        fronteira = [[]]                          # sequências de ações a explorar
        while fronteira:
            proxima_fronteira = []
            for sequencia in fronteira:
                triagem = triagem_apos(sequencia)
                if triagem.venceu():
                    cls.vitorias.add(triagem.retrato())
                if triagem.sem_saida():
                    cls.becos.add(triagem.retrato())
                for tipo in TIPOS_DE_ACAO:
                    filho = triagem_apos(sequencia)
                    executou, _ = filho.executar(tipo)
                    if executou and filho.retrato() not in cls.passos:
                        cls.passos[filho.retrato()] = len(sequencia) + 1
                        proxima_fronteira.append(sequencia + [tipo])
            fronteira = proxima_fronteira

    def test_48_estados_alcancaveis(self):
        self.assertEqual(len(self.passos), 48)

    def test_11_becos_sem_saida(self):
        self.assertEqual(len(self.becos), 11)

    def test_uma_unica_configuracao_de_vitoria_em_7_acoes(self):
        self.assertEqual(len(self.vitorias), 1)
        vitoria = next(iter(self.vitorias))
        self.assertEqual(vitoria[2], ("E2", "E4", "E1", "E6"))
        self.assertEqual(self.passos[vitoria], 7)


if __name__ == "__main__":
    unittest.main()
