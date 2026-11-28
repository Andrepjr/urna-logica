"""Recebe uma ação da página, chama o motor do jogo e monta a resposta em dicionários.

Nenhuma regra é decidida aqui: a API só traduz o pedido da página para uma
chamada às funções de `jogo/` (as mesmas do terminal) e traduz o resultado
de volta. A execução é observada pelo gravador para gerar os passos.
"""

import ast
import dataclasses
import os

from algoritmos.ordenacao import merge_sort
from estruturas.avl import ArvoreAVL
from interface_web import narracao, realce, resumos
from interface_web.gravador import RAIZ_DO_PROJETO, gravar, passo_manual
from interface_web.sessao import Sessao
from jogo.fase1 import ALGORITMOS, CRITERIOS, chave_auditoria, ordenar_lote
from jogo.fase2 import ACEITAR, DESCARTAR, RECUPERAR, RETER
from jogo.fase3 import ALGORITMOS_DE_BUSCA, resolver
from jogo.fase5 import (
    RelatorioDeEncerramento,
    comparar_buscas,
    limite_de_estados,
    verificar_caminho,
    verificar_custodia,
    verificar_lote_integro,
    verificar_lote_ordenado,
    verificar_pistas,
)
from jogo.progresso import NOMES_DAS_FASES, TOTAL_DE_FASES
from jogo.regras_mapa import acoes_validas
from modelo.registro import Registro

# Nomes curtos usados pela página, na mesma ordem das listas de jogo/fase1.py.
CHAVES_DE_CRITERIO = ("horario", "zona", "zonasecao", "completo")
CHAVES_DE_ALGORITMO = ("bubble", "merge", "quick")
TIPOS_DA_TRIAGEM = {"aceitar": ACEITAR, "reter": RETER, "recuperar": RECUPERAR, "descartar": DESCARTAR}
# Na web o solver oferece BFS e DFS recursiva (posições 0 e 1 de ALGORITMOS_DE_BUSCA).
INDICE_DA_BUSCA = {"bfs": 0, "dfs": 1}
# No solver só a busca é narrada; as regras aplicadas dentro dela rodam sem virar passo.
FUNCOES_NARRADAS_NO_SOLVER = ("bfs", "_visitar")
# Em um movimento do mapa, a consulta à AVL de visitados não é narrada nó a nó.
FUNCOES_NARRADAS_NO_MOVIMENTO = ("ExploracaoDoMapa.mover", "explicar_bloqueio", "aplicar")
FUNCOES_NARRADAS_NA_AVL = ("ArvoreAVL.inserir", "ArvoreAVL._inserir", "ArvoreAVL._rebalancear")
MAIOR_SEQUENCIA_DO_LABORATORIO = 8
MAIOR_NUMERO_DO_LABORATORIO = 9999
ENERGIAS_DA_COMPARACAO = (4, 6, 8)      # cenários da tabela BFS x DFS do relatório


class RequisicaoInvalida(Exception):
    """Pedido malformado: o servidor responde 400 com a mensagem."""


def estado_do_jogo(sessao: Sessao) -> dict:
    """Estado completo da partida, para a página se desenhar ao abrir."""
    return {
        "seed": sessao.seed,
        "selos": _selos(sessao),
        "fases": {"1": estado_da_fase1(sessao), "2": estado_da_fase2(sessao),
                  "3": estado_da_fase3(sessao), "4": estado_da_fase4(sessao),
                  "5": estado_da_fase5(sessao)},
        "intros": resumos.introducoes(),
        "instrucoes": resumos.instrucoes(),
        "resultados": estado_dos_resultados(sessao),
    }


def estado_dos_resultados(sessao: Sessao) -> dict:
    """Tela de Resultados: selo e reinícios de cada fase, o cofre e o histórico de ações. O(n)."""
    progresso = sessao.progresso
    fases = []
    for fase in range(1, TOTAL_DE_FASES + 1):
        fases.append({"numero": fase, "nome": NOMES_DAS_FASES[fase - 1],
                      "selo": progresso.tem_selo(fase), "reinicios": progresso.reinicios(fase)})
    return {"fases": fases, "cofre_aberto": progresso.cofre_aberto(),
            "historico": list(progresso.historico())}


