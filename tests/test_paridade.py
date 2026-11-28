"""Paridade: a interface web e o motor do jogo (o mesmo do terminal) dão o mesmo resultado."""

import unittest

from dados.carregador import carregar_mapa, carregar_triagem
from estruturas.avl import ArvoreAVL
from interface_web import api
from interface_web.sessao import Sessao
from jogo.fase1 import ALGORITMOS, CRITERIOS, ordenar_lote, preparar_lote
from jogo.fase2 import ACEITAR, DESCARTAR, RECUPERAR, RETER, Triagem
from jogo.fase3 import ExploracaoDoMapa, resolver
from jogo.fase4 import CofreDosEstados
from jogo.fase5 import AuditoriaFinal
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


def pela_api(sessao: Sessao, fase: int, tipo: str, **params) -> dict:
    return api.executar_acao(sessao, {"fase": fase, "tipo": tipo, "params": params})


class TestParidadeDaFase2(unittest.TestCase):

    DO_MOTOR = {"aceitar": ACEITAR, "reter": RETER, "recuperar": RECUPERAR, "descartar": DESCARTAR}

    def conferir(self, jogadas: list[str]) -> None:
        """A mesma sequência, com recusas e desfazer no meio, pela API e direto no motor."""
        evidencias, capacidade = carregar_triagem()
        triagem = Triagem(evidencias, capacidade)
        sessao = Sessao(2042)
        for jogada in jogadas:
            if jogada == "desfazer":
                esperado = triagem.desfazer()[0]
            else:
                esperado = triagem.executar(self.DO_MOTOR[jogada])[0]
            resposta = pela_api(sessao, 2, jogada)
            self.assertEqual(resposta["ok"], esperado, jogada)
            fila, pilha, lista, descarte = triagem.retrato()
            estado = resposta["estado"]
            self.assertEqual((estado["fila"], estado["pilha"], estado["lista"], estado["desc"]),
                             (list(fila), list(pilha), list(lista), list(descarte)))
            self.assertEqual(estado["venceu"], triagem.venceu())
            self.assertEqual(estado["sem_saida"], triagem.sem_saida())
        self.assertEqual(resposta["selos"][1], triagem.venceu())

    def test_solucao(self):
        self.conferir(["reter", "aceitar", "descartar", "aceitar", "descartar", "recuperar", "aceitar"])

    def test_beco_com_recusas_e_desfazer(self):
        self.conferir(["aceitar", "aceitar", "descartar", "reter", "descartar", "reter", "reter",
                       "desfazer", "desfazer", "recuperar", "desfazer", "desfazer", "desfazer", "desfazer"])


class TestParidadeDaFase3(unittest.TestCase):

    def test_mesmos_movimentos_levam_ao_mesmo_estado(self):
        exploracao = ExploracaoDoMapa(carregar_mapa())
        sessao = Sessao(2042)
        # C aceito; E bloqueado (porta SEQ); desfaz e volta a A; B aceito; F sem conexão; D, E, F.
        for destino in ["C", "E", "desfazer", "B", "F", "D", "E", "F"]:
            if destino == "desfazer":
                esperado = exploracao.desfazer()[0]
                resposta = pela_api(sessao, 3, "desfazer")
            else:
                esperado = exploracao.mover(destino)[0]
                resposta = pela_api(sessao, 3, "mover", destino=destino)
            self.assertEqual(resposta["ok"], esperado, destino)
            estado = resposta["estado"]["estado"]
            self.assertEqual(estado["pos"], exploracao.estado.posicao)
            self.assertEqual(estado["energia"], exploracao.estado.energia)
            self.assertEqual(estado["pistas"], list(exploracao.estado.chave()[1]))
            self.assertEqual(estado["caminho"], exploracao.caminho())
        self.assertTrue(exploracao.chegou())
        self.assertTrue(resposta["estado"]["chegou"])
        self.assertTrue(resposta["selos"][2])

    def test_solver_da_web_e_o_mesmo_solver_do_terminal(self):
        for chave, indice in (("bfs", 0), ("dfs", 1)):
            with self.subTest(busca=chave):
                visitados = ArvoreAVL()
                direto = resolver(carregar_mapa(), indice, visitados)
                solver = pela_api(Sessao(2042), 3, "solver", algoritmo=chave)["estado"]["solver"]
                self.assertEqual(solver["caminho"], direto.caminho)
                self.assertEqual(solver["custo"], direto.custo)
                self.assertEqual(solver["expandidos"], direto.estados_expandidos)
                self.assertEqual(solver["repetidos"], direto.estados_repetidos)
                self.assertEqual(solver["max_fronteira"], direto.max_fronteira)
                self.assertEqual(solver["altura_avl"], visitados.altura())
                self.assertEqual(solver["rotacoes"], visitados.rotacoes)


