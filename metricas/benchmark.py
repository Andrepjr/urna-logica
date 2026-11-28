"""Experimentos de desempenho: ordenação, busca e AVL. Grava os resultados em CSV.

Uso: python -m metricas.benchmark [seed]

Os arquivos saem em metricas/resultados/. Cada CSV começa com linhas
"# chave: valor" que descrevem o ambiente da medição; depois vêm o
cabeçalho das colunas e os dados. Este módulo é um ponto de entrada, como
o main.py: só a função `main` escreve na tela.
"""

import csv
import ctypes
import datetime
import math
import os
import platform
import random
import sys
import time
from typing import Callable

from algoritmos.busca import SemControle
from algoritmos.ordenacao import merge_sort
from dados.carregador import carregar_mapa
from dados.gerador import embaralhar, gerar_registros
from estruturas.avl import ArvoreAVL
from jogo.fase1 import ALGORITMOS, chave_auditoria
from jogo.fase3 import ALGORITMOS_DE_BUSCA, resolver
from jogo.fase5 import limite_de_estados, preparar_cenario_grande
from modelo.grafo import Mapa

SEED_PADRAO = 2042
TAMANHOS = (100, 1000, 5000)
REPETICOES = 5
PASTA_DE_RESULTADOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "resultados")

COLUNAS_ORDENACAO = ["algoritmo", "entrada", "n", "comparacoes", "movimentacoes", "tempo_ms_mediana"]
COLUNAS_BUSCA = [
    "cenario", "algoritmo", "controle_de_visitados", "estados_possiveis", "estados_expandidos",
    "repetidos_barrados", "max_fronteira", "movimentos_do_caminho", "custo", "tempo_ms_mediana",
]
COLUNAS_AVL = ["origem", "n", "altura", "limite_teorico", "LL", "RR", "LR", "RL"]

SEQUENCIAS_DE_ROTACAO = [
    ("direita-direita (RR): rotação simples à esquerda", [10, 20, 30]),
    ("esquerda-esquerda (LL): rotação simples à direita", [30, 20, 10]),
    ("esquerda-direita (LR): rotação dupla", [30, 10, 20]),
    ("direita-esquerda (RL): rotação dupla", [10, 30, 20]),
]


def mediana(valores: list[float]) -> float:
    """Mediana de uma lista não vazia, ordenada com o Merge Sort próprio. O(n log n)."""
    ordenados = list(valores)
    merge_sort(ordenados, _identidade)
    meio = len(ordenados) // 2
    if len(ordenados) % 2 == 1:
        return ordenados[meio]
    return (ordenados[meio - 1] + ordenados[meio]) / 2


def medir_ordenacao(seed: int, tamanhos: tuple = TAMANHOS, repeticoes: int = REPETICOES) -> list[dict]:
    """Mede os três sorts em entradas aleatória, ordenada e inversa de cada tamanho.

    Comparações e movimentações não variam entre repetições (a entrada é a
    mesma); o tempo registrado é a mediana das repetições.
    """
    linhas = []
    for n in tamanhos:
        rng = random.Random(seed)
        aleatoria = gerar_registros(n, rng)
        embaralhar(aleatoria, rng)
        ordenada = list(aleatoria)
        merge_sort(ordenada, chave_auditoria)
        inversa = [ordenada[indice] for indice in range(n - 1, -1, -1)]
        entradas = [("aleatoria", aleatoria), ("ordenada", ordenada), ("inversa", inversa)]
        for nome_da_entrada, entrada in entradas:
            for nome_do_algoritmo, algoritmo in ALGORITMOS:
                tempos = []
                for _ in range(repeticoes):
                    metricas = algoritmo(list(entrada), chave_auditoria)
                    tempos.append(metricas.tempo_ms)
                linhas.append({
                    "algoritmo": nome_do_algoritmo,
                    "entrada": nome_da_entrada,
                    "n": n,
                    "comparacoes": metricas.comparacoes,
                    "movimentacoes": metricas.movimentacoes,
                    "tempo_ms_mediana": f"{mediana(tempos):.3f}",
                })
    return linhas


def cenarios_de_busca(seed: int) -> list[tuple[str, Mapa]]:
    """Os dois cenários da comparação: o mapa de Verídia e um mapa maior gerado pela seed."""
    return [
        ("pequeno: Verídia, 9 locais, energia 6", carregar_mapa()),
        (f"grande: gerado, 16 locais, energia 12, seed {seed}", preparar_cenario_grande(seed)),
    ]


