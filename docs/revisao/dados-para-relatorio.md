# Dados para o relatório técnico

Este arquivo reúne **só dados e evidências**: tabelas de métricas, árvores e contagens tiradas do código. O texto do relatório, as interpretações e as conclusões são do aluno.

Tudo aqui foi gerado por `python -m metricas.benchmark` (seed 2042) e por chamadas diretas ao código do jogo; os CSVs originais estão em `metricas/resultados/`. Os tempos valem só para a máquina descrita abaixo e mudam a cada execução; comparações, movimentações e contagens de estados são determinísticas e se repetem com a mesma seed.

## 1. Ambiente da medição

| Item | Valor |
| --- | --- |
| processador | AMD64 Family 25 Model 80 Stepping 0, AuthenticAMD |
| nucleos logicos | 12 |
| memoria | 16.0 GB |
| sistema | Windows-11-10.0.26300-SP0 |
| python | 3.13.14 |
| data | 2026-11-28 |
| seed | 2042 |
| repeticoes por medida de tempo | 5 (registrada a mediana) |
| relogio | time.perf_counter() |

## 2. Ordenação

Registros gerados com a seed 2042 e ordenados pela chave da auditoria `(zona, seção, horário, id)`, que não tem empates. Três entradas: aleatória (embaralhada com Fisher-Yates), já ordenada e em ordem inversa. Movimentação = uma escrita de elemento em uma posição de vetor (uma troca conta 2).

### 2.1 Comparações

| Entrada | n | Bubble Sort | Merge Sort | Quick Sort |
| --- | --- | --- | --- | --- |
| aleatória | 100 | 4.929 | 530 | 671 |
| aleatória | 1.000 | 499.485 | 8.722 | 10.386 |
| aleatória | 5.000 | 12.492.550 | 55.282 | 67.184 |
| ordenada | 100 | 99 | 316 | 606 |
| ordenada | 1.000 | 999 | 4.932 | 9.009 |
| ordenada | 5.000 | 4.999 | 29.804 | 57.726 |
| inversa | 100 | 4.950 | 356 | 825 |
| inversa | 1.000 | 499.500 | 5.044 | 15.773 |
| inversa | 5.000 | 12.497.500 | 32.004 | 107.325 |

### 2.2 Movimentações

| Entrada | n | Bubble Sort | Merge Sort | Quick Sort |
| --- | --- | --- | --- | --- |
| aleatória | 100 | 5.124 | 1.344 | 532 |
| aleatória | 1.000 | 494.144 | 19.952 | 9.828 |
| aleatória | 5.000 | 12.389.444 | 123.616 | 59.856 |
| ordenada | 100 | 0 | 1.344 | 252 |
| ordenada | 1.000 | 0 | 19.952 | 2.044 |
| ordenada | 5.000 | 0 | 123.616 | 11.808 |
| inversa | 100 | 9.900 | 1.344 | 936 |
| inversa | 1.000 | 999.000 | 19.952 | 18.168 |
| inversa | 5.000 | 24.995.000 | 123.616 | 125.784 |

### 2.3 Tempo (ms, mediana de 5 execuções)

| Entrada | n | Bubble Sort | Merge Sort | Quick Sort |
| --- | --- | --- | --- | --- |
| aleatória | 100 | 1,420 | 0,260 | 0,194 |
| aleatória | 1.000 | 153,656 | 5,830 | 4,010 |
| aleatória | 5.000 | 4316,782 | 28,470 | 23,358 |
| ordenada | 100 | 0,022 | 0,196 | 0,166 |
| ordenada | 1.000 | 0,281 | 3,558 | 2,490 |
| ordenada | 5.000 | 1,321 | 21,565 | 16,426 |
| inversa | 100 | 1,648 | 0,208 | 0,247 |
| inversa | 1.000 | 180,071 | 3,545 | 5,733 |
| inversa | 5.000 | 5202,566 | 22,181 | 36,971 |

### 2.4 Valores de referência para conferir

