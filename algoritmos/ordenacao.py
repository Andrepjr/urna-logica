"""Bubble Sort, Merge Sort e Quick Sort próprios, com contagem de operações.

Os três ordenam o vetor no lugar, em ordem crescente da `chave`, e devolvem
as métricas da execução. Definições usadas na contagem:
- comparação: uma chamada a `_vem_antes`, a única função que compara elementos;
- movimentação: uma escrita de elemento em uma posição de vetor (o principal
  ou o auxiliar do Merge Sort). Uma troca vale 2 movimentações.
"""

import time
from dataclasses import dataclass
from typing import Any, Callable


@dataclass
class Metricas:
    """Contadores de uma execução de ordenação."""

    comparacoes: int = 0
    movimentacoes: int = 0
    tempo_ms: float = 0.0


def bubble_sort(vetor: list, chave: Callable) -> Metricas:
    """Ordena no lugar comparando vizinhos e trocando os que estão invertidos.

    A cada passada o maior elemento restante "borbulha" até o fim, então a
    passada seguinte pode parar uma posição antes. Se uma passada não troca
    nada, o vetor já está ordenado e o laço termina.
    Pior caso e caso médio O(n²); melhor caso (já ordenado) O(n). Estável.
    """
    metricas = Metricas()
    inicio = time.perf_counter()
    ultimo = len(vetor) - 1
    trocou = True
    while trocou and ultimo > 0:
        trocou = False
        for i in range(ultimo):
            if _vem_antes(vetor[i + 1], vetor[i], chave, metricas):
                _trocar(vetor, i, i + 1, metricas)
                trocou = True
        ultimo -= 1
    metricas.tempo_ms = (time.perf_counter() - inicio) * 1000
    return metricas


def merge_sort(vetor: list, chave: Callable) -> Metricas:
    """Ordena dividindo ao meio, ordenando cada metade e intercalando as duas.

    O(n log n) em qualquer entrada; usa um vetor auxiliar de tamanho n. Estável.
    """
    metricas = Metricas()
    inicio = time.perf_counter()
    auxiliar = list(vetor)
    _merge_sort(vetor, auxiliar, 0, len(vetor), chave, metricas)
    metricas.tempo_ms = (time.perf_counter() - inicio) * 1000
    return metricas


def quick_sort(vetor: list, chave: Callable) -> Metricas:
    """Ordena particionando em torno de um pivô e ordenando cada lado.

    Pivô: mediana de três (primeiro, meio e último do trecho).
    Caso médio O(n log n); pior caso O(n²). Não é estável.
    """
    metricas = Metricas()
    inicio = time.perf_counter()
    _quick_sort(vetor, 0, len(vetor) - 1, chave, metricas)
    metricas.tempo_ms = (time.perf_counter() - inicio) * 1000
    return metricas


def primeira_inversao(vetor: list, chave: Callable) -> int | None:
    """Devolve a primeira posição i em que vetor[i + 1] deveria vir antes de vetor[i].

    Devolve None se o vetor está em ordem crescente da chave. O(n).
    """
    for i in range(len(vetor) - 1):
        if chave(vetor[i + 1]) < chave(vetor[i]):
            return i
    return None


def _vem_antes(a: Any, b: Any, chave: Callable, metricas: Metricas) -> bool:
    """Diz se `a` vem estritamente antes de `b`, contando a comparação."""
    metricas.comparacoes += 1
    return chave(a) < chave(b)


def _trocar(vetor: list, i: int, j: int, metricas: Metricas) -> None:
    """Troca os elementos das posições i e j, contando 2 movimentações."""
    vetor[i], vetor[j] = vetor[j], vetor[i]
    metricas.movimentacoes += 2


def _merge_sort(vetor: list, auxiliar: list, inicio: int, fim: int,
                chave: Callable, metricas: Metricas) -> None:
    """Ordena o trecho [inicio, fim) do vetor."""
    # Caso-base: trecho com zero ou um elemento já está ordenado.
    if fim - inicio <= 1:
        return
    meio = (inicio + fim) // 2
    _merge_sort(vetor, auxiliar, inicio, meio, chave, metricas)
    _merge_sort(vetor, auxiliar, meio, fim, chave, metricas)
    _intercalar(vetor, auxiliar, inicio, meio, fim, chave, metricas)


