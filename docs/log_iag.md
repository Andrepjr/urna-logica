# Registro de uso de IA generativa

Conforme a seção 14.4 do enunciado. As colunas "Alterações feitas por mim" e "Como foi validado" são preenchidas só pelo aluno, depois de ler, alterar e testar.

| Ferramenta e data | Objetivo do prompt | Trecho/ideia aproveitada | Alterações feitas por mim | Como foi validado |
| --- | --- | --- | --- | --- |
| Claude (claude.ai), 28/11/2026 | Destrinchar o enunciado e propor arquitetura de módulos, assinaturas e regras verificáveis das cinco fases | `docs/arquitetura.md`: divisão em camadas, modelo de `Estado`, regras da triagem por número de lacre, mapa de 9 vértices com portas SEQ e AUT | | |
| Claude (claude.ai), 28/11/2026 | Gerar o esqueleto de pastas, o `CLAUDE.md` e o prompt do incremento 1 | Estrutura de pastas, `CLAUDE.md`, `docs/prompts/incremento-1.md` | | |
| Claude Code (Fable 5.2), 28/11/2026 | Incremento 1: implementar `EstruturaVaziaError`, `Pilha`, `Fila` e `ListaDupla` com nós encadeados e os testes `unittest` dos três módulos | `estruturas/erros.py`, `pilha.py`, `fila.py`, `lista_ligada.py`; `tests/test_pilha.py`, `test_fila.py`, `test_lista.py` (46 testes); ideia do auxiliar `_desligar` para tratar os casos de ponta da remoção em um só lugar | | |
| Claude Code (Fable 5.2), 28/11/2026 | Incremento 2: implementar `Registro` com carga e validação de id único, gerador de registros e embaralhamento com seed, e os três sorts com métricas | `modelo/registro.py`, `dados/gerador.py` (Fisher-Yates e pares de empate forçados), `algoritmos/ordenacao.py` (Bubble com parada antecipada, Merge com vetor auxiliar, Quick com Lomuto e mediana de três, `primeira_inversao`); `tests/test_registro.py`, `tests/test_ordenacao.py` | | |