def medir_busca(seed: int, repeticoes: int = REPETICOES) -> list[dict]:
    """Mede BFS e as duas DFS nos dois cenários, com a AVL e sem controle de visitados."""
    linhas = []
    for nome_do_cenario, mapa in cenarios_de_busca(seed):
        for indice, (nome_da_busca, _) in enumerate(ALGORITMOS_DE_BUSCA):
            for nome_do_controle, criar_controle in (("AVL", ArvoreAVL), ("nenhum", SemControle)):
                tempos = []
                for _ in range(repeticoes):
                    resultado = resolver(mapa, indice, criar_controle())
                    tempos.append(resultado.tempo_ms)
                linhas.append({
                    "cenario": nome_do_cenario,
                    "algoritmo": nome_da_busca,
                    "controle_de_visitados": nome_do_controle,
                    "estados_possiveis": limite_de_estados(mapa),
                    "estados_expandidos": resultado.estados_expandidos,
                    "repetidos_barrados": resultado.estados_repetidos,
                    "max_fronteira": resultado.max_fronteira,
                    "movimentos_do_caminho": len(resultado.caminho) - 1,
                    "custo": resultado.custo,
                    "tempo_ms_mediana": f"{mediana(tempos):.3f}",
                })
    return linhas


def medir_avl(seed: int, tamanhos: tuple = TAMANHOS) -> list[dict]:
    """Altura final e rotações da AVL: nos visitados de cada busca e em inserções sintéticas."""
    linhas = []
    for nome_do_cenario, mapa in cenarios_de_busca(seed):
        for indice, (nome_da_busca, _) in enumerate(ALGORITMOS_DE_BUSCA):
            visitados = ArvoreAVL()
            resolver(mapa, indice, visitados)
            linhas.append(_linha_da_avl(f"visitados da {nome_da_busca}, cenário {nome_do_cenario}", visitados))
    for n in tamanhos:
        crescentes = list(range(n))
        decrescentes = list(range(n - 1, -1, -1))
        aleatorias = list(range(n))
        embaralhar(aleatorias, random.Random(seed))
        ordens = [("crescente", crescentes), ("decrescente", decrescentes), ("aleatória", aleatorias)]
        for nome_da_ordem, chaves in ordens:
            arvore = ArvoreAVL()
            for chave in chaves:
                arvore.inserir(chave)
            linhas.append(_linha_da_avl(f"{n} inteiros em ordem {nome_da_ordem}", arvore))
    return linhas


def evidencias_avl() -> str:
    """Texto com a árvore antes e depois de cada tipo de rotação e duas buscas de exemplo."""
    partes = ["EVIDÊNCIAS DA AVL", "FB = altura da esquerda - altura da direita; folha tem altura 1.", ""]
    for titulo, chaves in SEQUENCIAS_DE_ROTACAO:
        antes = ArvoreAVL()
        for chave in chaves[:-1]:
            antes.inserir(chave)
        depois = ArvoreAVL()
        for chave in chaves:
            depois.inserir(chave)
        partes.append(f"Caso {titulo}")
        partes.append(f"Inserções: {', '.join(str(chave) for chave in chaves)}")
        partes.append(f"Antes de inserir {chaves[-1]}:")
        partes.append(antes.desenhar())
        partes.append(f"Depois de inserir {chaves[-1]} (a árvore já rebalanceada):")
        partes.append(depois.desenhar())
        partes.append(f"Contadores de rotação: {depois.rotacoes}")
        partes.append("")

    arvore = ArvoreAVL()
    chaves = [50, 30, 70, 20, 40, 60, 80, 10]
    for chave in chaves:
        arvore.inserir(chave)
    partes.append(f"Buscas em uma árvore com as chaves {', '.join(str(chave) for chave in chaves)}:")
    partes.append(arvore.desenhar())
    partes.append(f"buscar(40) -> {arvore.buscar(40)}   (chave existente)")
    partes.append(f"buscar(45) -> {arvore.buscar(45)}   (chave inexistente)")
    partes.append(f"inserir(40) -> {arvore.inserir(40)}   (duplicata recusada)")
    partes.append("")

    mapa = carregar_mapa()
    visitados = ArvoreAVL()
    resultado = resolver(mapa, 0, visitados)
    partes.append("AVL de estados visitados depois da BFS no mapa de Verídia (energia 6):")
    partes.append(f"{len(visitados)} chaves, altura {visitados.altura()}, rotações {visitados.rotacoes}")
    partes.append(f"{resultado.estados_repetidos} estados repetidos foram barrados pela árvore.")
    partes.append(visitados.desenhar())
    return "\n".join(partes) + "\n"


