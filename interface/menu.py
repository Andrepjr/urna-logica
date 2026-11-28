"""Leitura e validação de entrada e as telas de cada fase.

Este módulo e o `main.py` são os únicos lugares com `print` e `input`.
As regras ficam em `jogo/`; aqui só se pergunta, chama e mostra.
"""

from algoritmos.busca import SemControle
from dados.carregador import carregar_mapa, carregar_triagem
from estruturas.avl import ArvoreAVL
from interface import render
from jogo.fase1 import (
    ALGORITMOS,
    CRITERIOS,
    descrever_inversao,
    ordenar_lote,
    preparar_lote,
)
from jogo.fase2 import ACEITAR, DESCARTAR, RECUPERAR, RETER, Triagem
from jogo.fase3 import ALGORITMOS_DE_BUSCA, ExploracaoDoMapa, resolver
from jogo.fase4 import CofreDosEstados
from jogo.progresso import NOMES_DAS_FASES, Progresso

ABERTURA_FASE1 = """\
Alerta: o arquivo de registros chegou fora de ordem.
A sequência original foi perdida.
Antes de investigar, precisamos organizar os dados sem perder nenhum registro.

Regra da auditoria: o lote só é aceito quando os registros estiverem
ordenados por zona, depois por seção e, em caso de empate, por horário.
Escolha o critério e o algoritmo; o jogo confere o resultado."""

ABERTURA_FASE2 = """\
Os registros foram organizados.
Agora precisamos movimentar as evidências sem quebrar a sequência de processamento.
Atenção: algumas ações podem ser desfeitas; outras obedecem à ordem de chegada.

Objetivo: esvaziar a fila e a pilha, deixando todas as evidências CONFERIDAS
na lista de custódia. Regras:
- a custódia só aceita evidência CONFERIDA com lacre maior que o da última;
- a pilha de retenção guarda no máximo 2 evidências, e só o topo sai;
- só evidência DIVERGENTE pode ser descartada;
- a fila entrega sempre a evidência da frente."""

ABERTURA_FASE3 = """\
As evidências estão organizadas, mas a trilha entre os locais foi fragmentada.
Há caminhos alternativos, conexões interrompidas e passagens que dependem de
pistas já coletadas. Reconstrua a rota sem se perder no mapa.

Objetivo: sair da Central de Auditoria e chegar ao Centro de Validação. Regras:
- cada movimento gasta 1 de energia, e ela não se recupera;
- uma passagem com porta só abre para quem já coletou a pista indicada;
- a pista é coletada ao entrar no local que a guarda."""

ABERTURA_FASE4 = """\
O sistema está explorando caminhos repetidos.
Para não investigar a mesma configuração indefinidamente, precisamos
reconhecer estados já visitados.
O cofre só abre quando a memória do sistema estiver organizada.

Um estado é formado por posição, pistas coletadas, portas liberadas e energia.
Para cada par, diga se as duas configurações são o mesmo estado. Depois da
resposta, as duas chaves são inseridas na árvore AVL do cofre: se forem o
mesmo estado, a segunda é recusada como duplicata."""

ABERTURA_RESOLVER = """\
O solver procura sozinho um caminho da Central de Auditoria ao Centro de
Validação, usando as mesmas regras do modo manual. Cada estado visitado
entra em uma árvore AVL, que barra as configurações repetidas.
- BFS (fila): explora por camadas e acha o caminho com menos movimentos.
- DFS (pilha ou recursão): vai fundo primeiro e para na primeira solução."""

