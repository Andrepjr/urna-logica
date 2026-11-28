"""Estado da partida da interface web, guardado em memória (uma partida por processo)."""

import threading

from jogo.fase1 import ResultadoOrdenacao, preparar_lote
from jogo.progresso import Progresso
from modelo.registro import Registro


class Sessao:
    """Guarda o progresso (selos e histórico) e o estado de cada fase já disponível na web."""

    def __init__(self, seed: int) -> None:
        self.seed = seed
        self.progresso = Progresso(seed)
        # O servidor atende cada requisição em uma thread; a trava garante uma jogada por vez.
        self.trava = threading.Lock()
        self.lote: list[Registro] = preparar_lote(seed)
        self.resultado: ResultadoOrdenacao | None = None
        self.execucoes: list[dict] = []

    def reiniciar_fase1(self) -> None:
        """Volta o lote à ordem embaralhada da seed; as execuções já feitas continuam listadas."""
        self.lote = preparar_lote(self.seed)
        self.resultado = None
        self.progresso.registrar_reinicio(1)