def estado_da_fase1(sessao: Sessao) -> dict:
    """Estado da Fase 1: o lote na ordem atual, as opções do menu e o último resultado."""
    resultado = sessao.resultado
    atual = sessao.lote if resultado is None else resultado.ordenado
    resumo_do_resultado = None
    if resultado is not None:
        resumo_do_resultado = {
            "ok": resultado.aprovado,
            "inversao": resultado.posicao_inversao,
            "algoritmo": resultado.algoritmo,
            "criterio": resultado.criterio,
            "comparacoes": resultado.metricas.comparacoes,
            "movimentacoes": resultado.metricas.movimentacoes,
        }
    return {
        "lote": [_registro(r) for r in atual],
        "ordem_final": _ordem_final(sessao.lote),
        "criterios": [{"chave": chave, "nome": nome}
                      for chave, (nome, _) in zip(CHAVES_DE_CRITERIO, CRITERIOS)],
        "algoritmos": [{"chave": chave, "nome": nome}
                       for chave, (nome, _) in zip(CHAVES_DE_ALGORITMO, ALGORITMOS)],
        "resultado": resumo_do_resultado,
        "execucoes": list(sessao.execucoes),
    }


def executar_acao(sessao: Sessao, corpo: object) -> dict:
    """Executa uma ação pedida pela página e devolve a resposta do contrato.

    Levanta RequisicaoInvalida se o pedido não tem o formato esperado.
    """
    if not isinstance(corpo, dict):
        raise RequisicaoInvalida("o corpo precisa ser um objeto JSON")
    fase = corpo.get("fase")
    tipo = corpo.get("tipo")
    params = corpo.get("params", {})
    if not isinstance(params, dict):
        raise RequisicaoInvalida("'params' precisa ser um objeto JSON")
    # `True` vale 1 em Python; sem esta conferência, "fase": true passaria por fase 1.
    if isinstance(fase, bool) or not isinstance(fase, int) or not isinstance(tipo, str):
        raise RequisicaoInvalida("'fase' precisa ser um número inteiro e 'tipo' um texto")
    with sessao.trava:
        if fase == 1 and tipo == "ordenar":
            return _ordenar(sessao, params)
        if fase == 1 and tipo == "reiniciar":
            return _reiniciar_fase1(sessao)
        if fase == 2 and (tipo == "consultar" or tipo in TIPOS_DA_TRIAGEM):
            return _jogar_triagem(sessao, tipo)
        if fase == 2 and tipo == "desfazer":
            return _desfazer_triagem(sessao)
        if fase == 2 and tipo == "reiniciar":
            return _reiniciar_fase2(sessao)
        if fase == 3 and tipo == "mover":
            return _mover(sessao, params)
        if fase == 3 and tipo == "desfazer":
            return _desfazer_movimento(sessao)
        if fase == 3 and tipo == "solver":
            return _resolver_mapa(sessao, params)
        if fase == 3 and tipo == "reiniciar":
            return _reiniciar_fase3(sessao)
        if fase == 4 and tipo == "responder":
            return _responder_par(sessao, params)
        if fase == 4 and tipo == "reiniciar":
            return _reiniciar_fase4(sessao)
        if fase == 4 and tipo == "avl_inserir":
            return _inserir_no_laboratorio(sessao, params)
        if fase == 4 and tipo == "avl_esvaziar":
            return _esvaziar_laboratorio(sessao)
        if fase == 5 and tipo == "relatorio":
            return _emitir_relatorio(sessao)
    raise RequisicaoInvalida(f"ação desconhecida: fase {fase!r}, tipo {tipo!r}")


def ler_fonte(arquivo: object, funcao: object) -> dict:
    """Devolve o código-fonte real de uma função do projeto, com o número da primeira linha.

    Só aceita arquivos .py dentro da pasta do projeto. `funcao` é o nome
    qualificado: "bubble_sort" ou "Pilha.push".
    """
    if not isinstance(arquivo, str) or not isinstance(funcao, str) or not arquivo or not funcao:
        raise RequisicaoInvalida("informe 'arquivo' e 'funcao'")
    completo = os.path.realpath(os.path.join(RAIZ_DO_PROJETO, arquivo))
    raiz = os.path.realpath(RAIZ_DO_PROJETO)
    dentro_do_projeto = completo.startswith(raiz + os.sep)
    if not dentro_do_projeto or not completo.endswith(".py") or not os.path.isfile(completo):
        raise RequisicaoInvalida("arquivo fora do projeto ou inexistente")

    with open(completo, encoding="utf-8") as fonte:
        texto = fonte.read()
    no = _achar_funcao(ast.parse(texto), funcao.split("."))
    if no is None:
        raise RequisicaoInvalida(f"função {funcao} não encontrada em {arquivo}")
    linhas = texto.splitlines()
    return {
        "arquivo": arquivo.replace("\\", "/"),
        "funcao": funcao,
        "linha_inicial": no.lineno,
        "linhas": linhas[no.lineno - 1:no.end_lineno],
        # As mesmas linhas, já divididas em pedaços [texto, tipo] para a página colorir.
        "cores": realce.colorir(texto)[no.lineno - 1:no.end_lineno],
    }


