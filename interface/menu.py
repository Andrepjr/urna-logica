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
    ResultadoOrdenacao,
    descrever_inversao,
    ordenar_lote,
    preparar_lote,
)
from jogo.fase2 import ACEITAR, DESCARTAR, RECUPERAR, RETER, Triagem
from jogo.fase3 import ALGORITMOS_DE_BUSCA, ExploracaoDoMapa, resolver
from jogo.fase4 import CofreDosEstados
from jogo.fase5 import (
    AuditoriaFinal,
    comparar_buscas,
    limite_de_estados,
    preparar_cenario_grande,
)
from jogo.progresso import NOMES_DAS_FASES, Progresso

MAIOR_SEED = 999999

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

ABERTURA_FASE5 = """\
Todos os selos foram recuperados.
Agora é preciso reconstruir a trilha completa, conferir as evidências e
demonstrar que o resultado do jogo decorre das regras e não de uma resposta
pré-programada.

Faça as três etapas, em qualquer ordem, e emita o relatório de encerramento:
ordenar um lote, processar as evidências na triagem e chegar ao Centro de
Validação (por conta própria ou pedindo o caminho ao solver). O relatório
aplica as regras a tudo o que foi feito e diz se a trilha é consistente."""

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

Fase 5 - A Auditoria Final
  Junta tudo em uma partida: ordenar um lote, processar as evidências e
  chegar ao Centro de Validação, a pé ou com o solver. O relatório de
  encerramento confere cada etapa pelas regras. Também dá para comparar
  BFS e DFS em dois cenários e ver a árvore de busca.

Resolver
  No menu inicial, Resolver roda o solver no mapa da Fase 3 com BFS ou DFS
  e mostra o caminho, o custo, os estados explorados e o tempo.

