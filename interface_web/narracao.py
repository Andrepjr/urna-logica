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
    pilha: bool = False                  # True: `v["_pilha"]` traz as chamadas recursivas em andamento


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

# ---------- apoio para as regras da triagem, do mapa e da busca ----------

TRIAGEM = "jogo/fase2.py"
REGRAS_TRIAGEM = "jogo/regras_triagem.py"
REGRAS_MAPA = "jogo/regras_mapa.py"
FASE3 = "jogo/fase3.py"
BUSCA = "algoritmos/busca.py"
CONFERIDA = "CONFERIDA"
DIVERGENTE = "DIVERGENTE"


def _retrato_da_triagem(triagem, em_transito: str | None = None) -> dict:
    """As quatro estruturas da triagem como listas de códigos, mais o item que está "na mão"."""
    fila, pilha, lista, descarte = triagem.retrato()
    return {"fila": list(fila), "pilha": list(pilha), "lista": list(lista),
            "desc": list(descarte), "mao": em_transito}


def _retrato_do_mapa(exploracao) -> dict:
    """Posição, pistas (em ordem alfabética), energia e caminho percorrido."""
    estado = exploracao.estado
    return {"pos": estado.posicao, "pistas": list(estado.chave()[1]),
            "energia": estado.energia, "caminho": list(exploracao.trilha)}


def _rotulo(estado) -> str:
    """Forma curta de um estado: "B/5+SEQ" (posição/energia+pistas)."""
    return _rotulo_da_chave(estado.chave())


def _rotulo_da_chave(chave: tuple) -> str:
    """A mesma forma curta, a partir da chave do estado: (posição, pistas, portas, energia)."""
    texto = f"{chave[0]}/{chave[3]}"
    for pista in chave[1]:
        texto += f"+{pista}"
    return texto


def _fila_da_busca(v: dict) -> list[str]:
    """Os estados que estão na fila da BFS, da frente para o fim."""
    return [_rotulo(item[0]) for item in v["fronteira"]]


def _pilha_de_chamadas(v: dict) -> list[str]:
    """Os estados das chamadas recursivas em andamento, da mais recente para a mais antiga."""
    return [_rotulo(locais["estado"]) for locais in v["_pilha"]]


def _ja_visto(v: dict) -> bool:
    """Consulta (sem alterar) se a chave do estado atual já está no controle de visitados."""
    return v["visitados"].buscar(v["chave"])


def _caminho(v: dict) -> str:
    return " → ".join(v["resultado"].caminho)


def _retorno_final_da_dfs(v: dict) -> bool:
    """Distingue os dois "return False" de _visitar: o do estado repetido e o do fim dos sucessores."""
    barrados = v["resultado"].barrados
    return not (barrados and barrados[-1] == (v["chave_pai"], v["chave"]))


def _texto_da_porta(v: dict) -> str:
    aresta, estado, destino = v["aresta"], v["estado"], v["destino"]
    if aresta.porta is None:
        return f"A passagem para {destino} não tem porta: está liberada."
    if aresta.porta in estado.pistas:
        return f"A passagem para {destino} exige a pista {aresta.porta}, e você tem. Liberada."
    return f"A passagem para {destino} exige a pista {aresta.porta}, e você não tem. Bloqueada."


def _texto_da_pista(v: dict) -> str:
    destino, pista = v["acao"].destino, v["pista"]
    if pista is None:
        return f"Em {destino} não há pista. Suas pistas continuam as mesmas."
    if pista in v["pistas"]:
        return f"A pista de {destino} ({pista}) você já tinha."
    return f"Em {destino} está guardada a pista {pista}."


def _aresta_do_movimento(v: dict, liberada: bool) -> dict:
    return {"aresta": [v["estado"].posicao, v["destino"]], "ok": liberada}


