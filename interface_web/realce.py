"""Realce de sintaxe do painel de código: divide cada linha de um arquivo Python em pedaços com tipo.

Usa o `tokenize`, módulo da biblioteca padrão com que o próprio Python
separa o código em "palavras" (tokens): nomes, números, textos, comentários
e operadores. Este módulo só dá um nome de tipo a cada token. A cor de cada
tipo fica no CSS da página, na classe "t-<tipo>".
"""

import builtins
import io
import keyword
import tokenize

PALAVRA_CHAVE = "pc"     # def, if, while, return...
CONSTANTE = "const"      # True, False e None
DEFINICAO = "def"        # o nome logo depois de def ou class
CHAMADA = "cha"          # nome seguido de "(": uma chamada de função
EMBUTIDA = "emb"         # o que já vem com o Python: len, range, int, ValueError...
PROPRIO = "eu"           # self
TEXTO = "str"
DOCSTRING = "doc"
COMENTARIO = "com"
NUMERO = "num"
OPERADOR = "op"
SEM_TIPO = ""            # espaços e nomes comuns: ficam na cor padrão

CONSTANTES = ("True", "False", "None")
# A partir do Python 3.12, um texto com f"..." chega dividido em três tipos de token.
TOKENS_DE_TEXTO = ("STRING", "FSTRING_START", "FSTRING_MIDDLE", "FSTRING_END")
# Depois de um destes tokens começa uma instrução nova.
TOKENS_DE_INICIO_DE_INSTRUCAO = ("NEWLINE", "INDENT", "DEDENT")


def colorir(fonte: str) -> list[list[list[str]]]:
    """Para cada linha de `fonte`, devolve os pedaços [texto, tipo] que, juntos, refazem a linha.

    O(tamanho do arquivo). Se o arquivo não puder ser lido como Python, cada
    linha volta inteira, sem tipo: o código nunca aparece alterado.
    """
    linhas = fonte.splitlines()
    # Para cada linha, as marcas (coluna inicial, coluna final, tipo) dos tokens que têm cor.
    marcas: list[list[tuple[int, int, str]]] = [[] for _ in linhas]
    try:
        tokens = list(tokenize.generate_tokens(io.StringIO(fonte).readline))
    except (tokenize.TokenError, SyntaxError):
        tokens = []

    for indice, token in enumerate(tokens):
        tipo = _tipo_do_token(tokens, indice)
        if tipo == SEM_TIPO:
            continue
        linha_inicial, coluna_inicial = token.start
        linha_final, coluna_final = token.end
        # Um texto de várias linhas (uma docstring) vira uma marca em cada linha que ocupa.
        for numero in range(linha_inicial, min(linha_final, len(linhas)) + 1):
            inicio = coluna_inicial if numero == linha_inicial else 0
            fim = coluna_final if numero == linha_final else len(linhas[numero - 1])
            if fim > inicio:        # linha vazia no meio da docstring não tem o que marcar
                marcas[numero - 1].append((inicio, fim, tipo))

    resultado = []
    for linha, marcas_da_linha in zip(linhas, marcas):
        resultado.append(_pedacos_da_linha(linha, marcas_da_linha))
    return resultado


def _tipo_do_token(tokens: list, indice: int) -> str:
    """Decide o tipo de um token olhando para ele e para os dois vizinhos. O(1)."""
    token = tokens[indice]
    nome_do_token = tokenize.tok_name[token.type]
    if nome_do_token == "COMMENT":
        return COMENTARIO
    if nome_do_token == "NUMBER":
        return NUMERO
    if nome_do_token == "OP":
        return OPERADOR
    if nome_do_token in TOKENS_DE_TEXTO:
        if nome_do_token == "STRING" and _comeca_instrucao(tokens, indice):
            return DOCSTRING        # um texto sozinho no começo da instrução é uma docstring
        return TEXTO
    if nome_do_token != "NAME":
        return SEM_TIPO

    palavra = token.string
    if palavra in CONSTANTES:
        return CONSTANTE
    if keyword.iskeyword(palavra):
        return PALAVRA_CHAVE
    if palavra == "self":
        return PROPRIO
    anterior = tokens[indice - 1].string if indice > 0 else ""
    seguinte = tokens[indice + 1].string if indice + 1 < len(tokens) else ""
    if anterior in ("def", "class"):
        return DEFINICAO
    # Depois de um ponto o nome é de um atributo (lista.sort), não a função embutida.
    if anterior != "." and hasattr(builtins, palavra):
        return EMBUTIDA
    if seguinte == "(":
        return CHAMADA
    return SEM_TIPO


def _comeca_instrucao(tokens: list, indice: int) -> bool:
    """Diz se o token é o primeiro de uma instrução (ou o primeiro do arquivo). O(1)."""
    if indice == 0:
        return True
    return tokenize.tok_name[tokens[indice - 1].type] in TOKENS_DE_INICIO_DE_INSTRUCAO


def _pedacos_da_linha(linha: str, marcas: list[tuple[int, int, str]]) -> list[list[str]]:
    """Corta a linha nas marcas; o que fica entre duas marcas vira pedaço sem tipo. O(tamanho da linha)."""
    pedacos = []
    posicao = 0
    for inicio, fim, tipo in marcas:
        if inicio < posicao or fim > len(linha) or fim <= inicio:
            return [[linha, SEM_TIPO]]      # marca fora do esperado: devolve a linha sem cor
        if inicio > posicao:
            pedacos.append([linha[posicao:inicio], SEM_TIPO])
        pedacos.append([linha[inicio:fim], tipo])
        posicao = fim
    if posicao < len(linha):
        pedacos.append([linha[posicao:], SEM_TIPO])
    return pedacos
