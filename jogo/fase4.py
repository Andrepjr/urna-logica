"""Fase 4 — O Cofre dos Estados: reconhecer quando duas configurações são o mesmo estado.

O jogo mostra pares de configurações e pergunta se são o mesmo estado.
A resposta certa não está escrita aqui: ela sai da comparação das chaves
canônicas, e a AVL confirma, aceitando as duas chaves ou recusando a
segunda como duplicata.
"""

from dataclasses import dataclass

from estruturas.avl import ArvoreAVL
from jogo.regras_mapa import estado_inicial, percorrer, portas_da_pista
from modelo.estado import Estado
from modelo.grafo import Mapa

# Trilhas no mapa de Verídia que produzem as configurações do enigma.
# São as perguntas da fase; cada estado é calculado por `percorrer`.
TRILHA_ATE_A_AUTENTICACAO = ["A", "B", "D"]
TRILHA_DE_IDA_E_VOLTA = ["A", "C", "A"]
TRILHA_REPETINDO_O_COMECO = ["A", "B", "A", "B", "D"]
TRILHA_PELO_POSTO = ["A", "B", "G", "B", "D"]


@dataclass(frozen=True)
class Configuracao:
    """Uma configuração mostrada ao jogador: como se chegou nela e o estado resultante."""

    descricao: str
    estado: Estado


@dataclass(frozen=True)
class Par:
    """Duas configurações a comparar."""

    primeira: Configuracao
    segunda: Configuracao


@dataclass(frozen=True)
class Veredito:
    """O que aconteceu depois de uma resposta do jogador."""

    acertou: bool
    sao_iguais: bool
    primeira_inserida: bool     # a AVL aceitou a chave da primeira configuração
    segunda_inserida: bool      # False quando a AVL recusou a segunda como duplicata
    explicacao: str


def montar_pares(mapa: Mapa) -> list[Par]:
    """Monta os três pares do enigma aplicando as trilhas com as regras do mapa.

    1. Mesmo vértice, com e sem a pista que ele guarda.
    2. Mesmo vértice e mesmas pistas, com energias diferentes.
    3. Mesmo estado alcançado por dois caminhos diferentes.
    """
    com_pista = percorrer(mapa, TRILHA_ATE_A_AUTENTICACAO)
    pista = mapa.grafo.pista(com_pista.posicao)
    sem_pista = Estado(
        posicao=com_pista.posicao,
        pistas=com_pista.pistas - {pista},
        portas=com_pista.portas - frozenset(portas_da_pista(pista, mapa.grafo)),
        energia=com_pista.energia,
    )
    inicial = estado_inicial(mapa)
    ida_e_volta = percorrer(mapa, TRILHA_DE_IDA_E_VOLTA)
    por_um_caminho = percorrer(mapa, TRILHA_REPETINDO_O_COMECO)
    por_outro_caminho = percorrer(mapa, TRILHA_PELO_POSTO)
    return [
        Par(
            Configuracao(f"chegou por {_seta(TRILHA_ATE_A_AUTENTICACAO)}", com_pista),
            Configuracao(f"mesma posição e energia, mas sem a pista {pista}", sem_pista),
        ),
        Par(
            Configuracao("acabou de começar a auditoria", inicial),
            Configuracao(f"foi e voltou por {_seta(TRILHA_DE_IDA_E_VOLTA)}", ida_e_volta),
        ),
        Par(
            Configuracao(f"chegou por {_seta(TRILHA_REPETINDO_O_COMECO)}", por_um_caminho),
            Configuracao(f"chegou por {_seta(TRILHA_PELO_POSTO)}", por_outro_caminho),
        ),
    ]


def explicar_diferenca(primeiro: Estado, segundo: Estado) -> str:
    """Diz quais campos do estado diferem, ou que os quatro são iguais. O(p)."""
    diferencas = []
    if primeiro.posicao != segundo.posicao:
        diferencas.append("a posição")
    if primeiro.pistas != segundo.pistas:
        diferencas.append("as pistas")
    if primeiro.portas != segundo.portas:
        diferencas.append("as portas liberadas")
    if primeiro.energia != segundo.energia:
        diferencas.append("a energia")
    if len(diferencas) == 0:
        return (
            "posição, pistas, portas e energia são iguais; "
            "o caminho percorrido não faz parte do estado"
        )
    if len(diferencas) == 1:
        lista = diferencas[0]
    else:
        lista = ", ".join(diferencas[:-1]) + " e " + diferencas[-1]
    return f"muda {lista}; a partir de cada configuração as ações possíveis não são as mesmas"


class CofreDosEstados:
    """Estado da Fase 4: os pares, a AVL onde as chaves são inseridas e os acertos."""

    def __init__(self, mapa: Mapa) -> None:
        self.pares = montar_pares(mapa)
        self.arvore = ArvoreAVL()
        self.indice = 0
        self.acertos = 0

    def par_atual(self) -> Par:
        """Devolve o par que está sendo perguntado. Só chamar se `terminou()` for False."""
        return self.pares[self.indice]

    def responder(self, resposta_iguais: bool) -> Veredito:
        """Confere a resposta, insere as duas chaves na AVL e avança para o próximo par.

        O(log n) pelas duas inserções na AVL.
        """
        par = self.par_atual()
        chave_primeira = par.primeira.estado.chave()
        chave_segunda = par.segunda.estado.chave()
        sao_iguais = chave_primeira == chave_segunda
        acertou = resposta_iguais == sao_iguais

        primeira_inserida = self.arvore.inserir(chave_primeira)
        segunda_inserida = self.arvore.inserir(chave_segunda)

        if acertou:
            self.acertos += 1
        self.indice += 1
        return Veredito(
            acertou=acertou,
            sao_iguais=sao_iguais,
            primeira_inserida=primeira_inserida,
            segunda_inserida=segunda_inserida,
            explicacao=explicar_diferenca(par.primeira.estado, par.segunda.estado),
        )

    def terminou(self) -> bool:
        """Diz se todos os pares já foram respondidos. O(1)."""
        return self.indice >= len(self.pares)

    def venceu(self) -> bool:
        """O selo sai quando o jogador acerta todos os pares. O(1)."""
        return self.terminou() and self.acertos == len(self.pares)


def _seta(trilha: list[str]) -> str:
    """Escreve uma trilha como "A-B-D"."""
    return "-".join(trilha)