REGRAS += [
    # ===== Fase 2: Triagem.executar =====
    Regra(
        TRIAGEM, "Triagem.executar", "permitido, mensagem = self.validar(tipo)",
        texto=lambda v: (f"Pedido: {v['tipo'].lower()}. Antes de mexer em qualquer coisa, "
                         "o jogo confere a regra."),
        vis=lambda v: {"snap": _retrato_da_triagem(v["self"])},
    ),
    Regra(
        TRIAGEM, "Triagem.executar", "if not permitido:",
        texto=lambda v: ("O validador respondeu que pode: só agora os itens saem do lugar." if v["permitido"]
                         else "O validador recusou: nada sai do lugar."),
        vis=_sem_dados,
    ),
    Regra(
        TRIAGEM, "Triagem.executar", "evidencia = self.fila.dequeue()",
        texto=lambda v: f"Tira {v['evidencia'].codigo} da frente da fila.",
        vis=lambda v: {"snap": _retrato_da_triagem(v["self"], v["evidencia"].codigo),
                       "foco": v["evidencia"].codigo},
        quando=DEPOIS,
    ),
    Regra(
        TRIAGEM, "Triagem.executar", "evidencia = self.retencao.pop()",
        texto=lambda v: f"Tira {v['evidencia'].codigo} do topo da pilha de retenção.",
        vis=lambda v: {"snap": _retrato_da_triagem(v["self"], v["evidencia"].codigo),
                       "foco": v["evidencia"].codigo},
        quando=DEPOIS,
    ),
    Regra(
        TRIAGEM, "Triagem.executar", "self.custodia.inserir_fim(evidencia)",
        texto=lambda v: f"Coloca {v['evidencia'].codigo} no fim da lista de custódia.",
        vis=lambda v: {"snap": _retrato_da_triagem(v["self"]), "foco": v["evidencia"].codigo},
        quando=DEPOIS,
    ),
    Regra(
        TRIAGEM, "Triagem.executar", "self.retencao.push(evidencia)",
        texto=lambda v: f"Coloca {v['evidencia'].codigo} no topo da pilha de retenção.",
        vis=lambda v: {"snap": _retrato_da_triagem(v["self"]), "foco": v["evidencia"].codigo},
        quando=DEPOIS,
    ),
    Regra(
        TRIAGEM, "Triagem.executar", "self.descarte.inserir_fim(evidencia)",
        texto=lambda v: f"Coloca {v['evidencia'].codigo} no descarte.",
        vis=lambda v: {"snap": _retrato_da_triagem(v["self"]), "foco": v["evidencia"].codigo},
        quando=DEPOIS,
    ),
    Regra(
        TRIAGEM, "Triagem.executar", "self.historico.push(Acao(tipo, evidencia))",
        texto=lambda v: (f"A ação \"{v['tipo'].lower()}\" vai para o topo do histórico, "
                         "para poder ser desfeita."),
        vis=lambda v: {"snap": _retrato_da_triagem(v["self"])},
        quando=DEPOIS,
    ),

    # ===== Fase 2: Triagem.validar e Triagem.consultar =====
    Regra(
        TRIAGEM, "Triagem.validar", "evidencia = self.fila.frente()",
        texto=lambda v: (f"Olha quem está na frente da fila: {v['evidencia'].codigo}. "
                         "Só olha; não tira ninguém de lá."),
        vis=lambda v: {"foco": v["evidencia"].codigo},
        quando=DEPOIS,
    ),
    Regra(
        TRIAGEM, "Triagem.validar", "evidencia = self.retencao.topo()",
        texto=lambda v: f"Olha o topo da pilha de retenção: {v['evidencia'].codigo}. Só olha; não tira.",
        vis=lambda v: {"foco": v["evidencia"].codigo},
        quando=DEPOIS,
    ),
    Regra(
        TRIAGEM, "Triagem.validar", 'return False, "a pilha de retenção está vazia"',
        texto=lambda v: "A pilha de retenção está vazia: não há o que recuperar.",
        vis=_sem_dados,
    ),
    Regra(
        TRIAGEM, "Triagem.validar", 'return False, "a fila de entrada está vazia"',
        texto=lambda v: "A fila de entrada está vazia: não há evidência para mover.",
        vis=_sem_dados,
    ),
    Regra(
        TRIAGEM, "Triagem.consultar", "evidencia = self.fila.frente()",
        texto=lambda v: (f"Olha quem está na frente da fila: {v['evidencia'].codigo}, "
                         f"{v['evidencia'].status}, lacre {v['evidencia'].ordem_custodia}. "
                         "Consultar não tira ninguém de lá."),
        vis=lambda v: {"snap": _retrato_da_triagem(v["self"]), "foco": v["evidencia"].codigo},
        quando=DEPOIS,
    ),
    Regra(
        TRIAGEM, "Triagem.consultar", 'return False, "a fila de entrada está vazia"',
        texto=lambda v: "A fila de entrada está vazia: não há quem consultar.",
        vis=lambda v: {"snap": _retrato_da_triagem(v["self"])},
    ),

    # ===== Fase 2: validadores =====
    Regra(
        REGRAS_TRIAGEM, "pode_custodiar", "if evidencia.status != CONFERIDA:",
        texto=lambda v: (f"Primeira conferência: {v['evidencia'].codigo} está {v['evidencia'].status}. "
                         + ("Pode seguir." if v["evidencia"].status == CONFERIDA
                            else "Só evidência CONFERIDA entra na custódia.")),
        vis=lambda v: {"foco": v["evidencia"].codigo},
    ),
    Regra(
        REGRAS_TRIAGEM, "pode_custodiar", "ultima = lista.fim()",
        texto=lambda v: (f"A última da lista de custódia é {v['ultima'].codigo}, "
                         f"com lacre {v['ultima'].ordem_custodia}."),
        vis=lambda v: {"foco": v["evidencia"].codigo, "foco2": v["ultima"].codigo},
        quando=DEPOIS,
    ),
    Regra(
        REGRAS_TRIAGEM, "pode_custodiar", "if evidencia.ordem_custodia <= ultima.ordem_custodia:",
        texto=lambda v: (f"Segunda conferência: o lacre {v['evidencia'].ordem_custodia} de "
                         f"{v['evidencia'].codigo} precisa ser maior que {v['ultima'].ordem_custodia}. "
                         + ("É maior: pode entrar." if v["evidencia"].ordem_custodia > v["ultima"].ordem_custodia
                            else "Não é maior: não pode entrar.")),
        vis=lambda v: {"foco": v["evidencia"].codigo, "foco2": v["ultima"].codigo},
    ),
    Regra(
        REGRAS_TRIAGEM, "pode_reter", "if len(pilha) >= capacidade:",
        texto=lambda v: (f"A pilha de retenção tem {len(v['pilha'])} de {v['capacidade']} lugares ocupados: "
                         + ("ainda cabe." if len(v["pilha"]) < v["capacidade"] else "está cheia.")),
        vis=lambda v: {"foco": v["evidencia"].codigo},
    ),
    Regra(
        REGRAS_TRIAGEM, "pode_descartar", "if evidencia.status != DIVERGENTE:",
        texto=lambda v: (f"{v['evidencia'].codigo} está {v['evidencia'].status}: "
                         + ("pode ser descartada." if v["evidencia"].status == DIVERGENTE
                            else "só evidência DIVERGENTE pode ser descartada.")),
        vis=lambda v: {"foco": v["evidencia"].codigo},
    ),

    # ===== Fase 3: movimento manual =====
    Regra(
        FASE3, "ExploracaoDoMapa.mover", "novo = aplicar(self.estado, Acao(destino), self.mapa.grafo)",
        texto=lambda v: (f"Você está em {v['self'].estado.posicao} com {v['self'].estado.energia} de energia "
                         f"e quer ir para {v['destino']}."),
        vis=lambda v: {"snap": _retrato_do_mapa(v["self"])},
    ),
    Regra(
        FASE3, "ExploracaoDoMapa.mover", "return False, str(erro)",
        texto=lambda v: f"Você continua em {v['self'].estado.posicao} e não gastou energia.",
        vis=lambda v: {"snap": _retrato_do_mapa(v["self"])},
    ),
    Regra(
        FASE3, "ExploracaoDoMapa.mover", "if not self.visitados.inserir(novo.chave()):",
        texto=lambda v: ("Monta a chave do novo estado e procura na AVL de estados já vistos: "
                         + ("já estava lá. Você repetiu uma configuração."
                            if v["self"].visitados.buscar(v["novo"].chave())
                            else "não está. É uma situação nova, e a chave é guardada.")),
        vis=_sem_dados,
    ),
    Regra(
        FASE3, "ExploracaoDoMapa.mover", "self._anteriores.push(self.estado)",
        texto=lambda v: "Guarda o estado anterior no topo da pilha, para o Desfazer.",
        vis=_sem_dados,
        quando=DEPOIS,
    ),
    Regra(
        FASE3, "ExploracaoDoMapa.mover", "self.trilha.inserir_fim(destino)",
        texto=lambda v: (f"Pronto: você está em {v['destino']}, com {v['self'].estado.energia} de energia."),
        vis=lambda v: {"snap": _retrato_do_mapa(v["self"])},
        quando=DEPOIS,
    ),
    Regra(
        FASE3, "ExploracaoDoMapa.desfazer", "self.estado = self._anteriores.pop()",
        texto=lambda v: ("A pilha de estados está vazia: não há movimento para desfazer."
                         if v["self"]._anteriores.esta_vazia()
                         else "Olha o topo da pilha: lá está o estado de antes do último movimento."),
        vis=lambda v: {"snap": _retrato_do_mapa(v["self"])},
    ),
    Regra(
        FASE3, "ExploracaoDoMapa.desfazer", "self.trilha.remover_fim()",
        texto=lambda v: (f"Tira esse estado da pilha e volta para ele: posição {v['self'].estado.posicao}, "
                         f"energia {v['self'].estado.energia}."),
        vis=lambda v: {"snap": _retrato_do_mapa(v["self"])},
        quando=DEPOIS,
    ),

    # ===== Fase 3: regras do mapa =====
    Regra(
        REGRAS_MAPA, "explicar_bloqueio", "aresta = grafo.aresta(estado.posicao, destino)",
        texto=lambda v: (f"Procura a passagem {v['estado'].posicao}–{v['destino']} na lista de vizinhos de "
                         f"{v['estado'].posicao}: " + ("existe." if v["aresta"] is not None else "não existe.")),
        vis=lambda v: _aresta_do_movimento(v, v["aresta"] is not None),
        quando=DEPOIS,
    ),
    Regra(
        REGRAS_MAPA, "explicar_bloqueio", "if estado.energia < aresta.custo:",
        texto=lambda v: (f"Você tem {v['estado'].energia} de energia e o movimento custa {v['aresta'].custo}: "
                         + ("dá para ir." if v["estado"].energia >= v["aresta"].custo else "não dá.")),
        vis=lambda v: _aresta_do_movimento(v, v["estado"].energia >= v["aresta"].custo),
    ),
    Regra(
        REGRAS_MAPA, "explicar_bloqueio", "if aresta.porta is not None and aresta.porta not in estado.pistas:",
        texto=_texto_da_porta,
        vis=lambda v: _aresta_do_movimento(v, v["aresta"].porta is None or v["aresta"].porta in v["estado"].pistas),
    ),
    Regra(
        REGRAS_MAPA, "aplicar", "raise MovimentoInvalidoError(motivo)",
        texto=lambda v: f"Movimento recusado: {v['motivo']}.",
        vis=lambda v: {"aresta": [v["estado"].posicao, v["acao"].destino], "ok": False},
    ),
    Regra(
        REGRAS_MAPA, "aplicar", "pista = grafo.pista(acao.destino)",
        texto=_texto_da_pista,
        vis=lambda v: {"aresta": [v["estado"].posicao, v["acao"].destino], "ok": True},
        quando=DEPOIS,
    ),
    Regra(
        REGRAS_MAPA, "aplicar", "portas = portas | frozenset(portas_da_pista(pista, grafo))",
        texto=lambda v: f"A pista {v['pista']} se junta às suas, e as portas que dependem dela ficam liberadas.",
        vis=lambda v: {"aresta": [v["estado"].posicao, v["acao"].destino], "ok": True},
        quando=DEPOIS,
    ),
    Regra(
        REGRAS_MAPA, "aplicar", "return Estado(",
        texto=lambda v: (f"Cria um estado novo: posição {v['acao'].destino}, energia "
                         f"{v['estado'].energia - v['aresta'].custo}. O estado antigo não é alterado."),
        vis=lambda v: {"aresta": [v["estado"].posicao, v["acao"].destino], "ok": True},
    ),

    # ===== Solver: busca em largura =====
    Regra(
        BUSCA, "bfs", "estado, chave_pai, custo = fronteira.dequeue()",
        texto=lambda v: f"Tira o primeiro da fila: {_rotulo(v['estado'])}.",
        vis=lambda v: {"sv": {"exp": v["estado"].posicao, "fr": _fila_da_busca(v), "tipo": "Fila"}},
        quando=DEPOIS,
    ),
    Regra(
        BUSCA, "bfs", "if not visitados.inserir(chave):",
        texto=lambda v: (f"{_rotulo(v['estado'])} já está na AVL: estado repetido, é descartado." if _ja_visto(v)
                         else f"{_rotulo(v['estado'])} é novo: a chave entra na AVL e o estado será examinado."),
        vis=lambda v: {"sv": {"exp": v["estado"].posicao, "dup": _ja_visto(v),
                              "fr": _fila_da_busca(v), "tipo": "Fila"}},
    ),
    Regra(
        BUSCA, "bfs", "if eh_objetivo(estado):",
        texto=lambda v: (f"{v['estado'].posicao} é o destino? "
                         + ("Sim." if v["eh_objetivo"](v["estado"]) else "Não. Olha os vizinhos.")),
        vis=lambda v: {"sv": {"exp": v["estado"].posicao, "fr": _fila_da_busca(v), "tipo": "Fila"}},
    ),
    Regra(
        BUSCA, "bfs", "fronteira.enqueue((sucessor, chave, custo + custo_do_passo))",
        texto=lambda v: (f"De {v['estado'].posicao} dá para ir a {v['sucessor'].posicao}: "
                         f"{_rotulo(v['sucessor'])} entra no fim da fila."),
        vis=lambda v: {"sv": {"exp": v["estado"].posicao, "alvo": v["sucessor"].posicao,
                              "fr": _fila_da_busca(v), "tipo": "Fila"}},
        quando=DEPOIS,
    ),
    Regra(
        BUSCA, "bfs", "resultado.caminho = _reconstruir_caminho(resultado.arvore, chave)",
        texto=lambda v: f"Chegou ao destino. Subindo pela árvore de busca, o caminho é {_caminho(v)}.",
        vis=lambda v: {"sv": {"exp": v["estado"].posicao, "cam": v["resultado"].caminho,
                              "fr": _fila_da_busca(v), "tipo": "Fila"}},
        quando=DEPOIS,
    ),

    # ===== Solver: busca em profundidade recursiva =====
    Regra(
        BUSCA, "_visitar", "if not visitados.inserir(chave):",
        texto=lambda v: (f"Chamada para {_rotulo(v['estado'])}: já está na AVL. Estado repetido, volta."
                         if _ja_visto(v)
                         else f"Chamada para {_rotulo(v['estado'])}: é novo, a chave entra na AVL."),
        vis=lambda v: {"sv": {"exp": v["estado"].posicao, "dup": _ja_visto(v),
                              "fr": _pilha_de_chamadas(v), "tipo": "Pilha de chamadas"}},
        pilha=True,
    ),
    Regra(
        BUSCA, "_visitar", "if eh_objetivo(estado):",
        texto=lambda v: (f"{v['estado'].posicao} é o destino? "
                         + ("Sim." if v["eh_objetivo"](v["estado"]) else "Não. Tenta os vizinhos, um por vez.")),
        vis=lambda v: {"sv": {"exp": v["estado"].posicao, "fr": _pilha_de_chamadas(v),
                              "tipo": "Pilha de chamadas"}},
        pilha=True,
    ),
    Regra(
        BUSCA, "_visitar", "encontrou = _visitar(sucessor, chave, custo + custo_do_passo, profundidade + 1,",
        texto=lambda v: (f"De {v['estado'].posicao}, desce para {_rotulo(v['sucessor'])}: "
                         "a função chama a si mesma."),
        vis=lambda v: {"sv": {"exp": v["estado"].posicao, "alvo": v["sucessor"].posicao,
                              "fr": _pilha_de_chamadas(v), "tipo": "Pilha de chamadas"}},
        pilha=True,
    ),
    Regra(
        BUSCA, "_visitar", "return False",
        texto=lambda v: (f"Nenhum vizinho de {_rotulo(v['estado'])} levou ao destino: volta um nível."
                         if _retorno_final_da_dfs(v) else None),
        vis=lambda v: {"sv": {"exp": v["estado"].posicao, "fr": _pilha_de_chamadas(v),
                              "tipo": "Pilha de chamadas"}},
        pilha=True,
    ),
    Regra(
        BUSCA, "_visitar", "resultado.caminho = _reconstruir_caminho(resultado.arvore, chave)",
        texto=lambda v: f"Chegou ao destino. Subindo pela árvore de busca, o caminho é {_caminho(v)}.",
        vis=lambda v: {"sv": {"exp": v["estado"].posicao, "cam": v["resultado"].caminho,
                              "fr": _pilha_de_chamadas(v), "tipo": "Pilha de chamadas"}},
        quando=DEPOIS,
        pilha=True,
    ),
]

