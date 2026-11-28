# EP Urna Lógica — Arquitetura e Regras

Especificação de trabalho do projeto. Versão de 28/11/2026. O enunciado original está em `docs/enunciado.pdf` e prevalece em caso de conflito.

## 1. Decisões de base

Python 3.11+ só com biblioteca padrão, interface textual, e um único motor de regras usado tanto pelo jogador quanto pelo solver.

- **Sem dependências externas.** A professora roda com `python main.py`. Testes em `unittest`.
- **Interface textual.** Menus numerados, uma ação por vez, estado redesenhado após cada ação.
- **Um motor de regras.** As funções `acoes_validas(estado)` e `aplicar(estado, acao)` são as únicas portas de entrada. O modo manual e o solver chamam as mesmas funções.
- **Estruturas próprias.** Pilha, fila, lista ligada e AVL escritas do zero. Nada de `collections.deque`, `heapq`, `sorted()` ou `list.sort()` dentro do jogo; `sorted()` só aparece nos testes, como gabarito.
- **Seed em tudo.** Toda geração usa `random.Random(seed)` próprio, nunca o `random` global, e a seed aparece na tela e no log.
- **Estado imutável.** `Estado` é um objeto congelado; cada ação devolve um estado novo. Isso simplifica undo, comparação e a chave da AVL.

## 2. Arquitetura de módulos

Cinco camadas, e a dependência só desce: interface → jogo → algoritmos → estruturas e modelo. Nenhuma estrutura de dados conhece o jogo, então cada uma é testável sozinha.

```text
urna_logica/
├── main.py                  # ponto de entrada: menu Jogar / Resolver / Instruções / Resultados / Sair
├── estruturas/
│   ├── erros.py             # EstruturaVaziaError
│   ├── pilha.py             # Pilha (LIFO) sobre nós encadeados
│   ├── fila.py              # Fila (FIFO) sobre nós encadeados
│   ├── lista_ligada.py      # ListaDupla
│   └── avl.py               # ArvoreAVL + contadores de rotação
├── modelo/
│   ├── registro.py          # Registro, validação de id único
│   ├── evidencia.py         # Evidencia (Fase 2)
│   ├── grafo.py             # Grafo por lista de adjacência, Aresta com porta e custo
│   └── estado.py            # Estado, chave canônica
├── algoritmos/
│   ├── ordenacao.py         # bubble_sort, merge_sort, quick_sort + Metricas
│   └── busca.py             # bfs, dfs_recursiva, dfs_iterativa + ResultadoBusca
├── jogo/
│   ├── regras_triagem.py    # validadores da Fase 2
│   ├── regras_mapa.py       # acoes_validas / aplicar da Fase 3
│   ├── fase1.py ... fase5.py
│   └── progresso.py         # selos, reinício de fase, histórico
├── interface/
│   ├── menu.py              # leitura e validação de entrada
│   └── render.py            # desenho de fila, pilha, lista, mapa, AVL em texto
├── dados/
│   ├── gerador.py           # registros e mapas a partir de seed
│   ├── triagem.json         # evidências da Fase 2
│   └── mapa_veridia.json    # mapa final da Fase 3
├── metricas/
│   └── benchmark.py         # roda os experimentos e grava CSV
├── tests/                   # um arquivo de teste por módulo + integração
└── docs/
    ├── arquitetura.md
    ├── enunciado.pdf
    └── log_iag.md           # registro das interações com IA
```

## 3. Modelo de dados

Cinco tipos, todos `dataclass`. `Estado` é o que o solver explora e que a AVL indexa.