| Caso | Fórmula | n = 100 | n = 1.000 | n = 5.000 |
| --- | --- | --- | --- | --- |
| Bubble, entrada ordenada: comparações | n − 1 | 99 | 999 | 4.999 |
| Bubble, entrada inversa: comparações | n(n − 1)/2 | 4.950 | 499.500 | 12.497.500 |
| Bubble, entrada inversa: movimentações | n(n − 1) | 9.900 | 999.000 | 24.995.000 |
| n · log₂ n (ordem de grandeza de Merge e Quick) | | 664 | 9.966 | 61.439 |

## 3. Busca: BFS x DFS em dois cenários

- **Cenário pequeno:** o mapa de Verídia (`dados/mapa_veridia.json`), 9 locais, 12 conexões, 2 pistas, energia 6.
- **Cenário grande:** mapa gerado por `preparar_cenario_grande(2042)`, 16 locais, 20 conexões, 3 pistas, energia 12. O gerador só devolve o mapa depois que a BFS confirma que existe caminho.

"Controle" indica se a busca usou a AVL de estados visitados ou rodou sem controle nenhum (`SemControle`). "Fronteira" é o maior tamanho da fila (BFS) ou da pilha (DFS iterativa); na DFS recursiva é a maior profundidade de recursão.

| Cenário | Busca | Controle | Estados expandidos | Repetidos barrados | Fronteira | Movimentos | Custo | Tempo ms (mediana) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pequeno | BFS | AVL | 25 | 9 | 35 | 4 | 4 | 0,296 |
| pequeno | BFS | nenhum | 34 | 0 | 61 | 4 | 4 | 0,302 |
| pequeno | DFS recursiva | AVL | 18 | 4 | 7 | 6 | 6 | 0,145 |
| pequeno | DFS recursiva | nenhum | 22 | 0 | 7 | 6 | 6 | 0,109 |
| pequeno | DFS iterativa | AVL | 18 | 4 | 11 | 6 | 6 | 0,157 |
| pequeno | DFS iterativa | nenhum | 22 | 0 | 11 | 6 | 6 | 0,121 |
| grande | BFS | AVL | 224 | 220 | 146 | 8 | 8 | 3,021 |
| grande | BFS | nenhum | 7.913 | 0 | 15.577 | 8 | 8 | 82,589 |
| grande | DFS recursiva | AVL | 198 | 177 | 13 | 12 | 12 | 2,419 |
| grande | DFS recursiva | nenhum | 5.086 | 0 | 13 | 12 | 12 | 24,111 |
| grande | DFS iterativa | AVL | 198 | 177 | 31 | 12 | 12 | 2,379 |
| grande | DFS iterativa | nenhum | 5.086 | 0 | 31 | 12 | 12 | 26,760 |

### 3.1 Caminhos encontrados

| Cenário | Busca | Caminho | Custo |
| --- | --- | --- | --- |
| pequeno | BFS | A-B-D-E-F | 4 |
| pequeno | DFS recursiva | A-B-A-B-D-E-F | 6 |
| pequeno | DFS iterativa | A-B-A-B-D-E-F | 6 |
| grande | BFS | A-C-F-C-J-G-H-O-P | 8 |
| grande | DFS recursiva | A-B-A-B-A-C-F-C-J-G-H-O-P | 12 |
| grande | DFS iterativa | A-B-A-B-A-C-F-C-J-G-H-O-P | 12 |

### 3.2 Cenários de teste da seção 7 da arquitetura (mapa de Verídia)

| Cenário | Resultado obtido pelo código |
| --- | --- |
| Energia 6, BFS | A-B-D-E-F, custo 4, 25 estados expandidos |
| Energia 6, DFS recursiva e iterativa | A-B-A-B-D-E-F, custo 6, 18 estados expandidos |
| Energia 4, BFS e DFS | A-B-D-E-F, custo 4 |
| Energia 3 | sem solução; 17 estados expandidos até esgotar (nas três buscas) |
| Forçar A, C, E sem a pista SEQ | `aplicar` recusa: "bloqueado: a passagem para E exige a pista SEQ"; o estado não muda |
| Mapa variante sem a pista SEQ em B | A-B-D-H-I-F, custo 5 |
| Caminhos devolvidos pelo solver | todos reexecutados por `aplicar` sem recusa |

