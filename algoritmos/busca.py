"""Busca em largura (BFS) e em profundidade (DFS), genéricas.

As buscas não conhecem o jogo. Elas recebem:
- `inicial`: o estado de partida;
- `eh_objetivo(estado) -> bool`;
- `sucessores(estado) -> lista de pares (estado seguinte, custo do passo)`,
  já na ordem em que devem ser explorados;
- `visitados`: o controle de estados já vistos. É a `ArvoreAVL`; a busca usa
  só `inserir(chave) -> bool`, que devolve False quando a chave já estava lá.

Contrato do estado: ter o método `chave()`, que devolve uma tupla comparável
cujo primeiro campo é a posição. Dois estados são "o mesmo" quando as
chaves são iguais; a posição é o que aparece em `ResultadoBusca.caminho`.

A chave só é inserida em `visitados` quando o estado sai da fronteira para
ser expandido. Se a inserção é recusada, o estado é repetido e não se expande.
"""

import time
from dataclasses import dataclass
from typing import Any, Callable

from estruturas.avl import ArvoreAVL
from estruturas.fila import Fila
from estruturas.pilha import Pilha


@dataclass
class ResultadoBusca:
    """Tudo o que uma busca produziu: a resposta e as medidas da exploração."""

    caminho: list[str] | None            # posições do início ao objetivo; None se não achou
    custo: int                           # soma dos custos dos passos do caminho
    estados_expandidos: int              # estados aceitos pelo controle de visitados
    estados_repetidos: int               # estados barrados por já terem sido vistos
    max_fronteira: int                   # maior tamanho da fila ou da pilha
    ordem_visita: list[tuple]            # chaves na ordem em que foram expandidas
    arvore: dict[tuple, tuple | None]    # chave do filho -> chave do pai (árvore de busca)
    tempo_ms: float
    barrados: list[tuple]                # pares (chave do pai, chave repetida)


class SemControle:
    """Controle de visitados desligado: aceita qualquer chave, repetida ou não.

    Existe só para medir quanto a AVL poupa. Usar apenas onde a busca termina
    sozinha (no mapa, a energia sempre diminui); em um grafo com ciclo e sem
    limite, a busca sem controle não para.
    """

    def inserir(self, chave: tuple) -> bool:
        """Finge que toda chave é nova. O(1)."""
        return True


def bfs(inicial: Any, eh_objetivo: Callable, sucessores: Callable,
        visitados: ArvoreAVL) -> ResultadoBusca:
    """Busca em largura: explora por camadas, usando a Fila própria como fronteira.

    Devolve o caminho com o menor número de passos. Só é também o de menor
    custo quando todos os passos custam o mesmo.
    O(V + E) operações de fila sobre os estados alcançáveis; cada estado
    retirado da fila custa ainda um `visitados.inserir`, O(log n) na AVL.
    """
    inicio = time.perf_counter()
    resultado = _resultado_vazio()
    fronteira = Fila()
    fronteira.enqueue((inicial, None, 0))    # (estado, chave do pai, custo acumulado)
    resultado.max_fronteira = 1

    while not fronteira.esta_vazia():
        estado, chave_pai, custo = fronteira.dequeue()
        chave = estado.chave()
        if not visitados.inserir(chave):
            _registrar_repetido(resultado, chave_pai, chave)
            continue
        _registrar_expandido(resultado, chave_pai, chave)
        if eh_objetivo(estado):
            resultado.caminho = _reconstruir_caminho(resultado.arvore, chave)
            resultado.custo = custo
            break
        for sucessor, custo_do_passo in sucessores(estado):
            fronteira.enqueue((sucessor, chave, custo + custo_do_passo))
        if len(fronteira) > resultado.max_fronteira:
            resultado.max_fronteira = len(fronteira)

    resultado.tempo_ms = (time.perf_counter() - inicio) * 1000
    return resultado