NOTAS.update({
    (TRIAGEM, "Triagem.executar"): "valida e só depois move a evidência",
    (TRIAGEM, "Triagem.validar"): "descobre quem seria movido e chama o validador",
    (TRIAGEM, "Triagem.consultar"): "olha a frente da fila sem tirar",
    (TRIAGEM, "Triagem.desfazer"): "tira a última ação e refaz as anteriores",
    (TRIAGEM, "Triagem.retrato"): "lista os códigos de cada estrutura",
    (REGRAS_TRIAGEM, "pode_custodiar"): "regra: CONFERIDA e lacre maior que o último",
    (REGRAS_TRIAGEM, "pode_reter"): "regra: a pilha tem lugar",
    (REGRAS_TRIAGEM, "pode_descartar"): "regra: só DIVERGENTE",
    ("estruturas/fila.py", "Fila.frente"): "olha a frente da fila",
    ("estruturas/fila.py", "Fila.dequeue"): "tira da frente da fila",
    ("estruturas/fila.py", "Fila.enqueue"): "põe no fim da fila",
    ("estruturas/fila.py", "Fila.esta_vazia"): "a fila está vazia?",
    ("estruturas/pilha.py", "Pilha.push"): "põe no topo da pilha",
    ("estruturas/pilha.py", "Pilha.pop"): "tira do topo da pilha",
    ("estruturas/pilha.py", "Pilha.topo"): "olha o topo da pilha",
    ("estruturas/pilha.py", "Pilha.esta_vazia"): "a pilha está vazia?",
    ("estruturas/lista_ligada.py", "ListaDupla.inserir_fim"): "liga um nó novo no fim da lista",
    ("estruturas/lista_ligada.py", "ListaDupla.remover_fim"): "desliga o último nó da lista",
    ("estruturas/lista_ligada.py", "ListaDupla.fim"): "olha o último da lista",
    ("estruturas/lista_ligada.py", "ListaDupla.esta_vazia"): "a lista está vazia?",
    (FASE3, "ExploracaoDoMapa.mover"): "tenta o movimento com as regras do mapa",
    (FASE3, "ExploracaoDoMapa.desfazer"): "volta ao estado guardado na pilha",
    (FASE3, "resolver"): "o solver: entrega as regras do mapa para a busca",
    (REGRAS_MAPA, "aplicar"): "devolve o estado depois do movimento",
    (REGRAS_MAPA, "explicar_bloqueio"): "diz por que o movimento é recusado, ou nada",
    (REGRAS_MAPA, "acoes_validas"): "lista os movimentos permitidos",
    (REGRAS_MAPA, "portas_da_pista"): "lista as portas que a pista libera",
    (REGRAS_MAPA, "estado_inicial"): "estado de partida do mapa",
    ("modelo/grafo.py", "Grafo.aresta"): "procura a ligação na lista de vizinhos",
    ("modelo/grafo.py", "Grafo.vizinhos"): "devolve os vizinhos de um local",
    ("modelo/grafo.py", "Grafo.pista"): "diz que pista o local guarda",
    ("modelo/grafo.py", "Grafo.tem_vertice"): "o local existe no mapa?",
    ("modelo/estado.py", "Estado.chave"): "monta a chave única do estado",
    ("estruturas/avl.py", "ArvoreAVL.inserir"): "guarda a chave; recusa se já existe",
    ("estruturas/avl.py", "ArvoreAVL.buscar"): "procura a chave descendo a árvore",
    ("estruturas/avl.py", "ArvoreAVL._inserir"): "desce até o lugar da chave e volta rebalanceando",
    ("estruturas/avl.py", "ArvoreAVL._rebalancear"): "corrige o nó com rotação, se precisar",
    (BUSCA, "bfs"): "busca em largura, com a fila",
    (BUSCA, "dfs_recursiva"): "busca em profundidade, com recursão",
    (BUSCA, "_visitar"): "passo recursivo da busca em profundidade",
    (BUSCA, "_registrar_expandido"): "anota o estado na ordem de visita e na árvore de busca",
    (BUSCA, "_registrar_repetido"): "conta um estado barrado",
    (BUSCA, "_reconstruir_caminho"): "sobe pela árvore de busca até o início",
})

