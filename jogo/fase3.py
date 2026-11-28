"""Fase 3 — O Mapa das Seções: percurso manual pelo mapa e solver."""

from algoritmos.busca import ResultadoBusca, bfs, dfs_iterativa, dfs_recursiva
from estruturas.avl import ArvoreAVL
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

ALGORITMOS_DE_BUSCA = [
    ("BFS", bfs),
    ("DFS recursiva", dfs_recursiva),
    ("DFS iterativa", dfs_iterativa),
]


def resolver(mapa: Mapa, indice_algoritmo: int, visitados: ArvoreAVL) -> ResultadoBusca:
    """Procura um caminho até o destino com a busca escolhida. É o solver do jogo.

    Os sucessores de um estado saem de `acoes_validas` e `aplicar`, as
    mesmas funções do modo manual: o solver não tem regras próprias.
    `visitados` é a AVL que barra estados repetidos; quem chama pode
    consultar depois a altura e as rotações dela.
    O custo é o da busca: O(V + E) sobre o espaço de estados, vezes o
    O(log n) de cada inserção na AVL.
    """
    grafo = mapa.grafo

    def eh_objetivo(estado: Estado) -> bool:
        return estado.posicao == mapa.destino

    def sucessores(estado: Estado) -> list[tuple[Estado, int]]:
        proximos = []
        for acao in acoes_validas(estado, grafo):
            novo = aplicar(estado, acao, grafo)
            proximos.append((novo, estado.energia - novo.energia))
        return proximos

    _, busca = ALGORITMOS_DE_BUSCA[indice_algoritmo]
    return busca(estado_inicial(mapa), eh_objetivo, sucessores, visitados)


class ExploracaoDoMapa:
    """Percurso manual: estado atual, trilha, pilha de estados para desfazer e AVL de visitados."""

    def __init__(self, mapa: Mapa) -> None:
        self.mapa = mapa
        self.estado: Estado = estado_inicial(mapa)
        self._anteriores = Pilha()
        self.trilha = ListaDupla()
        self.trilha.inserir_fim(mapa.inicio)
        # Memória das configurações em que o jogador já esteve nesta sessão
        # da fase. Não é apagada por desfazer nem por reiniciar.
        self.visitados = ArvoreAVL()
        self.visitados.inserir(self.estado.chave())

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

        if not self.visitados.inserir(novo.chave()):
            mensagem += "; você já esteve nesta mesma configuração"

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
        """Volta ao início do mapa, com a energia cheia e sem pistas. O(1).

        A AVL de configurações visitadas é mantida de propósito.
        """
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