```python
@dataclass(frozen=True)
class Registro:
    id_registro: str      # "VR-0081", único
    zona: int
    secao: int
    opcao: int            # código fictício
    timestamp: str        # "18:42:10" (HH:MM:SS compara certo como string)
    status: str           # PENDENTE | CONFERIDO | DIVERGENTE

@dataclass(frozen=True)
class Evidencia:
    codigo: str           # "E1"
    status: str           # CONFERIDA | DIVERGENTE
    ordem_custodia: int   # número do lacre; 0 se divergente

@dataclass(frozen=True)
class Aresta:
    destino: str
    custo: int = 1
    porta: str | None = None   # pista exigida para atravessar

@dataclass(frozen=True)
class Estado:
    posicao: str
    pistas: frozenset[str]
    portas: frozenset[str]     # portas já liberadas
    energia: int

    def chave(self) -> tuple:
        return (self.posicao, tuple(sorted(self.pistas)),
                tuple(sorted(self.portas)), self.energia)

@dataclass
class ResultadoBusca:
    caminho: list[str] | None
    custo: int
    estados_expandidos: int
    estados_repetidos: int     # barrados pela AVL
    max_fronteira: int         # maior tamanho da fila ou pilha
    ordem_visita: list[tuple]
    arvore: dict[tuple, tuple | None]   # chave do filho -> chave do pai
    tempo_ms: float
```

Observação: `Estado.chave()` usa `sorted()` sobre conjuntos de no máximo poucas pistas para canonizar a chave. É a única exceção à regra de não usar `sorted()` fora dos testes; não substitui nenhum algoritmo avaliado. Se o aluno preferir, pode trocar por uma chamada a um dos sorts próprios.

O dicionário `arvore` (filho → pai) reconstrói o caminho e é o registro da árvore de busca pedido na Fase 5.

## 4. Assinaturas das estruturas e dos algoritmos

Operação em estrutura vazia levanta `EstruturaVaziaError` (definida em `estruturas/erros.py`), que a camada de jogo captura e transforma em mensagem.

```python
# estruturas/pilha.py
class Pilha:
    def push(self, item) -> None
    def pop(self)                 # EstruturaVaziaError se vazia
    def topo(self)                # EstruturaVaziaError se vazia
    def esta_vazia(self) -> bool
    def __len__(self) -> int
    def __iter__(self)            # do topo para a base, só para exibir

# estruturas/fila.py
class Fila:
    def enqueue(self, item) -> None
    def dequeue(self)             # EstruturaVaziaError se vazia
    def frente(self)              # EstruturaVaziaError se vazia
    def esta_vazia(self) -> bool
    def __len__(self) -> int
    def __iter__(self)            # da frente para o fim, só para exibir

# estruturas/lista_ligada.py
class ListaDupla:
    def inserir_inicio(self, item) -> None
    def inserir_fim(self, item) -> None
    def inserir_em(self, posicao: int, item) -> None   # IndexError se posição inválida
    def remover_inicio(self)                           # EstruturaVaziaError se vazia
    def remover_fim(self)                              # EstruturaVaziaError se vazia
    def remover(self, item) -> bool      # False se não achou
    def buscar(self, item) -> int        # posição ou -1
    def inicio(self)                     # EstruturaVaziaError se vazia
    def fim(self)                        # EstruturaVaziaError se vazia
    def esta_vazia(self) -> bool
    def __len__(self) -> int
    def __iter__(self)                   # do início para o fim
    def reverso(self)                    # do fim para o início

# estruturas/avl.py
class ArvoreAVL:
    rotacoes: dict[str, int]             # {"LL": 0, "RR": 0, "LR": 0, "RL": 0}
    def inserir(self, chave) -> bool     # False se a chave já existia
    def buscar(self, chave) -> bool
    def altura(self) -> int
    def em_ordem(self) -> list
    def desenhar(self) -> str            # árvore em texto com altura e FB de cada nó

# algoritmos/ordenacao.py
@dataclass
class Metricas:
    comparacoes: int = 0
    movimentacoes: int = 0
    tempo_ms: float = 0.0

def bubble_sort(vetor: list, chave: Callable) -> Metricas   # in-place
def merge_sort(vetor: list, chave: Callable) -> Metricas
def quick_sort(vetor: list, chave: Callable) -> Metricas
def primeira_inversao(vetor: list, chave: Callable) -> int | None

# algoritmos/busca.py  (genéricos: não conhecem o jogo)
def bfs(inicial, eh_objetivo, sucessores, visitados: ArvoreAVL) -> ResultadoBusca
def dfs_recursiva(inicial, eh_objetivo, sucessores, visitados: ArvoreAVL) -> ResultadoBusca
def dfs_iterativa(inicial, eh_objetivo, sucessores, visitados: ArvoreAVL) -> ResultadoBusca

# jogo/regras_mapa.py  (a única porta de entrada das regras da Fase 3)
def acoes_validas(estado: Estado, grafo: Grafo) -> list[Acao]
def aplicar(estado: Estado, acao: Acao, grafo: Grafo) -> Estado
def explicar_bloqueio(estado: Estado, destino: str, grafo: Grafo) -> str
```

