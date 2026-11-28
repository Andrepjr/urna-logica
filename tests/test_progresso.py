"""Testes de jogo/progresso.py."""

import unittest

from jogo.progresso import TOTAL_DE_FASES, Progresso


class TestProgresso(unittest.TestCase):

    def test_partida_nova_nao_tem_selos_nem_historico(self):
        progresso = Progresso(2042)
        self.assertEqual(progresso.seed, 2042)
        self.assertEqual(progresso.total_de_selos(), 0)
        self.assertFalse(progresso.cofre_aberto())
        self.assertEqual(list(progresso.historico()), [])
        for fase in range(1, TOTAL_DE_FASES + 1):
            self.assertFalse(progresso.tem_selo(fase))
            self.assertEqual(progresso.reinicios(fase), 0)

    def test_conceder_selo(self):
        progresso = Progresso(1)
        self.assertTrue(progresso.conceder_selo(2))
        self.assertTrue(progresso.tem_selo(2))
        self.assertFalse(progresso.tem_selo(1))
        self.assertEqual(progresso.total_de_selos(), 1)

    def test_selo_repetido_nao_conta_duas_vezes(self):
        progresso = Progresso(1)
        progresso.conceder_selo(2)
        self.assertFalse(progresso.conceder_selo(2))
        self.assertEqual(progresso.total_de_selos(), 1)

    def test_cofre_abre_com_os_cinco_selos(self):
        progresso = Progresso(1)
        for fase in range(1, TOTAL_DE_FASES + 1):
            self.assertFalse(progresso.cofre_aberto())
            progresso.conceder_selo(fase)
        self.assertTrue(progresso.cofre_aberto())

    def test_reinicio_e_contado_e_mantem_o_selo(self):
        progresso = Progresso(1)
        progresso.conceder_selo(1)
        progresso.registrar_reinicio(1)
        progresso.registrar_reinicio(1)
        self.assertEqual(progresso.reinicios(1), 2)
        self.assertEqual(progresso.reinicios(2), 0)
        self.assertTrue(progresso.tem_selo(1))

    def test_historico_guarda_as_acoes_na_ordem(self):
        progresso = Progresso(1)
        progresso.registrar(2, "RETER E1")
        progresso.registrar(2, "ACEITAR E2")
        progresso.conceder_selo(2)
        self.assertEqual(
            list(progresso.historico()),
            ["Fase 2: RETER E1", "Fase 2: ACEITAR E2", "Fase 2: selo conquistado"],
        )
        self.assertEqual(progresso.tamanho_do_historico(), 3)

    def test_fase_invalida_levanta_erro(self):
        progresso = Progresso(1)
        for fase in (0, 6, -1):
            with self.assertRaises(ValueError):
                progresso.conceder_selo(fase)
            with self.assertRaises(ValueError):
                progresso.tem_selo(fase)
            with self.assertRaises(ValueError):
                progresso.registrar(fase, "x")
        self.assertEqual(list(progresso.historico()), [])


if __name__ == "__main__":
    unittest.main()
