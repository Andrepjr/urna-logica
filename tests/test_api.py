"""Testes de interface_web/api.py e do servidor HTTP, sem navegador."""

import dataclasses
import json
import threading
import unittest
import urllib.error
import urllib.request

from interface_web import api
from interface_web.servidor import criar_servidor, endereco_de
from interface_web.sessao import Sessao

CHAVES_DA_RESPOSTA = ["estado", "mensagem", "ok", "passos", "resumo", "selos", "tecnico"]


def acao(sessao: Sessao, fase: int, tipo: str, **params) -> dict:
    resposta = api.executar_acao(sessao, {"fase": fase, "tipo": tipo, "params": params})
    json.dumps(resposta)        # toda resposta precisa virar JSON
    return resposta


def ordenar(sessao: Sessao, criterio: str, algoritmo: str) -> dict:
    return api.executar_acao(sessao, {"fase": 1, "tipo": "ordenar",
                                      "params": {"criterio": criterio, "algoritmo": algoritmo}})


class TestEstadoDoJogo(unittest.TestCase):

    def test_estado_inicial(self):
        jogo = api.estado_do_jogo(Sessao(2042))
        self.assertEqual(jogo["seed"], 2042)
        self.assertEqual(jogo["selos"], [False] * 5)
        self.assertIn("inicio", jogo["intros"])
        self.assertIn("fase-1", jogo["intros"])
        fase1 = jogo["fases"]["1"]
        self.assertEqual(len(fase1["lote"]), 12)
        self.assertEqual(sorted(fase1["lote"][0]), ["hora", "id", "opcao", "secao", "status", "zona"])
        self.assertEqual([c["chave"] for c in fase1["criterios"]], ["horario", "zona", "zonasecao", "completo"])
        self.assertEqual([a["chave"] for a in fase1["algoritmos"]], ["bubble", "merge", "quick"])
        self.assertIsNone(fase1["resultado"])
        self.assertEqual(fase1["execucoes"], [])
        self.assertEqual(sorted(fase1["ordem_final"].values()), list(range(1, 13)))

    def test_estado_vira_json(self):
        json.dumps(api.estado_do_jogo(Sessao(7)))

    def test_instrucoes_falam_de_todas_as_fases_e_do_menu(self):
        instrucoes = api.estado_do_jogo(Sessao(2042))["instrucoes"]
        titulos = " | ".join(bloco["titulo"] for bloco in instrucoes)
        for assunto in ("Fase 1", "Fase 2", "Fase 3", "Fase 4", "Fase 5", "Resolver", "Resultados", "Sair"):
            self.assertIn(assunto, titulos)
        for bloco in instrucoes:
            self.assertGreater(len(bloco["texto"]), 40)


class TestResultados(unittest.TestCase):

    def test_partida_nova_nao_tem_selo_reinicio_nem_historico(self):
        resultados = api.estado_do_jogo(Sessao(2042))["resultados"]
        self.assertEqual([fase["numero"] for fase in resultados["fases"]], [1, 2, 3, 4, 5])
        self.assertEqual(resultados["fases"][0]["nome"], "O Arquivo Embaralhado")
        self.assertTrue(all(not fase["selo"] and fase["reinicios"] == 0 for fase in resultados["fases"]))
        self.assertFalse(resultados["cofre_aberto"])
        self.assertEqual(resultados["historico"], [])

    def test_selo_reinicio_e_historico_aparecem_depois_das_jogadas(self):
        sessao = Sessao(2042)
        ordenar(sessao, "completo", "merge")
        acao(sessao, 1, "reiniciar")
        acao(sessao, 3, "mover", destino="B")
        acao(sessao, 3, "mover", destino="E")           # bloqueado: não entra no histórico
        resultados = api.estado_dos_resultados(sessao)
        self.assertEqual([fase["selo"] for fase in resultados["fases"]], [True, False, False, False, False])
        self.assertEqual([fase["reinicios"] for fase in resultados["fases"]], [1, 0, 0, 0, 0])
        self.assertFalse(resultados["cofre_aberto"])
        self.assertEqual(resultados["historico"], list(sessao.progresso.historico()))
        self.assertIn("Fase 1: selo conquistado", resultados["historico"])
        self.assertIn("Fase 1: fase reiniciada", resultados["historico"])
        self.assertEqual(resultados["historico"][-1], "Fase 3: mover para B")