def dfs_iterativa(inicial: Any, eh_objetivo: Callable, sucessores: Callable,
                  visitados: ArvoreAVL) -> ResultadoBusca:
    """Busca em profundidade com a Pilha própria como fronteira.

    Os sucessores são empilhados de trás para frente para que o primeiro
    da lista saia primeiro; assim a ordem de visita é a mesma da versão
    recursiva. Para na primeira solução, que não é necessariamente a mais curta.
    O(V + E) operações de pilha sobre os estados alcançáveis.
    """
    inicio = time.perf_counter()
    resultado = _resultado_vazio()
    fronteira = Pilha()
    fronteira.push((inicial, None, 0))       # (estado, chave do pai, custo acumulado)
    resultado.max_fronteira = 1

    while not fronteira.esta_vazia():
        estado, chave_pai, custo = fronteira.pop()
        chave = estado.chave()
        if not visitados.inserir(chave):
            _registrar_repetido(resultado, chave_pai, chave)
            continue
        _registrar_expandido(resultado, chave_pai, chave)
        if eh_objetivo(estado):
            resultado.caminho = _reconstruir_caminho(resultado.arvore, chave)
            resultado.custo = custo
            break
        proximos = sucessores(estado)
        for indice in range(len(proximos) - 1, -1, -1):
            sucessor, custo_do_passo = proximos[indice]
            fronteira.push((sucessor, chave, custo + custo_do_passo))
        if len(fronteira) > resultado.max_fronteira:
            resultado.max_fronteira = len(fronteira)

    resultado.tempo_ms = (time.perf_counter() - inicio) * 1000
    return resultado


def dfs_recursiva(inicial: Any, eh_objetivo: Callable, sucessores: Callable,
                  visitados: ArvoreAVL) -> ResultadoBusca:
    """Busca em profundidade recursiva: a pilha é a própria pilha de chamadas.

    `max_fronteira` guarda aqui a maior profundidade de recursão atingida.
    Para na primeira solução. O(V + E) chamadas sobre os estados alcançáveis.
    """
    inicio = time.perf_counter()
    resultado = _resultado_vazio()
    _visitar(inicial, None, 0, 1, eh_objetivo, sucessores, visitados, resultado)
    resultado.tempo_ms = (time.perf_counter() - inicio) * 1000
    return resultado


def _visitar(estado: Any, chave_pai: tuple | None, custo: int, profundidade: int,
             eh_objetivo: Callable, sucessores: Callable, visitados: ArvoreAVL,
             resultado: ResultadoBusca) -> bool:
    """Passo recursivo da DFS. Devolve True quando o objetivo foi encontrado."""
    chave = estado.chave()

    # Caso-base 1: estado repetido. Não é expandido de novo.
    if not visitados.inserir(chave):
        _registrar_repetido(resultado, chave_pai, chave)
        return False

    _registrar_expandido(resultado, chave_pai, chave)
    if profundidade > resultado.max_fronteira:
        resultado.max_fronteira = profundidade

    # Caso-base 2: o estado é o objetivo. O caminho sai da árvore de busca.
    if eh_objetivo(estado):
        resultado.caminho = _reconstruir_caminho(resultado.arvore, chave)
        resultado.custo = custo
        return True

    # Chamada recursiva: uma para cada sucessor, na ordem recebida.
    for sucessor, custo_do_passo in sucessores(estado):
        encontrou = _visitar(sucessor, chave, custo + custo_do_passo, profundidade + 1,
                             eh_objetivo, sucessores, visitados, resultado)
        # Retorno: assim que um filho encontra o objetivo, a busca para e
        # o True sobe por todas as chamadas pendentes.
        if encontrou:
            return True

    # Caso-base 3: nenhum sucessor levou ao objetivo (ou não havia sucessor).
    return False


def _resultado_vazio() -> ResultadoBusca:
    """Resultado de uma busca que ainda não começou."""
    return ResultadoBusca(
        caminho=None, custo=0, estados_expandidos=0, estados_repetidos=0,
        max_fronteira=0, ordem_visita=[], arvore={}, tempo_ms=0.0, barrados=[],
    )


def _registrar_expandido(resultado: ResultadoBusca, chave_pai: tuple | None, chave: tuple) -> None:
    """Anota um estado novo: entra na contagem, na ordem de visita e na árvore."""
    resultado.estados_expandidos += 1
    resultado.ordem_visita.append(chave)
    resultado.arvore[chave] = chave_pai


def _registrar_repetido(resultado: ResultadoBusca, chave_pai: tuple | None, chave: tuple) -> None:
    """Anota um estado barrado pelo controle de visitados."""
    resultado.estados_repetidos += 1
    resultado.barrados.append((chave_pai, chave))


def _reconstruir_caminho(arvore: dict[tuple, tuple | None], chave_final: tuple) -> list[str]:
    """Sobe na árvore do objetivo até a raiz e devolve as posições do início ao fim.

    Subindo, as posições saem do fim para o início; a Pilha as devolve na
    ordem contrária. O(comprimento do caminho).
    """
    pilha = Pilha()
    chave = chave_final
    while chave is not None:
        pilha.push(chave[0])
        chave = arvore[chave]
    caminho = []
    while not pilha.esta_vazia():
        caminho.append(pilha.pop())
    return caminho