def descrever_ambiente(seed: int, repeticoes: int) -> list[str]:
    """Linhas "chave: valor" com o ambiente da medição, para o cabeçalho de cada CSV."""
    return [
        f"processador: {platform.processor() or 'desconhecido'}",
        f"nucleos logicos: {os.cpu_count()}",
        f"memoria: {_memoria_total()}",
        f"sistema: {platform.platform()}",
        f"python: {platform.python_version()}",
        f"data: {datetime.date.today().isoformat()}",
        f"seed: {seed}",
        f"repeticoes por medida de tempo: {repeticoes} (registrada a mediana)",
        "relogio: time.perf_counter()",
    ]


def gravar_csv(caminho: str, ambiente: list[str], colunas: list[str], linhas: list[dict]) -> None:
    """Grava um CSV com o ambiente em linhas de comentário no topo.

    A codificação "utf-8-sig" põe a marca que o Excel usa para reconhecer acentos.
    """
    with open(caminho, "w", encoding="utf-8-sig", newline="") as arquivo:
        for linha in ambiente:
            arquivo.write(f"# {linha}\n")
        escritor = csv.DictWriter(arquivo, fieldnames=colunas, lineterminator="\n")
        escritor.writeheader()
        for linha in linhas:
            escritor.writerow(linha)


def executar(seed: int, pasta: str, tamanhos: tuple = TAMANHOS, repeticoes: int = REPETICOES,
             avisar: Callable[[str], None] | None = None) -> list[str]:
    """Roda os três experimentos e grava os arquivos na pasta; devolve os caminhos gravados.

    `avisar`, se informado, recebe uma mensagem de andamento antes de cada etapa.
    """
    os.makedirs(pasta, exist_ok=True)
    ambiente = descrever_ambiente(seed, repeticoes)
    caminhos = []

    etapas = [
        ("ordenacao.csv", "ordenação", COLUNAS_ORDENACAO, lambda: medir_ordenacao(seed, tamanhos, repeticoes)),
        ("busca.csv", "busca", COLUNAS_BUSCA, lambda: medir_busca(seed, repeticoes)),
        ("avl.csv", "AVL", COLUNAS_AVL, lambda: medir_avl(seed, tamanhos)),
    ]
    for nome_do_arquivo, descricao, colunas, medir in etapas:
        if avisar is not None:
            avisar(f"medindo {descricao}...")
        caminho = os.path.join(pasta, nome_do_arquivo)
        gravar_csv(caminho, ambiente, colunas, medir())
        caminhos.append(caminho)

    caminho = os.path.join(pasta, "avl_evidencias.txt")
    with open(caminho, "w", encoding="utf-8", newline="\n") as arquivo:
        arquivo.write(evidencias_avl())
    caminhos.append(caminho)
    return caminhos


def main() -> None:
    """Lê a seed da linha de comando (opcional), roda tudo e lista os arquivos gravados."""
    seed = SEED_PADRAO
    if len(sys.argv) > 1:
        try:
            seed = int(sys.argv[1])
        except ValueError:
            sys.exit("A seed precisa ser um número inteiro. Uso: python -m metricas.benchmark [seed]")
    print(f"Benchmark da Urna Lógica, seed {seed}.")
    print("O Bubble Sort com 5.000 registros é a parte demorada; aguarde cerca de um minuto.")
    inicio = time.perf_counter()
    caminhos = executar(seed, PASTA_DE_RESULTADOS, avisar=print)
    print(f"Concluído em {time.perf_counter() - inicio:.1f} s. Arquivos gravados:")
    for caminho in caminhos:
        print(f"  {caminho}")


def _linha_da_avl(origem: str, arvore: ArvoreAVL) -> dict:
    """Monta a linha do CSV da AVL: tamanho, altura, limite teórico e rotações."""
    n = len(arvore)
    return {
        "origem": origem,
        "n": n,
        "altura": arvore.altura(),
        "limite_teorico": f"{1.44 * math.log2(n + 2):.2f}",
        "LL": arvore.rotacoes["LL"],
        "RR": arvore.rotacoes["RR"],
        "LR": arvore.rotacoes["LR"],
        "RL": arvore.rotacoes["RL"],
    }


def _memoria_total() -> str:
    """Memória instalada na máquina, ou "desconhecida" se o sistema não informar."""
    try:
        if sys.platform == "win32":
            quilobytes = ctypes.c_ulonglong(0)
            ctypes.windll.kernel32.GetPhysicallyInstalledSystemMemory(ctypes.byref(quilobytes))
            total_em_bytes = quilobytes.value * 1024
        else:
            total_em_bytes = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES")
    except (AttributeError, OSError, ValueError):
        return "desconhecida"
    if total_em_bytes <= 0:
        return "desconhecida"
    return f"{total_em_bytes / 1024 ** 3:.1f} GB"


def _identidade(valor: float) -> float:
    """Chave de ordenação que usa o próprio valor."""
    return valor


if __name__ == "__main__":
    main()