Cofre de Verificação
  Abre quando os cinco selos estiverem reunidos."""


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
        try:
            valor = int(resposta)
        except ValueError:
            valor = None        # "abc", "1.5", "²": nada disso é um inteiro
        if valor is not None and minimo <= valor <= maximo:
            return valor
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
    print("Cofre de Verificação: " + ("ABERTO" if progresso.cofre_aberto() else "fechado"))
    print(f"\nHistórico de ações ({progresso.tamanho_do_historico()}):")
    if progresso.tamanho_do_historico() == 0:
        print("  (nenhuma ação registrada)")
    for linha in progresso.historico():
        print(f"  {linha}")
    pausar()


def menu_jogar(progresso: Progresso) -> None:
    """Deixa o jogador escolher a fase que quer jogar."""
    fases = [(1, jogar_fase1), (2, jogar_fase2), (3, jogar_fase3), (4, jogar_fase4),
             (5, jogar_fase5)]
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

        indice_criterio, indice_algoritmo = escolher_criterio_e_algoritmo()
        resultado = ordenar_lote(lote, indice_criterio, indice_algoritmo)
        mostrar_ordenacao(resultado, progresso.seed, progresso, 1)
        if resultado.aprovado and progresso.conceder_selo(1):
            print("Selo 1 conquistado!")
        pausar()


def jogar_fase2(progresso: Progresso) -> None:
    """Tela da Fase 2: mover evidências entre fila, pilha e listas."""
    evidencias, capacidade = carregar_triagem()
    triagem = Triagem(evidencias, capacidade)
    print(render.titulo("Fase 2 - A Central de Triagem"))
    print(ABERTURA_FASE2)
    laco_da_triagem(triagem, progresso, 2)
    if triagem.venceu():
        if progresso.conceder_selo(2):
            print("Selo 2 conquistado!")
        pausar()


def jogar_fase3(progresso: Progresso) -> None:
    """Tela da Fase 3: andar pelo mapa, um movimento por vez."""
    exploracao = ExploracaoDoMapa(carregar_mapa())
    print(render.titulo("Fase 3 - O Mapa das Seções"))
    print(ABERTURA_FASE3)
    laco_do_mapa(exploracao, progresso, 3)
    if exploracao.chegou():
        if progresso.conceder_selo(3):
            print("Selo 3 conquistado!")
        pausar()


def escolher_criterio_e_algoritmo() -> tuple[int, int]:
    """Pergunta o critério de ordenação e o algoritmo; devolve os dois índices."""
    indice_criterio = escolher_item("Critério de ordenação:", [nome for nome, _ in CRITERIOS])
    indice_algoritmo = escolher_item("Algoritmo:", [nome for nome, _ in ALGORITMOS])
    return indice_criterio, indice_algoritmo


def mostrar_ordenacao(resultado: ResultadoOrdenacao, seed: int, progresso: Progresso,
                      fase: int) -> None:
    """Mostra o lote ordenado, as métricas e o veredito das regras R1.1 e R1.2."""
    print("\nLote depois da ordenação:")
    print(render.tabela_registros(resultado.ordenado))
    print(render.linha_metricas(resultado, seed))
    veredito = "lote aceito" if resultado.aprovado else "lote recusado"
    progresso.registrar(fase, f"{resultado.algoritmo}, critério '{resultado.criterio}': {veredito}")
    if resultado.aprovado:
        print("\nLote ACEITO pela auditoria: está em ordem e nenhum registro se perdeu.")
    elif not resultado.integro:
        print("\nLote RECUSADO: algum registro foi perdido ou duplicado.")
    else:
        print("\nLote RECUSADO. Primeiro ponto fora de ordem:")
        print("  " + descrever_inversao(resultado.ordenado, resultado.posicao_inversao))


def laco_da_triagem(triagem: Triagem, progresso: Progresso, fase: int) -> None:
    """Laço de jogadas da triagem; termina na vitória ou quando o jogador escolhe Voltar."""
    acoes = {"2": ACEITAR, "3": RETER, "4": RECUPERAR, "5": DESCARTAR}
    while True:
        print()
        print(render.cabecalho(progresso))
        print(render.desenhar_triagem(triagem))
        if triagem.venceu():
            print("\nCustódia completa e em ordem de lacre. Trilha de evidências organizada!")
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
        print("  7. Reiniciar a triagem")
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
                progresso.registrar(fase, mensagem)
        elif opcao == "7":
            triagem.reiniciar()
            progresso.registrar_reinicio(fase)
            print("Triagem reiniciada: todas as evidências voltaram para a fila.")
        else:
            executou, mensagem = triagem.executar(acoes[opcao])
            if executou:
                print(f"Movimento aceito: {mensagem}.")
                progresso.registrar(fase, f"{acoes[opcao]} {triagem.historico.topo().evidencia.codigo}")
            else:
                print(f"Movimento recusado: {mensagem}.")


def laco_do_mapa(exploracao: ExploracaoDoMapa, progresso: Progresso, fase: int) -> None:
    """Laço de movimentos no mapa; termina na chegada ou quando o jogador escolhe Voltar."""
    mapa = exploracao.mapa
    while True:
        print()
        print(render.cabecalho(progresso))
        print(render.desenhar_mapa(mapa, exploracao.estado))
        print(render.desenhar_estado(exploracao.estado))
        print("Trilha: " + render.desenhar_trilha(exploracao.caminho()))
        if exploracao.chegou():
            print(f"\nVocê chegou ao {mapa.grafo.nome(mapa.destino)} com as pistas exigidas.")
            print(f"Caminho de auditoria reconstruído com {exploracao.custo()} de energia.")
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
        print("  r. Reiniciar o percurso")
        print("  0. Voltar")
        numeros = [str(numero) for numero in range(1, len(vizinhos) + 1)]
        opcao = ler_opcao("> ", numeros + ["d", "r", "0"])
        if opcao == "0":
            return
        if opcao == "d":
            desfez, mensagem = exploracao.desfazer()
            print(f"{mensagem[0].upper()}{mensagem[1:]}.")
            if desfez:
                progresso.registrar(fase, mensagem)
        elif opcao == "r":
            exploracao.reiniciar()
            progresso.registrar_reinicio(fase)
            print("Percurso reiniciado: você voltou ao início com a energia cheia.")
        else:
            destino = vizinhos[int(opcao) - 1].destino
            moveu, mensagem = exploracao.mover(destino)
            print(f"{mensagem[0].upper()}{mensagem[1:]}.")
            if moveu:
                progresso.registrar(fase, f"mover para {destino}")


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


def jogar_fase5(progresso: Progresso) -> None:
    """Tela da Fase 5: as três etapas da auditoria, o relatório e as comparações."""
    mapa = carregar_mapa()
    print(render.titulo("Fase 5 - A Auditoria Final"))
    print(ABERTURA_FASE5)
    auditoria = nova_auditoria(progresso)
    while True:
        print()
        print(render.cabecalho(progresso))
        print(f"Lote da auditoria: seed {auditoria.seed_do_lote}")
        print(f"  1. Ordenar o lote de registros          [{_situacao(auditoria.lote_aceito())}]")
        print(f"  2. Processar as evidências na triagem   [{_situacao(auditoria.custodia_completa())}]")
        print(f"  3. Percorrer o mapa manualmente         [{_situacao(auditoria.caminho_registrado())}]")
        print("  4. Pedir o caminho ao solver")
        print("  5. Emitir o relatório de encerramento")
        print("  6. Comparar BFS e DFS em dois cenários")
        print("  7. Ver a árvore de busca do solver")
        print("  8. Reiniciar a fase com outro lote")
        print("  0. Voltar")
        opcao = ler_opcao("> ", ["1", "2", "3", "4", "5", "6", "7", "8", "0"])
        if opcao == "0":
            return
        if opcao == "1":
            print("Lote embaralhado:")
            print(render.tabela_registros(auditoria.lote))
            indice_criterio, indice_algoritmo = escolher_criterio_e_algoritmo()
            resultado = auditoria.ordenar(indice_criterio, indice_algoritmo)
            mostrar_ordenacao(resultado, auditoria.seed_do_lote, progresso, 5)
        elif opcao == "2":
            laco_da_triagem(auditoria.triagem, progresso, 5)
        elif opcao == "3":
            if auditoria.exploracao.chegou():
                auditoria.exploracao.reiniciar()
            laco_do_mapa(auditoria.exploracao, progresso, 5)
            if auditoria.exploracao.chegou():
                validacao = auditoria.registrar_caminho_manual()
                if validacao.movimentos_a_mais == 0:
                    print(f"A BFS confirma: seu caminho tem o custo mínimo ({validacao.custo_minimo}).")
                else:
                    print(f"A BFS encontrou um caminho de custo {validacao.custo_minimo}; o seu custou "
                          f"{validacao.custo_do_jogador}: {validacao.movimentos_a_mais} movimento(s) a mais.")
        elif opcao == "4":
            indice = escolher_item("Busca:", [nome for nome, _ in ALGORITMOS_DE_BUSCA])
            resultado = auditoria.pedir_caminho_ao_solver(indice)
            print()
            print(render.desenhar_resultado_busca(ALGORITMOS_DE_BUSCA[indice][0], resultado))
            progresso.registrar(5, f"solver {ALGORITMOS_DE_BUSCA[indice][0]}: caminho pedido")
        elif opcao == "5":
            relatorio = auditoria.relatorio()
            print()
            print(render.desenhar_relatorio(relatorio))
            progresso.registrar(5, "relatório emitido: trilha "
                                + ("consistente" if relatorio.consistente else "inconsistente"))
            if relatorio.consistente:
                if progresso.conceder_selo(5):
                    print("Selo 5 conquistado!")
                if progresso.cofre_aberto():
                    print("Os cinco selos estão reunidos: o Cofre de Verificação está ABERTO.")
                    print("A apuração simulada de Verídia pôde ser reconstruída. Fim da auditoria!")
                else:
                    print(f"Faltam {5 - progresso.total_de_selos()} selo(s) para abrir o Cofre de Verificação.")
        elif opcao == "6":
            mostrar_comparacao(progresso)
        elif opcao == "7":
            indice = escolher_item("Busca:", [nome for nome, _ in ALGORITMOS_DE_BUSCA])
            resultado = resolver(mapa, indice, ArvoreAVL())
            print(f"\nÁrvore de busca da {ALGORITMOS_DE_BUSCA[indice][0]} no {mapa.nome}")
            print("(posição/energia+pistas; * = caminho encontrado)")
            print(render.desenhar_arvore_de_busca(resultado))
        else:
            progresso.registrar_reinicio(5)
            auditoria = nova_auditoria(progresso)
            continue
        pausar()


def nova_auditoria(progresso: Progresso) -> AuditoriaFinal:
    """Pergunta a seed do lote e monta uma auditoria nova com os dados das outras fases."""
    seed_do_lote = ler_inteiro(
        f"\nSeed do lote a auditar, de 0 a {MAIOR_SEED} (Enter para {progresso.seed}): ",
        0, MAIOR_SEED, progresso.seed,
    )
    evidencias, capacidade = carregar_triagem()
    return AuditoriaFinal(seed_do_lote, carregar_mapa(), evidencias, capacidade)


def mostrar_comparacao(progresso: Progresso) -> None:
    """Roda BFS e DFS no mapa de Verídia e em um mapa gerado e mostra a tabela ordenada."""
    pequeno = carregar_mapa()
    grande = preparar_cenario_grande(progresso.seed)
    cenarios = [("pequeno (9 locais)", pequeno), ("grande (16 locais)", grande)]
    print("\nComparação BFS x DFS, ordenada por estados expandidos (Merge Sort próprio)")
    print(render.tabela_comparacao(comparar_buscas(cenarios)))
    print(f"Cenário pequeno: {pequeno.nome}, energia {pequeno.energia_inicial}; "
          f"até {limite_de_estados(pequeno)} estados possíveis.")
    print(f"Cenário grande: gerado com a seed {progresso.seed}, energia {grande.energia_inicial}; "
          f"até {limite_de_estados(grande)} estados possíveis.")
    print("Limite = vértices x 2^pistas x (energia + 1): cada pista nova dobra o espaço de busca.")
    progresso.registrar(5, "comparação BFS x DFS em dois cenários")


def _situacao(concluida: bool) -> str:
    """Texto curto para a situação de uma etapa da auditoria."""
    if concluida:
        return "concluída"
    return "pendente"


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