def _ordenar(sessao: Sessao, params: dict) -> dict:
    """Fase 1: ordena o lote com o critério e o algoritmo escolhidos, gravando os passos."""
    criterio = params.get("criterio")
    algoritmo = params.get("algoritmo")
    if criterio not in CHAVES_DE_CRITERIO or algoritmo not in CHAVES_DE_ALGORITMO:
        raise RequisicaoInvalida("critério ou algoritmo desconhecido")

    gravacao = gravar(ordenar_lote, sessao.lote,
                      CHAVES_DE_CRITERIO.index(criterio), CHAVES_DE_ALGORITMO.index(algoritmo))
    resultado = gravacao.retorno
    sessao.resultado = resultado
    sessao.execucoes.append({
        "algoritmo": resultado.algoritmo,
        "criterio": resultado.criterio,
        "comparacoes": resultado.metricas.comparacoes,
        "movimentacoes": resultado.metricas.movimentacoes,
        "ok": resultado.aprovado,
    })
    veredito = "lote aceito" if resultado.aprovado else "lote recusado"
    sessao.progresso.registrar(1, f"{resultado.algoritmo}, critério '{resultado.criterio}': {veredito}")

    if resultado.aprovado:
        mensagem = "Lote ACEITO: está em ordem e nenhum registro se perdeu."
        if sessao.progresso.conceder_selo(1):
            mensagem += " Selo 1 conquistado."
    elif resultado.posicao_inversao is not None:
        mensagem = (f"Lote RECUSADO. A ordem quebra na posição {resultado.posicao_inversao + 1} "
                    "(linhas destacadas).")
    else:
        mensagem = "Lote RECUSADO: algum registro foi perdido ou duplicado."

    resumo, tecnico = resumos.da_ordenacao(resultado, criterio, algoritmo)
    tecnico["chamadas"] = gravacao.chamadas
    return {
        "ok": resultado.aprovado,
        "mensagem": mensagem,
        "selos": _selos(sessao),
        "estado": estado_da_fase1(sessao),
        "passos": gravacao.passos,
        "resumo": resumo,
        "tecnico": tecnico,
    }


def _reiniciar_fase1(sessao: Sessao) -> dict:
    """Fase 1: volta ao lote embaralhado. Não há passos para mostrar."""
    sessao.reiniciar_fase1()
    intro = resumos.introducoes()["fase-1"]
    tecnico = dict(intro["tecnico"])
    tecnico["chamadas"] = []
    return {
        "ok": True,
        "mensagem": "Lote embaralhado de novo, na mesma ordem da seed.",
        "selos": _selos(sessao),
        "estado": estado_da_fase1(sessao),
        "passos": [],
        "resumo": intro["resumo"],
        "tecnico": tecnico,
    }


def _selos(sessao: Sessao) -> list[bool]:
    return [sessao.progresso.tem_selo(fase) for fase in range(1, TOTAL_DE_FASES + 1)]


def _registro(registro: Registro) -> dict:
    """Um registro no formato que a página desenha."""
    return {
        "id": registro.id_registro,
        "zona": registro.zona,
        "secao": registro.secao,
        "opcao": registro.opcao,
        "hora": registro.timestamp,
        "status": registro.status,
    }


def _ordem_final(lote: list[Registro]) -> dict[str, int]:
    """Posição (a partir de 1) em que cada registro deve terminar, pela regra da auditoria.

    Usa o Merge Sort do projeto em uma cópia do lote; serve só para a barra
    "lugar final" da tabela.
    """
    ordenado = list(lote)
    merge_sort(ordenado, chave_auditoria)
    return {registro.id_registro: posicao for posicao, registro in enumerate(ordenado, start=1)}


def _achar_funcao(arvore: ast.AST, partes: list[str]) -> ast.FunctionDef | None:
    """Procura a função pelo nome qualificado: desce por classes até o último nome."""
    for no in getattr(arvore, "body", []):
        if isinstance(no, ast.ClassDef) and len(partes) > 1 and no.name == partes[0]:
            return _achar_funcao(no, partes[1:])
        if isinstance(no, ast.FunctionDef) and len(partes) == 1 and no.name == partes[0]:
            return no
    return None


# ---------- Fase 2 ----------