class TestOrdenar(unittest.TestCase):

    def test_resposta_segue_o_contrato(self):
        resposta = ordenar(Sessao(2042), "completo", "bubble")
        self.assertEqual(sorted(resposta), CHAVES_DA_RESPOSTA)
        self.assertTrue(resposta["ok"])
        self.assertIn("ACEITO", resposta["mensagem"])
        self.assertEqual(resposta["selos"], [True, False, False, False, False])
        self.assertGreater(len(resposta["passos"]), 1)
        self.assertEqual(sorted(resposta["resumo"][0]), ["texto", "titulo"])
        for chave in ("conceito", "chips", "custo", "valores", "chamadas", "foco"):
            self.assertIn(chave, resposta["tecnico"])
        self.assertIn(["Comparações", 56], resposta["tecnico"]["valores"])
        self.assertTrue(resposta["estado"]["resultado"]["ok"])
        json.dumps(resposta)

    def test_os_tres_algoritmos_respondem_com_passos(self):
        for algoritmo in ("bubble", "merge", "quick"):
            with self.subTest(algoritmo=algoritmo):
                resposta = ordenar(Sessao(2042), "completo", algoritmo)
                self.assertTrue(resposta["ok"])
                self.assertGreater(len(resposta["passos"]), 10)

    def test_criterio_incompleto_e_recusado_e_nao_da_selo(self):
        sessao = Sessao(2042)
        resposta = ordenar(sessao, "zonasecao", "merge")
        self.assertFalse(resposta["ok"])
        self.assertIn("RECUSADO", resposta["mensagem"])
        self.assertEqual(resposta["selos"], [False] * 5)
        self.assertIsNotNone(resposta["estado"]["resultado"]["inversao"])
        self.assertIn("bad", resposta["passos"][-1]["vis"])
        self.assertEqual(resposta["resumo"][1]["titulo"], "Por que foi recusado")

    def test_execucoes_ficam_registradas(self):
        sessao = Sessao(2042)
        ordenar(sessao, "zona", "bubble")
        resposta = ordenar(sessao, "completo", "quick")
        execucoes = resposta["estado"]["execucoes"]
        self.assertEqual([e["ok"] for e in execucoes], [False, True])
        self.assertEqual(execucoes[1]["algoritmo"], "Quick Sort")

    def test_reiniciar_volta_ao_lote_embaralhado_e_mantem_o_selo(self):
        sessao = Sessao(2042)
        embaralhado = api.estado_da_fase1(sessao)["lote"]
        ordenar(sessao, "completo", "bubble")
        resposta = api.executar_acao(sessao, {"fase": 1, "tipo": "reiniciar"})
        self.assertEqual(sorted(resposta), CHAVES_DA_RESPOSTA)
        self.assertEqual(resposta["passos"], [])
        self.assertEqual(resposta["estado"]["lote"], embaralhado)
        self.assertIsNone(resposta["estado"]["resultado"])
        self.assertTrue(resposta["selos"][0])