### 3.3 Mapa do cenário grande (seed 2042)

Início A, destino P, energia 12.

```
A: B, C, G, J
B: A, E, K, N (porta P3)
C: A, D, F, J
D: C, E, L
E: B, D
F: C — guarda a pista P2
G: A, H (porta P2), I, J
H: G (porta P2), M, O
I: G
J: A, C, G — guarda a pista P1
K: B
L: D, N (porta P2)
M: H, N (porta P3)
N: B (porta P3), L (porta P2), M (porta P3) — guarda a pista P3
O: H, P (porta P1)
P: O (porta P1)
```

## 4. Tamanho do espaço de estados

Limite superior = vértices × 2^pistas × (energia + 1). "Alcançáveis" é quantos estados a BFS expande quando roda até esgotar, sem objetivo.

| Cenário | Vértices | Pistas | Energia | Limite superior | Alcançáveis | Distintos gerados pela BFS até o objetivo | Expandidos pela BFS até o objetivo |
| --- | --- | --- | --- | --- | --- | --- | --- |
| pequeno (Verídia) | 9 | 2 | 6 | 9 × 4 × 7 = 252 | 66 | 42 | 25 |
| grande (seed 2042) | 16 | 3 | 12 | 16 × 8 × 13 = 1.664 | 518 | 288 | 224 |

Observação sobre a seção 9 da arquitetura: o "42 alcançáveis" de lá corresponde, no código, à coluna "distintos gerados pela BFS até o objetivo"; o total alcançável no mapa de Verídia é 66 (ver `pendencias.md`).

## 5. AVL: altura final e rotações

Limite teórico de altura = 1,44 · log₂(n + 2). LL e RR são rotações simples (casos esquerda-esquerda e direita-direita); LR e RL são rotações duplas.

| Origem das chaves | n | Altura | Limite teórico | LL | RR | LR | RL |
| --- | --- | --- | --- | --- | --- | --- | --- |
| visitados da BFS, cenário pequeno | 25 | 6 | 6,85 | 1 | 3 | 2 | 3 |
| visitados da DFS recursiva, cenário pequeno | 18 | 5 | 6,22 | 4 | 3 | 0 | 3 |
| visitados da DFS iterativa, cenário pequeno | 18 | 5 | 6,22 | 4 | 3 | 0 | 3 |
| visitados da BFS, cenário grande | 224 | 9 | 11,26 | 67 | 15 | 14 | 19 |
| visitados da DFS recursiva, cenário grande | 198 | 9 | 11,01 | 21 | 36 | 17 | 24 |
| visitados da DFS iterativa, cenário grande | 198 | 9 | 11,01 | 21 | 36 | 17 | 24 |
| 100 inteiros em ordem crescente | 100 | 7 | 9,61 | 0 | 93 | 0 | 0 |
| 100 inteiros em ordem decrescente | 100 | 7 | 9,61 | 93 | 0 | 0 | 0 |
| 100 inteiros em ordem aleatória | 100 | 8 | 9,61 | 11 | 14 | 4 | 6 |
| 1000 inteiros em ordem crescente | 1.000 | 10 | 14,35 | 0 | 990 | 0 | 0 |
| 1000 inteiros em ordem decrescente | 1.000 | 10 | 14,35 | 990 | 0 | 0 | 0 |
| 1000 inteiros em ordem aleatória | 1.000 | 12 | 14,35 | 129 | 119 | 107 | 95 |
| 5000 inteiros em ordem crescente | 5.000 | 13 | 17,70 | 0 | 4.987 | 0 | 0 |
| 5000 inteiros em ordem decrescente | 5.000 | 13 | 17,70 | 4.987 | 0 | 0 | 0 |
| 5000 inteiros em ordem aleatória | 5.000 | 15 | 17,70 | 589 | 599 | 594 | 602 |

