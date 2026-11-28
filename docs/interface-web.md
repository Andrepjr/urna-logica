# Interface web com execução passo a passo

Especificação do Incremento 8. Complementa `docs/arquitetura.md`; as regras do `CLAUDE.md` continuam valendo.

## 1. Objetivo

Uma segunda interface para o jogo, no navegador, com três bancadas lado a lado:

1. **O jogo** (esquerda): as cinco fases, jogáveis com clique.
2. **Em linguagem simples** (meio): a cada jogada, uma frase curta por passo explicando o que está acontecendo, e um resumo no fim.
3. **Por dentro do código** (direita): o código-fonte **real** da função em execução, com a linha do passo atual destacada, a lista de funções chamadas na jogada, o conceito em uso, o custo e os valores.

Uma barra de transporte fixa embaixo controla a reprodução dos passos: anterior, tocar ou pausar, próximo, ir para o fim, velocidade e uma barra deslizante. O jogo, a frase e a linha de código andam juntos.

A referência visual e de comportamento é `docs/prototipo/index.html`. O resultado deve ser igual a ele em layout e comportamento. A diferença é o que roda por trás: no protótipo é JavaScript; aqui é o código Python do projeto.

## 2. Princípios

- **Um motor só.** A interface web chama as mesmas funções de regra e os mesmos algoritmos que a interface de terminal. Nenhuma regra de jogo, ordenação, busca ou estrutura é reimplementada em JavaScript. O navegador só desenha o que o servidor manda.
- **O código avaliado fica intocado.** Nada em `estruturas/`, `algoritmos/`, `modelo/` ou `jogo/` é alterado para servir a interface. Em particular, não inserir chamadas de gravação de passos dentro dessas funções. Se um ajuste nesses módulos parecer inevitável, parar e perguntar.
- **Só biblioteca padrão**, também no servidor. Front-end em HTML, CSS e JavaScript puros, sem framework, sem CDN e sem etapa de build.
- **Funciona sem internet.** Nenhuma requisição externa em tempo de execução. Fontes: tentar empacotar em `interface_web/static/fontes/` os arquivos `.woff2` de Archivo, Public Sans e JetBrains Mono (as três têm licença OFL); se não for possível baixar, remover o `<link>` do Google Fonts e manter as pilhas de fallback do CSS.
- **A interface de terminal continua funcionando** exatamente como hoje.

## 3. Arquitetura

```text
interface_web/
├── __init__.py
├── servidor.py      # http.server.ThreadingHTTPServer em 127.0.0.1; rotas e arquivos estáticos
├── api.py           # recebe uma ação, chama o motor, devolve o JSON da resposta
├── sessao.py        # estado da partida em memória (uma partida por processo)
├── gravador.py      # grava os passos de uma jogada com sys.settrace
├── narracao.py      # regras: (função, trecho de linha) -> frase simples e dados visuais
├── resumos.py       # resumo da jogada, conceito, custo e valores, por tipo de ação
└── static/
    ├── index.html
    ├── estilo.css   # a partir de docs/prototipo/fontes/estilo.css
    ├── app.js       # a partir de docs/prototipo/fontes/app.js, sem a lógica de jogo
    └── fontes/      # opcional
```

`interface_web` fica na mesma camada de `interface`: pode importar de `jogo`, `algoritmos`, `estruturas` e `modelo`; nada importa dela.

**Como iniciar.** `python main.py --web` sobe o servidor em uma porta livre de `127.0.0.1`, imprime o endereço e abre o navegador com `webbrowser`. `python main.py` sem argumento continua abrindo o terminal. Aceitar também `--seed N` e `--porta N`.

## 4. Como gravar os passos sem tocar no código avaliado

O `gravador.py` usa `sys.settrace` durante a execução de uma ação:

1. Antes de chamar o motor, instala a função de trace. Depois da chamada, remove (em `try/finally`).
2. Só interessa o evento `line` em quadros cujo arquivo está em `estruturas/`, `algoritmos/`, `modelo/` ou `jogo/`.
3. Para cada evento, lê o texto da linha (`linecache.getline`) e procura uma regra em `narracao.py` para `(nome qualificado da função, trecho da linha)`.
4. Se há regra, grava um passo. Se não há, ignora a linha. É assim que a quantidade de passos fica controlada.

Uma regra de narração tem esta forma:

