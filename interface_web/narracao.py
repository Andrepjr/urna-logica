"""Regras de narração: transformam uma linha do código real em uma frase simples.

Cada regra diz: "quando a função X estiver na linha que contém o trecho Y,
grave um passo com este texto e estes dados visuais". O gravador
(`gravador.py`) consulta estas regras a cada linha executada.

As regras casam por **trecho de texto**, não por número de linha: se alguém
mudar a numeração do arquivo, a narração continua valendo. O teste
`tests/test_narracao.py` confere que todo trecho ainda existe no código.

As funções `texto` e `vis` recebem `v`, o dicionário de variáveis locais da
função em execução. Elas só leem; nunca alteram nada.
"""

from dataclasses import dataclass
from typing import Callable

ANTES = "antes"      # o passo mostra o estado antes de a linha rodar
DEPOIS = "depois"    # o passo mostra o estado depois que a linha rodou


@dataclass(frozen=True)
class Regra:
    """Liga uma linha de uma função a uma frase e a dados visuais."""

    arquivo: str                         # caminho relativo, ex.: "algoritmos/ordenacao.py"
    funcao: str                          # nome qualificado, ex.: "bubble_sort" ou "Pilha.push"
    trecho: str                          # pedaço de texto que identifica a linha
    texto: Callable[[dict], str | None]  # frase do passo; None = não gravar este passo
    vis: Callable[[dict], dict]          # dados para o desenho (cmp, swap, snap...)
    quando: str = ANTES


def procurar(funcao: str, linha: str) -> Regra | None:
    """Devolve a primeira regra da função cujo trecho aparece na linha, ou None."""
    for regra in _POR_FUNCAO.get(funcao, ()):
        if regra.trecho in linha:
            return regra
    return None


def tem_regras(funcao: str) -> bool:
    """Diz se existe alguma regra para a função (se não, o gravador nem a acompanha)."""
    return funcao in _POR_FUNCAO


# ---------- apoio para as regras da ordenação ----------

def _ids(vetor: list) -> list[str]:
    """Os ids dos registros na ordem atual: é o "retrato" do vetor para a tela."""
    return [registro.id_registro for registro in vetor]


def _menor(v: dict, a, b) -> bool:
    """Reproduz a comparação que a linha vai fazer, só para escolher a frase."""
    return v["chave"](a) < v["chave"](b)


def _sem_dados(v: dict) -> dict:
    return {}


ORDENACAO = "algoritmos/ordenacao.py"
FASE1 = "jogo/fase1.py"