Para comparação: uma árvore binária de busca sem balanceamento que recebesse 5.000 chaves em ordem crescente teria altura 5.000.

## 6. Evidências da AVL: rotações e buscas

Conteúdo de `metricas/resultados/avl_evidencias.txt`, gerado por `ArvoreAVL.desenhar()`. Cada linha mostra a chave, a altura da subárvore e o fator de balanceamento; `E:` é o filho esquerdo e `D:` o direito.

```
EVIDÊNCIAS DA AVL
FB = altura da esquerda - altura da direita; folha tem altura 1.

Caso direita-direita (RR): rotação simples à esquerda
Inserções: 10, 20, 30
Antes de inserir 30:
10  [altura 2, FB -1]
    D: 20  [altura 1, FB +0]
Depois de inserir 30 (a árvore já rebalanceada):
20  [altura 2, FB +0]
    E: 10  [altura 1, FB +0]
    D: 30  [altura 1, FB +0]
Contadores de rotação: {'LL': 0, 'RR': 1, 'LR': 0, 'RL': 0}

Caso esquerda-esquerda (LL): rotação simples à direita
Inserções: 30, 20, 10
Antes de inserir 10:
30  [altura 2, FB +1]
    E: 20  [altura 1, FB +0]
Depois de inserir 10 (a árvore já rebalanceada):
20  [altura 2, FB +0]
    E: 10  [altura 1, FB +0]
    D: 30  [altura 1, FB +0]
Contadores de rotação: {'LL': 1, 'RR': 0, 'LR': 0, 'RL': 0}

Caso esquerda-direita (LR): rotação dupla
Inserções: 30, 10, 20
Antes de inserir 20:
30  [altura 2, FB +1]
    E: 10  [altura 1, FB +0]
Depois de inserir 20 (a árvore já rebalanceada):
20  [altura 2, FB +0]
    E: 10  [altura 1, FB +0]
    D: 30  [altura 1, FB +0]
Contadores de rotação: {'LL': 0, 'RR': 0, 'LR': 1, 'RL': 0}

Caso direita-esquerda (RL): rotação dupla
Inserções: 10, 30, 20
Antes de inserir 20:
10  [altura 2, FB -1]
    D: 30  [altura 1, FB +0]
Depois de inserir 20 (a árvore já rebalanceada):
20  [altura 2, FB +0]
    E: 10  [altura 1, FB +0]
    D: 30  [altura 1, FB +0]
Contadores de rotação: {'LL': 0, 'RR': 0, 'LR': 0, 'RL': 1}

Buscas em uma árvore com as chaves 50, 30, 70, 20, 40, 60, 80, 10:
50  [altura 4, FB +1]
    E: 30  [altura 3, FB +1]
        E: 20  [altura 2, FB +1]
            E: 10  [altura 1, FB +0]
        D: 40  [altura 1, FB +0]
    D: 70  [altura 2, FB +0]
        E: 60  [altura 1, FB +0]
        D: 80  [altura 1, FB +0]
buscar(40) -> True   (chave existente)
buscar(45) -> False   (chave inexistente)
inserir(40) -> False   (duplicata recusada)

AVL de estados visitados depois da BFS no mapa de Verídia (energia 6):
25 chaves, altura 6, rotações {'LL': 1, 'RR': 3, 'LR': 2, 'RL': 3}
9 estados repetidos foram barrados pela árvore.
('B', ('SEQ',), ('C-E', 'D-E'), 5)  [altura 6, FB -1]
    E: ('A', ('SEQ',), ('C-E', 'D-E'), 4)  [altura 4, FB +1]
        E: ('A', (), (), 6)  [altura 3, FB -1]
            E: ('A', (), (), 4)  [altura 1, FB +0]
            D: ('A', ('SEQ',), ('C-E', 'D-E'), 2)  [altura 2, FB +1]
                E: ('A', ('AUT', 'SEQ'), ('C-E', 'D-E', 'E-F', 'F-I'), 2)  [altura 1, FB +0]
        D: ('B', ('AUT', 'SEQ'), ('C-E', 'D-E', 'E-F', 'F-I'), 3)  [altura 2, FB -1]
            D: ('B', ('SEQ',), ('C-E', 'D-E'), 3)  [altura 1, FB +0]
    D: ('D', ('AUT', 'SEQ'), ('C-E', 'D-E', 'E-F', 'F-I'), 4)  [altura 5, FB -1]
        E: ('C', ('SEQ',), ('C-E', 'D-E'), 3)  [altura 3, FB +0]
            E: ('C', (), (), 5)  [altura 2, FB +0]
                E: ('C', (), (), 3)  [altura 1, FB +0]
                D: ('C', ('AUT', 'SEQ'), ('C-E', 'D-E', 'E-F', 'F-I'), 2)  [altura 1, FB +0]
            D: ('D', ('AUT', 'SEQ'), ('C-E', 'D-E', 'E-F', 'F-I'), 2)  [altura 2, FB +0]
                E: ('D', ('AUT',), ('E-F', 'F-I'), 3)  [altura 1, FB +0]
                D: ('D', ('AUT', 'SEQ'), ('C-E', 'D-E', 'E-F', 'F-I'), 3)  [altura 1, FB +0]
        D: ('G', ('AUT', 'SEQ'), ('C-E', 'D-E', 'E-F', 'F-I'), 3)  [altura 4, FB +1]
            E: ('E', ('SEQ',), ('C-E', 'D-E'), 2)  [altura 3, FB -1]
                E: ('E', ('AUT', 'SEQ'), ('C-E', 'D-E', 'E-F', 'F-I'), 3)  [altura 1, FB +0]
                D: ('G', (), (), 4)  [altura 2, FB +0]
                    E: ('F', ('AUT', 'SEQ'), ('C-E', 'D-E', 'E-F', 'F-I'), 2)  [altura 1, FB +0]
                    D: ('G', ('AUT', 'SEQ'), ('C-E', 'D-E', 'E-F', 'F-I'), 2)  [altura 1, FB +0]
            D: ('G', ('SEQ',), ('C-E', 'D-E'), 4)  [altura 2, FB +0]
                E: ('G', ('SEQ',), ('C-E', 'D-E'), 2)  [altura 1, FB +0]
                D: ('H', ('AUT', 'SEQ'), ('C-E', 'D-E', 'E-F', 'F-I'), 3)  [altura 1, FB +0]
```

