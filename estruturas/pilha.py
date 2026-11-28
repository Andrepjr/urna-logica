"""Pilha (LIFO) implementada com nós encadeados."""

from typing import Any, Iterator

from estruturas.erros import EstruturaVaziaError


class _No:
    """Nó da pilha: guarda um valor e aponta para o nó logo abaixo dele."""

    def __init__(self, valor: Any, proximo: "_No | None") -> None:
        self.valor = valor
        self.proximo = proximo


class Pilha:
    """Pilha LIFO: o último item que entrou é o primeiro que sai.

    Guarda apenas a referência para o nó do topo e um contador de tamanho.
    """

    def __init__(self) -> None:
        self._topo: _No | None = None
        self._tamanho = 0

    def push(self, item: Any) -> None:
        """Coloca o item no topo. O(1): só cria um nó e troca uma referência."""
        self._topo = _No(item, self._topo)
        self._tamanho += 1

    def pop(self) -> Any:
        """Remove e devolve o item do topo. O(1).

        Levanta EstruturaVaziaError se a pilha estiver vazia.
        """
        if self._topo is None:
            raise EstruturaVaziaError("a pilha está vazia")
        valor = self._topo.valor
        self._topo = self._topo.proximo
        self._tamanho -= 1
        return valor

    def topo(self) -> Any:
        """Devolve o item do topo sem remover. O(1).

        Levanta EstruturaVaziaError se a pilha estiver vazia.
        """
        if self._topo is None:
            raise EstruturaVaziaError("a pilha está vazia")
        return self._topo.valor

    def esta_vazia(self) -> bool:
        """Diz se a pilha não tem nenhum item. O(1)."""
        return self._topo is None

    def __len__(self) -> int:
        """Quantidade de itens. O(1), porque o contador é mantido a cada operação."""
        return self._tamanho

    def __iter__(self) -> Iterator[Any]:
        """Percorre do topo para a base, sem alterar a pilha. O(n)."""
        atual = self._topo
        while atual is not None:
            yield atual.valor
            atual = atual.proximo