class TestTriagem(unittest.TestCase):

    SOLUCAO = ["reter", "aceitar", "descartar", "aceitar", "descartar", "recuperar", "aceitar"]

    def test_estado_inicial(self):
        estado = api.estado_do_jogo(Sessao(2042))["fases"]["2"]
        self.assertEqual(estado["fila"], ["E1", "E2", "E3", "E4", "E5", "E6"])
        self.assertEqual((estado["pilha"], estado["lista"], estado["desc"]), ([], [], []))
        self.assertEqual(estado["capacidade"], 2)
        self.assertEqual(estado["evidencias"]["E1"], {"status": "CONFERIDA", "lacre": 3})
        self.assertFalse(estado["venceu"])

    def test_cada_tipo_de_acao_devolve_o_contrato(self):
        sessao = Sessao(2042)
        for tipo in ("consultar", "reter", "aceitar", "descartar", "recuperar", "desfazer", "reiniciar"):
            with self.subTest(tipo=tipo):
                resposta = acao(sessao, 2, tipo)
                self.assertEqual(sorted(resposta), CHAVES_DA_RESPOSTA)
                self.assertIn("chamadas", resposta["tecnico"])
                self.assertIn("foco", resposta["tecnico"])

    def test_solucao_completa_da_o_selo_2(self):
        sessao = Sessao(2042)
        for tipo in self.SOLUCAO:
            resposta = acao(sessao, 2, tipo)
            self.assertTrue(resposta["ok"], resposta["mensagem"])
        self.assertTrue(resposta["estado"]["venceu"])
        self.assertEqual(resposta["estado"]["lista"], ["E2", "E4", "E1", "E6"])
        self.assertEqual(resposta["selos"], [False, True, False, False, False])
        self.assertIn("selo 2 conquistado", resposta["mensagem"])

    def test_jogada_invalida_devolve_ok_false_sem_alterar_o_estado(self):
        sessao = Sessao(2042)
        antes = api.estado_da_fase2(sessao)
        for tipo in ("descartar", "recuperar"):
            with self.subTest(tipo=tipo):
                resposta = acao(sessao, 2, tipo)
                self.assertFalse(resposta["ok"])
                self.assertEqual(resposta["estado"], antes)
                self.assertGreater(len(resposta["passos"]), 0)
                self.assertEqual(resposta["resumo"][0]["titulo"], "Jogada recusada")
        self.assertIn("E1 não pode ser descartada: está CONFERIDA", acao(sessao, 2, "descartar")["mensagem"])

    def test_desfazer_devolve_passos_de_alto_nivel_e_restaura_o_estado(self):
        sessao = Sessao(2042)
        acao(sessao, 2, "reter")
        antes = api.estado_da_fase2(sessao)
        acao(sessao, 2, "aceitar")
        resposta = acao(sessao, 2, "desfazer")
        self.assertTrue(resposta["ok"])
        self.assertEqual(resposta["estado"], antes)
        self.assertEqual([p["funcao"] for p in resposta["passos"]], ["Pilha.pop"] * 3)
        self.assertEqual(resposta["passos"][-1]["vis"]["snap"]["pilha"], ["E1"])

    def test_desfazer_sem_historico(self):
        resposta = acao(Sessao(2042), 2, "desfazer")
        self.assertFalse(resposta["ok"])
        self.assertEqual(resposta["passos"], [])

    def test_beco_sem_saida_aparece_no_estado_e_no_resumo(self):
        sessao = Sessao(2042)
        for tipo in ("aceitar", "reter", "descartar", "reter", "descartar", "aceitar"):
            resposta = acao(sessao, 2, tipo)
        self.assertTrue(resposta["estado"]["sem_saida"])
        self.assertIn("Beco sem saída", [bloco["titulo"] for bloco in resposta["resumo"]])