## 7. Árvore de busca (mapa de Verídia, energia 6)

Um estado por linha, no formato `posição/energia+pistas`, recuado conforme a profundidade. `*` marca o caminho encontrado; `(repetido)` marca um estado que a AVL barrou naquele ponto.

### 7.1 BFS: 25 estados expandidos, 9 repetidos barrados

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
      B/3+AUT+SEQ
        A/2+AUT+SEQ
        G/2+AUT+SEQ
        D/2+AUT+SEQ (repetido)
      E/3+AUT+SEQ *
        C/2+AUT+SEQ
        F/2+AUT+SEQ *
        D/2+AUT+SEQ (repetido)
      G/3+AUT+SEQ
      H/3+AUT+SEQ
    G/4+SEQ
      D/3+AUT+SEQ
      B/3+SEQ (repetido)
      C/3+SEQ (repetido)
  C/5
    A/4
      C/3
      B/3+SEQ (repetido)
    G/4
      D/3+AUT
      B/3+SEQ (repetido)
      C/3 (repetido)
```

Ordem de visita:

```
  A/6 B/5+SEQ C/5 A/4+SEQ D/4+AUT+SEQ G/4+SEQ A/4 G/4 B/3+SEQ C/3+SEQ
  B/3+AUT+SEQ E/3+AUT+SEQ G/3+AUT+SEQ H/3+AUT+SEQ D/3+AUT+SEQ C/3 D/3+AUT
  A/2+SEQ D/2+AUT+SEQ G/2+SEQ E/2+SEQ A/2+AUT+SEQ G/2+AUT+SEQ C/2+AUT+SEQ
  F/2+AUT+SEQ
