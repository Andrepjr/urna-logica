# Decisões tomadas durante a execução dos incrementos

Cada item diz o que foi decidido, por quê e como trocar. As duas primeiras foram definidas pelo aluno; as demais foram tomadas pelo Claude Code onde a especificação não detalhava, e estão aqui para revisão.

## Definidas pelo aluno

### D1. Pivô do Quick Sort: mediana de três

- **O que:** `_particionar` em `algoritmos/ordenacao.py` escolhe o pivô com `_mediana_de_tres` (primeiro, meio e último do trecho).
- **Por quê:** pivô fixo no último elemento dá O(n²) em vetor já ordenado ou invertido e pode estourar o limite de recursão do Python. Com a mediana de três, essas duas entradas dividem o trecho ao meio.
- **Como trocar:** alterar só `_particionar`; o resto do Quick Sort não depende de como o pivô é escolhido.

### D2. Desfazer da triagem: reexecução do histórico

- **O que:** `Triagem.desfazer` em `jogo/fase2.py` tira a última ação do histórico, remonta as estruturas no estado inicial e reaplica as ações restantes, da mais antiga para a mais nova.
- **Por quê:** a ação inversa de "aceitar" ou "reter" exigiria devolver um item à **frente** da fila, operação que quebra o contrato FIFO da `Fila`. A reexecução usa só `enqueue`, `dequeue`, `push` e `pop`.
- **Custo:** O(n) por desfazer, com n = tamanho do histórico (no máximo 7 ações na solução).
- **Como trocar:** reescrever só `desfazer`; `executar` e os validadores não mudam.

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

### D9. Módulo `dados/carregador.py`, que não está na lista da arquitetura

- **O que:** a leitura de `dados/triagem.json` (e, no Incremento 5, de `dados/mapa_veridia.json`) fica em `dados/carregador.py`.
- **Por quê:** a arquitetura lista os JSON mas não diz qual módulo os lê. `dados/gerador.py` é para dados gerados por seed; colocar leitura de arquivo em `modelo/` ou em `jogo/` misturaria papéis.
- **Como trocar:** mover as funções para o módulo preferido; só os `import` mudam.

### D10. `preparar_lote` reembaralha até os critérios incompletos falharem

- **O que:** em `jogo/fase1.py`, depois de embaralhar, o lote é testado com os 3 critérios incompletos × 3 algoritmos. Se algum deixaria o lote em ordem, embaralha de novo com o mesmo `random.Random`.
- **Por quê:** a seção 5 da arquitetura pede que "os critérios 1 a 3 realmente falhem". Só garantir os pares de empate não basta: com um algoritmo estável, "zona e seção" passaria por sorte sempre que os empatados já chegassem em ordem de horário (metade das vezes com um par só).
- **Efeito:** o selo continua dependendo apenas de R1.1 e R1.2; nenhum teste do tipo "escolheu a opção 4" existe no código. A reprodutibilidade por seed é mantida.
- **Alternativa:** aceitar a sorte e deixar o selo sair às vezes com o critério 3.

### D11. Fases liberadas desde o início

- **O que:** o menu Jogar deixa escolher qualquer fase disponível, sem exigir o selo da anterior.
- **Por quê:** a arquitetura não fala em bloqueio, e a professora precisa conseguir jogar qualquer fase na demonstração. O Cofre de Verificação continua exigindo os cinco selos (`Progresso.cofre_aberto`).

### D12. `pode_reter` recebe a capacidade como terceiro parâmetro

- **O que:** `pode_reter(pilha, evidencia, capacidade)`.
- **Por quê:** a arquitetura mostra `pode_reter(pilha, e)` com o limite 2 no texto, mas o limite está em `dados/triagem.json` (`capacidade_pilha_retencao`). Passar por parâmetro evita um 2 fixo nas regras.

### D13. A fila mostra só os códigos; "Consultar" revela status e lacre

- **O que:** na tela da Fase 2 as evidências da fila aparecem como `[E1]`; status e lacre só aparecem ao consultar a frente ou depois que a evidência sai da fila.
- **Por quê:** dá função à ação "Consultar" e faz o desfazer ser usado de verdade. As regras em si não dependem disso.
- **Como trocar:** em `render.desenhar_triagem`, usar `detalhe_evidencia` também na fila.

### D14. Métodos e testes além do que a arquitetura lista

