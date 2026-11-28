"""Testes de interface_web/gravador.py."""

import linecache
import os
import sys
import unittest

from dados.carregador import carregar_mapa, carregar_triagem
from estruturas.avl import ArvoreAVL
from interface_web import narracao
from interface_web.gravador import RAIZ_DO_PROJETO, caminho_relativo, gravar, passo_manual
from jogo.fase1 import chave_auditoria, ordenar_lote, preparar_lote
from jogo.fase2 import ACEITAR, RECUPERAR, RETER, Triagem
from jogo.fase3 import ExploracaoDoMapa, resolver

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


def nova_triagem() -> Triagem:
    evidencias, capacidade = carregar_triagem()
    return Triagem(evidencias, capacidade)


class TestPassosDaTriagem(unittest.TestCase):

    def test_aceitar_mostra_a_evidencia_em_transito_entre_a_fila_e_a_lista(self):
        triagem = nova_triagem()
        gravacao = gravar(triagem.executar, ACEITAR)
        self.assertEqual(gravacao.retorno[0], True)
        retratos = [p["vis"]["snap"] for p in gravacao.passos if "snap" in p["vis"]]
        self.assertEqual(retratos[0]["fila"][0], "E1")
        na_mao = [r for r in retratos if r["mao"] == "E1"]
        self.assertEqual(len(na_mao), 1)
        self.assertNotIn("E1", na_mao[0]["fila"])
        self.assertNotIn("E1", na_mao[0]["lista"])
        self.assertEqual(retratos[-1]["lista"], ["E1"])
        self.assertIsNone(retratos[-1]["mao"])

    def test_recusa_mostra_a_regra_conferida_e_nenhum_item_sai_do_lugar(self):
        triagem = nova_triagem()
        triagem.executar(ACEITAR)                    # E1, lacre 3
        antes = triagem.retrato()
        gravacao = gravar(triagem.executar, ACEITAR) # E2, lacre 1: recusada
        self.assertEqual(gravacao.retorno[0], False)
        self.assertEqual(triagem.retrato(), antes)
        textos = [p["texto"] for p in gravacao.passos]
        self.assertTrue(any("Segunda conferência" in texto and "não pode entrar" in texto for texto in textos))
        self.assertEqual(textos[-1], "O validador recusou: nada sai do lugar.")
        self.assertTrue(all(p["vis"].get("snap", {}).get("mao") is None for p in gravacao.passos))
        funcoes = [c["funcao"] for c in gravacao.chamadas]
        self.assertIn("pode_custodiar", funcoes)
        self.assertNotIn("Fila.dequeue", funcoes)

    def test_estrutura_vazia_vira_passo_e_nao_erro(self):
        gravacao = gravar(nova_triagem().executar, RECUPERAR)
        self.assertEqual(gravacao.retorno, (False, "a pilha de retenção está vazia"))
        self.assertIn("A pilha de retenção está vazia: não há o que recuperar.",
                      [p["texto"] for p in gravacao.passos])

    def test_reter_chama_as_estruturas_reais(self):
        gravacao = gravar(nova_triagem().executar, RETER)
        funcoes = [c["funcao"] for c in gravacao.chamadas]
        for esperada in ("Triagem.executar", "Triagem.validar", "pode_reter", "Fila.dequeue", "Pilha.push"):
            self.assertIn(esperada, funcoes)


