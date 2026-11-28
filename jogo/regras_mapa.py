"""Regras do percurso no mapa (Fase 3). É a única porta de entrada dessas regras.

O modo manual e o solver chamam as mesmas funções: `acoes_validas` diz o
que pode ser feito a partir de um estado e `aplicar` devolve o estado
seguinte. Como `Estado` é imutável, uma jogada recusada nunca altera nada.
"""

from dataclasses import dataclass

from modelo.estado import Estado
from modelo.grafo import Grafo, Mapa


@dataclass(frozen=True)
class Acao:
    """Mover-se da posição atual para um vértice vizinho."""

    destino: str


class MovimentoInvalidoError(Exception):
    """Levantado por `aplicar` quando o movimento viola uma regra; a mensagem diz qual."""


def estado_inicial(mapa: Mapa) -> Estado:
    """Estado de partida: no início do mapa, sem pistas, com a energia cheia. O(1)."""
    return Estado(
        posicao=mapa.inicio,
        pistas=frozenset(),
        portas=frozenset(),
        energia=mapa.energia_inicial,
    )


def acoes_validas(estado: Estado, grafo: Grafo) -> list[Acao]:
    """Lista os movimentos permitidos, em ordem alfabética de destino. O(grau).

    Regra R3.1: existe a aresta, a energia cobre o custo e, se a aresta tem
    porta, a pista da porta já foi coletada.
    """
    acoes = []
    for aresta in grafo.vizinhos(estado.posicao):
        if explicar_bloqueio(estado, aresta.destino, grafo) == "":
            acoes.append(Acao(aresta.destino))
    return acoes


def aplicar(estado: Estado, acao: Acao, grafo: Grafo) -> Estado:
    """Devolve o estado depois do movimento. O(V + E) quando coleta pista, senão O(grau).

    Levanta MovimentoInvalidoError, com o motivo, se o movimento não é permitido.
    Regra R3.2: ao entrar em um vértice com pista, ela entra em `pistas`
    e as portas que dependem dela entram em `portas`.
    """
    motivo = explicar_bloqueio(estado, acao.destino, grafo)
    if motivo != "":
        raise MovimentoInvalidoError(motivo)

    aresta = grafo.aresta(estado.posicao, acao.destino)
    pistas = estado.pistas
    portas = estado.portas
    pista = grafo.pista(acao.destino)
    if pista is not None and pista not in pistas:
        pistas = pistas | {pista}
        portas = portas | frozenset(portas_da_pista(pista, grafo))
    return Estado(
        posicao=acao.destino,
        pistas=pistas,
        portas=portas,
        energia=estado.energia - aresta.custo,
    )


def percorrer(mapa: Mapa, caminho: list[str]) -> Estado:
    """Reexecuta um caminho passo a passo com `aplicar` e devolve o estado final.

    O caminho começa no início do mapa: ["A", "B", "D"]. Levanta
    MovimentoInvalidoError no primeiro passo que violar uma regra, ou se o
    caminho não começar no início. O(n) chamadas a `aplicar`.
    """
    if len(caminho) == 0 or caminho[0] != mapa.inicio:
        raise MovimentoInvalidoError(f"o caminho precisa começar em {mapa.inicio}")
    estado = estado_inicial(mapa)
    for indice in range(1, len(caminho)):
        estado = aplicar(estado, Acao(caminho[indice]), mapa.grafo)
    return estado


def explicar_bloqueio(estado: Estado, destino: str, grafo: Grafo) -> str:
    """Diz por que o movimento até `destino` é recusado; devolve "" se ele é permitido. O(grau)."""
    if not grafo.tem_vertice(destino):
        return f"bloqueado: o local {destino} não existe no mapa"
    aresta = grafo.aresta(estado.posicao, destino)
    if aresta is None:
        return f"bloqueado: não há conexão de {estado.posicao} para {destino}"
    if estado.energia < aresta.custo:
        return f"energia insuficiente: o movimento custa {aresta.custo} e restam {estado.energia}"
    if aresta.porta is not None and aresta.porta not in estado.pistas:
        return f"bloqueado: a passagem para {destino} exige a pista {aresta.porta}"
    return ""


def portas_da_pista(pista: str, grafo: Grafo) -> list[str]:
    """Lista as portas (arestas) que a pista libera, no formato "C-E". O(V + E).

    Cada ligação aparece nas listas dos dois vértices; a comparação
    `vertice < aresta.destino` faz cada porta ser listada uma vez só.
    """
    portas = []
    for vertice in grafo.vertices():
        for aresta in grafo.vizinhos(vertice):
            if aresta.porta == pista and vertice < aresta.destino:
                portas.append(f"{vertice}-{aresta.destino}")
    return portas
