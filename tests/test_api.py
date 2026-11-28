"""Testes de interface_web/api.py e do servidor HTTP, sem navegador."""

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
        ]
        for pedido in pedidos:
            with self.subTest(pedido=pedido):
                with self.assertRaises(api.RequisicaoInvalida):
                    api.executar_acao(sessao, pedido)
        self.assertEqual(api.estado_do_jogo(sessao), antes)


class TestFonte(unittest.TestCase):

    def test_devolve_o_codigo_real_da_funcao(self):
        fonte = api.ler_fonte("algoritmos/ordenacao.py", "bubble_sort")
        self.assertEqual(sorted(fonte), ["arquivo", "funcao", "linha_inicial", "linhas"])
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


if __name__ == "__main__":
    unittest.main()