def estado_da_fase2(sessao: Sessao) -> dict:
    """Estado da Fase 2: os códigos em cada estrutura e os dados de cada evidência."""
    triagem = sessao.triagem
    fila, pilha, lista, descarte = triagem.retrato()
    evidencias = {}
    for estrutura in (triagem.fila, triagem.retencao, triagem.custodia, triagem.descarte):
        for evidencia in estrutura:
            evidencias[evidencia.codigo] = {"status": evidencia.status, "lacre": evidencia.ordem_custodia}
    return {
        "fila": list(fila), "pilha": list(pilha), "lista": list(lista), "desc": list(descarte),
        "capacidade": triagem.capacidade_retencao,
        "evidencias": evidencias,
        "venceu": triagem.venceu(),
        "sem_saida": triagem.sem_saida(),
        "historico": [f"{acao.tipo} {acao.evidencia.codigo}" for acao in triagem.historico],
    }


def _retrato_da_fase2(sessao: Sessao) -> dict:
    """As quatro estruturas no formato de `vis.snap`, sem item em trânsito."""
    estado = estado_da_fase2(sessao)
    return {"fila": estado["fila"], "pilha": estado["pilha"], "lista": estado["lista"],
            "desc": estado["desc"], "mao": None}


def _jogar_triagem(sessao: Sessao, tipo: str) -> dict:
    """Fase 2: consultar, aceitar, reter, recuperar ou descartar, gravando os passos."""
    triagem = sessao.triagem
    if tipo == "consultar":
        gravacao = gravar(triagem.consultar)
    else:
        gravacao = gravar(triagem.executar, TIPOS_DA_TRIAGEM[tipo])
    executou, mensagem = gravacao.retorno
    mensagem = _frase(mensagem)
    if executou and tipo != "consultar":
        ultima = triagem.historico.topo()
        sessao.progresso.registrar(2, f"{ultima.tipo} {ultima.evidencia.codigo}")
    if triagem.venceu() and sessao.progresso.conceder_selo(2):
        mensagem += " Custódia completa: selo 2 conquistado."
    resumo, tecnico = resumos.da_triagem(tipo, executou, mensagem, estado_da_fase2(sessao))
    return _resposta(sessao, executou, mensagem, estado_da_fase2(sessao), gravacao.passos,
                     resumo, tecnico, gravacao.chamadas)


def _desfazer_triagem(sessao: Sessao) -> dict:
    """Fase 2: desfaz a última ação. O refazer do histórico roda sem gravação linha a linha.

    A jogada recebe três passos de alto nível, apontando para as linhas reais de `Pilha.pop`.
    """
    triagem = sessao.triagem
    passos: list[dict] = []
    chamadas: list[dict] = []
    if not triagem.historico.esta_vazia():
        ultima = triagem.historico.topo()
        passos.append(passo_manual(
            "estruturas/pilha.py", "Pilha.pop", "valor = self._topo.valor",
            f"Olha o topo do histórico: a última ação foi \"{ultima.tipo.lower()} {ultima.evidencia.codigo}\".",
            {"snap": _retrato_da_fase2(sessao)}))
    desfez, mensagem = triagem.desfazer()
    mensagem = _frase(mensagem)
    restantes = len(triagem.historico)
    if desfez:
        sessao.progresso.registrar(2, mensagem)
        passos.append(passo_manual(
            "estruturas/pilha.py", "Pilha.pop", "self._topo = self._topo.proximo",
            f"Tira essa ação do topo. Sobram {restantes} no histórico.", {}))
        passos.append(passo_manual(
            "estruturas/pilha.py", "Pilha.pop", "return valor",
            f"Volta as estruturas ao início e refaz as {restantes} ações que sobraram. "
            "O resultado é o jogo como estava antes.",
            {"snap": _retrato_da_fase2(sessao)}))
        chamadas = [
            {"arquivo": "jogo/fase2.py", "funcao": "Triagem.desfazer", "n": 1,
             "nota": "tira a última ação e refaz as anteriores"},
            {"arquivo": "estruturas/pilha.py", "funcao": "Pilha.pop", "n": 1 + restantes,
             "nota": "tira do topo da pilha"},
            {"arquivo": "jogo/fase2.py", "funcao": "Triagem.executar", "n": restantes,
             "nota": "valida e só depois move a evidência"},
        ]
    resumo, tecnico = resumos.do_desfazer_da_triagem(desfez, restantes, estado_da_fase2(sessao))
    return _resposta(sessao, desfez, mensagem, estado_da_fase2(sessao), passos, resumo, tecnico, chamadas)