```

### 7.2 DFS recursiva: 18 estados expandidos, 4 repetidos barrados

```
A/6 *
  B/5+SEQ *
    A/4+SEQ *
      B/3+SEQ *
        A/2+SEQ
          B/1+SEQ
            A/0+SEQ
            D/0+AUT+SEQ
            G/0+SEQ
          C/1+SEQ
            E/0+SEQ
            A/0+SEQ (repetido)
            G/0+SEQ (repetido)
        D/2+AUT+SEQ *
          B/1+AUT+SEQ
            A/0+AUT+SEQ
            G/0+AUT+SEQ
            D/0+AUT+SEQ (repetido)
          E/1+AUT+SEQ *
            C/0+AUT+SEQ
            F/0+AUT+SEQ *
            D/0+AUT+SEQ (repetido)
```

Ordem de visita:

```
  A/6 B/5+SEQ A/4+SEQ B/3+SEQ A/2+SEQ B/1+SEQ A/0+SEQ D/0+AUT+SEQ G/0+SEQ
  C/1+SEQ E/0+SEQ D/2+AUT+SEQ B/1+AUT+SEQ A/0+AUT+SEQ G/0+AUT+SEQ
  E/1+AUT+SEQ C/0+AUT+SEQ F/0+AUT+SEQ
```

## 8. Fase 2: espaço de jogadas da triagem

Medido por `TestEspacoDeEstados` em `tests/test_triagem.py`, explorando todas as sequências de ações com o próprio `Triagem.executar`.

| Medida | Valor |
| --- | --- |
| Estados alcançáveis (configurações distintas de fila, pilha, custódia e descarte) | 48 |
| Becos sem saída (sem vitória e sem nenhuma ação aceita) | 11 |
| Configurações de vitória | 1 |
| Menor número de ações até a vitória | 7 |
| Ordem final da custódia | E2, E4, E1, E6 |

## 9. Testes automatizados

`python -m unittest discover -s tests` roda **543 testes**, todos passando em 28/11/2026.

| Arquivo | Testes |
| --- | --- |
| `tests/test_api.py` | 54 |
| `tests/test_avl.py` | 21 |
| `tests/test_benchmark.py` | 14 |
| `tests/test_busca.py` | 20 |
| `tests/test_estado.py` | 8 |
| `tests/test_fase1.py` | 13 |
| `tests/test_fase4.py` | 14 |
| `tests/test_fase5.py` | 31 |
| `tests/test_fila.py` | 10 |
| `tests/test_gerador.py` | 8 |
| `tests/test_grafo.py` | 16 |
| `tests/test_gravador.py` | 35 |
| `tests/test_integracao.py` | 8 |
| `tests/test_lista.py` | 26 |
| `tests/test_main.py` | 7 |
| `tests/test_menu.py` | 10 |
| `tests/test_montar_site.py` | 8 |
| `tests/test_narracao.py` | 13 |
| `tests/test_ordenacao.py` | 27 |
| `tests/test_paridade.py` | 11 |
| `tests/test_pilha.py` | 10 |
| `tests/test_ponte.py` | 13 |
| `tests/test_progresso.py` | 7 |
| `tests/test_realce.py` | 15 |
| `tests/test_registro.py` | 18 |
| `tests/test_regras.py` | 58 |
| `tests/test_render.py` | 28 |
| `tests/test_triagem.py` | 40 |

## 10. Como reproduzir

```powershell
python -m metricas.benchmark          # regrava os CSVs com a seed 2042 (cerca de 1 minuto)
python -m metricas.benchmark 7        # mesma medição com outra seed
python -m unittest discover -s tests -v
```

As contagens de comparações, movimentações, estados e rotações saem idênticas a cada execução com a mesma seed. Os tempos variam com a máquina e com a carga do momento.
