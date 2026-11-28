# Decisões tomadas durante a execução dos incrementos

Cada item diz o que foi decidido, por quê e como trocar. As duas primeiras foram definidas pelo aluno; as demais foram tomadas pelo Claude Code onde a especificação não detalhava, e estão aqui para revisão.

## Definidas pelo aluno

### D1. Pivô do Quick Sort: mediana de três

- **O que:** `_particionar` em `algoritmos/ordenacao.py` escolhe o pivô com `_mediana_de_tres` (primeiro, meio e último do trecho).
- **Por quê:** pivô fixo no último elemento dá O(n²) em vetor já ordenado ou invertido e pode estourar o limite de recursão do Python. Com a mediana de três, essas duas entradas dividem o trecho ao meio.
- **Como trocar:** alterar só `_particionar`; o resto do Quick Sort não depende de como o pivô é escolhido.

### D2. Desfazer da triagem: reexecução do histórico

- Registrada no Incremento 3, quando o desfazer é implementado.

## Tomadas na execução (revisar)

### D3. Partição de Lomuto e recursão nos dois lados no Quick Sort

- **O que:** partição de Lomuto, com `_quick_sort` chamando a si mesmo para os dois lados do pivô.
- **Por quê:** é a versão mais fácil de explicar passo a passo.
- **Limitação:** com muitas chaves iguais (por exemplo, milhares de registros ordenados só por zona), todos os empatados caem do mesmo lado; o custo vai para O(n²) e a recursão pode passar do limite do Python. Não ocorre no jogo (12 registros) nem no benchmark (chave da auditoria, que não tem empates).
- **Alternativas:** partição em três vias (menores, iguais, maiores), ou recursão só no lado menor com laço no maior, que limita a profundidade a log₂ n.

### D4. Como as movimentações são contadas

- **O que:** movimentação = uma escrita de elemento em uma posição de vetor. Uma troca conta 2; no Merge Sort, cada cópia para o auxiliar e cada cópia de volta conta 1.
- **Por quê:** a especificação pede o contador mas não define a unidade. Alguns livros contam 3 por troca (com a variável temporária).
- **Como trocar:** o valor está em `_trocar` e em `_intercalar`.

### D5. Bubble Sort com parada antecipada

- **O que:** o laço termina quando uma passada não faz nenhuma troca, e cada passada para uma posição antes da anterior.
- **Por quê:** é a versão usual e dá o melhor caso O(n), útil na comparação do benchmark com entrada já ordenada.

### D6. `set` na validação de id único

- **O que:** `carregar_lote` usa um `set` de ids já vistos.
- **Por quê:** a regra do projeto proíbe `set`/`dict` como controle de visitados do solver, que é papel da AVL. Aqui o conjunto só detecta id repetido na carga, em O(n).
- **Alternativa:** comparar cada registro com os anteriores, O(n²), sem estrutura auxiliar.

### D7. Dados gerados

- **O que:** zonas de 1 a 5, seções de 1 a 20, horários entre 17:00:00 e 18:59:59, opções `101, 202, 303, 404`, ids `VR-0001` a `VR-9999` sorteados sem reposição.
- **Por quê:** os códigos de opção têm três dígitos para não coincidir com nenhuma numeração real. Os pares forçados nas posições 0–1 e 2–3 atendem à exigência da seção 5 da arquitetura.

### D8. Commits

- **O que:** o Incremento 1, já validado, foi para um commit próprio antes do Incremento 2. Todos os commits estão na branch `master`, sem push.
- **Por quê:** manter um commit por incremento, como pedido.
