# EP Urna Lógica — O Enigma da Eleição de Verídia

Exercício Programa da disciplina EDA-001 (Estruturas de Dados e Análise de Algoritmos), Mestrado Profissional em Computação Aplicada do IPT. É um jogo de lógica em 5 fases, com modo manual e solver, que demonstra as estruturas e os algoritmos da disciplina.

A especificação completa (arquitetura, assinaturas, regras de cada fase, plano de testes) está em `docs/arquitetura.md`. O enunciado original está em `docs/enunciado.pdf`. **Leia `docs/arquitetura.md` antes de escrever qualquer código** e siga os nomes de módulos, classes e funções definidos lá. Se algo lá parecer errado ou faltar, pare e pergunte; não invente.

## Contexto de avaliação (importa para como você trabalha)

O aluno é avaliado pela capacidade de explicar e justificar cada parte do código. Código gerado por IA e não validado por ele não conta. Portanto:

- Escreva código simples e legível, sem truques. Prefira o óbvio ao esperto.
- Ao terminar cada módulo, explique em poucas linhas como ele funciona e a complexidade de cada operação, relacionando com o código concreto.
- Feche cada módulo com 3 perguntas de verificação que o aluno deve saber responder (ex.: "por que `dequeue` é O(1) aqui?"). Não dê as respostas, a menos que ele peça.

## Regras inegociáveis

1. **Só biblioteca padrão do Python 3.11+.** Nenhum `pip install`.
2. **Estruturas e algoritmos próprios.** Dentro de `estruturas/`, `algoritmos/`, `modelo/` e `jogo/` é proibido usar `collections.deque`, `heapq`, `queue`, `bisect`, `sorted()`, `list.sort()`, `set`/`dict` como controle de visitados do solver, ou qualquer biblioteca que substitua pilha, fila, lista ligada, AVL, ordenação, BFS ou DFS. `sorted()` é permitido **apenas em `tests/`**, como gabarito, e em `Estado.chave()` (ver seção 3 da arquitetura).
3. **Pilha, fila e lista ligada são implementadas com nós encadeados**, não como invólucro de `list`.
4. **Um único motor de regras.** O modo manual e o solver chamam as mesmas funções (`acoes_validas`, `aplicar`, validadores da triagem). Nunca crie lógica paralela para o solver.
5. **Nenhuma solução fixa no código.** Sequências-resposta dos enigmas só podem aparecer em `tests/`, como valor esperado.
6. **Reprodutibilidade.** Toda aleatoriedade usa uma instância `random.Random(seed)` recebida por parâmetro. Nunca use o `random` global. A seed aparece na tela e nos logs.
7. **Tudo fictício e apartidário.** Nenhum nome, número, partido ou resultado de eleição real.
8. **Jogada inválida nunca altera estado.** Valide antes de mexer em qualquer estrutura. Operação em estrutura vazia levanta `EstruturaVaziaError`, que a camada de jogo trata e transforma em mensagem.

## Arquitetura

```
urna_logica/
├── main.py
├── estruturas/   erros.py  pilha.py  fila.py  lista_ligada.py  avl.py
├── modelo/       registro.py  evidencia.py  grafo.py  estado.py
├── algoritmos/   ordenacao.py  busca.py
├── jogo/         regras_triagem.py  regras_mapa.py  fase1..5.py  progresso.py
├── interface/    menu.py  render.py
├── interface_web/  servidor.py  api.py  sessao.py  gravador.py  narracao.py  resumos.py  realce.py
│   └── static/   index.html  estilo.css  app.js
├── dados/        gerador.py  carregador.py  triagem.json  mapa_veridia.json
├── metricas/     benchmark.py  resultados/
├── publicacao/   ponte.py  ponte.js  montar_site.py
├── tests/
└── docs/         arquitetura.md  interface-web.md  enunciado.pdf  log_iag.md
                  prompts/  prototipo/  revisao/  estudo/
```

A dependência só desce: `interface` → `jogo` → `algoritmos` → `estruturas` e `modelo`. `interface_web` fica na mesma camada de `interface`: usa `jogo`, `algoritmos`, `estruturas` e `modelo`, e nada importa dela. A especificação da interface web está em `docs/interface-web.md`. `publicacao` monta a versão publicada no GitHub Pages (o mesmo jogo, com o Python rodando no navegador) e só usa `interface_web`. Nada em `estruturas/` ou `algoritmos/` importa de `jogo/` ou `interface/`. `print` e `input` só existem em `interface/` e `main.py`.

## Convenções

- Código, nomes, comentários e mensagens em português, sem acento em identificadores.
- Type hints em toda assinatura pública. Docstring curta em toda classe e função pública, dizendo o que faz e a complexidade.
- `dataclass(frozen=True)` para `Registro`, `Evidencia`, `Aresta` e `Estado`.
- Testes com `unittest`, um arquivo por módulo em `tests/`, nome `test_<modulo>.py`.
- Sem código morto, sem `TODO` deixado para trás, sem funcionalidade que a especificação não pede.

## Comandos (terminal é PowerShell no Windows)

```powershell
python main.py                              # roda o jogo no terminal
python main.py --web                        # roda o jogo no navegador
python -m unittest discover -s tests -v     # todos os testes
python -m unittest tests.test_pilha -v      # um módulo
python -m metricas.benchmark                # experimentos
python -m publicacao.montar_site            # monta o site publicado na pasta _site
```

## Como trabalhar

- O projeto é construído nos 7 incrementos da seção 11 de `docs/arquitetura.md`. **Faça só o incremento pedido.** Não adiante trabalho dos seguintes.
- Dentro do incremento, vá até o fim sem parar para anunciar o próximo passo: implemente, escreva os testes, rode os testes e corrija até ficarem verdes. Só pare quando chegar ao ponto de validação do incremento ou quando precisar de uma decisão do aluno.
- Ponto de validação = testes verdes + explicação curta de cada módulo + as perguntas de verificação. Aí pare e aguarde.
- **Nunca faça `git commit`, `git push` ou apague arquivos sem apresentar o que será feito e receber OK.**
- Se um teste falhar por erro na especificação e não no código, pare e relate; não ajuste o teste para passar.
- Decisões que a especificação deixa em aberto (seção 11, "A decidir entre vocês") são do aluno. Apresente as opções com prós e contras e espere.

## Registro de uso de IA

Ao final de cada incremento, acrescente uma linha à tabela de `docs/log_iag.md` com as colunas: Ferramenta e data | Objetivo do prompt | Trecho/ideia aproveitada | Alterações feitas pelo aluno | Como foi validado. Preencha as três primeiras; **deixe as duas últimas em branco**, porque só o aluno pode preenchê-las.