def _reiniciar_fase2(sessao: Sessao) -> dict:
    sessao.reiniciar_fase2()
    return _resposta_de_reinicio(sessao, "fase-2", estado_da_fase2(sessao),
                                 "Fase reiniciada: todas as evidências voltaram para a fila.")


# ---------- Fase 3 ----------

def estado_da_fase3(sessao: Sessao) -> dict:
    """Estado da Fase 3: o mapa (locais e conexões), o estado do jogador e o último solver."""
    mapa = sessao.mapa
    grafo = mapa.grafo
    exploracao = sessao.exploracao
    estado = exploracao.estado
    locais = [{"id": v, "nome": grafo.nome(v), "pista": grafo.pista(v)} for v in grafo.vertices()]
    arestas = []
    for vertice in grafo.vertices():
        for aresta in grafo.vizinhos(vertice):
            if vertice < aresta.destino:        # cada ligação aparece nas duas listas; conta uma vez
                arestas.append([vertice, aresta.destino, aresta.porta])
    return {
        "mapa": {"nome": mapa.nome, "inicio": mapa.inicio, "destino": mapa.destino,
                 "energia_inicial": mapa.energia_inicial, "locais": locais, "arestas": arestas},
        "estado": {"pos": estado.posicao, "pistas": list(estado.chave()[1]),
                   "energia": estado.energia, "caminho": exploracao.caminho()},
        "vizinhos": [{"destino": a.destino, "porta": a.porta} for a in grafo.vizinhos(estado.posicao)],
        "validos": [acao.destino for acao in acoes_validas(estado, grafo)],
        "chegou": exploracao.chegou(),
        "sem_saida": exploracao.sem_saida(),
        "solver": sessao.solver,
    }


def _mover(sessao: Sessao, params: dict) -> dict:
    """Fase 3: tenta andar para um local vizinho, gravando as regras conferidas."""
    destino = params.get("destino")
    if not isinstance(destino, str) or not destino:
        raise RequisicaoInvalida("informe o destino do movimento")
    exploracao = sessao.exploracao
    if exploracao.chegou():
        resumo, tecnico = resumos.do_movimento(False, destino, exploracao.estado, exploracao.estado,
                                               estado_da_fase3(sessao), sessao.mapa)
        return _resposta(sessao, False, "Você já chegou ao destino. Reinicie a fase para andar de novo.",
                         estado_da_fase3(sessao), [], resumo, tecnico, [])
    antes = exploracao.estado
    gravacao = gravar(exploracao.mover, destino, so_funcoes=FUNCOES_NARRADAS_NO_MOVIMENTO)
    moveu, mensagem = gravacao.retorno
    mensagem = _frase(mensagem)
    if moveu:
        sessao.solver = None
        sessao.progresso.registrar(3, f"mover para {destino}")
        if exploracao.chegou():
            mensagem += " Você chegou ao destino."
            if sessao.progresso.conceder_selo(3):
                mensagem += " Selo 3 conquistado."
        elif exploracao.sem_saida():
            mensagem += " A energia acabou antes do destino."
    resumo, tecnico = resumos.do_movimento(moveu, destino, antes, exploracao.estado,
                                           estado_da_fase3(sessao), sessao.mapa)
    tecnico["valores"].append(["Estados já vistos", len(exploracao.visitados)])
    return _resposta(sessao, moveu, mensagem, estado_da_fase3(sessao), gravacao.passos,
                     resumo, tecnico, gravacao.chamadas)


def _desfazer_movimento(sessao: Sessao) -> dict:
    """Fase 3: volta ao estado guardado na pilha."""
    exploracao = sessao.exploracao
    gravacao = gravar(exploracao.desfazer)
    desfez, mensagem = gravacao.retorno
    mensagem = _frase(mensagem)
    if desfez:
        sessao.solver = None
        sessao.progresso.registrar(3, mensagem)
    resumo, tecnico = resumos.do_desfazer_do_mapa(desfez, exploracao.estado)
    return _resposta(sessao, desfez, mensagem, estado_da_fase3(sessao), gravacao.passos,
                     resumo, tecnico, gravacao.chamadas)