# ---------- apoio para as regras da AVL e do cofre (Fase 4) ----------

AVL = "estruturas/avl.py"
FASE4 = "jogo/fase4.py"


def serializar_avl(arvore) -> dict | None:
    """A árvore como dicionários aninhados, para a página desenhar: chave, altura, FB e filhos.

    Lê os nós diretamente (a árvore não oferece esse formato) e não altera nada.
    """
    return _serializar_no(arvore._raiz)


def _serializar_no(no) -> dict | None:
    if no is None:
        return None
    altura_esquerda = no.esquerda.altura if no.esquerda is not None else 0
    altura_direita = no.direita.altura if no.direita is not None else 0
    return {"k": no.chave, "h": no.altura, "fb": altura_esquerda - altura_direita,
            "e": _serializar_no(no.esquerda), "d": _serializar_no(no.direita)}


def serializar_arvore_de_busca(resultado) -> list[dict]:
    """A árvore de busca como lista de linhas, já na ordem em que a página desenha. O(estados).

    Cada linha traz o rótulo do estado, o nível (a profundidade na árvore), se
    o estado está no caminho encontrado e se é um repetido que a AVL barrou.
    Sob cada estado vêm primeiro os filhos que foram expandidos, na ordem da
    visita, e depois os repetidos barrados ali.
    """
    if len(resultado.ordem_visita) == 0:
        return []

    # `resultado.arvore` guarda só o pai de cada estado; aqui montamos o contrário.
    filhos: dict[tuple, list[tuple]] = {}
    repetidos: dict[tuple, list[tuple]] = {}
    for chave in resultado.ordem_visita:
        filhos[chave] = []
        repetidos[chave] = []
    for chave in resultado.ordem_visita[1:]:
        filhos[resultado.arvore[chave]].append(chave)
    for chave_pai, chave in resultado.barrados:
        repetidos[chave_pai].append(chave)

    no_caminho = []
    if resultado.caminho is not None:
        # O objetivo é o último estado expandido; subindo pelos pais chega-se à raiz.
        chave = resultado.ordem_visita[-1]
        while chave is not None:
            no_caminho.append(chave)
            chave = resultado.arvore[chave]

    linhas: list[dict] = []
    _linhas_do_ramo(resultado.ordem_visita[0], 0, filhos, repetidos, no_caminho, linhas)
    return linhas


