# Guia de estudo — Urna Lógica

Material para o grupo estudar o código antes da apresentação. O objetivo é que qualquer um de vocês consiga abrir qualquer arquivo e explicar o que cada parte faz, por que foi feita assim e quanto custa.

Ninguém precisa ser especialista para acompanhar. Cada capítulo começa com um quadro **"Em palavras simples"**, que explica a ideia com exemplos do dia a dia, antes de entrar no código. Os termos técnicos estão explicados na seção 0.1 e no glossário do capítulo 11.

**Como usar**

1. Comece pela seção 0.1, "O básico em linguagem simples". Ela explica o vocabulário que aparece no resto do guia.
2. Em cada capítulo, leia primeiro o quadro "Em palavras simples". Só depois vá para o código.
3. Leia o código com o arquivo aberto ao lado. Os links levam ao arquivo e à linha.
4. Os exemplos passo a passo foram tirados da execução real do programa. Refaça pelo menos um de cada no papel: é o que mais ajuda a fixar.
5. As respostas das perguntas ficam escondidas. Tente responder em voz alta antes de clicar para abrir.
6. O capítulo 9 reúne as perguntas que o próprio enunciado diz que vocês precisam saber responder. Se o tempo for curto, vá direto para ele e volte aos capítulos onde travar.
7. Achou uma palavra estranha? Procure no glossário (capítulo 11).

**Sumário**

