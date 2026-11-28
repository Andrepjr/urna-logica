# Pendências e observações

Divergências entre a arquitetura e o código, e pontos que precisam de uma decisão ou de uma ação do aluno ou da professora.

## Divergências que travam a execução

Nenhuma. Os valores esperados da arquitetura foram todos reproduzidos pelo código, sem ajuste de teste:

- Fase 2 (seção 6): 48 estados alcançáveis, 11 becos sem saída, solução em 7 ações.
- Fase 3 (seção 7): os sete cenários da tabela, incluindo 25, 18 e 17 estados expandidos.
- AVL (seção 8): as quatro sequências de rotação terminam com a raiz 20.

## Observações que não travam

### O1. "42 estados alcançáveis" na seção 9 da arquitetura

A seção 9 diz que, no mapa de 9 vértices com energia 6, há "252 estados possíveis, dos quais 42 foram alcançáveis na simulação prévia".

Com as regras da seção 7, o número de estados **alcançáveis** é **66**. O valor **42** corresponde a outra contagem: os estados **distintos gerados pela BFS até ela encontrar o objetivo** (os 25 expandidos mais os que ainda estavam na fila).

Não é uma divergência de regra: os valores dos cenários de teste da seção 7 saem iguais. É só a frase da seção 9 que descreve o 42 com o nome errado. Não alterei `docs/arquitetura.md`.

- **Para o relatório:** usar "66 alcançáveis de 252 possíveis" ou "42 distintos gerados pela BFS até parar", conforme o que se quer mostrar.
- **Estado:** confirmado pelo código no Incremento 6. O teste `test_espaco_de_estados_com_energia_6`, em `tests/test_regras.py`, mede as duas contagens: 42 estados distintos gerados pela BFS até achar o objetivo e 66 expandidos quando a BFS roda até esgotar.

## O que depende do aluno

### P1. Validar o código e preencher o registro de IA

Em `docs/log_iag.md`, as colunas "Alterações feitas por mim" e "Como foi validado" estão em branco em todas as linhas. Os arquivos `docs/revisao/incremento-N.md` têm a explicação de cada módulo e as perguntas de verificação, sem respostas.

### P2. Escrever o relatório técnico

Não foi escrito. `docs/revisao/dados-para-relatorio.md` tem as tabelas de métricas, as evidências da AVL, as árvores de busca e as contagens. Os CSVs estão em `metricas/resultados/`.

### P3. Teste com uma pessoa de fora

A seção 11 da arquitetura e a etapa 12 do enunciado pedem que alguém que não programou o jogo tente jogar sem explicação. Isso não foi feito. As partidas de verificação foram todas com entrada simulada.

### P4. Rodar o jogo em um terminal de verdade

O jogo foi executado só com as teclas vindas de um arquivo. Vale conferir uma vez, no PowerShell, a aparência das telas e a acentuação.

### P5. Revisar as decisões tomadas sem consulta

`docs/revisao/decisoes.md` lista 40 decisões. As que mais se afastam do texto da arquitetura, e por isso merecem ser vistas primeiro:

| Decisão | Assunto |
| --- | --- |
| D9 | módulo `dados/carregador.py`, que não está na lista de módulos |
| D10 | `preparar_lote` reembaralha até os critérios 1 a 3 falharem de verdade |
| D12 | `pode_reter` recebe a capacidade como terceiro parâmetro |
| D17 | contrato da busca: `estado.chave()` com a posição no primeiro campo; `sucessores` devolve pares (estado, custo) |
| D18 | campo extra `barrados` em `ResultadoBusca` |
| D22 | `Acao` do mapa só com destino; `aplicar` recusa por exceção |
| D34 | formato da Fase 5 (etapas em qualquer ordem, relatório a qualquer momento) |
| D38 | `print` dentro de `main()` do benchmark |

### P6. Conferir a versão web ao lado do protótipo

Abri as cinco fases no Chrome e não houve erro, mas a comparação visual lado a lado com `docs/prototipo/index.html` é sua. Pontos que eu sei que diferem estão em `incremento-8c.md` ("Diferenças em relação ao protótipo") e nas decisões D41 a D46. A largura de celular e a navegação por teclado seguem o CSS e o comportamento do protótipo, mas só testei em tela de computador.

## O que depende da professora

São as perguntas que a própria arquitetura deixa em aberto na seção 11; o código segue a escolha provisória indicada lá.

- Pode usar `list` como vetor da Fase 1 e `dict` na lista de adjacência? O código usa os dois (ver D39).
- A pista de sequência pode sair da Unidade Oeste? O mapa a coloca no Arquivo Norte (B), como propõe a seção 7.
- "Arquivo Oeste", na seção 7.5 do enunciado, é a "Unidade Oeste" da tabela? O código trata como a mesma coisa (vértice E).
- Prazo de entrega, data da demonstração e se o trabalho é individual ou em grupo.

## Limitações conhecidas do código

- **Quick Sort com muitas chaves repetidas:** a partição de Lomuto degenera para O(n²), ou seja, fica lento em vetores grandes ordenados por uma chave com poucos valores distintos. Não quebra mais: a recursão passou a descer só pelo lado menor (ver D47). Não ocorre no jogo nem no benchmark.
- **Pares da Fase 4:** as trilhas valem para o mapa de `dados/mapa_veridia.json`; mudar o mapa pode invalidá-las (ver D32).
- **Busca sem controle de visitados:** só termina porque a energia sempre diminui; em um grafo comum com ciclo, `SemControle` faria a busca rodar para sempre (ver D30).
- **Mapas:** só não dirigidos, com no máximo 26 locais no gerador (letras de A a Z).