Pontos de atenção:

- **Busca genérica.** `bfs` e `dfs` recebem `sucessores` como função. O mesmo código roda no grafo pequeno de teste e no espaço de estados do jogo.
- **BFS usa a `Fila` própria e a DFS iterativa usa a `Pilha` própria.**
- **Contagem nos sorts.** Toda comparação passa por uma função interna que incrementa o contador.
- **Quick Sort.** A escolha do pivô é decisão do aluno e deve ser documentada. Pivô fixo no último elemento dá O(n²) em vetor já ordenado e pode estourar o limite de recursão do Python em entradas grandes.

## 5. Fase 1 — O Arquivo Embaralhado

O jogador ganha o selo quando escolhe o critério certo e o lote sai ordenado por zona, seção e horário, sem perder nem duplicar registro.

**Fluxo.** O jogo gera 12 registros com a seed da partida, embaralha com Fisher-Yates e mostra a lista. O jogador escolhe um critério e um algoritmo, vê o resultado e as métricas, e pode tentar de novo.

**Critérios oferecidos no menu** (só o último resolve o enigma):

1. Por horário: `chave = (timestamp,)`
2. Por zona: `chave = (zona,)`
3. Por zona e seção: `chave = (zona, secao)`
4. Por zona, seção e horário: `chave = (zona, secao, timestamp, id_registro)`

O `id_registro` no fim da chave torna a ordem total. Sem ele, dois registros empatados poderiam sair em ordens diferentes no Quick Sort (instável) e no Merge Sort (estável), e o teste "os três algoritmos dão o mesmo resultado" falharia sem haver erro.

**Regras verificáveis:**

- **R1.1 Ordem.** `primeira_inversao(vetor, chave_da_auditoria)` devolve `None`.
- **R1.2 Integridade.** O conjunto de `id_registro` depois é igual ao de antes, e o tamanho não mudou.
- **R1.3 Unicidade.** A carga rejeita `id_registro` repetido antes de qualquer ordenação.

**Feedback de erro.** Se R1.1 falha, o jogo mostra a posição e os dois registros vizinhos fora de ordem, por exemplo: "posição 4: zona 03 seção 014 vem antes de zona 03 seção 009". Os dados gerados precisam garantir pelo menos um par com mesmo horário e zonas diferentes, e um par com mesma zona e seção, para que os critérios 1 a 3 realmente falhem.

**Tela.** Lista antes, lista depois, algoritmo usado, comparações, movimentações, tempo e seed.

## 6. Fase 2 — A Central de Triagem

A sequência E2 → E4 → E1 → E6 não fica escrita no código: ela decorre do número de lacre de cada evidência e de quatro regras. Em simulação prévia dessas regras, o enigma tem solução em 7 ações, 48 estados alcançáveis e 11 becos sem saída (valores a confirmar com o código).

**Dados da fase** (ficam em `dados/triagem.json`, não no código das regras). Ordem de chegada na fila: E1, E2, E3, E4, E5, E6.

| Evidência | Status | Lacre (`ordem_custodia`) |
| --- | --- | --- |
| E1 | CONFERIDA | 3 |
| E2 | CONFERIDA | 1 |
| E3 | DIVERGENTE | 0 |
| E4 | CONFERIDA | 2 |
| E5 | DIVERGENTE | 0 |
| E6 | CONFERIDA | 4 |

**Estruturas em jogo:** fila de entrada (E1 na frente), pilha de retenção com capacidade 2, lista de custódia (`ListaDupla`), lista de descarte (`ListaDupla`), e uma segunda pilha só para o histórico de ações.

**Ações e validadores.** Cada validador recebe a estrutura e o elemento e devolve `(bool, mensagem)`:

| Ação | Movimento | Permitida quando |
| --- | --- | --- |
| Consultar | olha a frente da fila | sempre; não altera nada |
| Aceitar | fila → fim da lista | `pode_custodiar(lista, e)`: `e` é CONFERIDA e seu lacre é maior que o do último da lista |
| Reter | fila → pilha | `pode_reter(pilha, e)`: a pilha tem menos de 2 itens |
| Recuperar | topo da pilha → fim da lista | a mesma `pode_custodiar` aplicada ao topo |
| Descartar | fila → descarte | `pode_descartar(e)`: `e` é DIVERGENTE |
| Desfazer | reverte a última ação | o histórico não está vazio |

**Vitória.** Fila vazia, pilha de retenção vazia e todas as evidências CONFERIDAS na lista. Como a lista só aceita lacre crescente, a única ordem final possível é E2, E4, E1, E6.

**Solução de referência (só para os testes, nunca no código do jogo):** reter E1, aceitar E2, descartar E3, aceitar E4, descartar E5, recuperar E1, aceitar E6.

**Exemplo de beco.** Aceitar E1 logo de cara (lacre 3) faz E2 e E4 nunca mais entrarem. O jogo não impede, porque a jogada é válida; ele avisa quando não sobra ação útil e oferece desfazer ou reiniciar a fase.

**Desfazer.** Toda ação válida empilha um `Acao(tipo, evidencia)` no histórico. Duas opções, decisão do aluno:

- Reexecução: `pop` no histórico, reiniciar as estruturas da fase e reaplicar as ações restantes. O(n) por desfazer, mas não exige devolver item à frente da fila, operação que quebraria o contrato FIFO.
- Ação inversa: mais rápida, mais difícil de acertar.

**Simples ou duplamente ligada.** Proposta: dupla com ponteiros de início e fim. Inserção e remoção nas duas pontas em O(1) e percurso reverso para exibir a cadeia de custódia de trás para frente. Custo: um ponteiro a mais por nó.

**Jogada inválida.** O validador roda antes de qualquer `dequeue` ou `pop`, então uma recusa nunca tira o item do lugar. A mensagem diz o motivo: "E4 não pode ser descartada: está CONFERIDA".

## 7. Fase 3 — O Mapa das Seções

O mapa tem 9 vértices e 12 conexões, e foi montado para que o caminho mais curto em arestas (A-C-E-F, 3 movimentos) seja inválido e o solver precise passar por B e D antes. Os dados estão em `dados/mapa_veridia.json`.

**Vértices:**

| Id | Local | Papel |
| --- | --- | --- |
| A | Central de Auditoria | início |
| B | Arquivo Norte | guarda a pista SEQ |
| C | Arquivo Sul | sem pista |
| D | Unidade Leste | guarda a pista AUT (ponto de autenticação) |
| E | Unidade Oeste | entrada exige SEQ |
| F | Centro de Validação | destino; entrada exige AUT |
| G | Posto de Conferência | neutro |
| H | Depósito de Lacres | neutro |
| I | Sala de Cópias | neutro |

**Conexões** (não dirigidas, custo 1 cada):

| Conexão | Porta |
| --- | --- |
| A–B | — |
| A–C | — |
| B–D | — |
| B–G | — |
| C–G | — |
| G–D | — |
| D–H | — |
| H–I | — |
| C–E | SEQ |
| D–E | SEQ |
| E–F | AUT |
| I–F | AUT |

Cada movimento custa 1 de energia. A rota válida mais curta tem 4 movimentos (A-B-D-E-F); há uma alternativa de 5 por H e I que dispensa a pista SEQ (A-B-D-H-I-F).

**Ajuste em relação ao exemplo do enunciado.** Lá a pista de sequência fica na Unidade Oeste, e a mesma Oeste só abre com a pista de sequência, o que tornaria a pista inalcançável. Aqui a SEQ fica no Arquivo Norte (B). A confirmar com a professora.

**Decisões de modelagem:**