class TestMapa(unittest.TestCase):

    def test_estado_inicial(self):
        estado = api.estado_do_jogo(Sessao(2042))["fases"]["3"]
        self.assertEqual(len(estado["mapa"]["locais"]), 9)
        self.assertEqual(len(estado["mapa"]["arestas"]), 12)
        self.assertIn(["C", "E", "SEQ"], estado["mapa"]["arestas"])
        self.assertEqual(estado["estado"], {"pos": "A", "pistas": [], "energia": 6, "caminho": ["A"]})
        self.assertEqual(estado["validos"], ["B", "C"])
        self.assertIsNone(estado["solver"])

    def test_cada_tipo_de_acao_devolve_o_contrato(self):
        sessao = Sessao(2042)
        pedidos = [("mover", {"destino": "B"}), ("desfazer", {}), ("solver", {"algoritmo": "bfs"}),
                   ("solver", {"algoritmo": "dfs"}), ("reiniciar", {})]
        for tipo, params in pedidos:
            with self.subTest(tipo=tipo, params=params):
                self.assertEqual(sorted(acao(sessao, 3, tipo, **params)), CHAVES_DA_RESPOSTA)

    def test_caminho_ate_o_destino_da_o_selo_3(self):
        sessao = Sessao(2042)
        for destino in "BDEF":
            resposta = acao(sessao, 3, "mover", destino=destino)
            self.assertTrue(resposta["ok"], resposta["mensagem"])
        self.assertTrue(resposta["estado"]["chegou"])
        self.assertEqual(resposta["estado"]["estado"]["caminho"], list("ABDEF"))
        self.assertTrue(resposta["selos"][2])
        self.assertFalse(acao(sessao, 3, "mover", destino="E")["ok"])      # já chegou

    def test_movimento_bloqueado_devolve_ok_false_sem_alterar_o_estado(self):
        sessao = Sessao(2042)
        acao(sessao, 3, "mover", destino="C")
        antes = api.estado_da_fase3(sessao)
        for destino in ("E", "F", "Z"):
            with self.subTest(destino=destino):
                resposta = acao(sessao, 3, "mover", destino=destino)
                self.assertFalse(resposta["ok"])
                self.assertEqual(resposta["estado"], antes)
        self.assertEqual(acao(sessao, 3, "mover", destino="E")["mensagem"],
                         "Bloqueado: a passagem para E exige a pista SEQ.")

    def test_desfazer_e_reiniciar(self):
        sessao = Sessao(2042)
        inicial = api.estado_da_fase3(sessao)
        acao(sessao, 3, "mover", destino="B")
        self.assertEqual(acao(sessao, 3, "desfazer")["estado"], inicial)
        self.assertFalse(acao(sessao, 3, "desfazer")["ok"])
        acao(sessao, 3, "mover", destino="C")
        self.assertEqual(acao(sessao, 3, "reiniciar")["estado"], inicial)

    def test_solver_devolve_caminho_metricas_e_passos_no_mapa(self):
        sessao = Sessao(2042)
        resposta = acao(sessao, 3, "solver", algoritmo="bfs")
        solver = resposta["estado"]["solver"]
        self.assertEqual((solver["caminho"], solver["custo"], solver["expandidos"], solver["repetidos"]),
                         (list("ABDEF"), 4, 25, 9))
        self.assertTrue(all("sv" in passo["vis"] for passo in resposta["passos"]))
        self.assertIn(["Estados expandidos", 25], resposta["tecnico"]["valores"])
        resposta = acao(sessao, 3, "solver", algoritmo="dfs")
        self.assertEqual(resposta["estado"]["solver"]["caminho"], list("ABABDEF"))
        self.assertEqual(resposta["estado"]["solver"]["expandidos"], 18)

    def test_solver_devolve_o_tempo_e_a_arvore_de_busca(self):
        for algoritmo, caminho in (("bfs", list("ABDEF")), ("dfs", list("ABABDEF"))):
            with self.subTest(algoritmo=algoritmo):
                resposta = acao(Sessao(2042), 3, "solver", algoritmo=algoritmo)
                solver = resposta["estado"]["solver"]
                self.assertGreater(solver["tempo_ms"], 0.0)
                arvore = solver["arvore"]
                expandidos = [linha for linha in arvore if not linha["repetido"]]
                repetidos = [linha for linha in arvore if linha["repetido"]]
                self.assertEqual(len(expandidos), solver["expandidos"])
                self.assertEqual(len(repetidos), solver["repetidos"])
                # A raiz é o estado inicial; o caminho marcado é o caminho do solver, um nível por passo.
                self.assertEqual((arvore[0]["rotulo"], arvore[0]["nivel"]), ("A/6", 0))
                marcados = [linha for linha in arvore if linha["caminho"]]
                self.assertEqual([linha["rotulo"][0] for linha in marcados], caminho)
                self.assertEqual([linha["nivel"] for linha in marcados], list(range(len(caminho))))
                # Nenhuma linha fica mais de um nível abaixo da anterior.
                for anterior, linha in zip(arvore, arvore[1:]):
                    self.assertLessEqual(linha["nivel"], anterior["nivel"] + 1)

    def test_solver_sem_solucao_devolve_arvore_sem_caminho_marcado(self):
        sessao = Sessao(2042)
        sessao.mapa = dataclasses.replace(sessao.mapa, energia_inicial=3)
        solver = acao(sessao, 3, "solver", algoritmo="bfs")["estado"]["solver"]
        self.assertIsNone(solver["caminho"])
        self.assertEqual(len([linha for linha in solver["arvore"] if not linha["repetido"]]), solver["expandidos"])
        self.assertFalse(any(linha["caminho"] for linha in solver["arvore"]))

    def test_solver_nao_move_o_jogador_nem_da_selo(self):
        sessao = Sessao(2042)
        resposta = acao(sessao, 3, "solver", algoritmo="bfs")
        self.assertEqual(resposta["estado"]["estado"]["pos"], "A")
        self.assertEqual(resposta["selos"], [False] * 5)

    def test_pedidos_malformados(self):
        sessao = Sessao(2042)
        antes = api.estado_do_jogo(sessao)
        for tipo, params in (("mover", {}), ("mover", {"destino": 5}), ("solver", {"algoritmo": "a*"}),
                             ("voar", {})):
            with self.subTest(tipo=tipo, params=params):
                with self.assertRaises(api.RequisicaoInvalida):
                    api.executar_acao(sessao, {"fase": 3, "tipo": tipo, "params": params})
        with self.assertRaises(api.RequisicaoInvalida):
            api.executar_acao(sessao, {"fase": 2, "tipo": "explodir"})
        self.assertEqual(api.estado_do_jogo(sessao), antes)


