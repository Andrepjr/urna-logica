"""Testes de publicacao/ponte.py: a versão publicada responde como o servidor local."""

import json
import unittest
from unittest import mock

import main
from interface import menu
from interface_web import api
from interface_web.sessao import Sessao
from publicacao import ponte
from publicacao.ponte import Ponte, ler_seed


def pedir(p: Ponte, metodo: str, endereco: str, corpo: object = None) -> tuple[int, dict]:
    """Faz um pedido à ponte e devolve (status, resposta já lida do JSON)."""
    texto = "" if corpo is None else json.dumps(corpo)
    status, resposta = p.atender(metodo, endereco, texto)
    return status, json.loads(resposta)


class TestLerSeed(unittest.TestCase):

    def test_seed_valida(self):
        self.assertEqual(ler_seed("7"), 7)
        self.assertEqual(ler_seed(" 42 "), 42)
        self.assertEqual(ler_seed("0"), 0)
        self.assertEqual(ler_seed("999999"), 999999)

    def test_seed_invalida_vira_a_padrao(self):
        for texto in ("", "abc", "-1", "1000000", "1.5", "²", "7 7"):
            with self.subTest(texto=texto):
                self.assertEqual(ler_seed(texto), ponte.SEED_PADRAO)

    def test_constantes_iguais_as_do_jogo_local(self):
        self.assertEqual(ponte.SEED_PADRAO, main.SEED_PADRAO)
        self.assertEqual(ponte.MAIOR_SEED, menu.MAIOR_SEED)


class TestPonte(unittest.TestCase):

    def test_estado_do_jogo_e_o_mesmo_da_api(self):
        status, jogo = pedir(Ponte("7"), "GET", "/api/jogo")
        self.assertEqual(status, 200)
        self.assertEqual(jogo, json.loads(json.dumps(api.estado_do_jogo(Sessao(7)))))

    def test_seed_do_endereco_e_seed_padrao(self):
        self.assertEqual(pedir(Ponte("123"), "GET", "/api/jogo")[1]["seed"], 123)
        self.assertEqual(pedir(Ponte(), "GET", "/api/jogo")[1]["seed"], 2042)
        self.assertEqual(pedir(Ponte("lixo"), "GET", "/api/jogo")[1]["seed"], 2042)

    def test_acao_da_o_mesmo_resultado_que_a_api_e_fica_guardada(self):
        p = Ponte("2042")
        pedido = {"fase": 1, "tipo": "ordenar", "params": {"criterio": "completo", "algoritmo": "bubble"}}
        status, resposta = pedir(p, "POST", "/api/acao", pedido)
        direto = api.executar_acao(Sessao(2042), pedido)
        self.assertEqual(status, 200)
        self.assertTrue(resposta["ok"])
        self.assertEqual(resposta["mensagem"], direto["mensagem"])
        self.assertEqual(len(resposta["passos"]), len(direto["passos"]))
        self.assertEqual(resposta["estado"]["resultado"]["comparacoes"], direto["estado"]["resultado"]["comparacoes"])
        # A partida continua na ponte: o selo aparece no pedido seguinte.
        self.assertEqual(pedir(p, "GET", "/api/jogo")[1]["selos"], [True, False, False, False, False])

    def test_jogada_invalida_e_recusada_sem_mudar_o_estado(self):
        p = Ponte()
        antes = pedir(p, "GET", "/api/jogo")[1]["fases"]["2"]
        status, resposta = pedir(p, "POST", "/api/acao", {"fase": 2, "tipo": "recuperar"})
        self.assertEqual(status, 200)
        self.assertFalse(resposta["ok"])
        self.assertEqual(pedir(p, "GET", "/api/jogo")[1]["fases"]["2"], antes)

    def test_fonte(self):
        status, fonte = pedir(Ponte(), "GET", "/api/fonte?arquivo=algoritmos/ordenacao.py&funcao=bubble_sort")
        self.assertEqual(status, 200)
        self.assertTrue(fonte["linhas"][0].startswith("def bubble_sort"))
        self.assertEqual(len(fonte["cores"]), len(fonte["linhas"]))

    def test_pedidos_malformados_devolvem_400(self):
        p = Ponte()
        casos = [("POST", "/api/acao", "{"), ("POST", "/api/acao", ""), ("POST", "/api/acao", "[]"),
                 ("POST", "/api/acao", '{"fase": 9, "tipo": "x"}'), ("POST", "/api/acao", "[" * 30000),
                 ("GET", "/api/fonte", ""), ("GET", "/api/fonte?arquivo=../x.py&funcao=a", "")]
        for metodo, endereco, corpo in casos:
            with self.subTest(endereco=endereco, corpo=corpo[:10]):
                status, resposta = p.atender(metodo, endereco, corpo)
                self.assertEqual(status, 400)
                self.assertIn("erro", json.loads(resposta))

    def test_endereco_ou_metodo_desconhecido_devolve_404(self):
        p = Ponte()
        for metodo, endereco in (("GET", "/api/nada"), ("GET", "/api/acao"), ("POST", "/api/jogo"),
                                 ("GET", "/api/sair"), ("PUT", "/api/acao"), ("GET", "/")):
            with self.subTest(metodo=metodo, endereco=endereco):
                self.assertEqual(pedir(p, metodo, endereco)[0], 404)

    def test_sair_responde_sem_servidor_para_desligar(self):
        p = Ponte()
        status, resposta = pedir(p, "POST", "/api/sair", {})
        self.assertEqual(status, 200)
        self.assertIn("Partida encerrada", resposta["mensagem"])

    def test_erro_inesperado_vira_500_em_vez_de_excecao(self):
        with mock.patch.object(api, "estado_do_jogo", side_effect=RuntimeError("falha de teste")):
            status, resposta = pedir(Ponte(), "GET", "/api/jogo")
        self.assertEqual(status, 500)
        self.assertIn("falha de teste", resposta["erro"])

    def test_resposta_mantem_os_acentos(self):
        _, texto = Ponte().atender("POST", "/api/sair", "{}")
        self.assertIn("página", texto)


if __name__ == "__main__":
    unittest.main()
