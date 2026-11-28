"""Fase 4 — O Cofre dos Estados: reconhecer quando duas configurações são o mesmo estado.

O jogo mostra pares de configurações e pergunta se são o mesmo estado.
A resposta certa não está escrita aqui: ela sai da comparação das chaves
canônicas, e a AVL confirma, aceitando as duas chaves ou recusando a
segunda como duplicata.
"""

from dataclasses import dataclass

from estruturas.avl import ArvoreAVL
from jogo.regras_mapa import percorrer
from modelo.estado import Estado
from modelo.grafo import Mapa

# Trilhas no mapa de Verídia que produzem as configurações do enigma.
# São as perguntas da fase; cada estado é calculado por `percorrer`, ou seja,
# todas as seis situações podem ser alcançadas andando pelo mapa.
PARES_DE_TRILHAS = [
    (["A", "B", "G"], ["A", "C", "G"]),                       # mesmo local e energia; só a primeira tem SEQ
    (["A", "B"], ["A", "B", "A", "B"]),                       # mesmo local e pistas; energias 5 e 3
    (["A", "B", "A", "B", "D"], ["A", "B", "G", "B", "D"]),   # caminhos diferentes, mesmo estado
]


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

    1. Mesmo local e mesma energia, com pistas diferentes.
    2. Mesmo local e mesmas pistas, com energias diferentes.
    3. Mesmo estado alcançado por dois caminhos diferentes.
    O custo é o de `percorrer`: um `aplicar` por passo de cada trilha.
    """
    pares = []
    for primeira, segunda in PARES_DE_TRILHAS:
        pares.append(Par(
            Configuracao(f"em {primeira[-1]}, vindo por {_seta(primeira)}", percorrer(mapa, primeira)),
            Configuracao(f"em {segunda[-1]}, vindo por {_seta(segunda)}", percorrer(mapa, segunda)),
        ))
    return pares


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