REGRAS: list[Regra] = [
    # ----- jogo/fase1.py -----
    Regra(
        FASE1, "ordenar_lote", "metricas = algoritmo(ordenado, chave)",
        texto=lambda v: f"Começa com o lote embaralhado. Critério escolhido: {v['nome_criterio'].lower()}.",
        vis=lambda v: {"snap": _ids(v["ordenado"])},
    ),

    # ----- Bubble Sort -----
    Regra(
        ORDENACAO, "bubble_sort", "trocou = False",
        texto=lambda v: (f"Nova passada pelas posições 1 a {v['ultimo'] + 1}. "
                         f"O maior que sobrar vai parar na posição {v['ultimo'] + 1}."),
        vis=lambda v: {"faixa": [0, v["ultimo"] + 1]},
    ),
    Regra(
        ORDENACAO, "bubble_sort", "if _vem_antes(vetor[i + 1], vetor[i], chave, metricas):",
        texto=lambda v: (f"Compara {v['vetor'][v['i']].id_registro} com {v['vetor'][v['i'] + 1].id_registro}: "
                         + ("estão invertidos." if _menor(v, v["vetor"][v["i"] + 1], v["vetor"][v["i"]])
                            else "já estão na ordem.")),
        vis=lambda v: {"faixa": [0, v["ultimo"] + 1], "cmp": [v["i"], v["i"] + 1]},
    ),
    Regra(
        ORDENACAO, "bubble_sort", "_trocar(vetor, i, i + 1, metricas)",
        texto=lambda v: "Troca os dois de lugar.",
        vis=lambda v: {"faixa": [0, v["ultimo"] + 1], "swap": [v["i"], v["i"] + 1], "snap": _ids(v["vetor"])},
        quando=DEPOIS,
    ),
    Regra(
        ORDENACAO, "bubble_sort", "ultimo -= 1",
        texto=lambda v: (None if v["trocou"]
                         else "Passada inteira sem nenhuma troca: a lista já está em ordem, pode parar."),
        vis=_sem_dados,
    ),
    Regra(
        ORDENACAO, "bubble_sort", "metricas.tempo_ms =",
        texto=lambda v: (f"Ordenação concluída: {v['metricas'].comparacoes} comparações e "
                         f"{v['metricas'].movimentacoes} movimentações."),
        vis=lambda v: {"snap": _ids(v["vetor"])},
    ),

    # ----- Merge Sort -----
    Regra(
        ORDENACAO, "_merge_sort", "meio = (inicio + fim) // 2",
        texto=lambda v: f"Divide o trecho das posições {v['inicio'] + 1} a {v['fim']} em duas metades.",
        vis=lambda v: {"faixa": [v["inicio"], v["fim"]]},
    ),
    Regra(
        ORDENACAO, "_intercalar", "elif _vem_antes(auxiliar[direita], auxiliar[esquerda], chave, metricas):",
        texto=lambda v: (
            f"Compara {v['auxiliar'][v['esquerda']].id_registro} com {v['auxiliar'][v['direita']].id_registro}: "
            + (v["auxiliar"][v["direita"]].id_registro
               if _menor(v, v["auxiliar"][v["direita"]], v["auxiliar"][v["esquerda"]])
               else v["auxiliar"][v["esquerda"]].id_registro)
            + " vai primeiro para a saída."),
        vis=lambda v: {"faixa": [v["inicio"], v["fim"]], "cmp": [v["esquerda"], v["direita"]]},
    ),
    Regra(
        ORDENACAO, "_merge_sort", "_intercalar(vetor, auxiliar, inicio, meio, fim, chave, metricas)",
        texto=lambda v: (f"Junta as duas metades. O trecho das posições {v['inicio'] + 1} a {v['fim']} "
                         "agora está em ordem."),
        vis=lambda v: {"faixa": [v["inicio"], v["fim"]], "swap": [v["inicio"], v["fim"] - 1],
                       "snap": _ids(v["vetor"])},
        quando=DEPOIS,
    ),
    Regra(
        ORDENACAO, "merge_sort", "metricas.tempo_ms =",
        texto=lambda v: (f"Ordenação concluída: {v['metricas'].comparacoes} comparações e "
                         f"{v['metricas'].movimentacoes} movimentações."),
        vis=lambda v: {"snap": _ids(v["vetor"])},
    ),

    # ----- Quick Sort -----
    Regra(
        ORDENACAO, "_particionar", "pivo = vetor[fim]",
        texto=lambda v: (f"No trecho das posições {v['inicio'] + 1} a {v['fim'] + 1}, o pivô escolhido é "
                         f"{v['pivo'].id_registro} (a mediana entre o primeiro, o do meio e o último). "
                         "Ele fica guardado no fim do trecho."),
        vis=lambda v: {"faixa": [v["inicio"], v["fim"] + 1], "pivo": v["fim"], "snap": _ids(v["vetor"])},
        quando=DEPOIS,
    ),
    Regra(
        ORDENACAO, "_particionar", "if _vem_antes(vetor[i], pivo, chave, metricas):",
        texto=lambda v: (f"Compara {v['vetor'][v['i']].id_registro} com o pivô: "
                         + ("é menor, fica do lado esquerdo." if _menor(v, v["vetor"][v["i"]], v["pivo"])
                            else "não é menor, fica do lado direito.")),
        vis=lambda v: {"faixa": [v["inicio"], v["fim"] + 1], "pivo": v["fim"], "cmp": [v["i"], v["fim"]]},
    ),
    Regra(
        ORDENACAO, "_particionar", "_trocar(vetor, i, fronteira, metricas)",
        texto=lambda v: f"Leva {v['vetor'][v['fronteira']].id_registro} para o lado dos menores.",
        vis=lambda v: {"faixa": [v["inicio"], v["fim"] + 1], "pivo": v["fim"],
                       "swap": [v["fronteira"], v["i"]], "snap": _ids(v["vetor"])},
        quando=DEPOIS,
    ),
    Regra(
        ORDENACAO, "_particionar", "return fronteira",
        texto=lambda v: (f"O pivô {v['vetor'][v['fronteira']].id_registro} vai para a posição "
                         f"{v['fronteira'] + 1}, que é o lugar definitivo dele."),
        vis=lambda v: {"faixa": [v["inicio"], v["fim"] + 1], "pivo": v["fronteira"], "snap": _ids(v["vetor"])},
    ),
    Regra(
        ORDENACAO, "quick_sort", "metricas.tempo_ms =",
        texto=lambda v: (f"Ordenação concluída: {v['metricas'].comparacoes} comparações e "
                         f"{v['metricas'].movimentacoes} movimentações."),
        vis=lambda v: {"snap": _ids(v["vetor"])},
    ),

    # ----- conferência da auditoria (regra R1.1) -----
    Regra(
        ORDENACAO, "primeira_inversao", "for i in range(len(vetor) - 1):",
        # A linha do "for" roda a cada volta; só a primeira (quando "i" ainda não existe) vira passo.
        texto=lambda v: (None if "i" in v else
                         "Agora a auditoria confere o resultado, par por par, pela regra completa: "
                         "zona, seção e horário."),
        vis=lambda v: {"snap": _ids(v["vetor"])},
    ),
    Regra(
        ORDENACAO, "primeira_inversao", "if chave(vetor[i + 1]) < chave(vetor[i]):",
        texto=lambda v: (f"Posições {v['i'] + 1} e {v['i'] + 2}: "
                         + ("fora de ordem." if _menor(v, v["vetor"][v["i"] + 1], v["vetor"][v["i"]])
                            else "em ordem.")),
        vis=lambda v: ({"bad": [v["i"], v["i"] + 1]} if _menor(v, v["vetor"][v["i"] + 1], v["vetor"][v["i"]])
                       else {"cmp": [v["i"], v["i"] + 1]}),
    ),
    Regra(
        ORDENACAO, "primeira_inversao", "return i",
        texto=lambda v: (f"A ordem quebra na posição {v['i'] + 1}: {v['vetor'][v['i']].id_registro} não poderia "
                         f"vir antes de {v['vetor'][v['i'] + 1].id_registro}. Lote recusado."),
        vis=lambda v: {"bad": [v["i"], v["i"] + 1]},
    ),
    Regra(
        ORDENACAO, "primeira_inversao", "return None",
        texto=lambda v: "Nenhum par fora de ordem: o lote está aceito.",
        vis=_sem_dados,
    ),
]

