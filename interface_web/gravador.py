"""Grava os passos de uma jogada sem tocar no código do jogo.

O Python tem um recurso de depuração, `sys.settrace`, que avisa uma função
nossa toda vez que uma linha de código vai ser executada. O gravador liga
esse aviso, chama a ação do jogo normalmente e, a cada linha que tiver uma
regra em `narracao.py`, anota um passo: arquivo, função, número REAL da
linha, uma frase simples e os dados para o desenho. No fim, desliga o aviso.

Só interessam linhas de arquivos em `estruturas/`, `algoritmos/`, `modelo/`
e `jogo/`. O código dessas pastas não sabe que está sendo observado.
"""

import linecache
import os
import sys
from dataclasses import dataclass
from typing import Any, Callable

from interface_web import narracao

RAIZ_DO_PROJETO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTAS_OBSERVADAS = ("estruturas", "algoritmos", "modelo", "jogo")


@dataclass
class Gravacao:
    """O que uma jogada produziu: o retorno da ação, os passos e as funções chamadas."""

    retorno: Any
    passos: list[dict]
    chamadas: list[dict]


def gravar(acao: Callable, *argumentos: Any, so_funcoes: tuple[str, ...] | None = None) -> Gravacao:
    """Executa `acao(*argumentos)` observando a execução e devolve a gravação.

    `so_funcoes`, se informado, limita a narração a essas funções. Serve para
    jogadas que rodam muito código (o solver): narra-se só a busca, e não cada
    regra aplicada dentro dela. A lista de funções chamadas continua completa.
    O aviso de linhas é desligado no `finally`, mesmo que a ação levante exceção.
    """
    observador = _Observador(so_funcoes)
    anterior = sys.gettrace()
    sys.settrace(observador.ao_chamar)
    try:
        retorno = acao(*argumentos)
    finally:
        sys.settrace(anterior)
    return Gravacao(retorno, observador.passos, observador.lista_de_chamadas())


def caminho_relativo(arquivo: str) -> str | None:
    """Devolve o caminho relativo (com "/") se o arquivo está em uma pasta observada; senão None."""
    try:
        relativo = os.path.relpath(arquivo, RAIZ_DO_PROJETO)
    except ValueError:          # outro disco, no Windows
        return None
    partes = relativo.replace("\\", "/").split("/")
    if len(partes) < 2 or partes[0] not in PASTAS_OBSERVADAS:
        return None
    return "/".join(partes)