- **Métodos:** `Triagem.validar`, `acoes_possiveis`, `sem_saida` e `retrato`. Os três primeiros implementam o aviso de beco pedido na seção 6; `retrato` serve para exibir e comparar estados.
- **Testes:** `test_fase1.py`, `test_progresso.py` e `test_render.py` não estão na tabela da seção 10, mas seguem a convenção de um arquivo de teste por módulo. `test_triagem.py` também confere os números 48, 11 e 7.

### D15. Telas em `interface/menu.py`; entradas de menu só quando funcionam

- **O que:** os laços de cada fase ficam em `interface/menu.py`; `render.py` só devolve texto; `main.py` tem o menu inicial. A entrada "Resolver" entra no menu no Incremento 6, junto com o solver.
- **Por quê:** `print` e `input` só podem existir em `interface/` e `main.py`, e a regra de não deixar código morto impede uma entrada de menu sem função.

### D16. Seed padrão 2042

- **O que:** o jogo pergunta a seed ao abrir; Enter usa 2042, o ano da narrativa.

### D17. Contrato entre a busca e o estado

- **O que:** `bfs`, `dfs_recursiva` e `dfs_iterativa` exigem do estado apenas o método `chave()`, que devolve uma tupla cujo primeiro campo é a posição. `sucessores(estado)` devolve pares `(estado seguinte, custo do passo)`.
- **Por quê:** a arquitetura fixa a assinatura `(inicial, eh_objetivo, sucessores, visitados)` e diz que a busca chama `estado.chave()`, mas não diz de onde saem `caminho` (lista de posições) e `custo`. Com o primeiro campo da chave sendo a posição, o caminho sai direto da árvore de busca; com o custo vindo junto de cada sucessor, a busca soma sem conhecer arestas nem energia.
- **Como trocar:** se preferir, `sucessores` pode devolver só estados e o custo ser calculado fora (por exemplo, energia inicial menos energia final).

### D18. Campo extra `barrados` em `ResultadoBusca`

- **O que:** além dos oito campos da arquitetura, o resultado guarda `barrados`, a lista de pares `(chave do pai, chave repetida)`.
- **Por quê:** a seção 9 pede a árvore de busca impressa "marcando os que foram barrados como repetidos". O dicionário `arvore` só tem os estados aceitos; sem essa lista não há como saber de qual pai veio cada repetido.

### D19. Controle de visitados antes da AVL

- **O que:** neste incremento o parâmetro `visitados` é anotado como `Any` e os testes usam `VisitadosEmLista` (em `tests/apoio_busca.py`), que guarda as chaves em uma `ListaDupla`.
- **Por quê:** a busca é do Incremento 4 e a AVL do Incremento 6. A busca só precisa de um objeto com `inserir(chave) -> bool`.
- **Depois:** no Incremento 6 os testes passam a usar a `ArvoreAVL` e a classe provisória é removida.

### D20. `max_fronteira` na DFS recursiva

- **O que:** na `dfs_recursiva`, `max_fronteira` é a maior profundidade de recursão atingida.
- **Por quê:** a versão recursiva não tem fila nem pilha explícita; a pilha é a de chamadas. O número não é diretamente comparável ao da `dfs_iterativa`, que empilha também os irmãos ainda não visitados.

### D21. Limites do `Grafo`

- **O que:** só grafo não dirigido; aresta repetida é ignorada (vale a primeira); laço no próprio vértice e vértice desconhecido levantam `ValueError`.
- **Por quê:** a seção 7 da arquitetura decide por grafo não dirigido, e a seção 10 pede que aresta duplicada não gere vizinho repetido.

### D22. `Acao` do mapa tem só o destino; `aplicar` recusa levantando exceção

- **O que:** em `jogo/regras_mapa.py`, `Acao(destino)` não carrega custo, e `aplicar` levanta `MovimentoInvalidoError` com o motivo quando o movimento é inválido.
- **Por quê:** o custo verdadeiro é o da aresta no grafo; repetir o valor na ação criaria dois lugares para a mesma informação. A arquitetura diz que `aplicar` "recusa com mensagem" e devolve um `Estado`, então a recusa precisa sair por exceção. O modo manual captura a exceção e mostra o texto.
- **Nome repetido:** existem duas classes `Acao`, uma em `jogo/fase2.py` (tipo e evidência) e outra em `jogo/regras_mapa.py` (destino), como na arquitetura. Se a coincidência incomodar, dá para renomear uma delas.

### D23. Formato de `portas` no estado

