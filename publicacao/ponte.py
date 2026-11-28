"""Ponte da versão publicada: atende os pedidos da página sem servidor HTTP.

Na versão publicada (GitHub Pages) não existe servidor: o Python roda dentro
do navegador de quem abre o link, por meio do Pyodide. A página continua
pedindo "/api/jogo", "/api/acao" e os outros endereços; o arquivo ponte.js
entrega cada pedido a `Ponte.atender`, que chama as mesmas funções de
`interface_web/api.py` usadas pelo servidor local. Nenhuma regra muda.
"""

import json
from urllib.parse import parse_qs, urlparse

from interface_web import api
from interface_web.sessao import Sessao

# Os mesmos valores de main.py e interface/menu.py (um teste confere que continuam iguais).
SEED_PADRAO = 2042
MAIOR_SEED = 999999


def ler_seed(texto: str) -> int:
    """Converte o texto do endereço (?seed=7) em seed; qualquer coisa inválida vira a seed padrão."""
    try:
        seed = int(texto)
    except ValueError:
        return SEED_PADRAO
    if seed < 0 or seed > MAIOR_SEED:
        return SEED_PADRAO
    return seed


class Ponte:
    """Uma partida no navegador: guarda a sessão e responde aos pedidos da página."""

    def __init__(self, seed_texto: str = "") -> None:
        self.sessao = Sessao(ler_seed(seed_texto))

    def atender(self, metodo: str, endereco: str, corpo: str) -> list:
        """Responde a um pedido da página. Devolve [código de status, resposta em texto JSON].

        Os códigos são os mesmos do servidor local: 200, 400 para pedido
        malformado, 404 para endereço desconhecido e 500 para erro inesperado.
        """
        try:
            status, dados = self._rotear(metodo, endereco, corpo)
        except api.RequisicaoInvalida as erro:
            status, dados = 400, {"erro": str(erro)}
        except Exception as erro:       # um erro em uma jogada não pode travar a página
            status, dados = 500, {"erro": f"erro interno: {erro}"}
        return [status, json.dumps(dados, ensure_ascii=False)]

    def _rotear(self, metodo: str, endereco: str, corpo: str) -> tuple[int, dict]:
        """Escolhe a função da API pelo método e pelo caminho do pedido."""
        url = urlparse(endereco)
        if metodo == "GET" and url.path == "/api/jogo":
            return 200, api.estado_do_jogo(self.sessao)
        if metodo == "GET" and url.path == "/api/fonte":
            consulta = parse_qs(url.query)
            return 200, api.ler_fonte(consulta.get("arquivo", [""])[0], consulta.get("funcao", [""])[0])
        if metodo == "POST" and url.path == "/api/acao":
            try:
                pedido = json.loads(corpo)
            except (json.JSONDecodeError, RecursionError):
                raise api.RequisicaoInvalida("o corpo não é um JSON válido") from None
            return 200, api.executar_acao(self.sessao, pedido)
        if metodo == "POST" and url.path == "/api/sair":
            # Aqui não há servidor para desligar: a página só deixa de aceitar jogadas.
            return 200, {"mensagem": "Partida encerrada. Recarregue a página para jogar de novo."}
        return 404, {"erro": "rota não encontrada"}
