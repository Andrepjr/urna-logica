"""Paridade: a interface web e o motor do jogo (o mesmo do terminal) dão o mesmo resultado."""

import unittest

from interface_web import api
from interface_web.sessao import Sessao
from jogo.fase1 import ALGORITMOS, CRITERIOS, ordenar_lote, preparar_lote
from jogo.progresso import Progresso


class TestParidadeDaFase1(unittest.TestCase):

    def test_metricas_e_veredito_iguais_aos_do_motor_em_todas_as_combinacoes(self):
        for seed in (2042, 7):
            for indice_criterio, chave_criterio in enumerate(api.CHAVES_DE_CRITERIO):
                for indice_algoritmo, chave_algoritmo in enumerate(api.CHAVES_DE_ALGORITMO):
                    with self.subTest(seed=seed, criterio=chave_criterio, algoritmo=chave_algoritmo):
                        direto = ordenar_lote(preparar_lote(seed), indice_criterio, indice_algoritmo)
                        resposta = api.executar_acao(Sessao(seed), {
                            "fase": 1, "tipo": "ordenar",
                            "params": {"criterio": chave_criterio, "algoritmo": chave_algoritmo},
                        })
                        resultado = resposta["estado"]["resultado"]
                        self.assertEqual(resultado["comparacoes"], direto.metricas.comparacoes)
                        self.assertEqual(resultado["movimentacoes"], direto.metricas.movimentacoes)
                        self.assertEqual(resultado["ok"], direto.aprovado)
                        self.assertEqual(resultado["inversao"], direto.posicao_inversao)
                        self.assertEqual(resultado["criterio"], CRITERIOS[indice_criterio][0])
                        self.assertEqual(resultado["algoritmo"], ALGORITMOS[indice_algoritmo][0])
                        self.assertEqual([r["id"] for r in resposta["estado"]["lote"]],
                                         [r.id_registro for r in direto.ordenado])

    def test_mesma_sequencia_de_acoes_chega_ao_mesmo_estado_e_aos_mesmos_selos(self):
        """Critério errado, depois o certo: pela API e pelo motor, como faria o terminal."""
        sequencia = [(1, 0), (2, 1), (3, 2)]        # (índice do critério, índice do algoritmo)

        # Pelo motor, do jeito que a tela do terminal faz.
        progresso = Progresso(2042)
        lote = preparar_lote(2042)
        for indice_criterio, indice_algoritmo in sequencia:
            direto = ordenar_lote(lote, indice_criterio, indice_algoritmo)
            if direto.aprovado:
                progresso.conceder_selo(1)

        # Pela API.
        sessao = Sessao(2042)
        for indice_criterio, indice_algoritmo in sequencia:
            resposta = api.executar_acao(sessao, {
                "fase": 1, "tipo": "ordenar",
                "params": {"criterio": api.CHAVES_DE_CRITERIO[indice_criterio],
                           "algoritmo": api.CHAVES_DE_ALGORITMO[indice_algoritmo]},
            })

        self.assertEqual(resposta["selos"], [progresso.tem_selo(fase) for fase in range(1, 6)])
        self.assertEqual([r["id"] for r in resposta["estado"]["lote"]],
                         [r.id_registro for r in direto.ordenado])
        self.assertEqual([e["ok"] for e in resposta["estado"]["execucoes"]], [False, False, True])

    def test_lote_da_web_e_o_mesmo_do_terminal(self):
        for seed in (2042, 1, 99):
            lote_da_web = [r["id"] for r in api.estado_da_fase1(Sessao(seed))["lote"]]
            self.assertEqual(lote_da_web, [r.id_registro for r in preparar_lote(seed)])

    def test_ordem_final_da_tela_e_a_ordem_que_o_motor_aceita(self):
        sessao = Sessao(2042)
        ordem_final = api.estado_da_fase1(sessao)["ordem_final"]
        aceito = ordenar_lote(preparar_lote(2042), 3, 1).ordenado
        self.assertEqual([ordem_final[r.id_registro] for r in aceito], list(range(1, 13)))


if __name__ == "__main__":
    unittest.main()
