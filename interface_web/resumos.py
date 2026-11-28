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


def instrucoes() -> list[dict]:
    """Textos da tela de Instruções da versão web, um bloco por assunto."""
    return [
        _bloco("Sua missão",
               "Você é Analista de Integridade de Dados da Comissão Independente de Verificação de "
               "Verídia, uma cidade fictícia. Uma falha de sincronização embaralhou registros e espalhou "
               "evidências. Recupere os cinco selos de auditoria, um por fase. Nada aqui se refere a "
               "eleições reais."),
        _bloco("Como jogar",
               "Escolha uma fase na barra do alto e clique nos botões da tela. Cada fase pode ser "
               "reiniciada sem perder os selos das outras. A seed da partida aparece no alto, ao lado "
               "dos selos: a mesma seed repete os mesmos dados."),
        _bloco("A barra de execução",
               "Depois de cada jogada, a barra de baixo repete o que o programa fez, passo a passo. A "
               "coluna do meio explica em linguagem simples e a da direita acende a linha do código. "
               "Use Pausar, Anterior, Próximo e Ir para o fim."),
        _bloco("Fase 1 - O Arquivo Embaralhado",
               "Um lote de 12 registros chega fora de ordem. Escolha um critério de ordenação e um "
               "algoritmo (Bubble, Merge ou Quick Sort). O lote é aceito quando fica ordenado por zona, "
               "depois seção, depois horário, sem perder nem duplicar registro. Se for recusado, o jogo "
               "mostra o primeiro ponto fora de ordem."),
        _bloco("Fase 2 - A Central de Triagem",
               "Seis evidências esperam em uma fila. Leve todas as CONFERIDAS para a lista de custódia "
               "em ordem crescente de lacre. Você pode consultar a frente da fila, aceitar, reter em uma "
               "pilha de 2 lugares, recuperar o topo da pilha e descartar as DIVERGENTES. Toda ação "
               "válida pode ser desfeita. Uma jogada recusada não altera nada e o jogo diz o motivo."),
        _bloco("Fase 3 - O Mapa das Seções",
               "Saia da Central de Auditoria e chegue ao Centro de Validação clicando nos locais "
               "vizinhos. Cada movimento gasta 1 de energia. Passagens tracejadas têm porta e só abrem "
               "depois que você coleta a pista certa, entrando no local que a guarda. Dá para desfazer "
               "movimentos e reiniciar a fase."),
        _bloco("Resolver",
               "Na Fase 3, o Solver procura o caminho sozinho, com BFS ou DFS, usando as mesmas regras "
               "do modo manual. Ele mostra o caminho, o custo, os estados explorados, o tempo e a "
               "árvore de busca."),
        _bloco("Fase 4 - O Cofre dos Estados",
               "O jogo mostra pares de situações do mapa e pergunta se são o mesmo estado. Um estado é "
               "posição, pistas, portas e energia; o caminho que levou até ele não conta. Acerte os "
               "três pares. O laboratório da AVL, na mesma tela, não vale selo."),
        _bloco("Fase 5 - A Auditoria Final",
               "O relatório de encerramento confere, pelas regras, o que você fez nas Fases 1, 2 e 3: o "
               "lote ordenado, a custódia completa e o caminho até o Centro de Validação. Ele também "
               "compara BFS e DFS em cenários com energia diferente."),
        _bloco("Resultados e Cofre de Verificação",
               "A tela de Resultados mostra os selos, os reinícios de cada fase e o histórico de ações "
               "da partida. O Cofre de Verificação abre quando os cinco selos estiverem reunidos."),
        _bloco("Sair",
               "Sair encerra a partida e desliga o servidor do jogo. Os selos e o histórico não são "
               "guardados: para jogar de novo, rode python main.py --web outra vez."),
    ]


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
    intros.update(_introducoes_das_fases_4_e_5())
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
            ["Tempo, medido sem a gravação dos passos", f"{solver['tempo_ms']:.3f} ms"],
            ["Rotações", f"LL {rotacoes['LL']} · RR {rotacoes['RR']} · LR {rotacoes['LR']} · RL {rotacoes['RL']}"],
        ],
        "foco": FOCO_BFS if largura else FOCO_DFS,
    }
    return resumo, tecnico


# ---------- Fases 4 e 5 ----------