- [0. Visão geral](#0-visão-geral)
- [1. Estruturas lineares: pilha, fila e lista ligada](#1-estruturas-lineares-pilha-fila-e-lista-ligada)
- [2. Registros, embaralhamento e ordenação](#2-registros-embaralhamento-e-ordenação)
- [3. Fase 1 e Fase 2: as regras em cima das estruturas](#3-fase-1-e-fase-2-as-regras-em-cima-das-estruturas)
- [4. Grafo e buscas](#4-grafo-e-buscas)
- [5. Estado, regras do mapa e solver](#5-estado-regras-do-mapa-e-solver)
- [6. Árvore AVL e Fase 4](#6-árvore-avl-e-fase-4)
- [7. Fase 5, interface, benchmark e testes](#7-fase-5-interface-benchmark-e-testes)
- [8. Complexidade: tabela única](#8-complexidade-tabela-única)
- [9. Perguntas que o enunciado manda saber responder](#9-perguntas-que-o-enunciado-manda-saber-responder)
- [10. Roteiro de apresentação](#10-roteiro-de-apresentação)
- [11. Glossário](#11-glossário)
- [12. A interface web](#12-a-interface-web)

---

## 0. Visão geral

### 0.1 O básico em linguagem simples

Seis ideias aparecem no guia inteiro. Se elas estiverem claras, o resto fica bem mais fácil.

**1. Estrutura de dados e algoritmo**

- Uma **estrutura de dados** é um jeito de guardar coisas. Uma pilha de pratos e uma fila de banco guardam "coisas em ordem", mas cada uma com uma regra diferente para entrar e sair.
- Um **algoritmo** é uma receita: uma sequência de passos para resolver um problema, como "colocar estas cartas em ordem" ou "achar um caminho neste mapa".

O trabalho inteiro é isto: algumas estruturas (pilha, fila, lista, árvore, grafo) e algumas receitas (ordenar, buscar caminho), usadas dentro de um jogo.

**2. Nó e referência**

As nossas estruturas são feitas de **nós**. Pense em uma caça ao tesouro: cada pista é um papel que tem uma informação **e** diz onde está o próximo papel. O nó é o papel; a **referência** é o "onde está o próximo". Quando não há próximo, a referência vale `None`, que em Python significa "nada".

Para percorrer, você começa no primeiro papel e vai seguindo os "próximos" até chegar em um que não aponta para nada.

**3. Complexidade: "quanto trabalho dá quando os dados crescem"**

Quando a professora perguntar "qual a complexidade?", ela quer saber: **se eu dobrar a quantidade de dados, quanto o trabalho aumenta?** A notação O(...) responde isso. `n` é a quantidade de itens.

| Notação | Leitura | Exemplo do dia a dia | No nosso código |
| --- | --- | --- | --- |
| O(1) | "constante": o trabalho não muda | pegar o prato de cima da pilha, tenha ela 3 ou 3.000 pratos | `push`, `pop`, `enqueue`, `dequeue` |
| O(log n) | "logarítmica": dobrar os dados acrescenta só um passo | achar uma palavra no dicionário abrindo no meio e descartando metade a cada vez | buscar e inserir na AVL |
| O(n) | "linear": dobrou os dados, dobrou o trabalho | procurar um nome em uma lista de chamada fora de ordem | percorrer uma lista; `buscar` na lista ligada |
| O(n log n) | um pouco mais que linear | — | Merge Sort e Quick Sort |
| O(n²) | "quadrática": dobrou os dados, o trabalho quadruplica | em uma sala, cada pessoa cumprimentar todas as outras | Bubble Sort |

Números reais do nosso programa, para sentir a diferença. Para ordenar 5.000 registros embaralhados:

| Algoritmo | Tipo | Comparações |
| --- | --- | --- |
| Bubble Sort | O(n²) | 12.492.550 |
| Merge Sort | O(n log n) | 55.282 |

E o O(log n) na prática: uma AVL com 5.000 chaves tem altura 13. Achar qualquer chave custa no máximo 13 comparações, em vez de até 5.000.

**4. Recursão**

Uma função é **recursiva** quando resolve um problema grande chamando **a si mesma** para um problema menor. Exemplo: para arrumar uma pilha de provas em ordem, divido em dois montes, arrumo cada monte **do mesmo jeito** (dividindo de novo) e depois junto os dois montes arrumados.

Toda recursão precisa de um ponto de parada, o **caso-base**: o caso tão pequeno que a resposta é imediata (um monte com uma prova só já está em ordem). Sem caso-base, a função se chamaria para sempre.

No projeto há recursão no Merge Sort, no Quick Sort, na busca em profundidade (DFS) e na inserção da AVL. Em todas, o guia mostra qual é o caso-base.

**5. Estado**

O **estado** é uma "foto completa" da situação do jogador em um momento, como um jogo salvo: onde ele está, que pistas já pegou, que portas já abriu e quanta energia tem. Duas fotos são "o mesmo estado" quando esses quatro itens são iguais, não importa por onde o jogador passou para chegar ali.

**6. Seed (semente)**

O computador não sorteia de verdade: ele produz uma sequência de números que parece aleatória, calculada a partir de um número inicial, a **seed**. Mesma seed, mesma sequência. Por isso, com a seed 2042, o lote de registros sai sempre igual, e qualquer pessoa consegue repetir exatamente a mesma partida e os mesmos testes.

### 0.2 O jogo em uma página

O jogador é um analista que recupera cinco selos de auditoria na cidade fictícia de Verídia. Cada fase existe para exercitar um conteúdo da disciplina.

| Fase | O que o jogador faz | Conteúdo da disciplina | Onde está a lógica |
| --- | --- | --- | --- |
| 1. O Arquivo Embaralhado | escolhe um critério e um algoritmo para ordenar 12 registros | vetor, registro, aleatoriedade com seed, Bubble, Merge e Quick Sort | [jogo/fase1.py](../../jogo/fase1.py), [algoritmos/ordenacao.py](../../algoritmos/ordenacao.py) |
| 2. A Central de Triagem | move 6 evidências entre uma fila, uma pilha e duas listas | fila, pilha, lista ligada, desfazer com pilha | [jogo/fase2.py](../../jogo/fase2.py), [jogo/regras_triagem.py](../../jogo/regras_triagem.py) |
| 3. O Mapa das Seções | anda por um mapa com portas que exigem pistas | grafo, estado, BFS, DFS, recursão | [jogo/fase3.py](../../jogo/fase3.py), [jogo/regras_mapa.py](../../jogo/regras_mapa.py), [algoritmos/busca.py](../../algoritmos/busca.py) |
| 4. O Cofre dos Estados | diz se duas configurações são o mesmo estado | AVL, chave de estado | [jogo/fase4.py](../../jogo/fase4.py), [estruturas/avl.py](../../estruturas/avl.py) |
| 5. A Auditoria Final | faz tudo de novo em uma partida e recebe um relatório | integração, solver, métricas | [jogo/fase5.py](../../jogo/fase5.py) |

Além das fases, o menu inicial tem **Resolver**, que roda o solver (BFS ou DFS) no mapa da Fase 3.

### 0.3 As pastas e a regra das camadas

```
main.py                 ponto de entrada: pede a seed e abre o menu
interface/              menu.py (print e input)   render.py (monta os textos)
jogo/                   as regras de cada fase, sem print nem input
algoritmos/             ordenacao.py   busca.py
estruturas/             pilha.py  fila.py  lista_ligada.py  avl.py  erros.py
modelo/                 registro.py  evidencia.py  grafo.py  estado.py
dados/                  gerador.py (dados por seed)  carregador.py (lê os JSON)  *.json
metricas/               benchmark.py e os CSVs em resultados/
tests/                  um arquivo de teste por módulo
```

A dependência só desce: `interface` usa `jogo`, que usa `algoritmos`, que usa `estruturas` e `modelo`. Nunca o contrário.

Por que isso importa, em três frases para dizer na apresentação:

- A `Pilha` não sabe que existe um jogo. Por isso ela é testada sozinha, em [tests/test_pilha.py](../../tests/test_pilha.py).
- A BFS não sabe o que é uma "porta" nem uma "pista". Ela recebe funções (`eh_objetivo`, `sucessores`) e roda igual no grafo de 6 vértices do enunciado e no mapa do jogo.
- `print` e `input` só existem em `interface/` e `main.py` (e no `main()` do benchmark). As regras devolvem valores; quem mostra é o menu.

### 0.4 O caminho de uma jogada

Saber seguir uma jogada do teclado até a estrutura de dados é a melhor forma de mostrar que vocês entendem o projeto. Dois exemplos para decorar.

**Jogador aperta "2. Aceitar" na Fase 2**

1. [`laco_da_triagem`](../../interface/menu.py#L297) lê a opção e chama `triagem.executar(ACEITAR)`.
2. [`Triagem.executar`](../../jogo/fase2.py#L71) chama `self.validar(ACEITAR)`.
3. [`Triagem.validar`](../../jogo/fase2.py#L51) olha a frente da fila com `self.fila.frente()` (não remove) e chama `pode_custodiar(self.custodia, evidencia)`.
4. [`pode_custodiar`](../../jogo/regras_triagem.py#L13) confere: a evidência está CONFERIDA? o lacre é maior que o de `lista.fim()`? Devolve `(True, ...)` ou `(False, motivo)`.
5. Se foi recusada, `executar` devolve `(False, motivo)` e **nada foi mexido**.
6. Se foi aceita, `executar` faz `self.fila.dequeue()`, depois `self.custodia.inserir_fim(evidencia)` e por fim `self.historico.push(Acao(...))`.
7. O menu imprime a mensagem e redesenha as estruturas com [`render.desenhar_triagem`](../../interface/render.py#L114).

**Jogador escolhe "Resolver com BFS"**

1. [`resolver_mapa`](../../interface/menu.py#L548) cria uma `ArvoreAVL()` vazia e chama `resolver(mapa, 0, visitados)`.
2. [`resolver`](../../jogo/fase3.py#L26) define duas funções pequenas: `eh_objetivo` (posição é o destino?) e `sucessores` (chama `acoes_validas` e `aplicar`, as mesmas regras do modo manual).
3. [`bfs`](../../algoritmos/busca.py#L56) põe o estado inicial na `Fila`. Em laço: tira um estado, tenta inserir a chave dele na AVL; se a AVL recusa, é repetido e é descartado; se aceita, verifica se é o objetivo e, se não for, enfileira os sucessores.
4. Ao achar o objetivo, [`_reconstruir_caminho`](../../algoritmos/busca.py#L197) sobe pelo dicionário `arvore` (filho → pai) até o início.
5. O menu mostra o `ResultadoBusca` com [`render.desenhar_resultado_busca`](../../interface/render.py#L205).

### 0.5 As regras do projeto e onde elas aparecem

| Regra | Como mostrar que foi cumprida |
| --- | --- |
| Só biblioteca padrão | não existe `requirements.txt`; os `import` são só `random`, `time`, `json`, `dataclasses`, `csv` etc. |
| Estruturas e algoritmos próprios | não há `collections.deque`, `heapq`, `sorted()` nem `.sort()` em `estruturas/`, `algoritmos/`, `modelo/` e `jogo/`. A única exceção é o `sorted` dentro de [`Estado.chave`](../../modelo/estado.py#L15), prevista na arquitetura |
| Pilha, fila e lista com nós encadeados | cada uma tem uma classe `_No` e guarda só referências para nós; nenhuma usa `list` por dentro |
| Um único motor de regras | o solver chama `acoes_validas` e `aplicar` em [`resolver`](../../jogo/fase3.py#L41); o modo manual chama `aplicar` em [`ExploracaoDoMapa.mover`](../../jogo/fase3.py#L66) |
| Nenhuma solução fixa | a ordem E2, E4, E1, E6 não está escrita em `jogo/`; ela sai dos lacres em `dados/triagem.json` e de `pode_custodiar`. Sequências-resposta só aparecem em `tests/` |
| Reprodutibilidade | toda função que sorteia recebe um `random.Random(seed)`; não há `random.randint` solto. A seed aparece em toda tela |
| Tudo fictício | opções `101, 202, 303, 404`, ids `VR-0000`, locais inventados |
| Jogada inválida não altera estado | na triagem, `validar` roda antes de qualquer `dequeue` ou `pop`; no mapa, `Estado` é imutável |

### 0.6 Python que aparece no código

Se a professora apontar para uma linha, estes são os recursos da linguagem que vocês precisam reconhecer.

| Recurso | Onde aparece | O que faz |
| --- | --- | --- |
| `@dataclass(frozen=True)` | `Registro`, `Evidencia`, `Aresta`, `Estado` | cria a classe com os campos listados; `frozen` proíbe alterar um campo depois de criado (tentar dá `FrozenInstanceError`) |
| `x is None` | por todo lado | testa se a referência está vazia; é como se verifica "não há próximo nó" |
| `yield` | `__iter__` de `Pilha`, `Fila`, `ListaDupla` | devolve um item por vez; permite escrever `for item in pilha` sem copiar para uma lista |
| `__len__` e `__iter__` | as três estruturas | são os métodos que o Python chama quando se escreve `len(pilha)` e `for x in pilha` |
| comparação de tuplas | chaves de ordenação e chave do estado | `(1, 5) < (2, 0)` e `(1, 5) < (1, 7)`: compara o primeiro campo; se empatar, o segundo; e assim por diante |
| função como parâmetro | `chave` nos sorts; `eh_objetivo` e `sucessores` nas buscas | a função é passada sem parênteses e chamada lá dentro |
| função dentro de função | `resolver` em `jogo/fase3.py` | `sucessores` é definida dentro de `resolver` e enxerga a variável `grafo` de fora |
| `try` / `except` | `Triagem.validar`, `ExploracaoDoMapa.mover` | tenta a operação; se ela levantar o erro indicado, executa o bloco do `except` |
| `raise` | `pop` em pilha vazia, `aplicar` com movimento inválido | interrompe a função e avisa quem chamou que deu erro |
| `tuple[bool, str]` e outros tipos nas assinaturas | todas as funções públicas | são só anotações para quem lê; o Python não as verifica ao rodar |
| `frozenset` | `Estado.pistas`, `Estado.portas` | conjunto imutável (não dá para acrescentar itens nele); para "acrescentar" uma pista, o código cria um conjunto novo com ela |
| `f"...{valor}..."` | mensagens | monta texto com valores dentro |

### 0.7 Checklist do enunciado: cada conteúdo e onde ele está

É a tabela da seção 10 do enunciado. Para cada linha, vocês precisam saber abrir o arquivo e explicar.

| Conteúdo | Onde aparece no código | Teste que comprova |
| --- | --- | --- |
| Vetores e registros | `Registro` em [modelo/registro.py](../../modelo/registro.py#L13); o lote é uma `list` de registros | [tests/test_registro.py](../../tests/test_registro.py) |
| Aleatoriedade e embaralhamento | [`embaralhar`](../../dados/gerador.py#L61) (Fisher-Yates) com `random.Random(seed)` | mesma seed, mesma ordem |
| Bubble Sort | [`bubble_sort`](../../algoritmos/ordenacao.py#L24) | [tests/test_ordenacao.py](../../tests/test_ordenacao.py) |
| Merge Sort | [`merge_sort`](../../algoritmos/ordenacao.py#L47) e [`_intercalar`](../../algoritmos/ordenacao.py#L108) | idem |
| Quick Sort | [`quick_sort`](../../algoritmos/ordenacao.py#L60) e [`_particionar`](../../algoritmos/ordenacao.py#L146) | idem |
| Recursão | [`_visitar`](../../algoritmos/busca.py#L142) (DFS), `_merge_sort`, `_quick_sort`, `_inserir` da AVL | [tests/test_busca.py](../../tests/test_busca.py) |
| Pilha | [estruturas/pilha.py](../../estruturas/pilha.py); usada na retenção e no histórico da Fase 2, no desfazer da Fase 3 e na DFS iterativa | [tests/test_pilha.py](../../tests/test_pilha.py) |
| Fila | [estruturas/fila.py](../../estruturas/fila.py); usada na fila de entrada da Fase 2 e na BFS | [tests/test_fila.py](../../tests/test_fila.py) |
| Lista ligada | [estruturas/lista_ligada.py](../../estruturas/lista_ligada.py); custódia, descarte, trilha do mapa, histórico da partida | [tests/test_lista.py](../../tests/test_lista.py) |
| Grafos | [`Grafo`](../../modelo/grafo.py#L15), lista de adjacência | [tests/test_grafo.py](../../tests/test_grafo.py) |
| BFS | [`bfs`](../../algoritmos/busca.py#L56) | [tests/test_busca.py](../../tests/test_busca.py), [tests/test_regras.py](../../tests/test_regras.py) |
| DFS | [`dfs_recursiva`](../../algoritmos/busca.py#L128) e [`dfs_iterativa`](../../algoritmos/busca.py#L91) | idem |
| Árvore de busca | campo `arvore` de [`ResultadoBusca`](../../algoritmos/busca.py#L29); desenhada por [`desenhar_arvore_de_busca`](../../interface/render.py#L231) | [tests/test_render.py](../../tests/test_render.py) |
| Árvore AVL | [estruturas/avl.py](../../estruturas/avl.py); controle de visitados do solver | [tests/test_avl.py](../../tests/test_avl.py) |
| Testes e complexidade | pasta `tests/` (543 testes) e capítulo 8 deste guia | `python -m unittest discover -s tests` |
| Modularização e interface | as camadas da seção 0.3 | — |

---

## 1. Estruturas lineares: pilha, fila e lista ligada

> **Em palavras simples**
>
> São três jeitos de guardar itens em sequência. A diferença está em **por onde os itens entram e saem**.
>
> - **Pilha** é uma pilha de pratos: você põe em cima e tira de cima. O último prato colocado é o primeiro a sair. No jogo, serve para **desfazer**: a última ação feita é a primeira a ser desfeita.
> - **Fila** é a fila do banco: quem chega vai para o fim, quem é atendido sai da frente. O primeiro que chegou é o primeiro a sair. No jogo, é a fila das evidências esperando a vez.
> - **Lista ligada** é um trem: cada vagão está engatado no da frente e no de trás. Dá para engatar ou desengatar um vagão em qualquer ponto sem mexer nos outros. No jogo, é a lista de custódia.
>
> As três são montadas com **nós** (a "caça ao tesouro" da seção 0.1): cada nó guarda um item e aponta para o vizinho.
>
> **Se só lembrar de uma coisa:** mexer nas pontas é sempre rápido (O(1)), porque a estrutura sabe direto onde estão as pontas. Procurar algo no meio é lento (O(n)), porque é preciso seguir os nós um por um.

Arquivos: [estruturas/pilha.py](../../estruturas/pilha.py), [estruturas/fila.py](../../estruturas/fila.py), [estruturas/lista_ligada.py](../../estruturas/lista_ligada.py), [estruturas/erros.py](../../estruturas/erros.py).

### 1.1 A ideia comum: nós encadeados

Nenhuma das três estruturas guarda os itens em uma `list` do Python. Cada item fica dentro de um **nó**, um objeto pequeno com o valor e uma ou duas referências para outros nós. A estrutura em si guarda só a referência para um ou dois nós das pontas e um contador de tamanho.

```python
class _No:                      # nó da pilha e da fila
    valor                       # o item guardado
    proximo                     # referência para outro nó, ou None
```

Uma referência é como uma seta. `None` significa "a seta não aponta para nada". Toda a manipulação das estruturas é trocar setas de lugar, e é por isso que as operações nas pontas custam O(1): o número de setas trocadas não depende de quantos itens existem.

Quando uma operação precisa de um item e a estrutura está vazia (`pop`, `topo`, `dequeue`, `frente`, `remover_inicio`, `remover_fim`, `inicio`, `fim`), o código faz `raise EstruturaVaziaError(...)`. A camada de jogo captura esse erro com `try/except` e o transforma em mensagem para o jogador.

### 1.2 Pilha (LIFO)

O último que entra é o primeiro que sai. A pilha guarda só `_topo` e `_tamanho`. Em cada nó, `proximo` aponta para o nó **de baixo**.

```
_topo -> [C] -> [B] -> [A] -> None        (A entrou primeiro, C por último)
```

**`push(item)`** ([linha 26](../../estruturas/pilha.py#L26))

```python
self._topo = _No(item, self._topo)
self._tamanho += 1
```

Cria um nó novo cujo `proximo` é o topo antigo e faz `_topo` apontar para o novo. Um nó criado e uma seta trocada: O(1).

**`pop()`** ([linha 31](../../estruturas/pilha.py#L31))

```python
if self._topo is None:
    raise EstruturaVaziaError("a pilha está vazia")
valor = self._topo.valor          # 1. guarda o valor antes de perder o nó
self._topo = self._topo.proximo   # 2. o topo passa a ser o nó de baixo
self._tamanho -= 1
return valor
```

A ordem das linhas 1 e 2 importa: depois que `_topo` muda, ninguém mais aponta para o nó antigo, então o valor precisa ser guardado antes.

**`topo()`** devolve `self._topo.valor` sem mexer em nada. **`esta_vazia()`** compara `_topo` com `None`. **`__len__`** devolve o contador. **`__iter__`** caminha do topo até a base com `yield`, só para exibir.

Passo a passo de `push(A)`, `push(B)`, `pop()`:

```
início          _topo -> None                 tamanho 0
push(A)         _topo -> [A] -> None          tamanho 1
push(B)         _topo -> [B] -> [A] -> None   tamanho 2
pop() devolve B _topo -> [A] -> None          tamanho 1
```

**Onde a pilha é usada no jogo**

| Uso | Onde |
| --- | --- |
| pilha de retenção da triagem (capacidade 2) | `Triagem.retencao` em [jogo/fase2.py](../../jogo/fase2.py#L162) |
| histórico de ações para desfazer | `Triagem.historico` |
| pilha auxiliar que inverte o histórico no desfazer | [`Triagem.desfazer`](../../jogo/fase2.py#L101) |
| estados anteriores do percurso no mapa | `ExploracaoDoMapa._anteriores` em [jogo/fase3.py](../../jogo/fase3.py#L55) |
| fronteira da DFS iterativa | [`dfs_iterativa`](../../algoritmos/busca.py#L91) |
| inverter o caminho reconstruído | [`_reconstruir_caminho`](../../algoritmos/busca.py#L197) |

### 1.3 Fila (FIFO)

O primeiro que entra é o primeiro que sai. A fila guarda `_frente` (de onde se remove), `_fim` (onde se insere) e `_tamanho`. Em cada nó, `proximo` aponta para quem está **atrás** dele.

```
_frente -> [A] -> [B] -> [C] -> None
                          ^
                        _fim
```

**`enqueue(item)`** ([linha 28](../../estruturas/fila.py#L28))

```python
novo = _No(item)
if self._fim is None:           # fila vazia: o novo é a frente e o fim
    self._frente = novo
else:
    self._fim.proximo = novo    # o último antigo passa a apontar para o novo
self._fim = novo
self._tamanho += 1
```

**`dequeue()`** ([linha 38](../../estruturas/fila.py#L38))

```python
if self._frente is None:
    raise EstruturaVaziaError("a fila está vazia")
valor = self._frente.valor
self._frente = self._frente.proximo
if self._frente is None:        # saiu o último item
    self._fim = None            # o fim não pode continuar apontando para ele
self._tamanho -= 1
return valor
```

As duas operações são O(1) porque existe uma referência para cada ponta. Sem `_fim`, o `enqueue` teria de caminhar da frente até o último nó a cada inserção: O(n).

O detalhe que mais cai em pergunta é a linha `self._fim = None`. Se ela não existisse, depois de esvaziar a fila o `_fim` continuaria apontando para um nó que já saiu. O próximo `enqueue` entraria no `else`, penduraria o novo nó nesse nó morto e deixaria `_frente` como `None`: o item entraria e nunca seria encontrado.

**Onde a fila é usada no jogo:** a fila de entrada das evidências (`Triagem.fila`) e a fronteira da [`bfs`](../../algoritmos/busca.py#L56).

### 1.4 Lista duplamente ligada

Cada nó tem **duas** setas: `anterior` e `proximo`. A lista guarda `_inicio`, `_fim` e `_tamanho`.

```
          _inicio                          _fim
             v                               v
None <- [A] <-> [B] <-> [C] <-> [D] -> None
```

**Por que dupla e não simples.** Com as duas setas dá para remover o último em O(1) (o último nó conhece o penúltimo) e percorrer de trás para frente com `reverso()`. O custo é uma referência a mais por nó. Em uma lista simplesmente ligada, mesmo com referência para o fim, remover o último exigiria caminhar do início até o penúltimo: O(n).

**Inserções nas pontas** ([`inserir_inicio`](../../estruturas/lista_ligada.py#L29), [`inserir_fim`](../../estruturas/lista_ligada.py#L40)). São espelhadas. `inserir_fim`:

```python
novo = _No(item)
if self._fim is None:            # lista vazia
    self._inicio = novo
else:
    novo.anterior = self._fim    # o novo aponta para trás
    self._fim.proximo = novo     # o antigo último aponta para o novo
self._fim = novo
self._tamanho += 1
```

**`inserir_em(posicao, item)`** ([linha 51](../../estruturas/lista_ligada.py#L51)). Primeiro valida: posição negativa ou maior que o tamanho levanta `IndexError`, **antes** de mexer em qualquer coisa. Posição 0 delega para `inserir_inicio`; posição igual ao tamanho delega para `inserir_fim`. No meio, caminha até o nó que hoje ocupa a posição e encaixa o novo antes dele, trocando quatro setas:

```python
atual = self._inicio
for _ in range(posicao):
    atual = atual.proximo
novo = _No(item)
novo.anterior = atual.anterior
novo.proximo = atual
atual.anterior.proximo = novo
atual.anterior = novo
```

A caminhada é o que custa O(n); o encaixe é O(1).

**`_desligar(no)`** ([linha 162](../../estruturas/lista_ligada.py#L162)). É o coração das remoções. As três remoções públicas (`remover_inicio`, `remover_fim`, `remover(item)`) chamam esta função.

```python
if no.anterior is None:              # o nó era o primeiro
    self._inicio = no.proximo
else:
    no.anterior.proximo = no.proximo
if no.proximo is None:               # o nó era o último
    self._fim = no.anterior
else:
    no.proximo.anterior = no.anterior
self._tamanho -= 1
```

Os dois `if` são independentes e cobrem os quatro casos:

| Caso | `no.anterior` | `no.proximo` | O que muda |
| --- | --- | --- | --- |
| nó do meio | existe | existe | os dois vizinhos passam a apontar um para o outro |
| primeiro | `None` | existe | `_inicio` avança; o segundo fica com `anterior = None` |
| último | existe | `None` | `_fim` recua; o penúltimo fica com `proximo = None` |
| único | `None` | `None` | `_inicio` e `_fim` viram `None`: lista vazia |

**`remover(item)`** percorre do início procurando `atual.valor == item`; ao achar a primeira ocorrência chama `_desligar` e devolve `True`. Se chegar ao fim sem achar, devolve `False` sem ter mexido em nada. **`buscar(item)`** faz o mesmo percurso contando a posição e devolve o índice ou `-1`.

**Onde a lista é usada no jogo**

| Uso | Onde | Operações usadas |
| --- | --- | --- |
| lista de custódia | `Triagem.custodia` | `inserir_fim`, `fim`, `__iter__`, `reverso` |
| descarte | `Triagem.descarte` | `inserir_fim` |
| trilha percorrida no mapa | `ExploracaoDoMapa.trilha` | `inserir_fim`, `remover_fim` |
| histórico da partida | `Progresso._historico` | `inserir_fim`, `__iter__` |

Atenção a uma pergunta possível: o jogo usa `inserir_fim`, `remover_fim`, `fim`, `__iter__` e `reverso`. As operações `inserir_inicio`, `inserir_em`, `remover_inicio`, `remover` e `buscar` existem porque o enunciado as exige (seção 6.2) e são exercitadas nos testes, não nas fases.

### 1.5 Complexidade

| Estrutura | Operação | Custo | Por quê |
| --- | --- | --- | --- |
| Pilha | `push`, `pop`, `topo`, `esta_vazia`, `len` | O(1) | só mexem em `_topo` e no contador |
| Fila | `enqueue`, `dequeue`, `frente`, `esta_vazia`, `len` | O(1) | uma referência para cada ponta |
| Lista | `inserir_inicio`, `inserir_fim`, `remover_inicio`, `remover_fim`, `inicio`, `fim` | O(1) | referências para as duas pontas e seta `anterior` |
| Lista | `inserir_em`, `remover(item)`, `buscar` | O(n) | precisam caminhar nó a nó |
| todas | percorrer (`for`) | O(n) | visita cada nó uma vez |

Espaço: O(n) em todas, um nó por item.

### 1.6 Perguntas

<details><summary>Por que <code>push</code> e <code>pop</code> são O(1) mesmo com milhares de itens?</summary>

Porque só tocam no nó do topo. `push` cria um nó e troca uma referência; `pop` lê um valor e troca uma referência. Nenhuma das duas percorre a pilha, então o trabalho é o mesmo com 3 ou com 3 milhões de itens.
</details>

<details><summary>Em <code>pop</code>, por que o valor é guardado antes de <code>_topo = _topo.proximo</code>?</summary>

Depois dessa atribuição, nada mais aponta para o nó antigo. Se o valor não tivesse sido copiado para uma variável, não haveria mais como alcançá-lo para devolver.
</details>

<details><summary>Por que <code>len(pilha)</code> é O(1)? Quanto custaria sem <code>_tamanho</code>?</summary>

Porque o contador é atualizado em cada `push` e `pop`, e `__len__` só o devolve. Sem ele seria preciso percorrer todos os nós contando: O(n).
</details>

<details><summary>Por que a fila tem duas referências e a pilha só uma?</summary>

Na pilha, entrada e saída acontecem na mesma ponta. Na fila acontecem em pontas diferentes: remove-se na frente e insere-se no fim. Para as duas serem O(1) é preciso alcançar as duas pontas diretamente. Sem `_fim`, cada `enqueue` caminharia a fila inteira.
</details>

<details><summary>O que acontece se a linha <code>self._fim = None</code> for removida do <code>dequeue</code>?</summary>

Ao esvaziar a fila, `_frente` vira `None` mas `_fim` continua apontando para o nó que saiu. No `enqueue` seguinte, o teste `if self._fim is None` é falso, o novo nó é pendurado no nó morto e `_frente` continua `None`. A fila diz que tem 1 item, mas `dequeue` levanta "fila vazia". O teste `test_fila_pode_ser_reusada_depois_de_esvaziar` pega esse erro.
</details>

<details><summary>Em uma lista simplesmente encadeada, por que se remove na frente e se insere no fim, e não o contrário?</summary>

Para remover um nó é preciso atualizar quem aponta para ele. Na frente isso é trivial: basta avançar `_frente`. No fim, quem aponta para o último é o penúltimo, e sem seta `anterior` só se chega ao penúltimo caminhando desde a frente, O(n). Inserir no fim, por outro lado, só precisa do último, que `_fim` já alcança.
</details>

<details><summary>Por que <code>remover_fim</code> é O(1) na lista dupla?</summary>

Porque o último nó tem `anterior`. `_desligar` faz `self._fim = no.anterior` e `no.anterior.proximo = None` sem percorrer nada.
</details>

<details><summary>Em <code>_desligar</code>, o que significam <code>no.anterior is None</code> e <code>no.proximo is None</code>? E se as duas valerem?</summary>

`anterior is None` quer dizer que o nó é o primeiro; `proximo is None`, que é o último. Se as duas valem, o nó é o único da lista: o primeiro `if` faz `_inicio = None` e o segundo faz `_fim = None`, e a lista fica vazia.
</details>

<details><summary><code>remover(item)</code> é O(n) e <code>_desligar</code> é O(1). De onde vem o O(n)?</summary>

Da procura. `remover` recebe um valor, não um nó, então precisa percorrer a lista até achar o nó que contém esse valor. Se quem chama já tivesse a referência para o nó, remover do meio seria O(1); é o que acontece em `remover_inicio` e `remover_fim`, que já conhecem o nó.
</details>

<details><summary>Como provar que as estruturas não são "uma <code>list</code> disfarçada"?</summary>

Abrindo o `__init__` de cada uma: os únicos atributos são referências para nós (`_topo`; `_frente` e `_fim`; `_inicio` e `_fim`) e um inteiro. Não existe nenhum atributo do tipo `list`, e nenhuma operação usa `append`, `pop` de lista ou índice.
</details>

<details><summary>O que acontece quando se chama <code>pop</code> em pilha vazia durante o jogo?</summary>

A pilha levanta `EstruturaVaziaError`. A camada de jogo captura: em `Triagem.validar`, o `except EstruturaVaziaError` devolve `(False, "a pilha de retenção está vazia")`. O jogador vê a mensagem e nada quebra. É o requisito "operação de remoção em estrutura vazia deve ser tratada sem falha inesperada".
</details>

---

## 2. Registros, embaralhamento e ordenação

> **Em palavras simples**
>
> Um **registro** é uma ficha com seis campos (id, zona, seção, opção, horário, situação). O **lote** é um conjunto de 12 fichas. O programa embaralha as fichas e o jogador precisa colocá-las em ordem.
>
> Implementamos três receitas diferentes para ordenar. Imagine que as fichas são cartas na mesa:
>
> - **Bubble Sort**: percorra as cartas da esquerda para a direita comparando cada uma com a vizinha; se estiverem trocadas, inverta as duas. Repita até fazer uma passada inteira sem trocar nada. É simples e lento.
> - **Merge Sort**: divida o monte ao meio, ordene cada metade do mesmo jeito e depois junte os dois montes ordenados, pegando sempre a menor carta entre as duas que estão no topo.
> - **Quick Sort**: escolha uma carta de referência (o **pivô**). Ponha as menores que ela à esquerda e as outras à direita. A carta de referência já está no lugar certo. Repita em cada lado.
>
> Os três chegam ao mesmo resultado. O que muda é **quanto trabalho** cada um faz, e o programa conta esse trabalho: quantas comparações e quantas movimentações.
>
> **Se só lembrar de uma coisa:** Bubble é O(n²) (dobrou as cartas, quadruplicou o trabalho); Merge e Quick são O(n log n), muito mais rápidos quando há muitas cartas.

Arquivos: [modelo/registro.py](../../modelo/registro.py), [dados/gerador.py](../../dados/gerador.py), [algoritmos/ordenacao.py](../../algoritmos/ordenacao.py).

### 2.1 O registro e a carga

`Registro` ([linha 13](../../modelo/registro.py#L13)) é um `dataclass(frozen=True)` com os seis campos do enunciado: `id_registro`, `zona`, `secao`, `opcao`, `timestamp`, `status`. Dois pontos para saber explicar:

- **`frozen=True`**: um registro nunca muda. Ordenar só troca a posição dos registros dentro do vetor; nenhum campo é alterado. Isso torna impossível "corromper" um registro durante a ordenação.
- **`timestamp` é texto** no formato `"HH:MM:SS"`. Como as partes têm sempre dois dígitos, comparar os textos dá o mesmo resultado que comparar os horários: `"17:59:59" < "18:00:00"`.

O lote é uma `list` do Python: é o "vetor" do enunciado, com acesso por índice.

[`carregar_lote`](../../modelo/registro.py#L24) é a carga, regra **R1.3** (unicidade). Percorre o vetor guardando em um conjunto os ids já vistos. Se um id aparece pela segunda vez, levanta `IdRepetidoError` com o id na mensagem. Se tudo passa, devolve `list(registros)`, uma **cópia** do vetor, para que quem ordena não altere a lista original. Custo O(n).

### 2.2 Gerar e embaralhar com seed

Toda função que sorteia recebe um `rng`, que é um `random.Random(seed)`. Um gerador criado com a mesma seed produz sempre a mesma sequência de números. Por isso a mesma seed dá o mesmo lote, o mesmo embaralhamento e o mesmo mapa. Se o código usasse `random.randint` direto, usaria o gerador global do Python, que qualquer outra parte do programa pode avançar, e a repetição deixaria de ser garantida.

[`gerar_registros(quantidade, rng)`](../../dados/gerador.py#L20):

1. Sorteia os números dos ids com `rng.sample(...)`, que sorteia **sem reposição**: nenhum id se repete.
2. Sorteia zonas (1 a 5), seções (1 a 20) e horários (17:00:00 a 18:59:59).
3. Com 4 registros ou mais, **força dois pares**:
   - posições 0 e 1 com a mesma zona e a mesma seção, e horários diferentes;
   - posições 2 e 3 com o mesmo horário e zonas diferentes.
4. Monta os `Registro`, com opção sorteada entre `101, 202, 303, 404` e status sorteado.

Os pares forçados existem para o enigma funcionar: garantem que ordenar só por horário, só por zona ou só por zona e seção deixa empates, e empate é onde o critério incompleto erra.

[`embaralhar(vetor, rng)`](../../dados/gerador.py#L61) é o **Fisher-Yates**:

```python
for i in range(len(vetor) - 1, 0, -1):
    j = rng.randint(0, i)
    vetor[i], vetor[j] = vetor[j], vetor[i]
```

Vai do fim para o início. Em cada passo sorteia uma posição `j` entre 0 e `i` (inclusive) e troca com a posição `i`. Depois do passo, a posição `i` está decidida e não é mais tocada. Custo O(n): uma troca por posição.

Exemplo real, `['A','B','C','D','E']` com seed 7:

| i | sorteio entre 0 e i | troca | vetor |
| --- | --- | --- | --- |
| 4 | 2 | posições 4 e 2 | A B **E** D **C** |
| 3 | 1 | posições 3 e 1 | A **D** E **B** C |
| 2 | 1 | posições 2 e 1 | A **E** **D** B C |
| 1 | 0 | posições 1 e 0 | **E** **A** D B C |

O sorteio é entre 0 e `i`, e não entre 0 e n−1, porque as posições depois de `i` já foram decididas. Sortear sempre no vetor inteiro faz algumas ordens saírem mais vezes que outras.

### 2.3 O que os três sorts têm em comum

Assinatura: `algoritmo(vetor, chave) -> Metricas`. Todos ordenam **no próprio vetor**, em ordem crescente de `chave(elemento)`, e devolvem os contadores.

- **`chave`** é uma função que recebe um elemento e devolve o que deve ser comparado. Para ordenar por zona e seção, a chave devolve a tupla `(zona, secao)`.
- **Comparação**: toda comparação passa por [`_vem_antes(a, b, chave, metricas)`](../../algoritmos/ordenacao.py#L84), que soma 1 em `metricas.comparacoes` e devolve `chave(a) < chave(b)`. É o único lugar onde dois elementos são comparados.
- **Movimentação**: uma escrita de elemento em uma posição de vetor. Uma troca, feita por [`_trocar`](../../algoritmos/ordenacao.py#L90), escreve em duas posições e soma 2. No Merge Sort, cada cópia para o vetor auxiliar e cada cópia de volta soma 1.
- **Tempo**: medido com `time.perf_counter()` no começo e no fim de cada função.

Nos três exemplos abaixo o vetor é `[5, 2, 4, 1, 3]`. Os passos e os contadores vieram da execução do código.

### 2.4 Bubble Sort

[`bubble_sort`](../../algoritmos/ordenacao.py#L24):

```python
ultimo = len(vetor) - 1
trocou = True
while trocou and ultimo > 0:
    trocou = False
    for i in range(ultimo):
        if _vem_antes(vetor[i + 1], vetor[i], chave, metricas):
            _trocar(vetor, i, i + 1, metricas)
            trocou = True
    ultimo -= 1
```

Cada passada compara vizinhos e troca os que estão invertidos. Ao fim da passada, o maior elemento do trecho "borbulhou" até a última posição, então a passada seguinte pode parar uma posição antes (`ultimo -= 1`). Se uma passada inteira não troca nada (`trocou` continua `False`), o vetor já está em ordem e o laço termina.

| Passada | Comparações | O que aconteceu | Vetor ao fim |
| --- | --- | --- | --- |
| 1 (`ultimo = 4`) | 4 | o 5 foi trocado quatro vezes até o fim | 2 4 1 3 **5** |
| 2 (`ultimo = 3`) | 3 | 4 e 2 em ordem; 4 passa por 1 e por 3 | 2 1 3 **4** 5 |
| 3 (`ultimo = 2`) | 2 | 2 e 1 trocam; 2 e 3 em ordem | 1 2 **3** 4 5 |
| 4 (`ultimo = 1`) | 1 | nenhuma troca: `trocou` fica `False` e o laço para | 1 2 3 4 5 |

Total: 10 comparações e 7 trocas, ou seja, 14 movimentações.

**Complexidade.** No pior caso (ordem inversa) são n−1 passadas com n−1, n−2, …, 1 comparações: n(n−1)/2, portanto **O(n²)**. No melhor caso (já ordenado) a primeira passada não troca nada e o laço para: n−1 comparações e zero movimentações, **O(n)**. No benchmark, 5.000 registros já ordenados custaram 4.999 comparações; em ordem inversa, 12.497.500.

**Estável:** só troca quando o da direita é **estritamente** menor. Dois elementos de chave igual nunca trocam entre si, então mantêm a ordem em que chegaram.

### 2.5 Merge Sort

[`merge_sort`](../../algoritmos/ordenacao.py#L47) cria um vetor auxiliar do mesmo tamanho e chama a função recursiva [`_merge_sort(vetor, auxiliar, inicio, fim, ...)`](../../algoritmos/ordenacao.py#L96), que ordena o trecho `[inicio, fim)` (o `fim` não entra):

```python
if fim - inicio <= 1:        # caso-base: 0 ou 1 elemento já está ordenado
    return
meio = (inicio + fim) // 2
_merge_sort(vetor, auxiliar, inicio, meio, ...)    # ordena a metade esquerda
_merge_sort(vetor, auxiliar, meio, fim, ...)       # ordena a metade direita
_intercalar(vetor, auxiliar, inicio, meio, fim, ...)
```

[`_intercalar`](../../algoritmos/ordenacao.py#L108) junta duas metades que já estão ordenadas. Copia o trecho para o auxiliar e depois preenche o vetor posição por posição, sempre pegando o menor entre o próximo da esquerda e o próximo da direita. Quando uma metade acaba, copia o resto da outra.

```python
elif _vem_antes(auxiliar[direita], auxiliar[esquerda], chave, metricas):
    vetor[k] = auxiliar[direita]      # o da direita é estritamente menor
    direita += 1
else:
    vetor[k] = auxiliar[esquerda]     # em empate entra o da esquerda
    esquerda += 1
```

Divisão de `[5, 2, 4, 1, 3]` (5 elementos, `meio = 2`):

```
[5 2 4 1 3]
 ├─ [5 2]         -> [5] e [2]
 └─ [4 1 3]       -> [4] e [1 3] -> [1] e [3]
```

Intercalações, na ordem em que acontecem:

| Trechos | Esquerda | Direita | Resultado | Vetor inteiro |
| --- | --- | --- | --- | --- |
| [0,1) e [1,2) | 5 | 2 | 2 5 | **2 5** 4 1 3 |
| [3,4) e [4,5) | 1 | 3 | 1 3 | 2 5 4 **1 3** |
| [2,3) e [3,5) | 4 | 1 3 | 1 3 4 | 2 5 **1 3 4** |
| [0,2) e [2,5) | 2 5 | 1 3 4 | 1 2 3 4 5 | **1 2 3 4 5** |

Total: 8 comparações e 24 movimentações. As movimentações se conferem assim: as intercalações têm tamanhos 2, 2, 3 e 5, somando 12 elementos; cada um é copiado para o auxiliar e de volta: 12 × 2 = 24.

**Complexidade.** O vetor é dividido ao meio até sobrar 1 elemento: cerca de log₂ n níveis. Em cada nível, todas as intercalações juntas passam por n elementos. Total **O(n log n)** em qualquer entrada, ordenada ou não. O preço é o vetor auxiliar: **O(n) de espaço extra**. Note na tabela do benchmark que as movimentações do Merge Sort são iguais nas três entradas (123.616 para n = 5.000): ele sempre copia tudo.

**Estável:** em empate entra o elemento da esquerda, que estava antes no vetor.

### 2.6 Quick Sort

[`_quick_sort(vetor, inicio, fim, ...)`](../../algoritmos/ordenacao.py#L135) ordena o trecho `[inicio, fim]` (aqui as duas pontas entram):

```python
while inicio < fim:          # caso-base: com 0 ou 1 elemento o laço não roda
    posicao_pivo = _particionar(vetor, inicio, fim, ...)
    if posicao_pivo - inicio < fim - posicao_pivo:
        _quick_sort(vetor, inicio, posicao_pivo - 1, ...)   # recursão no lado menor (esquerdo)
        inicio = posicao_pivo + 1                           # o laço continua no lado maior
    else:
        _quick_sort(vetor, posicao_pivo + 1, fim, ...)      # recursão no lado menor (direito)
        fim = posicao_pivo - 1
```

A ideia é a de sempre: particiona, depois ordena o lado esquerdo e o lado direito do pivô. O detalhe é **como** os dois lados são ordenados. A função chama a si mesma só para o lado **menor**; o lado maior é resolvido na volta seguinte do `while`, ajustando `inicio` ou `fim`. O resultado e as contagens são os mesmos de duas chamadas recursivas. A vantagem: como o lado menor tem no máximo metade do trecho, a recursão nunca passa de log₂ n níveis. Sem esse cuidado, um vetor com milhares de chaves iguais faria milhares de chamadas empilhadas e o Python interromperia o programa.

[`_particionar`](../../algoritmos/ordenacao.py#L146) faz três coisas:

1. **Escolhe o pivô pela mediana de três.** [`_mediana_de_tres`](../../algoritmos/ordenacao.py#L170) olha o primeiro, o do meio e o último elemento do trecho e devolve o índice do que tem valor intermediário.
2. **Leva o pivô para o fim** do trecho, com uma troca.
3. **Partição de Lomuto.** A variável `fronteira` marca a primeira posição que ainda não recebeu um elemento menor que o pivô. Percorre o trecho; cada elemento menor que o pivô é trocado para a posição `fronteira`, que avança. No final o pivô é trocado para `fronteira`: à esquerda dele ficam os menores, à direita os demais.

```python
fronteira = inicio
for i in range(inicio, fim):
    if _vem_antes(vetor[i], pivo, chave, metricas):
        if i != fronteira:
            _trocar(vetor, i, fronteira, metricas)
        fronteira += 1
if fronteira != fim:
    _trocar(vetor, fronteira, fim, metricas)
return fronteira
```

Passo a passo em `[5, 2, 4, 1, 3]`:

**Primeira partição, trecho [0, 4].** Primeiro = 5, meio = 4, último = 3. A mediana é o 4 (índice 2). O 4 vai para o fim: `5 2 3 1 4`.

| i | elemento | menor que 4? | ação | vetor | fronteira depois |
| --- | --- | --- | --- | --- | --- |
| 0 | 5 | não | nada | 5 2 3 1 4 | 0 |
| 1 | 2 | sim | troca posições 1 e 0 | 2 5 3 1 4 | 1 |
| 2 | 3 | sim | troca posições 2 e 1 | 2 3 5 1 4 | 2 |
| 3 | 1 | sim | troca posições 3 e 2 | 2 3 1 5 4 | 3 |

Pivô para a posição 3: `2 3 1 4 5`. O 4 está no lugar definitivo.

**Segunda partição, trecho [0, 2] = `2 3 1`.** Primeiro = 2, meio = 3, último = 1. A mediana é o 2 (índice 0). Vai para o fim: `1 3 2`. O 1 é menor que 2 e já está na fronteira; o 3 não é. Pivô para a posição 1: `1 2 3`.

Os trechos que sobram têm um elemento só (caso-base). Vetor final: `1 2 3 4 5`. Total: 12 comparações (3 + 4 na primeira partição, 3 + 2 na segunda) e 14 movimentações.

**Por que mediana de três.** O Quick Sort é rápido quando o pivô divide o trecho mais ou menos ao meio. Se o pivô fosse sempre o último elemento, um vetor já ordenado teria como pivô sempre o maior: um lado ficaria com n−1 elementos e o outro vazio, n níveis de recursão, **O(n²)**, e o Python estouraria o limite de recursão em entradas grandes. Com a mediana de três, em vetor ordenado ou invertido o pivô é o elemento do meio e a divisão é equilibrada. O teste `test_quick_com_mediana_de_tres_nao_degenera_em_vetor_ordenado` confere isso com 3.000 elementos.

**Complexidade.** Cada partição custa O(tamanho do trecho). Com divisões equilibradas são log₂ n níveis: **O(n log n)** no caso médio. O pior caso continua sendo **O(n²)**; a mediana de três só o torna raro.

**Limitação conhecida (para dizer com honestidade se perguntarem).** Com muitas chaves **iguais**, a partição de Lomuto manda todos os empatados para o mesmo lado, e o algoritmo cai em O(n²): fica lento, mas termina, porque a recursão só desce pelo lado menor. Não acontece no jogo (12 registros) nem no benchmark (a chave da auditoria não tem empates). A melhoria seria a partição em três vias (menores, iguais, maiores).

**Não é estável:** as trocas levam elementos para longe, passando por cima de outros de chave igual.

### 2.7 `primeira_inversao`

[`primeira_inversao(vetor, chave)`](../../algoritmos/ordenacao.py#L73) percorre o vetor e devolve o primeiro índice `i` em que `vetor[i + 1]` deveria vir antes de `vetor[i]`. Se não acha nenhum, devolve `None`: o vetor está em ordem. É a verificação da regra R1.1 e a origem da mensagem "posição 8: … vem antes de …". Custo O(n).

### 2.8 Os três lado a lado

| | Bubble | Merge | Quick |
| --- | --- | --- | --- |
| Melhor caso | O(n), já ordenado | O(n log n) | O(n log n) |
| Caso médio | O(n²) | O(n log n) | O(n log n) |
| Pior caso | O(n²) | O(n log n) | O(n²) |
| Espaço extra | O(1) | O(n), vetor auxiliar | O(log n) de pilha de recursão |
| Estável | sim | sim | não |
| Recursivo | não | sim | sim |
| `[5,2,4,1,3]`: comparações / movimentações | 10 / 14 | 8 / 24 | 12 / 14 |

Medições com 5.000 registros (de `docs/revisao/dados-para-relatorio.md`):

| Entrada | Bubble | Merge | Quick |
| --- | --- | --- | --- |
| aleatória: comparações | 12.492.550 | 55.282 | 67.184 |
| aleatória: tempo | cerca de 4,3 s | 28 ms | 23 ms |
| já ordenada: comparações | 4.999 | 29.804 | 57.726 |
| inversa: comparações | 12.497.500 | 32.004 | 107.325 |

O que dá para ler nessa tabela: o Bubble faz cerca de 200 vezes mais comparações que os outros na entrada aleatória; na entrada já ordenada ele é o melhor dos três, por causa da parada antecipada; o Merge compara menos que o Quick, mas movimenta mais e precisa do vetor extra. Os tempos valem só para a máquina em que foram medidos.

### 2.9 Perguntas

<details><summary>Por que <code>Registro</code> é <code>frozen=True</code>?</summary>

Para garantir que ordenar só reposiciona os registros. Nenhum algoritmo consegue alterar um campo por engano, e a verificação "nenhum registro foi perdido ou duplicado" pode se apoiar só nos ids.
</details>

<details><summary>Por que a mesma seed gera sempre o mesmo lote?</summary>

Porque todos os sorteios saem do mesmo objeto `random.Random(seed)`, na mesma ordem. Um gerador pseudoaleatório é uma sequência determinada pela semente. O código nunca usa o `random` global.
</details>

<details><summary>No Fisher-Yates, por que sortear entre 0 e <code>i</code> e não entre 0 e n−1?</summary>

As posições depois de `i` já receberam seu elemento definitivo. Sortear só entre as que restam faz cada uma das n! ordens sair com a mesma probabilidade. Sorteando sempre no vetor inteiro, existem nⁿ sequências de sorteios para n! ordens, e a divisão não é exata: algumas ordens saem mais que outras.
</details>

<details><summary>Para que servem os pares forçados nas posições 0–1 e 2–3 do lote?</summary>

Para garantir empates nos critérios incompletos. Dois registros de mesma zona e seção ficam empatados em "por zona" e em "por zona e seção"; dois de mesmo horário e zonas diferentes ficam empatados em "por horário". É no empate que esses critérios deixam a ordem errada.
</details>

<details><summary>No Bubble Sort, por que um vetor já ordenado custa n−1 comparações e zero movimentações?</summary>

A primeira passada compara os n−1 pares de vizinhos e não encontra nenhum invertido. `trocou` continua `False`, a condição do `while` falha e a função termina.
</details>

<details><summary>Para que serve <code>ultimo -= 1</code> no Bubble Sort?</summary>

Depois de cada passada o maior elemento do trecho já está na última posição do trecho. Não há motivo para compará-lo de novo, então a passada seguinte para uma posição antes. Sem isso o algoritmo ainda funcionaria, mas faria comparações inúteis.
</details>

<details><summary>No <code>_intercalar</code>, o que mudaria se, em empate, entrasse o elemento da direita?</summary>

O vetor continuaria ordenado, mas o algoritmo deixaria de ser estável: dois elementos de chave igual sairiam em ordem trocada em relação à entrada. O teste `test_bubble_e_merge_mantem_a_ordem_dos_empatados` falharia.
</details>

<details><summary>Qual é o caso-base da recursão do Merge Sort e do Quick Sort?</summary>

Trecho com zero ou um elemento, que já está ordenado. No Merge: `if fim - inicio <= 1: return`. No Quick: o laço `while inicio < fim` não chega a rodar e a função retorna.
</details>

<details><summary>Por que o Merge Sort é O(n log n) mesmo no pior caso?</summary>

Porque a divisão é sempre ao meio, independentemente dos valores: são sempre cerca de log₂ n níveis, e cada nível intercala n elementos. O Quick Sort não tem essa garantia porque o tamanho das partes depende do pivô.
</details>

<details><summary>O que é a variável <code>fronteira</code> na partição?</summary>

É a primeira posição que ainda não recebeu um elemento menor que o pivô. Tudo o que está antes dela é menor que o pivô. Cada vez que o laço encontra um elemento menor, ele o coloca em `fronteira` e avança. No final, `fronteira` é exatamente onde o pivô deve ficar.
</details>

<details><summary>Por que a mediana de três evita o pior caso em vetor ordenado? Em que entrada o Quick ainda cai em O(n²)?</summary>

Em vetor ordenado, a mediana entre primeiro, meio e último é o elemento do meio, que divide o trecho em duas metades iguais. O pior caso ainda aparece com muitas chaves repetidas: Lomuto põe todos os iguais ao pivô do mesmo lado, e as partes ficam desequilibradas.
</details>

<details><summary>O que significa um algoritmo de ordenação ser estável, e por que isso importa neste jogo?</summary>

Estável é o algoritmo que mantém, entre elementos de chave igual, a ordem em que eles estavam na entrada. Importa porque, com um critério que deixa empates, Bubble e Merge (estáveis) e Quick (instável) podem dar resultados diferentes sem que nenhum esteja "errado". Por isso a chave da auditoria termina com o `id_registro`: não sobra empate, e os três chegam ao mesmo vetor.
</details>

<details><summary>Como vocês sabem que a contagem de comparações está certa?</summary>

Toda comparação entre elementos passa por uma única função, `_vem_antes`, que incrementa o contador. E há testes com valores calculáveis à mão: Bubble em vetor ordenado de 100 dá 99; em ordem inversa de 40 dá 40·39/2 = 780; Merge em 8 elementos dá 48 movimentações (3 níveis × 8 × 2).
</details>

---

## 3. Fase 1 e Fase 2: as regras em cima das estruturas

> **Em palavras simples**
>
> Os capítulos 1 e 2 mostraram as peças. Aqui elas viram jogo.
>
> - **Fase 1**: o jogador escolhe **por qual critério** e **com qual algoritmo** ordenar as fichas. Depois o jogo confere se o resultado ficou na ordem que a auditoria exige. Ele não pergunta "você marcou a opção certa?"; ele **olha o resultado** e procura duas fichas vizinhas fora de ordem.
> - **Fase 2**: seis evidências chegam em uma esteira (a **fila**). O jogador precisa colocá-las na prateleira final (a **lista de custódia**) em ordem crescente do número do lacre. Como elas chegam fora de ordem, existe um cantinho de espera com dois lugares (a **pilha**) e uma lixeira para as inválidas (o **descarte**).
>
> O ponto mais importante das duas fases: **a resposta do enigma não está escrita no programa**. O programa só tem regras ("só entra na custódia quem tem lacre maior que o último"). A solução aparece quando as regras são aplicadas aos dados.
>
> **Se só lembrar de uma coisa:** antes de mover qualquer coisa, o programa **pergunta primeiro se pode**. Se a jogada é inválida, nada sai do lugar e o jogador recebe o motivo.

### 3.1 Fase 1 — O Arquivo Embaralhado

Arquivo: [jogo/fase1.py](../../jogo/fase1.py).

**O enigma.** A auditoria só aceita o lote ordenado por zona, depois por seção e, em caso de empate, por horário. O jogador escolhe um critério entre quatro e um algoritmo entre três. Só o critério completo resolve.

**Os critérios são funções de chave.** Cada uma recebe um registro e devolve uma tupla:

| Critério no menu | Função | Chave devolvida |
| --- | --- | --- |
| 1. Por horário | [`chave_horario`](../../jogo/fase1.py#L20) | `(timestamp,)` |
| 2. Por zona | `chave_zona` | `(zona,)` |
| 3. Por zona e seção | `chave_zona_secao` | `(zona, secao)` |
| 4. Por zona, seção e horário | [`chave_auditoria`](../../jogo/fase1.py#L35) | `(zona, secao, timestamp, id_registro)` |

O Python compara tuplas campo a campo: primeiro a zona; se empatar, a seção; se empatar, o horário. Isso é a "chave composta" que o enunciado pede.

**Por que o `id_registro` está no fim da chave da auditoria.** Sem ele, dois registros com mesma zona, seção e horário ficariam empatados, e algoritmos estáveis e instáveis poderiam devolvê-los em ordens diferentes. Com o id (que é único), nunca há empate: a ordem é total e os três algoritmos chegam exatamente ao mesmo vetor.

**As três regras verificáveis**

| Regra | O que diz | Onde está |
| --- | --- | --- |
| R1.1 Ordem | não existe par de vizinhos fora de ordem pela chave da auditoria | `primeira_inversao(ordenado, chave_auditoria)` devolve `None`, dentro de [`ordenar_lote`](../../jogo/fase1.py#L89) |
| R1.2 Integridade | mesmo tamanho e mesmo conjunto de ids antes e depois | [`verificar_integridade`](../../jogo/fase1.py#L109) |
| R1.3 Unicidade | id repetido é recusado antes de qualquer ordenação | `carregar_lote`, chamada em [`preparar_lote`](../../jogo/fase1.py#L75) |

**`ordenar_lote(lote, indice_criterio, indice_algoritmo)`** copia o lote, ordena a cópia com o critério e o algoritmo escolhidos e devolve um `ResultadoOrdenacao` com o vetor ordenado, as métricas, `posicao_inversao` (R1.1) e `integro` (R1.2). A propriedade `aprovado` é `posicao_inversao is None and integro`.

Ponto central para a apresentação: **o selo não depende de "o jogador escolheu a opção 4"**. Não existe esse `if` no código. O lote é ordenado pelo critério que o jogador escolheu e depois é **conferido pela regra da auditoria**. Se o resultado estiver em ordem, passa; se não, a mensagem mostra o primeiro ponto errado.

Exemplo real, seed 2042, critério 3 (zona e seção) com Bubble Sort:

```
Lote RECUSADO. Primeiro ponto fora de ordem:
  posição 8: zona 04 seção 010 horário 17:56:10 (VR-9873)
  vem antes de zona 04 seção 010 horário 17:48:38 (VR-5495)
```

Os dois registros têm a mesma zona e a mesma seção. O critério 3 os considera empatados e os deixa na ordem em que chegaram, que está errada pelo horário.

**`preparar_lote(seed)`** ([linha 75](../../jogo/fase1.py#L75)):

```python
rng = random.Random(seed)
lote = carregar_lote(gerar_registros(TAMANHO_DO_LOTE, rng))
embaralhar(lote, rng)
while not _criterios_incompletos_falham(lote):
    embaralhar(lote, rng)
return lote
```

O laço `while` precisa de explicação. Ter empates no lote não basta para o critério 3 falhar: se os dois registros empatados chegarem, por acaso, já na ordem certa de horário, um algoritmo estável os mantém assim e o lote passa "por sorte". [`_criterios_incompletos_falham`](../../jogo/fase1.py#L136) ordena cópias do lote com cada um dos 3 critérios incompletos e cada um dos 3 algoritmos (9 ordenações) e confere que todas deixam alguma inversão. Se alguma passaria, o lote é embaralhado de novo **com o mesmo gerador**, então a seed continua determinando o resultado.

### 3.2 Fase 2 — A Central de Triagem: os dados

Arquivos: [jogo/regras_triagem.py](../../jogo/regras_triagem.py), [jogo/fase2.py](../../jogo/fase2.py), [dados/triagem.json](../../dados/triagem.json).

As seis evidências chegam na fila nesta ordem. Os lacres estão no JSON, não no código.

| Evidência | Status | Lacre |
| --- | --- | --- |
| E1 | CONFERIDA | 3 |
| E2 | CONFERIDA | 1 |
| E3 | DIVERGENTE | 0 |
| E4 | CONFERIDA | 2 |
| E5 | DIVERGENTE | 0 |
| E6 | CONFERIDA | 4 |

Cinco estruturas, todas próprias:

| Atributo de `Triagem` | Estrutura | Papel |
| --- | --- | --- |
| `fila` | `Fila` | evidências esperando; só a da frente pode ser movida |
| `retencao` | `Pilha` | guarda até 2 evidências; só o topo sai |
| `custodia` | `ListaDupla` | a trilha final, em ordem crescente de lacre |
| `descarte` | `ListaDupla` | as divergentes |
| `historico` | `Pilha` | as ações válidas já feitas, para desfazer |

### 3.3 Os validadores

Cada um recebe a estrutura de destino e a evidência e devolve `(permitido, mensagem)`. **Nenhum altera nada.**

[`pode_custodiar(lista, evidencia)`](../../jogo/regras_triagem.py#L13):

```python
if evidencia.status != CONFERIDA:
    return False, "... não pode entrar na custódia: está DIVERGENTE"
if not lista.esta_vazia():
    ultima = lista.fim()
    if evidencia.ordem_custodia <= ultima.ordem_custodia:
        return False, "... o lacre 1 não é maior que o lacre 3 de E1, a última da lista"
return True, ...
```

[`pode_reter(pilha, evidencia, capacidade)`](../../jogo/regras_triagem.py#L31): recusa se `len(pilha) >= capacidade`.

[`pode_descartar(evidencia)`](../../jogo/regras_triagem.py#L44): só aceita `DIVERGENTE`.

**De onde sai a sequência E2 → E4 → E1 → E6.** De lugar nenhum do código. A custódia só aceita lacre **maior que o último**. Logo a lista final precisa estar em ordem crescente de lacre: 1 (E2), 2 (E4), 3 (E1), 4 (E6). É a única ordem em que as quatro conferidas cabem. Se alguém trocar os lacres no JSON, a solução muda sem tocar em uma linha de código.

`pode_custodiar` olha só `lista.fim()`, e isso basta: a lista sempre esteve em ordem crescente, então ser maior que o último é ser maior que todos. Por isso o validador é O(1).

### 3.4 As ações

| Ação | Movimento | Validador |
| --- | --- | --- |
| Consultar | nenhum; só lê `fila.frente()` | sempre permitida |
| ACEITAR | frente da fila → fim da custódia | `pode_custodiar` |
| RETER | frente da fila → topo da pilha | `pode_reter` |
| RECUPERAR | topo da pilha → fim da custódia | `pode_custodiar`, aplicado ao topo |
| DESCARTAR | frente da fila → descarte | `pode_descartar` |
| Desfazer | reverte a última ação válida | histórico não vazio |

[`Triagem.validar(tipo)`](../../jogo/fase2.py#L51) descobre qual evidência seria movida (o topo da pilha para RECUPERAR, a frente da fila para as outras) usando `topo()` ou `frente()`, que **não removem**. Se a estrutura de origem está vazia, o `except EstruturaVaziaError` devolve a mensagem. Depois chama o validador certo.

[`Triagem.executar(tipo)`](../../jogo/fase2.py#L71):

```python
permitido, mensagem = self.validar(tipo)
if not permitido:
    return False, mensagem          # nada foi mexido
# só agora os itens saem do lugar
if tipo == ACEITAR:
    evidencia = self.fila.dequeue()
    self.custodia.inserir_fim(evidencia)
...
self.historico.push(Acao(tipo, evidencia))
return True, mensagem
```

A ordem é o que garante a regra "jogada inválida nunca altera estado": a validação vem **antes** de qualquer `dequeue` ou `pop`. Uma ação recusada também não entra no histórico.

### 3.5 A solução, passo a passo

Estados reais devolvidos por `Triagem.retrato()` (fila da frente para o fim; pilha do topo para a base):

| Ação | Fila | Pilha | Custódia | Descarte |
| --- | --- | --- | --- | --- |
| início | E1 E2 E3 E4 E5 E6 | — | — | — |
| RETER (E1) | E2 E3 E4 E5 E6 | E1 | — | — |
| ACEITAR (E2, lacre 1) | E3 E4 E5 E6 | E1 | E2 | — |
| DESCARTAR (E3) | E4 E5 E6 | E1 | E2 | E3 |
| ACEITAR (E4, lacre 2) | E5 E6 | E1 | E2 E4 | E3 |
| DESCARTAR (E5) | E6 | E1 | E2 E4 | E3 E5 |
| RECUPERAR (E1, lacre 3) | E6 | — | E2 E4 E1 | E3 E5 |
| ACEITAR (E6, lacre 4) | — | — | E2 E4 E1 E6 | E3 E5 |

**Por que é preciso reter E1.** E1 tem lacre 3 e é a primeira da fila. Se entrar na custódia agora, E2 (lacre 1) e E4 (lacre 2) nunca mais entram. E1 precisa esperar na pilha até E2 e E4 passarem.

[`venceu()`](../../jogo/fase2.py#L129): fila vazia, pilha vazia e `len(custodia)` igual ao número de evidências CONFERIDAS.

### 3.6 Um beco sem saída

A jogada "aceitar E1 logo de cara" é **válida** (lista vazia aceita qualquer conferida), então o jogo não a impede. Execução real:

| Ação | Resultado | Fila | Pilha (topo → base) | Custódia |
| --- | --- | --- | --- | --- |
| ACEITAR | E1 aceita | E2 E3 E4 E5 E6 | — | E1 |
| ACEITAR | **recusada**: "E2 não pode entrar na custódia: o lacre 1 não é maior que o lacre 3 de E1" | igual | igual | igual |
| RETER | E2 retida | E3 E4 E5 E6 | E2 | E1 |
| DESCARTAR | E3 descartada | E4 E5 E6 | E2 | E1 |
| RETER | E4 retida | E5 E6 | E4 E2 | E1 |
| RETER | **recusada**: "a pilha de retenção já está cheia (2 itens)" | igual | igual | igual |
| DESCARTAR | E5 descartada | E6 | E4 E2 | E1 |
| ACEITAR | E6 aceita | — | E4 E2 | E1 E6 |

Agora a fila está vazia e o topo da pilha (E4, lacre 2) não entra depois de E6 (lacre 4). Nenhuma ação é aceita: [`sem_saida()`](../../jogo/fase2.py#L146) devolve `True` (não venceu e [`acoes_possiveis()`](../../jogo/fase2.py#L137) está vazia). O jogo avisa e oferece desfazer ou reiniciar.

### 3.7 Desfazer por reexecução

[`Triagem.desfazer()`](../../jogo/fase2.py#L101):

```python
desfeita = self.historico.pop()                 # 1. tira a ação mais recente
a_reaplicar = Pilha()
while not self.historico.esta_vazia():          # 2. despeja o resto em outra pilha
    a_reaplicar.push(self.historico.pop())
self._montar_estruturas()                       # 3. volta tudo ao estado inicial
while not a_reaplicar.esta_vazia():             # 4. refaz as ações, da mais antiga
    self.executar(a_reaplicar.pop().tipo)       #    para a mais nova
```

Exemplo: o histórico tem RETER E1, ACEITAR E2, DESCARTAR E3 (o topo é a mais recente).

```
histórico (topo à esquerda):   DESCARTAR E3 | ACEITAR E2 | RETER E1

1. pop  -> sai DESCARTAR E3 (é a ação desfeita)
   histórico:                  ACEITAR E2 | RETER E1

2. despeja na pilha auxiliar: sai ACEITAR E2, depois RETER E1
   auxiliar (topo à esquerda): RETER E1 | ACEITAR E2
   histórico:                  vazio

3. estruturas voltam ao início: fila E1 E2 E3 E4 E5 E6, o resto vazio

4. pop na auxiliar -> RETER; executar(RETER)     -> empilha RETER E1 no histórico
   pop na auxiliar -> ACEITAR; executar(ACEITAR) -> empilha ACEITAR E2
   histórico:                  ACEITAR E2 | RETER E1
```

O passo 2 é o detalhe elegante: passar de uma pilha para outra **inverte a ordem**. A ação mais antiga, que estava no fundo do histórico, fica no topo da auxiliar e é a primeira a ser reaplicada.

**Por que reexecutar em vez de fazer a ação inversa.** O inverso de ACEITAR ou RETER seria devolver a evidência para a **frente** da fila. Uma fila só aceita inserção no fim; inserir na frente quebraria o FIFO e exigiria um método que a `Fila` não deve ter. Reexecutando, só se usam `enqueue`, `dequeue`, `push` e `pop`. O custo é O(n) no tamanho do histórico, que aqui tem no máximo algumas ações.

### 3.8 Os números do enigma

O teste `TestEspacoDeEstados`, em [tests/test_triagem.py](../../tests/test_triagem.py), explora todas as sequências de jogadas possíveis usando só `Triagem.executar` e confirma:

| Medida | Valor |
| --- | --- |
| configurações alcançáveis | 48 |
| becos sem saída | 11 |
| configurações de vitória | 1 (custódia E2, E4, E1, E6) |
| menor número de ações até a vitória | 7 |

### 3.9 Perguntas

<details><summary>Por que o selo da Fase 1 não é dado por "escolheu a opção 4"?</summary>

Porque isso seria uma resposta fixa no código. O selo depende de duas regras verificáveis aplicadas ao resultado: `primeira_inversao(ordenado, chave_auditoria)` ser `None` e `verificar_integridade` ser verdadeira. O jogo confere o que foi produzido, não o que foi escolhido.
</details>

<details><summary>O que é uma chave composta e como o Python a compara?</summary>

É uma tupla com vários campos, como `(zona, secao, timestamp, id_registro)`. O Python compara o primeiro campo; se for igual, o segundo; e assim por diante. Assim "por zona, depois seção, depois horário" vira uma única comparação `chave(a) < chave(b)`.
</details>

<details><summary>Por que ordenar por "zona e seção" poderia passar por sorte, e como o código impede?</summary>

Registros empatados em zona e seção ficam, num algoritmo estável, na ordem em que chegaram. Se por acaso chegaram em ordem de horário, o lote sairia certo mesmo com o critério incompleto. `preparar_lote` testa os 3 critérios incompletos com os 3 algoritmos e reembaralha, com o mesmo gerador da seed, até todos deixarem alguma inversão.
</details>

<details><summary>O que o <code>id_registro</code> no fim da chave garante ao comparar Quick com Merge?</summary>

Que não existe empate. Sem empate, estabilidade não faz diferença, e os três algoritmos produzem exatamente o mesmo vetor. É o que o teste `test_os_tres_dao_o_mesmo_resultado` confere.
</details>

<details><summary>Onde a sequência E2 → E4 → E1 → E6 está escrita no código do jogo?</summary>

Em lugar nenhum de `jogo/`. Ela decorre dos lacres em `dados/triagem.json` e da regra de `pode_custodiar` (lacre maior que o último). A sequência só aparece em `tests/`, como valor esperado.
</details>

<details><summary>Por que <code>pode_custodiar</code> olha só a última evidência da lista?</summary>

Porque a lista só cresce por essa regra, então está sempre em ordem crescente de lacre. Ser maior que o último é ser maior que todos. Isso mantém a validação em O(1).
</details>

<details><summary>O que garante que uma jogada recusada não tira nenhum item do lugar?</summary>

Em `executar`, a chamada a `validar` vem antes de qualquer `dequeue` ou `pop`, e `validar` só usa `frente()` e `topo()`, que leem sem remover. Se a validação falha, a função retorna antes de mover qualquer coisa. O teste `conferir_recusa` compara o retrato das estruturas antes e depois.
</details>

<details><summary>No desfazer, por que as ações passam por uma segunda pilha?</summary>

Porque precisam ser reaplicadas da mais antiga para a mais nova, e a pilha entrega da mais nova para a mais antiga. Despejar uma pilha em outra inverte a ordem.
</details>

<details><summary>Por que desfazer custa O(n) e que operação "proibida" a ação inversa exigiria?</summary>

Custa O(n) porque refaz todas as ações anteriores. A ação inversa exigiria inserir na frente da fila, o que quebra o contrato FIFO.
</details>

<details><summary>O jogo impede o jogador de entrar em um beco?</summary>

Não, porque as jogadas que levam ao beco são válidas pelas regras. O jogo detecta o beco depois (`sem_saida`: não venceu e nenhuma ação é aceita), avisa e oferece desfazer ou reiniciar.
</details>

<details><summary>Qual pilha é usada para quê na Fase 2?</summary>

São três usos da mesma classe `Pilha`: `retencao` (a pilha do enigma, com capacidade 2, checada pelo validador), `historico` (ações válidas, para desfazer) e uma pilha auxiliar temporária dentro de `desfazer`.
</details>

---

## 4. Grafo e buscas

> **Em palavras simples**
>
> Um **grafo** é um mapa de metrô: as estações são os **vértices** e as ligações entre elas são as **arestas**. No programa, o mapa é guardado assim: para cada estação, a lista das estações vizinhas. Isso se chama **lista de adjacência**.
>
> **Buscar** é achar um caminho de uma estação até outra. Há duas estratégias:
>
> - **BFS (busca em largura)**: funciona como uma onda na água. Primeiro olha todas as estações a 1 parada de distância, depois todas a 2 paradas, depois a 3. Quando encontra o destino, encontrou pelo caminho com **menos paradas**. Usa uma **fila** para lembrar o que falta olhar.
> - **DFS (busca em profundidade)**: funciona como alguém em um labirinto que segue sempre pelo primeiro corredor, até não dar mais, e então volta até a última bifurcação e tenta o corredor seguinte. Encontra **um** caminho, que pode não ser o mais curto. Usa uma **pilha** (ou recursão) para lembrar por onde voltar.
>
> Nas duas, o programa anota os lugares já visitados para não andar em círculos.
>
> **Se só lembrar de uma coisa:** o código da BFS e o da DFS são praticamente iguais. A única diferença é a estrutura que guarda "o que falta olhar": **fila na BFS, pilha na DFS**. É a fila que faz a BFS achar o caminho mais curto.

Arquivos: [modelo/grafo.py](../../modelo/grafo.py), [algoritmos/busca.py](../../algoritmos/busca.py).

### 4.1 O grafo: lista de adjacência

Um grafo é um conjunto de vértices (os locais) e arestas (as conexões). O [`Grafo`](../../modelo/grafo.py#L15) guarda, para cada vértice, a **lista das arestas que saem dele**. É a representação por lista de adjacência.

```python
self._adjacencia: dict[str, list[Aresta]] = {}     # "A" -> [Aresta("B"), Aresta("C")]
```

[`Aresta`](../../modelo/grafo.py#L7) é um `dataclass(frozen=True)` com `destino`, `custo` (padrão 1) e `porta` (a pista exigida para atravessar, ou `None`).

O grafo de 6 vértices do enunciado (A–B, A–C, B–D, C–D, C–E, D–F, E–F):

```
      B ------- D
     /         / \
    A         /   F
     \       /   /
      C ---------E
```

Na lista de adjacência ele fica assim:

```
A: B, C
B: A, D
C: A, D, E
D: B, C, F
E: C, F
F: D, E
```

**O grafo é não dirigido.** [`adicionar_aresta(origem, destino)`](../../modelo/grafo.py#L37) insere a ligação nas **duas** listas: `destino` na lista de `origem` e `origem` na lista de `destino`. Os corredores valem nos dois sentidos; o que restringe o movimento no jogo são as portas, não a direção.

**Os vizinhos ficam em ordem alfabética.** [`_inserir_em_ordem`](../../modelo/grafo.py#L96) acha a posição certa caminhando na lista e insere ali (uma inserção ordenada, sem `sort`). Isso fixa a ordem em que as buscas visitam os vizinhos: a mesma entrada dá sempre a mesma ordem de visita, e os testes podem conferir valores exatos.

Outros cuidados de `adicionar_aresta`: aresta repetida é ignorada (vale a primeira); vértice desconhecido e laço no próprio vértice levantam `ValueError`.

**Por que lista e não matriz de adjacência.**

| | Lista de adjacência | Matriz de adjacência |
| --- | --- | --- |
| Espaço | O(V + E) | O(V²) |
| Listar os vizinhos de um vértice | O(grau do vértice) | O(V): percorre a linha inteira |
| Saber se existe a aresta u–v | O(grau de u) | O(1) |

O mapa do jogo tem 9 vértices e 12 arestas, de 36 possíveis: é esparso. E a operação que a busca mais faz é "quais são os vizinhos deste vértice?", que na lista custa só o grau.

Cada vértice guarda também um nome e, se houver, a pista que está nele (`grafo.nome(v)` e `grafo.pista(v)`). [`Mapa`](../../modelo/grafo.py#L105) junta o grafo com o início, o destino e a energia inicial.

### 4.2 O que as buscas recebem e devolvem

As três buscas têm a mesma assinatura:

```python
bfs(inicial, eh_objetivo, sucessores, visitados) -> ResultadoBusca
```

| Parâmetro | O que é |
| --- | --- |
| `inicial` | o estado de partida |
| `eh_objetivo(estado)` | função que diz se o estado é o objetivo |
| `sucessores(estado)` | função que devolve a lista de pares `(estado seguinte, custo do passo)` |
| `visitados` | o controle de estados já vistos; a busca só usa `visitados.inserir(chave)`, que devolve `False` se a chave já estava lá. No jogo é a `ArvoreAVL` |

As buscas são **genéricas**: não importam nada de `jogo/`. A única coisa que exigem do estado é o método `chave()`, que devolve uma tupla cujo primeiro campo é a posição. No grafo simples dos testes o estado é só a posição; no jogo é o `Estado` completo (capítulo 5).

[`ResultadoBusca`](../../algoritmos/busca.py#L29):

| Campo | Significado |
| --- | --- |
| `caminho` | lista de posições do início ao objetivo; `None` se não achou |
| `custo` | soma dos custos dos passos do caminho |
| `estados_expandidos` | quantos estados foram aceitos pelo controle de visitados e examinados |
| `estados_repetidos` | quantos foram barrados por já terem sido vistos |
| `max_fronteira` | maior tamanho da fila (BFS) ou da pilha (DFS iterativa); na DFS recursiva, a maior profundidade de recursão |
| `ordem_visita` | as chaves, na ordem em que foram expandidas |
| `arvore` | dicionário chave do filho → chave do pai: é a **árvore de busca** |
| `tempo_ms` | tempo medido com `perf_counter` |
| `barrados` | pares (chave do pai, chave repetida), para desenhar os repetidos na árvore |

### 4.3 BFS: busca em largura

[`bfs`](../../algoritmos/busca.py#L56), sem as linhas de medição:

```python
fronteira = Fila()
fronteira.enqueue((inicial, None, 0))        # (estado, chave do pai, custo acumulado)

while not fronteira.esta_vazia():
    estado, chave_pai, custo = fronteira.dequeue()
    chave = estado.chave()
    if not visitados.inserir(chave):         # já foi visto: descarta
        _registrar_repetido(resultado, chave_pai, chave)
        continue
    _registrar_expandido(resultado, chave_pai, chave)   # conta, anota a ordem e o pai
    if eh_objetivo(estado):
        resultado.caminho = _reconstruir_caminho(resultado.arvore, chave)
        resultado.custo = custo
        break
    for sucessor, custo_do_passo in sucessores(estado):
        fronteira.enqueue((sucessor, chave, custo + custo_do_passo))
```

A **fronteira** é o conjunto de estados descobertos e ainda não examinados. Na BFS ela é a `Fila` própria. Como a fila é FIFO, os estados saem na ordem em que foram descobertos: primeiro todos a 1 passo do início, depois todos a 2 passos, e assim por diante. Por isso o primeiro objetivo que sai da fila é o de **menos passos**.

Um detalhe do nosso código que vocês precisam saber dizer: **o teste de visitado acontece quando o estado sai da fila, não quando entra**. Consequência: o mesmo estado pode estar na fila mais de uma vez. Quando a segunda cópia sai, a AVL recusa a inserção e ela é contada em `estados_repetidos`. É assim que o número de repetidos barrados é medido.

**Passo a passo no grafo de 6 vértices, de A até F:**

| Passo | Sai da fila | Novo? | Entram na fila | Fila depois (frente → fim) |
| --- | --- | --- | --- | --- |
| 1 | A | sim | B, C | B C |
| 2 | B | sim | A, D | C A D |
| 3 | C | sim | A, D, E | A D A D E |
| 4 | A | repetido | — | D A D E |
| 5 | D | sim | B, C, F | A D E B C F |
| 6 | A | repetido | — | D E B C F |
| 7 | D | repetido | — | E B C F |
| 8 | E | sim | C, F | B C F C F |
| 9 | B | repetido | — | C F C F |
| 10 | C | repetido | — | F C F |
| 11 | F | sim, e é o objetivo | — | fim |

Resultado: ordem de visita **A B C D E F**, 6 expandidos, 5 repetidos, maior fila 6 (no passo 5).

A árvore de busca guarda o pai de cada estado: `B←A`, `C←A`, `D←B`, `E←C`, `F←D`. O caminho é reconstruído subindo a partir de F: F, D, B, A. Invertendo: **A-B-D-F**, custo 3.

### 4.4 Reconstruir o caminho

[`_reconstruir_caminho(arvore, chave_final)`](../../algoritmos/busca.py#L197):

```python
pilha = Pilha()
chave = chave_final
while chave is not None:
    pilha.push(chave[0])          # o primeiro campo da chave é a posição
    chave = arvore[chave]         # sobe para o pai
caminho = []
while not pilha.esta_vazia():
    caminho.append(pilha.pop())
```

Subindo do objetivo até a raiz, as posições aparecem de trás para frente. Empilhar e desempilhar inverte a ordem. Custo: um passo por nível da árvore.

### 4.5 DFS: busca em profundidade

**Recursiva.** [`dfs_recursiva`](../../algoritmos/busca.py#L128) chama [`_visitar`](../../algoritmos/busca.py#L142):

```python
def _visitar(estado, chave_pai, custo, profundidade, ...):
    chave = estado.chave()

    # Caso-base 1: estado repetido. Não é expandido de novo.
    if not visitados.inserir(chave):
        _registrar_repetido(resultado, chave_pai, chave)
        return False

    _registrar_expandido(resultado, chave_pai, chave)

    # Caso-base 2: o estado é o objetivo.
    if eh_objetivo(estado):
        resultado.caminho = _reconstruir_caminho(resultado.arvore, chave)
        resultado.custo = custo
        return True

    # Chamada recursiva: uma para cada sucessor, na ordem recebida.
    for sucessor, custo_do_passo in sucessores(estado):
        encontrou = _visitar(sucessor, chave, custo + custo_do_passo, profundidade + 1, ...)
        # Retorno: assim que um filho encontra o objetivo, o True sobe.
        if encontrou:
            return True

    # Caso-base 3: nenhum sucessor levou ao objetivo.
    return False
```

Os três elementos que o enunciado pede para identificar:

- **Casos-base** (onde a função retorna sem chamar a si mesma): estado repetido; estado é o objetivo; acabaram os sucessores.
- **Chamada recursiva**: uma por sucessor, com profundidade + 1 e custo acumulado.
- **Condição de retorno**: `if encontrou: return True`. O `True` sobe por todas as chamadas pendentes e a busca para na **primeira** solução.

Aqui a "pilha" da DFS é a própria pilha de chamadas do Python.

**Passo a passo no mesmo grafo:**

```
visitar(A)                     novo; sucessores B, C
  visitar(B)                   novo; sucessores A, D
    visitar(A)                 repetido -> False
    visitar(D)                 novo; sucessores B, C, F
      visitar(B)               repetido -> False
      visitar(C)               novo; sucessores A, D, E
        visitar(A)             repetido -> False
        visitar(D)             repetido -> False
        visitar(E)             novo; sucessores C, F
          visitar(C)           repetido -> False
          visitar(F)           novo e é o objetivo -> True
        True sobe por E, C, D, B e A
```

Ordem de visita **A B D C E F**, 6 expandidos, 5 repetidos, caminho **A-B-D-C-E-F**, custo 5. A DFS entrou em C a partir de D antes de olhar o F que estava logo ali: ela vai fundo no primeiro vizinho e só depois tenta os outros.

**Iterativa.** [`dfs_iterativa`](../../algoritmos/busca.py#L91) é o mesmo laço da BFS trocando a `Fila` pela `Pilha` própria. Uma única diferença:

```python
proximos = sucessores(estado)
for indice in range(len(proximos) - 1, -1, -1):     # de trás para frente
    fronteira.push(...)
```

Os sucessores são empilhados de trás para frente para que o **primeiro** da lista fique no topo e saia primeiro. Assim a ordem de visita é idêntica à da versão recursiva (o teste `test_iterativa_visita_na_mesma_ordem_da_recursiva` confere).

Pilha (base → topo) no mesmo exemplo: `[A]` → `[C B]` → `[C D A]` → `[C F C B]` → `[C F E D A]` → `[C F F C]` → objetivo. Maior pilha: 5.

### 4.6 BFS × DFS no mesmo grafo

| | BFS | DFS |
| --- | --- | --- |
| Fronteira | fila (FIFO) | pilha (LIFO) ou recursão |
| Ordem de visita | A B C D E F | A B D C E F |
| Caminho | A-B-D-F (3 arestas) | A-B-D-C-E-F (5 arestas) |
| Garante o caminho com menos arestas | sim | não: devolve o primeiro que achar |
| Memória | guarda uma camada inteira na fila | guarda só o ramo atual (mais os irmãos pendentes) |

**Cuidado com a frase "a BFS acha o menor caminho".** O correto é: a BFS acha o caminho com o **menor número de arestas**. Isso só coincide com o menor custo quando todas as arestas custam o mesmo. O teste `test_bfs_minimiza_arestas_e_nao_custo` mostra o contraexemplo: A–C direto custa 10, A–B–C custa 2, e a BFS devolve A–C. No jogo todo movimento custa 1, então menos arestas é também menos energia.

### 4.7 Complexidade

Cada estado é expandido no máximo uma vez (o controle de visitados garante), e cada aresta gera uma inserção na fronteira. As três buscas fazem **O(V + E)** operações de fronteira, onde V é o número de estados alcançáveis e E o de transições entre eles. Cada estado retirado da fronteira custa ainda uma inserção no controle de visitados: com a AVL, O(log n). Total com a AVL: O((V + E) · log V).

### 4.8 Perguntas

<details><summary>Por que cada ligação aparece em duas listas, e por que <code>total_de_arestas</code> divide por 2?</summary>

O grafo é não dirigido: se dá para ir de A a B, dá para voltar. A ligação A–B é guardada como B na lista de A e A na lista de B. Somando os tamanhos de todas as listas, cada ligação é contada duas vezes; por isso a divisão.
</details>

<details><summary>Para que manter os vizinhos em ordem alfabética?</summary>

Para a ordem de visita das buscas ser sempre a mesma. O grafo seria o mesmo em qualquer ordem, mas a DFS, por exemplo, devolveria caminhos diferentes. Com a ordem fixa, os testes conferem ordens de visita calculadas à mão.
</details>

<details><summary>Por que lista de adjacência e não matriz?</summary>

O mapa é esparso (12 arestas de 36 possíveis) e a busca precisa listar os vizinhos de um vértice, o que na lista custa o grau do vértice e na matriz custa V. A lista também ocupa O(V + E) em vez de O(V²).
</details>

<details><summary>O que é a "fronteira" de uma busca?</summary>

O conjunto de estados já descobertos e ainda não examinados. Na BFS fica em uma fila; na DFS, em uma pilha (ou na pilha de chamadas da recursão). A única diferença entre BFS e DFS iterativa no nosso código é essa estrutura.
</details>

<details><summary>Por que a BFS devolve A-B-D-F e a DFS devolve A-B-D-C-E-F no mesmo grafo?</summary>

A fila entrega os estados por ordem de descoberta, então a BFS termina cada "camada" de distância antes de passar à seguinte e encontra F a 3 passos. A pilha entrega o descoberto mais recentemente, então a DFS desce por um ramo até o fim: de D ela entra em C (vizinho anterior a F na ordem alfabética, depois de B repetido) e só chega a F passando por E.
</details>

<details><summary>Quais são os casos-base, a chamada recursiva e a condição de retorno da DFS recursiva?</summary>

Casos-base: o estado é repetido (devolve `False`); o estado é o objetivo (devolve `True`); os sucessores acabaram sem achar (devolve `False`). Chamada recursiva: uma chamada a `_visitar` para cada sucessor. Condição de retorno: `if encontrou: return True`, que faz o resultado subir por todas as chamadas e encerra a busca na primeira solução.
</details>

<details><summary>Por que a DFS iterativa empilha os sucessores de trás para frente?</summary>

Para o primeiro sucessor da lista ficar no topo e ser o próximo a sair, como aconteceria na recursão. Sem isso, a iterativa exploraria primeiro o último vizinho e a ordem de visita seria outra.
</details>

<details><summary>O que é a árvore de busca e onde ela está no código?</summary>

É o registro de quem descobriu quem: cada estado expandido aponta para o estado a partir do qual foi alcançado. Está no dicionário `arvore` do `ResultadoBusca` (chave do filho → chave do pai). Serve para reconstruir o caminho e é desenhada com recuo por `render.desenhar_arvore_de_busca`.
</details>

<details><summary>Em que condição a BFS encontra também o caminho de menor custo?</summary>

Quando todas as arestas têm o mesmo custo. Com custos diferentes ela continua achando o de menos arestas, que pode ser mais caro. Há um teste com esse contraexemplo. No jogo, todo movimento custa 1.
</details>

<details><summary>Por que o teste de visitado é feito ao tirar o estado da fronteira?</summary>

Foi a regra definida na arquitetura: antes de expandir um estado, a busca tenta inserir a chave na AVL e só segue se a inserção for aceita. O efeito prático é que cópias do mesmo estado podem ficar na fronteira e são contadas como "repetidos barrados" quando saem. A resposta da busca é a mesma; o que muda é que a fronteira fica um pouco maior.
</details>

<details><summary>O que a busca precisa saber sobre o jogo?</summary>

Nada. Ela recebe o estado inicial e duas funções, e exige só que o estado tenha `chave()`. Os mesmos três algoritmos rodam no grafo de 6 vértices dos testes e no espaço de estados do jogo. `algoritmos/busca.py` não importa nenhum módulo de `jogo/`.
</details>

---

## 5. Estado, regras do mapa e solver

> **Em palavras simples**
>
> Na Fase 3 o jogador anda por um mapa. Cada passo gasta 1 de energia. Algumas passagens têm **porta**, que só abre para quem já pegou a **pista** certa, e a pista é pega ao entrar no local onde ela está.
>
> Para o programa saber o que o jogador pode fazer, não basta saber **onde** ele está. É preciso saber também o que ele carrega e quanta energia tem. Essa "foto completa" é o **estado**: posição, pistas, portas abertas e energia.
>
> As regras do mapa são duas funções:
>
> - uma responde "**o que eu posso fazer daqui?**" (`acoes_validas`);
> - a outra responde "**se eu fizer isto, como fica a foto?**" (`aplicar`).
>
> O **solver** é o computador jogando sozinho: ele usa a BFS ou a DFS do capítulo 4 para testar movimentos até chegar ao destino. E ele usa **exatamente as mesmas duas funções** que o jogador humano. Não existe um "atalho" só para o computador.
>
> **Se só lembrar de uma coisa:** estar no mesmo lugar não é estar na mesma situação. "Em D com a pista" e "em D sem a pista" são estados diferentes, porque só o primeiro consegue abrir a porta do destino.

Arquivos: [modelo/estado.py](../../modelo/estado.py), [jogo/regras_mapa.py](../../jogo/regras_mapa.py), [jogo/fase3.py](../../jogo/fase3.py), [dados/mapa_veridia.json](../../dados/mapa_veridia.json).

### 5.1 O mapa de Verídia

Nove locais e doze conexões, todas de custo 1. As linhas pontilhadas são passagens com porta.

```
            B (pista SEQ) ------ D (pista AUT) ------ H
           /       \            /      :               \
     A ---+         G ---------+       : porta SEQ      I
  (início) \       /                   :                : porta AUT
            C ........porta SEQ....... E ...porta AUT.. F (destino)
```

| Local | Nome | Papel |
| --- | --- | --- |
| A | Central de Auditoria | início |
| B | Arquivo Norte | guarda a pista SEQ |
| C | Arquivo Sul | — |
| D | Unidade Leste | guarda a pista AUT (ponto de autenticação) |
| E | Unidade Oeste | toda entrada exige SEQ |
| F | Centro de Validação | destino; toda entrada exige AUT |
| G, H, I | Posto de Conferência, Depósito de Lacres, Sala de Cópias | neutros |

Conexões livres: A–B, A–C, B–D, B–G, C–G, G–D, D–H, H–I. Com porta SEQ: C–E, D–E. Com porta AUT: E–F, I–F.

O mapa foi montado para que **o caminho mais curto no desenho seja inválido**: A-C-E-F tem 3 movimentos, mas a porta C–E exige SEQ, que está em B. A rota válida mais curta é A-B-D-E-F (4 movimentos). Existe uma alternativa de 5 que dispensa a SEQ: A-B-D-H-I-F.

Os dados vêm do JSON. [`carregar_mapa`](../../dados/carregador.py#L31) lê o arquivo e [`montar_mapa`](../../dados/carregador.py#L38) cria os vértices (com nome e pista) e as arestas (com custo e porta).

### 5.2 Por que o estado é mais do que a posição

Se o estado fosse só "estou em D", o jogo não saberia dizer se o jogador pode entrar em F. Estar em D **com** a pista AUT e estar em D **sem** ela são situações diferentes: permitem ações diferentes.

[`Estado`](../../modelo/estado.py#L7) é um `dataclass(frozen=True)` com quatro campos:

| Campo | Tipo | Significado |
| --- | --- | --- |
| `posicao` | texto | o vértice atual |
| `pistas` | `frozenset` | pistas já coletadas |
| `portas` | `frozenset` | portas já liberadas, com o nome da aresta: `"C-E"`, `"D-E"` |
| `energia` | inteiro | energia que resta |

**Imutável.** Nenhuma ação altera um estado; cada ação devolve um estado **novo**. Isso simplifica três coisas: desfazer (basta guardar o estado anterior), comparar estados e usar o estado como chave.

**A chave canônica** ([`chave()`](../../modelo/estado.py#L15)):

```python
return (self.posicao, tuple(sorted(self.pistas)), tuple(sorted(self.portas)), self.energia)
```

Exemplo: `('D', ('AUT', 'SEQ'), ('C-E', 'D-E', 'E-F', 'F-I'), 4)`.

- **Canônica** quer dizer que dois estados iguais sempre dão a mesma chave. Um conjunto não tem ordem; `sorted` põe as pistas em ordem alfabética para que `{SEQ, AUT}` e `{AUT, SEQ}` virem a mesma tupla.
- **Comparável**: tuplas do Python se comparam campo a campo, então a AVL consegue decidir se uma chave é menor ou maior que outra sem nenhum comparador especial.
- Esse `sorted` é a única exceção permitida à regra de não usar ordenação pronta: ordena no máximo meia dúzia de textos e não substitui nenhum algoritmo avaliado.

**O caminho não faz parte do estado.** Chegar em D por A-B-A-B-D ou por A-B-G-B-D dá a mesma posição, as mesmas pistas e a mesma energia (2): é o mesmo estado, mesma chave. É isso que permite ao solver reconhecer repetição.

### 5.3 As regras, uma a uma

Tudo está em [jogo/regras_mapa.py](../../jogo/regras_mapa.py), "a única porta de entrada das regras".

| Regra | Enunciado da regra | Onde está no código |
| --- | --- | --- |
| R3.1 Movimento | ir de u para v vale se existe a aresta, a energia cobre o custo e, se há porta, a pista dela foi coletada | [`explicar_bloqueio`](../../jogo/regras_mapa.py#L89) |
| R3.2 Coleta | ao entrar em um vértice com pista, ela entra em `pistas` e as portas dela entram em `portas` | [`aplicar`](../../jogo/regras_mapa.py#L48) |
| R3.3 Oeste | toda aresta que chega em E tem porta SEQ | é um dado do mapa (JSON); conferido em `TestMapaDeVeridia` |
| R3.4 Autenticação | toda aresta que chega em F tem porta AUT | idem |
| R3.5 Objetivo | `estado.posicao == destino` | `eh_objetivo` em [`resolver`](../../jogo/fase3.py#L38) e [`ExploracaoDoMapa.chegou`](../../jogo/fase3.py#L113) |

**`explicar_bloqueio(estado, destino, grafo)`** devolve o motivo da recusa, ou `""` se o movimento é permitido. Testa nesta ordem:

```python
if not grafo.tem_vertice(destino):
    return "bloqueado: o local ... não existe no mapa"
aresta = grafo.aresta(estado.posicao, destino)
if aresta is None:
    return "bloqueado: não há conexão de A para F"
if estado.energia < aresta.custo:
    return "energia insuficiente: o movimento custa 1 e restam 0"
if aresta.porta is not None and aresta.porta not in estado.pistas:
    return "bloqueado: a passagem para E exige a pista SEQ"
return ""
```

A regra R3.1 está escrita **uma vez só**, aqui. As outras duas funções a reutilizam.

**`acoes_validas(estado, grafo)`** ([linha 35](../../jogo/regras_mapa.py#L35)) percorre os vizinhos da posição atual (já em ordem alfabética) e devolve uma `Acao(destino)` para cada um em que `explicar_bloqueio` devolve `""`.

**`aplicar(estado, acao, grafo)`** ([linha 48](../../jogo/regras_mapa.py#L48)):

```python
motivo = explicar_bloqueio(estado, acao.destino, grafo)
if motivo != "":
    raise MovimentoInvalidoError(motivo)        # recusa com a mensagem

aresta = grafo.aresta(estado.posicao, acao.destino)
pistas = estado.pistas
portas = estado.portas
pista = grafo.pista(acao.destino)
if pista is not None and pista not in pistas:   # R3.2: coleta ao entrar
    pistas = pistas | {pista}
    portas = portas | frozenset(portas_da_pista(pista, grafo))
return Estado(acao.destino, pistas, portas, estado.energia - aresta.custo)
```

`aplicar` nunca altera o estado recebido (ele é imutável). Se o movimento é inválido, levanta `MovimentoInvalidoError` e o estado antigo continua valendo: uma jogada inválida não tem como corromper nada.

[`portas_da_pista(pista, grafo)`](../../jogo/regras_mapa.py#L103) lista as arestas que têm aquela porta, no formato `"C-E"`. Como cada ligação aparece nas listas dos dois vértices, a condição `vertice < aresta.destino` faz cada porta ser listada uma vez só.

[`percorrer(mapa, caminho)`](../../jogo/regras_mapa.py#L74) reexecuta um caminho inteiro com `aplicar`, passo a passo, e devolve o estado final. Levanta `MovimentoInvalidoError` no primeiro passo inválido. É usada para validar caminhos do solver e na Fase 5.

**Sobre R3.4, a frase "a rota precisa passar por um ponto de autenticação antes do Centro de Validação".** Não existe um `if` especial para isso. As duas arestas que chegam em F têm porta AUT, e a pista AUT só existe em D. Logo, qualquer caminho que `aplicar` aceite até F passou por D antes. A frase do enunciado virou um dado do mapa mais a regra geral das portas.

### 5.4 Um percurso, passo a passo

O caminho A-B-D-E-F, com o estado depois de cada `aplicar`:

| Movimento | Posição | Pistas | Portas liberadas | Energia |
| --- | --- | --- | --- | --- |
| início | A | — | — | 6 |
| A → B | B | SEQ | C-E, D-E | 5 |
| B → D | D | AUT, SEQ | C-E, D-E, E-F, F-I | 4 |
| D → E (porta SEQ) | E | AUT, SEQ | as mesmas | 3 |
| E → F (porta AUT) | F | AUT, SEQ | as mesmas | 2 |

E a tentativa inválida A-C-E: `aplicar(inicial, Acao("C"))` funciona (energia 5); `aplicar(em_C, Acao("E"))` levanta `MovimentoInvalidoError("bloqueado: a passagem para E exige a pista SEQ")` e o estado `em_C` continua igual.

### 5.5 O modo manual

[`ExploracaoDoMapa`](../../jogo/fase3.py#L52) guarda:

| Atributo | Estrutura | Papel |
| --- | --- | --- |
| `estado` | `Estado` | onde o jogador está agora |
| `_anteriores` | `Pilha` | os estados anteriores, para desfazer |
| `trilha` | `ListaDupla` | as posições percorridas |
| `visitados` | `ArvoreAVL` | as configurações em que o jogador já esteve |

[`mover(destino)`](../../jogo/fase3.py#L66):

```python
try:
    novo = aplicar(self.estado, Acao(destino), self.mapa.grafo)
except MovimentoInvalidoError as erro:
    return False, str(erro)                    # recusa: nada foi alterado
...
if not self.visitados.inserir(novo.chave()):
    mensagem += "; você já esteve nesta mesma configuração"
self._anteriores.push(self.estado)             # só depois de dar certo
self.estado = novo
self.trilha.inserir_fim(destino)
```

[`desfazer()`](../../jogo/fase3.py#L91) é só `self.estado = self._anteriores.pop()` mais `self.trilha.remover_fim()`. Compare com a triagem: lá foi preciso reexecutar o histórico, porque as estruturas são alteradas no lugar. Aqui, como o estado é imutável, o estado anterior **inteiro** está guardado na pilha, e desfazer custa O(1).

A mensagem "você já esteve nesta mesma configuração" vem da AVL. Dentro de uma única tentativa ela nunca aparece (a energia só diminui, então nenhum estado se repete); aparece depois de um desfazer ou de um reinício, porque a AVL do modo manual não é apagada nesses casos.

### 5.6 O solver

[`resolver(mapa, indice_algoritmo, visitados)`](../../jogo/fase3.py#L26):

```python
grafo = mapa.grafo

def eh_objetivo(estado):
    return estado.posicao == mapa.destino

def sucessores(estado):
    proximos = []
    for acao in acoes_validas(estado, grafo):
        novo = aplicar(estado, acao, grafo)
        proximos.append((novo, estado.energia - novo.energia))
    return proximos

_, busca = ALGORITMOS_DE_BUSCA[indice_algoritmo]
return busca(estado_inicial(mapa), eh_objetivo, sucessores, visitados)
```

É a função inteira. O solver **não tem regras próprias**: os sucessores saem de `acoes_validas` e `aplicar`, as mesmas funções do modo manual. `ALGORITMOS_DE_BUSCA` é a lista `[("BFS", bfs), ("DFS recursiva", dfs_recursiva), ("DFS iterativa", dfs_iterativa)]`.

**Grafo explícito e grafo implícito.** São dois grafos diferentes:

- o **mapa** é um grafo explícito: 9 vértices e 12 arestas armazenados, lidos do JSON;
- o **espaço de estados** é um grafo implícito: cada vértice é um `Estado` e cada aresta é uma ação válida. Ele não está armazenado em lugar nenhum; os vizinhos de um estado são gerados na hora por `sucessores`.

A busca roda no segundo.

### 5.7 O tamanho do espaço de estados

Limite superior: vértices × 2^pistas × (energia + 1). Cada posição pode ser combinada com qualquer subconjunto das pistas e com qualquer energia de 0 até a inicial.

- Mapa de Verídia: 9 × 2² × 7 = **252** estados possíveis.
- Desses, **66** são alcançáveis a partir do início (medido rodando a BFS até esgotar).
- Cada pista nova **dobra** o limite; cada ponto de energia a mais acrescenta uma "camada" de estados.

Por que a energia entra no estado: "em A com 6 de energia" e "em A com 4" não são a mesma situação, porque o segundo alcança menos lugares. Colocar a energia na chave é o que impede o solver de tratar os dois como iguais. O preço é multiplicar o número de estados.

### 5.8 A BFS no mapa

Com energia 6, a BFS expande **25 estados**, barra **9 repetidos** e devolve **A-B-D-E-F, custo 4**.

Os primeiros passos, no formato `posição/energia+pistas`:

| Sai da fila | Entram na fila |
| --- | --- |
| A/6 | B/5+SEQ, C/5 |
| B/5+SEQ | A/4+SEQ, D/4+AUT+SEQ, G/4+SEQ |
| C/5 | A/4, G/4 (E está bloqueado: falta SEQ) |
| A/4+SEQ | B/3+SEQ, C/3+SEQ |
| D/4+AUT+SEQ | B/3+AUT+SEQ, E/3+AUT+SEQ, G/3+AUT+SEQ, H/3+AUT+SEQ |
| … | … |

Note que `A/4+SEQ` e `A/4` são estados diferentes (as pistas diferem), e os dois são expandidos. O 25º estado a sair da fila é `F/2+AUT+SEQ`, o objetivo. A árvore de busca completa, com os repetidos marcados, está em `docs/revisao/dados-para-relatorio.md` (seção 7) e na opção 7 da Fase 5.

### 5.9 A DFS no mapa: por que A-B-A-B-D-E-F

Com energia 6, a DFS expande **18 estados**, barra **4** e devolve **A-B-A-B-D-E-F, custo 6**. Ordem de visita real:

```
A/6  B/5+SEQ  A/4+SEQ  B/3+SEQ  A/2+SEQ  B/1+SEQ  A/0+SEQ  D/0+AUT+SEQ  G/0+SEQ
C/1+SEQ  E/0+SEQ  D/2+AUT+SEQ  B/1+AUT+SEQ  A/0+AUT+SEQ  G/0+AUT+SEQ
E/1+AUT+SEQ  C/0+AUT+SEQ  F/0+AUT+SEQ
```

O que aconteceu:

1. De A, o primeiro vizinho em ordem alfabética é B. De B, o primeiro vizinho é **A**. Voltar para A não é repetição: o estado agora é `A/4+SEQ`, diferente de `A/6`. A DFS segue fundo: A, B, A, B, A, B, A, até a energia zerar.
2. Sem energia não há sucessor. A busca volta um nível de cada vez e tenta os outros vizinhos. De `B/1` tenta D e G (energia 0, becos). De `A/2` tenta C; de `C/1` entra em E (a porta SEQ já abre), mas chega com energia 0.
3. Voltando até `B/3+SEQ`, o próximo vizinho é D: `D/2+AUT+SEQ`. De D o primeiro vizinho é B (`B/1+AUT+SEQ`, novo porque as pistas mudaram), que só leva a becos. O vizinho seguinte de D é E: `E/1+AUT+SEQ`. De E: C (beco), D (repetido) e **F**: objetivo.

O caminho é o ramo que deu certo: `A/6 → B/5 → A/4 → B/3 → D/2 → E/1 → F/0`.

É o melhor exemplo do projeto para comparar as buscas: a DFS examinou **menos** estados (18 contra 25), mas devolveu um caminho **pior** (custo 6 contra 4), porque para na primeira solução que encontra. A BFS gasta mais para garantir o caminho mais curto.

### 5.10 Os cenários de teste

Todos estão em `TestCenariosDoSolver`, em [tests/test_regras.py](../../tests/test_regras.py). Os valores esperados vieram da arquitetura e o código os reproduziu.

| Cenário | Resultado |
| --- | --- |
| Energia 6, BFS | A-B-D-E-F, custo 4, 25 expandidos |
| Energia 6, DFS (recursiva e iterativa) | A-B-A-B-D-E-F, custo 6, 18 expandidos |
| Energia 4, BFS e DFS | A-B-D-E-F, custo 4 (com 4 de energia a DFS não tem como "passear") |
| Energia 3 | sem solução; 17 expandidos até esgotar tudo |
| Forçar A, C, E sem SEQ | `aplicar` recusa com mensagem; o estado não muda |
| Mapa variante sem a pista SEQ em B | A-B-D-H-I-F, custo 5 (só resta a rota por H e I) |
| Todo caminho do solver | reexecutado por `percorrer` sem nenhuma recusa |

Os dois que o enunciado pede ("demonstrar com pelo menos dois cenários que o solver não aceita caminhos que violem as condições") são o A-C-E sem SEQ e a variante sem SEQ: nos dois o solver contorna a porta em vez de atravessá-la.

### 5.11 Com e sem controle de visitados

`SemControle` ([linha 43](../../algoritmos/busca.py#L43)) é uma classe com `inserir` que sempre devolve `True`. Passada no lugar da AVL, deixa a busca expandir estados repetidos. Serve só para medir.

| Cenário | Busca | Expandidos com AVL | Expandidos sem controle |
| --- | --- | --- | --- |
| pequeno (9 locais, energia 6) | BFS | 25 | 34 |
| pequeno | DFS | 18 | 22 |
| grande (16 locais, energia 12) | BFS | 224 | 7.913 |
| grande | DFS | 198 | 5.086 |

No mapa pequeno a diferença é modesta; no grande, a BFS sem controle expande 35 vezes mais. Sem controle a busca ainda termina **porque a energia sempre diminui**; em um grafo comum com ciclo ela rodaria para sempre.

### 5.12 Perguntas

<details><summary>Por que estar em D com AUT e estar em D sem AUT precisam de chaves diferentes?</summary>

Porque permitem ações diferentes: só o primeiro pode entrar em F. Se tivessem a mesma chave, o solver, ao chegar em D com AUT depois de já ter passado por D sem ela (ou o contrário), trataria o estado como repetido e deixaria de explorar justamente o ramo que leva à solução.
</details>

<details><summary>O que daria errado na AVL se a chave usasse <code>tuple(self.pistas)</code> sem ordenar?</summary>

Um conjunto não tem ordem garantida. O mesmo conjunto de pistas poderia virar `('AUT', 'SEQ')` em um momento e `('SEQ', 'AUT')` em outro, dando duas chaves para o mesmo estado. A AVL aceitaria as duas e o solver expandiria o mesmo estado duas vezes.
</details>

<details><summary>Por que a energia faz parte da chave?</summary>

Porque muda o que é possível fazer: com menos energia se alcança menos lugares. Sem ela na chave, o solver poderia descartar um estado com mais energia por já ter visto a mesma posição com menos, e perder a solução. O efeito colateral é multiplicar o número de estados por (energia + 1).
</details>

<details><summary>Onde está escrita a regra "a passagem para E exige a pista SEQ"? Em quantos lugares?</summary>

Em um lugar só: a última condição de `explicar_bloqueio`, que vale para qualquer aresta com porta. Que a aresta para E exige SEQ é um dado do JSON. `acoes_validas` e `aplicar` chamam `explicar_bloqueio`; não há outro `if` com essa regra.
</details>

<details><summary>Por que <code>acoes_validas</code> e <code>aplicar</code> usam a mesma <code>explicar_bloqueio</code>?</summary>

Para não existirem duas versões da regra. Se cada função tivesse seu próprio teste, bastaria uma diferença pequena entre eles para o solver considerar válido um movimento que o modo manual recusa. Há um teste que percorre os 66 estados alcançáveis e confere que tudo o que `acoes_validas` oferece, `aplicar` aceita.
</details>

<details><summary>Como mostrar que o modo manual e o solver usam as mesmas regras?</summary>

No código: `ExploracaoDoMapa.mover` chama `aplicar`; `resolver` define `sucessores` com `acoes_validas` e `aplicar`. No teste: `tests/test_integracao.py` pega o caminho devolvido pelo solver e o refaz como jogadas manuais, uma a uma; todas são aceitas e o estado final é o mesmo.
</details>

<details><summary>Por que o desfazer do mapa é só um <code>pop</code>, e o da triagem precisa reexecutar?</summary>

No mapa o estado é um objeto imutável: guardar o estado anterior na pilha guarda a situação inteira. Na triagem a situação está espalhada em quatro estruturas que são alteradas no lugar, e desfazer um movimento exigiria devolver um item à frente da fila.
</details>

<details><summary>Qual é a diferença entre o grafo do mapa e o espaço de estados?</summary>

O mapa é explícito: 9 vértices e 12 arestas guardados em memória. O espaço de estados é implícito: seus vértices são estados (posição, pistas, portas, energia) e suas arestas são ações válidas, geradas sob demanda por `sucessores`. A busca roda no espaço de estados; por isso ela pode "passar" várias vezes pelo mesmo local.
</details>

<details><summary>Por que a DFS devolve A-B-A-B-D-E-F? Voltar para A não deveria ser barrado?</summary>

Não, porque não é o mesmo estado: `A/6` (sem pistas, energia 6) e `A/4+SEQ` têm chaves diferentes. A DFS segue sempre o primeiro vizinho em ordem alfabética e vai e volta entre A e B até a energia acabar; depois retrocede e encontra a saída por D e E. Ela devolve o primeiro caminho que funciona, não o melhor.
</details>

<details><summary>Por que a BFS expande 25 estados e a DFS só 18, se o caminho da DFS é pior?</summary>

A BFS examina camada por camada: todos os estados a 1, 2 e 3 movimentos e parte dos que estão a 4, até F sair da fila. Isso garante o caminho mais curto, ao custo de examinar muitos estados que não levam a nada. A DFS mergulhou em um ramo e deu de cara com uma solução depois de 18 estados, mas uma solução de custo 6.
</details>

<details><summary>Por que o solver sem controle de visitados ainda termina?</summary>

Porque cada movimento gasta energia e ela nunca volta: todo caminho tem no máximo 6 passos (12 no mapa grande). O número de caminhos é finito. Em um grafo sem esse limite e com ciclos, a busca sem controle andaria em círculos para sempre.
</details>

<details><summary>Com energia 3, como o solver sabe que não há solução?</summary>

Ele esgota a fronteira: expande os 17 estados alcançáveis, nenhum é o objetivo, a fila (ou a pilha) fica vazia e o laço termina com `caminho = None`. A rota mais curta precisa de 4 movimentos.
</details>

---

## 6. Árvore AVL e Fase 4

> **Em palavras simples**
>
> O solver precisa lembrar de todas as situações que já examinou, para não examinar de novo. A pergunta que ele faz milhares de vezes é: "**eu já vi este estado?**". Essa pergunta precisa ser respondida rápido.
>
> Pense em procurar uma palavra no dicionário. Você não lê página por página: abre no meio, vê se a palavra está antes ou depois, descarta metade e repete. Com poucas tentativas você acha. Uma **árvore de busca** organiza os dados para permitir exatamente isso: em cada ponto, tudo o que é menor está à esquerda e tudo o que é maior está à direita.
>
> O problema é que, se os dados chegarem em ordem, a árvore cresce só para um lado e vira uma fila comprida: a vantagem some. A **AVL** é uma árvore de busca que **se arruma sozinha** a cada inserção para ficar equilibrada, como um móbile. O movimento de arrumação se chama **rotação**.
>
> Na Fase 4, o jogador vê na prática o que a AVL faz: recebe dois estados e precisa dizer se são o mesmo. Se forem, a AVL recusa o segundo como repetido.
>
> **Se só lembrar de uma coisa:** a AVL responde "já vi isto?" em O(log n). Com 5.000 itens, são no máximo 13 comparações.

Arquivos: [estruturas/avl.py](../../estruturas/avl.py), [jogo/fase4.py](../../jogo/fase4.py).

### 6.1 Antes da AVL: árvore binária de busca

Em uma árvore binária de busca, cada nó tem uma chave e até dois filhos, e vale uma regra em **todo** nó: tudo o que está na subárvore esquerda é menor que a chave do nó; tudo o que está na direita é maior.

Essa regra permite buscar descendo um nível por comparação: se a chave procurada é menor, vai para a esquerda; se é maior, para a direita. O custo é a **altura** da árvore.

O problema: a altura depende da ordem em que as chaves chegam. Inserindo 10, 20, 30, 40, 50 em uma árvore sem cuidado nenhum, cada chave vira filho direito da anterior:

```
10
  \
   20
     \
      30
        \
         40          altura 5: é uma lista ligada disfarçada. Busca O(n).
           \
            50
```

### 6.2 O que a AVL acrescenta

A AVL é uma árvore binária de busca que **se corrige a cada inserção** para nunca ficar torta. Três definições, usadas no código exatamente assim:

- **Altura** de uma subárvore: vazia = 0; uma folha = 1; em geral, 1 + a maior altura entre os dois filhos.
- **Fator de balanceamento (FB)** de um nó: altura da esquerda − altura da direita.
- **Regra da AVL**: todo nó tem FB igual a −1, 0 ou +1.

Quando uma inserção faz algum nó chegar a FB +2 ou −2, uma **rotação** rearruma três nós e devolve o equilíbrio, sem quebrar a regra de ordem (menores à esquerda, maiores à direita).

Com isso a altura fica sempre proporcional a log₂ n (no máximo 1,44 · log₂(n + 2)), e busca e inserção custam **O(log n)** em qualquer ordem de chegada das chaves.

### 6.3 O código

**O nó** ([linha 12](../../estruturas/avl.py#L12)) guarda `chave`, `esquerda`, `direita` e `altura`. Guardar a altura no nó evita recalculá-la percorrendo a subárvore.

**`buscar(chave)`** ([linha 47](../../estruturas/avl.py#L47)) é um laço:

```python
no = self._raiz
while no is not None:
    if chave == no.chave:
        return True
    if chave < no.chave:
        no = no.esquerda
    else:
        no = no.direita
return False
```

**`inserir(chave)`** ([linha 35](../../estruturas/avl.py#L35)):

```python
if self.buscar(chave):
    return False                              # chave repetida: recusa
self._raiz = self._inserir(self._raiz, chave)
self._tamanho += 1
return True
```

O `False` para chave repetida é o que o solver usa para saber que um estado já foi visitado.

**`_inserir(no, chave)`** ([linha 85](../../estruturas/avl.py#L85)) é recursiva e devolve a nova raiz da subárvore:

```python
if no is None:                                # caso-base: achou o lugar vazio
    return _No(chave)
if chave < no.chave:
    no.esquerda = self._inserir(no.esquerda, chave)
else:
    no.direita = self._inserir(no.direita, chave)
_atualizar_altura(no)                         # na volta da recursão...
return self._rebalancear(no)                  # ...cada nó do caminho se confere
```

A descida acha o lugar da folha nova. A parte importante acontece **na volta**: cada nó do caminho, de baixo para cima, recalcula sua altura e passa por `_rebalancear`. Como cada chamada devolve a raiz (talvez nova) da subárvore, o pai religa o filho com `no.esquerda = ...` ou `no.direita = ...`.

**`_rebalancear(no)`** ([linha 98](../../estruturas/avl.py#L98)) decide entre os quatro casos:

```python
fator = _fator(no)
if fator > 1:                                 # pesa para a esquerda
    if _fator(no.esquerda) >= 0:
        self.rotacoes["LL"] += 1
        return _rotacionar_direita(no)
    self.rotacoes["LR"] += 1
    no.esquerda = _rotacionar_esquerda(no.esquerda)
    return _rotacionar_direita(no)
if fator < -1:                                # pesa para a direita
    if _fator(no.direita) <= 0:
        self.rotacoes["RR"] += 1
        return _rotacionar_esquerda(no)
    self.rotacoes["RL"] += 1
    no.direita = _rotacionar_direita(no.direita)
    return _rotacionar_esquerda(no)
return no
```

| Caso | Onde entrou a chave nova | FB do nó | FB do filho | Correção |
| --- | --- | --- | --- | --- |
| LL (esquerda-esquerda) | à esquerda do filho esquerdo | +2 | ≥ 0 | rotação simples à direita no nó |
| RR (direita-direita) | à direita do filho direito | −2 | ≤ 0 | rotação simples à esquerda no nó |
| LR (esquerda-direita) | à direita do filho esquerdo | +2 | < 0 | rotação à esquerda no filho, depois à direita no nó |
| RL (direita-esquerda) | à esquerda do filho direito | −2 | > 0 | rotação à direita no filho, depois à esquerda no nó |

O dicionário `rotacoes` conta quantas vezes cada caso ocorreu. Uma rotação dupla soma 1 no seu caso.

**As rotações** ([`_rotacionar_direita`](../../estruturas/avl.py#L137), [`_rotacionar_esquerda`](../../estruturas/avl.py#L154)). A rotação à direita:

```python
filho = no.esquerda
no.esquerda = filho.direita       # a subárvore B muda de pai
filho.direita = no                # o nó desce para a direita do filho
_atualizar_altura(no)             # primeiro o que desceu
_atualizar_altura(filho)          # depois o que subiu
return filho                      # o filho é a nova raiz da subárvore
```

```
        no                 filho
       /  \               /     \
    filho  C     ->      A       no
    /   \                       /  \
   A     B                     B    C
```

São três referências trocadas: O(1). A ordem continua válida: tudo em B era maior que `filho` e menor que `no`, e depois da rotação B fica exatamente à direita de `filho` e à esquerda de `no`. A altura de `no` é recalculada antes da de `filho` porque `no` passou a ser filho de `filho`. A rotação à esquerda é o espelho.

### 6.4 Os quatro casos, com a saída real de `desenhar()`

Em cada linha: a chave, a altura da subárvore e o FB. `E:` é o filho esquerdo e `D:` o direito.

**RR — inserir 10, 20, 30** (rotação simples à esquerda)

```
Antes de inserir 30:                 Depois (já rebalanceada):
10  [altura 2, FB -1]                20  [altura 2, FB +0]
    D: 20  [altura 1, FB +0]             E: 10  [altura 1, FB +0]
                                         D: 30  [altura 1, FB +0]
```

O 30 entra à direita do 20. Na volta da recursão, o nó 20 fica com FB −1 (aceitável) e o nó 10 fica com esquerda de altura 0 e direita de altura 2: FB −2. O filho direito (20) tem FB −1, que é ≤ 0: caso RR. A rotação à esquerda em 10 faz o 20 subir.

**LL — inserir 30, 20, 10** (rotação simples à direita). Espelho do anterior: o nó 30 chega a FB +2, o filho esquerdo 20 tem FB +1. Rotação à direita em 30; a raiz passa a ser 20.

**LR — inserir 30, 10, 20** (rotação dupla)

```
Antes de inserir 20:                 Depois:
30  [altura 2, FB +1]                20  [altura 2, FB +0]
    E: 10  [altura 1, FB +0]             E: 10  [altura 1, FB +0]
                                         D: 30  [altura 1, FB +0]
```

O 20 entra à **direita** do 10, formando um "joelho": 30 → esquerda 10 → direita 20. O nó 30 fica com FB +2, mas o filho 10 tem FB −1 (pesa para o lado contrário). Uma rotação só à direita em 30 não resolveria: o 10 subiria, o 30 desceria para a direita dele levando o 20 como filho esquerdo, e a árvore ficaria torta para o outro lado (10 → direita 30 → esquerda 20). Por isso são duas: primeiro rotação à esquerda no 10, que desfaz o joelho (30 → esquerda 20 → esquerda 10, agora um caso LL), depois rotação à direita no 30.

**RL — inserir 10, 30, 20** (rotação dupla). Espelho do LR: rotação à direita no 30, depois à esquerda no 10.

Nas quatro sequências a raiz termina em 20. É o que `TestRotacoes`, em [tests/test_avl.py](../../tests/test_avl.py), confere.

### 6.5 Um exemplo mais longo: 10, 20, 30, 40, 50, 25

Saída real, inserção por inserção:

```
depois de 10, 20, 30  (1 rotação RR, vista acima)
20  [altura 2, FB +0]
    E: 10  [altura 1, FB +0]
    D: 30  [altura 1, FB +0]

depois de 40  (sem rotação: todos os FB ficam em -1, 0 ou +1)
20  [altura 3, FB -1]
    E: 10  [altura 1, FB +0]
    D: 30  [altura 2, FB -1]
        D: 40  [altura 1, FB +0]

depois de 50  (o nó 30 chegaria a FB -2: caso RR, rotação à esquerda em 30)
20  [altura 3, FB -1]
    E: 10  [altura 1, FB +0]
    D: 40  [altura 2, FB +0]
        E: 30  [altura 1, FB +0]
        D: 50  [altura 1, FB +0]

depois de 25  (a raiz 20 chegaria a FB -2 e o filho 40 tem FB +1: caso RL)
30  [altura 3, FB +0]
    E: 20  [altura 2, FB +0]
        E: 10  [altura 1, FB +0]
        D: 25  [altura 1, FB +0]
    D: 40  [altura 2, FB -1]
        D: 50  [altura 1, FB +0]
```

Dois pontos para observar:

- Ao inserir 50, quem desbalanceia é o nó **30**, não a raiz. A rotação acontece no meio da árvore e o pai (20) é religado automaticamente, porque `_inserir` faz `no.direita = self._inserir(no.direita, chave)`.
- Ao inserir 25, ele desce 20 → 40 → 30 e entra à esquerda do 30. A raiz 20 fica com esquerda de altura 1 e direita de altura 3: FB −2. O filho direito 40 tem FB +1: caso RL. A rotação à direita no 40 faz o 30 subir; a rotação à esquerda no 20 faz o 30 virar a raiz.

Contadores ao final: `{'LL': 0, 'RR': 2, 'LR': 0, 'RL': 1}`. As seis chaves em ordem quase crescente deram altura 3; sem balanceamento seriam 5 níveis.

### 6.6 Complexidade

| Operação | Custo | Por quê |
| --- | --- | --- |
| `buscar` | O(log n) | desce um nível por comparação; a altura é O(log n) |
| `inserir` | O(log n) | uma busca, uma descida para inserir e, na volta, no máximo uma verificação por nível |
| uma rotação | O(1) | três referências trocadas e duas alturas recalculadas |
| `altura()`, `len()` | O(1) | valores guardados |
| `em_ordem()`, `desenhar()` | O(n) | visitam cada nó uma vez |

**Em função da altura h**, como o enunciado pede: busca e inserção custam O(h). O que a AVL garante é que h ≤ 1,44 · log₂(n + 2).

Medições do benchmark:

| Chaves inseridas | Altura da AVL | Limite teórico | Altura sem balanceamento |
| --- | --- | --- | --- |
| 5.000 em ordem crescente | 13 | 17,70 | 5.000 |
| 5.000 em ordem aleatória | 15 | 17,70 | depende da ordem |
| 25 estados da BFS no mapa | 6 | 6,85 | — |

Em ordem crescente só ocorrem rotações RR (4.987 delas): cada chave nova entra sempre no extremo direito.

O teste de propriedade ([`test_propriedades_valem_depois_de_cada_insercao`](../../tests/test_avl.py)) faz 1.000 inserções e, **depois de cada uma**, confere que `em_ordem()` está ordenado e que a altura respeita o limite. Outro teste percorre todos os nós medindo as alturas do zero e confere |FB| ≤ 1.

### 6.7 `em_ordem` e `desenhar`

[`em_ordem()`](../../estruturas/avl.py#L63) faz o percurso esquerda → nó → direita, recursivo. Pela regra de ordem da árvore, isso devolve as chaves em ordem crescente. [`desenhar()`](../../estruturas/avl.py#L69) faz um percurso nó → esquerda → direita escrevendo uma linha por nó, com recuo proporcional ao nível.

### 6.8 Por que AVL, e para quê no jogo

**Para quê.** A AVL guarda as chaves dos estados já visitados pelo solver. Antes de expandir um estado, a busca chama `visitados.inserir(estado.chave())`. Se devolve `True`, o estado é novo e é expandido. Se devolve `False`, já foi visto e é descartado. É o que impede o solver de investigar a mesma configuração várias vezes.

**Por que AVL** (resposta honesta, em três partes):

1. É requisito do enunciado, que pede uma AVL para estados visitados, evidências ou configurações. Escolhemos estados visitados porque é onde ela tem função real no solver.
2. Garante O(log n) no **pior caso**. Uma árvore binária comum poderia degenerar em lista (O(n)) se as chaves chegassem em ordem, e as chaves dos estados chegam parcialmente em ordem.
3. Mantém as chaves ordenadas: `em_ordem()` lista os estados em ordem, o que um conjunto com hash não faz.

Se perguntarem "um `set` do Python não seria mais rápido?": sim, um conjunto com hash dá O(1) em média. A AVL dá O(log n) garantido, e é a estrutura que a disciplina pede para implementar.

A chave funciona na AVL sem comparador especial porque é uma tupla, e o Python compara tuplas campo a campo.

### 6.9 Fase 4 — O Cofre dos Estados

O jogo mostra três pares de situações e pergunta: "são o mesmo estado?".

[`montar_pares(mapa)`](../../jogo/fase4.py) calcula as seis situações aplicando trilhas com `percorrer`, ou seja, com as regras do mapa. Todas são alcançáveis andando:

| Par | Situação 1 | Situação 2 | Resposta |
| --- | --- | --- | --- |
| 1 | em G, vindo por A-B-G (tem a pista SEQ, energia 4) | em G, vindo por A-C-G (sem pistas, energia 4) | diferentes |
| 2 | em B, vindo por A-B (energia 5) | em B, vindo por A-B-A-B (energia 3) | diferentes |
| 3 | em D, vindo por A-B-A-B-D | em D, vindo por A-B-G-B-D | **iguais** |

As chaves reais:

```
Par 1:  ('G', ('SEQ',), ('C-E', 'D-E'), 4)
        ('G', (), (), 4)                                          pistas e portas diferem

Par 2:  ('B', ('SEQ',), ('C-E', 'D-E'), 5)
        ('B', ('SEQ',), ('C-E', 'D-E'), 3)                        a energia difere

Par 3:  ('D', ('AUT', 'SEQ'), ('C-E', 'D-E', 'E-F', 'F-I'), 2)
        ('D', ('AUT', 'SEQ'), ('C-E', 'D-E', 'E-F', 'F-I'), 2)    idênticas
```

No par 1, as duas pessoas estão no mesmo local com a mesma energia, mas só quem passou por B tem a pista SEQ: só ela consegue entrar em E. No par 2, o local e as pistas são iguais, mas com 3 de energia se alcança menos lugares do que com 5.

Uma versão anterior usava o par "em D com AUT × em D sem AUT". Ele foi trocado porque "em D sem AUT" é impossível neste mapa: entrar em D sempre coleta a AUT.

[`CofreDosEstados.responder(resposta_iguais)`](../../jogo/fase4.py):

```python
chave_primeira = par.primeira.estado.chave()
chave_segunda = par.segunda.estado.chave()
sao_iguais = chave_primeira == chave_segunda
acertou = resposta_iguais == sao_iguais

primeira_inserida = self.arvore.inserir(chave_primeira)
segunda_inserida = self.arvore.inserir(chave_segunda)
```

**A resposta certa não está escrita no código do jogo.** Ela sai de `chave_primeira == chave_segunda`. Depois o jogo insere as duas chaves na AVL e mostra o que aconteceu: nos pares 1 e 2 as duas inserções são aceitas; no par 3 a segunda é **recusada como duplicata**. É a AVL demonstrando, na frente do jogador, a mesma coisa que ela faz para o solver.

[`explicar_diferenca`](../../jogo/fase4.py) compara os quatro campos e monta a explicação ("muda a energia; …" ou "posição, pistas, portas e energia são iguais; o caminho percorrido não faz parte do estado"). Toda resposta avança para o par seguinte; o selo sai quando o jogador acerta os três (`venceu()`), e quem erra reinicia a fase.

### 6.10 Perguntas

<details><summary>Inserindo 10, 20, 30: em que nó o FB chega a −2, que rotação corrige e por que a raiz vira 20?</summary>

No nó 10: esquerda vazia (altura 0) e direita com 20 e 30 (altura 2), FB = 0 − 2 = −2. O filho direito 20 tem FB −1, então é o caso RR, corrigido com rotação simples à esquerda em 10. Na rotação o filho direito (20) sobe e o 10 desce para a esquerda dele; `_inserir` devolve o 20 e `inserir` faz `self._raiz = 20`.
</details>

<details><summary>Por que o caso LR precisa de duas rotações?</summary>

Porque o peso está "dobrado": o nó pesa para a esquerda, mas o filho esquerdo pesa para a direita. Em 30, 10, 20, uma rotação só à direita em 30 daria 10 na raiz com 30 à direita e 20 à esquerda do 30: continua desbalanceada, só que para o outro lado. A primeira rotação (à esquerda no 10) alinha os três nós em linha reta, transformando em caso LL; a segunda (à direita no 30) resolve.
</details>

<details><summary>Como o código distingue rotação simples de dupla?</summary>

Pelo FB do filho do lado pesado. Se o nó tem FB > 1 e o filho esquerdo tem FB ≥ 0, o peso está em linha reta: LL, rotação simples. Se o filho esquerdo tem FB negativo, há o joelho: LR, rotação dupla. Para o lado direito vale o espelho.
</details>

<details><summary>Onde, no código, acontece o rebalanceamento: na descida ou na subida?</summary>

Na subida. `_inserir` desce recursivamente até o lugar vazio e cria a folha. Quando cada chamada retorna, o nó daquele nível executa `_atualizar_altura(no)` e `return self._rebalancear(no)`. Assim todos os nós do caminho, de baixo para cima, são conferidos.
</details>

<details><summary>Por que a rotação é O(1) e a inserção é O(log n)?</summary>

A rotação troca três referências e recalcula duas alturas, não importa o tamanho da árvore. A inserção percorre um caminho da raiz até uma folha, cujo comprimento é a altura, e a AVL mantém a altura em O(log n).
</details>

<details><summary>Por que <code>inserir</code> e <code>buscar</code> seriam O(n) em uma árvore sem balanceamento que recebesse chaves crescentes?</summary>

Cada chave nova seria maior que todas as anteriores e viraria filho direito do último nó. A árvore teria um nó por nível: altura n. Buscar ou inserir exigiria percorrer todos. No benchmark, 5.000 chaves crescentes deram altura 13 na AVL; sem balanceamento seriam 5.000.
</details>

<details><summary>Por que cada nó guarda a própria altura?</summary>

Para calcular o FB em O(1). Sem isso, descobrir a altura de uma subárvore exigiria percorrê-la inteira a cada verificação. Com o campo, basta atualizar a altura dos nós do caminho da inserção.
</details>

<details><summary>O que o solver faz com o valor devolvido por <code>inserir</code>?</summary>

É o teste de visitado. `True` significa "chave nova": o estado é expandido. `False` significa "já estava": o estado é contado como repetido e descartado. Uma única chamada faz a consulta e o registro.
</details>

<details><summary>Como a AVL compara duas chaves de estado?</summary>

As chaves são tuplas, e o Python compara tuplas campo a campo: primeiro a posição, depois a tupla de pistas, depois a de portas, depois a energia. A AVL só usa `==` e `<`, que já funcionam para tuplas.
</details>

<details><summary>No par 3 da Fase 4, os caminhos são diferentes. Por que a AVL recusa a segunda chave?</summary>

Porque a chave é feita de posição, pistas, portas e energia, e os dois caminhos terminam com os quatro iguais: D, AUT e SEQ, as mesmas portas, energia 2. O caminho não entra na chave. Para a AVL são a mesma tupla.
</details>

<details><summary>Como o jogo sabe a resposta de cada par, se ela não está escrita em <code>fase4.py</code>?</summary>

Compara as chaves canônicas dos dois estados: `chave_primeira == chave_segunda`. Os estados, por sua vez, são calculados aplicando as trilhas com as regras do mapa.
</details>

<details><summary>O que mudaria se a chave do estado fosse só a posição?</summary>

Os pares 1 e 2 seriam considerados iguais. E o solver quebraria: ao voltar a um local já visitado, mesmo com uma pista nova, o estado seria barrado como repetido. No mapa de Verídia ele nunca conseguiria, por exemplo, passar por D depois de já ter estado lá, e poderia não encontrar a solução.
</details>

<details><summary>Como vocês sabem que a AVL está sempre balanceada, e não só nos exemplos?</summary>

Por testes de propriedade: 1.000 inserções com seed e, depois de cada uma, verificação de que `em_ordem()` está ordenado e a altura respeita 1,44·log₂(n + 2); e um teste que mede a altura real de cada subárvore, sem confiar no campo `altura`, e confere |FB| ≤ 1 em todos os nós.
</details>

---

## 7. Fase 5, interface, benchmark e testes

> **Em palavras simples**
>
> Este capítulo cobre o que junta e o que confere o resto.
>
> - **Fase 5** é a prova final: o jogador refaz as três tarefas (ordenar um lote, organizar as evidências, chegar ao destino no mapa) e o jogo emite um **laudo** com cinco conferências. Cada linha do laudo é calculada na hora, olhando o que o jogador realmente fez.
> - **Interface** é a casca que conversa com o jogador: mostra os textos e lê as teclas. Ela não decide nada; só pergunta às regras e mostra a resposta.
> - **Benchmark** é o cronômetro: roda os algoritmos em tamanhos diferentes e grava as medidas em planilhas (CSV).
> - **Testes** são o programa conferindo a si mesmo: 373 pequenas verificações automáticas do tipo "se eu fizer isto, tem que dar aquilo".
>
> **Se só lembrar de uma coisa:** nada na tela final é texto pronto. O "trilha consistente" só aparece se cinco funções de verificação disserem que sim.

### 7.1 Fase 5 — A Auditoria Final

Arquivo: [jogo/fase5.py](../../jogo/fase5.py).

A Fase 5 não tem regras novas. Ela **reaproveita** as fases anteriores. [`AuditoriaFinal`](../../jogo/fase5.py#L215) guarda:

| Atributo | Vem de | Papel |
| --- | --- | --- |
| `lote` | `preparar_lote(seed)` da Fase 1 | os 12 registros embaralhados |
| `ordenacao` | `ordenar_lote` da Fase 1 | o resultado da última tentativa de ordenação |
| `triagem` | `Triagem` da Fase 2 | as evidências e suas estruturas |
| `exploracao` | `ExploracaoDoMapa` da Fase 3 | o percurso manual |
| `caminho` | manual ou solver | o caminho final até o destino |
| `busca` | `resolver` da Fase 3 | o resultado da busca que achou ou validou o caminho |

O jogador faz três etapas, em qualquer ordem, e pede o relatório:

1. **Ordenar o lote.** [`ordenar`](../../jogo/fase5.py#L231) chama `ordenar_lote` e guarda o resultado.
2. **Triagem.** A mesma tela da Fase 2, sobre `auditoria.triagem`.
3. **Mapa**, de dois jeitos:
   - manual: o jogador anda; ao chegar, [`registrar_caminho_manual`](../../jogo/fase5.py#L244) guarda o caminho e roda a **BFS** para comparar. Se o custo do jogador for igual ao da BFS, o caminho dele é mínimo; se não, o jogo diz quantos movimentos sobraram;
   - automático: [`pedir_caminho_ao_solver`](../../jogo/fase5.py#L261) roda a busca escolhida e guarda o caminho dela.
4. **Relatório.** [`relatorio()`](../../jogo/fase5.py#L273) aplica as cinco verificações.

**As cinco verificações.** Cada uma é uma função que devolve uma `Verificacao(descricao, passou, detalhe)`.

| Função | Pergunta que responde | Como responde |
| --- | --- | --- |
| [`verificar_lote_ordenado`](../../jogo/fase5.py#L91) | o lote está na ordem da auditoria? (R1.1) | `primeira_inversao(ordenado, chave_auditoria)` devolve `None` |
| [`verificar_lote_integro`](../../jogo/fase5.py#L102) | sumiu ou duplicou algum registro? (R1.2) | mesmo tamanho e mesmo conjunto de ids |
| [`verificar_custodia`](../../jogo/fase5.py#L112) | a custódia está completa e em ordem? | `triagem.venceu()` e, percorrendo a lista, cada lacre maior que o anterior |
| [`verificar_caminho`](../../jogo/fase5.py#L126) | o caminho é válido? | `percorrer` refaz cada passo com `aplicar`; nenhum é recusado e o último local é o destino |
| [`verificar_pistas`](../../jogo/fase5.py#L140) | o jogador chegou com as pistas das portas que atravessou? | junta as portas das arestas do caminho e confere cada pista no estado final |

A propriedade [`consistente`](../../jogo/fase5.py#L54) percorre as verificações e só devolve `True` se **todas** passaram.

Saída real com tudo feito:

```
RELATÓRIO DE ENCERRAMENTO
  [ OK  ] Lote ordenado por zona, seção e horário (R1.1): 12 registros em ordem
  [ OK  ] Nenhum registro perdido ou duplicado (R1.2): os mesmos 12 ids antes e depois
  [ OK  ] Custódia completa e em ordem de lacre: sequência E2, E4, E1, E6
  [ OK  ] Caminho válido, reexecutado pelas regras do mapa: 4 movimentos aceitos até F
  [ OK  ] Pistas exigidas presentes na chegada: pistas SEQ, AUT
Trilha de auditoria: CONSISTENTE
Caminho (manual): A -> B -> D -> E -> F
Custo: 4 de energia | Estados expandidos pela busca: 25 | Tempo da busca: 0.352 ms
```

E se o relatório for pedido antes de fazer qualquer coisa, as cinco linhas saem como `[FALHA]` ("o lote ainda não foi ordenado", "nenhum caminho foi registrado") e a trilha sai `INCONSISTENTE`. Isso é uma boa demonstração de que o relatório é calculado: mostre o relatório antes e depois de fazer as etapas.

O Selo 5 é dado quando o relatório sai consistente. Com os cinco selos, [`Progresso.cofre_aberto()`](../../jogo/progresso.py#L47) passa a ser verdadeiro e o jogo anuncia o Cofre de Verificação aberto.

### 7.2 O cenário grande

O enunciado pede comparar BFS e DFS em **dois cenários** de tamanhos diferentes. O pequeno é o mapa de Verídia. O grande é gerado por [`gerar_mapa`](../../dados/gerador.py#L81), em quatro passos:

1. **Ligações.** Cada local novo é ligado a um local anterior sorteado. Isso garante que todos os locais ficam conectados ao início. Depois entram algumas ligações extras, que criam caminhos alternativos.
2. **Pistas.** Três locais sorteados (nem o início nem o fim) guardam as pistas P1, P2 e P3.
3. **Portas.** Toda ligação que chega ao destino exige P1. P2 e P3 fecham duas ligações sorteadas cada.
4. **Montagem** do `Grafo` e do `Mapa`, com 16 locais (A a P) e energia 12.

Um mapa sorteado pode não ter solução (por exemplo, uma pista pode ficar atrás da própria porta). Por isso [`preparar_cenario_grande(seed)`](../../jogo/fase5.py#L162) faz:

```python
rng = random.Random(seed)
mapa = gerar_mapa(rng)
while resolver(mapa, INDICE_DA_BFS, ArvoreAVL()).caminho is None:
    mapa = gerar_mapa(rng)
return mapa
```

Gera um mapa, pede para a BFS resolver e, se não houver caminho, gera outro com o mesmo gerador. A mesma seed dá sempre o mesmo mapa.

### 7.3 A comparação BFS × DFS

[`comparar_buscas(cenarios)`](../../jogo/fase5.py#L189) roda as três buscas em cada cenário, cada uma com uma AVL nova, e monta uma linha por execução. Antes de devolver, **ordena a tabela com o nosso `merge_sort`**, por estados expandidos. É aqui que a exigência "usar um algoritmo de ordenação em uma etapa do relatório final" (seção 9.3 do enunciado) é cumprida.

Resultados reais (os tempos variam de máquina para máquina e por isso ficaram de fora):

| Cenário | Busca | Estados expandidos | Repetidos barrados | Custo do caminho | Caminho |
| --- | --- | --- | --- | --- | --- |
| pequeno | DFS | 18 | 4 | 6 | A-B-A-B-D-E-F |
| pequeno | BFS | 25 | 9 | 4 | A-B-D-E-F |
| grande | DFS | 198 | 177 | 12 | A-B-A-B-A-C-F-C-J-G-H-O-P |
| grande | BFS | 224 | 220 | 8 | A-C-F-C-J-G-H-O-P |

Como ler:

- Nos dois cenários a **BFS acha o caminho mais barato** (4 contra 6; 8 contra 12).
- A **DFS examina um pouco menos de estados**, mas devolve um caminho que vai e volta até quase esgotar a energia.
- No cenário grande, os **repetidos barrados** (220) são quase tantos quanto os expandidos (224): a AVL evitou que cada um deles fosse examinado de novo. Sem controle nenhum, a mesma BFS expande 7.913 estados (seção 5.11).

**Tamanho do espaço de busca.** [`limite_de_estados(mapa)`](../../jogo/fase5.py#L175) calcula vértices × 2^pistas × (energia + 1):

| Cenário | Conta | Limite | Realmente alcançáveis |
| --- | --- | --- | --- |
| pequeno | 9 × 4 × 7 | 252 | 66 |
| grande | 16 × 8 × 13 | 1.664 | 518 |

Cada pista a mais **dobra** o limite. É por isso que a busca fica cara quando o problema cresce: o número de situações possíveis cresce muito mais rápido que o número de locais.

### 7.4 A árvore de busca desenhada

[`render.desenhar_arvore_de_busca(resultado)`](../../interface/render.py#L231) usa o dicionário `arvore` (filho → pai) para montar a lista de filhos de cada estado e imprime um estado por linha, com recuo conforme a profundidade. Começo da árvore da BFS no mapa de Verídia:

```
A/6 *
  B/5+SEQ *
    A/4+SEQ
      B/3+SEQ
        A/2+SEQ
        D/2+AUT+SEQ
        G/2+SEQ
      C/3+SEQ
        E/2+SEQ
        A/2+SEQ (repetido)
        G/2+SEQ (repetido)
    D/4+AUT+SEQ *
      ...
      E/3+AUT+SEQ *
        C/2+AUT+SEQ
        F/2+AUT+SEQ *
```

Como ler: cada linha é um estado no formato `posição/energia+pistas`. O recuo mostra quem gerou quem. `*` marca o caminho encontrado. `(repetido)` marca um estado que a AVL barrou naquele ponto: ele já tinha sido alcançado por outro caminho. A árvore inteira está em `docs/revisao/dados-para-relatorio.md`, seção 7, e na opção 7 da Fase 5.

### 7.5 A interface

Três arquivos, cada um com um papel:

| Arquivo | Papel | Tem `print`/`input`? |
| --- | --- | --- |
| [interface/render.py](../../interface/render.py) | monta os textos: recebe dados e **devolve uma string** | não |
| [interface/menu.py](../../interface/menu.py) | lê as teclas, chama as regras de `jogo/` e imprime o que `render` devolve | sim |
| [main.py](../../main.py) | pede a seed, cria o `Progresso` e roda o menu inicial | sim |

**Por que `render` devolve texto em vez de imprimir.** Porque texto pode ser testado. `tests/test_render.py` confere, por exemplo, que a pilha é desenhada do topo para a base, sem precisar de terminal.

**Leitura de entrada.** [`ler_opcao(pergunta, validas)`](../../interface/menu.py#L144) repete a pergunta até a resposta ser uma das opções válidas. Como toda leitura de menu passa por ela, entrada inválida é tratada em um lugar só. [`ler_inteiro`](../../interface/menu.py#L153) faz o mesmo para números (usada na seed).

**As telas não decidem nada.** Em [`laco_da_triagem`](../../interface/menu.py#L297), quando o jogador escolhe "Aceitar", o menu só faz `triagem.executar(ACEITAR)` e imprime a mensagem que voltou. Quem decide se pode é a `Triagem`. As telas da triagem e do mapa ([`laco_do_mapa`](../../interface/menu.py#L342)) são usadas tanto nas Fases 2 e 3 quanto na Fase 5.

**Encerramento limpo.** Em `main`, um `try/except` captura `EOFError` e `KeyboardInterrupt` (Ctrl+C) e imprime "Partida encerrada." em vez de um erro.

### 7.6 O progresso

[`Progresso`](../../jogo/progresso.py#L17) guarda a seed, os cinco selos (um vetor de `True`/`False`), quantas vezes cada fase foi reiniciada e o **histórico de ações**, que é uma `ListaDupla` de textos com `inserir_fim`. Reiniciar uma fase não apaga o selo já conquistado. A tela Resultados mostra tudo isso.

### 7.7 O benchmark

Arquivo: [metricas/benchmark.py](../../metricas/benchmark.py). Roda com `python -m metricas.benchmark` e leva cerca de um minuto.

| Função | Mede | Arquivo gerado |
| --- | --- | --- |
| [`medir_ordenacao`](../../metricas/benchmark.py#L62) | comparações, movimentações e tempo dos três sorts, com 100, 1.000 e 5.000 registros, em entrada aleatória, ordenada e inversa | `ordenacao.csv` |
| [`medir_busca`](../../metricas/benchmark.py#L102) | estados expandidos, repetidos, fronteira, custo e tempo das três buscas nos dois cenários, com AVL e sem controle | `busca.csv` |
| [`medir_avl`](../../metricas/benchmark.py#L127) | altura final e número de cada rotação | `avl.csv` |
| [`evidencias_avl`](../../metricas/benchmark.py#L149) | o desenho da árvore antes e depois de cada tipo de rotação | `avl_evidencias.txt` |

Dois cuidados de medição para saber explicar:

- **Tempo é medido 5 vezes e fica a mediana.** O tempo de uma execução varia com o que mais o computador está fazendo. A mediana (o valor do meio, depois de ordenar os cinco) ignora uma medida que tenha saído muito alta por azar. A [`mediana`](../../metricas/benchmark.py#L52) é calculada ordenando os tempos com o nosso próprio `merge_sort`.
- **Comparações e movimentações não precisam de repetição.** Para a mesma entrada, o algoritmo faz sempre exatamente as mesmas operações.

Cada CSV começa com linhas `# ...` descrevendo o ambiente (processador, memória, sistema, versão do Python, data, seed), porque tempos de máquinas diferentes não são comparáveis.

### 7.8 Os testes

**O que é um teste aqui.** Cada arquivo em `tests/` tem classes com métodos cujo nome começa com `test_`. Cada método monta uma situação pequena, executa o código e afirma o que deveria acontecer:

```python
def test_varios_push_e_pop_saem_em_ordem_lifo(self):
    pilha = Pilha()
    for item in [1, 2, 3, 4, 5]:
        pilha.push(item)
    retirados = []
    while not pilha.esta_vazia():
        retirados.append(pilha.pop())
    self.assertEqual(retirados, [5, 4, 3, 2, 1])
```

Se o resultado for diferente do esperado, o teste falha e mostra a diferença. `python -m unittest discover -s tests -v` roda os 373 e lista um por um.

**Os tipos de teste que temos**, com um exemplo de cada:

| Tipo | O que faz | Exemplo |
| --- | --- | --- |
| Caso-limite | testa os extremos | pilha vazia, vetor de um elemento, `pop` em pilha vazia levanta o erro certo |
| Valor calculado à mão | compara com uma conta feita no papel | ordem de visita A B C D E F da BFS; Bubble em vetor ordenado de 100 faz 99 comparações |
| Comparação com gabarito | compara com uma referência confiável | os três sorts contra o `sorted()` do Python, que só é usado nos testes |
| Propriedade | confere uma regra que deve valer sempre | depois de cada uma de 1.000 inserções, a AVL está ordenada e dentro do limite de altura |
| Exaustivo | percorre todas as possibilidades | as 48 configurações da triagem; os 66 estados alcançáveis do mapa |
| "Recusa não altera" | tira uma foto antes e outra depois de uma jogada inválida | `conferir_recusa` em `test_triagem.py` |
| Integração | confere que partes diferentes combinam | o caminho do solver refeito como jogadas manuais chega ao mesmo estado |

| Arquivo | Testes | Arquivo | Testes |
| --- | --- | --- | --- |
| `test_pilha.py` | 10 | `test_regras.py` | 58 |
| `test_fila.py` | 10 | `test_triagem.py` | 40 |
| `test_lista.py` | 26 | `test_fase1.py` | 13 |
| `test_avl.py` | 21 | `test_fase4.py` | 13 |
| `test_ordenacao.py` | 24 | `test_fase5.py` | 31 |
| `test_registro.py` | 18 | `test_integracao.py` | 8 |
| `test_grafo.py` | 16 | `test_gerador.py` | 8 |
| `test_busca.py` | 20 | `test_render.py` | 28 |
| `test_estado.py` | 8 | `test_benchmark.py` | 14 |
| `test_progresso.py` | 7 | **total** | **373** |

As sequências-resposta dos enigmas (por exemplo, a solução da triagem) aparecem **só** em `tests/`, como valor esperado. No código do jogo elas não existem.

### 7.9 Perguntas

<details><summary>O que faz o relatório dizer "inconsistente"?</summary>

Qualquer uma das cinco verificações falhar. A propriedade `consistente` percorre a lista de verificações e devolve `False` na primeira que não passou. Exemplos: lote ordenado pelo critério errado, triagem incompleta, nenhum caminho registrado.
</details>

<details><summary>Como mostrar que o relatório não é um texto fixo?</summary>

Pedindo o relatório antes de fazer as etapas (sai tudo `[FALHA]` e "inconsistente") e depois de fazê-las (sai tudo `[ OK ]`). E mostrando no código que cada linha vem de uma função `verificar_...` que recebe os dados reais da partida.
</details>

<details><summary>Por que a BFS serve para validar o caminho manual do jogador?</summary>

Porque a BFS devolve o caminho com o menor número de movimentos, e no jogo todo movimento custa 1. Então o custo da BFS é o menor custo possível. Se o jogador gastou o mesmo, o caminho dele é mínimo; se gastou mais, a diferença é quantos movimentos sobraram. Com custos diferentes por aresta essa conclusão não valeria.
</details>

<details><summary>Onde um algoritmo de ordenação é usado fora da Fase 1?</summary>

Em `comparar_buscas`, que ordena a tabela de resultados BFS × DFS por estados expandidos com o nosso `merge_sort`; e no benchmark, onde a mediana dos tempos é calculada ordenando com o `merge_sort`.
</details>

<details><summary>O gerador de mapas pode produzir um mapa sem solução? Onde isso é tratado?</summary>

Pode. `preparar_cenario_grande` gera um mapa, roda a BFS e, se não houver caminho, gera outro com o mesmo gerador da seed, até achar um que tenha. O teste `test_cenario_sempre_tem_solucao` confere com 15 seeds.
</details>

<details><summary>Por que ligar cada local novo a um anterior garante que o mapa é conexo?</summary>

O primeiro local está sozinho. O segundo é ligado a ele. O terceiro é ligado a um dos dois, que já estão ligados entre si. E assim por diante: cada local novo entra pendurado em algo que já está conectado ao início.
</details>

<details><summary>Por que o espaço de busca cresce tão rápido?</summary>

Porque o estado combina posição, conjunto de pistas e energia. O limite é vértices × 2^pistas × (energia + 1): cada pista nova dobra o número de situações possíveis. O mapa pequeno tem até 252 estados; o grande, com uma pista e 7 locais a mais e o dobro de energia, tem até 1.664.
</details>

<details><summary>Por que <code>render.py</code> não tem <code>print</code>?</summary>

Para que os desenhos possam ser testados e para manter uma separação clara: `render` monta o texto, `menu` decide quando mostrar. Há 28 testes que conferem os textos gerados.
</details>

<details><summary>Quem decide se uma jogada é válida: o menu ou as regras?</summary>

As regras. O menu só chama `triagem.executar(...)` ou `exploracao.mover(...)` e imprime a mensagem devolvida. Nenhum `if` de regra de jogo existe em `interface/`.
</details>

<details><summary>Por que o tempo é a mediana de 5 execuções?</summary>

Porque o tempo de uma execução sofre interferência de outros programas. A mediana descarta naturalmente uma medida anormal, coisa que a média não faz. Comparações e movimentações não variam, então não precisam de repetição.
</details>

<details><summary>O que os testes provam e o que não provam?</summary>

Provam que, nos casos testados, o código se comporta como esperado, incluindo os casos-limite, os valores da arquitetura e as propriedades da AVL. Não provam que não existe nenhum erro: teste mostra a presença de acertos nos casos cobertos, não a ausência de falhas em todos os casos possíveis. Por isso há testes de tipos diferentes (limite, exaustivo, propriedade, integração).
</details>

---

## 8. Complexidade: tabela única

> **Em palavras simples**
>
> Esta é a "cola" de complexidade do projeto inteiro. Para cada operação: quanto custa e a frase que justifica. Se a professora apontar para uma função e perguntar "qual a complexidade e por quê?", a resposta está aqui. Lembrete da seção 0.1: `n` é a quantidade de itens; O(1) não depende de `n`; O(n) cresce junto com `n`; O(log n) cresce muito devagar; O(n²) cresce muito rápido.

### Estruturas

| Estrutura | Operação | Custo | Justificativa em uma frase |
| --- | --- | --- | --- |
| Pilha | `push`, `pop`, `topo` | O(1) | só mexe no nó do topo |
| Fila | `enqueue`, `dequeue`, `frente` | O(1) | tem referência direta para a frente e para o fim |
| Lista dupla | inserir ou remover no início ou no fim | O(1) | tem referência para as duas pontas e cada nó conhece o anterior |
| Lista dupla | `inserir_em`, `remover(item)`, `buscar` | O(n) | precisa caminhar nó a nó até o ponto certo |
| todas as três | `len`, `esta_vazia` | O(1) | o tamanho fica guardado em um contador |
| AVL | `buscar`, `inserir` | O(log n) | desce um nível por comparação, e a altura é mantida em cerca de log₂ n |
| AVL | uma rotação | O(1) | troca três referências |
| AVL | `em_ordem`, `desenhar` | O(n) | visita cada nó uma vez |
| Grafo | `vizinhos`, `aresta` | O(grau) | percorre só a lista do vértice |
| Grafo | `adicionar_aresta` | O(grau) | procura duplicata e a posição em ordem alfabética |

### Algoritmos

| Algoritmo | Melhor caso | Caso médio | Pior caso | Espaço extra | Justificativa |
| --- | --- | --- | --- | --- | --- |
| Bubble Sort | O(n) | O(n²) | O(n²) | O(1) | até n−1 passadas de até n−1 comparações; em vetor ordenado para na primeira |
| Merge Sort | O(n log n) | O(n log n) | O(n log n) | O(n) | sempre divide ao meio: log₂ n níveis, n elementos por nível |
| Quick Sort | O(n log n) | O(n log n) | O(n²) | O(log n) | depende de o pivô dividir bem; a mediana de três ajuda |
| `primeira_inversao` | O(1) | O(n) | O(n) | O(1) | um percurso comparando vizinhos |
| Fisher-Yates (`embaralhar`) | O(n) | O(n) | O(n) | O(1) | uma troca por posição |
| BFS, DFS | — | — | O(V + E) operações de fronteira | O(V) | cada estado é expandido uma vez; cada transição gera uma inserção na fronteira |
| BFS, DFS com a AVL | — | — | O((V + E) · log V) | O(V) | cada estado retirado da fronteira custa uma inserção O(log V) na AVL |

Nas buscas, V é o número de **estados** alcançáveis e E o de transições entre eles, não o número de locais do mapa.

### Regras do jogo

| Função | Custo | Justificativa |
| --- | --- | --- |
| `pode_custodiar`, `pode_reter`, `pode_descartar` | O(1) | olham só o último da lista, o tamanho da pilha ou um campo |
| `Triagem.executar` | O(1) | uma validação e operações de ponta |
| `Triagem.desfazer` | O(n) no tamanho do histórico | refaz todas as ações anteriores |
| `explicar_bloqueio` | O(grau) | procura a aresta na lista do vértice |
| `acoes_validas` | O(grau²) | um `explicar_bloqueio` por vizinho; o grau máximo no mapa é 4 |
| `aplicar` | O(grau), ou O(V + E) quando coleta pista | ao coletar, percorre as arestas para achar as portas da pista |
| `ExploracaoDoMapa.desfazer` | O(1) | um `pop` na pilha de estados |
| `Estado.chave` | O(p log p), p = pistas e portas | ordena meia dúzia de textos |
| `carregar_lote`, `verificar_integridade` | O(n) | um percurso do vetor |

### Tamanho do espaço de estados

Limite superior = vértices × 2^pistas × (energia + 1). Mapa de Verídia: 9 × 4 × 7 = 252. Cenário grande: 16 × 8 × 13 = 1.664. Cada pista nova dobra o limite: o crescimento é **exponencial** no número de pistas.

---

## 9. Perguntas que o enunciado manda saber responder

> **Em palavras simples**
>
> O enunciado usa várias vezes frases como "você deverá explicar" e "você deverá justificar". Cada uma delas é uma pergunta quase certa na apresentação. Aqui estão todas, na ordem do enunciado, com uma resposta curta que vocês podem dizer com as próprias palavras e o lugar do código para abrir. Treinem falar a resposta **e** mostrar o arquivo.

### Fase 1 (seção 5 do enunciado)

**1. "Qual algoritmo e qual critério de comparação garantem a ordem solicitada?"**

O critério é a chave composta `(zona, seção, horário, id)`: compara a zona; se empatar, a seção; se empatar, o horário. Com essa chave, **qualquer um dos três algoritmos** garante a ordem, porque o id no fim elimina os empates. Ordenar só pelo primeiro campo não basta: registros da mesma zona ficariam em qualquer ordem. Abrir: [`chave_auditoria`](../../jogo/fase1.py#L35).

**2. "Comparar tempo, comparações e movimentações em tamanhos diferentes."**

Medimos com 100, 1.000 e 5.000 registros em três tipos de entrada. Com 5.000 embaralhados: Bubble 12,5 milhões de comparações, Merge 55 mil, Quick 67 mil. Com a entrada já ordenada, o Bubble faz só 4.999, por causa da parada antecipada. As tabelas estão na seção 2.8 e em `docs/revisao/dados-para-relatorio.md`.

**3. "Testes que verifiquem se a ordenação está correta e se nenhum registro foi perdido ou duplicado."**

[tests/test_ordenacao.py](../../tests/test_ordenacao.py): os três algoritmos comparados com o `sorted()` do Python em vetor vazio, de um elemento, já ordenado, invertido, com repetidos e com chave composta; e o teste de integridade (mesmo tamanho, mesmo conjunto de ids).

### Fase 2 (seção 6)

**4. "Explicar se escolheu lista simplesmente ou duplamente ligada."**

Duplamente ligada. Cada nó aponta para o anterior e para o próximo. Vantagens: remover do fim em O(1) e percorrer de trás para frente (mostramos a custódia nos dois sentidos). Custo: uma referência a mais por nó. Abrir: [estruturas/lista_ligada.py](../../estruturas/lista_ligada.py).

**5. "Definir regras explícitas para quais itens podem ser transferidos e como uma ação pode ser desfeita."**

Três validadores: a custódia só aceita evidência CONFERIDA com lacre maior que o da última; a pilha de retenção aceita até 2; só DIVERGENTE vai para o descarte. Desfazer: toda ação válida vai para uma pilha de histórico; para desfazer, tira-se a última e as anteriores são reexecutadas a partir do início. Abrir: [jogo/regras_triagem.py](../../jogo/regras_triagem.py) e [`desfazer`](../../jogo/fase2.py#L101).

**6. "O enigma não deve ser resolvido por uma sequência fixa escondida no código."**

A sequência E2, E4, E1, E6 não aparece em nenhum arquivo de `jogo/`. Ela é consequência dos lacres (que estão em `dados/triagem.json`) e da regra "lacre maior que o último". Mudando os lacres no JSON, a solução muda sem alterar o código. A sequência só aparece nos testes, como resultado esperado.

**7. "Uma tentativa inválida não pode apagar ou corromper dados" e "remoção em estrutura vazia deve ser tratada".**

A validação acontece antes de qualquer remoção: `validar` usa `frente()` e `topo()`, que só olham. Se a estrutura está vazia, ela levanta `EstruturaVaziaError`, que a `Triagem` captura e transforma em mensagem. Os testes tiram um retrato das estruturas antes e depois de cada recusa. Abrir: [`executar`](../../jogo/fase2.py#L71).

### Fase 3 (seção 7)

**8. "O grafo poderá ser dirigido ou não dirigido, conforme a regra escolhida e justificada."**

Não dirigido: os corredores valem nos dois sentidos. A restrição de movimento vem das portas, não da direção. Abrir: [`adicionar_aresta`](../../modelo/grafo.py#L37), que insere a ligação nas duas listas.

**9. "Representar por lista ou matriz de adjacência. Explicar a escolha."**

Lista de adjacência. O mapa é esparso (12 conexões de 36 possíveis) e a busca só precisa dos vizinhos de um local, o que na lista custa o número de vizinhos. Ocupa O(V + E) em vez de O(V²).

**10. "Explicar em quais condições a BFS encontra o caminho com menor número de arestas."**

Sempre: a BFS explora por camadas de distância, então o primeiro caminho encontrado é o de menos arestas. Isso **só é também o menor custo** quando todas as arestas custam o mesmo. No jogo todo movimento custa 1, então coincide. Temos um teste com custos diferentes em que a BFS devolve o caminho de menos arestas e mais caro. Abrir: `test_bfs_minimiza_arestas_e_nao_custo` em [tests/test_busca.py](../../tests/test_busca.py).

**11. "O grafo poderá ser explícito ou implícito, desde que documentado."**

Os dois. O **mapa** é explícito: 9 locais e 12 conexões guardados, lidos de um JSON. O **espaço de estados** em que a busca roda é implícito: os vizinhos de um estado são gerados na hora pelas regras (`acoes_validas` e `aplicar`).

**12. "Cada estado deverá considerar mais do que a posição atual."**

O estado tem posição, pistas coletadas, portas liberadas e energia. Dois estados na mesma posição são diferentes se as pistas diferem, porque permitem ações diferentes. Abrir: [`Estado`](../../modelo/estado.py#L7).

**13. "Transformar essas frases em regras formais e demonstrar, com pelo menos dois cenários, que o solver não aceita caminhos que violem as condições."**

As frases viraram: R3.1 (movimento exige aresta, energia e pista da porta), R3.3 (toda entrada em E exige SEQ) e R3.4 (toda entrada em F exige AUT, e AUT só existe em D). Dois cenários de teste: (a) o caminho mais curto no desenho, A-C-E-F, é recusado por `aplicar` e o solver devolve A-B-D-E-F; (b) num mapa variante sem a pista SEQ, o solver não passa por E e devolve A-B-D-H-I-F. Abrir: `TestCenariosDoSolver` em [tests/test_regras.py](../../tests/test_regras.py).

**14. "Explicar por que escolheu BFS ou DFS para o desafio" (seção 3).**

Implementamos as duas. Para achar o caminho do mapa, a escolha é a **BFS**: ela garante o menor número de movimentos, e cada movimento gasta energia. A DFS acha uma solução examinando menos estados neste mapa (18 contra 25), mas o caminho dela custa 6 em vez de 4. Por isso a Fase 5 usa a BFS para validar o caminho do jogador.

### Fase 4 (seção 8)

**15. "Escolher uma aplicação da AVL e justificar por que ela é adequada."**

Guardar os estados já visitados pelo solver. A pergunta "já vi este estado?" é feita para cada estado examinado; a AVL responde em O(log n) garantido, mesmo quando as chaves chegam quase em ordem, caso em que uma árvore comum viraria uma lista.

**16. "Definir uma chave única e comparável para cada estado."**

`(posição, pistas em ordem alfabética, portas em ordem alfabética, energia)`. É única porque contém tudo o que distingue um estado; é comparável porque é uma tupla, e o Python compara tuplas campo a campo. Abrir: [`Estado.chave`](../../modelo/estado.py#L15).

**17. "Implementar as rotações necessárias" e "exibir a altura e o fator de balanceamento".**

Quatro casos em [`_rebalancear`](../../estruturas/avl.py#L98): LL e RR (rotação simples), LR e RL (dupla). `desenhar()` mostra altura e FB de cada nó. As sequências de exemplo e os desenhos antes e depois estão na seção 6.4.

**18. "Demonstrar que estados repetidos são identificados e não são expandidos novamente."**

Três evidências: `estados_repetidos` conta quantas vezes a AVL barrou um estado (9 na BFS do mapa); `ordem_visita` nunca tem chave repetida; e rodando sem controle a busca expande mais (34 contra 25 no mapa pequeno; 7.913 contra 224 no grande).

**19. "Explicar a complexidade de busca e inserção em função da altura."**

As duas custam O(h), onde h é a altura: descem um nível por comparação. A AVL garante h ≤ 1,44 · log₂(n + 2), logo O(log n). Medido: 5.000 chaves em ordem crescente deram altura 13.

**20. "Mostrar que essas configurações não podem receber a mesma chave" e "identificar quando duas configurações são realmente equivalentes".**

É a Fase 4. Em G com a pista SEQ e em G sem ela têm chaves diferentes (as pistas diferem) e as duas são aceitas pela AVL. Em D por A-B-A-B-D e em D por A-B-G-B-D têm a mesma chave, e a AVL recusa a segunda.

**21. "Apresentar uma sequência de inserções que provoque rotação, os desenhos antes e depois, a busca por chave existente e por chave inexistente."**

Está em `metricas/resultados/avl_evidencias.txt` e na seção 6.4: por exemplo, 10, 20, 30 provoca a rotação RR. Lá também há `buscar(40) -> True` e `buscar(45) -> False`.

### Fase 5 (seção 9)

**22. "Demonstrar que o resultado decorre das regras e não de uma resposta pré-programada."**

O relatório final é montado por cinco funções de verificação. Pedido antes das etapas, sai inconsistente; depois, consistente. O caminho é reexecutado passo a passo por `aplicar`. Não há sequência de solução no código do jogo.

**23. "Comparar BFS e DFS em pelo menos dois cenários."**

Mapa de Verídia (9 locais, energia 6) e mapa gerado (16 locais, 3 pistas, energia 12). Tabela na seção 7.3: a BFS acha o caminho mais barato nos dois; a DFS examina um pouco menos de estados e devolve caminhos mais caros.

**24. "Discutir o efeito da quantidade de estados possíveis sobre o espaço de busca."**

O limite é vértices × 2^pistas × (energia + 1). Cada pista dobra o número de estados; cada ponto de energia acrescenta uma camada. De 252 no mapa pequeno para 1.664 no grande. Sem controle de visitados, a BFS do mapa grande expande 7.913 estados em vez de 224.

**25. "Identificar claramente caso-base, chamadas recursivas e condição de retorno."**

Em [`_visitar`](../../algoritmos/busca.py#L142), marcados com comentários. Casos-base: estado repetido; estado é o objetivo; sucessores esgotados. Chamada recursiva: uma por sucessor. Retorno: `if encontrou: return True`.

**26. "Visualizar ou registrar a árvore de busca."**

O campo `arvore` do resultado guarda, para cada estado, de qual estado ele veio. A opção 7 da Fase 5 desenha essa árvore com recuo, marcando o caminho e os repetidos (seção 7.4).

**27. "Explicar como a árvore de busca cresce e por que a exploração pode se tornar custosa."**

De cada estado saem até 4 movimentos, e de cada um deles mais até 4. O número de caminhos cresce de forma multiplicativa a cada passo. O que segura o crescimento é reconhecer estados repetidos: muitos caminhos diferentes levam à mesma situação, e a AVL faz cada situação ser examinada uma vez só.

**28. "Não é necessário explorar todas as possibilidades se o objetivo for encontrar uma solução; a decisão deve ser justificada."**

As buscas param na primeira solução. Para a BFS isso já é o melhor caminho possível em número de movimentos, então continuar não acharia nada melhor. Para a DFS, parar na primeira é o comportamento esperado de quem só quer saber se existe caminho.

**29. "Utilizar ao menos um algoritmo de ordenação em uma etapa do relatório final."**

`comparar_buscas` ordena a tabela BFS × DFS com o nosso Merge Sort. Abrir: [`comparar_buscas`](../../jogo/fase5.py#L189).

### Regras gerais e uso de IA

**30. "Os dados de entrada precisam ser reproduzíveis."**

Toda aleatoriedade usa um `random.Random(seed)` passado por parâmetro. A seed aparece em todas as telas e no cabeçalho dos CSVs. Mesma seed, mesmo lote, mesmo mapa gerado, mesmos contadores.

**31. "O modo solver deve usar os mesmos estados e regras do modo manual."**

`resolver` gera os sucessores com `acoes_validas` e `aplicar`; o modo manual chama `aplicar` em `mover`. O teste de integração refaz o caminho do solver como jogadas manuais.

**32. "Como vocês usaram IA e como validaram?"**

Respondam com o que vocês realmente fizeram. Os fatos sobre a ferramenta estão em [docs/log_iag.md](../log_iag.md): a arquitetura foi desenhada com o Claude e o código foi gerado pelo Claude Code em sete incrementos, cada um com seus testes. Duas decisões foram do grupo: pivô por mediana de três e desfazer por reexecução. As decisões que a ferramenta tomou sozinha estão listadas, com o motivo, em [docs/revisao/decisoes.md](../revisao/decisoes.md). A parte de vocês é a validação: rodar os testes, jogar, refazer os exemplos deste guia à mão e conseguir explicar cada módulo. As duas últimas colunas do `log_iag.md` ("alterações feitas por mim" e "como foi validado") estão em branco justamente para vocês preencherem com isso.

---

## 10. Roteiro de apresentação

> **Em palavras simples**
>
> Uma sugestão de como mostrar o trabalho: primeiro o jogo funcionando, depois o código por trás de cada fase. Para cada fase, a mesma receita: **jogar um pouco, provocar um erro de propósito, abrir o arquivo que explica**. Adaptem ao tempo que tiverem.

### 10.1 Antes do dia

- [ ] Rodar `python -m unittest discover -s tests` e ver "OK" com 543 testes.
- [ ] Jogar as cinco fases no PowerShell pelo menos uma vez. O roteiro de teclas está em [docs/revisao/RESUMO.md](../revisao/RESUMO.md).
- [ ] Refazer no papel: uma ordenação de 5 números com cada algoritmo (seções 2.4 a 2.6), a BFS e a DFS no grafo de 6 vértices (seções 4.3 e 4.5) e a inserção de 10, 20, 30 na AVL (seção 6.4).
- [ ] Cada pessoa do grupo conseguir responder as perguntas do capítulo que vai apresentar.
- [ ] Combinar quem fala o quê. Uma divisão natural: (a) estruturas e Fase 2; (b) ordenação e Fase 1; (c) grafo, buscas e Fase 3; (d) AVL, Fase 4 e Fase 5.

### 10.2 Ordem sugerida

| Passo | O que mostrar | O que dizer | Arquivo para abrir |
| --- | --- | --- | --- |
| 1 | `python main.py`, tela inicial | a história em duas frases; a seed aparece em toda tela e repete os mesmos dados | [main.py](../../main.py) |
| 2 | o diagrama de pastas (seção 0.3) | as camadas: interface, jogo, algoritmos, estruturas; a dependência só desce | — |
| 3 | Fase 1: ordenar com o critério 3 (recusado), depois com o 4 (aceito) | o jogo confere o resultado, não a opção; a chave composta | [jogo/fase1.py](../../jogo/fase1.py), [algoritmos/ordenacao.py](../../algoritmos/ordenacao.py) |
| 4 | Fase 2: aceitar E1, tentar aceitar E2 (recusado), desfazer, fazer a solução | fila, pilha e lista próprias; validar antes de mover; desfazer com pilha | [jogo/fase2.py](../../jogo/fase2.py), [estruturas/](../../estruturas/) |
| 5 | Fase 3: ir para C e tentar E (bloqueado); depois A-B-D-E-F | o estado tem quatro campos; as regras em um lugar só | [jogo/regras_mapa.py](../../jogo/regras_mapa.py) |
| 6 | Resolver com BFS e com DFS | mesma busca, fila ou pilha; caminhos diferentes; os repetidos barrados pela AVL | [algoritmos/busca.py](../../algoritmos/busca.py), [jogo/fase3.py](../../jogo/fase3.py) |
| 7 | Fase 4: os três pares | a chave do estado; a AVL recusa a duplicata; o desenho com altura e FB | [estruturas/avl.py](../../estruturas/avl.py) |
| 8 | Fase 5: relatório antes (inconsistente) e depois (consistente); opção 6 (tabela BFS × DFS); opção 7 (árvore de busca) | o relatório é calculado; comparação em dois cenários | [jogo/fase5.py](../../jogo/fase5.py) |
| 9 | `python -m unittest discover -s tests` | 543 testes; os tipos de teste | [tests/](../../tests/) |
| 10 | as tabelas de `dados-para-relatorio.md` | Bubble × Merge × Quick; com e sem AVL | [docs/revisao/dados-para-relatorio.md](../revisao/dados-para-relatorio.md) |

### 10.3 Como provocar cada feedback de erro

O enunciado pede "pelo menos um feedback para jogadas inválidas" em cada fase. Onde provocar:

| Fase | O que fazer | Mensagem que aparece |
| --- | --- | --- |
| 1 | ordenar com o critério 3 (zona e seção) | "Lote RECUSADO. Primeiro ponto fora de ordem: posição 8: …" |
| 2 | opção 5 (Descartar) logo no início | "E1 não pode ser descartada: está CONFERIDA" |
| 2 | opção 2 (Aceitar) duas vezes no início | "E2 não pode entrar na custódia: o lacre 1 não é maior que o lacre 3 de E1…" |
| 2 | opção 4 (Recuperar) com a pilha vazia | "a pilha de retenção está vazia" |
| 3 | ir para C (opção 2) e tentar E (opção 2) | "Bloqueado: a passagem para E exige a pista SEQ" |
| 3 | andar, desfazer (d) e repetir o mesmo movimento | "…você já esteve nesta mesma configuração" |
| 4 | responder errado a um par | "Resposta errada." e a explicação do que difere |
| 5 | pedir o relatório (opção 5) antes das etapas | cinco linhas `[FALHA]` e "INCONSISTENTE" |
| qualquer menu | digitar uma opção que não existe | "Opção inválida. Digite uma destas: …" |

### 10.4 Perguntas difíceis e respostas honestas

Melhor responder com franqueza do que ser pego de surpresa.

**"Vocês usaram `dict` ou `set` do Python em algum lugar?"**
Sim, em papéis que não substituem as estruturas avaliadas: o `Grafo` usa `dict` para a lista de adjacência (a arquitetura previa isso até confirmação da professora); a árvore de busca é um `dict` filho → pai; a carga usa um `set` para detectar id repetido. O controle de estados visitados do solver, que é o papel pedido para a AVL, é feito só pela AVL.

**"E `sorted()`?"**
Só em dois lugares: dentro de `Estado.chave`, para pôr meia dúzia de pistas em ordem alfabética, e nos testes, como gabarito para conferir os nossos sorts. Nenhuma ordenação do jogo usa `sorted()` ou `.sort()`.

**"O Quick Sort de vocês tem algum ponto fraco?"**
Tem. Com muitas chaves iguais, a partição de Lomuto põe todos os iguais do mesmo lado e o algoritmo cai para O(n²): fica lento. Ele não quebra, porque a recursão é feita só no lado menor do pivô, o que limita a profundidade a log₂ n. Não acontece no jogo (12 registros) nem no benchmark (chave sem empates). A melhoria seria a partição em três vias.

**"Por que o solver passa duas vezes pelo mesmo lugar?"**
Porque ele não busca em locais, busca em estados. Voltar ao local A com menos energia ou com uma pista nova é outro estado. É isso que permite ao solver ir até B buscar a pista SEQ e depois usar a porta.

**"A solução dos enigmas está no código?"**
Não no código do jogo. Aparece apenas em `tests/`, como resultado esperado, e no roteiro de demonstração em `docs/`. Dá para mostrar com uma busca por "E2" na pasta `jogo/`: não há ocorrência da sequência.

**"A arquitetura fala em 42 estados alcançáveis; o código dá 66?"**
São duas contagens. 66 é o total de estados alcançáveis no mapa. 42 é quantos estados distintos a BFS chega a **gerar** até encontrar o destino. Um teste mede as duas. Está registrado em `docs/revisao/pendencias.md`.

**"Por que a DFS expandiu menos estados que a BFS, se ela é 'pior'?"**
Ela não é pior em tudo. Ela mergulha em um caminho e, neste mapa, esbarra em uma solução cedo. Mas a solução que ela devolve custa mais (6 contra 4). A BFS examina mais porque garante o caminho mais curto.

**"O que acontece com entrada inválida do usuário?"**
Toda leitura de menu passa por `ler_opcao`, que repete a pergunta até receber uma opção válida. Ctrl+C encerra a partida com uma mensagem, sem erro na tela.

**"Vocês testaram o jogo com alguém de fora?"**
Respondam o que for verdade no dia. Até a entrega deste guia, o jogo tinha sido executado só com entradas simuladas; o teste com uma pessoa de fora é uma pendência registrada em `docs/revisao/pendencias.md`.

### 10.5 Frases que resumem o projeto

Se der branco, estas seis frases cobrem o essencial:

1. As estruturas (pilha, fila, lista, AVL) são nossas, feitas com nós encadeados, e cada uma é testada sozinha.
2. O jogo confere **resultados** com regras; não existe resposta pronta no código.
3. Antes de mexer em qualquer estrutura, o programa valida; jogada inválida não altera nada.
4. Um estado é posição, pistas, portas e energia; o caminho não faz parte dele.
5. BFS e DFS são o mesmo código com fila ou pilha; a BFS garante o caminho com menos movimentos.
6. A AVL responde "já vi este estado?" em O(log n) e impede o solver de repetir trabalho.

---

## 11. Glossário

Em ordem alfabética. Entre parênteses, onde o termo aparece no guia.

| Termo | Significado simples |
| --- | --- |
| **Algoritmo** | Receita: sequência de passos para resolver um problema. (0.1) |
| **Altura (de árvore)** | Número de níveis da árvore. Vazia = 0; só a raiz = 1. (6.2) |
| **Aresta** | Ligação entre dois vértices de um grafo. No jogo, um corredor entre dois locais. (4.1) |
| **Árvore binária de busca** | Árvore em que, em cada nó, os menores ficam à esquerda e os maiores à direita. (6.1) |
| **Árvore de busca** | Registro de "quem descobriu quem" durante uma busca: cada estado aponta para o estado de onde veio. Não confundir com árvore binária de busca. (4.3, 7.4) |
| **AVL** | Árvore binária de busca que se rebalanceia a cada inserção para manter a altura pequena. (6) |
| **BFS** | Busca em largura. Explora por camadas de distância, usando uma fila. Acha o caminho com menos arestas. (4.3) |
| **Caso-base** | O ponto de parada de uma recursão: o caso pequeno o bastante para ser resolvido direto. (0.1) |
| **Chave (de ordenação)** | O que é comparado para decidir a ordem. Uma função que recebe o item e devolve o valor a comparar. (2.3) |
| **Chave canônica** | Forma única de escrever um estado, de modo que estados iguais sempre deem a mesma chave. (5.2) |
| **Chave composta** | Chave com vários campos, comparados um depois do outro: zona, depois seção, depois horário. (3.1) |
| **Complexidade** | Medida de quanto o trabalho cresce quando a quantidade de dados cresce. Escrita com O(...). (0.1) |
| **Dataclass** | Jeito curto do Python de criar uma classe que só guarda campos. Com `frozen=True`, os campos não podem ser alterados. (0.6) |
| **DFS** | Busca em profundidade. Segue um caminho até o fim antes de tentar outro, usando pilha ou recursão. (4.5) |
| **Espaço de estados** | O conjunto de todas as situações possíveis do jogador e das transições entre elas. É onde o solver busca. (5.6) |
| **Estado** | "Foto" completa da situação: posição, pistas, portas e energia. (5.2) |
| **Estável (ordenação)** | Algoritmo que mantém a ordem original entre itens de chave igual. Bubble e Merge são; Quick não. (2.4) |
| **Estrutura de dados** | Jeito de organizar e guardar dados, com regras para inserir e remover. (0.1) |
| **Expandir (um estado)** | Examinar um estado e gerar os estados seguintes a partir dele. (4.2) |
| **Fator de balanceamento (FB)** | Altura da subárvore esquerda menos a da direita. Na AVL, fica sempre em −1, 0 ou +1. (6.2) |
| **FIFO** | "Primeiro a entrar, primeiro a sair": a regra da fila. (1.3) |
| **Fila** | Estrutura em que se insere no fim e se remove da frente. (1.3) |
| **Fisher-Yates** | Algoritmo de embaralhamento: percorre do fim para o início trocando cada posição com uma sorteada antes dela. (2.2) |
| **Fronteira** | Na busca, os estados já descobertos e ainda não examinados. Fica em uma fila (BFS) ou pilha (DFS). (4.3) |
| **Grafo** | Conjunto de vértices e arestas. No jogo, o mapa. (4.1) |
| **Grafo implícito** | Grafo que não está guardado; os vizinhos são calculados na hora. O espaço de estados é assim. (5.6) |
| **Grau (de um vértice)** | Quantas arestas saem dele: quantos vizinhos tem. (4.1) |
| **Imutável** | Que não pode ser alterado depois de criado. `Registro`, `Evidencia`, `Aresta` e `Estado` são imutáveis. (5.2) |
| **Inversão** | Dois itens vizinhos fora de ordem. (2.7) |
| **LIFO** | "Último a entrar, primeiro a sair": a regra da pilha. (1.2) |
| **Lista de adjacência** | Representação de grafo em que cada vértice guarda a lista dos seus vizinhos. (4.1) |
| **Lista duplamente ligada** | Lista em que cada nó aponta para o anterior e para o próximo. (1.4) |
| **Mediana** | O valor do meio depois de ordenar. Usada para escolher o pivô (mediana de três) e para resumir os tempos do benchmark. (2.6, 7.7) |
| **Movimentação** | Na nossa contagem, uma escrita de item em uma posição de vetor. Uma troca conta 2. (2.3) |
| **Nó** | Caixinha que guarda um item e aponta para um ou dois vizinhos. Peça básica da pilha, da fila, da lista e da árvore. (0.1) |
| **`None`** | Valor do Python que significa "nada". Uma referência `None` não aponta para nenhum nó. (0.1) |
| **Notação O** | Forma de escrever a complexidade: O(1), O(log n), O(n), O(n log n), O(n²). (0.1) |
| **Partição** | Passo do Quick Sort que separa os itens em menores que o pivô e os demais. (2.6) |
| **Pilha** | Estrutura em que se insere e se remove pelo topo. (1.2) |
| **Pista** | Item que o jogador coleta ao entrar em certos locais e que abre portas. (5.1) |
| **Pivô** | Item de referência escolhido pelo Quick Sort para separar os demais. (2.6) |
| **Porta** | Passagem que só pode ser atravessada por quem tem a pista indicada. (5.1) |
| **Recursão** | Função que chama a si mesma para resolver uma parte menor do problema. (0.1) |
| **Referência** | "Seta" de um nó para outro. Diz onde está o próximo nó. (0.1) |
| **Rotação** | Rearrumação de três nós da AVL que devolve o equilíbrio sem quebrar a ordem. Simples (LL, RR) ou dupla (LR, RL). (6.3) |
| **Seed (semente)** | Número que determina a sequência de sorteios. Mesma seed, mesmos dados. (0.1) |
| **Solver** | O modo automático: o programa procura sozinho um caminho, com BFS ou DFS. (5.6) |
| **Sucessores** | Os estados que se alcança com uma ação a partir de um estado. (4.2) |
| **Teste unitário** | Verificação automática de uma parte pequena do código: executa e compara com o resultado esperado. (7.8) |
| **Tupla** | Sequência fixa de valores do Python, escrita entre parênteses: `(3, 14, "18:42:10")`. Tuplas se comparam campo a campo. (0.6) |
| **Vértice** | Ponto de um grafo. No jogo, um local do mapa. (4.1) |
| **Vetor** | Sequência de itens com acesso por posição. No projeto, a `list` do Python que guarda os registros. (2.1) |
| **Visitados** | Registro dos estados que a busca já examinou. No projeto, é a AVL. (4.2, 6.8) |

---

## 12. A interface web

> **Em palavras simples**
>
> A versão web é uma segunda "casca" para o mesmo jogo. Ela não tem regras próprias: cada clique vira um pedido ao servidor, o servidor chama as mesmas funções que o terminal chama, e devolve o que aconteceu. A novidade é que, enquanto a jogada roda, um "espião" anota quais linhas do código foram executadas. Com essas anotações a página mostra a jogada em câmera lenta: o jogo, uma frase simples e a linha real do código andando juntos.
>
> **Se só lembrar de uma coisa:** o código que aparece na tela é o arquivo de verdade do projeto, e nada em `estruturas/`, `algoritmos/`, `modelo/` ou `jogo/` foi alterado para a web funcionar.

Abrir: `python main.py --web`. Arquivos em [interface_web/](../../interface_web/).

| Arquivo | O que faz, em uma frase |
| --- | --- |
| [servidor.py](../../interface_web/servidor.py) | servidor HTTP da biblioteca padrão, só na própria máquina; entrega a página e atende os pedidos |
| [api.py](../../interface_web/api.py) | traduz cada clique em uma chamada ao motor do jogo e monta a resposta |
| [sessao.py](../../interface_web/sessao.py) | guarda a partida em memória, com os mesmos objetos do terminal (`Triagem`, `ExploracaoDoMapa`, `CofreDosEstados`) |
| [gravador.py](../../interface_web/gravador.py) | o "espião": usa `sys.settrace` para saber cada linha executada durante a jogada |
| [narracao.py](../../interface_web/narracao.py) | as regras "quando a função X estiver na linha que contém Y, diga esta frase" |
| [resumos.py](../../interface_web/resumos.py) | os textos de resumo de cada jogada |
| [realce.py](../../interface_web/realce.py) | divide cada linha de código em pedaços com tipo, para a página colorir |
| [static/app.js](../../interface_web/static/app.js) | desenha a página; não decide nenhuma regra de jogo |

**Como a gravação funciona**

1. O Python tem um recurso de depuração, `sys.settrace`, que avisa uma função nossa antes de cada linha ser executada.
2. O gravador liga o aviso, chama a ação do jogo normalmente e desliga no fim (em um `try/finally`, para desligar mesmo se der erro).
3. A cada linha, ele procura uma regra em `narracao.py` para aquela função e aquele trecho de texto. Se achar, anota um passo: arquivo, função, número real da linha, a frase e os dados para o desenho.
4. A regra casa pelo **texto** da linha, não pelo número. Um teste confere que todo trecho ainda existe no código: se alguém editar a função e apagar a linha, o teste avisa.
5. O aviso chega **antes** de a linha rodar. Para mostrar o efeito da linha (uma troca, uma inserção), a regra é do tipo "depois": o gravador segura o passo e o completa no aviso seguinte.

**O menu inicial na web**

A tela Início tem as mesmas cinco opções do terminal, que o enunciado pede (RF01):

| Opção | O que faz | De onde vêm os dados |
| --- | --- | --- |
| Jogar | abre a Fase 1 | - |
| Resolver | abre a Fase 3 já na parte do Solver | - |
| Instruções | mostra o que cada fase pede | `resumos.instrucoes()` |
| Resultados | selos, reinícios de cada fase, cofre e histórico de ações | `api.estado_dos_resultados`, que lê o mesmo `Progresso` do terminal |
| Sair | pede confirmação e desliga o servidor | `POST /api/sair` em `servidor.py` |

**O que o Solver mostra na web**

Além do caminho, do custo e dos estados, ele mostra o **tempo** e a **árvore de busca**.

- O tempo vem de uma segunda execução do mesmo solver, sem o "espião" ligado. Com o espião, cada linha executada gera um aviso, e a busca fica muito mais lenta do que é de verdade.
- A árvore de busca é a mesma do terminal. O resultado da busca guarda só "quem é o pai de cada estado". A função `serializar_arvore_de_busca` inverte isso (monta a lista de filhos de cada estado) e devolve uma linha por estado, com o nível. A página só recua cada linha conforme o nível.

**Perguntas prováveis**

<details><summary>A web tem uma cópia das regras do jogo em JavaScript?</summary>

Não. O JavaScript só desenha. Toda jogada vai ao servidor, que chama as funções de `jogo/` e `algoritmos/`, as mesmas do terminal. Os testes de `tests/test_paridade.py` fazem a mesma sequência de jogadas pela web e direto no motor e comparam o estado final e os selos.
</details>

<details><summary>Como a tela sabe qual linha do código está rodando, sem alterar o código?</summary>

Pelo `sys.settrace`: o Python avisa o gravador a cada linha executada, informando o arquivo e o número da linha. O código observado não precisa de nenhuma chamada extra.
</details>

<details><summary>Gravar os passos muda o resultado da jogada?</summary>

Não. As regras de narração só leem as variáveis; nunca alteram. Há testes comparando comparações, movimentações, movimentos e buscas com e sem gravação.
</details>

<details><summary>Por que o solver não mostra cada regra aplicada?</summary>

Porque seriam milhares de passos. No solver o gravador narra só as linhas da busca (`bfs` e `_visitar`); as regras do mapa rodam normalmente, sem virar passo. A lista de funções chamadas continua completa.
</details>

<details><summary>Por que o tempo do solver na web é medido em uma segunda execução?</summary>

Porque a primeira execução roda com o `sys.settrace` ligado, para gravar os passos. Isso deixa a busca bem mais lenta, e o tempo medido seria o do espião, não o do algoritmo. A segunda execução chama a mesma função `resolver`, com uma AVL nova e sem gravação, e é dela o tempo mostrado.
</details>

<details><summary>O que acontece quando alguém clica em Sair na página?</summary>

A página manda `POST /api/sair`. O servidor responde "Partida encerrada" e chama `shutdown()`, que faz o laço `serve_forever` parar. O `main.py` então imprime o aviso no terminal e o programa termina. Como a partida fica só na memória, os selos se perdem; por isso a tela pede confirmação antes.
</details>

<details><summary>O jogo está publicado em um link. Onde o Python roda, se o GitHub Pages não tem servidor?</summary>

No navegador de quem abre o link. Existe um projeto chamado Pyodide, que é o próprio Python preparado para rodar dentro do navegador. A página baixa o Pyodide, abre um arquivo `projeto.zip` com o código do jogo e passa a chamar esse código direto, sem rede.

A peça que faz a troca é a "ponte", na pasta [publicacao/](../../publicacao/):

- `ponte.js` intercepta os pedidos que a página faria ao servidor (`/api/jogo`, `/api/acao`...) e os entrega ao Python;
- `ponte.py` recebe o pedido e chama as mesmas funções de `interface_web/api.py` que o servidor local chama;
- `montar_site.py` monta a pasta do site: a página, o estilo, a ponte e o zip.

Nenhuma regra foi reescrita: é o mesmo código, só que executado em outro lugar. Um teste extrai o zip em uma pasta vazia e joga a partir dele, para garantir que nada ficou de fora. Endereço: https://andrepjr.github.io/urna-logica/
</details>

<details><summary>Como o código aparece colorido na tela? Usaram alguma biblioteca?</summary>

Nenhuma de fora. O Python traz o módulo `tokenize`, que separa um código em "palavras" (tokens) e diz o que cada uma é: nome, número, texto, comentário ou operador. A função `colorir`, em `interface_web/realce.py`, dá um tipo a cada token (por exemplo, `def` é palavra-chave, `len` é função embutida) e devolve cada linha em pedaços `[texto, tipo]`. O JavaScript só coloca cada pedaço em uma cor. Um teste junta os pedaços de todos os arquivos do projeto e confere que o resultado é igual ao arquivo original, então a cor nunca altera o código mostrado.
</details>

<details><summary>A árvore de busca da web é montada em JavaScript?</summary>

Não. O Python monta a lista de linhas (rótulo, nível, se está no caminho, se é repetido) e o JavaScript só desenha cada linha com o recuo do nível. A mesma montagem existe em `interface/render.py` para o terminal; as duas partem do mesmo `ResultadoBusca`.
</details>

Explicação detalhada, com perguntas de verificação: `docs/revisao/incremento-8b.md` e `incremento-8c.md`. A especificação está em `docs/interface-web.md`.
