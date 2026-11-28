"""Testes de algoritmos/ordenacao.py. `sorted()` aparece só aqui, como gabarito."""

import random
import unittest

from algoritmos.ordenacao import (
    Metricas,
    bubble_sort,
    merge_sort,
    primeira_inversao,
    quick_sort,
)
from dados.gerador import embaralhar, gerar_registros

ALGORITMOS = [bubble_sort, merge_sort, quick_sort]


def identidade(valor):
    return valor


def chave_auditoria(r):
    """Chave composta e total: o id no fim desempata qualquer par."""
    return (r.zona, r.secao, r.timestamp, r.id_registro)


class TestOsTresAlgoritmos(unittest.TestCase):

    def conferir(self, entrada: list, chave=identidade) -> None:
        """Roda os três algoritmos em cópias da entrada e compara com sorted()."""
        esperado = sorted(entrada, key=chave)
        for algoritmo in ALGORITMOS:
            with self.subTest(algoritmo=algoritmo.__name__):
                vetor = list(entrada)
                metricas = algoritmo(vetor, chave)
                self.assertEqual(vetor, esperado)
                self.assertIsInstance(metricas, Metricas)
                self.assertGreaterEqual(metricas.tempo_ms, 0.0)

    def test_vetor_vazio(self):
        self.conferir([])

    def test_um_elemento(self):
        self.conferir([7])

    def test_dois_elementos(self):
        self.conferir([2, 1])
        self.conferir([1, 2])

    def test_ja_ordenado(self):
        self.conferir(list(range(50)))

    def test_ordem_inversa(self):
        self.conferir(list(range(50, 0, -1)))

    def test_repetidos(self):
        self.conferir([3, 1, 3, 2, 1, 3, 2, 2, 1, 3])

    def test_todos_iguais(self):
        self.conferir([5] * 20)

    def test_aleatorio_com_seed(self):
        rng = random.Random(2042)
        self.conferir([rng.randint(0, 1000) for _ in range(300)])

    def test_chave_composta_em_registros(self):
        rng = random.Random(2042)
        lote = gerar_registros(200, rng)
        embaralhar(lote, rng)
        self.conferir(lote, chave_auditoria)

    def test_chave_que_inverte_a_ordem(self):
        self.conferir([4, 9, 1, 7], chave=lambda valor: -valor)

    def test_ordena_no_proprio_vetor(self):
        for algoritmo in ALGORITMOS:
            with self.subTest(algoritmo=algoritmo.__name__):
                vetor = [3, 1, 2]
                mesmo = vetor
                algoritmo(vetor, identidade)
                self.assertIs(vetor, mesmo)
                self.assertEqual(vetor, [1, 2, 3])

    def test_nenhum_registro_perdido_ou_duplicado(self):
        """R1.2: mesmo tamanho e mesmo conjunto de ids antes e depois."""
        rng = random.Random(99)
        lote = gerar_registros(150, rng)
        embaralhar(lote, rng)
        ids_antes = {r.id_registro for r in lote}
        for algoritmo in ALGORITMOS:
            with self.subTest(algoritmo=algoritmo.__name__):
                vetor = list(lote)
                algoritmo(vetor, chave_auditoria)
                self.assertEqual(len(vetor), len(lote))
                self.assertEqual({r.id_registro for r in vetor}, ids_antes)

    def test_os_tres_dao_o_mesmo_resultado(self):
        rng = random.Random(5)
        lote = gerar_registros(120, rng)
        embaralhar(lote, rng)
        resultados = []
        for algoritmo in ALGORITMOS:
            vetor = list(lote)
            algoritmo(vetor, chave_auditoria)
            resultados.append(vetor)
        self.assertEqual(resultados[0], resultados[1])
        self.assertEqual(resultados[1], resultados[2])

    def test_resultado_nao_tem_inversao(self):
        rng = random.Random(8)
        lote = gerar_registros(100, rng)
        embaralhar(lote, rng)
        for algoritmo in ALGORITMOS:
            with self.subTest(algoritmo=algoritmo.__name__):
                vetor = list(lote)
                algoritmo(vetor, chave_auditoria)
                self.assertIsNone(primeira_inversao(vetor, chave_auditoria))