FOCO_CHAVE = {"arquivo": "modelo/estado.py", "funcao": "Estado.chave"}
FOCO_AVL = {"arquivo": "estruturas/avl.py", "funcao": "ArvoreAVL._rebalancear"}
FOCO_RELATORIO = {"arquivo": "jogo/fase5.py", "funcao": "comparar_buscas"}

NOME_DA_ROTACAO = {
    "LL": "rotação simples à direita (caso LL)",
    "RR": "rotação simples à esquerda (caso RR)",
    "LR": "rotação dupla (caso LR)",
    "RL": "rotação dupla (caso RL)",
}


def _introducoes_das_fases_4_e_5() -> dict:
    return {
        "fase-4": {
            "resumo": [
                _bloco("O que esta fase pede", "Dizer se duas situações do mapa são o mesmo estado ou não."),
                _bloco("O que é um estado",
                       "É a foto completa da situação: onde você está, quais pistas tem, quais portas abriu "
                       "e quanta energia sobra. O caminho que você fez para chegar ali não entra na foto."),
                _bloco("Para que serve a AVL",
                       "O solver anota cada foto que já viu para não investigar a mesma duas vezes. A AVL é "
                       "o caderno onde ele anota: uma árvore que se mantém equilibrada, então achar uma "
                       "anotação é sempre rápido."),
            ],
            "tecnico": {"conceito": "Árvore AVL e chave de estado", "chips": ["busca", "inserção", "rotações"],
                        "custo": "Buscar e inserir custam O(log n)", "valores": [],
                        "foco": {"arquivo": "estruturas/avl.py", "funcao": "ArvoreAVL.inserir"}},
        },
        "fase-5": {
            "resumo": [
                _bloco("O que esta fase pede",
                       "Juntar tudo: conferir se cada etapa foi cumprida pelas regras e comparar as duas "
                       "estratégias de busca."),
                _bloco("BFS e DFS em uma frase",
                       "BFS explora em ondas: primeiro tudo a 1 passo, depois tudo a 2 passos. Por isso acha "
                       "o caminho com menos movimentos. DFS vai fundo por um caminho até não dar mais, e só "
                       "então volta."),
                _bloco("O que olhar na tabela",
                       "Compare o custo do caminho e quantos estados cada busca precisou explorar."),
            ],
            "tecnico": {"conceito": "Integração e comparação de buscas",
                        "chips": ["BFS", "DFS", "Merge Sort no relatório"],
                        "custo": "O espaço de busca cresce com vértices × 2^pistas × energia",
                        "valores": [], "foco": FOCO_RELATORIO},
        },
    }


def do_par(veredito, par: dict | None, acertos: int, total: int) -> tuple[list[dict], dict]:
    """Resumo e painel técnico da resposta a um par da Fase 4 (veredito None = não havia par)."""
    if veredito is None:
        resumo = [_bloco("Fase encerrada", f"Você acertou {acertos} de {total} pares. Use Reiniciar fase.")]
        return resumo, {"conceito": "Chave canônica de estado", "chips": ["AVL"], "custo": None,
                        "valores": [], "foco": FOCO_CHAVE}
    resumo = [
        _bloco("Resposta certa" if veredito.acertou else "Resposta errada",
               "Comparando as duas situações: " + veredito.explicacao + "."),
        _bloco("O que a AVL fez",
               "O jogo inseriu as duas chaves no cofre. A primeira "
               + ("entrou" if veredito.primeira_inserida else "já estava lá") + ". A segunda "
               + ("entrou como chave nova." if veredito.segunda_inserida
                  else "foi recusada: a chave é idêntica à da primeira, então é o mesmo estado.")),
        _bloco("Para o solver",
               "É assim que ele evita trabalho repetido: antes de explorar um estado, tenta inseri-lo na "
               "AVL. Se a inserção é recusada, ele pula."),
    ]
    tecnico = {
        "conceito": "Chave canônica de estado",
        "chips": ["AVL", "inserção", "duplicata"],
        "custo": "O(log n) por inserção",
        "valores": [
            ["Chave da primeira", par["a"]["chave"]],
            ["Chave da segunda", par["b"]["chave"]],
            ["inserir() devolveu", f"{veredito.primeira_inserida} e {veredito.segunda_inserida}"],
        ],
        "foco": FOCO_CHAVE,
    }
    return resumo, tecnico


