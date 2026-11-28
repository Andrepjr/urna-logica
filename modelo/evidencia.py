"""Evidência da Central de Triagem (Fase 2)."""

from dataclasses import dataclass

CONFERIDA = "CONFERIDA"
DIVERGENTE = "DIVERGENTE"


@dataclass(frozen=True)
class Evidencia:
    """Uma evidência fictícia que chega à triagem. Imutável."""

    codigo: str           # "E1"
    status: str           # CONFERIDA | DIVERGENTE
    ordem_custodia: int   # número do lacre; 0 se divergente
