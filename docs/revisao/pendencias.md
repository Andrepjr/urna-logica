# Pendências e observações

Divergências entre a arquitetura e o código, e pontos que precisam de uma decisão do aluno ou da professora.

## Divergências que travam a execução

Nenhuma até agora.

## Observações que não travam

### O1. "42 estados alcançáveis" na seção 9 da arquitetura

A seção 9 diz que, no mapa de 9 vértices com energia 6, há "252 estados possíveis, dos quais 42 foram alcançáveis na simulação prévia".

Com as regras da seção 7, o número de estados **alcançáveis** é **66**. O valor **42** corresponde a outra contagem: os estados **distintos gerados pela BFS até ela encontrar o objetivo** (os 25 expandidos mais os que ainda estavam na fila).

Não é uma divergência de regra: os valores dos cenários de teste da seção 7 (25, 18 e 17 expandidos, e os caminhos) saem iguais. É só a frase da seção 9 que descreve o 42 com o nome errado. Não alterei `docs/arquitetura.md`.

- **Para o relatório:** usar "66 alcançáveis de 252 possíveis" ou "42 distintos gerados pela BFS até parar", conforme o que se quer mostrar.
- **Estado:** medido em rascunho antes do Incremento 2; passa a ser conferido por teste no Incremento 6, quando o solver existir.
