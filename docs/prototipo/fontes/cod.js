/* ===== Trechos de referência em Python (escritos para o protótipo) ===== */
const COD = {
'algoritmos/ordenacao.py|bubble_sort': `def bubble_sort(vetor, chave):
    m = Metricas()
    for fim in range(len(vetor) - 1, 0, -1):
        trocou = False
        for i in range(fim):
            m.comparacoes += 1
            if chave(vetor[i]) > chave(vetor[i + 1]):
                vetor[i], vetor[i + 1] = vetor[i + 1], vetor[i]
                m.movimentacoes += 2
                trocou = True
        if not trocou:      # passada sem troca: já está em ordem
            break
    return m`,
'algoritmos/ordenacao.py|merge_sort': `def merge_sort(vetor, chave):
    m = Metricas()
    def ordenar(a):
        if len(a) <= 1:                 # caso-base
            return a
        meio = len(a) // 2
        esq, dir = ordenar(a[:meio]), ordenar(a[meio:])
        saida, i, j = [], 0, 0
        while i < len(esq) and j < len(dir):
            m.comparacoes += 1
            if chave(esq[i]) <= chave(dir[j]):   # <= mantém a estabilidade
                saida.append(esq[i]); i += 1
            else:
                saida.append(dir[j]); j += 1
            m.movimentacoes += 1
        saida += esq[i:] + dir[j:]
        return saida
    vetor[:] = ordenar(vetor)
    return m`,
'algoritmos/ordenacao.py|quick_sort': `def quick_sort(vetor, chave):
    m = Metricas()
    def ordenar(lo, hi):
        if lo >= hi:                    # caso-base
            return
        pivo = mediana_de_tres(vetor, lo, hi, chave, m)
        i = lo
        for j in range(lo, hi):
            m.comparacoes += 1
            if chave(vetor[j]) < chave(pivo):
                trocar(vetor, i, j, m); i += 1
        trocar(vetor, i, hi, m)         # pivô vai para o lugar final
        ordenar(lo, i - 1)
        ordenar(i + 1, hi)
    ordenar(0, len(vetor) - 1)
    return m`,
'algoritmos/ordenacao.py|primeira_inversao': `def primeira_inversao(vetor, chave):
    for i in range(len(vetor) - 1):
        if chave(vetor[i]) > chave(vetor[i + 1]):
            return i        # posição onde a ordem quebra
    return None             # está em ordem`,
'estruturas/fila.py|Fila.enqueue': `def enqueue(self, item):
    no = _No(item)
    if self._fim is None:       # fila vazia
        self._frente = no
    else:
        self._fim.proximo = no
    self._fim = no
    self._tamanho += 1`,
'estruturas/fila.py|Fila.dequeue': `def dequeue(self):
    if self._frente is None:
        raise EstruturaVaziaError("fila vazia")
    valor = self._frente.valor
    self._frente = self._frente.proximo
    if self._frente is None:    # saiu o último
        self._fim = None
    self._tamanho -= 1
    return valor`,
'estruturas/fila.py|Fila.frente': `def frente(self):
    if self._frente is None:
        raise EstruturaVaziaError("fila vazia")
    return self._frente.valor   # olha sem remover`,
'estruturas/pilha.py|Pilha.push': `def push(self, item):
    self._topo = _No(item, proximo=self._topo)
    self._tamanho += 1`,
'estruturas/pilha.py|Pilha.pop': `def pop(self):
    if self._topo is None:
        raise EstruturaVaziaError("pilha vazia")
    valor = self._topo.valor
    self._topo = self._topo.proximo
    self._tamanho -= 1
    return valor`,
'estruturas/pilha.py|Pilha.topo': `def topo(self):
    if self._topo is None:
        raise EstruturaVaziaError("pilha vazia")
    return self._topo.valor     # olha sem remover`,
'estruturas/lista_ligada.py|ListaDupla.inserir_fim': `def inserir_fim(self, item):
    no = _No(item, anterior=self._fim)
    if self._fim is None:       # lista vazia
        self._inicio = no
    else:
        self._fim.proximo = no
    self._fim = no
    self._tamanho += 1`,
'estruturas/lista_ligada.py|ListaDupla.fim': `def fim(self):
    if self._fim is None:
        raise EstruturaVaziaError("lista vazia")
    return self._fim.valor`,
'estruturas/avl.py|ArvoreAVL.inserir': `def _inserir(self, no, chave):
    if no is None:
        return _No(chave)
    if chave < no.chave:
        no.esq = self._inserir(no.esq, chave)
    elif chave > no.chave:
        no.dir = self._inserir(no.dir, chave)
    else:
        self._duplicada = True      # chave já existe
        return no
    no.altura = 1 + max(alt(no.esq), alt(no.dir))
    fb = alt(no.esq) - alt(no.dir)
    if fb > 1 and chave < no.esq.chave:     # esquerda-esquerda
        return self._rotacao_direita(no)
    if fb < -1 and chave > no.dir.chave:    # direita-direita
        return self._rotacao_esquerda(no)
    if fb > 1 and chave > no.esq.chave:     # esquerda-direita
        no.esq = self._rotacao_esquerda(no.esq)
        return self._rotacao_direita(no)
    if fb < -1 and chave < no.dir.chave:    # direita-esquerda
        no.dir = self._rotacao_direita(no.dir)
        return self._rotacao_esquerda(no)
    return no`,
'estruturas/avl.py|ArvoreAVL.buscar': `def buscar(self, chave):
    no = self._raiz
    while no is not None:
        if chave == no.chave:
            return True
        no = no.esq if chave < no.chave else no.dir
    return False`,
'estruturas/avl.py|ArvoreAVL._rotacao_direita': `def _rotacao_direita(self, y):
    x = y.esq
    y.esq = x.dir
    x.dir = y
    y.altura = 1 + max(alt(y.esq), alt(y.dir))
    x.altura = 1 + max(alt(x.esq), alt(x.dir))
    return x            # x sobe, y desce para a direita`,
'estruturas/avl.py|ArvoreAVL._rotacao_esquerda': `def _rotacao_esquerda(self, x):
    y = x.dir
    x.dir = y.esq
    y.esq = x
    x.altura = 1 + max(alt(x.esq), alt(x.dir))
    y.altura = 1 + max(alt(y.esq), alt(y.dir))
    return y            # y sobe, x desce para a esquerda`,
'jogo/regras_triagem.py|pode_custodiar': `def pode_custodiar(lista, evidencia):
    if evidencia.status != "CONFERIDA":
        return False, f"{evidencia.codigo} está DIVERGENTE."
    if not lista.esta_vazia():
        ultimo = lista.fim()
        if evidencia.ordem_custodia <= ultimo.ordem_custodia:
            return False, "a lista só aceita lacre crescente."
    return True, ""`,
'jogo/regras_triagem.py|pode_reter': `def pode_reter(pilha, evidencia):
    if len(pilha) >= CAPACIDADE_RETENCAO:
        return False, "a pilha de retenção está cheia."
    return True, ""`,
'jogo/regras_triagem.py|pode_descartar': `def pode_descartar(evidencia):
    if evidencia.status != "DIVERGENTE":
        return False, f"{evidencia.codigo} está CONFERIDA."
    return True, ""`,
'modelo/grafo.py|Grafo.vizinhos': `def vizinhos(self, vertice):
    # lista de adjacência: cada vértice guarda suas arestas
    return self._adjacencia[vertice]`,
'modelo/estado.py|Estado.chave': `def chave(self):
    return (self.posicao,
            tuple(sorted(self.pistas)),
            tuple(sorted(self.portas)),
            self.energia)`,
'jogo/regras_mapa.py|acoes_validas': `def acoes_validas(estado, grafo):
    if estado.energia < 1:
        return []
    acoes = []
    for aresta in grafo.vizinhos(estado.posicao):
        if aresta.porta is None or aresta.porta in estado.pistas:
            acoes.append(Acao(destino=aresta.destino))
    return acoes`,
'jogo/regras_mapa.py|aplicar': `def aplicar(estado, acao, grafo):
    aresta = grafo.aresta(estado.posicao, acao.destino)
    pistas = estado.pistas | grafo.pista_em(acao.destino)
    return Estado(posicao=acao.destino,
                  pistas=pistas,
                  portas=grafo.portas_abertas(pistas),
                  energia=estado.energia - aresta.custo)`,
'jogo/regras_mapa.py|explicar_bloqueio': `def explicar_bloqueio(estado, destino, grafo):
    aresta = grafo.aresta(estado.posicao, destino)
    if aresta is None:
        return "não existe passagem direta."
    if estado.energia < aresta.custo:
        return "energia insuficiente."
    if aresta.porta and aresta.porta not in estado.pistas:
        return f"a passagem exige a pista {aresta.porta}."
    return ""`,
'algoritmos/busca.py|bfs': `def bfs(inicial, eh_objetivo, sucessores, visitados):
    fila = Fila()
    fila.enqueue(inicial)
    visitados.inserir(inicial.chave())
    while not fila.esta_vazia():
        estado = fila.dequeue()             # o mais antigo sai primeiro
        if eh_objetivo(estado):
            return reconstruir(estado)
        for prox in sucessores(estado):
            if visitados.inserir(prox.chave()):   # False = já visto
                pai[prox.chave()] = estado.chave()
                fila.enqueue(prox)
    return None`,
'algoritmos/busca.py|dfs_recursiva': `def _dfs(estado):
    if eh_objetivo(estado):                 # caso-base: chegou
        return [estado]
    for prox in sucessores(estado):
        if visitados.inserir(prox.chave()): # False = já visto
            resto = _dfs(prox)              # chamada recursiva
            if resto is not None:
                return [estado] + resto     # retorno: achou
    return None                             # caso-base: sem saída`,
};
const NOTA = {
'algoritmos/ordenacao.py|bubble_sort': 'ordena comparando vizinhos', 'algoritmos/ordenacao.py|merge_sort': 'divide ao meio, ordena e intercala', 'algoritmos/ordenacao.py|quick_sort': 'separa em torno de um pivô',
'algoritmos/ordenacao.py|primeira_inversao': 'confere se o lote está na ordem da auditoria',
'estruturas/fila.py|Fila.enqueue': 'coloca no fim da fila', 'estruturas/fila.py|Fila.dequeue': 'tira da frente da fila', 'estruturas/fila.py|Fila.frente': 'olha a frente sem tirar',
'estruturas/pilha.py|Pilha.push': 'coloca no topo', 'estruturas/pilha.py|Pilha.pop': 'tira do topo', 'estruturas/pilha.py|Pilha.topo': 'olha o topo sem tirar',
'estruturas/lista_ligada.py|ListaDupla.inserir_fim': 'liga um nó novo no fim', 'estruturas/lista_ligada.py|ListaDupla.fim': 'lê o último item',
'estruturas/avl.py|ArvoreAVL.inserir': 'insere a chave e rebalanceia', 'estruturas/avl.py|ArvoreAVL.buscar': 'procura a chave descendo a árvore',
'estruturas/avl.py|ArvoreAVL._rotacao_direita': 'gira para a direita', 'estruturas/avl.py|ArvoreAVL._rotacao_esquerda': 'gira para a esquerda',
'jogo/regras_triagem.py|pode_custodiar': 'regra: conferida e lacre crescente', 'jogo/regras_triagem.py|pode_reter': 'regra: pilha tem lugar?', 'jogo/regras_triagem.py|pode_descartar': 'regra: só divergente sai',
'modelo/grafo.py|Grafo.vizinhos': 'consulta a lista de adjacência', 'modelo/estado.py|Estado.chave': 'monta a chave única do estado',
'jogo/regras_mapa.py|acoes_validas': 'lista os movimentos permitidos', 'jogo/regras_mapa.py|aplicar': 'gera o novo estado', 'jogo/regras_mapa.py|explicar_bloqueio': 'diz por que o movimento foi recusado',
'algoritmos/busca.py|bfs': 'busca em largura, com fila', 'algoritmos/busca.py|dfs_recursiva': 'busca em profundidade, recursiva',
};

