# Urna Lógica — O Enigma da Eleição de Verídia

Exercício Programa de EDA-001 (Estruturas de Dados e Análise de Algoritmos), Mestrado Profissional em Computação Aplicada do IPT.

Jogo de lógica e investigação em 5 fases, com modo manual e solver automático. Verídia, seus locais, registros e candidatos são inteiramente fictícios.

## Requisitos

Python 3.11 ou superior. Nenhuma dependência externa.

## Como executar

```powershell
python main.py
```

O jogo pede a seed da partida (Enter usa 2042) e abre o menu: Jogar, Resolver, Instruções, Resultados e Sair. A mesma seed repete os mesmos dados.

## Versão web

```powershell
python main.py --web
```

Sobe um servidor local e abre o navegador com o mesmo jogo em três colunas: o jogo, a explicação em linguagem simples de cada passo e o código real do projeto com a linha em execução destacada. Uma barra embaixo controla a reprodução dos passos. Não precisa de internet nem de instalação.

- `python main.py --web --seed 7` escolhe a seed.
- `python main.py --web --porta 8000` fixa a porta (o padrão é uma porta livre qualquer).
- A tela Início tem o mesmo menu do terminal: Jogar, Resolver, Instruções, Resultados e Sair.
- Sair, na página, encerra a partida e desliga o servidor. `Ctrl+C` na janela do terminal faz o mesmo.

## Versão publicada (jogar pelo link)

O jogo também está publicado em https://andrepjr.github.io/urna-logica/, sem precisar instalar nada. Para escolher a seed, acrescente `?seed=7` ao endereço.

Nessa versão não há servidor: o Python roda dentro do navegador, com o Pyodide, e executa o mesmo código deste repositório. Na primeira vez o carregamento leva alguns segundos. É a única parte do projeto que baixa algo da internet; o jogo local (`python main.py` e `python main.py --web`) continua funcionando sem conexão.

O site é montado por `python -m publicacao.montar_site` e publicado automaticamente pelo GitHub a cada envio para a branch `main` (arquivo `.github/workflows/publicar.yml`).

## Como testar

```powershell
python -m unittest discover -s tests -v
```

## Como medir

```powershell
python -m metricas.benchmark
```

Grava em `metricas/resultados/` os arquivos `ordenacao.csv`, `busca.csv`, `avl.csv` e `avl_evidencias.txt`. Leva cerca de um minuto. Um número depois do comando troca a seed.

## Documentação

- `docs/enunciado.pdf`: enunciado original do EP.
- `docs/arquitetura.md`: arquitetura, assinaturas, regras de cada fase e plano de testes.
- `docs/interface-web.md`: especificação da interface web; `docs/prototipo/` é a referência visual.
- `docs/log_iag.md`: registro do uso de IA generativa.
- `docs/estudo/guia-de-estudo.md`: guia de estudo do código, em linguagem simples, com exemplos passo a passo e perguntas com resposta.
- `docs/prompts/`: prompts usados em cada incremento.
- `docs/revisao/`: material de revisão de cada incremento (saída dos testes, explicações, perguntas de verificação, decisões e pendências). Comece por `docs/revisao/RESUMO.md`.

## Estado do projeto

- [x] 1. Estruturas lineares
- [x] 2. Registros e ordenação
- [x] 3. Fases 1 e 2 jogáveis
- [x] 4. Grafo e busca no grafo pequeno
- [x] 5. Estado e regras do mapa
- [x] 6. AVL e solver
- [x] 7. Integração e medição
- [x] 8. Interface web com execução passo a passo (8a, 8b e 8c)
