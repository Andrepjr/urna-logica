"""Testes de interface_web/narracao.py: toda regra aponta para código que existe de verdade."""

import unittest

from interface_web import api, narracao


class TestRegras(unittest.TestCase):

    def test_toda_regra_aponta_para_uma_funcao_que_existe(self):
        for regra in narracao.REGRAS:
            with self.subTest(funcao=regra.funcao, trecho=regra.trecho):
                fonte = api.ler_fonte(regra.arquivo, regra.funcao)
                self.assertGreater(len(fonte["linhas"]), 0)

    def test_todo_trecho_aparece_no_codigo_da_funcao(self):
        """Se alguém editar a função e apagar a linha de uma regra, este teste acusa."""
        for regra in narracao.REGRAS:
            with self.subTest(funcao=regra.funcao, trecho=regra.trecho):
                linhas = api.ler_fonte(regra.arquivo, regra.funcao)["linhas"]
                ocorrencias = [linha for linha in linhas if regra.trecho in linha]
                self.assertGreaterEqual(len(ocorrencias), 1)

    def test_quando_e_antes_ou_depois(self):
        for regra in narracao.REGRAS:
            self.assertIn(regra.quando, (narracao.ANTES, narracao.DEPOIS))

    def test_toda_nota_aponta_para_uma_funcao_que_existe(self):
        for arquivo, funcao in narracao.NOTAS:
            with self.subTest(funcao=funcao):
                api.ler_fonte(arquivo, funcao)

    def test_ha_regras_para_os_tres_algoritmos_e_para_a_conferencia(self):
        for funcao in ("bubble_sort", "_merge_sort", "_intercalar", "_particionar",
                       "primeira_inversao", "ordenar_lote"):
            self.assertTrue(narracao.tem_regras(funcao), funcao)
        self.assertFalse(narracao.tem_regras("funcao_que_nao_existe"))

    def test_ha_regras_para_a_triagem_o_mapa_e_as_buscas(self):
        for funcao in ("Triagem.executar", "Triagem.validar", "Triagem.consultar", "pode_custodiar",
                       "pode_reter", "pode_descartar", "ExploracaoDoMapa.mover",
                       "ExploracaoDoMapa.desfazer", "explicar_bloqueio", "aplicar", "bfs", "_visitar"):
            self.assertTrue(narracao.tem_regras(funcao), funcao)

    def test_ha_regras_para_o_cofre_e_para_a_avl(self):
        for funcao in ("CofreDosEstados.responder", "ArvoreAVL.inserir", "ArvoreAVL._inserir",
                       "ArvoreAVL._rebalancear"):
            self.assertTrue(narracao.tem_regras(funcao), funcao)

    def test_ha_uma_regra_para_cada_tipo_de_rotacao(self):
        trechos = [regra.trecho for regra in narracao.REGRAS if regra.funcao == "ArvoreAVL._rebalancear"]
        for caso in ("LL", "RR", "LR", "RL"):
            self.assertIn(f'self.rotacoes["{caso}"] += 1', trechos)

    def test_so_regras_de_funcao_recursiva_pedem_a_pilha_de_chamadas(self):
        com_pilha = {regra.funcao for regra in narracao.REGRAS if regra.pilha}
        self.assertEqual(com_pilha, {"_visitar"})


class TestProcurar(unittest.TestCase):

    def test_acha_a_regra_pelo_trecho_da_linha(self):
        linha = "            if _vem_antes(vetor[i + 1], vetor[i], chave, metricas):\n"
        regra = narracao.procurar("bubble_sort", linha)
        self.assertIsNotNone(regra)
        self.assertEqual(regra.quando, narracao.ANTES)

    def test_linha_sem_regra_devolve_none(self):
        self.assertIsNone(narracao.procurar("bubble_sort", "    metricas = Metricas()\n"))

    def test_o_mesmo_trecho_em_outra_funcao_nao_casa(self):
        linha = "            if _vem_antes(vetor[i + 1], vetor[i], chave, metricas):\n"
        self.assertIsNone(narracao.procurar("merge_sort", linha))

    def test_troca_e_um_passo_do_tipo_depois(self):
        regra = narracao.procurar("bubble_sort", "                _trocar(vetor, i, i + 1, metricas)\n")
        self.assertEqual(regra.quando, narracao.DEPOIS)


if __name__ == "__main__":
    unittest.main()