class TestPassosDoMapa(unittest.TestCase):

    def test_movimento_bloqueado_mostra_a_porta_e_nao_muda_o_estado(self):
        exploracao = ExploracaoDoMapa(carregar_mapa())
        exploracao.mover("C")
        antes = exploracao.estado
        gravacao = gravar(exploracao.mover, "E")
        self.assertEqual(gravacao.retorno, (False, "bloqueado: a passagem para E exige a pista SEQ"))
        self.assertEqual(exploracao.estado, antes)
        portas = [p for p in gravacao.passos if "exige a pista SEQ, e você não tem" in p["texto"]]
        self.assertEqual(len(portas), 1)
        self.assertEqual(portas[0]["vis"], {"aresta": ["C", "E"], "ok": False})

    def test_movimento_aceito_termina_com_o_retrato_do_novo_estado(self):
        exploracao = ExploracaoDoMapa(carregar_mapa())
        gravacao = gravar(exploracao.mover, "B")
        self.assertTrue(gravacao.retorno[0])
        self.assertEqual(gravacao.passos[0]["vis"]["snap"],
                         {"pos": "A", "pistas": [], "energia": 6, "caminho": ["A"]})
        self.assertEqual(gravacao.passos[-1]["vis"]["snap"],
                         {"pos": "B", "pistas": ["SEQ"], "energia": 5, "caminho": ["A", "B"]})
        self.assertTrue(any("pista SEQ" in p["texto"] for p in gravacao.passos))

    def test_instrucao_em_varias_linhas_nao_gera_passo_duplicado(self):
        gravacao = gravar(ExploracaoDoMapa(carregar_mapa()).mover, "B")
        for anterior, atual in zip(gravacao.passos, gravacao.passos[1:]):
            self.assertNotEqual(anterior, atual)
        novos = [p for p in gravacao.passos if p["texto"].startswith("Cria um estado novo")]
        self.assertEqual(len(novos), 1)


class TestPassosDoSolver(unittest.TestCase):

    def gravar_solver(self, indice: int):
        return gravar(resolver, carregar_mapa(), indice, ArvoreAVL(), so_funcoes=("bfs", "_visitar"))

    def test_bfs_narra_um_passo_por_estado_tirado_da_fila(self):
        gravacao = self.gravar_solver(0)
        resultado = gravacao.retorno
        retiradas = [p for p in gravacao.passos if p["texto"].startswith("Tira o primeiro da fila")]
        self.assertEqual(len(retiradas), resultado.estados_expandidos + resultado.estados_repetidos)
        repetidos = [p for p in gravacao.passos if p["vis"]["sv"].get("dup") is True]
        self.assertEqual(len(repetidos), resultado.estados_repetidos)
        self.assertEqual(gravacao.passos[-1]["vis"]["sv"]["cam"], list("ABDEF"))

    def test_so_a_busca_e_narrada_mas_todas_as_funcoes_sao_listadas(self):
        gravacao = self.gravar_solver(0)
        self.assertEqual({p["funcao"] for p in gravacao.passos}, {"bfs"})
        funcoes = [c["funcao"] for c in gravacao.chamadas]
        for esperada in ("resolver", "bfs", "acoes_validas", "aplicar", "ArvoreAVL.inserir", "Fila.enqueue"):
            self.assertIn(esperada, funcoes)

    def test_todo_passo_do_solver_traz_a_fila_ou_a_pilha(self):
        for indice, tipo in ((0, "Fila"), (1, "Pilha de chamadas")):
            for passo in self.gravar_solver(indice).passos:
                self.assertEqual(passo["vis"]["sv"]["tipo"], tipo)
                self.assertIsInstance(passo["vis"]["sv"]["fr"], list)

    def test_dfs_mostra_a_pilha_de_chamadas_crescendo(self):
        gravacao = self.gravar_solver(1)
        self.assertEqual({p["funcao"] for p in gravacao.passos}, {"_visitar"})
        primeiro = gravacao.passos[0]["vis"]["sv"]
        self.assertEqual(primeiro["fr"], ["A/6"])
        maior = max(len(p["vis"]["sv"]["fr"]) for p in gravacao.passos)
        self.assertEqual(maior, gravacao.retorno.max_fronteira)
        self.assertEqual(gravacao.passos[-1]["vis"]["sv"]["cam"], list("ABABDEF"))
        novos = [p for p in gravacao.passos if "é novo" in p["texto"]]
        self.assertEqual(len(novos), gravacao.retorno.estados_expandidos)

    def test_gravar_o_solver_nao_muda_o_resultado(self):
        for indice in (0, 1):
            direto = resolver(carregar_mapa(), indice, ArvoreAVL())
            gravado = self.gravar_solver(indice).retorno
            self.assertEqual(gravado.caminho, direto.caminho)
            self.assertEqual(gravado.estados_expandidos, direto.estados_expandidos)
            self.assertEqual(gravado.estados_repetidos, direto.estados_repetidos)
            self.assertEqual(gravado.ordem_visita, direto.ordem_visita)


