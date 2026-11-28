"""Apoio para os testes de busca em grafos simples (não é um arquivo de teste)."""

from dataclasses import dataclass

from modelo.grafo import Grafo, Mapa


@dataclass(frozen=True)
class Local:
    """Estado mínimo para buscar em um grafo comum: só a posição."""

    posicao: str

    def chave(self) -> tuple:
        return (self.posicao,)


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


def descrever_mapa(mapa: Mapa) -> tuple:
    """Transforma o mapa em tuplas comparáveis: dados de partida, vértices e arestas."""
    grafo = mapa.grafo
    vertices = []
    for vertice in grafo.vertices():
        arestas = tuple((a.destino, a.custo, a.porta) for a in grafo.vizinhos(vertice))
        vertices.append((vertice, grafo.nome(vertice), grafo.pista(vertice), arestas))
    return (mapa.nome, mapa.inicio, mapa.destino, mapa.energia_inicial, tuple(vertices))
