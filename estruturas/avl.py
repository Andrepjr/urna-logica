"""Árvore AVL: árvore binária de busca que se rebalanceia a cada inserção.

Convenções usadas no módulo:
- altura de uma subárvore vazia = 0; altura de uma folha = 1;
- fator de balanceamento (FB) = altura da esquerda - altura da direita;
- a árvore está balanceada quando todo nó tem FB em {-1, 0, +1}.
"""

from typing import Any


class _No:
    """Nó da árvore: chave, filhos e a altura da subárvore que começa nele."""

    def __init__(self, chave: Any) -> None:
        self.chave = chave
        self.esquerda: _No | None = None
        self.direita: _No | None = None
        self.altura = 1


class ArvoreAVL:
    """Conjunto ordenado de chaves comparáveis, sem repetição.

    `rotacoes` conta quantas vezes cada caso de desbalanceamento foi corrigido:
    "LL" (esquerda-esquerda, rotação simples à direita), "RR" (direita-direita,
    rotação simples à esquerda), "LR" e "RL" (rotações duplas).
    """

    def __init__(self) -> None:
        self._raiz: _No | None = None
        self._tamanho = 0
        self.rotacoes: dict[str, int] = {"LL": 0, "RR": 0, "LR": 0, "RL": 0}

    def inserir(self, chave: Any) -> bool:
        """Insere a chave e rebalanceia. Devolve False se ela já existia. O(log n).

        São duas descidas da raiz até uma folha: a busca, para recusar
        chave repetida, e a inserção. Cada uma percorre no máximo a altura.
        """
        if self.buscar(chave):
            return False
        self._raiz = self._inserir(self._raiz, chave)
        self._tamanho += 1
        return True

    def buscar(self, chave: Any) -> bool:
        """Diz se a chave está na árvore. O(log n): desce um nível por comparação."""
        no = self._raiz
        while no is not None:
            if chave == no.chave:
                return True
            if chave < no.chave:
                no = no.esquerda
            else:
                no = no.direita
        return False

    def altura(self) -> int:
        """Altura da árvore: 0 se vazia, 1 se só tem a raiz. O(1), pois cada nó guarda a sua."""
        return _altura(self._raiz)

    def em_ordem(self) -> list:
        """Devolve todas as chaves em ordem crescente. O(n)."""
        chaves: list = []
        _percorrer_em_ordem(self._raiz, chaves)
        return chaves

    def desenhar(self) -> str:
        """Devolve a árvore em texto, um nó por linha, com altura e FB de cada nó. O(n).

        A raiz vem primeiro; cada filho aparece recuado sob o pai, marcado
        com "E:" (esquerda) ou "D:" (direita).
        """
        if self._raiz is None:
            return "(árvore vazia)"
        linhas: list[str] = []
        _desenhar_no(self._raiz, "", 0, linhas)
        return "\n".join(linhas)

    def __len__(self) -> int:
        """Quantidade de chaves guardadas. O(1)."""
        return self._tamanho

    def _inserir(self, no: _No | None, chave: Any) -> _No:
        """Insere a chave na subárvore de `no` e devolve a nova raiz dessa subárvore."""
        # Caso-base: achou o lugar vazio onde a chave entra como folha.
        if no is None:
            return _No(chave)
        if chave < no.chave:
            no.esquerda = self._inserir(no.esquerda, chave)
        else:
            no.direita = self._inserir(no.direita, chave)
        # Na volta da recursão, cada nó do caminho recalcula a altura e se corrige.
        _atualizar_altura(no)
        return self._rebalancear(no)

    def _rebalancear(self, no: _No) -> _No:
        """Se o nó ficou com FB +2 ou -2, aplica a rotação do caso e devolve a nova raiz."""
        fator = _fator(no)
        if fator > 1:
            # Pesa para a esquerda.
            if _fator(no.esquerda) >= 0:
                self.rotacoes["LL"] += 1
                return _rotacionar_direita(no)
            self.rotacoes["LR"] += 1
            no.esquerda = _rotacionar_esquerda(no.esquerda)
            return _rotacionar_direita(no)
        if fator < -1:
            # Pesa para a direita.
            if _fator(no.direita) <= 0:
                self.rotacoes["RR"] += 1
                return _rotacionar_esquerda(no)
            self.rotacoes["RL"] += 1
            no.direita = _rotacionar_direita(no.direita)
            return _rotacionar_esquerda(no)
        return no


def _altura(no: _No | None) -> int:
    """Altura da subárvore; a vazia tem altura 0."""
    if no is None:
        return 0
    return no.altura


def _fator(no: _No) -> int:
    """Fator de balanceamento: altura da esquerda menos altura da direita."""
    return _altura(no.esquerda) - _altura(no.direita)


def _atualizar_altura(no: _No) -> None:
    """Recalcula a altura do nó a partir das alturas dos filhos."""
    no.altura = 1 + max(_altura(no.esquerda), _altura(no.direita))


def _rotacionar_direita(no: _No) -> _No:
    """Rotação simples à direita: o filho esquerdo sobe e `no` desce para a direita dele.

            no                 filho
           /  \\               /     \\
        filho  C     ->      A       no
        /   \\                       /  \\
       A     B                     B    C
    """
    filho = no.esquerda
    no.esquerda = filho.direita
    filho.direita = no
    _atualizar_altura(no)
    _atualizar_altura(filho)
    return filho


def _rotacionar_esquerda(no: _No) -> _No:
    """Rotação simples à esquerda: o filho direito sobe e `no` desce para a esquerda dele.

          no                     filho
         /  \\                   /     \\
        A   filho      ->     no       C
            /   \\            /  \\
           B     C          A    B
    """
    filho = no.direita
    no.direita = filho.esquerda
    filho.esquerda = no
    _atualizar_altura(no)
    _atualizar_altura(filho)
    return filho


def _percorrer_em_ordem(no: _No | None, chaves: list) -> None:
    """Percurso em ordem: esquerda, o próprio nó, direita."""
    if no is None:
        return
    _percorrer_em_ordem(no.esquerda, chaves)
    chaves.append(no.chave)
    _percorrer_em_ordem(no.direita, chaves)


def _desenhar_no(no: _No, marca: str, nivel: int, linhas: list[str]) -> None:
    """Acrescenta a linha do nó e, recuadas, as dos filhos."""
    linhas.append(f"{'    ' * nivel}{marca}{no.chave}  [altura {no.altura}, FB {_fator(no):+d}]")
    if no.esquerda is not None:
        _desenhar_no(no.esquerda, "E: ", nivel + 1, linhas)
    if no.direita is not None:
        _desenhar_no(no.direita, "D: ", nivel + 1, linhas)