class TestParidadeDaFase4(unittest.TestCase):

    def test_mesmas_respostas_dao_os_mesmos_vereditos(self):
        for respostas in (["diferentes", "diferentes", "iguais"], ["iguais", "diferentes", "diferentes"]):
            with self.subTest(respostas=respostas):
                cofre = CofreDosEstados(carregar_mapa())
                sessao = Sessao(2042)
                for resposta in respostas:
                    veredito = cofre.responder(resposta == "iguais")
                    pela_web = pela_api(sessao, 4, "responder", resposta=resposta)
                    self.assertEqual(pela_web["ok"], veredito.acertou)
                    self.assertEqual(pela_web["estado"]["acertos"], cofre.acertos)
                self.assertEqual(pela_web["estado"]["venceu"], cofre.venceu())
                self.assertEqual(pela_web["selos"][3], cofre.venceu())

    def test_laboratorio_usa_a_mesma_avl_do_projeto(self):
        chaves = [50, 30, 70, 20, 40, 60, 80, 10]
        arvore = ArvoreAVL()
        for chave in chaves:
            arvore.inserir(chave)
        estado = pela_api(Sessao(2042), 4, "avl_inserir", valores=chaves)["estado"]
        self.assertEqual((estado["nos"], estado["altura"], estado["rotacoes"]),
                         (len(arvore), arvore.altura(), arvore.rotacoes))


class TestParidadeDaFase5(unittest.TestCase):

    def test_relatorio_da_web_tem_as_mesmas_verificacoes_da_auditoria_do_terminal(self):
        """Mesmas etapas feitas pela API e pela AuditoriaFinal: as cinco linhas do relatório batem."""
        evidencias, capacidade = carregar_triagem()
        auditoria = AuditoriaFinal(2042, carregar_mapa(), evidencias, capacidade)
        sessao = Sessao(2042)
        etapas = [
            lambda: (auditoria.ordenar(3, 1), pela_api(sessao, 1, "ordenar", criterio="completo", algoritmo="merge")),
            lambda: [(auditoria.triagem.executar(tipo), pela_api(sessao, 2, nome)) for nome, tipo in
                     (("reter", RETER), ("aceitar", ACEITAR), ("descartar", DESCARTAR), ("aceitar", ACEITAR),
                      ("descartar", DESCARTAR), ("recuperar", RECUPERAR), ("aceitar", ACEITAR))],
            lambda: [(auditoria.exploracao.mover(destino), pela_api(sessao, 3, "mover", destino=destino))
                     for destino in "BDEF"] + [auditoria.registrar_caminho_manual()],
        ]
        for etapa in [None] + etapas:
            if etapa is not None:
                etapa()
            do_terminal = auditoria.relatorio()
            da_web = pela_api(sessao, 5, "relatorio")["estado"]["relatorio"]
            self.assertEqual([v["passou"] for v in da_web["verificacoes"]],
                             [v.passou for v in do_terminal.verificacoes])
            self.assertEqual([v["descricao"] for v in da_web["verificacoes"]],
                             [v.descricao for v in do_terminal.verificacoes])
            self.assertEqual(da_web["consistente"], do_terminal.consistente)
        self.assertTrue(da_web["consistente"])
        self.assertEqual(da_web["caminho"], do_terminal.caminho)
        self.assertEqual(da_web["custo"], do_terminal.custo)


if __name__ == "__main__":
    unittest.main()