INSTRUCOES = """\
Você é Analista de Integridade de Dados da Comissão Independente de
Verificação de Verídia, uma cidade fictícia. Uma falha de sincronização
embaralhou registros e espalhou evidências. Sua missão é recuperar os selos
de auditoria, um por fase. Nada aqui se refere a eleições reais.

Como jogar
- Digite o número da opção e tecle Enter.
- Cada fase pode ser reiniciada sem perder os selos das outras.
- A seed da partida aparece em todas as telas: a mesma seed repete os
  mesmos dados.

Fase 1 - O Arquivo Embaralhado
  Um lote de 12 registros chega fora de ordem. Escolha um critério de
  ordenação e um algoritmo (Bubble, Merge ou Quick Sort). O lote é aceito
  quando fica ordenado por zona, depois seção, depois horário, sem perder
  nem duplicar registro. Se for recusado, o jogo mostra o primeiro ponto
  fora de ordem.

Fase 2 - A Central de Triagem
  Seis evidências esperam em uma fila. Leve todas as CONFERIDAS para a
  lista de custódia em ordem crescente de lacre. Você pode consultar a
  frente da fila, aceitar, reter em uma pilha de 2 lugares, recuperar o
  topo da pilha e descartar as DIVERGENTES. Toda ação válida pode ser
  desfeita. Uma jogada recusada não altera nada e o jogo diz o motivo.

Fase 3 - O Mapa das Seções
  Saia da Central de Auditoria e chegue ao Centro de Validação. Cada
  movimento gasta 1 de energia. Algumas passagens têm porta e só abrem
  depois que você coleta a pista certa, entrando no local que a guarda.
  O caminho mais curto no desenho pode estar bloqueado. Dá para desfazer
  movimentos e reiniciar a fase.

Fase 4 - O Cofre dos Estados
  O jogo mostra pares de configurações do mapa e pergunta se são o mesmo
  estado. Um estado é posição, pistas, portas e energia; o caminho que
  levou até ele não conta. Acerte os três pares para abrir o cofre.

Resolver
  No menu inicial, Resolver roda o solver no mapa da Fase 3 com BFS ou DFS
  e mostra o caminho, o custo, os estados explorados e o tempo."""


def ler_opcao(pergunta: str, validas: list[str]) -> str:
    """Pergunta até receber uma das opções válidas (em minúsculas) e a devolve."""
    while True:
        resposta = input(pergunta).strip().lower()
        if resposta in validas:
            return resposta
        print(f"Opção inválida. Digite uma destas: {', '.join(validas)}.")


def ler_inteiro(pergunta: str, minimo: int, maximo: int, padrao: int) -> int:
    """Pergunta até receber um inteiro entre minimo e maximo; Enter devolve o padrão."""
    while True:
        resposta = input(pergunta).strip()
        if resposta == "":
            return padrao
        if resposta.isdigit() and minimo <= int(resposta) <= maximo:
            return int(resposta)
        print(f"Valor inválido. Digite um número inteiro de {minimo} a {maximo}.")


def pausar() -> None:
    """Espera um Enter para o jogador ler a tela antes de seguir."""
    input("(Enter para continuar) ")


def escolher_item(titulo: str, nomes: list[str]) -> int:
    """Mostra uma lista numerada a partir de 1 e devolve o índice escolhido (a partir de 0)."""
    print(titulo)
    for numero, nome in enumerate(nomes, start=1):
        print(f"  {numero}. {nome}")
    validas = [str(numero) for numero in range(1, len(nomes) + 1)]
    return int(ler_opcao("> ", validas)) - 1


def mostrar_instrucoes() -> None:
    """Tela de instruções."""
    print(render.titulo("Instruções"))
    print(INSTRUCOES)
    pausar()


def mostrar_resultados(progresso: Progresso) -> None:
    """Tela de resultados: selos, reinícios e histórico de ações da partida."""
    print(render.titulo("Resultados"))
    print(render.cabecalho(progresso))
    print(render.desenhar_resultados(progresso))
    print(f"\nHistórico de ações ({progresso.tamanho_do_historico()}):")
    if progresso.tamanho_do_historico() == 0:
        print("  (nenhuma ação registrada)")
    for linha in progresso.historico():
        print(f"  {linha}")
    pausar()


