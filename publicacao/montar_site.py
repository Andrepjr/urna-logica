"""Monta a pasta do site publicado no GitHub Pages.

Uso: python -m publicacao.montar_site [pasta de saída]      (padrão: _site)

O site publicado não tem servidor: o Python roda no navegador de quem abre
o link. Por isso, além da página, o site leva o arquivo projeto.zip com o
código Python e os dados do jogo, que o navegador abre na memória.
"""

import os
import shutil
import sys
import zipfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTA_PADRAO = "_site"
# Pyodide: o Python (aqui, 3.13) compilado para rodar dentro do navegador. A versão é fixa.
ENDERECO_DO_PYODIDE = "https://cdn.jsdelivr.net/pyodide/v0.29.5/full/pyodide.js"

# Pacotes que a versão no navegador usa. O terminal, os testes e o benchmark ficam de fora.
PACOTES_NO_ZIP = ("estruturas", "modelo", "algoritmos", "dados", "jogo", "interface_web", "publicacao")
EXTENSOES_NO_ZIP = (".py", ".json")
# (arquivo do projeto, nome no site)
ARQUIVOS_COPIADOS = (
    ("interface_web/static/app.js", "static/app.js"),
    ("interface_web/static/estilo.css", "static/estilo.css"),
    ("publicacao/ponte.js", "ponte.js"),
)
# Trocas feitas na página do jogo local para ela funcionar sem servidor: (trecho original, trecho novo).
TROCAS_NA_PAGINA = (
    ('href="/static/estilo.css"', 'href="static/estilo.css"'),
    ('<section id="jogo" class="col" aria-label="Jogo"></section>',
     '<section id="jogo" class="col" aria-label="Jogo"><header class="hero">'
     '<h1 class="mega">Carregando o jogo</h1>'
     '<p class="lead">Esta versão roda o Python dentro do seu navegador. '
     'Na primeira vez, leva alguns segundos.</p></header></section>'),
    ('<script src="/static/app.js"></script>',
     f'<script src="{ENDERECO_DO_PYODIDE}"></script>\n'
     '<script src="ponte.js"></script>\n'
     '<script src="static/app.js"></script>'),
)


def montar(saida: str) -> list[str]:
    """Grava o site na pasta `saida` e devolve os nomes dos arquivos gravados. O(tamanho do projeto)."""
    gravados = []
    os.makedirs(os.path.join(saida, "static"), exist_ok=True)
    for origem, destino in ARQUIVOS_COPIADOS:
        shutil.copyfile(os.path.join(RAIZ, origem), os.path.join(saida, destino))
        gravados.append(destino)

    with open(os.path.join(saida, "index.html"), "w", encoding="utf-8", newline="\n") as pagina:
        pagina.write(pagina_publicada())
    gravados.append("index.html")

    with zipfile.ZipFile(os.path.join(saida, "projeto.zip"), "w", zipfile.ZIP_DEFLATED) as pacote:
        for nome in arquivos_do_zip():
            pacote.write(os.path.join(RAIZ, nome), nome)
    gravados.append("projeto.zip")

    # Arquivo vazio que pede ao GitHub Pages para entregar os arquivos como estão.
    with open(os.path.join(saida, ".nojekyll"), "w", encoding="utf-8"):
        pass
    gravados.append(".nojekyll")
    return gravados


def pagina_publicada() -> str:
    """A página do jogo local com as trocas necessárias para rodar sem servidor."""
    with open(os.path.join(RAIZ, "interface_web", "static", "index.html"), encoding="utf-8") as arquivo:
        pagina = arquivo.read()
    for original, novo in TROCAS_NA_PAGINA:
        if pagina.count(original) != 1:
            # Se alguém mudar a página local, o site não pode ser publicado quebrado em silêncio.
            raise ValueError(f"trecho esperado não está (uma vez) em index.html: {original}")
        pagina = pagina.replace(original, novo)
    return pagina


def arquivos_do_zip() -> list[str]:
    """Nomes, com barra normal, dos arquivos de código e de dados que vão no projeto.zip."""
    nomes = []
    for pacote in PACOTES_NO_ZIP:
        for nome in sorted(os.listdir(os.path.join(RAIZ, pacote))):
            if nome.endswith(EXTENSOES_NO_ZIP):
                nomes.append(f"{pacote}/{nome}")
    return nomes


def main() -> None:
    """Monta o site na pasta dada na linha de comando (ou em _site) e lista o que gravou."""
    saida = sys.argv[1] if len(sys.argv) > 1 else PASTA_PADRAO
    for nome in montar(saida):
        print(f"{saida}/{nome}")


if __name__ == "__main__":
    main()