def _linhas_do_ramo(chave: tuple, nivel: int, filhos: dict, repetidos: dict,
                    no_caminho: list, linhas: list[dict]) -> None:
    """Acrescenta a linha do estado e, um nível abaixo, as dos filhos e dos repetidos."""
    linhas.append({"rotulo": _rotulo_da_chave(chave), "nivel": nivel,
                   "caminho": chave in no_caminho, "repetido": False})
    for filho in filhos[chave]:
        _linhas_do_ramo(filho, nivel + 1, filhos, repetidos, no_caminho, linhas)
    for repetido in repetidos[chave]:
        linhas.append({"rotulo": _rotulo_da_chave(repetido), "nivel": nivel + 1,
                       "caminho": False, "repetido": True})


def _fator_do_no(v: dict) -> int:
    no = v["no"]
    esquerda = no.esquerda.altura if no.esquerda is not None else 0
    direita = no.direita.altura if no.direita is not None else 0
    return esquerda - direita


def _vis_da_rotacao(v: dict) -> dict:
    return {"snap": serializar_avl(v["self"]), "no": v["no"].chave}


REGRAS += [
    # ===== Fase 4: a resposta de um par =====
    Regra(
        FASE4, "CofreDosEstados.responder", "chave_primeira = par.primeira.estado.chave()",
        texto=lambda v: f"Monta a chave da primeira situação: {v['chave_primeira']}.",
        vis=lambda v: {"lado": 0},
        quando=DEPOIS,
    ),
    Regra(
        FASE4, "CofreDosEstados.responder", "chave_segunda = par.segunda.estado.chave()",
        texto=lambda v: f"Monta a chave da segunda situação: {v['chave_segunda']}.",
        vis=lambda v: {"lado": 1},
        quando=DEPOIS,
    ),
    Regra(
        FASE4, "CofreDosEstados.responder", "sao_iguais = chave_primeira == chave_segunda",
        texto=lambda v: ("Compara as duas chaves, campo a campo: "
                         + ("são idênticas. É o mesmo estado." if v["sao_iguais"]
                            else "há diferença. São estados diferentes.")),
        vis=_sem_dados,
        quando=DEPOIS,
    ),
    Regra(
        FASE4, "CofreDosEstados.responder", "primeira_inserida = self.arvore.inserir(chave_primeira)",
        texto=lambda v: ("Insere a primeira chave na AVL do cofre: "
                         + ("é nova, entra." if v["primeira_inserida"] else "já estava lá.")),
        vis=lambda v: {"lado": 0},
        quando=DEPOIS,
    ),
    Regra(
        FASE4, "CofreDosEstados.responder", "segunda_inserida = self.arvore.inserir(chave_segunda)",
        texto=lambda v: ("Insere a segunda chave: "
                         + ("é diferente de todas, entra." if v["segunda_inserida"]
                            else "a árvore encontra uma chave idêntica e recusa a duplicata.")),
        vis=lambda v: {"lado": 1},
        quando=DEPOIS,
    ),

    # ===== Laboratório da AVL =====
    Regra(
        AVL, "ArvoreAVL.inserir", "if self.buscar(chave):",
        texto=lambda v: f"Antes de inserir {v['chave']}, a árvore procura se a chave já existe.",
        vis=lambda v: {"snap": serializar_avl(v["self"])},
    ),
    Regra(
        AVL, "ArvoreAVL.inserir", "return False",
        texto=lambda v: f"{v['chave']} já está na árvore: a inserção é recusada.",
        vis=lambda v: {"snap": serializar_avl(v["self"]), "no": v["chave"]},
    ),
    Regra(
        AVL, "ArvoreAVL.inserir", "self._raiz = self._inserir(self._raiz, chave)",
        texto=lambda v: (f"{v['chave']} está na árvore. Todos os nós têm fator de balanceamento "
                         "-1, 0 ou +1."),
        vis=lambda v: {"snap": serializar_avl(v["self"]), "no": v["chave"]},
        quando=DEPOIS,
    ),
    Regra(
        AVL, "ArvoreAVL._inserir", "if chave < no.chave:",
        texto=lambda v: (f"Compara {v['chave']} com {v['no'].chave}: "
                         + ("é menor, desce para a esquerda." if v["chave"] < v["no"].chave
                            else "é maior, desce para a direita.")),
        vis=lambda v: {"no": v["no"].chave},
    ),
    Regra(
        AVL, "ArvoreAVL._inserir", "return _No(chave)",
        texto=lambda v: f"Achou um lugar vazio: {v['chave']} entra aqui como folha.",
        vis=_sem_dados,
    ),
    Regra(
        AVL, "ArvoreAVL._rebalancear", 'self.rotacoes["LL"] += 1',
        texto=lambda v: (f"O nó {v['no'].chave} ficou com fator {_fator_do_no(v):+d}: o lado esquerdo está "
                         "dois níveis mais alto, em linha reta. Rotação simples à direita."),
        vis=_vis_da_rotacao,
    ),
    Regra(
        AVL, "ArvoreAVL._rebalancear", 'self.rotacoes["RR"] += 1',
        texto=lambda v: (f"O nó {v['no'].chave} ficou com fator {_fator_do_no(v):+d}: o lado direito está "
                         "dois níveis mais alto, em linha reta. Rotação simples à esquerda."),
        vis=_vis_da_rotacao,
    ),
    Regra(
        AVL, "ArvoreAVL._rebalancear", 'self.rotacoes["LR"] += 1',
        texto=lambda v: (f"O nó {v['no'].chave} ficou com fator {_fator_do_no(v):+d}, e o peso faz um joelho "
                         "(esquerda, depois direita). Rotação dupla: à esquerda no filho, à direita no nó."),
        vis=_vis_da_rotacao,
    ),
    Regra(
        AVL, "ArvoreAVL._rebalancear", 'self.rotacoes["RL"] += 1',
        texto=lambda v: (f"O nó {v['no'].chave} ficou com fator {_fator_do_no(v):+d}, e o peso faz um joelho "
                         "(direita, depois esquerda). Rotação dupla: à direita no filho, à esquerda no nó."),
        vis=_vis_da_rotacao,
    ),
]

NOTAS.update({
    (FASE4, "CofreDosEstados.responder"): "compara as chaves e as insere na AVL do cofre",
    (FASE4, "CofreDosEstados.par_atual"): "o par que está sendo perguntado",
    (FASE4, "explicar_diferenca"): "diz quais campos do estado diferem",
    (AVL, "ArvoreAVL.altura"): "altura da árvore",
    (AVL, "_altura"): "altura de uma subárvore (vazia = 0)",
    (AVL, "_fator"): "fator de balanceamento de um nó",
    (AVL, "_atualizar_altura"): "recalcula a altura do nó pelos filhos",
    (AVL, "_rotacionar_direita"): "rotação simples à direita",
    (AVL, "_rotacionar_esquerda"): "rotação simples à esquerda",
})

_POR_FUNCAO: dict[str, list[Regra]] = {}
for _regra in REGRAS:
    _POR_FUNCAO.setdefault(_regra.funcao, []).append(_regra)
