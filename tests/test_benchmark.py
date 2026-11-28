"""Testes de metricas/benchmark.py, com tamanhos pequenos para rodar rápido."""

import csv
import os
import tempfile
import unittest

from metricas import benchmark


def ler_csv(caminho: str) -> tuple[list[str], list[dict]]:
    """Separa as linhas de ambiente ("# ...") das linhas de dados do CSV."""
    with open(caminho, encoding="utf-8-sig", newline="") as arquivo:
        linhas = arquivo.read().splitlines()
    ambiente = [linha[2:] for linha in linhas if linha.startswith("# ")]
    dados = [linha for linha in linhas if not linha.startswith("# ")]
    return ambiente, list(csv.DictReader(dados))


class TestMediana(unittest.TestCase):

    def test_quantidade_impar(self):
        self.assertEqual(benchmark.mediana([5.0, 1.0, 3.0]), 3.0)

    def test_quantidade_par(self):
        self.assertEqual(benchmark.mediana([4.0, 1.0, 3.0, 2.0]), 2.5)

    def test_um_valor(self):
        self.assertEqual(benchmark.mediana([7.5]), 7.5)

    def test_nao_altera_a_lista_recebida(self):
        valores = [3.0, 1.0, 2.0]
        benchmark.mediana(valores)
        self.assertEqual(valores, [3.0, 1.0, 2.0])


class TestMedicoes(unittest.TestCase):

    def test_ordenacao_tem_uma_linha_por_algoritmo_entrada_e_tamanho(self):
        linhas = benchmark.medir_ordenacao(2042, tamanhos=(20, 40), repeticoes=2)
        self.assertEqual(len(linhas), 2 * 3 * 3)
        for linha in linhas:
            self.assertEqual(list(linha), benchmark.COLUNAS_ORDENACAO)

    def test_ordenacao_reproduz_os_contadores_com_a_mesma_seed(self):
        primeira = benchmark.medir_ordenacao(7, tamanhos=(30,), repeticoes=1)
        segunda = benchmark.medir_ordenacao(7, tamanhos=(30,), repeticoes=1)
        for a, b in zip(primeira, segunda):
            self.assertEqual(a["comparacoes"], b["comparacoes"])
            self.assertEqual(a["movimentacoes"], b["movimentacoes"])

    def test_bubble_em_entrada_ordenada_faz_n_menos_um_comparacoes(self):
        linhas = benchmark.medir_ordenacao(2042, tamanhos=(50,), repeticoes=1)
        bubble = [l for l in linhas if l["algoritmo"] == "Bubble Sort" and l["entrada"] == "ordenada"][0]
        self.assertEqual(bubble["comparacoes"], 49)
        self.assertEqual(bubble["movimentacoes"], 0)

    def test_bubble_em_entrada_inversa_faz_todas_as_comparacoes(self):
        linhas = benchmark.medir_ordenacao(2042, tamanhos=(50,), repeticoes=1)
        bubble = [l for l in linhas if l["algoritmo"] == "Bubble Sort" and l["entrada"] == "inversa"][0]
        self.assertEqual(bubble["comparacoes"], 50 * 49 // 2)

    def test_busca_mede_dois_cenarios_tres_buscas_com_e_sem_controle(self):
        linhas = benchmark.medir_busca(2042, repeticoes=1)
        self.assertEqual(len(linhas), 2 * 3 * 2)
        pequeno_bfs = [l for l in linhas if l["cenario"].startswith("pequeno")
                       and l["algoritmo"] == "BFS" and l["controle_de_visitados"] == "AVL"][0]
        self.assertEqual(pequeno_bfs["estados_expandidos"], 25)
        self.assertEqual(pequeno_bfs["repetidos_barrados"], 9)
        self.assertEqual(pequeno_bfs["custo"], 4)
        self.assertEqual(pequeno_bfs["movimentos_do_caminho"], 4)
        self.assertEqual(pequeno_bfs["estados_possiveis"], 252)

    def test_sem_controle_de_visitados_sempre_expande_mais(self):
        linhas = benchmark.medir_busca(2042, repeticoes=1)
        for indice in range(0, len(linhas), 2):
            com_avl, sem_controle = linhas[indice], linhas[indice + 1]
            self.assertEqual(com_avl["controle_de_visitados"], "AVL")
            self.assertEqual(sem_controle["controle_de_visitados"], "nenhum")
            self.assertGreater(sem_controle["estados_expandidos"], com_avl["estados_expandidos"])
            self.assertEqual(sem_controle["repetidos_barrados"], 0)

    def test_avl_fica_abaixo_do_limite_teorico(self):
        linhas = benchmark.medir_avl(2042, tamanhos=(50, 200))
        self.assertEqual(len(linhas), 6 + 2 * 3)
        for linha in linhas:
            self.assertLessEqual(linha["altura"], float(linha["limite_teorico"]))

    def test_avl_com_chaves_crescentes_so_faz_rotacao_rr(self):
        linhas = benchmark.medir_avl(2042, tamanhos=(200,))
        crescente = [l for l in linhas if l["origem"] == "200 inteiros em ordem crescente"][0]
        self.assertGreater(crescente["RR"], 0)
        self.assertEqual(crescente["LL"] + crescente["LR"] + crescente["RL"], 0)


class TestEvidenciasDaAvl(unittest.TestCase):

    def test_texto_traz_os_quatro_casos_e_as_buscas(self):
        texto = benchmark.evidencias_avl()
        for caso in ("(RR)", "(LL)", "(LR)", "(RL)"):
            self.assertIn(caso, texto)
        self.assertIn("buscar(40) -> True", texto)
        self.assertIn("buscar(45) -> False", texto)
        self.assertIn("inserir(40) -> False", texto)
        self.assertIn("20  [altura 2, FB +0]", texto)


class TestArquivos(unittest.TestCase):

    def test_executar_grava_os_tres_csv_e_as_evidencias(self):
        avisos = []
        with tempfile.TemporaryDirectory() as pasta:
            caminhos = benchmark.executar(11, pasta, tamanhos=(20,), repeticoes=1, avisar=avisos.append)
            nomes = [os.path.basename(caminho) for caminho in caminhos]
            self.assertEqual(nomes, ["ordenacao.csv", "busca.csv", "avl.csv", "avl_evidencias.txt"])
            for caminho in caminhos:
                self.assertTrue(os.path.exists(caminho))

            ambiente, dados = ler_csv(os.path.join(pasta, "ordenacao.csv"))
            self.assertIn("seed: 11", ambiente)
            for inicio in ("processador:", "memoria:", "sistema:", "python:", "data:"):
                self.assertTrue(any(linha.startswith(inicio) for linha in ambiente), inicio)
            self.assertEqual(len(dados), 9)
            self.assertEqual(list(dados[0]), benchmark.COLUNAS_ORDENACAO)

            _, dados = ler_csv(os.path.join(pasta, "busca.csv"))
            self.assertEqual(len(dados), 12)
            _, dados = ler_csv(os.path.join(pasta, "avl.csv"))
            self.assertEqual(len(dados), 9)
        self.assertEqual(len(avisos), 3)


if __name__ == "__main__":
    unittest.main()
