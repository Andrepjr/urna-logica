"""Fila (FIFO) implementada com nós encadeados."""

from typing import Any, Iterator

from estruturas.erros import EstruturaVaziaError


class _No:
    """Nó da fila: guarda um valor e aponta para quem vem logo atrás dele."""

    def __init__(self, valor: Any) -> None:
        self.valor = valor
        self.proximo: _No | None = None


class Fila:
    """Fila FIFO: o primeiro item que entrou é o primeiro que sai.

    Guarda uma referência para a frente (de onde se remove), outra para o
    fim (onde se insere) e um contador de tamanho.
    """

    def __init__(self) -> None:
        self._frente: _No | None = None
        self._fim: _No | None = None
        self._tamanho = 0

    def enqueue(self, item: Any) -> None:
        """Coloca o item no fim da fila. O(1), graças à referência para o fim."""
        novo = _No(item)
        if self._fim is None:
            self._frente = novo
        else:
            self._fim.proximo = novo
        self._fim = novo
        self._tamanho += 1

    def dequeue(self) -> Any:
        """Remove e devolve o item da frente. O(1).

        Levanta EstruturaVaziaError se a fila estiver vazia.
        """
        if self._frente is None:
            raise EstruturaVaziaError("a fila está vazia")
        valor = self._frente.valor
        self._frente = self._frente.proximo
        if self._frente is None:
            # Saiu o último item: o fim não pode continuar apontando para ele.
            self._fim = None
        self._tamanho -= 1
        return valor

    def frente(self) -> Any:
        """Devolve o item da frente sem remover. O(1).

        Levanta EstruturaVaziaError se a fila estiver vazia.
        """
        if self._frente is None:
            raise EstruturaVaziaError("a fila está vazia")
        return self._frente.valor

    def esta_vazia(self) -> bool:
        """Diz se a fila não tem nenhum item. O(1)."""
        return self._frente is None

    def __len__(self) -> int:
        """Quantidade de itens. O(1), porque o contador é mantido a cada operação."""
        return self._tamanho

    def __iter__(self) -> Iterator[Any]:
        """Percorre da frente para o fim, sem alterar a fila. O(n)."""
        atual = self._frente
        while atual is not None:
            yield atual.valor
            atual = atual.proximo
