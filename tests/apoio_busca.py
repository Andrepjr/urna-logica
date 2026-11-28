"""Apoio para os testes de busca em grafos simples (não é um arquivo de teste)."""

from dataclasses import dataclass

from estruturas.lista_ligada import ListaDupla
from modelo.grafo import Grafo


@dataclass(frozen=True)
class Local:
    """Estado mínimo para buscar em um grafo comum: só a posição."""

    posicao: str

    def chave(self) -> tuple:
        return (self.posicao,)


class VisitadosEmLista:
    """Controle de visitados provisório, sobre a ListaDupla própria.

    Serve enquanto a AVL não existe (ela chega no Incremento 6). Tem o
    mesmo método que a busca usa: inserir(chave) devolve False se já havia.
    """

    def __init__(self) -> None:
        self._chaves = ListaDupla()

    def inserir(self, chave: tuple) -> bool:
        if self._chaves.buscar(chave) != -1:
            return False
        self._chaves.inserir_fim(chave)
        return True


def sucessores_do_grafo(grafo: Grafo):
    """Devolve a função de sucessores para andar pelo grafo, vizinho a vizinho."""
    def sucessores(local: Local) -> list:
        return [(Local(aresta.destino), aresta.custo) for aresta in grafo.vizinhos(local.posicao)]
    return sucessores


def objetivo(destino: str):
    """Devolve a função que reconhece o vértice de destino."""
    def eh_objetivo(local: Local) -> bool:
        return local.posicao == destino
    return eh_objetivo


def montar_grafo(vertices: str, ligacoes: list[str]) -> Grafo:
    """Monta um grafo a partir de "ABC" e ["A-B", "B-C"]."""
    grafo = Grafo()
    for vertice in vertices:
        grafo.adicionar_vertice(vertice)
    for ligacao in ligacoes:
        origem, destino = ligacao.split("-")
        grafo.adicionar_aresta(origem, destino)
    return grafo
