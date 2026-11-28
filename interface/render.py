"""Desenho em texto das estruturas e dos dados do jogo.

Todas as funções devolvem uma string pronta; quem imprime é `interface/menu.py`.
Só são usados caracteres simples, para o desenho sair igual em qualquer terminal.
"""

from typing import Any, Callable, Iterable

from algoritmos.busca import ResultadoBusca
from estruturas.avl import ArvoreAVL
from jogo.fase1 import ResultadoOrdenacao
from jogo.fase2 import Triagem
from jogo.progresso import NOMES_DAS_FASES, TOTAL_DE_FASES, Progresso
from modelo.estado import Estado
from modelo.evidencia import CONFERIDA, Evidencia
from modelo.grafo import Mapa
from modelo.registro import Registro

LARGURA = 74


def titulo(texto: str) -> str:
    """Faixa de título de uma tela."""
    linha = "=" * LARGURA
    return f"\n{linha}\n{texto}\n{linha}"


def cabecalho(progresso: Progresso) -> str:
    """Linha de situação mostrada em toda tela: seed e selos."""
    return f"[seed {progresso.seed}] Selos: {desenhar_selos(progresso)}"


def desenhar_selos(progresso: Progresso) -> str:
    """Mostra os cinco selos; o número aparece quando o selo foi conquistado."""
    partes = []
    for fase in range(1, TOTAL_DE_FASES + 1):
        if progresso.tem_selo(fase):
            partes.append(f"[{fase}]")
        else:
            partes.append("[ ]")
    return " ".join(partes) + f"  ({progresso.total_de_selos()} de {TOTAL_DE_FASES})"


def desenhar_resultados(progresso: Progresso) -> str:
    """Quadro de selos e reinícios por fase."""
    linhas = []
    for fase in range(1, TOTAL_DE_FASES + 1):
        situacao = "selo conquistado" if progresso.tem_selo(fase) else "sem selo"
        linhas.append(
            f"  Fase {fase} - {NOMES_DAS_FASES[fase - 1]:<24} {situacao:<17}"
            f" reinícios: {progresso.reinicios(fase)}"
        )
    return "\n".join(linhas)


def tabela_registros(registros: list[Registro]) -> str:
    """Tabela dos registros, uma linha por registro, numerada a partir de 1."""
    linhas = ["   #  id        zona  seção  opção  horário   situação"]
    for posicao, r in enumerate(registros, start=1):
        linhas.append(
            f"  {posicao:>2}  {r.id_registro}   {r.zona:02d}    {r.secao:03d}"
            f"    {r.opcao}   {r.timestamp}  {r.status}"
        )
    return "\n".join(linhas)


def linha_metricas(resultado: ResultadoOrdenacao, seed: int) -> str:
    """Resumo de uma ordenação: algoritmo, critério, contadores, tempo e seed."""
    metricas = resultado.metricas
    return (
        f"Algoritmo: {resultado.algoritmo} | Critério: {resultado.criterio}\n"
        f"Comparações: {metricas.comparacoes} | Movimentações: {metricas.movimentacoes}"
        f" | Tempo: {metricas.tempo_ms:.3f} ms | Seed: {seed}"
    )


def desenhar_fila(itens: Iterable, formatar: Callable[[Any], str] = str) -> str:
    """Fila da frente para o fim: "frente -> [a] [b] <- fim"."""
    caixas = _caixas(itens, formatar)
    if not caixas:
        return "(vazia)"
    return "frente -> " + " ".join(caixas) + " <- fim"


def desenhar_pilha(itens: Iterable, formatar: Callable[[Any], str] = str) -> str:
    """Pilha do topo para a base: "topo -> [b] [a] <- base"."""
    caixas = _caixas(itens, formatar)
    if not caixas:
        return "(vazia)"
    return "topo -> " + " ".join(caixas) + " <- base"


def desenhar_lista(itens: Iterable, formatar: Callable[[Any], str] = str) -> str:
    """Lista ligada na ordem recebida, com os elos entre os nós: "[a] <-> [b]"."""
    caixas = _caixas(itens, formatar)
    if not caixas:
        return "(vazia)"
    return " <-> ".join(caixas)


def codigo_evidencia(evidencia: Evidencia) -> str:
    """Só o código: é o que se vê de uma evidência que ainda está na fila."""
    return evidencia.codigo


def detalhe_evidencia(evidencia: Evidencia) -> str:
    """Código e lacre, ou código e DIVERGENTE, para evidências já examinadas."""
    if evidencia.status == CONFERIDA:
        return f"{evidencia.codigo} lacre {evidencia.ordem_custodia}"
    return f"{evidencia.codigo} {evidencia.status}"


