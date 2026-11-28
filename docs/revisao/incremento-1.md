# Incremento 1 — Estruturas lineares

Validado pelo aluno em 28/11/2026. Este arquivo guarda o que foi entregue na conversa, para ficar junto dos demais.

## Saída do unittest

`python -m unittest discover -s tests -v` (46 testes, todos `ok`):

```
test_fila.TestFila            ... 10 testes ok
test_lista.TestListaDupla     ... 26 testes ok
test_pilha.TestPilha          ... 10 testes ok
----------------------------------------------------------------------
Ran 46 tests in 0.003s

OK
```

## estruturas/erros.py

Define `EstruturaVaziaError`, levantado por qualquer leitura ou remoção em estrutura vazia. A camada de jogo captura e transforma em mensagem.

## estruturas/pilha.py — `Pilha`

Guarda só `_topo` (referência para o nó de cima) e `_tamanho`. Cada `_No` tem `valor` e `proximo`, que aponta para o nó logo abaixo.

| Operação | Complexidade | Por quê, no código |
| --- | --- | --- |
| `push` | O(1) | cria um nó apontando para o topo antigo e troca `_topo` |
| `pop` | O(1) | lê `_topo.valor` e faz `_topo = _topo.proximo` |
| `topo` | O(1) | só lê `_topo.valor` |
| `esta_vazia` | O(1) | compara `_topo` com `None` |
| `__len__` | O(1) | devolve o contador `_tamanho` |
| `__iter__` | O(n) | caminha do topo à base com `yield`, sem alterar nada |

Perguntas de verificação:

1. Por que `push` e `pop` são O(1) mesmo com a pilha tendo milhares de itens?
2. Em `pop`, por que o valor é guardado em uma variável antes de fazer `_topo = _topo.proximo`?
3. Por que `__len__` é O(1) aqui, e o que custaria se não existisse o atributo `_tamanho`?

## estruturas/fila.py — `Fila`

Guarda `_frente` (de onde sai), `_fim` (onde entra) e `_tamanho`. Cada nó aponta para quem vem atrás dele.

| Operação | Complexidade | Por quê, no código |
| --- | --- | --- |
| `enqueue` | O(1) | liga o novo nó em `_fim.proximo` e avança `_fim` |
| `dequeue` | O(1) | lê `_frente.valor` e faz `_frente = _frente.proximo` |
| `frente` | O(1) | só lê `_frente.valor` |
| `esta_vazia` | O(1) | compara `_frente` com `None` |
| `__len__` | O(1) | devolve o contador |
| `__iter__` | O(n) | caminha da frente ao fim |

Casos de borda: `enqueue` em fila vazia faz o novo nó virar `_frente` e `_fim` ao mesmo tempo; `dequeue` do último item zera `_fim`.

Perguntas de verificação:

1. Por que a fila precisa de duas referências (`_frente` e `_fim`) enquanto a pilha só precisa de uma? Qual seria o custo de `enqueue` sem `_fim`?
2. Em `dequeue`, o que aconteceria no próximo `enqueue` se a linha `self._fim = None` fosse removida?
3. Por que a remoção é feita na frente e a inserção no fim, e não o contrário, em uma lista simplesmente encadeada?

## estruturas/lista_ligada.py — `ListaDupla`

Guarda `_inicio`, `_fim` e `_tamanho`. Cada nó tem `anterior` e `proximo`.

| Operação | Complexidade | Por quê, no código |
| --- | --- | --- |
| `inserir_inicio`, `inserir_fim` | O(1) | acesso direto às pontas |
| `inserir_em` | O(n) | caminha até a posição; as posições 0 e `len` delegam para as pontas |
| `remover_inicio`, `remover_fim` | O(1) | o último nó conhece o `anterior`, então não é preciso percorrer |
| `remover(item)` | O(n) | a procura é O(n); o desligamento em si é O(1) |
| `buscar` | O(n) | percorre contando a posição |
| `inicio`, `fim`, `esta_vazia`, `__len__` | O(1) | leitura direta |
| `__iter__`, `reverso` | O(n) | seguem `proximo` e `anterior`, respectivamente |

As três remoções usam o auxiliar privado `_desligar(no)`, que religa os vizinhos e atualiza `_inicio` ou `_fim` quando o nó estava numa ponta. `inserir_em` valida a posição antes de mexer em qualquer coisa.

Perguntas de verificação:

1. Por que `remover_fim` é O(1) nesta lista e seria O(n) em uma lista simplesmente ligada, mesmo com referência para o fim?
2. Em `_desligar`, o que significam `no.anterior is None` e `no.proximo is None`, e o que acontece quando as duas condições valem ao mesmo tempo?
3. `remover(item)` é O(n), mas `_desligar` é O(1). De onde vem o O(n), e em que situação você conseguiria remover do meio em O(1)?