class TestCofre(unittest.TestCase):

    CERTAS = ["diferentes", "diferentes", "iguais"]

    def test_estado_inicial(self):
        estado = api.estado_do_jogo(Sessao(2042))["fases"]["4"]
        self.assertEqual((estado["indice"], estado["total"], estado["acertos"]), (0, 3, 0))
        self.assertEqual(estado["par"]["a"]["rot"], "em G, vindo por A-B-G")
        self.assertEqual(estado["par"]["b"]["pistas"], [])
        self.assertIsNone(estado["arvore"])
        self.assertIsNone(estado["ultimo"])

    def test_respostas_certas_dao_o_selo_4(self):
        sessao = Sessao(2042)
        for resposta_certa in self.CERTAS:
            resposta = acao(sessao, 4, "responder", resposta=resposta_certa)
            self.assertEqual(sorted(resposta), CHAVES_DA_RESPOSTA)
            self.assertTrue(resposta["ok"], resposta["mensagem"])
            self.assertGreater(len(resposta["passos"]), 3)
        self.assertTrue(resposta["estado"]["venceu"])
        self.assertIsNone(resposta["estado"]["par"])
        self.assertTrue(resposta["selos"][3])
        self.assertIn("recusa a duplicata", " ".join(p["texto"] for p in resposta["passos"]))

    def test_resposta_errada_devolve_ok_false_e_impede_o_selo(self):
        sessao = Sessao(2042)
        primeira = acao(sessao, 4, "responder", resposta="iguais")
        self.assertFalse(primeira["ok"])
        self.assertTrue(primeira["mensagem"].startswith("Errado."))
        for resposta_certa in self.CERTAS[1:]:
            ultima = acao(sessao, 4, "responder", resposta=resposta_certa)
        self.assertTrue(ultima["estado"]["terminou"])
        self.assertFalse(ultima["estado"]["venceu"])
        self.assertFalse(ultima["selos"][3])
        depois = acao(sessao, 4, "responder", resposta="iguais")
        self.assertFalse(depois["ok"])
        self.assertEqual(depois["passos"], [])
        reinicio = acao(sessao, 4, "reiniciar")
        self.assertEqual(reinicio["estado"]["indice"], 0)

    def test_laboratorio_insere_e_registra_a_rotacao(self):
        sessao = Sessao(2042)
        resposta = acao(sessao, 4, "avl_inserir", valores=[10, 20, 30])
        self.assertEqual(sorted(resposta), CHAVES_DA_RESPOSTA)
        arvore = resposta["estado"]["arvore"]
        self.assertEqual((arvore["k"], arvore["e"]["k"], arvore["d"]["k"]), (20, 10, 30))
        self.assertEqual(resposta["estado"]["rotacoes"]["RR"], 1)
        self.assertIn("30: inserida, com rotação simples à esquerda (caso RR)", resposta["estado"]["log"])
        self.assertEqual(resposta["resumo"][0]["titulo"], "Houve rotação")
        repetida = acao(sessao, 4, "avl_inserir", valores=[20])
        self.assertFalse(repetida["ok"])
        self.assertEqual(repetida["estado"]["nos"], 3)
        vazio = acao(sessao, 4, "avl_esvaziar")
        self.assertIsNone(vazio["estado"]["arvore"])
        self.assertEqual(vazio["estado"]["log"], [])

    def test_laboratorio_nao_da_selo_nem_muda_os_pares(self):
        sessao = Sessao(2042)
        resposta = acao(sessao, 4, "avl_inserir", valores=[5])
        self.assertEqual(resposta["selos"], [False] * 5)
        self.assertEqual(resposta["estado"]["indice"], 0)

    def test_pedidos_malformados(self):
        sessao = Sessao(2042)
        antes = api.estado_do_jogo(sessao)
        pedidos = [("responder", {}), ("responder", {"resposta": "talvez"}), ("avl_inserir", {}),
                   ("avl_inserir", {"valores": []}), ("avl_inserir", {"valores": ["a"]}),
                   ("avl_inserir", {"valores": [1.5]}), ("avl_inserir", {"valores": [True]}),
                   ("avl_inserir", {"valores": list(range(9))}), ("avl_inserir", {"valores": [10 ** 9]})]
        for tipo, params in pedidos:
            with self.subTest(tipo=tipo, params=params):
                with self.assertRaises(api.RequisicaoInvalida):
                    api.executar_acao(sessao, {"fase": 4, "tipo": tipo, "params": params})
        self.assertEqual(api.estado_do_jogo(sessao), antes)