- **Não dirigido.** Os corredores valem nos dois sentidos; a restrição vem das portas, não da direção.
- **Lista de adjacência.** O grafo é esparso (12 arestas de 36 possíveis) e a busca só precisa dos vizinhos de um vértice, obtidos em tempo proporcional ao grau.
- **Explícito e implícito.** O mapa é um grafo explícito, lido do JSON. O espaço de estados é implícito: os sucessores são gerados por `acoes_validas`.
- **Vizinhos em ordem alfabética.** Fixa a ordem de visita e deixa os testes determinísticos.

**Regras formais:**

- **R3.1 Movimento.** Ir de `u` para `v` é válido se existe a aresta, `energia >= custo` e a aresta não tem porta ou a pista da porta está em `estado.pistas`.
- **R3.2 Coleta.** Ao entrar em um vértice com pista, ela entra em `pistas` e as portas que dependem dela entram em `portas`.
- **R3.3 Oeste.** Toda aresta que chega em E tem porta SEQ.
- **R3.4 Autenticação.** Toda aresta que chega em F tem porta AUT. Como a AUT só existe em D, qualquer caminho aceito passou pelo ponto de autenticação antes do destino.
- **R3.5 Objetivo.** `estado.posicao == "F"`.

Neste mapa, `portas` é consequência direta de `pistas`. Ela fica no estado e na chave porque o enunciado pede e porque um nível futuro pode ter porta aberta por outro mecanismo.

**Feedback ao jogador:** "movimento aceito", "bloqueado: a passagem para E exige a pista SEQ", "energia insuficiente" e "você já esteve nesta mesma configuração", este último consultando a AVL.

**Cenários de teste.** Valores de uma simulação prévia com estas regras e vizinhos em ordem alfabética; são o esperado a confirmar com o código. Se o código divergir, parar e relatar antes de ajustar o teste.

| Cenário | Esperado |
| --- | --- |
| Energia 6, BFS | A-B-D-E-F, custo 4, 25 estados expandidos |
| Energia 6, DFS recursiva | A-B-A-B-D-E-F, custo 6, 18 estados expandidos |
| Energia 4, BFS e DFS | A-B-D-E-F, custo 4 |
| Energia 3 | sem solução; 17 estados expandidos até esgotar |
| Forçar A, C, E sem SEQ | `aplicar` recusa com mensagem; estado não muda |
| Mapa variante sem a pista SEQ em B | A-B-D-H-I-F, custo 5 |
| Todo caminho devolvido pelo solver | reexecutado passo a passo por `aplicar` sem nenhuma recusa |

A DFS com energia 6 vai e volta entre A e B antes de avançar, porque "A com 4 de energia" é um estado diferente de "A com 6". É um bom exemplo para a comparação BFS x DFS.

**Sobre a BFS.** Ela devolve o caminho com menos arestas, e isso coincide com menor custo aqui porque todo movimento custa 1. Com custos diferentes nas arestas, a BFS deixa de garantir custo mínimo.

## 8. Fase 4 — O Cofre dos Estados

A AVL guarda as chaves dos estados já visitados pelo solver; antes de expandir um estado, a busca chama `visitados.inserir(estado.chave())` e só segue se o retorno for `True`.

**Chave canônica.** `(posicao, tuple(sorted(pistas)), tuple(sorted(portas)), energia)`. Tuplas em Python são comparáveis campo a campo, então a AVL não precisa de comparador especial. A ordenação garante que `{SEQ, AUT}` e `{AUT, SEQ}` gerem a mesma chave.

**O enigma "o estado que parece igual".** O jogo mostra pares de configurações e pergunta se são o mesmo estado:

| Par | Resposta | Por quê |
| --- | --- | --- |
| Em D com AUT × em D sem AUT | diferentes | só o primeiro pode entrar em F |
| Em A com 6 de energia × em A com 4 | diferentes | o segundo alcança menos lugares |
| Em D via A-B-A-B-D × em D via A-B-G-B-D (4 movimentos cada, mesmas pistas) | iguais | o caminho não faz parte do estado |

Depois de cada resposta o jogo insere as duas chaves na AVL e mostra o resultado: duas inserções aceitas, ou a segunda recusada como duplicata. O selo sai quando o jogador acerta os três pares.