def desenhar_triagem(triagem: Triagem) -> str:
    """Estado completo da Fase 2: as quatro estruturas e o histórico."""
    historico = _caixas(triagem.historico, lambda acao: f"{acao.tipo} {acao.evidencia.codigo}")
    if historico:
        texto_historico = "mais recente -> " + " ".join(historico)
    else:
        texto_historico = "(vazio)"
    return "\n".join([
        f"  Fila de entrada:      {desenhar_fila(triagem.fila, codigo_evidencia)}",
        f"  Pilha de retenção:    {desenhar_pilha(triagem.retencao, detalhe_evidencia)}"
        f"   ({len(triagem.retencao)} de {triagem.capacidade_retencao})",
        f"  Lista de custódia:    {desenhar_lista(triagem.custodia, detalhe_evidencia)}",
        f"    de trás para frente: {desenhar_lista(triagem.custodia.reverso(), detalhe_evidencia)}",
        f"  Descarte:             {desenhar_lista(triagem.descarte, detalhe_evidencia)}",
        f"  Histórico de ações:   {texto_historico}",
    ])


def desenhar_mapa(mapa: Mapa, estado: Estado) -> str:
    """Lista cada local do mapa com suas conexões, portas e pistas.

    ">" marca onde o jogador está e "*" marca o destino.
    """
    grafo = mapa.grafo
    linhas = [f"{mapa.nome}   (> você está aqui, * destino)"]
    for vertice in grafo.vertices():
        if vertice == estado.posicao:
            marca = ">"
        elif vertice == mapa.destino:
            marca = "*"
        else:
            marca = " "
        conexoes = []
        for aresta in grafo.vizinhos(vertice):
            if aresta.porta is None:
                conexoes.append(aresta.destino)
            else:
                conexoes.append(f"{aresta.destino} (porta {aresta.porta})")
        pista = grafo.pista(vertice)
        if pista is None:
            nota = ""
        elif pista in estado.pistas:
            nota = f"   [pista {pista}: coletada]"
        else:
            nota = f"   [guarda a pista {pista}]"
        linhas.append(
            f" {marca} {vertice}  {grafo.nome(vertice):<21} liga com: {', '.join(conexoes)}{nota}"
        )
    return "\n".join(linhas)


def desenhar_estado(estado: Estado) -> str:
    """Uma linha com os quatro campos do estado: posição, energia, pistas e portas."""
    # A chave canônica já traz pistas e portas em ordem alfabética.
    _, pistas, portas, _ = estado.chave()
    texto_pistas = ", ".join(pistas) if pistas else "nenhuma"
    texto_portas = ", ".join(portas) if portas else "nenhuma"
    return (
        f"Posição: {estado.posicao} | Energia: {estado.energia} | "
        f"Pistas: {texto_pistas} | Portas liberadas: {texto_portas}"
    )


def desenhar_trilha(caminho: list[str]) -> str:
    """Caminho percorrido: "A -> B -> D"."""
    return " -> ".join(caminho)


def rotulo_chave(chave: tuple) -> str:
    """Forma curta de uma chave de estado: "D/4+AUT+SEQ" (posição/energia+pistas)."""
    posicao, pistas, _, energia = chave
    texto = f"{posicao}/{energia}"
    for pista in pistas:
        texto += f"+{pista}"
    return texto


def desenhar_ordem_visita(chaves: list[tuple]) -> str:
    """Ordem em que os estados foram expandidos, quebrada em linhas de até LARGURA colunas."""
    linhas = []
    linha = " "
    for chave in chaves:
        rotulo = rotulo_chave(chave)
        if len(linha) + 1 + len(rotulo) > LARGURA:
            linhas.append(linha)
            linha = " "
        linha += " " + rotulo
    linhas.append(linha)
    return "\n".join(linhas)


def desenhar_resultado_busca(algoritmo: str, resultado: ResultadoBusca) -> str:
    """Relato de uma execução do solver: caminho, custo, contadores, tempo e ordem de visita."""
    if resultado.caminho is None:
        texto_caminho = "nenhum caminho válido encontrado"
    else:
        texto_caminho = f"{desenhar_trilha(resultado.caminho)}   (custo {resultado.custo} de energia)"
    return "\n".join([
        f"Algoritmo: {algoritmo}",
        f"Caminho: {texto_caminho}",
        f"Estados expandidos: {resultado.estados_expandidos} | "
        f"Repetidos barrados: {resultado.estados_repetidos} | "
        f"Maior fronteira: {resultado.max_fronteira} | Tempo: {resultado.tempo_ms:.3f} ms",
        "Ordem de visita (posição/energia+pistas):",
        desenhar_ordem_visita(resultado.ordem_visita),
    ])


def desenhar_resumo_avl(arvore: ArvoreAVL) -> str:
    """Uma linha com tamanho, altura e contagem de rotações da AVL."""
    rotacoes = arvore.rotacoes
    return (
        f"AVL de visitados: {len(arvore)} chaves | altura {arvore.altura()} | rotações "
        f"LL {rotacoes['LL']}, RR {rotacoes['RR']}, LR {rotacoes['LR']}, RL {rotacoes['RL']}"
    )


def _caixas(itens: Iterable, formatar: Callable[[Any], str]) -> list[str]:
    """Transforma cada item em "[texto]"."""
    return [f"[{formatar(item)}]" for item in itens]
