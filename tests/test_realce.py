"""Testes de interface_web/realce.py: as cores nunca podem alterar o código mostrado."""

import os
import unittest

from interface_web import api, realce

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTAS_COM_CODIGO = ("estruturas", "algoritmos", "modelo", "jogo", "interface", "interface_web",
                     "dados", "metricas", "tests")

EXEMPLO = '''\
def somar(self, valores: list) -> int:
    """Soma os valores.

    Segunda linha da docstring.
    """
    total = 0  # começa do zero
    for valor in valores:
        total += int(valor)
    if total > 10 and True:
        raise ValueError(
            "soma grande demais"
        )
    return self.ajustar(total)
'''


def tipo_de(pedacos: list, texto: str) -> str:
    """Tipo do primeiro pedaço da linha cujo texto é exatamente `texto`."""
    for pedaco, tipo in pedacos:
        if pedaco == texto:
            return tipo
    raise AssertionError(f"pedaço {texto!r} não encontrado em {pedacos!r}")


class TestColorir(unittest.TestCase):

    def setUp(self):
        self.linhas = realce.colorir(EXEMPLO)

    def test_os_pedacos_refazem_cada_linha(self):
        originais = EXEMPLO.splitlines()
        self.assertEqual(len(self.linhas), len(originais))
        for original, pedacos in zip(originais, self.linhas):
            self.assertEqual("".join(texto for texto, _ in pedacos), original)

    def test_palavras_chave_e_constantes(self):
        self.assertEqual(tipo_de(self.linhas[0], "def"), realce.PALAVRA_CHAVE)
        self.assertEqual(tipo_de(self.linhas[6], "for"), realce.PALAVRA_CHAVE)
        self.assertEqual(tipo_de(self.linhas[6], "in"), realce.PALAVRA_CHAVE)
        self.assertEqual(tipo_de(self.linhas[12], "return"), realce.PALAVRA_CHAVE)
        self.assertEqual(tipo_de(self.linhas[8], "True"), realce.CONSTANTE)

    def test_nome_definido_chamada_embutida_e_self(self):
        self.assertEqual(tipo_de(self.linhas[0], "somar"), realce.DEFINICAO)
        self.assertEqual(tipo_de(self.linhas[0], "self"), realce.PROPRIO)
        self.assertEqual(tipo_de(self.linhas[0], "list"), realce.EMBUTIDA)
        self.assertEqual(tipo_de(self.linhas[7], "int"), realce.EMBUTIDA)
        self.assertEqual(tipo_de(self.linhas[9], "ValueError"), realce.EMBUTIDA)
        self.assertEqual(tipo_de(self.linhas[12], "ajustar"), realce.CHAMADA)

    def test_nome_comum_fica_sem_tipo(self):
        self.assertEqual(tipo_de(self.linhas[7], "valor"), realce.SEM_TIPO)

    def test_numero_operador_e_comentario(self):
        self.assertEqual(tipo_de(self.linhas[5], "0"), realce.NUMERO)
        self.assertEqual(tipo_de(self.linhas[5], "="), realce.OPERADOR)
        self.assertEqual(tipo_de(self.linhas[5], "# começa do zero"), realce.COMENTARIO)

    def test_docstring_de_varias_linhas_e_marcada_em_todas(self):
        for numero in (1, 3, 4):
            tipos = [tipo for texto, tipo in self.linhas[numero] if texto.strip()]
            self.assertEqual(tipos, [realce.DOCSTRING])
        self.assertEqual(self.linhas[2], [])        # a linha vazia dentro da docstring

    def test_texto_dentro_de_parenteses_nao_e_docstring(self):
        self.assertEqual(tipo_de(self.linhas[10], '"soma grande demais"'), realce.TEXTO)

    def test_atributo_com_nome_de_funcao_embutida_nao_e_embutida(self):
        pedacos = realce.colorir("x = lista.format(1)\n")[0]
        self.assertEqual(tipo_de(pedacos, "format"), realce.CHAMADA)

    def test_texto_com_f_refaz_a_linha(self):
        linha = 'mensagem = f"{nome!r} tem {len(itens):>3} itens e {{chaves}}"'
        pedacos = realce.colorir(linha + "\n")[0]
        self.assertEqual("".join(texto for texto, _ in pedacos), linha)
        self.assertEqual(tipo_de(pedacos, "len"), realce.EMBUTIDA)


class TestEntradasEstranhas(unittest.TestCase):

    def test_fonte_vazia(self):
        self.assertEqual(realce.colorir(""), [])

    def test_codigo_que_nao_e_python_volta_sem_cor_e_sem_alteracao(self):
        for fonte in ("def (:\n  x = '''sem fim\n", "    recuo\n  errado\n", "x = (1,\n"):
            with self.subTest(fonte=fonte):
                linhas = realce.colorir(fonte)
                self.assertEqual(["".join(texto for texto, _ in pedacos) for pedacos in linhas],
                                 fonte.splitlines())

    def test_marca_fora_do_esperado_devolve_a_linha_inteira(self):
        self.assertEqual(realce._pedacos_da_linha("abc", [(1, 9, realce.TEXTO)]), [["abc", realce.SEM_TIPO]])
        self.assertEqual(realce._pedacos_da_linha("abc", [(0, 2, realce.TEXTO), (1, 3, realce.NUMERO)]),
                         [["abc", realce.SEM_TIPO]])


class TestProjetoInteiro(unittest.TestCase):

    def test_todo_arquivo_do_projeto_e_refeito_linha_a_linha(self):
        """A garantia que importa: com cor ou sem cor, o texto mostrado é o do arquivo."""
        arquivos = [os.path.join(RAIZ, "main.py")]
        for pasta in PASTAS_COM_CODIGO:
            for nome in sorted(os.listdir(os.path.join(RAIZ, pasta))):
                if nome.endswith(".py"):
                    arquivos.append(os.path.join(RAIZ, pasta, nome))
        self.assertGreater(len(arquivos), 40)
        for caminho in arquivos:
            with self.subTest(arquivo=os.path.relpath(caminho, RAIZ)):
                with open(caminho, encoding="utf-8") as arquivo:
                    fonte = arquivo.read()
                refeito = ["".join(texto for texto, _ in pedacos) for pedacos in realce.colorir(fonte)]
                self.assertEqual(refeito, fonte.splitlines())
                if fonte.strip():
                    tipos = {tipo for pedacos in realce.colorir(fonte) for _, tipo in pedacos}
                    self.assertGreater(len(tipos), 1)       # o arquivo foi lido como Python

    def test_a_api_entrega_as_cores_junto_com_as_linhas(self):
        fonte = api.ler_fonte("algoritmos/ordenacao.py", "bubble_sort")
        self.assertEqual(len(fonte["cores"]), len(fonte["linhas"]))
        for linha, pedacos in zip(fonte["linhas"], fonte["cores"]):
            self.assertEqual("".join(texto for texto, _ in pedacos), linha)
        self.assertEqual(tipo_de(fonte["cores"][0], "def"), realce.PALAVRA_CHAVE)
        self.assertEqual(tipo_de(fonte["cores"][0], "bubble_sort"), realce.DEFINICAO)

    def test_metodo_de_classe_tambem_vem_colorido(self):
        fonte = api.ler_fonte("estruturas/pilha.py", "Pilha.push")
        self.assertEqual(tipo_de(fonte["cores"][0], "push"), realce.DEFINICAO)
        self.assertEqual(tipo_de(fonte["cores"][0], "self"), realce.PROPRIO)


if __name__ == "__main__":
    unittest.main()