```python
Regra(
    funcao="bubble_sort",
    trecho="if chave(vetor[i]) > chave(vetor[i + 1])",   # casa por substring, não por número de linha
    texto=lambda v: f"Compara {v['vetor'][v['i']].id_registro} com "
                    f"{v['vetor'][v['i'] + 1].id_registro}: "
                    + ("estão invertidos." if ... else "já estão na ordem."),
    vis=lambda v: {"cmp": [v["i"], v["i"] + 1]},
    quando="antes",        # "antes": estado antes de a linha rodar; "depois": estado após a linha rodar
)
```

- `v` é o `f_locals` do quadro. As funções `texto` e `vis` só leem; nunca alteram.
- O evento `line` dispara **antes** de a linha executar. Para passos que precisam do efeito da linha (uma troca, uma inserção), usar `quando="depois"`: o gravador segura o passo e o completa no próximo evento do mesmo quadro (ou no `return`).
- O número da linha gravado no passo é o **real** (`frame.f_lineno`), para o front destacar a linha certa do arquivo verdadeiro.
- Casar por trecho de texto deixa a narração resistente a mudanças de numeração. Um teste garante que todo trecho de toda regra existe no código-fonte da função correspondente; se alguém editar o algoritmo e quebrar uma regra, o teste acusa.

A lista de funções chamadas na jogada vem do mesmo trace, com o evento `call`: arquivo, nome qualificado e contagem, na ordem da primeira chamada.

Os nomes reais das funções, variáveis locais e linhas devem ser lidos do código do projeto. Os nomes usados no protótipo são só aproximações.

**Quando não gravar.** Ações que rodam muito código de uma vez (as seis buscas do relatório da Fase 5, o refazer do histórico no desfazer da Fase 2) rodam sem trace; a jogada recebe só os passos de alto nível, como no protótipo.

## 5. Contrato da API

Tudo em JSON, UTF-8.

| Rota | O que faz |
| --- | --- |
| `GET /` e `GET /static/...` | Arquivos estáticos. Recusar caminhos fora de `static/`. |
| `GET /api/jogo` | Estado completo da partida: seed, selos, o estado de cada fase, os textos das Instruções e os Resultados (selo e reinícios de cada fase, cofre e histórico de ações). |
| `POST /api/acao` | Executa uma ação e devolve o resultado com os passos. |
| `POST /api/sair` | Encerra a partida: responde com uma mensagem e desliga o servidor. |
| `GET /api/fonte?funcao=<nome qualificado>&arquivo=<caminho relativo>` | Código-fonte real de uma função: `{arquivo, funcao, linha_inicial, linhas: [...], cores: [...]}`. `cores` traz cada linha dividida em pedaços `[texto, tipo]`, para o realce de sintaxe (seção 11). Só aceita arquivos dentro do projeto. |

Corpo de `POST /api/acao`: `{"fase": 1, "tipo": "ordenar", "params": {"criterio": "completo", "algoritmo": "bubble"}}`.

Resposta:

```json
{
  "ok": true,
  "mensagem": "Lote ACEITO: está em ordem e nenhum registro se perdeu.",
  "selos": [true, false, false, false, false],
  "estado": { "...": "estado final da fase, no mesmo formato de GET /api/jogo" },
  "passos": [
    {"arquivo": "algoritmos/ordenacao.py", "funcao": "bubble_sort", "linha": 27,
     "texto": "Compara VR-9873 com VR-4051: estão invertidos.",
     "vis": {"cmp": [0, 1], "snap": ["VR-9873", "VR-4051", "..."]}}
  ],
  "resumo": [{"titulo": "Resumo da jogada", "texto": "..."}],
  "tecnico": {
    "conceito": "Bubble Sort com chave composta",
    "chips": ["vetor de 12 registros", "Por zona, seção e horário"],
    "custo": "O(n²): ...",
    "valores": [["Comparações", 56], ["Movimentações", 46]],
    "chamadas": [{"arquivo": "algoritmos/ordenacao.py", "funcao": "bubble_sort", "n": 1, "nota": "ordena comparando vizinhos"}]
  }
}
```

Ação inválida de jogo (movimento bloqueado, validador recusou) devolve HTTP 200 com `"ok": false`, a mensagem explicando o motivo e os passos que mostram a regra sendo conferida. Requisição malformada devolve HTTP 400 com `{"erro": "..."}`. O servidor nunca derruba o processo por causa de uma requisição.

**Formato de `vis` por fase.** Deve ser o mesmo que `docs/prototipo/fontes/app.js` já consome, para o front ser reaproveitado:

