# Prompt dos Incrementos 2 a 7 — execução em sequência

Colado no Claude Code em 28/11/2026, depois da validação do Incremento 1.

```text
O Incremento 1 está validado. Estou saindo e autorizo você a executar os
Incrementos 2 a 7 em sequência, sem esperar por mim, seguindo o CLAUDE.md
e o docs/arquitetura.md. Esta mensagem substitui, só para esta execução,
a regra de parar em cada ponto de validação.

Para cada incremento, nesta ordem:
1. Implemente só o escopo dele (seção 11 da arquitetura).
2. Escreva os testes da seção 10 e rode a suíte INTEIRA até ficar verde.
3. Grave em docs/revisao/incremento-N.md: a saída do unittest, a
   explicação curta de cada módulo com a complexidade, e as 3 perguntas
   de verificação por módulo, sem respostas.
4. Acrescente a linha no docs/log_iag.md (duas últimas colunas em branco).
5. Marque o incremento no README.md.
6. Faça um commit local: "Incremento N: <resumo>". Autorizo commits
   locais. Não faça push, não apague arquivos fora do que você criou e
   não altere docs/arquitetura.md nem docs/enunciado.pdf.

Decisões em aberto: use reexecução do histórico para o desfazer e
mediana de três como pivô do Quick Sort. Registre cada decisão e o motivo
em docs/revisao/decisoes.md para eu revisar e poder trocar.

Pare a execução inteira, sem seguir para o próximo incremento, se:
- um valor esperado da arquitetura (cenários da Fase 3, números da
  Fase 2) divergir do seu código. Não ajuste o teste: descreva a
  divergência em docs/revisao/pendencias.md e pare;
- um teste não ficar verde depois de três tentativas de correção;
- a especificação for ambígua a ponto de exigir uma decisão de regra
  de jogo.

No Incremento 7, faça a Fase 5 e o benchmark com os CSVs, mas NÃO escreva
o relatório técnico: gere só docs/revisao/dados-para-relatorio.md com as
tabelas de métricas e as evidências da AVL. O texto do relatório é meu.

Ao terminar ou parar, deixe em docs/revisao/RESUMO.md: até onde chegou,
o que está pendente e como rodar o jogo.
```