- **O que:** cada porta liberada é o nome da aresta, com os dois vértices em ordem alfabética: `"C-E"`, `"D-E"`, `"E-F"`, `"F-I"`.
- **Por quê:** a arquitetura define `portas: frozenset[str]` mas não o conteúdo. O nome da aresta deixa a tela legível ("Portas liberadas: C-E, D-E").
- **Observação:** quem decide se a passagem abre é `estado.pistas` (regra R3.1); `portas` é consequência das pistas, como a própria seção 7 diz.

### D24. Ordem das verificações em `explicar_bloqueio`

- **O que:** destino existe → há aresta → energia cobre o custo → pista da porta coletada.
- **Por quê:** é a ordem da regra R3.1. Com energia zero diante de uma porta fechada, a mensagem é "energia insuficiente".

### D25. O estado inicial não coleta pista

- **O que:** `estado_inicial` começa sem pistas mesmo que o vértice de início guarde uma.
- **Por quê:** a regra R3.2 fala em coletar "ao entrar" no vértice. No mapa de Verídia o início não tem pista, então não faz diferença; vale como regra para mapas gerados.

### D26. A tela da Fase 3 mostra onde estão as pistas

- **O que:** o mapa desenhado indica quais locais guardam pista e quais passagens têm porta.
- **Por quê:** o desafio é planejar a rota com as restrições à vista, não adivinhar onde as pistas estão. A narrativa do enunciado também diz quais unidades guardam pistas.
- **Como trocar:** em `render.desenhar_mapa`, omitir a nota `[guarda a pista ...]` enquanto a pista não foi coletada.

### D27. Cenários com solver ficam para o Incremento 6

- **O que:** os cenários da tabela da seção 7 que citam BFS e DFS (25, 18 e 17 estados expandidos) são testados no Incremento 6.
- **Por quê:** a seção 11 coloca "AVL e solver" no Incremento 6. Aqui ficaram os cenários que dependem só das regras, e o total de 66 estados alcançáveis foi conferido em `test_regras.py`.

### D28. `ArvoreAVL.inserir` busca antes de inserir

- **O que:** `inserir` chama `buscar`; só se a chave não existe é que desce de novo para inserir.
- **Por quê:** separa "já existe?" de "onde entra?" e deixa `_inserir` sem tratar duplicata. São duas descidas de O(log n) em vez de uma.
- **Alternativa:** uma descida só, com uma variável avisando que a chave era repetida.

### D29. Convenções da AVL

- **O que:** altura da árvore vazia = 0 e da folha = 1; FB = altura esquerda − altura direita; `rotacoes["RR"]` conta o caso direita-direita (corrigido com rotação simples à esquerda), `"LL"` o caso esquerda-esquerda, `"LR"` e `"RL"` as duplas. Uma rotação dupla soma 1 no seu caso, não 2 rotações simples.
- **Por quê:** é a nomenclatura da tabela da seção 8 da arquitetura. Com altura vazia = 0, o limite 1,44·log₂(n + 2) da seção 10 vale a partir de n = 1.

### D30. `SemControle` em `algoritmos/busca.py`

- **O que:** classe com `inserir` que sempre devolve `True`, passada no lugar da AVL.
- **Por quê:** a seção 8 pede rodar o solver "com e sem o controle de visitados" para mostrar a diferença em estados expandidos. Assim a comparação usa exatamente o mesmo código de busca.
- **Cuidado:** sem controle, um mesmo estado pode ser expandido várias vezes, então `ordem_visita` tem repetições e `arvore` guarda só o último pai de cada chave.

### D31. O modo manual mantém a memória de configurações ao reiniciar

- **O que:** a AVL de `ExploracaoDoMapa` não é esvaziada por desfazer nem por reiniciar a fase; só some quando o jogador sai da fase.
- **Por quê:** como a energia só diminui, dentro de uma única tentativa é impossível repetir uma configuração. O aviso "você já esteve nesta mesma configuração" só tem como aparecer depois de um desfazer ou de um reinício.
- **Como trocar:** recriar `self.visitados` dentro de `reiniciar`.

### D32. Pares da Fase 4

- **O que:** as trilhas dos pares ficam em constantes de `jogo/fase4.py` e valem para o mapa de Verídia. O par 2 usa A-C-A para chegar em A com energia 4 **sem pistas**, isolando o efeito da energia. Todas as chaves vão para uma única AVL, mostrada depois de cada resposta.
- **Por quê:** a configuração "em D sem a pista AUT" não pode ser alcançada andando (entrar em D sempre coleta AUT), então ela é montada retirando a pista do estado de A-B-D. As trilhas são as perguntas da fase; as respostas vêm da comparação das chaves.
- **Limite:** se o mapa do JSON mudar a ponto de alguma trilha deixar de ser válida, `montar_pares` levanta `MovimentoInvalidoError`.

