"""Fase 5 — A Auditoria Final: as quatro fases encadeadas e o relatório de encerramento.

O relatório não é texto fixo: cada linha é o resultado de uma função de
verificação aplicada ao que o jogador fez. A trilha só é "consistente"
quando todas as verificações passam.
"""

import random
from dataclasses import dataclass

from algoritmos.busca import ResultadoBusca
from algoritmos.ordenacao import merge_sort, primeira_inversao
from dados.gerador import gerar_mapa
from estruturas.avl import ArvoreAVL
from jogo.fase1 import (
    ResultadoOrdenacao,
    chave_auditoria,
    ordenar_lote,
    preparar_lote,
    verificar_integridade,
)
from jogo.fase2 import Triagem
from jogo.fase3 import ALGORITMOS_DE_BUSCA, ExploracaoDoMapa, resolver
from jogo.regras_mapa import MovimentoInvalidoError, percorrer
from modelo.evidencia import Evidencia
from modelo.grafo import Mapa
from modelo.registro import Registro

INDICE_DA_BFS = 0
CAMINHO_MANUAL = "manual"


@dataclass
class Verificacao:
    """Uma linha do relatório de encerramento."""

    descricao: str
    passou: bool
    detalhe: str


@dataclass
class RelatorioDeEncerramento:
    """Resultado da auditoria: as verificações e os dados do caminho."""

    verificacoes: list[Verificacao]
    caminho: list[str] | None
    origem_do_caminho: str          # "manual" ou o nome da busca que o encontrou
    custo: int
    estados_expandidos: int         # da busca que encontrou ou validou o caminho
    tempo_ms: float

    @property
    def consistente(self) -> bool:
        """A trilha é consistente só se todas as verificações passaram."""
        for verificacao in self.verificacoes:
            if not verificacao.passou:
                return False
        return True


@dataclass
class ValidacaoDoCaminho:
    """Comparação do caminho manual do jogador com o caminho mínimo da BFS."""

    custo_do_jogador: int
    custo_minimo: int
    busca: ResultadoBusca

    @property
    def movimentos_a_mais(self) -> int:
        """Quantos movimentos o jogador fez além do mínimo; 0 se o caminho é mínimo."""
        return self.custo_do_jogador - self.custo_minimo


@dataclass
class LinhaDeComparacao:
    """Uma execução de busca em um cenário, para a tabela BFS x DFS."""

    cenario: str
    algoritmo: str
    caminho: list[str] | None
    custo: int
    estados_expandidos: int
    estados_repetidos: int
    max_fronteira: int
    tempo_ms: float
    altura_avl: int


def verificar_lote_ordenado(ordenado: list[Registro] | None) -> Verificacao:
    """R1.1: o lote não tem nenhuma inversão pela chave da auditoria. O(n)."""
    descricao = "Lote ordenado por zona, seção e horário (R1.1)"
    if ordenado is None:
        return Verificacao(descricao, False, "o lote ainda não foi ordenado")
    posicao = primeira_inversao(ordenado, chave_auditoria)
    if posicao is not None:
        return Verificacao(descricao, False, f"há registros fora de ordem a partir da posição {posicao + 1}")
    return Verificacao(descricao, True, f"{len(ordenado)} registros em ordem")


def verificar_lote_integro(lote: list[Registro], ordenado: list[Registro] | None) -> Verificacao:
    """R1.2: nenhum registro foi perdido ou duplicado na ordenação. O(n)."""
    descricao = "Nenhum registro perdido ou duplicado (R1.2)"
    if ordenado is None:
        return Verificacao(descricao, False, "o lote ainda não foi ordenado")
    if not verificar_integridade(lote, ordenado):
        return Verificacao(descricao, False, "o conjunto de ids mudou")
    return Verificacao(descricao, True, f"os mesmos {len(lote)} ids antes e depois")


def verificar_custodia(triagem: Triagem) -> Verificacao:
    """A custódia está completa e em ordem crescente de lacre. O(n)."""
    descricao = "Custódia completa e em ordem de lacre"
    if not triagem.venceu():
        return Verificacao(descricao, False, "ainda há evidências fora da lista de custódia")
    lacre_anterior = 0
    for evidencia in triagem.custodia:
        if evidencia.ordem_custodia <= lacre_anterior:
            return Verificacao(descricao, False, f"{evidencia.codigo} está fora da ordem de lacre")
        lacre_anterior = evidencia.ordem_custodia
    codigos = ", ".join(evidencia.codigo for evidencia in triagem.custodia)
    return Verificacao(descricao, True, f"sequência {codigos}")


