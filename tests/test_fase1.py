"""Testes de jogo/fase1.py: preparo do lote e regras R1.1 e R1.2."""

import unittest

from jogo.fase1 import (
    ALGORITMOS,
    CRITERIOS,
    TAMANHO_DO_LOTE,
    chave_auditoria,
    descrever_inversao,
    ordenar_lote,
    preparar_lote,
    verificar_integridade,
)
from modelo.registro import Registro

INDICE_DA_CHAVE_DA_AUDITORIA = 3


def registro(id_registro: str, zona: int, secao: int, horario: str) -> Registro:
    return Registro(id_registro, zona, secao, 101, horario, "PENDENTE")


class TestPrepararLote(unittest.TestCase):

    def test_mesma_seed_gera_o_mesmo_lote_embaralhado(self):
        self.assertEqual(preparar_lote(2042), preparar_lote(2042))

    def test_seeds_diferentes_geram_lotes_diferentes(self):
        self.assertNotEqual(preparar_lote(1), preparar_lote(2))

    def test_lote_tem_doze_registros_com_ids_unicos(self):
        lote = preparar_lote(2042)
        self.assertEqual(len(lote), TAMANHO_DO_LOTE)
        self.assertEqual(len({r.id_registro for r in lote}), TAMANHO_DO_LOTE)

    def test_lote_chega_fora_de_ordem(self):
        for seed in range(30):
            lote = preparar_lote(seed)
            self.assertNotEqual(lote, sorted(lote, key=chave_auditoria), f"seed {seed}")


class TestRegrasDaFase(unittest.TestCase):

    def test_chave_da_auditoria_aprova_com_os_tres_algoritmos(self):
        for seed in range(30):
            lote = preparar_lote(seed)
            for indice_algoritmo in range(len(ALGORITMOS)):
                resultado = ordenar_lote(lote, INDICE_DA_CHAVE_DA_AUDITORIA, indice_algoritmo)
                self.assertTrue(resultado.aprovado, f"seed {seed}")
                self.assertIsNone(resultado.posicao_inversao)
                self.assertTrue(resultado.integro)
                self.assertEqual(resultado.ordenado, sorted(lote, key=chave_auditoria))

    def test_criterios_incompletos_sao_recusados_em_qualquer_algoritmo(self):
        for seed in range(30):
            lote = preparar_lote(seed)
            for indice_criterio in range(INDICE_DA_CHAVE_DA_AUDITORIA):
                for indice_algoritmo in range(len(ALGORITMOS)):
                    resultado = ordenar_lote(lote, indice_criterio, indice_algoritmo)
                    self.assertFalse(
                        resultado.aprovado,
                        f"seed {seed}, critério {indice_criterio}, algoritmo {indice_algoritmo}",
                    )
                    self.assertIsNotNone(resultado.posicao_inversao)
                    self.assertTrue(resultado.integro)

    def test_ordenar_nao_altera_o_lote_original(self):
        lote = preparar_lote(7)
        copia = list(lote)
        ordenar_lote(lote, INDICE_DA_CHAVE_DA_AUDITORIA, 0)
        self.assertEqual(lote, copia)

    def test_resultado_traz_nomes_e_metricas(self):
        resultado = ordenar_lote(preparar_lote(7), 1, 2)
        self.assertEqual(resultado.criterio, CRITERIOS[1][0])
        self.assertEqual(resultado.algoritmo, ALGORITMOS[2][0])
        self.assertGreater(resultado.metricas.comparacoes, 0)


class TestIntegridade(unittest.TestCase):

    def setUp(self):
        self.a = registro("VR-0001", 1, 1, "18:00:00")
        self.b = registro("VR-0002", 1, 2, "18:00:01")
        self.c = registro("VR-0003", 2, 1, "18:00:02")

    def test_mesmos_registros_em_outra_ordem(self):
        self.assertTrue(verificar_integridade([self.a, self.b, self.c], [self.c, self.a, self.b]))

    def test_registro_perdido(self):
        self.assertFalse(verificar_integridade([self.a, self.b, self.c], [self.a, self.b]))

    def test_registro_duplicado_no_lugar_de_outro(self):
        self.assertFalse(verificar_integridade([self.a, self.b, self.c], [self.a, self.b, self.b]))

    def test_lotes_vazios(self):
        self.assertTrue(verificar_integridade([], []))


class TestMensagemDeInversao(unittest.TestCase):

    def test_mostra_a_posicao_e_os_dois_vizinhos(self):
        vetor = [
            registro("VR-0001", 3, 14, "18:42:10"),
            registro("VR-0002", 3, 9, "17:10:00"),
        ]
        mensagem = descrever_inversao(vetor, 0)
        self.assertEqual(
            mensagem,
            "posição 1: zona 03 seção 014 horário 18:42:10 (VR-0001) "
            "vem antes de zona 03 seção 009 horário 17:10:00 (VR-0002)",
        )


if __name__ == "__main__":
    unittest.main()