def menu_jogar(progresso: Progresso) -> None:
    """Deixa o jogador escolher a fase que quer jogar."""
    fases = [(1, jogar_fase1), (2, jogar_fase2), (3, jogar_fase3), (4, jogar_fase4)]
    while True:
        print(render.titulo("Jogar"))
        print(render.cabecalho(progresso))
        for numero, _ in fases:
            marca = "selo conquistado" if progresso.tem_selo(numero) else "sem selo"
            print(f"  {numero}. Fase {numero} - {NOMES_DAS_FASES[numero - 1]} ({marca})")
        print("  0. Voltar")
        opcao = ler_opcao("> ", [str(numero) for numero, _ in fases] + ["0"])
        if opcao == "0":
            return
        for numero, jogar in fases:
            if opcao == str(numero):
                jogar(progresso)


def jogar_fase1(progresso: Progresso) -> None:
    """Tela da Fase 1: escolher critério e algoritmo e ver o veredito da auditoria."""
    lote = preparar_lote(progresso.seed)
    print(render.titulo("Fase 1 - O Arquivo Embaralhado"))
    print(ABERTURA_FASE1)
    while True:
        print()
        print(render.cabecalho(progresso))
        print("Lote embaralhado:")
        print(render.tabela_registros(lote))
        print("\n  1. Ordenar o lote")
        print("  2. Reiniciar a fase")
        print("  0. Voltar")
        opcao = ler_opcao("> ", ["1", "2", "0"])
        if opcao == "0":
            return
        if opcao == "2":
            lote = preparar_lote(progresso.seed)
            progresso.registrar_reinicio(1)
            print("Fase reiniciada: o lote voltou à ordem embaralhada da seed.")
            continue

        indice_criterio = escolher_item("Critério de ordenação:", [nome for nome, _ in CRITERIOS])
        indice_algoritmo = escolher_item("Algoritmo:", [nome for nome, _ in ALGORITMOS])
        resultado = ordenar_lote(lote, indice_criterio, indice_algoritmo)

        print("\nLote depois da ordenação:")
        print(render.tabela_registros(resultado.ordenado))
        print(render.linha_metricas(resultado, progresso.seed))
        veredito = "lote aceito" if resultado.aprovado else "lote recusado"
        progresso.registrar(1, f"{resultado.algoritmo}, critério '{resultado.criterio}': {veredito}")
        if resultado.aprovado:
            print("\nLote ACEITO pela auditoria: está em ordem e nenhum registro se perdeu.")
            if progresso.conceder_selo(1):
                print("Selo 1 conquistado!")
        elif not resultado.integro:
            print("\nLote RECUSADO: algum registro foi perdido ou duplicado.")
        else:
            print("\nLote RECUSADO. Primeiro ponto fora de ordem:")
            print("  " + descrever_inversao(resultado.ordenado, resultado.posicao_inversao))
        pausar()


def jogar_fase2(progresso: Progresso) -> None:
    """Tela da Fase 2: mover evidências entre fila, pilha e listas."""
    evidencias, capacidade = carregar_triagem()
    triagem = Triagem(evidencias, capacidade)
    acoes = {"2": ACEITAR, "3": RETER, "4": RECUPERAR, "5": DESCARTAR}
    print(render.titulo("Fase 2 - A Central de Triagem"))
    print(ABERTURA_FASE2)
    while True:
        print()
        print(render.cabecalho(progresso))
        print(render.desenhar_triagem(triagem))
        if triagem.venceu():
            print("\nCustódia completa e em ordem de lacre. Trilha de evidências organizada!")
            if progresso.conceder_selo(2):
                print("Selo 2 conquistado!")
            pausar()
            return
        if triagem.sem_saida():
            print("\nBeco sem saída: nenhuma movimentação é aceita agora.")
            print("Use Desfazer (6) para voltar uma ação ou Reiniciar (7).")
        print("\n  1. Consultar a frente da fila")
        print("  2. Aceitar    (frente da fila -> fim da custódia)")
        print("  3. Reter      (frente da fila -> pilha de retenção)")
        print("  4. Recuperar  (topo da pilha  -> fim da custódia)")
        print("  5. Descartar  (frente da fila -> descarte)")
        print("  6. Desfazer a última ação")
        print("  7. Reiniciar a fase")
        print("  0. Voltar")
        opcao = ler_opcao("> ", ["1", "2", "3", "4", "5", "6", "7", "0"])
        if opcao == "0":
            return
        if opcao == "1":
            _, mensagem = triagem.consultar()
            print(f"Consulta: {mensagem}.")
        elif opcao == "6":
            desfez, mensagem = triagem.desfazer()
            print(f"{mensagem[0].upper()}{mensagem[1:]}.")
            if desfez:
                progresso.registrar(2, mensagem)
        elif opcao == "7":
            triagem.reiniciar()
            progresso.registrar_reinicio(2)
            print("Fase reiniciada: todas as evidências voltaram para a fila.")
        else:
            executou, mensagem = triagem.executar(acoes[opcao])
            if executou:
                print(f"Movimento aceito: {mensagem}.")
                progresso.registrar(2, f"{acoes[opcao]} {triagem.historico.topo().evidencia.codigo}")
            else:
                print(f"Movimento recusado: {mensagem}.")