class TestMetricas(unittest.TestCase):

    def test_vazio_e_um_elemento_nao_comparam_nada(self):
        for algoritmo in ALGORITMOS:
            with self.subTest(algoritmo=algoritmo.__name__):
                self.assertEqual(algoritmo([], identidade).comparacoes, 0)
                self.assertEqual(algoritmo([1], identidade).comparacoes, 0)

    def test_bubble_em_vetor_ordenado_faz_uma_passada_sem_trocas(self):
        metricas = bubble_sort(list(range(100)), identidade)
        self.assertEqual(metricas.comparacoes, 99)
        self.assertEqual(metricas.movimentacoes, 0)

    def test_bubble_em_ordem_inversa_faz_todas_as_comparacoes_e_trocas(self):
        n = 40
        metricas = bubble_sort(list(range(n, 0, -1)), identidade)
        pares = n * (n - 1) // 2
        self.assertEqual(metricas.comparacoes, pares)
        self.assertEqual(metricas.movimentacoes, 2 * pares)

    def test_merge_move_cada_elemento_duas_vezes_por_nivel(self):
        # n = 8 tem 3 níveis de intercalação; cada nível copia os 8 para o
        # auxiliar e os 8 de volta: 3 * 8 * 2 = 48.
        metricas = merge_sort([8, 7, 6, 5, 4, 3, 2, 1], identidade)
        self.assertEqual(metricas.movimentacoes, 48)

    def test_contadores_crescem_com_o_tamanho(self):
        rng = random.Random(1)
        pequeno = [rng.random() for _ in range(50)]
        grande = [rng.random() for _ in range(500)]
        for algoritmo in ALGORITMOS:
            with self.subTest(algoritmo=algoritmo.__name__):
                menor = algoritmo(list(pequeno), identidade)
                maior = algoritmo(list(grande), identidade)
                self.assertGreater(maior.comparacoes, menor.comparacoes)

    def test_quick_com_mediana_de_tres_nao_degenera_em_vetor_ordenado(self):
        # Com pivô fixo no último elemento, 3.000 itens já ordenados fariam
        # cerca de 4,5 milhões de comparações e estourariam a recursão.
        n = 3000
        for entrada in (list(range(n)), list(range(n, 0, -1))):
            vetor = list(entrada)
            metricas = quick_sort(vetor, identidade)
            self.assertEqual(vetor, sorted(entrada))
            self.assertLess(metricas.comparacoes, 20 * n)


class TestChavesRepetidas(unittest.TestCase):

    def test_quick_sort_nao_estoura_a_recursao_com_milhares_de_chaves_iguais(self):
        # Com recursão nos dois lados, 2.500 itens iguais dariam 2.500 chamadas
        # empilhadas, acima do limite do Python. A recursão só no lado menor resolve.
        for vetor in ([7] * 2500, [n % 2 for n in range(2500)]):
            copia = list(vetor)
            quick_sort(copia, identidade)
            self.assertEqual(copia, sorted(vetor))

    def test_contadores_do_exemplo_do_guia_de_estudo(self):
        """O vetor [5, 2, 4, 1, 3] do guia: os contadores não podem mudar sem o guia mudar."""
        esperado = {"bubble_sort": (10, 14), "merge_sort": (8, 24), "quick_sort": (12, 14)}
        for algoritmo in ALGORITMOS:
            with self.subTest(algoritmo=algoritmo.__name__):
                vetor = [5, 2, 4, 1, 3]
                metricas = algoritmo(vetor, identidade)
                self.assertEqual(vetor, [1, 2, 3, 4, 5])
                self.assertEqual((metricas.comparacoes, metricas.movimentacoes), esperado[algoritmo.__name__])

    def test_todos_os_algoritmos_com_poucas_chaves_distintas(self):
        rng = random.Random(4)
        for distintas in (1, 2, 3):
            vetor = [rng.randint(1, distintas) for _ in range(400)]
            for algoritmo in ALGORITMOS:
                copia = list(vetor)
                algoritmo(copia, identidade)
                self.assertEqual(copia, sorted(vetor))


class TestEstabilidade(unittest.TestCase):

    def test_bubble_e_merge_mantem_a_ordem_dos_empatados(self):
        # Pares (chave, rótulo): a ordenação olha só a chave.
        entrada = [(2, "a"), (1, "b"), (2, "c"), (1, "d"), (2, "e")]
        esperado = [(1, "b"), (1, "d"), (2, "a"), (2, "c"), (2, "e")]
        for algoritmo in (bubble_sort, merge_sort):
            with self.subTest(algoritmo=algoritmo.__name__):
                vetor = list(entrada)
                algoritmo(vetor, lambda par: par[0])
                self.assertEqual(vetor, esperado)


class TestPrimeiraInversao(unittest.TestCase):

    def test_vazio_um_elemento_e_ordenado_nao_tem_inversao(self):
        self.assertIsNone(primeira_inversao([], identidade))
        self.assertIsNone(primeira_inversao([1], identidade))
        self.assertIsNone(primeira_inversao([1, 2, 2, 3], identidade))

    def test_devolve_a_posicao_do_primeiro_par_fora_de_ordem(self):
        self.assertEqual(primeira_inversao([1, 2, 5, 4, 3], identidade), 2)
        self.assertEqual(primeira_inversao([2, 1], identidade), 0)

    def test_usa_a_chave_recebida(self):
        pares = [(1, "z"), (2, "a")]
        self.assertIsNone(primeira_inversao(pares, lambda par: par[0]))
        self.assertEqual(primeira_inversao(pares, lambda par: par[1]), 0)


if __name__ == "__main__":
    unittest.main()