| Fase | Chaves de `vis` |
| --- | --- |
| 1 | `snap` (ids na ordem atual), `cmp`, `swap`, `bad` (pares de índices), `faixa` (início, fim exclusivo), `pivo` (índice) |
| 2 | `snap` (`fila`, `pilha` com o topo primeiro, `lista`, `desc`, `mao` = item em trânsito), `foco`, `foco2` (códigos de evidência) |
| 3, jogada | `snap` (`pos`, `pistas`, `energia`, `caminho`), `aresta` (par de vértices) com `ok` |
| 3, solver | `sv`: `exp` (vértice em exame), `alvo`, `dup`, `fr` (fila ou pilha de chamadas, como rótulos), `tipo`, `cam` (caminho final) |
| 4 | `snap` (árvore serializada: `k`, `h`, `fb`, `e`, `d`), `no` (chave em foco), `lado` (0 ou 1, no par de estados) |

## 6. Front-end

Partir de `docs/prototipo/fontes/app.js` e `estilo.css`. Manter: layout das três bancadas, barra de transporte (incluindo arrastar a barra deslizante e as setas do teclado), cabeçalhos com carimbo, tabela da Fase 1 com a barra de "lugar final", etiquetas da Fase 2, mapa em SVG da Fase 3, desenho da AVL da Fase 4, relatório da Fase 5, e a regra de só mostrar resultado e selo quando a reprodução chega ao fim.

Remover do front: toda a lógica de jogo (`logic.js`), os trechos de código de referência (`cod.js`) e as funções que montam passos e resumos. No lugar:

- cada clique faz `fetch("/api/acao", ...)` e alimenta a reprodução com `passos`, `resumo` e `tecnico` da resposta;
- o painel de código busca `GET /api/fonte` (com cache em memória por função), numera as linhas a partir de `linha_inicial` e destaca `passo.linha`;
- remover o aviso "Trecho de referência…", que deixa de ser verdade.

Os textos em português do protótipo (frases de cada passo em `logic.js`, resumos e explicações em `app.js`, notas das funções em `cod.js`) devem ser portados para `narracao.py` e `resumos.py`, ajustando aos nomes reais do código.

## 7. Correção na Fase 4

O par "em D com AUT × em D sem AUT", da seção 8 de `docs/arquitetura.md`, é impossível neste mapa: entrar em D sempre coleta a AUT. Usar os três pares do protótipo:

1. Em G vindo por A-B-G × em G vindo por A-C-G (mesma energia; só o primeiro tem SEQ): diferentes.
2. Em B vindo por A-B × em B vindo por A-B-A-B (mesmas pistas; energia 5 e 3): diferentes.
3. Em D vindo por A-B-A-B-D × em D vindo por A-B-G-B-D: iguais.

Corrigir também na interface de terminal e nos testes, se o par impossível estiver lá.

## 8. Testes

Em `tests/`, com `unittest`, sem navegador:

| Arquivo | Casos |
| --- | --- |
| `test_narracao.py` | todo `trecho` de toda regra existe no código-fonte da função indicada; nenhuma regra aponta para função inexistente |
| `test_gravador.py` | Bubble Sort no lote da seed 2042 com a chave completa grava um passo por comparação; todo passo tem `arquivo`, `funcao`, `linha` e `texto`; a linha gravada contém o trecho da regra; o trace é removido mesmo quando a ação levanta exceção |
| `test_api.py` | cada tipo de ação de cada fase devolve o contrato da seção 5; ação inválida devolve `ok: false` sem alterar o estado; JSON malformado devolve 400; `/api/fonte` recusa caminho fora do projeto |
| `test_paridade.py` | a mesma sequência de ações pela API e pelas funções do motor chega ao mesmo estado final e aos mesmos selos; as métricas da Fase 1 pela API são iguais às do terminal |

A suíte inteira precisa continuar verde.

## 9. Ordem de construção

- **8a.** Servidor, sessão, gravador, `/api/fonte` e a Fase 1 de ponta a ponta, com as três bancadas e a barra de transporte. **Ponto de validação**: o aluno abre no navegador e compara com o protótipo.
- **8b.** Fases 2 e 3, incluindo o solver com BFS e DFS.
- **8c.** Fases 4 e 5, a tela inicial, a correção da seção 7 e o acabamento (teclado, largura de celular, mensagens de erro).

## 10. Critérios de aceite