### D33. O solver não concede selo

- **O que:** a entrada Resolver mostra o resultado mas não dá o Selo 3.
- **Por quê:** o selo é do jogador que percorre o mapa. Na Fase 5 o jogador pode pedir o caminho ao solver, como a seção 9 prevê.

### D34. Formato da Fase 5

- **O que:** a Fase 5 é um menu com as três etapas (lote, triagem, mapa), que podem ser feitas em qualquer ordem, mais o relatório, a comparação BFS × DFS e a árvore de busca. O relatório pode ser emitido a qualquer momento; as etapas pendentes aparecem como `[FALHA]`. O Selo 5 sai quando o relatório dá "consistente".
- **Por quê:** a seção 9 da arquitetura lista as etapas e diz que a trilha é consistente "só se todas passarem", mas não diz se a ordem é obrigatória. Deixar o relatório livre mostra que ele é calculado pelas regras e não é uma tela fixa de vitória.
- **Lote:** o jogador escolhe a seed do lote ao entrar na fase (Enter usa a seed da partida).
- **Evidências:** a triagem da Fase 5 usa as mesmas seis evidências de `dados/triagem.json`. A arquitetura fala em "evidências do lote" mas só define esse conjunto.

### D35. O que conta como "pistas exigidas presentes"

- **O que:** `verificar_pistas` reúne as portas de todas as arestas atravessadas pelo caminho e confere que cada pista correspondente está no estado final.
- **Por quê:** a arquitetura cita a verificação sem defini-la. Pela regra R3.4, toda aresta que chega a F tem porta AUT, então um caminho aceito sempre termina com AUT; a verificação confirma isso olhando o estado final.
- **Observação:** em um caminho que `aplicar` aceita, essa verificação passa sempre. Ela fica no relatório como conferência independente, pedida pela seção 9.

### D36. Cenário grande

- **O que:** `dados/gerador.gerar_mapa` produz 16 locais (A a P), 3 pistas (P1 a P3) e energia 12. A checagem "existe solução" fica em `jogo/fase5.preparar_cenario_grande`, que sorteia outro mapa com o mesmo gerador até a BFS achar caminho.
- **Por quê:** a seção 9 pede "cerca de 16 vértices, 3 pistas e energia maior" e que o gerador confira com a BFS. Colocar a BFS dentro de `dados/` faria `dados/` depender de `jogo/`; por isso a geração fica em `dados/` e a conferência em `jogo/`.
- **Regra das portas:** toda ligação que chega ao destino exige P1; P2 e P3 fecham duas ligações sorteadas cada.
- **Como trocar:** os tamanhos são parâmetros de `gerar_mapa`.

### D37. Ordem da tabela BFS × DFS e desenho da árvore de busca

- **Tabela:** ordenada com o `merge_sort` próprio pela chave `(estados expandidos, cenário, busca)`.
- **Árvore:** sob cada estado aparecem primeiro os filhos expandidos, na ordem de visita, e depois os barrados naquele pai. Não é exatamente a ordem em que os sucessores foram gerados, porque o resultado da busca guarda as duas listas separadas.
- **Só com AVL:** a árvore só é desenhada para buscas com controle de visitados; sem controle, a mesma chave aparece várias vezes e o dicionário `arvore` não representa uma árvore.

### D38. Benchmark

- **`print` em `metricas/benchmark.py`:** a regra do projeto diz que `print` só existe em `interface/` e `main.py`. O benchmark é outro ponto de entrada (`python -m metricas.benchmark`) e imprime o andamento **apenas dentro de `main()`**; as funções de medição não imprimem nada. Se a regra tiver de valer ao pé da letra, basta apagar as chamadas a `print` de `main()`.
- **Formato dos CSVs:** o ambiente vai em linhas `# chave: valor` antes do cabeçalho das colunas; codificação `utf-8-sig`, para o Excel reconhecer os acentos. Quem ler com `csv` precisa pular as linhas que começam com `#`.
- **Memória:** lida com `ctypes` (`GetPhysicallyInstalledSystemMemory`) no Windows e `os.sysconf` nos demais; sai "desconhecida" se o sistema não informar. A biblioteca padrão não tem função direta para isso.
- **Busca sem controle:** `busca.csv` inclui as execuções com `SemControle`, que são a evidência pedida na seção 8.
- **Resultados versionados:** os arquivos de `metricas/resultados/` entram no commit, para o relatório poder citá-los.

