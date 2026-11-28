"""Testes de interface_web/gravador.py."""

import linecache
import os
import sys
import unittest

from interface_web import narracao
from interface_web.gravador import RAIZ_DO_PROJETO, caminho_relativo, gravar
from jogo.fase1 import chave_auditoria, ordenar_lote, preparar_lote

CRITERIO_COMPLETO = 3
BUBBLE, MERGE, QUICK = 0, 1, 2


def gravar_ordenacao(indice_algoritmo: int, indice_criterio: int = CRITERIO_COMPLETO):
    return gravar(ordenar_lote, preparar_lote(2042), indice_criterio, indice_algoritmo)


class TestPassosDoBubble(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.gravacao = gravar_ordenacao(BUBBLE)
        cls.resultado = cls.gravacao.retorno

    def test_devolve_o_retorno_da_acao(self):
        self.assertTrue(self.resultado.aprovado)

    def test_grava_um_passo_por_comparacao(self):
        comparacoes = [p for p in self.gravacao.passos if p["funcao"] == "bubble_sort" and "cmp" in p["vis"]]
        self.assertEqual(len(comparacoes), self.resultado.metricas.comparacoes)
        self.assertEqual(len(comparacoes), 56)

    def test_grava_um_passo_por_troca(self):
        trocas = [p for p in self.gravacao.passos if p["funcao"] == "bubble_sort" and "swap" in p["vis"]]
        self.assertEqual(len(trocas) * 2, self.resultado.metricas.movimentacoes)

    def test_todo_passo_tem_arquivo_funcao_linha_e_texto(self):
        self.assertGreater(len(self.gravacao.passos), 0)
        for passo in self.gravacao.passos:
            self.assertEqual(sorted(passo), ["arquivo", "funcao", "linha", "texto", "vis"])
            self.assertTrue(os.path.isfile(os.path.join(RAIZ_DO_PROJETO, passo["arquivo"])))
            self.assertIsInstance(passo["linha"], int)
            self.assertIsInstance(passo["texto"], str)
            self.assertGreater(len(passo["texto"]), 0)
            self.assertIsInstance(passo["vis"], dict)

    def test_a_linha_gravada_e_a_linha_real_que_contem_o_trecho_da_regra(self):
        for passo in self.gravacao.passos:
            linha = linecache.getline(os.path.join(RAIZ_DO_PROJETO, passo["arquivo"]), passo["linha"])
            regra = narracao.procurar(passo["funcao"], linha)
            self.assertIsNotNone(regra, f"{passo['funcao']} linha {passo['linha']}: {linha!r}")
            self.assertEqual(regra.arquivo, passo["arquivo"])

    def test_primeiro_passo_mostra_o_lote_embaralhado_e_o_ultimo_retrato_o_lote_em_ordem(self):
        lote = preparar_lote(2042)
        self.assertEqual(self.gravacao.passos[0]["vis"]["snap"], [r.id_registro for r in lote])
        retratos = [p["vis"]["snap"] for p in self.gravacao.passos if "snap" in p["vis"]]
        self.assertEqual(retratos[-1], [r.id_registro for r in sorted(lote, key=chave_auditoria)])

    def test_passo_de_troca_mostra_o_vetor_depois_da_troca(self):
        retrato = self.gravacao.passos[0]["vis"]["snap"]
        for passo in self.gravacao.passos:
            if passo["funcao"] != "bubble_sort":
                continue
            if "swap" in passo["vis"]:
                i, j = passo["vis"]["swap"]
                esperado = list(retrato)
                esperado[i], esperado[j] = esperado[j], esperado[i]
                self.assertEqual(passo["vis"]["snap"], esperado)
            if "snap" in passo["vis"]:
                retrato = passo["vis"]["snap"]

    def test_lista_as_funcoes_chamadas_na_ordem_com_contagem(self):
        chamadas = self.gravacao.chamadas
        self.assertEqual(chamadas[0]["funcao"], "ordenar_lote")
        self.assertEqual(chamadas[0]["arquivo"], "jogo/fase1.py")
        por_nome = {c["funcao"]: c for c in chamadas}
        self.assertEqual(por_nome["bubble_sort"]["n"], 1)
        self.assertEqual(por_nome["_vem_antes"]["n"], 56)
        self.assertEqual(por_nome["primeira_inversao"]["n"], 1)
        self.assertEqual(por_nome["bubble_sort"]["nota"], "ordena comparando vizinhos")
        for chamada in chamadas:
            self.assertNotIn("<", chamada["funcao"])


class TestOutrosAlgoritmos(unittest.TestCase):

    def test_merge_grava_um_passo_por_comparacao(self):
        gravacao = gravar_ordenacao(MERGE)
        comparacoes = [p for p in gravacao.passos if p["funcao"] == "_intercalar"]
        self.assertEqual(len(comparacoes), gravacao.retorno.metricas.comparacoes)

    def test_quick_narra_pivo_comparacoes_e_trocas(self):
        gravacao = gravar_ordenacao(QUICK)
        passos = [p for p in gravacao.passos if p["funcao"] == "_particionar"]
        self.assertTrue(any("pivô escolhido" in p["texto"] for p in passos))
        self.assertTrue(any("cmp" in p["vis"] for p in passos))
        self.assertTrue(all("pivo" in p["vis"] for p in passos))

    def test_lote_recusado_termina_com_o_par_fora_de_ordem(self):
        gravacao = gravar_ordenacao(BUBBLE, indice_criterio=2)
        self.assertFalse(gravacao.retorno.aprovado)
        ultimo = gravacao.passos[-1]
        self.assertEqual(ultimo["funcao"], "primeira_inversao")
        posicao = gravacao.retorno.posicao_inversao
        self.assertEqual(ultimo["vis"]["bad"], [posicao, posicao + 1])
        self.assertIn("Lote recusado", ultimo["texto"])

    def test_gravar_nao_muda_o_resultado_da_ordenacao(self):
        for indice in (BUBBLE, MERGE, QUICK):
            direto = ordenar_lote(preparar_lote(2042), CRITERIO_COMPLETO, indice)
            gravado = gravar_ordenacao(indice).retorno
            self.assertEqual(gravado.ordenado, direto.ordenado)
            self.assertEqual(gravado.metricas.comparacoes, direto.metricas.comparacoes)
            self.assertEqual(gravado.metricas.movimentacoes, direto.metricas.movimentacoes)


class TestLigaEDesliga(unittest.TestCase):

    def test_o_trace_e_removido_depois_da_acao(self):
        antes = sys.gettrace()
        gravar_ordenacao(BUBBLE)
        self.assertIs(sys.gettrace(), antes)

    def test_o_trace_e_removido_mesmo_quando_a_acao_levanta_excecao(self):
        def acao_que_falha():
            raise RuntimeError("falha de propósito")

        antes = sys.gettrace()
        with self.assertRaises(RuntimeError):
            gravar(acao_que_falha)
        self.assertIs(sys.gettrace(), antes)

    def test_codigo_fora_das_pastas_observadas_nao_gera_passos(self):
        gravacao = gravar(lambda: sum([1, 2, 3]))
        self.assertEqual(gravacao.retorno, 6)
        self.assertEqual(gravacao.passos, [])
        self.assertEqual(gravacao.chamadas, [])

    def test_caminho_relativo_so_aceita_as_quatro_pastas(self):
        self.assertEqual(
            caminho_relativo(os.path.join(RAIZ_DO_PROJETO, "algoritmos", "ordenacao.py")),
            "algoritmos/ordenacao.py",
        )
        self.assertIsNone(caminho_relativo(os.path.join(RAIZ_DO_PROJETO, "interface", "menu.py")))
        self.assertIsNone(caminho_relativo(os.path.join(RAIZ_DO_PROJETO, "main.py")))
        self.assertIsNone(caminho_relativo(os.__file__))


if __name__ == "__main__":
    unittest.main()
