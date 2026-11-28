"""Servidor HTTP local da interface web. Só biblioteca padrão.

Rotas:
    GET  /                 a página (static/index.html)
    GET  /static/...       arquivos da pasta static/
    GET  /api/jogo         estado completo da partida
    GET  /api/fonte        código-fonte real de uma função
    POST /api/acao         executa uma jogada

O servidor escuta só em 127.0.0.1 (a própria máquina) e nunca derruba o
processo por causa de uma requisição: todo erro vira uma resposta JSON.
"""

import json
import os
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from interface_web import api
from interface_web.sessao import Sessao

ENDERECO = "127.0.0.1"
PASTA_ESTATICA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
TIPOS = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".woff2": "font/woff2",
}
MAIOR_CORPO = 64 * 1024     # uma ação é um JSON pequeno; mais que isso é recusado
MAIOR_DESCARTE = 1024 * 1024   # até aqui o corpo recusado é lido e jogado fora, para a resposta chegar


def criar_servidor(seed: int, porta: int = 0) -> ThreadingHTTPServer:
    """Cria o servidor com uma partida nova. Porta 0 pede ao sistema uma porta livre."""
    sessao = Sessao(seed)

    class Atendente(_Atendente):
        pass

    Atendente.sessao = sessao
    return ThreadingHTTPServer((ENDERECO, porta), Atendente)


def endereco_de(servidor: ThreadingHTTPServer) -> str:
    """Endereço para abrir no navegador."""
    return f"http://{ENDERECO}:{servidor.server_address[1]}/"


def atender(servidor: ThreadingHTTPServer, abrir_navegador: bool = True) -> None:
    """Abre o navegador e atende até o jogador escolher Sair na página ou apertar Ctrl+C."""
    if abrir_navegador:
        webbrowser.open(endereco_de(servidor))
    try:
        servidor.serve_forever()
    finally:
        servidor.server_close()


class _Atendente(BaseHTTPRequestHandler):
    """Atende uma requisição. A sessão é a mesma para todas (uma partida por processo)."""

    sessao: Sessao

    def do_GET(self) -> None:
        url = urlparse(self.path)
        try:
            if url.path == "/":
                self._arquivo("index.html")
            elif url.path.startswith("/static/"):
                self._arquivo(url.path[len("/static/"):])
            elif url.path == "/api/jogo":
                with self.sessao.trava:
                    self._json(200, api.estado_do_jogo(self.sessao))
            elif url.path == "/api/fonte":
                consulta = parse_qs(url.query)
                self._json(200, api.ler_fonte(consulta.get("arquivo", [""])[0],
                                              consulta.get("funcao", [""])[0]))
            else:
                self._json(404, {"erro": "rota não encontrada"})
        except api.RequisicaoInvalida as erro:
            self._json(400, {"erro": str(erro)})
        except Exception as erro:       # nunca derrubar o servidor por causa de uma requisição
            self._json(500, {"erro": f"erro interno: {erro}"})

    def do_POST(self) -> None:
        try:
            # O corpo é lido antes de qualquer resposta: responder com dados ainda
            # por ler faz o sistema derrubar a conexão em vez de entregar a resposta.
            corpo = self._ler_corpo()
            caminho = urlparse(self.path).path
            if caminho == "/api/sair":
                self._json(200, {"mensagem": "Partida encerrada. Você já pode fechar esta aba."})
                # Cada requisição roda em uma thread própria; por isso esta pode pedir
                # ao laço de atendimento que pare e esperar por ele sem travar.
                self.server.shutdown()
                return
            if caminho != "/api/acao":
                self._json(404, {"erro": "rota não encontrada"})
                return
            self._json(200, api.executar_acao(self.sessao, corpo))
        except api.RequisicaoInvalida as erro:
            self._json(400, {"erro": str(erro)})
        except Exception as erro:
            self._json(500, {"erro": f"erro interno: {erro}"})

    def _metodo_nao_permitido(self) -> None:
        """PUT, DELETE e PATCH não existem nesta API: lê o corpo, se houver, e responde 405."""
        try:
            tamanho = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            tamanho = 0
        if tamanho > 0:
            self._descartar_corpo(tamanho)
        self._json(405, {"erro": "método não permitido"})

    do_PUT = _metodo_nao_permitido
    do_DELETE = _metodo_nao_permitido
    do_PATCH = _metodo_nao_permitido

    def log_message(self, formato: str, *argumentos) -> None:
        """Silencia o registro de cada requisição no terminal."""

    def _ler_corpo(self) -> object:
        """Lê e interpreta o JSON do corpo; levanta RequisicaoInvalida se estiver malformado."""
        try:
            tamanho = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            raise api.RequisicaoInvalida("Content-Length inválido") from None
        if tamanho <= 0:
            raise api.RequisicaoInvalida("corpo ausente")
        if tamanho > MAIOR_CORPO:
            self._descartar_corpo(tamanho)
            raise api.RequisicaoInvalida("corpo grande demais")
        try:
            return json.loads(self.rfile.read(tamanho).decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError, RecursionError):
            # RecursionError: JSON com milhares de colchetes ou chaves aninhados.
            raise api.RequisicaoInvalida("o corpo não é um JSON válido") from None

    def _descartar_corpo(self, tamanho: int) -> None:
        """Lê e joga fora um corpo recusado; sem isso o sistema derruba a conexão antes da resposta."""
        if tamanho > MAIOR_DESCARTE:
            self.close_connection = True
            return
        restante = tamanho
        while restante > 0:
            lido = self.rfile.read(min(restante, 64 * 1024))
            if not lido:
                break
            restante -= len(lido)

    def _arquivo(self, relativo: str) -> None:
        """Entrega um arquivo de static/. Recusa qualquer caminho que saia dessa pasta."""
        raiz = os.path.realpath(PASTA_ESTATICA)
        completo = os.path.realpath(os.path.join(raiz, relativo))
        tipo = TIPOS.get(os.path.splitext(completo)[1])
        dentro = completo.startswith(raiz + os.sep)
        if not dentro or tipo is None or not os.path.isfile(completo):
            self._json(404, {"erro": "arquivo não encontrado"})
            return
        with open(completo, "rb") as arquivo:
            conteudo = arquivo.read()
        self._responder(200, tipo, conteudo)

    def _json(self, status: int, dados: dict) -> None:
        self._responder(status, "application/json; charset=utf-8",
                        json.dumps(dados, ensure_ascii=False).encode("utf-8"))

    def _responder(self, status: int, tipo: str, conteudo: bytes) -> None:
        self.send_response(status)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(conteudo)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(conteudo)
