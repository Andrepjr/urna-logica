"""Textos de resumo de cada jogada e dos painéis de entrada de cada tela.

Cada função devolve os dois blocos que a página mostra ao lado do jogo:
- `resumo`: lista de {"titulo", "texto"} em linguagem simples;
- `tecnico`: conceito, chips, custo e valores para a coluna do código.
"""

from jogo.fase1 import ResultadoOrdenacao

FONTE_BUBBLE = {"arquivo": "algoritmos/ordenacao.py", "funcao": "bubble_sort"}
FOCO_DO_ALGORITMO = {
    "bubble": FONTE_BUBBLE,
    "merge": {"arquivo": "algoritmos/ordenacao.py", "funcao": "merge_sort"},
    "quick": {"arquivo": "algoritmos/ordenacao.py", "funcao": "quick_sort"},
}

COMO_ORDENOU = {
    "bubble": ("O Bubble Sort percorreu a lista comparando cada registro com o vizinho de baixo e trocando "
               "os dois quando estavam invertidos. Repetiu isso até uma passada inteira sem troca."),
    "merge": ("O Merge Sort dividiu a lista ao meio várias vezes, até sobrar pedaços de um registro, "
              "e depois foi juntando os pedaços já em ordem."),
    "quick": ("O Quick Sort escolheu um registro de referência (o pivô), jogou os menores para um lado e "
              "os maiores para o outro, e repetiu o processo em cada lado."),
}
CUSTO_DO_ALGORITMO = {
    "bubble": "O(n²): compara quase todos os pares. Com 12 registros, até 66 comparações.",
    "merge": "O(n log n): cada nível de divisão custa n, e há log n níveis.",
    "quick": "O(n log n) em média; O(n²) no pior caso, se o pivô for sempre ruim.",
}
CHAVE_USADA = {
    "horario": "(timestamp,)",
    "zona": "(zona,)",
    "zonasecao": "(zona, secao)",
    "completo": "(zona, secao, timestamp, id_registro)",
}


def _bloco(titulo: str, texto: str) -> dict:
    return {"titulo": titulo, "texto": texto}


def introducoes() -> dict:
    """Painéis mostrados ao abrir cada tela, antes de qualquer jogada."""
    return {
        "inicio": {
            "resumo": [
                _bloco("Como usar esta tela",
                       "À esquerda fica o jogo. Depois de cada jogada, estas duas colunas mostram o que "
                       "aconteceu, passo a passo."),
                _bloco("Duas formas de ler",
                       "Esta coluna conta cada passo em linguagem comum. A coluna ao lado mostra o código "
                       "e acende a linha que está sendo executada naquele passo."),
                _bloco("Controle o ritmo",
                       "Use Pausar, Anterior e Próximo para ir no seu tempo, ou Ir para o fim para pular "
                       "a animação."),
            ],
            "tecnico": {"conceito": "Visão geral", "chips": ["5 fases", "modo manual", "solver"],
                        "custo": None, "valores": [], "foco": FONTE_BUBBLE},
        },
        "fase-1": {
            "resumo": [
                _bloco("O que esta fase pede",
                       "Deixar os 12 registros em ordem de zona, depois seção, depois horário. Você escolhe "
                       "por quais colunas ordenar e qual algoritmo usar."),
                _bloco("A ideia por trás: ordenação",
                       "Ordenar é comparar dois itens por vez e ir trocando de lugar até ninguém estar fora "
                       "de ordem. Os três algoritmos chegam ao mesmo resultado; o que muda é quantas "
                       "comparações cada um gasta."),
                _bloco("Como ler a tabela",
                       "A barra à direita de cada linha mostra a posição em que o registro deve terminar. "
                       "Quando as barras formam uma escada, o lote está em ordem."),
            ],
            "tecnico": {"conceito": "Ordenação por chave composta",
                        "chips": ["vetor de registros", "Bubble", "Merge", "Quick"],
                        "custo": "Bubble O(n²) · Merge O(n log n) · Quick O(n log n) em média",
                        "valores": [], "foco": FONTE_BUBBLE},
        },
    }


def da_ordenacao(resultado: ResultadoOrdenacao, criterio: str, algoritmo: str) -> tuple[list[dict], dict]:
    """Resumo e painel técnico de uma ordenação da Fase 1."""
    metricas = resultado.metricas
    ordenado = resultado.ordenado
    resumo = [_bloco(
        "Resumo da jogada",
        f"{COMO_ORDENOU[algoritmo]} Foram {metricas.comparacoes} comparações e "
        f"{metricas.movimentacoes} movimentações.",
    )]
    if resultado.aprovado:
        resumo.append(_bloco(
            "Por que foi aceito",
            "Você ordenou pelas três colunas da regra. O jogo percorreu a lista conferindo cada par de "
            f"vizinhos e não achou nenhum fora de ordem. Também conferiu que os {len(ordenado)} registros "
            "continuam lá.",
        ))
    elif resultado.posicao_inversao is not None:
        posicao = resultado.posicao_inversao
        antes, depois = ordenado[posicao], ordenado[posicao + 1]
        resumo.append(_bloco(
            "Por que foi recusado",
            f"Você ordenou \"{resultado.criterio.lower()}\", mas a regra pede zona, depois seção, depois "
            f"horário. Na posição {posicao + 1}, {antes.id_registro} (zona {antes.zona:02d}, seção "
            f"{antes.secao:03d}, {antes.timestamp}) ficou antes de {depois.id_registro} (zona "
            f"{depois.zona:02d}, seção {depois.secao:03d}, {depois.timestamp}).",
        ))
    else:
        resumo.append(_bloco("Por que foi recusado", "Algum registro foi perdido ou duplicado na ordenação."))
    resumo.append(_bloco(
        "Para comparar",
        "Rode os três algoritmos com o mesmo critério e veja a tabela de execuções: a lista final é a "
        "mesma, o esforço não.",
    ))
    tecnico = {
        "conceito": f"{resultado.algoritmo} com chave composta",
        "chips": [f"vetor de {len(ordenado)} registros", resultado.criterio],
        "custo": CUSTO_DO_ALGORITMO[algoritmo],
        "valores": [
            ["Chave usada", CHAVE_USADA[criterio]],
            ["Comparações", metricas.comparacoes],
            ["Movimentações", metricas.movimentacoes],
        ],
        "foco": FOCO_DO_ALGORITMO[algoritmo],
    }
    return resumo, tecnico
