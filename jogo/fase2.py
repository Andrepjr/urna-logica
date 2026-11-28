"""Fase 2 — A Central de Triagem: movimentação de evidências entre estruturas."""

from dataclasses import dataclass

from estruturas.erros import EstruturaVaziaError
from estruturas.fila import Fila
from estruturas.lista_ligada import ListaDupla
from estruturas.pilha import Pilha
from jogo.regras_triagem import pode_custodiar, pode_descartar, pode_reter
from modelo.evidencia import CONFERIDA, Evidencia

ACEITAR = "ACEITAR"        # frente da fila -> fim da custódia
RETER = "RETER"            # frente da fila -> pilha de retenção
RECUPERAR = "RECUPERAR"    # topo da pilha de retenção -> fim da custódia
DESCARTAR = "DESCARTAR"    # frente da fila -> descarte
TIPOS_DE_ACAO = (ACEITAR, RETER, RECUPERAR, DESCARTAR)


@dataclass(frozen=True)
class Acao:
    """Uma ação válida já executada; é o que fica guardado no histórico."""

    tipo: str
    evidencia: Evidencia


class Triagem:
    """Estado da Fase 2: fila de entrada, pilha de retenção, custódia, descarte e histórico."""

    def __init__(self, evidencias: list[Evidencia], capacidade_retencao: int) -> None:
        self._evidencias = list(evidencias)
        self.capacidade_retencao = capacidade_retencao
        self._total_conferidas = 0
        for evidencia in self._evidencias:
            if evidencia.status == CONFERIDA:
                self._total_conferidas += 1
        self.historico = Pilha()
        self._montar_estruturas()

    def consultar(self) -> tuple[bool, str]:
        """Olha a frente da fila sem alterar nada. O(1)."""
        try:
            evidencia = self.fila.frente()
        except EstruturaVaziaError:
            return False, "a fila de entrada está vazia"
        return True, (
            f"próxima da fila: {evidencia.codigo}, {evidencia.status}, "
            f"lacre {evidencia.ordem_custodia}"
        )

    def validar(self, tipo: str) -> tuple[bool, str]:
        """Diz se a ação é permitida agora, sem alterar nenhuma estrutura. O(1)."""
        if tipo not in TIPOS_DE_ACAO:
            raise ValueError(f"tipo de ação desconhecido: {tipo}")
        try:
            if tipo == RECUPERAR:
                evidencia = self.retencao.topo()
            else:
                evidencia = self.fila.frente()
        except EstruturaVaziaError:
            if tipo == RECUPERAR:
                return False, "a pilha de retenção está vazia"
            return False, "a fila de entrada está vazia"

        if tipo == RETER:
            return pode_reter(self.retencao, evidencia, self.capacidade_retencao)
        if tipo == DESCARTAR:
            return pode_descartar(evidencia)
        return pode_custodiar(self.custodia, evidencia)

    def executar(self, tipo: str) -> tuple[bool, str]:
        """Executa a ação se ela for válida e a registra no histórico. O(1).

        A validação roda antes de qualquer dequeue ou pop: uma recusa
        devolve (False, motivo) e deixa todas as estruturas como estavam.
        """
        permitido, mensagem = self.validar(tipo)
        if not permitido:
            return False, mensagem

        if tipo == ACEITAR:
            evidencia = self.fila.dequeue()
            self.custodia.inserir_fim(evidencia)
            mensagem = f"{evidencia.codigo} aceita: saiu da fila e entrou no fim da custódia"
        elif tipo == RETER:
            evidencia = self.fila.dequeue()
            self.retencao.push(evidencia)
            mensagem = f"{evidencia.codigo} retida: saiu da fila e foi para o topo da pilha"
        elif tipo == RECUPERAR:
            evidencia = self.retencao.pop()
            self.custodia.inserir_fim(evidencia)
            mensagem = f"{evidencia.codigo} recuperada: saiu da pilha e entrou no fim da custódia"
        else:
            evidencia = self.fila.dequeue()
            self.descarte.inserir_fim(evidencia)
            mensagem = f"{evidencia.codigo} descartada: saiu da fila e foi para o descarte"

        self.historico.push(Acao(tipo, evidencia))
        return True, mensagem

    def desfazer(self) -> tuple[bool, str]:
        """Desfaz a ação mais recente reexecutando as anteriores. O(n) no tamanho do histórico.

        Tira a última ação do histórico, volta as estruturas ao estado
        inicial e reaplica as ações que sobraram, da mais antiga para a
        mais nova. Assim nenhum item precisa voltar para a frente da fila.
        """
        try:
            desfeita = self.historico.pop()
        except EstruturaVaziaError:
            return False, "não há ação para desfazer"

        # Passa o que sobrou para uma pilha auxiliar: a ordem se inverte e
        # a ação mais antiga fica no topo, pronta para ser a primeira reaplicada.
        a_reaplicar = Pilha()
        while not self.historico.esta_vazia():
            a_reaplicar.push(self.historico.pop())

        self._montar_estruturas()
        while not a_reaplicar.esta_vazia():
            self.executar(a_reaplicar.pop().tipo)
        return True, f"ação desfeita: {desfeita.tipo} {desfeita.evidencia.codigo}"

    def reiniciar(self) -> None:
        """Volta a fase ao estado inicial e limpa o histórico. O(n)."""
        self.historico = Pilha()
        self._montar_estruturas()

    def venceu(self) -> bool:
        """Vitória: fila e pilha vazias e todas as CONFERIDAS na custódia. O(1)."""
        return (
            self.fila.esta_vazia()
            and self.retencao.esta_vazia()
            and len(self.custodia) == self._total_conferidas
        )

    def acoes_possiveis(self) -> list[str]:
        """Lista os tipos de ação que seriam aceitos agora. O(1)."""
        possiveis = []
        for tipo in TIPOS_DE_ACAO:
            permitido, _ = self.validar(tipo)
            if permitido:
                possiveis.append(tipo)
        return possiveis

    def sem_saida(self) -> bool:
        """Diz se o jogador está num beco: não venceu e nenhuma ação é aceita. O(1)."""
        return not self.venceu() and len(self.acoes_possiveis()) == 0

    def retrato(self) -> tuple:
        """Devolve os códigos em cada estrutura, para exibir e comparar estados. O(n).

        Ordem: (fila da frente ao fim, pilha do topo à base, custódia, descarte).
        """
        return (
            tuple(e.codigo for e in self.fila),
            tuple(e.codigo for e in self.retencao),
            tuple(e.codigo for e in self.custodia),
            tuple(e.codigo for e in self.descarte),
        )

    def _montar_estruturas(self) -> None:
        """Cria as quatro estruturas no estado inicial: tudo na fila, na ordem de chegada."""
        self.fila = Fila()
        for evidencia in self._evidencias:
            self.fila.enqueue(evidencia)
        self.retencao = Pilha()
        self.custodia = ListaDupla()
        self.descarte = ListaDupla()