def _intercalar(vetor: list, auxiliar: list, inicio: int, meio: int, fim: int,
                chave: Callable, metricas: Metricas) -> None:
    """Junta as metades ordenadas [inicio, meio) e [meio, fim) em um trecho ordenado."""
    for k in range(inicio, fim):
        auxiliar[k] = vetor[k]
        metricas.movimentacoes += 1

    esquerda = inicio
    direita = meio
    for k in range(inicio, fim):
        if esquerda >= meio:
            # A metade esquerda acabou: só resta copiar a direita.
            vetor[k] = auxiliar[direita]
            direita += 1
        elif direita >= fim:
            vetor[k] = auxiliar[esquerda]
            esquerda += 1
        elif _vem_antes(auxiliar[direita], auxiliar[esquerda], chave, metricas):
            vetor[k] = auxiliar[direita]
            direita += 1
        else:
            # Em caso de empate entra o da esquerda: é isso que mantém a estabilidade.
            vetor[k] = auxiliar[esquerda]
            esquerda += 1
        metricas.movimentacoes += 1


def _quick_sort(vetor: list, inicio: int, fim: int,
                chave: Callable, metricas: Metricas) -> None:
    """Ordena o trecho [inicio, fim] do vetor (as duas pontas inclusas).

    Depois de particionar, a função chama a si mesma só para o lado MENOR do
    pivô; o lado maior é tratado na volta seguinte do laço. Como o lado menor
    tem no máximo metade do trecho, a recursão nunca passa de log2(n) níveis,
    mesmo quando o pivô divide mal (por exemplo, com milhares de chaves iguais).
    """
    # Caso-base: trecho com zero ou um elemento já está ordenado e o laço não roda.
    while inicio < fim:
        posicao_pivo = _particionar(vetor, inicio, fim, chave, metricas)
        if posicao_pivo - inicio < fim - posicao_pivo:
            _quick_sort(vetor, inicio, posicao_pivo - 1, chave, metricas)
            inicio = posicao_pivo + 1       # continua no lado direito, que é o maior
        else:
            _quick_sort(vetor, posicao_pivo + 1, fim, chave, metricas)
            fim = posicao_pivo - 1          # continua no lado esquerdo, que é o maior


def _particionar(vetor: list, inicio: int, fim: int,
                 chave: Callable, metricas: Metricas) -> int:
    """Separa o trecho em menores que o pivô, pivô, e os demais; devolve onde o pivô ficou.

    Partição de Lomuto: o pivô vai para o fim do trecho e `fronteira` marca
    a primeira posição que ainda não recebeu um elemento menor que ele.
    """
    meio = (inicio + fim) // 2
    indice_pivo = _mediana_de_tres(vetor, inicio, meio, fim, chave, metricas)
    if indice_pivo != fim:
        _trocar(vetor, indice_pivo, fim, metricas)
    pivo = vetor[fim]

    fronteira = inicio
    for i in range(inicio, fim):
        if _vem_antes(vetor[i], pivo, chave, metricas):
            if i != fronteira:
                _trocar(vetor, i, fronteira, metricas)
            fronteira += 1
    if fronteira != fim:
        _trocar(vetor, fronteira, fim, metricas)
    return fronteira


def _mediana_de_tres(vetor: list, a: int, b: int, c: int,
                     chave: Callable, metricas: Metricas) -> int:
    """Entre os índices a, b e c, devolve o do elemento de valor intermediário."""
    if _vem_antes(vetor[a], vetor[b], chave, metricas):
        if _vem_antes(vetor[b], vetor[c], chave, metricas):
            return b            # a < b < c
        if _vem_antes(vetor[a], vetor[c], chave, metricas):
            return c            # a < c <= b
        return a                # c <= a < b
    if _vem_antes(vetor[a], vetor[c], chave, metricas):
        return a                # b <= a < c
    if _vem_antes(vetor[b], vetor[c], chave, metricas):
        return c                # b < c <= a
    return b                    # c <= b <= a