class TestRelatorio(unittest.TestCase):

    def jogar_fases_1_a_3(self, sessao: Sessao) -> None:
        ordenar(sessao, "completo", "merge")
        for tipo in TestTriagem.SOLUCAO:
            acao(sessao, 2, tipo)
        for destino in "BDEF":
            acao(sessao, 3, "mover", destino=destino)

    def test_sem_nada_feito_a_trilha_e_incompleta(self):
        sessao = Sessao(2042)
        self.assertIsNone(api.estado_do_jogo(sessao)["fases"]["5"]["relatorio"])
        resposta = acao(sessao, 5, "relatorio")
        self.assertEqual(sorted(resposta), CHAVES_DA_RESPOSTA)
        self.assertFalse(resposta["ok"])
        self.assertEqual(resposta["passos"], [])
        relatorio = resposta["estado"]["relatorio"]
        self.assertEqual([v["passou"] for v in relatorio["verificacoes"]], [False] * 5)
        self.assertFalse(relatorio["consistente"])
        self.assertFalse(resposta["selos"][4])

    def test_com_as_tres_etapas_a_trilha_e_consistente_e_da_o_selo_5(self):
        sessao = Sessao(2042)
        self.jogar_fases_1_a_3(sessao)
        resposta = acao(sessao, 5, "relatorio")
        self.assertTrue(resposta["ok"])
        relatorio = resposta["estado"]["relatorio"]
        self.assertEqual([v["passou"] for v in relatorio["verificacoes"]], [True] * 5)
        self.assertEqual((relatorio["caminho"], relatorio["custo"]), (list("ABDEF"), 4))
        self.assertEqual(resposta["selos"], [True, True, True, False, True])
        self.assertIn("Faltam 1 selo(s) para abrir o Cofre de Verificação", resposta["mensagem"])

    def test_cinco_selos_abrem_o_cofre_de_verificacao(self):
        sessao = Sessao(2042)
        self.jogar_fases_1_a_3(sessao)
        for resposta_certa in TestCofre.CERTAS:
            acao(sessao, 4, "responder", resposta=resposta_certa)
        resposta = acao(sessao, 5, "relatorio")
        self.assertEqual(resposta["selos"], [True] * 5)
        self.assertIn("o Cofre de Verificação está aberto", resposta["mensagem"])

    def test_tabela_tem_tres_buscas_por_cenario_ordenadas_por_estados_expandidos(self):
        linhas = acao(Sessao(2042), 5, "relatorio")["estado"]["relatorio"]["linhas"]
        self.assertEqual(len(linhas), 9)
        expandidos = [linha["expandidos"] for linha in linhas]
        self.assertEqual(expandidos, sorted(expandidos))
        bfs6 = [l for l in linhas if l["algoritmo"] == "BFS" and l["cenario"] == "energia 6"][0]
        self.assertEqual((bfs6["caminho"], bfs6["custo"], bfs6["expandidos"]), (list("ABDEF"), 4, 25))


class TestPedidosInvalidos(unittest.TestCase):

    def test_pedido_malformado_e_recusado_sem_alterar_o_estado(self):
        sessao = Sessao(2042)
        antes = api.estado_do_jogo(sessao)
        pedidos = [
            None, [], "texto",
            {},
            {"fase": 1, "tipo": "explodir"},
            {"fase": 9, "tipo": "ordenar"},
            {"fase": 1, "tipo": "ordenar", "params": {"criterio": "nenhum", "algoritmo": "bubble"}},
            {"fase": 1, "tipo": "ordenar", "params": {"criterio": "completo", "algoritmo": "bogo"}},
            {"fase": 1, "tipo": "ordenar", "params": "completo"},
            # tipos errados: `True` vale 1 em Python e listas não podem ser procuradas em dicionário
            {"fase": True, "tipo": "ordenar", "params": {"criterio": "completo", "algoritmo": "bubble"}},
            {"fase": "1", "tipo": "ordenar", "params": {"criterio": "completo", "algoritmo": "bubble"}},
            {"fase": 1.0, "tipo": "reiniciar"},
            {"fase": [1], "tipo": "reiniciar"},
            {"fase": 2, "tipo": ["aceitar"]},
            {"fase": 2, "tipo": {}},
            {"fase": 2, "tipo": None},
            {"fase": 3, "tipo": "solver", "params": {"algoritmo": ["bfs"]}},
            {"fase": 3, "tipo": "solver", "params": {"algoritmo": {}}},
            {"fase": 3, "tipo": "mover", "params": {"destino": ["B"]}},
            {"fase": 4, "tipo": "responder", "params": {"resposta": ["iguais"]}},
            {"fase": 1, "tipo": "ordenar", "params": {"criterio": ["completo"], "algoritmo": "bubble"}},
        ]
        for pedido in pedidos:
            with self.subTest(pedido=pedido):
                with self.assertRaises(api.RequisicaoInvalida):
                    api.executar_acao(sessao, pedido)
        self.assertEqual(api.estado_do_jogo(sessao), antes)