def jogar_fase3(progresso: Progresso) -> None:
    """Tela da Fase 3: andar pelo mapa, um movimento por vez."""
    mapa = carregar_mapa()
    exploracao = ExploracaoDoMapa(mapa)
    print(render.titulo("Fase 3 - O Mapa das Seções"))
    print(ABERTURA_FASE3)
    while True:
        print()
        print(render.cabecalho(progresso))
        print(render.desenhar_mapa(mapa, exploracao.estado))
        print(render.desenhar_estado(exploracao.estado))
        print("Trilha: " + render.desenhar_trilha(exploracao.caminho()))
        if exploracao.chegou():
            print(f"\nVocê chegou ao {mapa.grafo.nome(mapa.destino)} com as pistas exigidas.")
            print(f"Caminho de auditoria reconstruído com {exploracao.custo()} de energia.")
            if progresso.conceder_selo(3):
                print("Selo 3 conquistado!")
            pausar()
            return
        if exploracao.sem_saida():
            print("\nSem movimentos possíveis a partir daqui.")
            print("Use Desfazer (d) para voltar um movimento ou Reiniciar (r).")

        vizinhos = mapa.grafo.vizinhos(exploracao.estado.posicao)
        print("\nPara onde ir?")
        for numero, aresta in enumerate(vizinhos, start=1):
            porta = f"  (porta {aresta.porta})" if aresta.porta is not None else ""
            print(f"  {numero}. {aresta.destino} - {mapa.grafo.nome(aresta.destino)}{porta}")
        print("  d. Desfazer o último movimento")
        print("  r. Reiniciar a fase")
        print("  0. Voltar")
        numeros = [str(numero) for numero in range(1, len(vizinhos) + 1)]
        opcao = ler_opcao("> ", numeros + ["d", "r", "0"])
        if opcao == "0":
            return
        if opcao == "d":
            desfez, mensagem = exploracao.desfazer()
            print(f"{mensagem[0].upper()}{mensagem[1:]}.")
            if desfez:
                progresso.registrar(3, mensagem)
        elif opcao == "r":
            exploracao.reiniciar()
            progresso.registrar_reinicio(3)
            print("Fase reiniciada: você voltou ao início com a energia cheia.")
        else:
            destino = vizinhos[int(opcao) - 1].destino
            moveu, mensagem = exploracao.mover(destino)
            print(f"{mensagem[0].upper()}{mensagem[1:]}.")
            if moveu:
                progresso.registrar(3, f"mover para {destino}")


