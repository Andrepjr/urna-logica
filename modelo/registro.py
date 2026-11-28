"""Registro de votação fictício e carga de lotes com validação de id único."""

from dataclasses import dataclass

STATUS_VALIDOS = ("PENDENTE", "CONFERIDO", "DIVERGENTE")


class IdRepetidoError(ValueError):
    """Levantado quando a carga encontra dois registros com o mesmo id_registro."""


@dataclass(frozen=True)
class Registro:
    """Um registro fictício de votação. Imutável: ordenar só troca posições no vetor."""

    id_registro: str      # "VR-0081", único no lote
    zona: int
    secao: int
    opcao: int            # código fictício de opção
    timestamp: str        # "18:42:10" (HH:MM:SS compara certo como string)
    status: str           # PENDENTE | CONFERIDO | DIVERGENTE


def carregar_lote(registros: list[Registro]) -> list[Registro]:
    """Valida os ids e devolve um vetor novo com os mesmos registros (regra R1.3).

    Levanta IdRepetidoError no primeiro id repetido, antes de devolver qualquer
    coisa. O(n): cada id é consultado e guardado uma vez no conjunto de vistos.
    """
    ids_vistos: set[str] = set()
    for registro in registros:
        if registro.id_registro in ids_vistos:
            raise IdRepetidoError(f"id repetido na carga: {registro.id_registro}")
        ids_vistos.add(registro.id_registro)
    return list(registros)
