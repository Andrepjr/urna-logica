"""Testes de interface/render.py: as funções devolvem texto, então dá para conferir sem terminal."""

import unittest

from dados.carregador import carregar_triagem
from estruturas.fila import Fila
from estruturas.lista_ligada import ListaDupla
from estruturas.pilha import Pilha
from interface import render
from jogo.fase1 import ordenar_lote, preparar_lote
from jogo.fase2 import ACEITAR, DESCARTAR, RETER, Triagem
from jogo.progresso import Progresso
from modelo.evidencia import CONFERIDA, DIVERGENTE, Evidencia
from modelo.registro import Registro


class TestEstruturasLineares(unittest.TestCase):

    def test_estruturas_vazias(self):
        self.assertEqual(render.desenhar_fila(Fila()), "(vazia)")
        self.assertEqual(render.desenhar_pilha(Pilha()), "(vazia)")
        self.assertEqual(render.desenhar_lista(ListaDupla()), "(vazia)")

    def test_fila_aparece_da_frente_para_o_fim(self):
        fila = Fila()
        for item in ["a", "b", "c"]:
            fila.enqueue(item)
        self.assertEqual(render.desenhar_fila(fila), "frente -> [a] [b] [c] <- fim")

    def test_pilha_aparece_do_topo_para_a_base(self):
        pilha = Pilha()
        for item in ["a", "b", "c"]:
            pilha.push(item)
        self.assertEqual(render.desenhar_pilha(pilha), "topo -> [c] [b] [a] <- base")

    def test_lista_aparece_nos_dois_sentidos(self):
        lista = ListaDupla()
        for item in ["a", "b", "c"]:
            lista.inserir_fim(item)
        self.assertEqual(render.desenhar_lista(lista), "[a] <-> [b] <-> [c]")
        self.assertEqual(render.desenhar_lista(lista.reverso()), "[c] <-> [b] <-> [a]")

    def test_desenhar_nao_altera_a_estrutura(self):
        pilha = Pilha()
        pilha.push("a")
        render.desenhar_pilha(pilha)
        self.assertEqual(len(pilha), 1)

    def test_formatador_e_aplicado_a_cada_item(self):
        fila = Fila()
        fila.enqueue(Evidencia("E1", CONFERIDA, 3))
        fila.enqueue(Evidencia("E3", DIVERGENTE, 0))
        self.assertEqual(render.desenhar_fila(fila, render.codigo_evidencia), "frente -> [E1] [E3] <- fim")
        self.assertEqual(
            render.desenhar_fila(fila, render.detalhe_evidencia),
            "frente -> [E1 lacre 3] [E3 DIVERGENTE] <- fim",
        )


class TestTelas(unittest.TestCase):

    def test_cabecalho_mostra_seed_e_selos(self):
        progresso = Progresso(2042)
        progresso.conceder_selo(2)
        self.assertEqual(render.cabecalho(progresso), "[seed 2042] Selos: [ ] [2] [ ] [ ] [ ]  (1 de 5)")

    def test_tabela_de_registros_numera_a_partir_de_um(self):
        tabela = render.tabela_registros([Registro("VR-0081", 3, 14, 202, "18:42:10", "PENDENTE")])
        linhas = tabela.split("\n")
        self.assertEqual(len(linhas), 2)
        self.assertEqual(linhas[1].split(), ["1", "VR-0081", "03", "014", "202", "18:42:10", "PENDENTE"])

    def test_linha_de_metricas_mostra_contadores_e_seed(self):
        resultado = ordenar_lote(preparar_lote(7), 3, 1)
        texto = render.linha_metricas(resultado, 7)
        self.assertIn("Merge Sort", texto)
        self.assertIn(f"Comparações: {resultado.metricas.comparacoes}", texto)
        self.assertIn(f"Movimentações: {resultado.metricas.movimentacoes}", texto)
        self.assertIn("Seed: 7", texto)

    def test_triagem_mostra_as_quatro_estruturas_e_o_historico(self):
        evidencias, capacidade = carregar_triagem()
        triagem = Triagem(evidencias, capacidade)
        for tipo in (RETER, ACEITAR, DESCARTAR):
            triagem.executar(tipo)
        texto = render.desenhar_triagem(triagem)
        self.assertIn("frente -> [E4] [E5] [E6] <- fim", texto)
        self.assertIn("topo -> [E1 lacre 3] <- base", texto)
        self.assertIn("(1 de 2)", texto)
        self.assertIn("[E2 lacre 1]", texto)
        self.assertIn("[E3 DIVERGENTE]", texto)
        self.assertIn("mais recente -> [DESCARTAR E3] [ACEITAR E2] [RETER E1]", texto)

    def test_resultados_listam_as_cinco_fases(self):
        progresso = Progresso(1)
        progresso.conceder_selo(1)
        progresso.registrar_reinicio(2)
        linhas = render.desenhar_resultados(progresso).split("\n")
        self.assertEqual(len(linhas), 5)
        self.assertIn("selo conquistado", linhas[0])
        self.assertIn("sem selo", linhas[1])
        self.assertIn("reinícios: 1", linhas[1])


if __name__ == "__main__":
    unittest.main()
