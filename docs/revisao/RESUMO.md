# Resumo da execução dos Incrementos 2 a 7

Execução de 28/11/2026, feita sem interrupção depois da validação do Incremento 1.

## Até onde chegou

Os sete incrementos estão completos, cada um em um commit local na branch `master` (nenhum push):

| Incremento | Conteúdo | Testes ao fim |
| --- | --- | --- |
| 1 | `Pilha`, `Fila`, `ListaDupla` | 46 |
| 2 | `Registro`, gerador com seed, Bubble, Merge e Quick Sort com métricas | 88 |
| 3 | Fases 1 e 2 jogáveis, triagem com desfazer, progresso, menu e render | 159 |
| 4 | `Grafo` por lista de adjacência, BFS, DFS recursiva e iterativa | 190 |
| 5 | `Estado`, regras do mapa, mapa de 9 vértices, Fase 3 manual | 241 |
| 6 | `ArvoreAVL`, solver com controle de visitados, Fase 4, entrada Resolver | 304 |
| 7 | Fase 5, cenário grande, comparação BFS × DFS, árvore de busca, benchmark e CSVs | 373 |

Ao fim do Incremento 7, `python -m unittest discover -s tests` rodava 373 testes. Com a interface web e a validação geral, hoje são 522, todos passando.

Nenhuma das três condições de parada foi acionada:

- os valores esperados da arquitetura (Fase 2: 48, 11 e 7; Fase 3: os sete cenários) saíram iguais no código;
- nenhum teste precisou de mais de uma correção;
- nenhuma ambiguidade exigiu decidir regra de jogo. As escolhas de implementação estão em `decisoes.md`.

## O que está pendente

Detalhes em `pendencias.md`. Em resumo:

- **Relatório técnico:** não escrito, como combinado. Os dados estão em `dados-para-relatorio.md`.
- **Registro de IA:** as duas últimas colunas de `docs/log_iag.md` estão em branco para você preencher.
- **Teste com uma pessoa de fora** e uma partida em terminal real: não feitos; só houve partidas com entrada simulada.
- **Revisão das decisões:** 40 itens em `decisoes.md`; os oito que mais se afastam da arquitetura estão listados em `pendencias.md` (P5).
- **Observação O1:** o "42 alcançáveis" da seção 9 da arquitetura é, no código, "42 distintos gerados pela BFS"; alcançáveis são 66.
- **Perguntas para a professora:** as mesmas da seção 11 da arquitetura.

## Como rodar

```powershell
python main.py                              # o jogo
python -m unittest discover -s tests -v     # todos os testes
python -m unittest tests.test_avl -v        # um módulo
python -m metricas.benchmark                # regrava os CSVs (cerca de 1 minuto)
```

Ao abrir, o jogo pede a seed da partida; Enter usa 2042. O menu inicial tem Jogar, Resolver, Instruções, Resultados e Sair. Em Jogar, as cinco fases podem ser escolhidas em qualquer ordem. O Cofre de Verificação abre quando os cinco selos estão reunidos.

## Roteiro de demonstração (contém as soluções)

Teclas para uma partida completa com a seed padrão, uma por linha de entrada. "Enter" é a tecla sozinha.

| Onde | Teclas | O que acontece |
| --- | --- | --- |
| Abertura | Enter | seed 2042 |
| Menu inicial | 1 | Jogar |
| Fase 1 | 1, 1, 4, 2, Enter, 0 | ordena por zona, seção e horário com Merge Sort; Selo 1 |
| Fase 2 | 2, 3, 2, 5, 2, 5, 4, 2, Enter | reter E1, aceitar E2, descartar E3, aceitar E4, descartar E5, recuperar E1, aceitar E6; Selo 2 |
| Fase 3 | 3, 1, 2, 2, 3, Enter | A-B-D-E-F; Selo 3 |
| Fase 4 | 4, 2, Enter, 2, Enter, 1, Enter, Enter | diferentes, diferentes, iguais; Selo 4 |
| Fase 5 | 5, Enter | entra na fase com o lote da seed 2042 |
| Fase 5, lote | 1, 4, 1, Enter | ordena com Bubble Sort |
| Fase 5, triagem | 2, 3, 2, 5, 2, 5, 4, 2, Enter | mesma sequência da Fase 2 |
| Fase 5, mapa | 3, 1, 2, 2, 3, Enter | percurso manual; a BFS confirma o custo mínimo |
| Fase 5, relatório | 5, Enter | trilha consistente; Selo 5; Cofre de Verificação aberto |
| Fase 5, extras | 6, Enter | tabela BFS × DFS nos dois cenários |
| Saída | 0, 0, 0 | volta ao menu inicial e sai |

Para mostrar o feedback de jogada inválida: na Fase 1, escolher o critério 3; na Fase 2, aceitar E1 logo no início (opção 2) e depois tentar aceitar E2; na Fase 3, ir para C (opção 2) e tentar entrar em E (opção 2).

Para mostrar o solver: no menu inicial, 2 (Resolver) e depois 1 (BFS) ou 2 (DFS recursiva). Na Fase 5, a opção 7 desenha a árvore de busca.

## Onde está cada coisa em `docs/revisao/`

| Arquivo | Conteúdo |
| --- | --- |
| `incremento-1.md` a `incremento-7.md` | explicação de cada módulo, complexidade, perguntas de verificação sem resposta e a saída completa do `unittest` |
| `decisoes.md` | o que foi decidido onde a arquitetura não detalhava, o motivo e como trocar |
| `pendencias.md` | observações, o que depende de você ou da professora e limitações conhecidas |
| `dados-para-relatorio.md` | tabelas de métricas, evidências da AVL, árvores de busca e contagens |
| `RESUMO.md` | este arquivo |

## Incremento 8 — interface web (28/11/2026)

Feito em três partes, cada uma com seu commit local:

| Parte | Conteúdo | Testes ao fim |
| --- | --- | --- |
| 8a | servidor local, gravação dos passos com `sys.settrace`, Fase 1 no navegador | 422 |
| 8b | Fases 2 e 3, desfazer, reinício e solver BFS/DFS animado no mapa | 457 |
| 8c | Fases 4 e 5, laboratório da AVL, tela inicial, correção dos pares da Fase 4 | 478 |

Como abrir: `python main.py --web` (detalhes no `README.md`).

O que foi respeitado:

- nada alterado em `estruturas/`, `algoritmos/` e `modelo/`; em `jogo/`, só a correção dos pares da Fase 4;
- só biblioteca padrão, sem endereço externo na página;
- nenhuma regra de jogo, ordenação ou busca em JavaScript.

Nenhuma condição de parada foi acionada. Um teste falhou uma vez durante o 8b por erro no roteiro do próprio teste e foi corrigido na primeira tentativa.

Pendente para você:

- conferir a web lado a lado com o protótipo (P6 em `pendencias.md`);
- revisar as decisões D41 a D46, em especial D41 (a web segue o motor onde ele difere do protótipo);
- preencher as duas últimas colunas das linhas 8a, 8b e 8c em `docs/log_iag.md`;
- estudar o capítulo 12 do guia (`docs/estudo/guia-de-estudo.md`) e as perguntas de `incremento-8b.md` e `incremento-8c.md`.

O roteiro de teclas da seção anterior vale para o terminal. Na web, as respostas são as mesmas, com cliques.
