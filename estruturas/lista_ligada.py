"""Lista duplamente ligada implementada com nós encadeados."""

from typing import Any, Iterator

from estruturas.erros import EstruturaVaziaError


class _No:
    """Nó da lista: guarda um valor e aponta para o vizinho anterior e o próximo."""

    def __init__(self, valor: Any) -> None:
        self.valor = valor
        self.anterior: _No | None = None
        self.proximo: _No | None = None


class ListaDupla:
    """Lista duplamente ligada com referências para o início e para o fim.

    As duas pontas são alcançadas em O(1); qualquer posição do meio exige
    caminhar nó a nó, em O(n).
    """

    def __init__(self) -> None:
        self._inicio: _No | None = None
        self._fim: _No | None = None
        self._tamanho = 0

    def inserir_inicio(self, item: Any) -> None:
        """Insere o item antes do primeiro. O(1)."""
        novo = _No(item)
        if self._inicio is None:
            self._fim = novo
        else:
            novo.proximo = self._inicio
            self._inicio.anterior = novo
        self._inicio = novo
        self._tamanho += 1

    def inserir_fim(self, item: Any) -> None:
        """Insere o item depois do último. O(1), graças à referência para o fim."""
        novo = _No(item)
        if self._fim is None:
            self._inicio = novo
        else:
            novo.anterior = self._fim
            self._fim.proximo = novo
        self._fim = novo
        self._tamanho += 1

    def inserir_em(self, posicao: int, item: Any) -> None:
        """Insere o item na posição dada (0 = início, len = fim). O(n).

        Levanta IndexError se a posição for negativa ou maior que o tamanho.
        A posição é validada antes de qualquer alteração na lista.
        """
        if posicao < 0 or posicao > self._tamanho:
            raise IndexError(f"posição {posicao} inválida para lista de tamanho {self._tamanho}")
        if posicao == 0:
            self.inserir_inicio(item)
            return
        if posicao == self._tamanho:
            self.inserir_fim(item)
            return
        # Caminha até o nó que hoje ocupa a posição; o novo entra antes dele.
        atual = self._inicio
        for _ in range(posicao):
            atual = atual.proximo
        novo = _No(item)
        novo.anterior = atual.anterior
        novo.proximo = atual
        atual.anterior.proximo = novo
        atual.anterior = novo
        self._tamanho += 1

    def remover_inicio(self) -> Any:
        """Remove e devolve o primeiro item. O(1).

        Levanta EstruturaVaziaError se a lista estiver vazia.
        """
        if self._inicio is None:
            raise EstruturaVaziaError("a lista está vazia")
        valor = self._inicio.valor
        self._desligar(self._inicio)
        return valor

    def remover_fim(self) -> Any:
        """Remove e devolve o último item. O(1), porque o último nó conhece o anterior.

        Levanta EstruturaVaziaError se a lista estiver vazia.
        """
        if self._fim is None:
            raise EstruturaVaziaError("a lista está vazia")
        valor = self._fim.valor
        self._desligar(self._fim)
        return valor

    def remover(self, item: Any) -> bool:
        """Remove a primeira ocorrência do item. O(n) pela procura.

        Devolve False, sem alterar a lista, se o item não estiver nela.
        """
        atual = self._inicio
        while atual is not None:
            if atual.valor == item:
                self._desligar(atual)
                return True
            atual = atual.proximo
        return False

    def buscar(self, item: Any) -> int:
        """Devolve a posição da primeira ocorrência do item, ou -1. O(n)."""
        posicao = 0
        atual = self._inicio
        while atual is not None:
            if atual.valor == item:
                return posicao
            atual = atual.proximo
            posicao += 1
        return -1

    def inicio(self) -> Any:
        """Devolve o primeiro item sem remover. O(1).

        Levanta EstruturaVaziaError se a lista estiver vazia.
        """
        if self._inicio is None:
            raise EstruturaVaziaError("a lista está vazia")
        return self._inicio.valor

    def fim(self) -> Any:
        """Devolve o último item sem remover. O(1).

        Levanta EstruturaVaziaError se a lista estiver vazia.
        """
        if self._fim is None:
            raise EstruturaVaziaError("a lista está vazia")
        return self._fim.valor

    def esta_vazia(self) -> bool:
        """Diz se a lista não tem nenhum item. O(1)."""
        return self._inicio is None

    def __len__(self) -> int:
        """Quantidade de itens. O(1), porque o contador é mantido a cada operação."""
        return self._tamanho

    def __iter__(self) -> Iterator[Any]:
        """Percorre do início para o fim, seguindo `proximo`. O(n)."""
        atual = self._inicio
        while atual is not None:
            yield atual.valor
            atual = atual.proximo

    def reverso(self) -> Iterator[Any]:
        """Percorre do fim para o início, seguindo `anterior`. O(n)."""
        atual = self._fim
        while atual is not None:
            yield atual.valor
            atual = atual.anterior

    def _desligar(self, no: _No) -> None:
        """Tira o nó da cadeia, religando os vizinhos entre si. O(1).

        Se o nó não tem anterior, ele era o início; se não tem próximo,
        ele era o fim. Nesses casos a referência da ponta é atualizada.
        """
        if no.anterior is None:
            self._inicio = no.proximo
        else:
            no.anterior.proximo = no.proximo
        if no.proximo is None:
            self._fim = no.anterior
        else:
            no.proximo.anterior = no.anterior
        self._tamanho -= 1
