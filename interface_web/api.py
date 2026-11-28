"""Recebe uma ação da página, chama o motor do jogo e monta a resposta em dicionários.

Nenhuma regra é decidida aqui: a API só traduz o pedido da página para uma
chamada às funções de `jogo/` (as mesmas do terminal) e traduz o resultado
de volta. A execução é observada pelo gravador para gerar os passos.
"""

import ast
import os

from algoritmos.ordenacao import merge_sort
from interface_web import resumos
from interface_web.gravador import RAIZ_DO_PROJETO, gravar
from interface_web.sessao import Sessao
from jogo.fase1 import ALGORITMOS, CRITERIOS, chave_auditoria, ordenar_lote
from jogo.progresso import TOTAL_DE_FASES
from modelo.registro import Registro

# Nomes curtos usados pela página, na mesma ordem das listas de jogo/fase1.py.
CHAVES_DE_CRITERIO = ("horario", "zona", "zonasecao", "completo")
CHAVES_DE_ALGORITMO = ("bubble", "merge", "quick")


class RequisicaoInvalida(Exception):
    """Pedido malformado: o servidor responde 400 com a mensagem."""


def estado_do_jogo(sessao: Sessao) -> dict:
    """Estado completo da partida, para a página se desenhar ao abrir."""
    return {
        "seed": sessao.seed,
        "selos": _selos(sessao),
        "fases": {"1": estado_da_fase1(sessao)},
        "intros": resumos.introducoes(),
    }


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
    with sessao.trava:
        if fase == 1 and tipo == "ordenar":
            return _ordenar(sessao, params)
        if fase == 1 and tipo == "reiniciar":
            return _reiniciar_fase1(sessao)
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