def _resolver_mapa(sessao: Sessao, params: dict) -> dict:
    """Fase 3: roda o solver (BFS ou DFS recursiva) do início do mapa, narrando só a busca."""
    algoritmo = params.get("algoritmo")
    if not isinstance(algoritmo, str) or algoritmo not in INDICE_DA_BUSCA:
        raise RequisicaoInvalida("busca desconhecida: use 'bfs' ou 'dfs'")
    indice = INDICE_DA_BUSCA[algoritmo]
    nome = ALGORITMOS_DE_BUSCA[indice][0]
    visitados = ArvoreAVL()
    gravacao = gravar(resolver, sessao.mapa, indice, visitados, so_funcoes=FUNCOES_NARRADAS_NO_SOLVER)
    resultado = gravacao.retorno
    # O gravador acompanha cada linha executada e deixa a busca bem mais lenta.
    # O tempo mostrado vem de uma segunda execução do mesmo solver, sem gravação.
    tempo_ms = resolver(sessao.mapa, indice, ArvoreAVL()).tempo_ms
    sessao.solver = {
        "algoritmo": nome,
        "caminho": resultado.caminho,
        "custo": resultado.custo,
        "expandidos": resultado.estados_expandidos,
        "repetidos": resultado.estados_repetidos,
        "max_fronteira": resultado.max_fronteira,
        "altura_avl": visitados.altura(),
        "rotacoes": dict(visitados.rotacoes),
        "energia": sessao.mapa.energia_inicial,
        "tempo_ms": tempo_ms,
        "arvore": narracao.serializar_arvore_de_busca(resultado),
    }
    sessao.progresso.registrar(3, f"solver {nome}: {resultado.estados_expandidos} estados expandidos")
    if resultado.caminho is None:
        mensagem = f"{nome} terminou: sem solução."
    else:
        mensagem = f"{nome} terminou: caminho {' → '.join(resultado.caminho)}."
    resumo, tecnico = resumos.do_solver(algoritmo, sessao.solver)
    return _resposta(sessao, resultado.caminho is not None, mensagem, estado_da_fase3(sessao),
                     gravacao.passos, resumo, tecnico, gravacao.chamadas)


def _reiniciar_fase3(sessao: Sessao) -> dict:
    sessao.reiniciar_fase3()
    return _resposta_de_reinicio(sessao, "fase-3", estado_da_fase3(sessao),
                                 "Fase reiniciada: você voltou ao início com a energia cheia.")


# ---------- Fase 4 ----------

def estado_da_fase4(sessao: Sessao) -> dict:
    """Estado da Fase 4: o par da vez, o último veredito e a árvore do laboratório."""
    cofre = sessao.cofre
    laboratorio = sessao.laboratorio
    return {
        "indice": cofre.indice,
        "total": len(cofre.pares),
        "acertos": cofre.acertos,
        "terminou": cofre.terminou(),
        "venceu": cofre.venceu(),
        "par": None if cofre.terminou() else _par(sessao, cofre.par_atual()),
        "ultimo": sessao.ultimo_par,
        "arvore": narracao.serializar_avl(laboratorio),
        "log": sessao.log_do_laboratorio[:6],
        "nos": len(laboratorio),
        "altura": laboratorio.altura(),
        "rotacoes": dict(laboratorio.rotacoes),
    }


def _par(sessao: Sessao, par) -> dict:
    """Um par de situações no formato que a página desenha."""
    grafo = sessao.mapa.grafo

    def situacao(configuracao) -> dict:
        estado = configuracao.estado
        return {"rot": configuracao.descricao, "pos": estado.posicao, "nome": grafo.nome(estado.posicao),
                "pistas": list(estado.chave()[1]), "energia": estado.energia,
                "chave": str(estado.chave())}

    return {"a": situacao(par.primeira), "b": situacao(par.segunda)}


def _responder_par(sessao: Sessao, params: dict) -> dict:
    """Fase 4: confere a resposta do jogador para o par da vez."""
    resposta = params.get("resposta")
    if resposta not in ("iguais", "diferentes"):
        raise RequisicaoInvalida("resposta desconhecida: use 'iguais' ou 'diferentes'")
    cofre = sessao.cofre
    if cofre.terminou():
        resumo, tecnico = resumos.do_par(None, None, cofre.acertos, len(cofre.pares))
        return _resposta(sessao, False, "Os pares já foram respondidos. Reinicie a fase para jogar de novo.",
                         estado_da_fase4(sessao), [], resumo, tecnico, [])
    par = _par(sessao, cofre.par_atual())
    numero = cofre.indice + 1
    gravacao = gravar(cofre.responder, resposta == "iguais", so_funcoes=("CofreDosEstados.responder",))
    veredito = gravacao.retorno
    sessao.ultimo_par = {"certo": veredito.acertou, "par": par, "numero": numero,
                         "porque": _frase(veredito.explicacao)}
    sessao.progresso.registrar(4, f"par {numero}: resposta {'certa' if veredito.acertou else 'errada'}")
    mensagem = ("Certo. " if veredito.acertou else "Errado. ") + _frase(veredito.explicacao)
    if cofre.venceu():
        mensagem += " Os três pares foram reconhecidos."
        if sessao.progresso.conceder_selo(4):
            mensagem += " Cofre aberto: selo 4 conquistado."
    elif cofre.terminou():
        mensagem += (f" Você acertou {cofre.acertos} de {len(cofre.pares)} pares. "
                     "Reinicie a fase para tentar de novo.")
    resumo, tecnico = resumos.do_par(veredito, par, cofre.acertos, len(cofre.pares))
    tecnico["valores"].append(["Estados no cofre", len(cofre.arvore)])
    return _resposta(sessao, veredito.acertou, mensagem, estado_da_fase4(sessao), gravacao.passos,
                     resumo, tecnico, gravacao.chamadas)