class TestFonte(unittest.TestCase):

    def test_devolve_o_codigo_real_da_funcao(self):
        fonte = api.ler_fonte("algoritmos/ordenacao.py", "bubble_sort")
        self.assertEqual(sorted(fonte), ["arquivo", "cores", "funcao", "linha_inicial", "linhas"])
        self.assertTrue(fonte["linhas"][0].startswith("def bubble_sort("))
        with open("algoritmos/ordenacao.py", encoding="utf-8") as arquivo:
            reais = arquivo.read().splitlines()
        self.assertEqual(reais[fonte["linha_inicial"] - 1], fonte["linhas"][0])
        self.assertEqual(reais[fonte["linha_inicial"] - 1 + len(fonte["linhas"]) - 1], fonte["linhas"][-1])

    def test_acha_metodo_de_classe_pelo_nome_qualificado(self):
        fonte = api.ler_fonte("estruturas/pilha.py", "Pilha.push")
        self.assertIn("def push(self, item", fonte["linhas"][0])

    def test_recusa_caminho_fora_do_projeto_e_o_que_nao_e_python(self):
        for arquivo in ("../outro/arquivo.py", "C:/Windows/win.ini", "/etc/passwd",
                        "docs/arquitetura.md", "algoritmos/nao_existe.py", ""):
            with self.subTest(arquivo=arquivo):
                with self.assertRaises(api.RequisicaoInvalida):
                    api.ler_fonte(arquivo, "bubble_sort")

    def test_recusa_funcao_inexistente(self):
        with self.assertRaises(api.RequisicaoInvalida):
            api.ler_fonte("algoritmos/ordenacao.py", "bogo_sort")
        with self.assertRaises(api.RequisicaoInvalida):
            api.ler_fonte("algoritmos/ordenacao.py", "")