class _Observador:
    """Recebe os avisos do Python e monta a lista de passos e de funções chamadas."""

    def __init__(self, so_funcoes: tuple[str, ...] | None = None) -> None:
        self._so_funcoes = so_funcoes
        self.passos: list[dict] = []
        self._contagem: dict[tuple[str, str], int] = {}    # (arquivo, função) -> nº de chamadas
        self._ordem: list[tuple[str, str]] = []            # na ordem da primeira chamada
        self._pendentes: dict[int, tuple] = {}             # passos "depois" esperando a linha rodar
        self._relativos: dict[str, str | None] = {}        # cache: arquivo -> caminho relativo

    def ao_chamar(self, quadro, evento: str, _argumento):
        """Aviso global: o Python chama aqui sempre que uma função começa a rodar."""
        if evento != "call":
            return None
        arquivo = self._relativo(quadro.f_code.co_filename)
        if arquivo is None:
            return None                                    # fora das pastas observadas: ignora
        funcao = quadro.f_code.co_qualname
        if "<" in funcao:
            return None                                    # lambdas e compreensões não entram na lista
        identificacao = (arquivo, funcao)
        if identificacao not in self._contagem:
            self._contagem[identificacao] = 0
            self._ordem.append(identificacao)
        self._contagem[identificacao] += 1
        narrada = self._so_funcoes is None or funcao in self._so_funcoes
        if narrada and narracao.tem_regras(funcao):
            return self.na_linha                           # acompanha esta função linha a linha
        return None

    def na_linha(self, quadro, evento: str, _argumento):
        """Aviso local: uma linha da função vai rodar ("line") ou a função terminou ("return")."""
        if evento == "line":
            # A linha anterior já rodou: se havia um passo "depois" esperando, ele fecha agora.
            self._fechar_pendente(quadro)
            texto_da_linha = linecache.getline(quadro.f_code.co_filename, quadro.f_lineno)
            regra = narracao.procurar(quadro.f_code.co_qualname, texto_da_linha)
            if regra is not None:
                if regra.quando == narracao.ANTES:
                    self._anotar(regra, quadro, quadro.f_lineno)
                else:
                    self._pendentes[id(quadro)] = (regra, quadro.f_lineno)
        elif evento == "return":
            self._fechar_pendente(quadro)
        return self.na_linha

    def lista_de_chamadas(self) -> list[dict]:
        """Funções chamadas na jogada, na ordem da primeira chamada, com a contagem."""
        return [
            {"arquivo": arquivo, "funcao": funcao, "n": self._contagem[(arquivo, funcao)],
             "nota": narracao.NOTAS.get((arquivo, funcao), "")}
            for arquivo, funcao in self._ordem
        ]

    def _fechar_pendente(self, quadro) -> None:
        pendente = self._pendentes.pop(id(quadro), None)
        if pendente is not None:
            regra, linha = pendente
            self._anotar(regra, quadro, linha)

    def _anotar(self, regra: narracao.Regra, quadro, linha: int) -> None:
        """Monta o passo com as variáveis locais do momento e o guarda."""
        variaveis = quadro.f_locals
        if regra.pilha:
            # Regras de funções recursivas recebem também as variáveis das chamadas
            # que estão "empilhadas" acima desta, da mais recente para a mais antiga.
            variaveis = dict(variaveis)
            variaveis["_pilha"] = _chamadas_empilhadas(quadro)
        try:
            texto = regra.texto(variaveis)
            if texto is None:
                return
            vis = regra.vis(variaveis)
        except (KeyError, IndexError, AttributeError, TypeError):
            # Uma regra que não consegue ler as variáveis nunca pode derrubar a jogada.
            return
        passo = {
            "arquivo": self._relativo(quadro.f_code.co_filename),
            "funcao": quadro.f_code.co_qualname,
            "linha": linha,
            "texto": texto,
            "vis": vis,
        }
        # Uma instrução escrita em várias linhas faz o Python avisar a primeira
        # linha duas vezes. O passo idêntico ao anterior é descartado.
        if self.passos and self.passos[-1] == passo:
            return
        self.passos.append(passo)

    def _relativo(self, arquivo: str) -> str | None:
        if arquivo not in self._relativos:
            self._relativos[arquivo] = caminho_relativo(arquivo)
        return self._relativos[arquivo]


def _chamadas_empilhadas(quadro) -> list[dict]:
    """Variáveis locais de cada chamada da mesma função ainda em andamento (a atual primeiro)."""
    funcao = quadro.f_code.co_qualname
    empilhadas = []
    while quadro is not None:
        if quadro.f_code.co_qualname == funcao:
            empilhadas.append(quadro.f_locals)
        quadro = quadro.f_back
    return empilhadas


def passo_manual(arquivo: str, funcao: str, trecho: str, texto: str, vis: dict) -> dict:
    """Monta um passo de alto nível apontando para a linha real que contém o trecho.

    Usado nas jogadas que não são gravadas linha a linha (o desfazer da Fase 2).
    Levanta ValueError se o trecho não existe mais na função.
    """
    with open(os.path.join(RAIZ_DO_PROJETO, arquivo), encoding="utf-8") as fonte:
        linhas = fonte.read().splitlines()
    nome = funcao.split(".")[-1]
    dentro = False
    for numero, linha in enumerate(linhas, start=1):
        if linha.lstrip().startswith(f"def {nome}("):
            dentro = True
        elif dentro and linha.lstrip().startswith("def "):
            break
        if dentro and trecho in linha:
            return {"arquivo": arquivo, "funcao": funcao, "linha": numero, "texto": texto, "vis": vis}
    raise ValueError(f"trecho não encontrado em {arquivo}, {funcao}: {trecho}")