def _reiniciar_fase4(sessao: Sessao) -> dict:
    sessao.reiniciar_fase4()
    return _resposta_de_reinicio(sessao, "fase-4", estado_da_fase4(sessao),
                                 "Fase reiniciada: os três pares voltam do começo.")


def _inserir_no_laboratorio(sessao: Sessao, params: dict) -> dict:
    """Laboratório da AVL: insere um ou mais números na árvore, gravando descidas e rotações."""
    valores = params.get("valores")
    valido = (isinstance(valores, list) and 1 <= len(valores) <= MAIOR_SEQUENCIA_DO_LABORATORIO
              and all(isinstance(v, int) and not isinstance(v, bool) and abs(v) <= MAIOR_NUMERO_DO_LABORATORIO
                      for v in valores))
    if not valido:
        raise RequisicaoInvalida(f"'valores' deve ser uma lista de 1 a {MAIOR_SEQUENCIA_DO_LABORATORIO} "
                                 f"inteiros entre -{MAIOR_NUMERO_DO_LABORATORIO} e {MAIOR_NUMERO_DO_LABORATORIO}")
    arvore = sessao.laboratorio
    passos: list[dict] = []
    chamadas: list[dict] = []
    ultima_rotacao = None
    todas_novas = True
    for valor in valores:
        antes = dict(arvore.rotacoes)
        gravacao = gravar(arvore.inserir, valor, so_funcoes=FUNCOES_NARRADAS_NA_AVL)
        passos += gravacao.passos
        chamadas = _somar_chamadas(chamadas, gravacao.chamadas)
        rotacao = None
        for caso in arvore.rotacoes:
            if arvore.rotacoes[caso] > antes[caso]:
                rotacao = caso
        if not gravacao.retorno:
            todas_novas = False
            sessao.log_do_laboratorio.insert(0, f"{valor}: já existia, recusada")
        elif rotacao is None:
            sessao.log_do_laboratorio.insert(0, f"{valor}: inserida sem rotação")
        else:
            ultima_rotacao = rotacao
            sessao.log_do_laboratorio.insert(0, f"{valor}: inserida, com {resumos.NOME_DA_ROTACAO[rotacao]}")
    mensagem = sessao.log_do_laboratorio[0] if len(valores) == 1 else f"{len(valores)} números inseridos"
    resumo, tecnico = resumos.do_laboratorio(ultima_rotacao, arvore)
    return _resposta(sessao, todas_novas, _frase(mensagem), estado_da_fase4(sessao), passos,
                     resumo, tecnico, chamadas)


def _esvaziar_laboratorio(sessao: Sessao) -> dict:
    sessao.esvaziar_laboratorio()
    return _resposta_de_reinicio(sessao, "fase-4", estado_da_fase4(sessao), "Árvore do laboratório esvaziada.")


def _somar_chamadas(acumuladas: list[dict], novas: list[dict]) -> list[dict]:
    """Junta as listas de funções chamadas de várias gravações, somando as contagens."""
    resultado = [dict(chamada) for chamada in acumuladas]
    for nova in novas:
        for existente in resultado:
            if existente["arquivo"] == nova["arquivo"] and existente["funcao"] == nova["funcao"]:
                existente["n"] += nova["n"]
                break
        else:
            resultado.append(dict(nova))
    return resultado


# ---------- Fase 5 ----------

def estado_da_fase5(sessao: Sessao) -> dict:
    """Estado da Fase 5: o último relatório emitido, se houver."""
    return {"relatorio": sessao.relatorio}