**Por que AVL.** Busca e inserção custam O(h), e o balanceamento mantém h em O(log n) mesmo quando as chaves chegam quase em ordem, que é o caso aqui. Uma árvore binária sem balanceamento poderia degenerar em lista, com O(n). Um conjunto com hash daria O(1) em média; a AVL é requisito, garante o pior caso e ainda lista os estados em ordem.

**Sequências para a evidência técnica** (uma rotação de cada tipo; FB = altura esquerda − altura direita):

| Inserções | Desbalanceia em | Rotação | Raiz depois |
| --- | --- | --- | --- |
| 10, 20, 30 | 10 (FB −2, caso direita-direita) | simples à esquerda | 20 |
| 30, 20, 10 | 30 (FB +2, caso esquerda-esquerda) | simples à direita | 20 |
| 30, 10, 20 | 30 (caso esquerda-direita) | dupla: esquerda em 10, direita em 30 | 20 |
| 10, 30, 20 | 10 (caso direita-esquerda) | dupla: direita em 30, esquerda em 10 | 20 |

**Prova de que repetidos não são expandidos.** `ResultadoBusca.estados_repetidos` conta quantas vezes a AVL barrou uma chave. Rodar o solver com e sem o controle de visitados no mesmo cenário e comparar `estados_expandidos` dá a evidência pedida. Sem o controle a busca ainda termina, porque a energia só diminui, mas expande muito mais.

## 9. Fase 5 — A Auditoria Final

A fase final encadeia as quatro anteriores em uma partida só e termina com um relatório de consistência gerado pelas regras, não por texto fixo.

**Fluxo da partida:**

1. O jogador escolhe um lote (seed) e ordena pela chave da auditoria. Reusa a Fase 1.
2. As evidências do lote passam pela triagem. Reusa a Fase 2.
3. O jogador percorre o mapa até F, manualmente ou pedindo ao solver. Reusa as Fases 3 e 4.
4. O jogo valida a trilha e emite o relatório de encerramento.

**Relatório de encerramento.** Cada linha é o resultado de uma função de verificação: lote ordenado (R1.1), nenhum registro perdido (R1.2), custódia completa e em ordem de lacre, caminho válido reexecutado por `aplicar`, pistas exigidas presentes. A trilha é "consistente" só se todas passarem. Em seguida vêm caminho, custo, estados expandidos e tempo.

**Caminho manual validado pelo solver.** Quando o jogador chega a F por conta própria, o jogo roda a BFS e informa se o caminho dele tem o custo mínimo ou quantos movimentos sobraram.

**Comparação BFS x DFS em dois cenários:**

- **Cenário pequeno.** O mapa de 9 vértices com energia 6.
- **Cenário grande.** Um mapa gerado por seed com cerca de 16 vértices, 3 pistas e energia maior. O gerador verifica com a própria BFS que existe solução.

**Tamanho do espaço de busca.** O limite superior é vértices × 2^pistas × (energia + 1). No mapa pequeno: 9 × 4 × 7 = 252 estados possíveis, dos quais 42 foram alcançáveis na simulação prévia. Cada pista nova dobra o limite.

**Recursão.** Na `dfs_recursiva`, marcar em comentário: caso-base (estado é objetivo, ou não há sucessor novo), chamada recursiva (uma por sucessor não visitado) e retorno (devolve o caminho assim que um filho encontra o objetivo). A busca para na primeira solução.

**Árvore de busca.** O dicionário `arvore` do resultado é impresso com indentação por profundidade, um estado por linha, marcando os que foram barrados como repetidos.

**Ordenação na auditoria.** A tabela de resultados das execuções (algoritmo, cenário, estados, custo, tempo) é ordenada com o `merge_sort` próprio por estados expandidos antes de ser exibida.

**Desfazer no mapa.** Como `Estado` é imutável, o desfazer do modo manual é uma `Pilha` de estados anteriores.

## 10. Testes e métricas

Um arquivo de teste por módulo, todos rodando com `python -m unittest discover -s tests`.