def verificar_caminho(mapa: Mapa, caminho: list[str] | None) -> Verificacao:
    """O caminho, reexecutado passo a passo por `aplicar`, é aceito e termina no destino."""
    descricao = "Caminho válido, reexecutado pelas regras do mapa"
    if caminho is None:
        return Verificacao(descricao, False, "nenhum caminho foi registrado")
    try:
        final = percorrer(mapa, caminho)
    except MovimentoInvalidoError as erro:
        return Verificacao(descricao, False, str(erro))
    if final.posicao != mapa.destino:
        return Verificacao(descricao, False, f"o caminho termina em {final.posicao}, não em {mapa.destino}")
    return Verificacao(descricao, True, f"{len(caminho) - 1} movimentos aceitos até {mapa.destino}")


def verificar_pistas(mapa: Mapa, caminho: list[str] | None) -> Verificacao:
    """As pistas exigidas pelas portas atravessadas estão com o jogador ao chegar. O(n · grau)."""
    descricao = "Pistas exigidas presentes na chegada"
    if caminho is None:
        return Verificacao(descricao, False, "nenhum caminho foi registrado")
    try:
        final = percorrer(mapa, caminho)
    except MovimentoInvalidoError as erro:
        return Verificacao(descricao, False, str(erro))
    exigidas = []
    for indice in range(len(caminho) - 1):
        aresta = mapa.grafo.aresta(caminho[indice], caminho[indice + 1])
        if aresta.porta is not None and aresta.porta not in exigidas:
            exigidas.append(aresta.porta)
    for pista in exigidas:
        if pista not in final.pistas:
            return Verificacao(descricao, False, f"falta a pista {pista}")
    if len(exigidas) == 0:
        return Verificacao(descricao, True, "nenhuma porta atravessada")
    return Verificacao(descricao, True, "pistas " + ", ".join(exigidas))


def preparar_cenario_grande(seed: int) -> Mapa:
    """Gera, a partir da seed, um mapa maior que tenha solução. Mesma seed, mesmo mapa.

    O gerador pode produzir mapas impossíveis; a própria BFS confere, e o
    laço sorteia outro mapa com o mesmo gerador até achar um com caminho.
    """
    rng = random.Random(seed)
    mapa = gerar_mapa(rng)
    while resolver(mapa, INDICE_DA_BFS, ArvoreAVL()).caminho is None:
        mapa = gerar_mapa(rng)
    return mapa


def limite_de_estados(mapa: Mapa) -> int:
    """Limite superior do espaço de busca: vértices x 2^pistas x (energia + 1). O(V).

    Cada vértice pode ser combinado com qualquer subconjunto das pistas e
    com qualquer energia de 0 até a inicial. Cada pista nova dobra o limite.
    """
    vertices = mapa.grafo.vertices()
    pistas = 0
    for vertice in vertices:
        if mapa.grafo.pista(vertice) is not None:
            pistas += 1
    return len(vertices) * 2 ** pistas * (mapa.energia_inicial + 1)


def comparar_buscas(cenarios: list[tuple[str, Mapa]]) -> list[LinhaDeComparacao]:
    """Roda BFS e as duas DFS em cada cenário e devolve a tabela ordenada.

    A tabela é ordenada por estados expandidos com o `merge_sort` próprio;
    o nome do cenário e o da busca desempatam.
    """
    linhas = []
    for nome_do_cenario, mapa in cenarios:
        for indice, (nome_da_busca, _) in enumerate(ALGORITMOS_DE_BUSCA):
            visitados = ArvoreAVL()
            resultado = resolver(mapa, indice, visitados)
            linhas.append(LinhaDeComparacao(
                cenario=nome_do_cenario,
                algoritmo=nome_da_busca,
                caminho=resultado.caminho,
                custo=resultado.custo,
                estados_expandidos=resultado.estados_expandidos,
                estados_repetidos=resultado.estados_repetidos,
                max_fronteira=resultado.max_fronteira,
                tempo_ms=resultado.tempo_ms,
                altura_avl=visitados.altura(),
            ))
    merge_sort(linhas, _chave_da_comparacao)
    return linhas