### D39. `dict` e `set` fora do papel de "visitados"

- **O que:** `Grafo` usa três `dict` (adjacência, nomes e pistas dos vértices); `ResultadoBusca.arvore` é um `dict`; `carregar_lote` e `verificar_integridade` usam `set` de ids; `interface/render.py` usa `dict` para montar os filhos de cada estado no desenho da árvore.
- **Por quê:** a arquitetura permite `dict` na lista de adjacência até a resposta da professora e define `arvore` como `dict`. Nenhum desses usos controla estados visitados do solver; esse papel é só da `ArvoreAVL`.
- **A confirmar:** se a professora exigir estruturas próprias também nesses pontos, os dicionários do `Grafo` são os primeiros a trocar.

### D40. Reorganização do menu

- **O que:** as telas das Fases 1 a 3 passaram a usar `mostrar_ordenacao`, `laco_da_triagem` e `laco_do_mapa`, que a Fase 5 também usa. As opções passaram a dizer "Reiniciar a triagem" e "Reiniciar o percurso".
- **Por quê:** evitar duas cópias dos mesmos laços de tela, uma por fase.

## Interface web (Incremento 8)

### D41. A web segue o motor quando ele difere do protótipo

- **O que:** em três pontos o protótipo se comportava diferente do código real, e a web faz como o código real: (a) na Fase 4, toda resposta avança para o par seguinte e quem erra reinicia a fase; (b) o relatório da Fase 5 tem as cinco verificações de `jogo/fase5.py`, sem a linha da Fase 4; (c) a tabela BFS × DFS tem nove linhas, porque `comparar_buscas` roda três buscas por cenário.
- **Por quê:** o princípio da especificação é "um motor só": a web chama as mesmas funções do terminal. Mudar o motor para imitar o protótipo exigiria alterar `jogo/`.
- **Como trocar:** só alterando as regras em `jogo/fase4.py` e `jogo/fase5.py`, o que mudaria também o terminal.

### D42. Pares da Fase 4 corrigidos

- **O que:** os pares passaram a ser os da seção 7 de `docs/interface-web.md` (G com e sem SEQ; B com energia 5 e 3; D por dois caminhos). Substitui a parte de D32 que descrevia o par "em D sem AUT".
- **Por quê:** "em D sem AUT" é impossível neste mapa. Agora as seis situações são calculadas só com `percorrer`.

### D43. O relatório da Fase 5 na web usa as Fases 1 a 3 da própria partida

- **O que:** no terminal, a Fase 5 refaz as três etapas dentro dela (`AuditoriaFinal`). Na web, como no protótipo, o botão "Emitir relatório" aplica as mesmas cinco funções de verificação ao lote, à triagem e ao percurso já jogados nas Fases 1 a 3.
- **Por quê:** é o desenho do protótipo, e as verificações são exatamente as do terminal. Um teste de paridade confere as cinco linhas contra a `AuditoriaFinal`.

### D44. O desenho da AVL lê os nós da árvore

- **O que:** `narracao.serializar_avl` percorre `arvore._raiz` e os nós para montar o desenho.
- **Por quê:** a `ArvoreAVL` só oferece `desenhar()`, que devolve texto. Alterar `estruturas/avl.py` para expor a estrutura está fora do permitido neste incremento. A função só lê.
- **Alternativa:** acrescentar à `ArvoreAVL` um método público que devolva a estrutura.

### D45. Fontes da página

- **O que:** a página usa as fontes do sistema; não empacotei os arquivos de Archivo, Public Sans e JetBrains Mono.
- **Por quê:** a especificação permite essa alternativa, e assim nada foi baixado da internet. Os títulos ficam um pouco diferentes do protótipo.
- **Como trocar:** colocar os `.woff2` em `interface_web/static/fontes/` e declarar `@font-face` no `estilo.css`; o servidor já entrega arquivos `.woff2`.

### D46. Organização do código da interface web

- **O que:** `print` só no `main.py` (o servidor não imprime); a posição dos locais no mapa fica no `app.js`, por ser só desenho; nomes de locais com mais de 13 letras aparecem no mapa só com a última palavra.
- **Commits:** o Incremento 8a e o guia de estudo foram para commits próprios quando a Fase 1 na web foi validada.

