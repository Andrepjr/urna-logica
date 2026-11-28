"""Estado da partida da interface web, guardado em memória (uma partida por processo)."""

import threading

from dados.carregador import carregar_mapa, carregar_triagem
from estruturas.avl import ArvoreAVL
from jogo.fase1 import ResultadoOrdenacao, preparar_lote
from jogo.fase2 import Triagem
from jogo.fase3 import ExploracaoDoMapa
from jogo.fase4 import CofreDosEstados
from jogo.progresso import Progresso
from modelo.registro import Registro


class Sessao:
    """Guarda o progresso (selos e histórico) e o estado de cada fase já disponível na web.

    Os objetos de cada fase são os mesmos que o terminal usa: `Triagem`,
    `ExploracaoDoMapa` e o resultado de `ordenar_lote`.
    """

    def __init__(self, seed: int) -> None:
        self.seed = seed
        self.progresso = Progresso(seed)
        # O servidor atende cada requisição em uma thread; a trava garante uma jogada por vez.
        self.trava = threading.Lock()

        # Fase 1
        self.lote: list[Registro] = preparar_lote(seed)
        self.resultado: ResultadoOrdenacao | None = None
        self.execucoes: list[dict] = []

        # Fase 2
        evidencias, capacidade = carregar_triagem()
        self.triagem = Triagem(evidencias, capacidade)

        # Fase 3
        self.mapa = carregar_mapa()
        self.exploracao = ExploracaoDoMapa(self.mapa)
        self.solver: dict | None = None      # resumo da última execução do solver

        # Fase 4
        self.cofre = CofreDosEstados(self.mapa)
        self.ultimo_par: dict | None = None  # o par respondido por último e o veredito
        self.laboratorio = ArvoreAVL()       # árvore de números do laboratório; não vale selo
        self.log_do_laboratorio: list[str] = []

        # Fase 5
        self.relatorio: dict | None = None   # último relatório de encerramento emitido

    def reiniciar_fase1(self) -> None:
        """Volta o lote à ordem embaralhada da seed; as execuções já feitas continuam listadas."""
        self.lote = preparar_lote(self.seed)
        self.resultado = None
        self.progresso.registrar_reinicio(1)

    def reiniciar_fase2(self) -> None:
        """Devolve todas as evidências à fila e limpa o histórico."""
        self.triagem.reiniciar()
        self.progresso.registrar_reinicio(2)

    def reiniciar_fase3(self) -> None:
        """Volta ao início do mapa com a energia cheia e esquece o resultado do solver."""
        self.exploracao.reiniciar()
        self.solver = None
        self.progresso.registrar_reinicio(3)

    def reiniciar_fase4(self) -> None:
        """Recomeça os pares com um cofre vazio. A árvore do laboratório é mantida."""
        self.cofre = CofreDosEstados(self.mapa)
        self.ultimo_par = None
        self.progresso.registrar_reinicio(4)

    def esvaziar_laboratorio(self) -> None:
        """Troca a árvore do laboratório por uma vazia e limpa o registro de inserções."""
        self.laboratorio = ArvoreAVL()
        self.log_do_laboratorio = []
