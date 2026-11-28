"""Testes de estruturas/avl.py."""

import math
import random
import unittest

from estruturas.avl import ArvoreAVL
from modelo.estado import Estado


def arvore_com(chaves: list) -> ArvoreAVL:
    arvore = ArvoreAVL()
    for chave in chaves:
        arvore.inserir(chave)
    return arvore


def altura_real(no) -> int:
    """Altura calculada do zero, sem confiar no campo `altura` dos nós."""
    if no is None:
        return 0
    return 1 + max(altura_real(no.esquerda), altura_real(no.direita))


def todo_no_balanceado(no) -> bool:
    """Confere |FB| <= 1 em todos os nós, medindo as alturas de verdade."""
    if no is None:
        return True
    fator = altura_real(no.esquerda) - altura_real(no.direita)
    return abs(fator) <= 1 and todo_no_balanceado(no.esquerda) and todo_no_balanceado(no.direita)


def altura_guardada_confere(no) -> bool:
    """O campo `altura` de cada nó bate com a altura medida."""
    if no is None:
        return True
    return (
        no.altura == altura_real(no)
        and altura_guardada_confere(no.esquerda)
        and altura_guardada_confere(no.direita)
    )


class TestBasico(unittest.TestCase):

    def test_arvore_vazia(self):
        arvore = ArvoreAVL()
        self.assertEqual(len(arvore), 0)
        self.assertEqual(arvore.altura(), 0)
        self.assertEqual(arvore.em_ordem(), [])
        self.assertFalse(arvore.buscar(10))
        self.assertEqual(arvore.rotacoes, {"LL": 0, "RR": 0, "LR": 0, "RL": 0})
        self.assertEqual(arvore.desenhar(), "(árvore vazia)")

    def test_uma_chave(self):
        arvore = ArvoreAVL()
        self.assertTrue(arvore.inserir(10))
        self.assertEqual(len(arvore), 1)
        self.assertEqual(arvore.altura(), 1)
        self.assertEqual(arvore.em_ordem(), [10])

    def test_busca_existente_e_inexistente(self):
        arvore = arvore_com([50, 30, 70, 20, 40, 60, 80])
        for chave in (50, 30, 70, 20, 40, 60, 80):
            self.assertTrue(arvore.buscar(chave))
        for chave in (10, 35, 55, 90):
            self.assertFalse(arvore.buscar(chave))

    def test_chave_duplicada_e_recusada(self):
        arvore = arvore_com([10, 20, 30])
        rotacoes_antes = dict(arvore.rotacoes)
        self.assertFalse(arvore.inserir(20))
        self.assertEqual(len(arvore), 3)
        self.assertEqual(arvore.em_ordem(), [10, 20, 30])
        self.assertEqual(arvore.rotacoes, rotacoes_antes)

    def test_em_ordem_devolve_as_chaves_ordenadas(self):
        arvore = arvore_com([5, 3, 8, 1, 4, 7, 9, 2, 6])
        self.assertEqual(arvore.em_ordem(), [1, 2, 3, 4, 5, 6, 7, 8, 9])


class TestRotacoes(unittest.TestCase):
    """As quatro sequências da seção 8 da arquitetura: a raiz termina em 20."""

    def conferir(self, chaves: list, caso: str) -> ArvoreAVL:
        arvore = arvore_com(chaves)
        self.assertEqual(arvore._raiz.chave, 20)
        self.assertEqual(arvore._raiz.esquerda.chave, 10)
        self.assertEqual(arvore._raiz.direita.chave, 30)
        self.assertEqual(arvore.altura(), 2)
        esperado = {"LL": 0, "RR": 0, "LR": 0, "RL": 0}
        esperado[caso] = 1
        self.assertEqual(arvore.rotacoes, esperado)
        return arvore

    def test_direita_direita_rotacao_simples_a_esquerda(self):
        self.conferir([10, 20, 30], "RR")

    def test_esquerda_esquerda_rotacao_simples_a_direita(self):
        self.conferir([30, 20, 10], "LL")

    def test_esquerda_direita_rotacao_dupla(self):
        self.conferir([30, 10, 20], "LR")

    def test_direita_esquerda_rotacao_dupla(self):
        self.conferir([10, 30, 20], "RL")

    def test_antes_da_terceira_insercao_nao_ha_rotacao(self):
        arvore = arvore_com([10, 20])
        self.assertEqual(arvore._raiz.chave, 10)
        self.assertEqual(arvore.altura(), 2)
        self.assertEqual(arvore.rotacoes, {"LL": 0, "RR": 0, "LR": 0, "RL": 0})

    def test_desenho_mostra_altura_e_fator_de_cada_no(self):
        antes = arvore_com([10, 20])
        self.assertEqual(
            antes.desenhar(),
            "10  [altura 2, FB -1]\n"
            "    D: 20  [altura 1, FB +0]",
        )
        depois = arvore_com([10, 20, 30])
        self.assertEqual(
            depois.desenhar(),
            "20  [altura 2, FB +0]\n"
            "    E: 10  [altura 1, FB +0]\n"
            "    D: 30  [altura 1, FB +0]",
        )

    def test_rotacao_no_meio_da_arvore_religa_o_pai(self):
        # 50, 30, 70 balanceada; 20 e 10 desbalanceiam o nó 30 (caso LL).
        arvore = arvore_com([50, 30, 70, 20, 10])
        self.assertEqual(arvore._raiz.chave, 50)
        self.assertEqual(arvore._raiz.esquerda.chave, 20)
        self.assertEqual(arvore.em_ordem(), [10, 20, 30, 50, 70])
        self.assertEqual(arvore.rotacoes["LL"], 1)


