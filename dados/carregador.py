"""Leitura dos arquivos de dados fictícios que ficam na pasta dados/."""

import json
import os

from modelo.evidencia import Evidencia

PASTA_DE_DADOS = os.path.dirname(os.path.abspath(__file__))
CAMINHO_TRIAGEM = os.path.join(PASTA_DE_DADOS, "triagem.json")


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