def jogar_fase4(progresso: Progresso) -> None:
    """Tela da Fase 4: dizer se duas configurações são o mesmo estado."""
    mapa = carregar_mapa()
    print(render.titulo("Fase 4 - O Cofre dos Estados"))
    print(ABERTURA_FASE4)
    while True:
        cofre = CofreDosEstados(mapa)
        while not cofre.terminou():
            par = cofre.par_atual()
            print()
            print(render.cabecalho(progresso))
            print(f"Par {cofre.indice + 1} de {len(cofre.pares)}")
            print(f"  Configuração 1: {par.primeira.descricao}")
            print(f"    {render.desenhar_estado(par.primeira.estado)}")
            print(f"  Configuração 2: {par.segunda.descricao}")
            print(f"    {render.desenhar_estado(par.segunda.estado)}")
            print("\nAs duas configurações são o mesmo estado?")
            print("  1. Sim, é o mesmo estado")
            print("  2. Não, são estados diferentes")
            print("  0. Voltar")
            opcao = ler_opcao("> ", ["1", "2", "0"])
            if opcao == "0":
                return
            veredito = cofre.responder(opcao == "1")

            print("Resposta certa." if veredito.acertou else "Resposta errada.")
            conclusao = "o mesmo estado" if veredito.sao_iguais else "estados diferentes"
            print(f"São {conclusao}: {veredito.explicacao}.")
            print(f"  Chave 1: {par.primeira.estado.chave()}")
            print(f"  Chave 2: {par.segunda.estado.chave()}")
            print(f"  Inserção da chave 1 na AVL: {_texto_da_insercao(veredito.primeira_inserida)}")
            print(f"  Inserção da chave 2 na AVL: {_texto_da_insercao(veredito.segunda_inserida)}")
            print("Cofre (árvore AVL) depois das inserções:")
            print(cofre.arvore.desenhar())
            print(render.desenhar_resumo_avl(cofre.arvore))
            progresso.registrar(4, f"par {cofre.indice}: resposta {'certa' if veredito.acertou else 'errada'}")
            pausar()

        if cofre.venceu():
            print("\nOs três pares foram reconhecidos. O Cofre dos Estados está organizado!")
            if progresso.conceder_selo(4):
                print("Selo 4 conquistado!")
            pausar()
            return
        print(f"\nVocê acertou {cofre.acertos} de {len(cofre.pares)} pares. O cofre continua fechado.")
        print("  1. Reiniciar a fase")
        print("  0. Voltar")
        if ler_opcao("> ", ["1", "0"]) == "0":
            return
        progresso.registrar_reinicio(4)


def resolver_mapa(progresso: Progresso) -> None:
    """Tela do Resolver: roda o solver no mapa de Verídia e mostra as métricas."""
    mapa = carregar_mapa()
    print(render.titulo("Resolver - solver do Mapa das Seções"))
    print(ABERTURA_RESOLVER)
    while True:
        print()
        print(render.cabecalho(progresso))
        print(f"Mapa: {mapa.nome} | início {mapa.inicio} | destino {mapa.destino}"
              f" | energia {mapa.energia_inicial}")
        for numero, (nome, _) in enumerate(ALGORITMOS_DE_BUSCA, start=1):
            print(f"  {numero}. Resolver com {nome}")
        print("  0. Voltar")
        numeros = [str(numero) for numero in range(1, len(ALGORITMOS_DE_BUSCA) + 1)]
        opcao = ler_opcao("> ", numeros + ["0"])
        if opcao == "0":
            return
        indice = int(opcao) - 1
        nome = ALGORITMOS_DE_BUSCA[indice][0]

        visitados = ArvoreAVL()
        resultado = resolver(mapa, indice, visitados)
        print()
        print(render.desenhar_resultado_busca(nome, resultado))
        print(render.desenhar_resumo_avl(visitados))

        sem_controle = resolver(mapa, indice, SemControle())
        print(f"Sem o controle de visitados, a mesma busca expandiria "
              f"{sem_controle.estados_expandidos} estados em vez de {resultado.estados_expandidos}.")
        progresso.registrar(3, f"solver {nome}: {resultado.estados_expandidos} estados expandidos")
        pausar()


def _texto_da_insercao(inserida: bool) -> str:
    """Descreve o que a AVL respondeu a uma inserção."""
    if inserida:
        return "aceita (chave nova)"
    return "recusada (chave duplicada)"