| Arquivo | Casos |
| --- | --- |
| `test_registro.py` | vetor vazio, um registro, id repetido rejeitado, carga válida, mesma seed gera o mesmo lote |
| `test_ordenacao.py` | vazio, um elemento, já ordenado, ordem inversa, repetidos, chave composta; os três algoritmos conferidos contra `sorted()`; R1.2 em todos |
| `test_pilha.py` | vazia, um elemento, vários push/pop em ordem LIFO, topo sem remover, pop em vazia levanta o erro esperado |
| `test_fila.py` | vazia, um elemento, vários enqueue/dequeue em ordem FIFO, dequeue em vazia |
| `test_lista.py` | inserir e remover em início, meio e fim; busca; lista vazia; elemento inexistente; percurso nos dois sentidos |
| `test_grafo.py` | vértice isolado, destino inalcançável, ciclo, caminhos alternativos, aresta duplicada não gera vizinho repetido |
| `test_busca.py` | grafo de 6 vértices do enunciado (A–B, A–C, B–D, C–D, C–E, D–F, E–F) com ordem de visita calculada à mão; caminho e total de visitados |
| `test_avl.py` | as 4 sequências de rotação, chave duplicada, busca existente e inexistente, \|FB\| ≤ 1 em todo nó após 1.000 inserções com seed, estados de mesma posição e pistas diferentes |
| `test_regras.py` | jogada válida, inválida, porta bloqueada, pista coletada, energia insuficiente, reinício, conclusão; os cenários da Fase 3 |
| `test_triagem.py` | cada validador aceitando e recusando; solução de referência leva à vitória; desfazer restaura o estado anterior; recusa não altera nenhuma estrutura |
| `test_integracao.py` | caminho do solver reexecutado como jogadas manuais chega ao mesmo estado final |

Teste de propriedade para a AVL: depois de cada inserção, `em_ordem()` tem que estar ordenado e a altura tem que respeitar o limite de 1,44 · log₂(n + 2).

**Métricas que o `benchmark.py` grava em CSV:**

- **Ordenação.** Comparações, movimentações e tempo para n = 100, 1.000 e 5.000, em três entradas (aleatória, ordenada, inversa), com 5 repetições e a mediana.
- **Busca.** Estados expandidos, repetidos barrados, tamanho máximo da fila ou pilha, comprimento e custo do caminho, tempo.
- **AVL.** Altura final e contagem de cada tipo de rotação.
- **Ambiente.** Processador, memória, sistema, versão do Python, data e seed, no cabeçalho de cada CSV.

Medir com `time.perf_counter()`.

## 11. Ordem de construção e pontos em aberto

Sete incrementos, cada um terminando com testes verdes antes de começar o próximo.

1. **Estruturas lineares.** `Pilha`, `Fila`, `ListaDupla` e seus testes.
2. **Registros e ordenação.** `Registro`, gerador com seed, os três sorts com métricas.
3. **Fases 1 e 2 jogáveis.** Menu, render em texto, validadores da triagem, desfazer.
4. **Grafo e busca no grafo pequeno.** Lista de adjacência, BFS e DFS no mapa de 6 vértices do enunciado, com ordem de visita conferida à mão.
5. **Estado e regras do mapa.** `Estado`, `acoes_validas`, `aplicar`, mapa de 9 vértices, Fase 3 manual.
6. **AVL e solver.** AVL isolada com testes, depois ligada à busca; Fase 4.
7. **Integração e medição.** Fase 5, benchmark, relatório, e uma pessoa de fora jogando sem ajuda.

**A confirmar com a professora:**

- Prazo de entrega e data da demonstração.
- Se o trabalho é individual ou em grupo.
- "Arquivo Oeste" na seção 7.5 do enunciado é a "Unidade Oeste" da tabela?
- Pode usar `list` do Python como vetor da Fase 1 e `dict` para a lista de adjacência, ou também precisam ser próprios? Até a resposta, usar `list` e `dict` nesses dois pontos.
- A pista de sequência pode sair da Unidade Oeste, como proposto na seção 7?

**A decidir pelo aluno:**

- Desfazer por reexecução do histórico ou por ação inversa.
- Pivô do Quick Sort.
- Quais bônus valem o esforço. Os mais baratos a partir desta arquitetura: mapa procedural com seed, verificador de solução e níveis de dificuldade.
