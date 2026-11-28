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
    intros = {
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
    intros.update(_introducoes_das_fases_2_e_3())
    return intros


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


# ---------- Fases 2 e 3 ----------

FOCO_CUSTODIA = {"arquivo": "jogo/regras_triagem.py", "funcao": "pode_custodiar"}
FOCO_POP = {"arquivo": "estruturas/pilha.py", "funcao": "Pilha.pop"}
FOCO_APLICAR = {"arquivo": "jogo/regras_mapa.py", "funcao": "aplicar"}
FOCO_BLOQUEIO = {"arquivo": "jogo/regras_mapa.py", "funcao": "explicar_bloqueio"}
FOCO_BFS = {"arquivo": "algoritmos/busca.py", "funcao": "bfs"}
FOCO_DFS = {"arquivo": "algoritmos/busca.py", "funcao": "_visitar"}

NOME_DA_JOGADA = {
    "consultar": "Consultar a frente da fila",
    "aceitar": "Aceitar na custódia",
    "reter": "Reter na pilha",
    "recuperar": "Recuperar da pilha",
    "descartar": "Descartar",
}
REGRA_DA_JOGADA = {
    "consultar": "Consultar só olha quem está na frente da fila. Não tira ninguém de lá.",
    "aceitar": ("A fila entrega sempre quem chegou primeiro. A lista de custódia só aceita lacre maior "
                "que o do último que entrou."),
    "reter": ("A pilha guarda evidências que chegaram cedo demais. Lembre que só dá para tirar a que "
              "está no topo."),
    "recuperar": ("A pilha devolve a última evidência guardada. Ela só entra na lista se o lacre for "
                  "maior que o do último."),
    "descartar": "Só evidências DIVERGENTES podem ser descartadas.",
}


def _introducoes_das_fases_2_e_3() -> dict:
    return {
        "fase-2": {
            "resumo": [
                _bloco("O que esta fase pede",
                       "Levar todas as evidências CONFERIDAS para a lista de custódia em ordem crescente "
                       "de lacre, e descartar as DIVERGENTES."),
                _bloco("Fila, pilha e lista",
                       "Fila: quem chegou primeiro sai primeiro, como fila de banco. Pilha: o último que "
                       "entrou é o primeiro a sair, como pilha de pratos. Lista ligada: itens encadeados, "
                       "cada um apontando para o próximo."),
                _bloco("Para que serve a pilha aqui",
                       "E1 chega primeiro, mas tem lacre 3. Você precisa guardá-la em algum lugar até E2 "
                       "e E4 entrarem. Esse lugar é a pilha de retenção."),
            ],
            "tecnico": {"conceito": "Fila, pilha e lista ligada", "chips": ["FIFO", "LIFO", "validadores"],
                        "custo": "Cada jogada é O(1): só mexe nas pontas das estruturas",
                        "valores": [], "foco": {"arquivo": "estruturas/fila.py", "funcao": "Fila.dequeue"}},
        },
        "fase-3": {
            "resumo": [
                _bloco("O que esta fase pede",
                       "Sair da Central (A) e chegar à Validação (F). Cada movimento gasta 1 de energia. "
                       "Passagens tracejadas só abrem com a pista certa."),
                _bloco("A ideia por trás: grafo",
                       "Um grafo é um mapa feito de pontos e ligações. Cada local é um ponto e cada "
                       "corredor é uma ligação. O jogo guarda, para cada local, a lista dos vizinhos."),
                _bloco("Cuidado com o atalho",
                       "O caminho mais curto no desenho (A, C, E, F) passa por duas portas trancadas. "
                       "Você precisa buscar as pistas antes."),
            ],
            "tecnico": {"conceito": "Grafo por lista de adjacência",
                        "chips": ["estado", "portas e pistas", "BFS e DFS"],
                        "custo": "Uma jogada custa O(grau do vértice)",
                        "valores": [], "foco": {"arquivo": "jogo/regras_mapa.py", "funcao": "acoes_validas"}},
        },
    }


def _lista(codigos: list[str], separador: str = ", ") -> str:
    return separador.join(codigos) if codigos else "vazia"


def da_triagem(tipo: str, executou: bool, mensagem: str, estado: dict) -> tuple[list[dict], dict]:
    """Resumo e painel técnico de uma jogada da Fase 2."""
    if executou:
        resumo = [_bloco("Resumo da jogada", mensagem)]
    else:
        resumo = [_bloco("Jogada recusada",
                         f"{mensagem} Nada mudou de lugar: o jogo confere a regra antes de mexer "
                         "em qualquer coisa.")]
    resumo.append(_bloco("A regra por trás", REGRA_DA_JOGADA[tipo]))
    if estado["sem_saida"]:
        resumo.append(_bloco("Beco sem saída",
                             "Não sobrou jogada útil. Isso acontece quando uma evidência de lacre alto "
                             "entra na lista cedo demais. Use Desfazer ou reinicie a fase."))
    elif not estado["venceu"]:
        resumo.append(_bloco("Dica",
                             "A lista precisa terminar com os lacres em ordem crescente. Quem está na "
                             "frente da fila com lacre alto precisa esperar na pilha."))
    tecnico = {
        "conceito": NOME_DA_JOGADA[tipo],
        "chips": ["Fila (FIFO)", "Pilha (LIFO)", "Lista ligada"],
        "custo": "O(1): a jogada só mexe na frente da fila, no topo da pilha e no fim da lista.",
        "valores": [
            ["Resultado do validador", "True" if executou else "False"],
            ["Fila", _lista(estado["fila"])],
            ["Pilha (topo primeiro)", _lista(estado["pilha"])],
            ["Lista", _lista(estado["lista"], " → ")],
        ],
        "foco": FOCO_CUSTODIA,
    }
    return resumo, tecnico


def do_desfazer_da_triagem(desfez: bool, restantes: int, estado: dict) -> tuple[list[dict], dict]:
    """Resumo e painel técnico do desfazer da Fase 2."""
    if not desfez:
        resumo = [_bloco("Nada para desfazer", "O histórico de ações está vazio.")]
        return resumo, {"conceito": "Desfazer com pilha", "chips": ["Pilha (LIFO)"], "custo": None,
                        "valores": [], "foco": FOCO_POP}
    resumo = [
        _bloco("Resumo da jogada",
               "O jogo tirou a última ação do histórico, voltou as estruturas ao início e refez as "
               f"{restantes} ações que sobraram."),
        _bloco("Por que uma pilha",
               "Desfazer sempre cancela a ação mais recente. A pilha entrega justamente o último item "
               "que entrou, então ela é o histórico natural."),
    ]
    tecnico = {
        "conceito": "Desfazer por reexecução do histórico",
        "chips": ["Pilha (LIFO)", "replay"],
        "custo": ("O(n): refaz as n ações restantes. Evita devolver item à frente da fila, "
                  "o que quebraria o FIFO."),
        "valores": [["Histórico agora (mais recente primeiro)", _lista(estado["historico"])]],
        "foco": FOCO_POP,
    }
    return resumo, tecnico


def do_movimento(moveu: bool, destino: str, antes, depois, estado: dict, mapa) -> tuple[list[dict], dict]:
    """Resumo e painel técnico de um movimento (aceito ou recusado) da Fase 3."""
    grafo = mapa.grafo
    validos = ", ".join(estado["validos"]) or "nenhum"
    if not moveu:
        resumo = [
            _bloco("Movimento recusado", f"Você continua em {antes.posicao} e não gastou energia."),
            _bloco("A regra por trás",
                   "Antes de mover, o jogo confere três coisas: se existe a passagem, se a energia cobre "
                   "o custo e, se a passagem tem porta, se você já tem a pista dela. Se alguma falha, "
                   "nada muda."),
        ]
        tecnico = {
            "conceito": "Validação de movimento no grafo",
            "chips": ["lista de adjacência", "portas"],
            "custo": "O(grau do vértice)",
            "valores": [["Estado (não mudou)", str(antes.chave())], ["Movimentos válidos", validos]],
            "foco": FOCO_BLOQUEIO,
        }
        return resumo, tecnico

    pista_nova = None
    for pista in depois.chave()[1]:
        if pista not in antes.pistas:
            pista_nova = pista
    texto = (f"Você saiu de {antes.posicao} ({grafo.nome(antes.posicao)}) e entrou em {destino} "
             f"({grafo.nome(destino)}). Isso gastou {antes.energia - depois.energia} de energia; "
             f"sobram {depois.energia}.")
    if pista_nova is not None:
        texto += f" Em {destino} estava a pista {pista_nova}, e agora ela é sua."
    resumo = [_bloco("Resumo da jogada", texto)]
    if pista_nova is not None:
        resumo.append(_bloco("O que a pista muda",
                             f"As passagens que exigem a pista {pista_nova} deixaram de estar trancadas."))
    if estado["chegou"]:
        resumo.append(_bloco("Fim da fase",
                             f"Seu caminho teve {len(estado['estado']['caminho']) - 1} movimentos. Use o "
                             "solver para descobrir se existia um caminho mais curto."))
    elif estado["sem_saida"]:
        resumo.append(_bloco("Sem saída", "Você não pode mais se mover. Use Desfazer ou reinicie a fase."))
    else:
        resumo.append(_bloco("E agora?", f"De {destino} você pode ir para {validos}."))
    tecnico = {
        "conceito": "Grafo por lista de adjacência",
        "chips": ["Estado", "Pilha · desfazer", "AVL · estados já vistos"],
        "custo": "O(grau do vértice) para conferir a passagem, mais O(log n) para consultar a AVL.",
        "valores": [["Estado antes", str(antes.chave())], ["Estado depois", str(depois.chave())]],
        "foco": FOCO_APLICAR,
    }
    return resumo, tecnico


def do_desfazer_do_mapa(desfez: bool, estado) -> tuple[list[dict], dict]:
    """Resumo e painel técnico do desfazer da Fase 3."""
    if not desfez:
        resumo = [_bloco("Nada para desfazer", "Você ainda está no ponto de partida.")]
        return resumo, {"conceito": "Desfazer com pilha de estados", "chips": ["Pilha (LIFO)"],
                        "custo": None, "valores": [], "foco": FOCO_POP}
    resumo = [
        _bloco("Resumo da jogada",
               "O jogo tirou do topo da pilha o estado anterior e voltou para ele: local, pistas e "
               "energia de antes."),
        _bloco("Por que é simples",
               "Cada jogada cria um estado novo em vez de alterar o antigo. Desfazer é só recuperar "
               "o estado guardado."),
    ]
    tecnico = {"conceito": "Desfazer com pilha de estados", "chips": ["Pilha (LIFO)", "estado imutável"],
               "custo": "O(1)", "valores": [["Estado restaurado", str(estado.chave())]], "foco": FOCO_POP}
    return resumo, tecnico


def do_solver(algoritmo: str, solver: dict) -> tuple[list[dict], dict]:
    """Resumo e painel técnico de uma execução do solver (algoritmo é "bfs" ou "dfs")."""
    largura = algoritmo == "bfs"
    if largura:
        resumo = [_bloco("O que o computador fez",
                         "A busca em largura (BFS) explora em ondas: primeiro todos os estados a 1 "
                         "movimento, depois a 2, e assim por diante. Por isso, o primeiro caminho que ela "
                         "encontra é o de menos movimentos.")]
    else:
        resumo = [_bloco("O que o computador fez",
                         "A busca em profundidade (DFS) escolhe um caminho e vai até o fim dele. Só volta "
                         "atrás quando não dá mais para avançar. Ela acha um caminho, mas não "
                         "necessariamente o mais curto.")]
    caminho = solver["caminho"]
    if caminho is not None:
        resumo.append(_bloco("Resultado",
                             f"Caminho {' → '.join(caminho)}, com {len(caminho) - 1} movimentos. Para "
                             f"chegar a ele, o solver examinou {solver['expandidos']} estados e descartou "
                             f"{solver['repetidos']} por já ter visto."))
    else:
        resumo.append(_bloco("Resultado",
                             f"Não existe caminho com {solver['energia']} de energia. O solver examinou os "
                             f"{solver['expandidos']} estados alcançáveis e nenhum era o destino."))
    if not largura and caminho is not None and len(caminho) - 1 > 4:
        resumo.append(_bloco("Repare no vai e volta",
                             "A DFS ficou indo e voltando entre A e B. Para ela, \"A com 6 de energia\" e "
                             "\"A com 4\" são estados diferentes, então não conta como repetição."))
    resumo.append(_bloco("Mesmas regras",
                         "O solver usa exatamente as mesmas funções de regra que você usa ao jogar. "
                         "Ele não tem atalho nem resposta pronta."))
    rotacoes = solver["rotacoes"]
    tecnico = {
        "conceito": "Busca em largura (BFS) com fila" if largura else "Busca em profundidade (DFS) recursiva",
        "chips": ["Fila (FIFO)" if largura else "recursão", "AVL · visitados", "árvore de busca"],
        "custo": "O(estados + transições). Cada consulta à AVL custa O(log n).",
        "valores": [
            ["Estados expandidos", solver["expandidos"]],
            ["Repetidos barrados pela AVL", solver["repetidos"]],
            ["Maior tamanho da fila" if largura else "Maior profundidade da recursão", solver["max_fronteira"]],
            ["Altura final da AVL", solver["altura_avl"]],
            ["Rotações", f"LL {rotacoes['LL']} · RR {rotacoes['RR']} · LR {rotacoes['LR']} · RL {rotacoes['RL']}"],
        ],
        "foco": FOCO_BFS if largura else FOCO_DFS,
    }
    return resumo, tecnico
