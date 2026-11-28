"""Fase 3 — O Mapa das Seções: percurso manual pelo mapa."""

from estruturas.erros import EstruturaVaziaError
from estruturas.lista_ligada import ListaDupla
from estruturas.pilha import Pilha
from jogo.regras_mapa import (
    Acao,
    MovimentoInvalidoError,
    acoes_validas,
    aplicar,
    estado_inicial,
    portas_da_pista,
)
from modelo.estado import Estado
from modelo.grafo import Mapa


class ExploracaoDoMapa:
    """Percurso manual: estado atual, trilha percorrida e pilha de estados para desfazer."""

    def __init__(self, mapa: Mapa) -> None:
        self.mapa = mapa
        self.estado: Estado = estado_inicial(mapa)
        self._anteriores = Pilha()
        self.trilha = ListaDupla()
        self.trilha.inserir_fim(mapa.inicio)

    def mover(self, destino: str) -> tuple[bool, str]:
        """Tenta ir para o vértice `destino`. O custo é o de `aplicar`.

        Usa a mesma função `aplicar` do solver. Se o movimento é recusado,
        devolve (False, motivo) e o estado continua o mesmo.
        """
        try:
            novo = aplicar(self.estado, Acao(destino), self.mapa.grafo)
        except MovimentoInvalidoError as erro:
            return False, str(erro)

        mensagem = f"movimento aceito: você está em {destino}"
        if len(novo.pistas) > len(self.estado.pistas):
            pista = self.mapa.grafo.pista(destino)
            portas = ", ".join(portas_da_pista(pista, self.mapa.grafo))
            mensagem += f"; pista {pista} coletada, portas liberadas: {portas}"

        self._anteriores.push(self.estado)
        self.estado = novo
        self.trilha.inserir_fim(destino)
        return True, mensagem

    def desfazer(self) -> tuple[bool, str]:
        """Volta ao estado anterior ao último movimento. O(1).

        Como Estado é imutável, desfazer é só desempilhar o estado guardado.
        """
        try:
            self.estado = self._anteriores.pop()
        except EstruturaVaziaError:
            return False, "não há movimento para desfazer"
        self.trilha.remover_fim()
        return True, f"movimento desfeito: você voltou para {self.estado.posicao}"

    def reiniciar(self) -> None:
        """Volta ao início do mapa, com a energia cheia e sem pistas. O(1)."""
        self.estado = estado_inicial(self.mapa)
        self._anteriores = Pilha()
        self.trilha = ListaDupla()
        self.trilha.inserir_fim(self.mapa.inicio)

    def chegou(self) -> bool:
        """Regra R3.5: o objetivo é estar no vértice de destino. O(1)."""
        return self.estado.posicao == self.mapa.destino

    def sem_saida(self) -> bool:
        """Diz se o jogador não chegou e não tem nenhum movimento permitido. O(grau)."""
        return not self.chegou() and len(acoes_validas(self.estado, self.mapa.grafo)) == 0

    def caminho(self) -> list[str]:
        """Posições percorridas, do início até a atual. O(n)."""
        return list(self.trilha)

    def custo(self) -> int:
        """Energia já gasta no percurso. O(1)."""
        return self.mapa.energia_inicial - self.estado.energia
