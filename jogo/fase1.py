"""Fase 1 — O Arquivo Embaralhado: ordenar o lote pela chave da auditoria."""

import random
from dataclasses import dataclass
from typing import Callable

from algoritmos.ordenacao import (
    Metricas,
    bubble_sort,
    merge_sort,
    primeira_inversao,
    quick_sort,
)
from dados.gerador import embaralhar, gerar_registros
from modelo.registro import Registro, carregar_lote

TAMANHO_DO_LOTE = 12


def chave_horario(registro: Registro) -> tuple:
    """Critério 1: só o horário."""
    return (registro.timestamp,)


def chave_zona(registro: Registro) -> tuple:
    """Critério 2: só a zona."""
    return (registro.zona,)


def chave_zona_secao(registro: Registro) -> tuple:
    """Critério 3: zona e, no empate, seção."""
    return (registro.zona, registro.secao)


def chave_auditoria(registro: Registro) -> tuple:
    """Critério 4 e regra da auditoria: zona, seção, horário.

    O id no fim desempata qualquer par, então a ordem é total: os três
    algoritmos chegam exatamente ao mesmo vetor, estáveis ou não.
    """
    return (registro.zona, registro.secao, registro.timestamp, registro.id_registro)


CRITERIOS: list[tuple[str, Callable]] = [
    ("Por horário", chave_horario),
    ("Por zona", chave_zona),
    ("Por zona e seção", chave_zona_secao),
    ("Por zona, seção e horário", chave_auditoria),
]

ALGORITMOS: list[tuple[str, Callable]] = [
    ("Bubble Sort", bubble_sort),
    ("Merge Sort", merge_sort),
    ("Quick Sort", quick_sort),
]


@dataclass
class ResultadoOrdenacao:
    """O que uma tentativa de ordenação produziu e o veredito das regras."""

    criterio: str
    algoritmo: str
    ordenado: list[Registro]
    metricas: Metricas
    posicao_inversao: int | None    # R1.1: None quando o lote está em ordem
    integro: bool                   # R1.2: nenhum registro perdido ou duplicado

    @property
    def aprovado(self) -> bool:
        """O lote é aceito quando R1.1 e R1.2 valem ao mesmo tempo."""
        return self.posicao_inversao is None and self.integro


def preparar_lote(seed: int) -> list[Registro]:
    """Gera e embaralha o lote da fase a partir da seed. Mesma seed, mesmo lote.

    Reembaralha, com o mesmo gerador, até que nenhum critério incompleto
    deixe o lote em ordem por sorte (ver `_criterios_incompletos_falham`).
    """
    rng = random.Random(seed)
    lote = carregar_lote(gerar_registros(TAMANHO_DO_LOTE, rng))
    embaralhar(lote, rng)
    while not _criterios_incompletos_falham(lote):
        embaralhar(lote, rng)
    return lote


def ordenar_lote(lote: list[Registro], indice_criterio: int,
                 indice_algoritmo: int) -> ResultadoOrdenacao:
    """Ordena uma cópia do lote com o critério e o algoritmo escolhidos e aplica as regras.

    O custo é o do algoritmo escolhido; as verificações R1.1 e R1.2 são O(n).
    """
    nome_criterio, chave = CRITERIOS[indice_criterio]
    nome_algoritmo, algoritmo = ALGORITMOS[indice_algoritmo]
    ordenado = list(lote)
    metricas = algoritmo(ordenado, chave)
    return ResultadoOrdenacao(
        criterio=nome_criterio,
        algoritmo=nome_algoritmo,
        ordenado=ordenado,
        metricas=metricas,
        posicao_inversao=primeira_inversao(ordenado, chave_auditoria),
        integro=verificar_integridade(lote, ordenado),
    )


def verificar_integridade(antes: list[Registro], depois: list[Registro]) -> bool:
    """R1.2: o tamanho não mudou e o conjunto de ids é o mesmo. O(n)."""
    if len(antes) != len(depois):
        return False
    ids_antes = {registro.id_registro for registro in antes}
    ids_depois = {registro.id_registro for registro in depois}
    return ids_antes == ids_depois


def descrever_inversao(vetor: list[Registro], posicao: int) -> str:
    """Monta a mensagem do primeiro ponto fora de ordem (posições contadas a partir de 1)."""
    atual = vetor[posicao]
    seguinte = vetor[posicao + 1]
    return (
        f"posição {posicao + 1}: {_resumir(atual)} "
        f"vem antes de {_resumir(seguinte)}"
    )


def _resumir(registro: Registro) -> str:
    """Texto curto com os campos que entram na regra da auditoria."""
    return (
        f"zona {registro.zona:02d} seção {registro.secao:03d} "
        f"horário {registro.timestamp} ({registro.id_registro})"
    )


def _criterios_incompletos_falham(lote: list[Registro]) -> bool:
    """Diz se todo critério diferente da regra da auditoria deixa o lote fora de ordem.

    Testa com os mesmos algoritmos que o jogador usa. Sem essa conferência,
    um critério como "zona e seção" poderia passar por acaso quando os
    registros empatados já chegassem na ordem certa de horário.
    """
    for _, chave in CRITERIOS:
        if chave is chave_auditoria:
            continue
        for _, algoritmo in ALGORITMOS:
            copia = list(lote)
            algoritmo(copia, chave)
            if primeira_inversao(copia, chave_auditoria) is None:
                return False
    return True
