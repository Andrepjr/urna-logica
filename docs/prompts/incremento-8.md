# Prompt do Incremento 8 — Interface web com execução passo a passo

Colar no Claude Code, na raiz do projeto. São dois prompts: o primeiro vai até o ponto de validação; o segundo só depois de conferir a Fase 1 no navegador.

## Prompt 8a

```text
Leia o CLAUDE.md, o docs/arquitetura.md e, com atenção, o docs/interface-web.md.
Depois abra docs/prototipo/README.md e leia docs/prototipo/fontes/app.js e
estilo.css: eles são a referência de layout e comportamento.

Antes de escrever código, leia os módulos reais que a Fase 1 usa
(algoritmos/ordenacao.py, modelo/registro.py, jogo/fase1.py, dados/gerador.py)
para conhecer os nomes verdadeiros de funções e variáveis locais.

Execute o Incremento 8a do docs/interface-web.md e só ele:

1. interface_web/ com servidor.py, sessao.py, api.py, gravador.py,
   narracao.py e resumos.py, mais static/ com index.html, estilo.css e app.js.
2. main.py aceita --web, --seed e --porta. Sem argumentos, continua abrindo
   o terminal como hoje.
3. Fase 1 de ponta a ponta no navegador: escolher critério e algoritmo,
   ordenar, reprodução passo a passo com a linha REAL do arquivo destacada,
   frase simples por passo, resumo no fim, selo e carimbo.
4. Regras de narração para bubble_sort, merge_sort, quick_sort e
   primeira_inversao, portando os textos do protótipo.
5. tests/test_narracao.py, test_gravador.py, test_api.py e test_paridade.py,
   cobrindo o que já existe nesta etapa.
6. Rode a suíte INTEIRA e corrija até ficar verde.

Regras desta etapa:
- Não altere nada em estruturas/, algoritmos/, modelo/ ou jogo/. Se achar
  que precisa, pare e me pergunte.
- Só biblioteca padrão. Sem CDN e sem requisição externa em tempo de
  execução. Para as fontes, siga a seção 2 do docs/interface-web.md.
- Não reimplemente regra de jogo, ordenação ou busca em JavaScript.
- Não faça commit.

Vá até o fim sem parar para anunciar próximos passos. Quando os testes
estiverem verdes, suba o servidor uma vez para conferir que a página
carrega e que uma ordenação responde, e então pare e me entregue:
- a saída do unittest;
- o comando exato para eu abrir no navegador;
- uma explicação curta de como o gravador funciona (sys.settrace, regras
  de narração, "antes" e "depois") e 3 perguntas de verificação sobre ele,
  sem as respostas;
- o que ficou diferente do protótipo, se algo ficou, e por quê;
- a linha proposta para o docs/log_iag.md, com as duas últimas colunas
  em branco.
```

## Prompt 8b e 8c (só depois de validar a Fase 1 no navegador)

```text
A Fase 1 na web está validada. Execute os Incrementos 8b e 8c do
docs/interface-web.md em sequência, sem esperar por mim entre eles:

8b: Fases 2 e 3 na web, incluindo desfazer, reinício e o solver com BFS e
    DFS mostrando no mapa o estado em exame e a fila ou pilha de chamadas.
8c: Fases 4 e 5, a tela inicial, a correção dos pares da Fase 4 (seção 7,
    também no terminal e nos testes) e o acabamento.

Para cada um: leia antes os módulos reais envolvidos, implemente, amplie os
quatro arquivos de teste, rode a suíte inteira até ficar verde, grave em
docs/revisao/incremento-8b.md (ou 8c) a saída dos testes, a explicação curta
e as perguntas de verificação, acrescente a linha no docs/log_iag.md e faça
um commit local "Incremento 8b: ..." (autorizo commits locais; não faça push).

As mesmas regras do 8a continuam valendo. A única alteração permitida em
jogo/ é a correção dos pares da Fase 4.

Pare tudo e relate em docs/revisao/pendencias.md se: um teste não ficar
verde depois de três tentativas; for preciso alterar estruturas/,
algoritmos/ ou modelo/; ou o comportamento do código real divergir do
protótipo de um jeito que exija decisão minha.

Ao terminar, atualize o README.md (como abrir a versão web) e a árvore de
arquitetura do CLAUDE.md, e deixe em docs/revisao/RESUMO.md o que foi feito
e o que ficou pendente.
```