## Correções da validação (28/11/2026)

### D47. Quick Sort: recursão só no lado menor

- **O que:** `_quick_sort` passou a usar um laço: particiona, chama a si mesmo só para o lado menor do pivô e continua no lado maior. Substitui a parte de D3 que falava em estouro de recursão.
- **Por quê:** a validação mostrou que 6.000 itens com poucas chaves distintas derrubavam o programa com `RecursionError`. Com a mudança a profundidade fica limitada a log₂ n. As partições feitas são as mesmas, então comparações e movimentações não mudam.
- **O que continua valendo:** com muitas chaves iguais o custo ainda é O(n²); só não quebra.

### D48. Entradas inválidas tratadas como recusa, não como erro técnico

- **O que:** `ler_inteiro` aceita só o que `int()` consegue converter (o caractere `²` derrubava o jogo); `--porta` é conferida entre 0 e 65535 e porta ocupada vira mensagem; o benchmark recusa seed que não é número; a API recusa `fase` e `tipo` de tipo errado; o servidor responde 400 a JSON aninhado demais e a corpo grande demais, e 405 a PUT, DELETE e PATCH.
- **Limite conhecido:** corpo acima de 1 MB não é lido; o servidor fecha a conexão sem responder. O navegador nunca manda isso (uma ação tem poucas dezenas de bytes) e o servidor continua atendendo normalmente depois.
- **Por quê:** o enunciado pede tratamento de entradas inválidas. Todos esses casos foram achados com entradas aleatórias e ganharam teste de regressão.

### D49. Versão web completa em relação ao enunciado

- **O que:** a web ganhou o menu inicial do RF01 (Jogar, Resolver, Instruções, Resultados e Sair), o tempo do solver (RF10) e a árvore de busca (seção 9.2). Antes, esses três itens só existiam no terminal.
- **Por quê:** o enunciado aceita interface de texto ou web, mas a professora pode jogar só pelo navegador. Decisão do aluno em 28/11/2026.
- **Tempo do solver:** medido em uma segunda execução sem gravação, porque o `sys.settrace` deixa a busca mais lenta e o número gravado não representaria o algoritmo.
- **Árvore de busca:** a montagem (filhos de cada estado, repetidos e caminho) aparece duas vezes, em `interface/render.py` para o texto do terminal e em `interface_web/narracao.py` para a página. São duas formas de desenhar o mesmo `ResultadoBusca`; uma interface não importa da outra, como manda a arquitetura.
- **Sair:** desliga o servidor de verdade. Como a partida fica só em memória, a tela pede confirmação antes.

### D50. Código colorido no painel "Por dentro do código"

- **O que:** o painel de código da web passou a ter realce de sintaxe. O módulo novo `interface_web/realce.py` classifica cada pedaço de cada linha, e o CSS dá a cor.
- **Como:** com o `tokenize`, o módulo da biblioteca padrão que o próprio Python usa para separar o código em tokens. Nenhuma biblioteca externa e nenhuma regra escrita em JavaScript.
- **Garantia:** as cores não podem mudar o texto. Juntando os pedaços, volta a linha original; se algo sair do esperado, a linha é mostrada inteira, sem cor.
- **Por quê:** pedido do aluno em 28/11/2026, para o painel parecer um editor de código.

### D51. Jogo publicado no GitHub Pages, com o Python rodando no navegador

- **O que:** o jogo ficou acessível por link (https://andrepjr.github.io/urna-logica/). A pasta nova `publicacao/` monta o site: a mesma página da versão web, um zip com o código Python e uma "ponte" que entrega os pedidos da página ao Python carregado no navegador pelo Pyodide.
- **Por quê:** pedido do aluno em 28/11/2026. O GitHub Pages não roda Python em servidor, e hospedar o servidor em outro serviço exigiria conta externa e uma sessão por visitante.
- **O que não mudou:** nenhuma regra, estrutura ou algoritmo. A versão publicada executa os mesmos arquivos; um teste extrai o zip em uma pasta vazia e joga a partir dele.
- **Exceção registrada:** a versão publicada baixa o Pyodide de um CDN (versão fixa 0.29.5), contra a regra "sem CDN" da especificação da web. A regra segue valendo para o jogo local, que funciona sem internet.
- **Rotas repetidas:** a escolha "qual endereço chama qual função" existe em `interface_web/servidor.py` (HTTP) e em `publicacao/ponte.py` (navegador). São quatro endereços; preferi repetir a mexer no servidor que já estava testado.
