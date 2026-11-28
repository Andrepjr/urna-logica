"""Validadores da Fase 2 (Central de Triagem).

Cada validador recebe a estrutura de destino e a evidência e devolve
(permitido, mensagem). Nenhum deles altera a estrutura: a camada de jogo
chama o validador primeiro e só depois move o item.
"""

from estruturas.lista_ligada import ListaDupla
from estruturas.pilha import Pilha
from modelo.evidencia import CONFERIDA, DIVERGENTE, Evidencia


def pode_custodiar(lista: ListaDupla, evidencia: Evidencia) -> tuple[bool, str]:
    """Diz se a evidência pode entrar no fim da lista de custódia. O(1).

    Regra: precisa estar CONFERIDA e ter lacre maior que o da última da lista.
    """
    if evidencia.status != CONFERIDA:
        return False, f"{evidencia.codigo} não pode entrar na custódia: está {evidencia.status}"
    if not lista.esta_vazia():
        ultima = lista.fim()
        if evidencia.ordem_custodia <= ultima.ordem_custodia:
            return False, (
                f"{evidencia.codigo} não pode entrar na custódia: o lacre "
                f"{evidencia.ordem_custodia} não é maior que o lacre "
                f"{ultima.ordem_custodia} de {ultima.codigo}, a última da lista"
            )
    return True, f"{evidencia.codigo} pode entrar na custódia"


def pode_reter(pilha: Pilha, evidencia: Evidencia, capacidade: int) -> tuple[bool, str]:
    """Diz se a evidência pode ir para a pilha de retenção. O(1).

    Regra: a pilha precisa ter menos itens que a capacidade.
    """
    if len(pilha) >= capacidade:
        return False, (
            f"{evidencia.codigo} não pode ser retida: a pilha de retenção "
            f"já está cheia ({capacidade} itens)"
        )
    return True, f"{evidencia.codigo} pode ser retida"


def pode_descartar(evidencia: Evidencia) -> tuple[bool, str]:
    """Diz se a evidência pode ir para o descarte. O(1).

    Regra: só evidência DIVERGENTE é descartada.
    """
    if evidencia.status != DIVERGENTE:
        return False, f"{evidencia.codigo} não pode ser descartada: está {evidencia.status}"
    return True, f"{evidencia.codigo} pode ser descartada"