# Nota curta de cada função, mostrada na lista "Funções desta jogada".
NOTAS: dict[tuple[str, str], str] = {
    (FASE1, "ordenar_lote"): "ordena uma cópia do lote e aplica as regras da auditoria",
    (FASE1, "verificar_integridade"): "confere se nenhum registro sumiu ou duplicou",
    (FASE1, "chave_horario"): "chave de ordenação: só o horário",
    (FASE1, "chave_zona"): "chave de ordenação: só a zona",
    (FASE1, "chave_zona_secao"): "chave de ordenação: zona e seção",
    (FASE1, "chave_auditoria"): "chave completa: zona, seção, horário e id",
    (ORDENACAO, "bubble_sort"): "ordena comparando vizinhos",
    (ORDENACAO, "merge_sort"): "divide ao meio, ordena e intercala",
    (ORDENACAO, "_merge_sort"): "parte recursiva: divide o trecho ao meio",
    (ORDENACAO, "_intercalar"): "junta duas metades já ordenadas",
    (ORDENACAO, "quick_sort"): "separa em torno de um pivô",
    (ORDENACAO, "_quick_sort"): "parte recursiva: particiona e ordena cada lado",
    (ORDENACAO, "_particionar"): "põe os menores que o pivô à esquerda dele",
    (ORDENACAO, "_mediana_de_tres"): "escolhe o pivô entre primeiro, meio e último",
    (ORDENACAO, "_vem_antes"): "compara dois registros e conta a comparação",
    (ORDENACAO, "_trocar"): "troca dois registros de lugar e conta 2 movimentações",
    (ORDENACAO, "primeira_inversao"): "confere se o lote está na ordem da auditoria",
}

_POR_FUNCAO: dict[str, list[Regra]] = {}
for _regra in REGRAS:
    _POR_FUNCAO.setdefault(_regra.funcao, []).append(_regra)