class TestServidorHttp(unittest.TestCase):
    """Sobe o servidor de verdade em uma porta livre e fala com ele por HTTP."""

    @classmethod
    def setUpClass(cls):
        cls.servidor = criar_servidor(2042)
        cls.base = endereco_de(cls.servidor).rstrip("/")
        cls.linha = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.linha.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()
        cls.servidor.server_close()
        cls.linha.join(timeout=5)

    def pedir(self, caminho: str, corpo: bytes | None = None) -> tuple[int, str, bytes]:
        pedido = urllib.request.Request(self.base + caminho, data=corpo)
        try:
            with urllib.request.urlopen(pedido, timeout=10) as resposta:
                return resposta.status, resposta.headers.get("Content-Type", ""), resposta.read()
        except urllib.error.HTTPError as erro:
            return erro.code, erro.headers.get("Content-Type", ""), erro.read()

    def test_pagina_e_arquivos_estaticos(self):
        status, tipo, corpo = self.pedir("/")
        self.assertEqual(status, 200)
        self.assertIn("text/html", tipo)
        self.assertIn(b"/static/app.js", corpo)
        for caminho, esperado in (("/static/app.js", "javascript"), ("/static/estilo.css", "text/css")):
            status, tipo, corpo = self.pedir(caminho)
            self.assertEqual(status, 200)
            self.assertIn(esperado, tipo)
            self.assertGreater(len(corpo), 1000)

    def test_pagina_nao_depende_de_endereco_externo(self):
        for caminho in ("/", "/static/app.js", "/static/estilo.css"):
            _, _, corpo = self.pedir(caminho)
            self.assertNotIn(b"http://", corpo)
            self.assertNotIn(b"https://", corpo)

    def test_recusa_caminho_fora_da_pasta_estatica(self):
        for caminho in ("/static/../api.py", "/static/..%2Fapi.py", "/static/%2e%2e/servidor.py",
                        "/static/nao_existe.js", "/api.py", "/main.py"):
            with self.subTest(caminho=caminho):
                status, _, corpo = self.pedir(caminho)
                self.assertEqual(status, 404)
                self.assertNotIn(b"import", corpo)

    def test_estado_do_jogo(self):
        status, tipo, corpo = self.pedir("/api/jogo")
        self.assertEqual(status, 200)
        self.assertIn("application/json", tipo)
        self.assertEqual(json.loads(corpo)["seed"], 2042)

    def test_acao_pela_rede(self):
        pedido = {"fase": 1, "tipo": "ordenar", "params": {"criterio": "completo", "algoritmo": "merge"}}
        status, _, corpo = self.pedir("/api/acao", json.dumps(pedido).encode("utf-8"))
        self.assertEqual(status, 200)
        resposta = json.loads(corpo)
        self.assertEqual(sorted(resposta), CHAVES_DA_RESPOSTA)
        self.assertTrue(resposta["ok"])
        self.assertIn("Lote ACEITO", resposta["mensagem"])

    def test_json_malformado_devolve_400(self):
        for corpo in (b"{isto nao e json", b"\xff\xfe", json.dumps({"fase": 1, "tipo": "nada"}).encode()):
            with self.subTest(corpo=corpo):
                status, _, resposta = self.pedir("/api/acao", corpo)
                self.assertEqual(status, 400)
                self.assertIn("erro", json.loads(resposta))

    def test_json_aninhado_demais_e_corpo_grande_demais_devolvem_400(self):
        for corpo in (b"[" * 30000, b'{"a":' * 9000 + b"1" + b"}" * 9000, b"x" * 70000):
            with self.subTest(tamanho=len(corpo), inicio=corpo[:5]):
                status, _, resposta = self.pedir("/api/acao", corpo)
                self.assertEqual(status, 400)
                self.assertIn("erro", json.loads(resposta))
        self.assertEqual(self.pedir("/api/jogo")[0], 200)

    def test_metodos_que_a_api_nao_tem_devolvem_405(self):
        for metodo in ("PUT", "DELETE", "PATCH"):
            with self.subTest(metodo=metodo):
                pedido = urllib.request.Request(self.base + "/api/acao", data=b"{}", method=metodo)
                with self.assertRaises(urllib.error.HTTPError) as contexto:
                    urllib.request.urlopen(pedido, timeout=10)
                self.assertEqual(contexto.exception.code, 405)
        self.assertEqual(self.pedir("/api/jogo")[0], 200)

    def test_fonte_pela_rede(self):
        status, _, corpo = self.pedir("/api/fonte?arquivo=algoritmos/ordenacao.py&funcao=quick_sort")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(corpo)["funcao"], "quick_sort")
        status, _, corpo = self.pedir("/api/fonte?arquivo=../segredo.py&funcao=x")
        self.assertEqual(status, 400)
        status, _, corpo = self.pedir("/api/fonte")
        self.assertEqual(status, 400)

    def test_rota_desconhecida_devolve_404_e_o_servidor_continua_de_pe(self):
        self.assertEqual(self.pedir("/api/nada")[0], 404)
        self.assertEqual(self.pedir("/api/nada", b"{}")[0], 404)
        self.assertEqual(self.pedir("/api/jogo")[0], 200)


class TestSair(unittest.TestCase):
    """Sair na página desliga o servidor: usa um servidor só para este teste."""

    def test_sair_responde_e_encerra_o_atendimento(self):
        servidor = criar_servidor(2042)
        base = endereco_de(servidor).rstrip("/")
        linha = threading.Thread(target=servidor.serve_forever, daemon=True)
        linha.start()
        try:
            pedido = urllib.request.Request(base + "/api/sair", data=b"{}")
            with urllib.request.urlopen(pedido, timeout=10) as resposta:
                self.assertEqual(resposta.status, 200)
                self.assertIn("Partida encerrada", json.loads(resposta.read())["mensagem"])
            linha.join(timeout=5)
            self.assertFalse(linha.is_alive())      # serve_forever terminou
        finally:
            servidor.server_close()
        with self.assertRaises(OSError):
            urllib.request.urlopen(base + "/api/jogo", timeout=3)

    def test_sair_so_por_post(self):
        servidor = criar_servidor(2042)
        base = endereco_de(servidor).rstrip("/")
        linha = threading.Thread(target=servidor.serve_forever, daemon=True)
        linha.start()
        try:
            with self.assertRaises(urllib.error.HTTPError) as contexto:
                urllib.request.urlopen(base + "/api/sair", timeout=10)
            self.assertEqual(contexto.exception.code, 404)
            self.assertTrue(linha.is_alive())       # um GET não desliga o jogo
        finally:
            servidor.shutdown()
            servidor.server_close()
            linha.join(timeout=5)


if __name__ == "__main__":
    unittest.main()