class TestPassoManual(unittest.TestCase):

    def test_aponta_para_a_linha_real_que_contem_o_trecho(self):
        passo = passo_manual("estruturas/pilha.py", "Pilha.pop", "return valor", "texto", {})
        linha = linecache.getline(os.path.join(RAIZ_DO_PROJETO, "estruturas/pilha.py"), passo["linha"])
        self.assertEqual(linha.strip(), "return valor")
        self.assertEqual(passo["funcao"], "Pilha.pop")

    def test_trecho_inexistente_levanta_erro(self):
        with self.assertRaises(ValueError):
            passo_manual("estruturas/pilha.py", "Pilha.pop", "linha que nao existe", "texto", {})


FUNCOES_DA_AVL = ("ArvoreAVL.inserir", "ArvoreAVL._inserir", "ArvoreAVL._rebalancear")


class TestPassosDaAvl(unittest.TestCase):

    def inserir(self, arvore: ArvoreAVL, chave: int):
        return gravar(arvore.inserir, chave, so_funcoes=FUNCOES_DA_AVL)

    def test_insercao_sem_rotacao_mostra_a_descida(self):
        arvore = ArvoreAVL()
        for chave in (20, 10, 30):
            arvore.inserir(chave)
        gravacao = self.inserir(arvore, 25)
        self.assertTrue(gravacao.retorno)
        textos = [p["texto"] for p in gravacao.passos]
        self.assertIn("Compara 25 com 20: é maior, desce para a direita.", textos)
        self.assertIn("Compara 25 com 30: é menor, desce para a esquerda.", textos)
        self.assertIn("Achou um lugar vazio: 25 entra aqui como folha.", textos)
        self.assertFalse(any("Rotação" in texto for texto in textos))

    def test_rotacao_mostra_a_arvore_desequilibrada_e_depois_equilibrada(self):
        arvore = ArvoreAVL()
        arvore.inserir(10)
        arvore.inserir(20)
        gravacao = self.inserir(arvore, 30)
        rotacoes = [p for p in gravacao.passos if "Rotação simples à esquerda" in p["texto"]]
        self.assertEqual(len(rotacoes), 1)
        antes = rotacoes[0]["vis"]["snap"]
        self.assertEqual((antes["k"], antes["fb"], rotacoes[0]["vis"]["no"]), (10, -2, 10))
        depois = gravacao.passos[-1]["vis"]["snap"]
        self.assertEqual((depois["k"], depois["fb"], depois["e"]["k"], depois["d"]["k"]), (20, 0, 10, 30))
        self.assertEqual(arvore.rotacoes["RR"], 1)

    def test_os_quatro_casos_de_rotacao_sao_narrados(self):
        casos = {"LL": [30, 20, 10], "RR": [10, 20, 30], "LR": [30, 10, 20], "RL": [10, 30, 20]}
        for caso, chaves in casos.items():
            with self.subTest(caso=caso):
                arvore = ArvoreAVL()
                arvore.inserir(chaves[0])
                arvore.inserir(chaves[1])
                gravacao = self.inserir(arvore, chaves[2])
                linhas = [linecache.getline(os.path.join(RAIZ_DO_PROJETO, p["arquivo"]), p["linha"])
                          for p in gravacao.passos]
                self.assertTrue(any(f'self.rotacoes["{caso}"] += 1' in linha for linha in linhas))
                self.assertEqual(gravacao.passos[-1]["vis"]["snap"]["k"], 20)

    def test_chave_repetida_e_recusada_com_passo(self):
        arvore = ArvoreAVL()
        arvore.inserir(7)
        gravacao = self.inserir(arvore, 7)
        self.assertFalse(gravacao.retorno)
        self.assertEqual(gravacao.passos[-1]["texto"], "7 já está na árvore: a inserção é recusada.")
        self.assertEqual(len(arvore), 1)

    def test_retrato_da_arvore_bate_com_o_percurso_em_ordem(self):
        arvore = ArvoreAVL()
        for chave in (50, 30, 70, 20, 40, 60, 80, 10):
            arvore.inserir(chave)

        def em_ordem(no):
            return [] if no is None else em_ordem(no["e"]) + [no["k"]] + em_ordem(no["d"])

        retrato = narracao.serializar_avl(arvore)
        self.assertEqual(em_ordem(retrato), arvore.em_ordem())
        self.assertEqual(retrato["h"], arvore.altura())
        self.assertIsNone(narracao.serializar_avl(ArvoreAVL()))


if __name__ == "__main__":
    unittest.main()