class AuditoriaFinal:
    """Uma partida completa: lote, triagem, percurso no mapa e relatório."""

    def __init__(self, seed_do_lote: int, mapa: Mapa, evidencias: list[Evidencia],
                 capacidade_retencao: int) -> None:
        self.seed_do_lote = seed_do_lote
        self.mapa = mapa
        self.lote = preparar_lote(seed_do_lote)
        self.ordenacao: ResultadoOrdenacao | None = None
        self.triagem = Triagem(evidencias, capacidade_retencao)
        self.exploracao = ExploracaoDoMapa(mapa)
        self.caminho: list[str] | None = None
        self.custo_do_caminho = 0
        self.origem_do_caminho = ""
        self.busca: ResultadoBusca | None = None

    def ordenar(self, indice_criterio: int, indice_algoritmo: int) -> ResultadoOrdenacao:
        """Etapa 1: ordena o lote e guarda o resultado da última tentativa."""
        self.ordenacao = ordenar_lote(self.lote, indice_criterio, indice_algoritmo)
        return self.ordenacao

    def lote_aceito(self) -> bool:
        """Diz se a última ordenação passou em R1.1 e R1.2. O(1)."""
        return self.ordenacao is not None and self.ordenacao.aprovado

    def custodia_completa(self) -> bool:
        """Etapa 2: diz se a triagem foi concluída. O(1)."""
        return self.triagem.venceu()

    def registrar_caminho_manual(self) -> ValidacaoDoCaminho:
        """Etapa 3, modo manual: guarda o caminho do jogador e o valida com a BFS.

        Só chamar depois que a exploração chegou ao destino. A BFS dá o
        menor número de movimentos; como todo movimento custa 1, é também
        o menor custo.
        """
        self.caminho = self.exploracao.caminho()
        self.custo_do_caminho = self.exploracao.custo()
        self.origem_do_caminho = CAMINHO_MANUAL
        self.busca = resolver(self.mapa, INDICE_DA_BFS, ArvoreAVL())
        return ValidacaoDoCaminho(
            custo_do_jogador=self.exploracao.custo(),
            custo_minimo=self.busca.custo,
            busca=self.busca,
        )

    def pedir_caminho_ao_solver(self, indice_algoritmo: int) -> ResultadoBusca:
        """Etapa 3, modo automático: o solver procura o caminho com a busca escolhida."""
        self.busca = resolver(self.mapa, indice_algoritmo, ArvoreAVL())
        self.caminho = self.busca.caminho
        self.custo_do_caminho = self.busca.custo
        self.origem_do_caminho = ALGORITMOS_DE_BUSCA[indice_algoritmo][0]
        return self.busca

    def caminho_registrado(self) -> bool:
        """Diz se a etapa do mapa já produziu um caminho. O(1)."""
        return self.caminho is not None

    def relatorio(self) -> RelatorioDeEncerramento:
        """Etapa 4: aplica as cinco verificações ao que foi feito e monta o relatório."""
        ordenado = None
        if self.ordenacao is not None:
            ordenado = self.ordenacao.ordenado
        verificacoes = [
            verificar_lote_ordenado(ordenado),
            verificar_lote_integro(self.lote, ordenado),
            verificar_custodia(self.triagem),
            verificar_caminho(self.mapa, self.caminho),
            verificar_pistas(self.mapa, self.caminho),
        ]
        estados_expandidos = 0
        tempo_ms = 0.0
        if self.busca is not None:
            estados_expandidos = self.busca.estados_expandidos
            tempo_ms = self.busca.tempo_ms
        return RelatorioDeEncerramento(
            verificacoes=verificacoes,
            caminho=self.caminho,
            origem_do_caminho=self.origem_do_caminho,
            custo=self.custo_do_caminho,
            estados_expandidos=estados_expandidos,
            tempo_ms=tempo_ms,
        )


def _chave_da_comparacao(linha: LinhaDeComparacao) -> tuple:
    """Chave de ordenação da tabela: menos estados expandidos primeiro."""
    return (linha.estados_expandidos, linha.cenario, linha.algoritmo)