def _emitir_relatorio(sessao: Sessao) -> dict:
    """Fase 5: aplica as verificações do jogo ao que foi feito nas Fases 1 a 3 e compara as buscas.

    Roda sem gravação linha a linha: são nove buscas de uma vez.
    """
    mapa = sessao.mapa
    ordenado = sessao.resultado.ordenado if sessao.resultado is not None else None
    caminho = sessao.exploracao.caminho() if sessao.exploracao.chegou() else None
    relatorio = RelatorioDeEncerramento(
        verificacoes=[
            verificar_lote_ordenado(ordenado),
            verificar_lote_integro(sessao.lote, ordenado),
            verificar_custodia(sessao.triagem),
            verificar_caminho(mapa, caminho),
            verificar_pistas(mapa, caminho),
        ],
        caminho=caminho,
        origem_do_caminho="manual",
        custo=sessao.exploracao.custo() if caminho is not None else 0,
        estados_expandidos=0,
        tempo_ms=0.0,
    )
    cenarios = [(f"energia {energia}", dataclasses.replace(mapa, energia_inicial=energia))
                for energia in ENERGIAS_DA_COMPARACAO]
    linhas = comparar_buscas(cenarios)
    sessao.relatorio = {
        "verificacoes": [{"descricao": v.descricao, "passou": v.passou, "detalhe": v.detalhe}
                         for v in relatorio.verificacoes],
        "consistente": relatorio.consistente,
        "caminho": relatorio.caminho,
        "custo": relatorio.custo,
        "linhas": [{"cenario": linha.cenario, "algoritmo": linha.algoritmo, "caminho": linha.caminho,
                    "custo": linha.custo, "expandidos": linha.estados_expandidos,
                    "repetidos": linha.estados_repetidos} for linha in linhas],
    }
    sessao.progresso.registrar(5, "relatório emitido: trilha "
                               + ("consistente" if relatorio.consistente else "inconsistente"))
    if relatorio.consistente:
        mensagem = "Trilha CONSISTENTE segundo as regras de Verídia."
        if sessao.progresso.conceder_selo(5):
            mensagem += " Selo 5 conquistado."
        if sessao.progresso.cofre_aberto():
            mensagem += " Os cinco selos estão reunidos: o Cofre de Verificação está aberto."
        else:
            faltam = TOTAL_DE_FASES - sessao.progresso.total_de_selos()
            mensagem += f" Faltam {faltam} selo(s) para abrir o Cofre de Verificação."
    else:
        mensagem = "Trilha INCOMPLETA: há etapas ainda não cumpridas."
    resumo, tecnico = resumos.do_relatorio(sessao.relatorio, limite_de_estados(mapa))
    chamadas = [
        {"arquivo": "jogo/fase5.py", "funcao": "verificar_lote_ordenado", "n": 1, "nota": "regra R1.1"},
        {"arquivo": "jogo/fase5.py", "funcao": "verificar_lote_integro", "n": 1, "nota": "regra R1.2"},
        {"arquivo": "jogo/fase5.py", "funcao": "verificar_custodia", "n": 1,
         "nota": "custódia completa e em ordem de lacre"},
        {"arquivo": "jogo/fase5.py", "funcao": "verificar_caminho", "n": 1,
         "nota": "refaz o caminho passo a passo com as regras"},
        {"arquivo": "jogo/fase5.py", "funcao": "verificar_pistas", "n": 1,
         "nota": "pistas das portas atravessadas"},
        {"arquivo": "jogo/fase5.py", "funcao": "comparar_buscas", "n": 1,
         "nota": "roda as buscas e ordena a tabela com Merge Sort"},
    ]
    return _resposta(sessao, relatorio.consistente, mensagem, estado_da_fase5(sessao), [],
                     resumo, tecnico, chamadas)


# ---------- apoio comum ----------

def _resposta(sessao: Sessao, ok: bool, mensagem: str, estado: dict, passos: list[dict],
              resumo: list[dict], tecnico: dict, chamadas: list[dict]) -> dict:
    """Monta a resposta no formato do contrato da API."""
    tecnico["chamadas"] = chamadas
    return {"ok": ok, "mensagem": mensagem, "selos": _selos(sessao), "estado": estado,
            "passos": passos, "resumo": resumo, "tecnico": tecnico}


def _resposta_de_reinicio(sessao: Sessao, rota: str, estado: dict, mensagem: str) -> dict:
    """Resposta de um reinício de fase: sem passos, com o painel de entrada da tela."""
    intro = resumos.introducoes()[rota]
    return _resposta(sessao, True, mensagem, estado, [], intro["resumo"], dict(intro["tecnico"]), [])


def _frase(mensagem: str) -> str:
    """Põe a primeira letra em maiúscula e o ponto final nas mensagens do motor."""
    return mensagem[0].upper() + mensagem[1:] + "."
