"""Leitura dos arquivos de dados fictícios que ficam na pasta dados/."""

import json
import os

from modelo.evidencia import Evidencia
from modelo.grafo import Grafo, Mapa

PASTA_DE_DADOS = os.path.dirname(os.path.abspath(__file__))
CAMINHO_TRIAGEM = os.path.join(PASTA_DE_DADOS, "triagem.json")
CAMINHO_MAPA = os.path.join(PASTA_DE_DADOS, "mapa_veridia.json")


def carregar_triagem(caminho: str = CAMINHO_TRIAGEM) -> tuple[list[Evidencia], int]:
    """Lê as evidências da Fase 2 e a capacidade da pilha de retenção. O(n).

    Devolve (evidências na ordem de chegada à fila, capacidade da pilha).
    """
    with open(caminho, encoding="utf-8") as arquivo:
        dados = json.load(arquivo)
    evidencias = []
    for item in dados["fila_entrada"]:
        evidencias.append(Evidencia(
            codigo=item["codigo"],
            status=item["status"],
            ordem_custodia=item["ordem_custodia"],
        ))
    return evidencias, dados["capacidade_pilha_retencao"]


def carregar_mapa(caminho: str = CAMINHO_MAPA) -> Mapa:
    """Lê o mapa da Fase 3 de um arquivo JSON. O(V + E)."""
    with open(caminho, encoding="utf-8") as arquivo:
        dados = json.load(arquivo)
    return montar_mapa(dados)


def montar_mapa(dados: dict) -> Mapa:
    """Monta o Mapa a partir do dicionário lido do JSON. O(V + E).

    Levanta ValueError se o mapa for dirigido, pois o Grafo é não dirigido.
    """
    if dados["dirigido"]:
        raise ValueError("só mapas não dirigidos são aceitos")
    grafo = Grafo()
    for vertice in dados["vertices"]:
        grafo.adicionar_vertice(vertice["id"], vertice["nome"], vertice["pista"])
    for aresta in dados["arestas"]:
        grafo.adicionar_aresta(aresta["de"], aresta["para"], aresta["custo"], aresta["porta"])
    return Mapa(
        nome=dados["nome"],
        grafo=grafo,
        inicio=dados["inicio"],
        destino=dados["destino"],
        energia_inicial=dados["energia_inicial"],
    )