def do_laboratorio(ultima_rotacao: str | None, arvore) -> tuple[list[dict], dict]:
    """Resumo e painel técnico de uma inserção no laboratório da AVL."""
    if ultima_rotacao is not None:
        resumo = [_bloco("Houve rotação",
                         "Depois de inserir, um nó ficou com um lado dois níveis mais alto que o outro. "
                         f"A árvore fez uma {NOME_DA_ROTACAO[ultima_rotacao]} para voltar ao equilíbrio.")]
    else:
        resumo = [_bloco("Resumo da jogada",
                         "A árvore desceu comparando: menor vai para a esquerda, maior para a direita. "
                         "Nenhum nó ficou desequilibrado, então não houve rotação.")]
    resumo.append(_bloco("Como ler o desenho",
                         "Em cada nó, h é a altura e FB é o fator de balanceamento (altura da esquerda "
                         "menos a da direita). A AVL só aceita FB igual a -1, 0 ou 1."))
    resumo.append(_bloco("Experimente",
                         "Esvazie e insira 10, 20, 30 nessa ordem. Sem rotação, a árvore viraria uma fila "
                         "torta. Com rotação, o 20 sobe para a raiz."))
    rotacoes = arvore.rotacoes
    tecnico = {
        "conceito": "Inserção na AVL com rebalanceamento",
        "chips": ["altura", "fator de balanceamento", "rotações"],
        "custo": ("O(log n): desce um caminho da raiz até uma folha e faz no máximo uma rotação "
                  "(simples ou dupla)."),
        "valores": [
            ["Altura da árvore", arvore.altura()],
            ["Nós", len(arvore)],
            ["Rotações", f"LL {rotacoes['LL']} · RR {rotacoes['RR']} · LR {rotacoes['LR']} · RL {rotacoes['RL']}"],
        ],
        "foco": FOCO_AVL,
    }
    return resumo, tecnico


def do_relatorio(relatorio: dict, limite: int) -> tuple[list[dict], dict]:
    """Resumo e painel técnico do relatório de encerramento da Fase 5."""
    pendentes = [v["descricao"] for v in relatorio["verificacoes"] if not v["passou"]]
    if relatorio["consistente"]:
        resumo = [_bloco("Trilha consistente",
                         "As cinco verificações passaram. Cada uma foi conferida por uma função de regra, "
                         "não por um texto fixo.")]
    else:
        resumo = [_bloco("Trilha incompleta",
                         "Falta cumprir: " + "; ".join(pendentes) + ". Volte às fases 1 a 3 e emita o "
                         "relatório de novo.")]

    def linha(algoritmo: str, cenario: str) -> dict | None:
        for item in relatorio["linhas"]:
            if item["algoritmo"] == algoritmo and item["cenario"] == cenario:
                return item
        return None

    largura, profundidade = linha("BFS", "energia 6"), linha("DFS recursiva", "energia 6")
    if largura is not None and profundidade is not None and largura["caminho"] and profundidade["caminho"]:
        resumo.append(_bloco(
            "BFS contra DFS",
            f"Com 6 de energia, a BFS achou um caminho de custo {largura['custo']} explorando "
            f"{largura['expandidos']} estados. A DFS achou um de custo {profundidade['custo']} explorando "
            f"{profundidade['expandidos']}. A DFS trabalhou menos, mas entregou um caminho pior."))
    resumo.append(_bloco(
        "Por que a energia importa",
        "Mais energia significa mais estados possíveis: o mesmo local com 8, 7, 6... de energia conta como "
        "situações diferentes. O espaço de busca cresce, e a DFS tem mais por onde se perder."))
    tecnico = {
        "conceito": "Relatório de consistência e comparação",
        "chips": ["BFS", "DFS", "Merge Sort ordena a tabela"],
        "custo": f"Limite do espaço de busca neste mapa: {limite} estados (vértices × 2^pistas × (energia + 1)).",
        "valores": [["Tabela ordenada por", "estados expandidos (Merge Sort)"],
                    ["Verificações que passaram", f"{5 - len(pendentes)} de 5"]],
        "foco": FOCO_RELATORIO,
    }
    return resumo, tecnico
