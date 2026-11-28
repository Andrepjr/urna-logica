"""Testes de publicacao/montar_site.py: o site montado tem tudo o que o navegador precisa."""

import os
import subprocess
import sys
import tempfile
import unittest
import zipfile
from unittest import mock

from publicacao import montar_site

# Roda dentro da pasta extraída do zip, sem enxergar o projeto: se faltar um arquivo, o import falha.
JOGAR_SO_COM_O_ZIP = """
import json
from publicacao.ponte import Ponte
p = Ponte("2042")
pedido = {"fase": 1, "tipo": "ordenar", "params": {"criterio": "completo", "algoritmo": "merge"}}
status, texto = p.atender("POST", "/api/acao", json.dumps(pedido))
resposta = json.loads(texto)
status_fonte, _ = p.atender("GET", "/api/fonte?arquivo=estruturas/pilha.py&funcao=Pilha.push", "")
status_solver, texto_solver = p.atender("POST", "/api/acao", json.dumps({"fase": 3, "tipo": "solver", "params": {"algoritmo": "bfs"}}))
print(status, resposta["ok"], len(resposta["passos"]) > 0, status_fonte, status_solver,
      "".join(json.loads(texto_solver)["estado"]["solver"]["caminho"]))
"""


class TestMontarSite(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.pasta = tempfile.TemporaryDirectory()
        cls.saida = os.path.join(cls.pasta.name, "site")
        cls.gravados = montar_site.montar(cls.saida)

    @classmethod
    def tearDownClass(cls):
        cls.pasta.cleanup()

    def ler(self, nome: str) -> str:
        with open(os.path.join(self.saida, nome), encoding="utf-8") as arquivo:
            return arquivo.read()

    def test_grava_a_pagina_os_arquivos_estaticos_e_o_zip(self):
        esperados = ["static/app.js", "static/estilo.css", "ponte.js", "index.html", "projeto.zip", ".nojekyll"]
        self.assertEqual(self.gravados, esperados)
        for nome in esperados:
            self.assertTrue(os.path.isfile(os.path.join(self.saida, nome)), nome)

    def test_pagina_usa_caminhos_relativos_e_carrega_a_ponte_antes_do_jogo(self):
        pagina = self.ler("index.html")
        # O site fica em uma subpasta (usuario.github.io/urna-logica/): nada pode começar em "/".
        self.assertNotIn('"/static/', pagina)
        self.assertIn('href="static/estilo.css"', pagina)
        self.assertIn("Carregando o jogo", pagina)
        posicoes = [pagina.index(trecho) for trecho in (montar_site.ENDERECO_DO_PYODIDE, 'src="ponte.js"',
                                                        'src="static/app.js"')]
        self.assertEqual(posicoes, sorted(posicoes))

    def test_versao_do_pyodide_e_fixa(self):
        self.assertRegex(montar_site.ENDERECO_DO_PYODIDE, r"^https://cdn\.jsdelivr\.net/pyodide/v\d+\.\d+\.\d+/full/pyodide\.js$")

    def test_arquivos_estaticos_sao_copia_fiel_do_jogo_local(self):
        for origem, destino in montar_site.ARQUIVOS_COPIADOS:
            with open(os.path.join(montar_site.RAIZ, origem), "rb") as original:
                with open(os.path.join(self.saida, destino), "rb") as copia:
                    self.assertEqual(original.read(), copia.read(), destino)

    def test_zip_leva_o_codigo_e_os_dados_e_deixa_o_resto_de_fora(self):
        with zipfile.ZipFile(os.path.join(self.saida, "projeto.zip")) as pacote:
            nomes = pacote.namelist()
        for nome in ("estruturas/avl.py", "algoritmos/busca.py", "modelo/estado.py", "jogo/fase5.py",
                     "dados/mapa_veridia.json", "dados/triagem.json", "interface_web/api.py",
                     "interface_web/realce.py", "publicacao/ponte.py"):
            self.assertIn(nome, nomes)
        for nome in nomes:
            self.assertTrue(nome.endswith((".py", ".json")), nome)
            self.assertFalse(nome.startswith(("tests/", "interface/", "metricas/", "docs/")), nome)
            self.assertNotIn("__pycache__", nome)
            self.assertNotIn("\\", nome)

    def test_o_zip_sozinho_basta_para_jogar(self):
        """Extrai o zip em uma pasta vazia e joga a partir dela, como o navegador faz."""
        extraido = os.path.join(self.pasta.name, "extraido")
        with zipfile.ZipFile(os.path.join(self.saida, "projeto.zip")) as pacote:
            pacote.extractall(extraido)
        ambiente = {chave: valor for chave, valor in os.environ.items() if chave != "PYTHONPATH"}
        ambiente["PYTHONIOENCODING"] = "utf-8"
        execucao = subprocess.run([sys.executable, "-c", JOGAR_SO_COM_O_ZIP], cwd=extraido, env=ambiente,
                                  capture_output=True, text=True, encoding="utf-8", timeout=60)
        self.assertEqual(execucao.returncode, 0, execucao.stderr)
        self.assertEqual(execucao.stdout.split(), ["200", "True", "True", "200", "200", "ABDEF"])

    def test_montar_duas_vezes_na_mesma_pasta_funciona(self):
        self.assertEqual(montar_site.montar(self.saida), self.gravados)


class TestPaginaPublicada(unittest.TestCase):

    def test_pagina_local_alterada_impede_a_publicacao(self):
        """Se um trecho esperado sumir do index.html local, montar o site acusa em vez de publicar quebrado."""
        trocas = montar_site.TROCAS_NA_PAGINA + (("<trecho que não existe>", "x"),)
        with mock.patch.object(montar_site, "TROCAS_NA_PAGINA", trocas):
            with self.assertRaises(ValueError):
                montar_site.pagina_publicada()


if __name__ == "__main__":
    unittest.main()