- `python main.py --web` abre o jogo no navegador sem instalar nada e sem internet.
- As cinco fases são jogáveis do início ao fim e rendem os cinco selos.
- A cada jogada, a linha destacada pertence ao arquivo real do projeto, e editar esse arquivo muda o que a tela mostra.
- Layout e comportamento equivalentes ao protótipo, conferidos lado a lado.
- `git diff` não mostra alteração em `estruturas/`, `algoritmos/`, `modelo/` nem `jogo/`, exceto a correção da seção 7.
- Suíte de testes verde, incluindo os quatro arquivos novos.

## 11. Menu inicial, tempo do solver e árvore de busca (acréscimo de 28/11/2026)

Acrescentado depois da validação contra o enunciado, para a versão web cobrir sozinha o RF01, o RF10 e a seção 9.2, que antes só o terminal cobria.

- **Menu inicial (RF01).** A tela Início mostra as cinco opções do enunciado: Jogar (abre a Fase 1), Resolver (abre a Fase 3 já no Solver), Instruções, Resultados e Sair.
- **Instruções.** Os textos vêm de `resumos.instrucoes()`. São próprios da web porque falam de cliques e da barra de execução; o terminal tem os seus em `interface/menu.py`.
- **Resultados.** `api.estado_dos_resultados` lê o mesmo `Progresso` do terminal: selo e reinícios de cada fase, Cofre de Verificação e histórico de ações. A página pede `GET /api/jogo` de novo ao abrir a tela.
- **Sair.** A tela pede confirmação. `POST /api/sair` responde e chama `shutdown()` do servidor; `main.py` avisa no terminal que a partida foi encerrada pela página.
- **Tempo do solver (RF10).** A gravação dos passos deixa a busca mais lenta, então o tempo mostrado vem de uma segunda execução do mesmo `resolver`, sem gravação.
- **Árvore de busca (9.2).** `narracao.serializar_arvore_de_busca` transforma o `ResultadoBusca` em uma lista de linhas (rótulo, nível, se está no caminho, se é repetido). A página só aplica o recuo de cada nível.
- **Cores do código.** `realce.colorir` usa o `tokenize` da biblioteca padrão para dividir cada linha em pedaços `[texto, tipo]` (palavra-chave, texto, comentário, número, nome de função etc.). A página só escolhe a classe CSS `t-<tipo>` de cada pedaço. Juntando os pedaços de uma linha, o resultado é sempre a linha original; um teste confere isso em todos os arquivos `.py` do projeto.

## 12. Versão publicada no GitHub Pages (acréscimo de 28/11/2026)

Endereço: https://andrepjr.github.io/urna-logica/

O GitHub Pages só entrega arquivos parados, e o jogo precisa de Python. A solução é rodar o Python no navegador de quem abre o link, com o Pyodide (o Python 3.13 compilado para WebAssembly).

- **Mesmo código.** O site leva um arquivo `projeto.zip` com os pacotes `estruturas`, `modelo`, `algoritmos`, `dados`, `jogo`, `interface_web` e `publicacao`. Nada é reescrito, e a gravação dos passos com `sys.settrace` funciona igual.
- **A ponte.** `publicacao/ponte.js` troca o `fetch` da página: pedidos para `/api/...` deixam de ir à rede e chamam `Ponte.atender`, em `publicacao/ponte.py`, que usa as mesmas funções de `interface_web/api.py`. O `app.js` é o mesmo arquivo do jogo local.
- **A página.** `publicacao/montar_site.py` copia `app.js` e `estilo.css`, e gera o `index.html` a partir do `index.html` local, trocando três trechos (caminhos relativos, aviso de carregamento e os scripts do Pyodide e da ponte). Se um desses trechos sumir da página local, a montagem falha em vez de publicar um site quebrado.
- **Uma partida por visitante.** Cada navegador tem a sua sessão em memória; recarregar a página começa outra partida. Sair só encerra a partida, porque não há servidor para desligar. A seed vem do endereço (`?seed=7`); sem ela, vale 2042.
- **Exceção à regra "sem CDN".** O Pyodide é baixado de `cdn.jsdelivr.net`, com a versão fixa (0.29.5). A regra continua valendo para o jogo local, que não baixa nada.
- **Publicação.** `.github/workflows/publicar.yml` monta o site e publica a cada envio para a branch `main`. Nas configurações do repositório, a origem do Pages precisa ser "GitHub Actions".
