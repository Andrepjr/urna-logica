"""Geração de dados fictícios a partir de uma seed.

Toda função recebe um `random.Random` já criado com a seed da partida;
o módulo nunca usa o `random` global.
"""

import random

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
