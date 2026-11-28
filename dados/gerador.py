"""Geração de dados fictícios a partir de uma seed.

Toda função recebe um `random.Random` já criado com a seed da partida;
o módulo nunca usa o `random` global.
"""

import random

from modelo.grafo import Grafo, Mapa
from modelo.registro import STATUS_VALIDOS, Registro

TOTAL_ZONAS = 5
TOTAL_SECOES = 20
OPCOES = (101, 202, 303, 404)       # códigos fictícios, sem relação com eleições reais
PRIMEIRO_SEGUNDO = 17 * 3600        # 17:00:00
ULTIMO_SEGUNDO = 19 * 3600 - 1      # 18:59:59
MAIOR_NUMERO_DE_ID = 9999           # ids vão de VR-0001 a VR-9999


def gerar_registros(quantidade: int, rng: random.Random) -> list[Registro]:
    """Gera `quantidade` registros fictícios com ids únicos. O(n).

    A partir de 4 registros, o lote sempre contém:
    - um par com mesma zona e mesma seção e horários diferentes (posições 0 e 1);
    - um par com mesmo horário e zonas diferentes (posições 2 e 3).
    Esses pares fazem os critérios incompletos da Fase 1 terem empates.
    """
    if quantidade < 0 or quantidade > MAIOR_NUMERO_DE_ID:
        raise ValueError(f"quantidade deve ficar entre 0 e {MAIOR_NUMERO_DE_ID}")

    # Sorteio sem reposição: garante ids únicos.
    numeros = rng.sample(range(1, MAIOR_NUMERO_DE_ID + 1), quantidade)
    zonas = [rng.randint(1, TOTAL_ZONAS) for _ in range(quantidade)]
    secoes = [rng.randint(1, TOTAL_SECOES) for _ in range(quantidade)]
    segundos = [rng.randint(PRIMEIRO_SEGUNDO, ULTIMO_SEGUNDO) for _ in range(quantidade)]

    if quantidade >= 4:
        # Par com mesma zona e seção, horários diferentes.
        zonas[1] = zonas[0]
        secoes[1] = secoes[0]
        if segundos[1] == segundos[0]:
            segundos[1] = segundos[0] + 1
        # Par com mesmo horário e zonas diferentes.
        segundos[3] = segundos[2]
        if zonas[3] == zonas[2]:
            zonas[3] = zonas[2] % TOTAL_ZONAS + 1

    registros = []
    for i in range(quantidade):
        registros.append(Registro(
            id_registro=f"VR-{numeros[i]:04d}",
            zona=zonas[i],
            secao=secoes[i],
            opcao=rng.choice(OPCOES),
            timestamp=_formatar_horario(segundos[i]),
            status=rng.choice(STATUS_VALIDOS),
        ))
    return registros


def embaralhar(vetor: list, rng: random.Random) -> None:
    """Embaralha o vetor no lugar com Fisher-Yates. O(n).

    Percorre do fim para o início; a cada passo sorteia uma posição entre
    0 e i (inclusive) e troca com a posição i. Cada permutação sai com a
    mesma probabilidade.
    """
    for i in range(len(vetor) - 1, 0, -1):
        j = rng.randint(0, i)
        vetor[i], vetor[j] = vetor[j], vetor[i]


def _formatar_horario(segundos: int) -> str:
    """Converte segundos desde a meia-noite em "HH:MM:SS"."""
    horas = segundos // 3600
    minutos = (segundos % 3600) // 60
    resto = segundos % 60
    return f"{horas:02d}:{minutos:02d}:{resto:02d}"


def gerar_mapa(rng: random.Random, total_vertices: int = 16, total_pistas: int = 3,
               energia: int = 12) -> Mapa:
    """Gera um mapa fictício com portas e pistas a partir do gerador com seed. O(V + E).

    O mapa pode sair sem solução (uma pista pode ficar atrás da própria
    porta, ou a energia pode não bastar). Quem chama deve conferir com o
    solver; `jogo.fase5.preparar_cenario_grande` faz isso.
    """
    if total_vertices > 26 or total_vertices < total_pistas + 2:
        raise ValueError("o mapa precisa de pistas + 2 a 26 vértices")
    vertices = [chr(ord("A") + indice) for indice in range(total_vertices)]
    inicio = vertices[0]
    fim = vertices[-1]

    # 1. Ligações. Cada vértice novo se liga a um anterior sorteado: isso forma
    #    uma árvore e garante que todo local se conecta ao início. Depois
    #    entram ligações extras, que criam ciclos e caminhos alternativos.
    ligacoes = []
    for indice in range(1, total_vertices):
        ligacoes.append((vertices[rng.randrange(indice)], vertices[indice]))
    for _ in range(total_vertices // 2):
        origem, chegada = rng.sample(vertices, 2)
        if (origem, chegada) not in ligacoes and (chegada, origem) not in ligacoes:
            ligacoes.append((origem, chegada))

    # 2. Pistas: ficam em locais sorteados que não são o início nem o fim.
    pistas = [f"P{numero}" for numero in range(1, total_pistas + 1)]
    locais_com_pista = rng.sample(vertices[1:-1], total_pistas)

    # 3. Portas. Toda ligação que chega ao fim exige a primeira pista;
    #    cada uma das outras pistas fecha duas ligações sorteadas.
    portas: list[str | None] = [None] * len(ligacoes)
    livres = []
    for indice, (origem, chegada) in enumerate(ligacoes):
        if fim in (origem, chegada):
            portas[indice] = pistas[0]
        else:
            livres.append(indice)
    for pista in pistas[1:]:
        for _ in range(2):
            if livres:
                portas[livres.pop(rng.randrange(len(livres)))] = pista

    # 4. Montagem do grafo.
    grafo = Grafo()
    for vertice in vertices:
        pista = None
        if vertice in locais_com_pista:
            pista = pistas[locais_com_pista.index(vertice)]
        grafo.adicionar_vertice(vertice, f"Unidade {vertice}", pista)
    for indice, (origem, chegada) in enumerate(ligacoes):
        grafo.adicionar_aresta(origem, chegada, 1, portas[indice])
    return Mapa(
        nome=f"Mapa gerado de {total_vertices} locais",
        grafo=grafo,
        inicio=inicio,
        destino=fim,
        energia_inicial=energia,
    )