class TestBalanceamento(unittest.TestCase):

    def test_fb_de_todo_no_fica_entre_menos_um_e_um_apos_mil_insercoes(self):
        rng = random.Random(2042)
        arvore = ArvoreAVL()
        for _ in range(1000):
            arvore.inserir(rng.randint(0, 100000))
        self.assertTrue(todo_no_balanceado(arvore._raiz))
        self.assertTrue(altura_guardada_confere(arvore._raiz))

    def test_propriedades_valem_depois_de_cada_insercao(self):
        """Depois de cada inserção: em_ordem ordenado e altura <= 1,44 * log2(n + 2)."""
        rng = random.Random(7)
        arvore = ArvoreAVL()
        inseridas = set()
        for _ in range(1000):
            chave = rng.randint(0, 5000)
            nova = chave not in inseridas
            self.assertEqual(arvore.inserir(chave), nova)
            inseridas.add(chave)
            n = len(arvore)
            self.assertEqual(n, len(inseridas))
            self.assertEqual(arvore.em_ordem(), sorted(inseridas))
            self.assertLessEqual(arvore.altura(), 1.44 * math.log2(n + 2))

    def test_chaves_em_ordem_crescente_nao_degeneram_em_lista(self):
        # Em uma árvore sem balanceamento, 1.023 chaves crescentes dariam altura 1.023.
        arvore = arvore_com(list(range(1, 1024)))
        self.assertEqual(arvore.altura(), 10)
        self.assertTrue(todo_no_balanceado(arvore._raiz))
        self.assertEqual(arvore.rotacoes["RR"], sum(arvore.rotacoes.values()))

    def test_chaves_em_ordem_decrescente_tambem_ficam_balanceadas(self):
        arvore = arvore_com(list(range(1023, 0, -1)))
        self.assertEqual(arvore.altura(), 10)
        self.assertEqual(arvore.rotacoes["LL"], sum(arvore.rotacoes.values()))

    def test_altura_guardada_e_a_altura_real(self):
        arvore = arvore_com([8, 3, 10, 1, 6, 14, 4, 7, 13])
        self.assertEqual(arvore.altura(), altura_real(arvore._raiz))


class TestChavesDeEstado(unittest.TestCase):

    def estado(self, posicao: str, pistas=(), energia: int = 4) -> Estado:
        return Estado(posicao, frozenset(pistas), frozenset(), energia)

    def test_mesma_posicao_com_pistas_diferentes_sao_duas_chaves(self):
        arvore = ArvoreAVL()
        self.assertTrue(arvore.inserir(self.estado("D", ["AUT"]).chave()))
        self.assertTrue(arvore.inserir(self.estado("D").chave()))
        self.assertEqual(len(arvore), 2)

    def test_mesma_posicao_com_energia_diferente_sao_duas_chaves(self):
        arvore = ArvoreAVL()
        self.assertTrue(arvore.inserir(self.estado("A", energia=6).chave()))
        self.assertTrue(arvore.inserir(self.estado("A", energia=4).chave()))

    def test_estado_equivalente_e_recusado_como_duplicata(self):
        arvore = ArvoreAVL()
        self.assertTrue(arvore.inserir(self.estado("D", ["SEQ", "AUT"], 2).chave()))
        self.assertFalse(arvore.inserir(self.estado("D", ["AUT", "SEQ"], 2).chave()))
        self.assertEqual(len(arvore), 1)

    def test_busca_por_chave_de_estado(self):
        arvore = ArvoreAVL()
        arvore.inserir(self.estado("B", ["SEQ"], 5).chave())
        self.assertTrue(arvore.buscar(self.estado("B", ["SEQ"], 5).chave()))
        self.assertFalse(arvore.buscar(self.estado("B", [], 5).chave()))
        self.assertFalse(arvore.buscar(self.estado("B", ["SEQ"], 3).chave()))


if __name__ == "__main__":
    unittest.main()
