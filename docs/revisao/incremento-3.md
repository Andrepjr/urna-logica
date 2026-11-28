# Incremento 3 — Fases 1 e 2 jogáveis

Arquivos novos: `modelo/evidencia.py`, `dados/carregador.py`, `jogo/regras_triagem.py`, `jogo/fase1.py`, `jogo/fase2.py`, `jogo/progresso.py`, `interface/render.py`, `interface/menu.py`, `main.py`, e os testes `test_triagem.py`, `test_fase1.py`, `test_progresso.py`, `test_render.py`.

Além dos testes, joguei as duas fases com entrada simulada (`python main.py` recebendo as teclas por pipe): critério errado recusado com a mensagem de inversão, critério certo dando o Selo 1; na Fase 2, beco ao aceitar E1, desfazer, solução completa e Selo 2; telas de Instruções e Resultados; opção inválida tratada.

## Números da seção 6 da arquitetura: conferidos

`TestEspacoDeEstados` explora todas as jogadas possíveis usando só `Triagem.executar` e confirma os três valores: **48 estados alcançáveis, 11 becos sem saída, vitória única em 7 ações** com a custódia E2, E4, E1, E6. Aqui "beco" é o estado em que o jogador não venceu e nenhuma das quatro movimentações é aceita.

## modelo/evidencia.py e dados/carregador.py

`Evidencia` é um `dataclass(frozen=True)` com código, status e número do lacre. `carregar_triagem` lê `dados/triagem.json` e devolve a lista de evidências na ordem de chegada e a capacidade da pilha de retenção. Nada das regras conhece esses valores: eles vêm do arquivo.

| Operação | Complexidade |
| --- | --- |
| `carregar_triagem` | O(n) no número de evidências |

Perguntas de verificação:

1. Por que os lacres e a capacidade da pilha ficam no JSON e não no código das regras?
2. O que precisaria mudar no código para a fase ter oito evidências em vez de seis?
3. Por que `Evidencia` é imutável, se ela muda de estrutura durante o jogo?

## jogo/regras_triagem.py

Três validadores, cada um recebendo a estrutura de destino e a evidência e devolvendo `(permitido, mensagem)`. Nenhum altera nada.

- `pode_custodiar(lista, e)`: `e` precisa estar CONFERIDA e ter lacre maior que o de `lista.fim()`. É essa regra que torna E2, E4, E1, E6 a única ordem final possível, sem a sequência estar escrita em lugar nenhum.
- `pode_reter(pilha, e, capacidade)`: a pilha precisa ter menos itens que a capacidade.
- `pode_descartar(e)`: só DIVERGENTE.

| Operação | Complexidade | Por quê |
| --- | --- | --- |
| os três validadores | O(1) | consultam só `lista.fim()`, `len(pilha)` e campos da evidência |

Perguntas de verificação:

1. Por que `pode_custodiar` olha apenas a última evidência da lista e não a lista inteira?
2. Onde, no código, a sequência E2 → E4 → E1 → E6 está escrita? Se não está, de onde ela sai?
3. Por que os validadores devolvem uma mensagem mesmo quando a resposta é `True`?

## jogo/fase2.py

`Triagem` guarda as cinco estruturas da fase: `fila` (`Fila`), `retencao` (`Pilha`), `custodia` e `descarte` (`ListaDupla`) e `historico` (uma segunda `Pilha`, de `Acao`).

- `validar(tipo)` descobre qual evidência seria movida (`fila.frente()` ou `retencao.topo()`) e chama o validador certo. Se a estrutura de origem está vazia, captura `EstruturaVaziaError` e devolve a mensagem.
- `executar(tipo)` chama `validar` **antes** de qualquer `dequeue` ou `pop`. Só se passar é que move o item e empilha a `Acao` no histórico.
- `desfazer()` usa reexecução: tira a última ação do histórico, despeja o restante em uma pilha auxiliar (o que inverte a ordem e deixa a mais antiga no topo), remonta as estruturas iniciais e reaplica as ações.
- `venceu()`: fila vazia, pilha vazia e `len(custodia)` igual ao total de CONFERIDAS.
- `sem_saida()`: não venceu e `acoes_possiveis()` está vazia.
- `retrato()`: tuplas com os códigos em cada estrutura, usadas para exibir e para comparar estados nos testes.

| Operação | Complexidade | Por quê |
| --- | --- | --- |
| `consultar`, `validar`, `executar` | O(1) | só operações de ponta em fila, pilha e lista |
| `desfazer` | O(n) no tamanho do histórico | reaplica todas as ações anteriores |
| `reiniciar` | O(n) no número de evidências | reenfileira tudo |
| `venceu`, `acoes_possiveis`, `sem_saida` | O(1) | número fixo de validações |
| `retrato` | O(n) | percorre as quatro estruturas |

Perguntas de verificação:

1. Em `desfazer`, por que as ações restantes passam por uma segunda pilha antes de serem reaplicadas?
2. O que garante que uma jogada recusada não tira nenhum item do lugar?
3. Por que desfazer por reexecução custa O(n), e que operação "proibida" na fila a ação inversa exigiria?

## jogo/fase1.py

- `CRITERIOS` e `ALGORITMOS` são as listas que o menu mostra. Cada critério é uma função que devolve a tupla usada como chave.
- `chave_auditoria` é a regra da fase: `(zona, secao, timestamp, id_registro)`. O id no fim torna a ordem total.
- `preparar_lote(seed)` cria o `random.Random(seed)`, gera os 12 registros, passa pela carga e embaralha. Depois confere, com os próprios sorts, se os critérios 1 a 3 deixam o lote fora de ordem em qualquer algoritmo; se algum passaria por sorte, embaralha de novo com o mesmo gerador.
- `ordenar_lote(lote, criterio, algoritmo)` ordena uma cópia e devolve um `ResultadoOrdenacao` com as métricas e o veredito das regras: `posicao_inversao` (R1.1, sempre medida com `chave_auditoria`) e `integro` (R1.2). `aprovado` é verdadeiro quando as duas valem.
- `descrever_inversao` monta a mensagem do primeiro ponto fora de ordem.

| Operação | Complexidade | Por quê |
| --- | --- | --- |
| `ordenar_lote` | a do algoritmo escolhido, mais O(n) | `primeira_inversao` e `verificar_integridade` são um percurso cada |
| `verificar_integridade` | O(n) | monta dois conjuntos de ids |
| `preparar_lote` | O(n²) por tentativa | roda 9 ordenações de 12 registros, incluindo o Bubble Sort |

Perguntas de verificação:

1. Por que o selo depende de `primeira_inversao(..., chave_auditoria)` e não de "o jogador escolheu a opção 4"?
2. Por que ordenar por "zona e seção" com um algoritmo estável poderia passar por sorte, e como `preparar_lote` impede isso?
3. O que o `id_registro` no fim da chave da auditoria garante quando se compara Quick Sort com Merge Sort?

## jogo/progresso.py

`Progresso` guarda a seed, um vetor de cinco booleanos (selos), um vetor de contadores de reinício e o histórico de ações, que é uma `ListaDupla` de textos com inserção no fim.

| Operação | Complexidade |
| --- | --- |
| `conceder_selo`, `tem_selo`, `registrar_reinicio`, `registrar` | O(1) |
| `total_de_selos`, `cofre_aberto` | O(1), são sempre cinco fases |
| `historico` | O(n) para percorrer |

Perguntas de verificação:

1. Por que reiniciar uma fase não apaga o selo já conquistado?
2. Por que o histórico é uma `ListaDupla` com `inserir_fim`, e qual seria o custo de cada registro em uma lista simples sem referência para o fim?
3. O que `_indice` protege, e o que aconteceria com `fase = 0` sem ele?

## interface/render.py

Funções puras: recebem dados e devolvem uma string. `desenhar_fila`, `desenhar_pilha` e `desenhar_lista` aceitam qualquer iterável e uma função `formatar`, então servem tanto para `[E1]` quanto para `[E1 lacre 3]`. A custódia é desenhada duas vezes, uma com `__iter__` e outra com `reverso()`. Como não há `print` aqui, o desenho é testado em `test_render.py`.

| Operação | Complexidade |
| --- | --- |
| todos os desenhos | O(n) no número de itens mostrados |

Perguntas de verificação:

1. Por que as funções de desenho devolvem texto em vez de imprimir?
2. Como a mesma `desenhar_fila` mostra só o código na fila e o lacre na pilha?
3. Que método da `ListaDupla` permite mostrar a custódia de trás para frente sem montar uma lista invertida?

## interface/menu.py e main.py

`menu.py` tem os leitores de entrada (`ler_opcao`, `ler_inteiro`, `pausar`, `escolher_item`) e uma função por tela. Os leitores repetem a pergunta até a resposta ser válida. As telas só chamam `jogo/` e imprimem o que `render` devolve; nenhuma regra é decidida aqui.

`main.py` pergunta a seed, cria o `Progresso` e roda o laço do menu principal. `EOFError` e `KeyboardInterrupt` encerram a partida com uma mensagem em vez de um erro na tela.

Perguntas de verificação:

1. Onde está a única chamada a `input` que lê uma opção de menu, e por que isso facilita tratar entrada inválida?
2. Em `jogar_fase2`, quem decide se "Aceitar" é permitido: o menu ou a `Triagem`? Como você mostraria isso no código?
3. O que acontece se o jogador apertar Ctrl+C no meio de uma fase?

## Saída do unittest

`python -m unittest discover -s tests -v`

```
test_lotes_vazios (test_fase1.TestIntegridade.test_lotes_vazios) ... ok
test_mesmos_registros_em_outra_ordem (test_fase1.TestIntegridade.test_mesmos_registros_em_outra_ordem) ... ok
test_registro_duplicado_no_lugar_de_outro (test_fase1.TestIntegridade.test_registro_duplicado_no_lugar_de_outro) ... ok
test_registro_perdido (test_fase1.TestIntegridade.test_registro_perdido) ... ok
test_mostra_a_posicao_e_os_dois_vizinhos (test_fase1.TestMensagemDeInversao.test_mostra_a_posicao_e_os_dois_vizinhos) ... ok
test_lote_chega_fora_de_ordem (test_fase1.TestPrepararLote.test_lote_chega_fora_de_ordem) ... ok
test_lote_tem_doze_registros_com_ids_unicos (test_fase1.TestPrepararLote.test_lote_tem_doze_registros_com_ids_unicos) ... ok
test_mesma_seed_gera_o_mesmo_lote_embaralhado (test_fase1.TestPrepararLote.test_mesma_seed_gera_o_mesmo_lote_embaralhado) ... ok
test_seeds_diferentes_geram_lotes_diferentes (test_fase1.TestPrepararLote.test_seeds_diferentes_geram_lotes_diferentes) ... ok
test_chave_da_auditoria_aprova_com_os_tres_algoritmos (test_fase1.TestRegrasDaFase.test_chave_da_auditoria_aprova_com_os_tres_algoritmos) ... ok
test_criterios_incompletos_sao_recusados_em_qualquer_algoritmo (test_fase1.TestRegrasDaFase.test_criterios_incompletos_sao_recusados_em_qualquer_algoritmo) ... ok
test_ordenar_nao_altera_o_lote_original (test_fase1.TestRegrasDaFase.test_ordenar_nao_altera_o_lote_original) ... ok
test_resultado_traz_nomes_e_metricas (test_fase1.TestRegrasDaFase.test_resultado_traz_nomes_e_metricas) ... ok
test_dequeue_depois_de_esvaziar_levanta_erro (test_fila.TestFila.test_dequeue_depois_de_esvaziar_levanta_erro) ... ok
test_dequeue_em_vazia_levanta_erro (test_fila.TestFila.test_dequeue_em_vazia_levanta_erro) ... ok
test_enqueue_e_dequeue_intercalados (test_fila.TestFila.test_enqueue_e_dequeue_intercalados) ... ok
test_fila_nova_esta_vazia (test_fila.TestFila.test_fila_nova_esta_vazia) ... ok
test_fila_pode_ser_reusada_depois_de_esvaziar (test_fila.TestFila.test_fila_pode_ser_reusada_depois_de_esvaziar) ... ok
test_frente_em_vazia_levanta_erro (test_fila.TestFila.test_frente_em_vazia_levanta_erro) ... ok
test_frente_nao_remove (test_fila.TestFila.test_frente_nao_remove) ... ok
test_iteracao_vai_da_frente_para_o_fim_sem_alterar (test_fila.TestFila.test_iteracao_vai_da_frente_para_o_fim_sem_alterar) ... ok
test_um_elemento (test_fila.TestFila.test_um_elemento) ... ok
test_varios_enqueue_e_dequeue_saem_em_ordem_fifo (test_fila.TestFila.test_varios_enqueue_e_dequeue_saem_em_ordem_fifo) ... ok
test_buscar_devolve_a_posicao (test_lista.TestListaDupla.test_buscar_devolve_a_posicao) ... ok
test_buscar_devolve_a_primeira_ocorrencia (test_lista.TestListaDupla.test_buscar_devolve_a_primeira_ocorrencia) ... ok
test_buscar_e_remover_em_vazia (test_lista.TestListaDupla.test_buscar_e_remover_em_vazia) ... ok
test_buscar_inexistente_devolve_menos_um (test_lista.TestListaDupla.test_buscar_inexistente_devolve_menos_um) ... ok
test_inicio_e_fim_nao_removem (test_lista.TestListaDupla.test_inicio_e_fim_nao_removem) ... ok
test_inserir_em_lista_vazia (test_lista.TestListaDupla.test_inserir_em_lista_vazia) ... ok
test_inserir_em_no_meio (test_lista.TestListaDupla.test_inserir_em_no_meio) ... ok
test_inserir_em_posicao_igual_ao_tamanho (test_lista.TestListaDupla.test_inserir_em_posicao_igual_ao_tamanho) ... ok
test_inserir_em_posicao_invalida_nao_altera_a_lista (test_lista.TestListaDupla.test_inserir_em_posicao_invalida_nao_altera_a_lista) ... ok
test_inserir_em_posicao_zero (test_lista.TestListaDupla.test_inserir_em_posicao_zero) ... ok
test_inserir_fim (test_lista.TestListaDupla.test_inserir_fim) ... ok
test_inserir_inicio (test_lista.TestListaDupla.test_inserir_inicio) ... ok
test_inserir_nas_duas_pontas (test_lista.TestListaDupla.test_inserir_nas_duas_pontas) ... ok
test_lista_nova_esta_vazia (test_lista.TestListaDupla.test_lista_nova_esta_vazia) ... ok
test_lista_pode_ser_reusada_depois_de_esvaziar (test_lista.TestListaDupla.test_lista_pode_ser_reusada_depois_de_esvaziar) ... ok
test_operacoes_em_vazia_levantam_erro (test_lista.TestListaDupla.test_operacoes_em_vazia_levantam_erro) ... ok
test_percurso_nos_dois_sentidos (test_lista.TestListaDupla.test_percurso_nos_dois_sentidos) ... ok
test_percursos_continuam_coerentes_depois_de_varias_operacoes (test_lista.TestListaDupla.test_percursos_continuam_coerentes_depois_de_varias_operacoes) ... ok
test_remover_fim (test_lista.TestListaDupla.test_remover_fim) ... ok
test_remover_inexistente_devolve_false_e_nao_altera (test_lista.TestListaDupla.test_remover_inexistente_devolve_false_e_nao_altera) ... ok
test_remover_inicio (test_lista.TestListaDupla.test_remover_inicio) ... ok
test_remover_item_do_meio (test_lista.TestListaDupla.test_remover_item_do_meio) ... ok
test_remover_item_que_esta_no_fim (test_lista.TestListaDupla.test_remover_item_que_esta_no_fim) ... ok
test_remover_item_que_esta_no_inicio (test_lista.TestListaDupla.test_remover_item_que_esta_no_inicio) ... ok
test_remover_o_unico_item_deixa_a_lista_vazia (test_lista.TestListaDupla.test_remover_o_unico_item_deixa_a_lista_vazia) ... ok
test_remover_tira_so_a_primeira_ocorrencia (test_lista.TestListaDupla.test_remover_tira_so_a_primeira_ocorrencia) ... ok
test_bubble_e_merge_mantem_a_ordem_dos_empatados (test_ordenacao.TestEstabilidade.test_bubble_e_merge_mantem_a_ordem_dos_empatados) ... ok
test_bubble_em_ordem_inversa_faz_todas_as_comparacoes_e_trocas (test_ordenacao.TestMetricas.test_bubble_em_ordem_inversa_faz_todas_as_comparacoes_e_trocas) ... ok
test_bubble_em_vetor_ordenado_faz_uma_passada_sem_trocas (test_ordenacao.TestMetricas.test_bubble_em_vetor_ordenado_faz_uma_passada_sem_trocas) ... ok
test_contadores_crescem_com_o_tamanho (test_ordenacao.TestMetricas.test_contadores_crescem_com_o_tamanho) ... ok
test_merge_move_cada_elemento_duas_vezes_por_nivel (test_ordenacao.TestMetricas.test_merge_move_cada_elemento_duas_vezes_por_nivel) ... ok
test_quick_com_mediana_de_tres_nao_degenera_em_vetor_ordenado (test_ordenacao.TestMetricas.test_quick_com_mediana_de_tres_nao_degenera_em_vetor_ordenado) ... ok
test_vazio_e_um_elemento_nao_comparam_nada (test_ordenacao.TestMetricas.test_vazio_e_um_elemento_nao_comparam_nada) ... ok
test_aleatorio_com_seed (test_ordenacao.TestOsTresAlgoritmos.test_aleatorio_com_seed) ... ok
test_chave_composta_em_registros (test_ordenacao.TestOsTresAlgoritmos.test_chave_composta_em_registros) ... ok
test_chave_que_inverte_a_ordem (test_ordenacao.TestOsTresAlgoritmos.test_chave_que_inverte_a_ordem) ... ok
test_dois_elementos (test_ordenacao.TestOsTresAlgoritmos.test_dois_elementos) ... ok
test_ja_ordenado (test_ordenacao.TestOsTresAlgoritmos.test_ja_ordenado) ... ok
test_nenhum_registro_perdido_ou_duplicado (test_ordenacao.TestOsTresAlgoritmos.test_nenhum_registro_perdido_ou_duplicado)
R1.2: mesmo tamanho e mesmo conjunto de ids antes e depois. ... ok
test_ordem_inversa (test_ordenacao.TestOsTresAlgoritmos.test_ordem_inversa) ... ok
test_ordena_no_proprio_vetor (test_ordenacao.TestOsTresAlgoritmos.test_ordena_no_proprio_vetor) ... ok
test_os_tres_dao_o_mesmo_resultado (test_ordenacao.TestOsTresAlgoritmos.test_os_tres_dao_o_mesmo_resultado) ... ok
test_repetidos (test_ordenacao.TestOsTresAlgoritmos.test_repetidos) ... ok
test_resultado_nao_tem_inversao (test_ordenacao.TestOsTresAlgoritmos.test_resultado_nao_tem_inversao) ... ok
test_todos_iguais (test_ordenacao.TestOsTresAlgoritmos.test_todos_iguais) ... ok
test_um_elemento (test_ordenacao.TestOsTresAlgoritmos.test_um_elemento) ... ok
test_vetor_vazio (test_ordenacao.TestOsTresAlgoritmos.test_vetor_vazio) ... ok
test_devolve_a_posicao_do_primeiro_par_fora_de_ordem (test_ordenacao.TestPrimeiraInversao.test_devolve_a_posicao_do_primeiro_par_fora_de_ordem) ... ok
test_usa_a_chave_recebida (test_ordenacao.TestPrimeiraInversao.test_usa_a_chave_recebida) ... ok
test_vazio_um_elemento_e_ordenado_nao_tem_inversao (test_ordenacao.TestPrimeiraInversao.test_vazio_um_elemento_e_ordenado_nao_tem_inversao) ... ok
test_iteracao_vai_do_topo_para_a_base_sem_alterar (test_pilha.TestPilha.test_iteracao_vai_do_topo_para_a_base_sem_alterar) ... ok
test_pilha_nova_esta_vazia (test_pilha.TestPilha.test_pilha_nova_esta_vazia) ... ok
test_pilha_pode_ser_reusada_depois_de_esvaziar (test_pilha.TestPilha.test_pilha_pode_ser_reusada_depois_de_esvaziar) ... ok
test_pop_depois_de_esvaziar_levanta_erro (test_pilha.TestPilha.test_pop_depois_de_esvaziar_levanta_erro) ... ok
test_pop_em_vazia_levanta_erro (test_pilha.TestPilha.test_pop_em_vazia_levanta_erro) ... ok
test_push_e_pop_intercalados (test_pilha.TestPilha.test_push_e_pop_intercalados) ... ok
test_topo_em_vazia_levanta_erro (test_pilha.TestPilha.test_topo_em_vazia_levanta_erro) ... ok
test_topo_nao_remove (test_pilha.TestPilha.test_topo_nao_remove) ... ok
test_um_elemento (test_pilha.TestPilha.test_um_elemento) ... ok
test_varios_push_e_pop_saem_em_ordem_lifo (test_pilha.TestPilha.test_varios_push_e_pop_saem_em_ordem_lifo) ... ok
test_cofre_abre_com_os_cinco_selos (test_progresso.TestProgresso.test_cofre_abre_com_os_cinco_selos) ... ok
test_conceder_selo (test_progresso.TestProgresso.test_conceder_selo) ... ok
test_fase_invalida_levanta_erro (test_progresso.TestProgresso.test_fase_invalida_levanta_erro) ... ok
test_historico_guarda_as_acoes_na_ordem (test_progresso.TestProgresso.test_historico_guarda_as_acoes_na_ordem) ... ok
test_partida_nova_nao_tem_selos_nem_historico (test_progresso.TestProgresso.test_partida_nova_nao_tem_selos_nem_historico) ... ok
test_reinicio_e_contado_e_mantem_o_selo (test_progresso.TestProgresso.test_reinicio_e_contado_e_mantem_o_selo) ... ok
test_selo_repetido_nao_conta_duas_vezes (test_progresso.TestProgresso.test_selo_repetido_nao_conta_duas_vezes) ... ok
test_carga_devolve_um_vetor_novo (test_registro.TestCarga.test_carga_devolve_um_vetor_novo) ... ok
test_carga_valida_devolve_os_mesmos_registros_na_mesma_ordem (test_registro.TestCarga.test_carga_valida_devolve_os_mesmos_registros_na_mesma_ordem) ... ok
test_id_repetido_e_rejeitado (test_registro.TestCarga.test_id_repetido_e_rejeitado) ... ok
test_registro_e_imutavel (test_registro.TestCarga.test_registro_e_imutavel) ... ok
test_um_registro (test_registro.TestCarga.test_um_registro) ... ok
test_vetor_vazio (test_registro.TestCarga.test_vetor_vazio) ... ok
test_mesma_seed_gera_a_mesma_ordem (test_registro.TestEmbaralhar.test_mesma_seed_gera_a_mesma_ordem) ... ok
test_muda_a_ordem (test_registro.TestEmbaralhar.test_muda_a_ordem) ... ok
test_nao_perde_nem_duplica_elementos (test_registro.TestEmbaralhar.test_nao_perde_nem_duplica_elementos) ... ok
test_vazio_e_um_elemento (test_registro.TestEmbaralhar.test_vazio_e_um_elemento) ... ok
test_campos_tem_formato_esperado (test_registro.TestGeradorDeRegistros.test_campos_tem_formato_esperado) ... ok
test_lote_gerado_passa_na_carga (test_registro.TestGeradorDeRegistros.test_lote_gerado_passa_na_carga) ... ok
test_lote_tem_par_de_mesma_zona_e_secao_com_horarios_diferentes (test_registro.TestGeradorDeRegistros.test_lote_tem_par_de_mesma_zona_e_secao_com_horarios_diferentes) ... ok
test_lote_tem_par_de_mesmo_horario_e_zonas_diferentes (test_registro.TestGeradorDeRegistros.test_lote_tem_par_de_mesmo_horario_e_zonas_diferentes) ... ok
test_mesma_seed_gera_o_mesmo_lote (test_registro.TestGeradorDeRegistros.test_mesma_seed_gera_o_mesmo_lote) ... ok
test_quantidade_invalida (test_registro.TestGeradorDeRegistros.test_quantidade_invalida) ... ok
test_quantidade_zero_e_um (test_registro.TestGeradorDeRegistros.test_quantidade_zero_e_um) ... ok
test_seeds_diferentes_geram_lotes_diferentes (test_registro.TestGeradorDeRegistros.test_seeds_diferentes_geram_lotes_diferentes) ... ok
test_desenhar_nao_altera_a_estrutura (test_render.TestEstruturasLineares.test_desenhar_nao_altera_a_estrutura) ... ok
test_estruturas_vazias (test_render.TestEstruturasLineares.test_estruturas_vazias) ... ok
test_fila_aparece_da_frente_para_o_fim (test_render.TestEstruturasLineares.test_fila_aparece_da_frente_para_o_fim) ... ok
test_formatador_e_aplicado_a_cada_item (test_render.TestEstruturasLineares.test_formatador_e_aplicado_a_cada_item) ... ok
test_lista_aparece_nos_dois_sentidos (test_render.TestEstruturasLineares.test_lista_aparece_nos_dois_sentidos) ... ok
test_pilha_aparece_do_topo_para_a_base (test_render.TestEstruturasLineares.test_pilha_aparece_do_topo_para_a_base) ... ok
test_cabecalho_mostra_seed_e_selos (test_render.TestTelas.test_cabecalho_mostra_seed_e_selos) ... ok
test_linha_de_metricas_mostra_contadores_e_seed (test_render.TestTelas.test_linha_de_metricas_mostra_contadores_e_seed) ... ok
test_resultados_listam_as_cinco_fases (test_render.TestTelas.test_resultados_listam_as_cinco_fases) ... ok
test_tabela_de_registros_numera_a_partir_de_um (test_render.TestTelas.test_tabela_de_registros_numera_a_partir_de_um) ... ok
test_triagem_mostra_as_quatro_estruturas_e_o_historico (test_render.TestTelas.test_triagem_mostra_as_quatro_estruturas_e_o_historico) ... ok
test_acao_valida_entra_no_historico (test_triagem.TestAcoes.test_acao_valida_entra_no_historico) ... ok
test_cada_acao_move_o_item_certo (test_triagem.TestAcoes.test_cada_acao_move_o_item_certo) ... ok
test_consultar_nao_altera_nada (test_triagem.TestAcoes.test_consultar_nao_altera_nada) ... ok
test_custodia_final_esta_em_ordem_crescente_de_lacre (test_triagem.TestAcoes.test_custodia_final_esta_em_ordem_crescente_de_lacre) ... ok
test_estado_inicial (test_triagem.TestAcoes.test_estado_inicial) ... ok
test_nao_ha_vitoria_antes_da_ultima_acao (test_triagem.TestAcoes.test_nao_ha_vitoria_antes_da_ultima_acao) ... ok
test_recuperar_tira_sempre_o_topo_da_pilha (test_triagem.TestAcoes.test_recuperar_tira_sempre_o_topo_da_pilha) ... ok
test_solucao_de_referencia_leva_a_vitoria (test_triagem.TestAcoes.test_solucao_de_referencia_leva_a_vitoria) ... ok
test_tipo_desconhecido_levanta_erro (test_triagem.TestAcoes.test_tipo_desconhecido_levanta_erro) ... ok
test_aceitar_e1_primeiro_e_valido_mas_leva_a_um_beco (test_triagem.TestBecos.test_aceitar_e1_primeiro_e_valido_mas_leva_a_um_beco) ... ok
test_acoes_possiveis_no_inicio (test_triagem.TestBecos.test_acoes_possiveis_no_inicio) ... ok
test_estado_inicial_e_vitoria_nao_sao_becos (test_triagem.TestBecos.test_estado_inicial_e_vitoria_nao_sao_becos) ... ok
test_le_as_seis_evidencias_na_ordem_de_chegada (test_triagem.TestCargaDaTriagem.test_le_as_seis_evidencias_na_ordem_de_chegada) ... ok
test_desfaz_primeiro_a_acao_mais_recente (test_triagem.TestDesfazer.test_desfaz_primeiro_a_acao_mais_recente) ... ok
test_desfazer_restaura_o_estado_anterior_apos_cada_tipo_de_acao (test_triagem.TestDesfazer.test_desfazer_restaura_o_estado_anterior_apos_cada_tipo_de_acao) ... ok
test_desfazer_sem_historico (test_triagem.TestDesfazer.test_desfazer_sem_historico) ... ok
test_desfazer_varias_vezes_volta_ao_inicio (test_triagem.TestDesfazer.test_desfazer_varias_vezes_volta_ao_inicio) ... ok
test_pode_continuar_jogando_depois_de_desfazer (test_triagem.TestDesfazer.test_pode_continuar_jogando_depois_de_desfazer) ... ok
test_recusa_nao_entra_no_historico_nem_atrapalha_o_desfazer (test_triagem.TestDesfazer.test_recusa_nao_entra_no_historico_nem_atrapalha_o_desfazer) ... ok
test_11_becos_sem_saida (test_triagem.TestEspacoDeEstados.test_11_becos_sem_saida) ... ok
test_48_estados_alcancaveis (test_triagem.TestEspacoDeEstados.test_48_estados_alcancaveis) ... ok
test_uma_unica_configuracao_de_vitoria_em_7_acoes (test_triagem.TestEspacoDeEstados.test_uma_unica_configuracao_de_vitoria_em_7_acoes) ... ok
test_aceitar_com_lacre_menor (test_triagem.TestRecusas.test_aceitar_com_lacre_menor) ... ok
test_aceitar_divergente (test_triagem.TestRecusas.test_aceitar_divergente) ... ok
test_acoes_com_fila_vazia (test_triagem.TestRecusas.test_acoes_com_fila_vazia) ... ok
test_descartar_conferida (test_triagem.TestRecusas.test_descartar_conferida) ... ok
test_recuperar_com_pilha_vazia (test_triagem.TestRecusas.test_recuperar_com_pilha_vazia) ... ok
test_recuperar_divergente_retida (test_triagem.TestRecusas.test_recuperar_divergente_retida) ... ok
test_recuperar_item_com_lacre_menor_que_o_ultimo (test_triagem.TestRecusas.test_recuperar_item_com_lacre_menor_que_o_ultimo) ... ok
test_reter_com_pilha_cheia (test_triagem.TestRecusas.test_reter_com_pilha_cheia) ... ok
test_reiniciar_volta_ao_estado_inicial_e_limpa_o_historico (test_triagem.TestReinicio.test_reiniciar_volta_ao_estado_inicial_e_limpa_o_historico) ... ok
test_pode_custodiar_aceita_conferida_em_lista_vazia (test_triagem.TestValidadores.test_pode_custodiar_aceita_conferida_em_lista_vazia) ... ok
test_pode_custodiar_aceita_lacre_maior_que_o_ultimo (test_triagem.TestValidadores.test_pode_custodiar_aceita_lacre_maior_que_o_ultimo) ... ok
test_pode_custodiar_nao_altera_a_lista (test_triagem.TestValidadores.test_pode_custodiar_nao_altera_a_lista) ... ok
test_pode_custodiar_recusa_divergente (test_triagem.TestValidadores.test_pode_custodiar_recusa_divergente) ... ok
test_pode_custodiar_recusa_lacre_menor_ou_igual (test_triagem.TestValidadores.test_pode_custodiar_recusa_lacre_menor_ou_igual) ... ok
test_pode_descartar_aceita_divergente (test_triagem.TestValidadores.test_pode_descartar_aceita_divergente) ... ok
test_pode_descartar_recusa_conferida (test_triagem.TestValidadores.test_pode_descartar_recusa_conferida) ... ok
test_pode_reter_aceita_enquanto_ha_espaco (test_triagem.TestValidadores.test_pode_reter_aceita_enquanto_ha_espaco) ... ok
test_pode_reter_recusa_pilha_cheia (test_triagem.TestValidadores.test_pode_reter_recusa_pilha_cheia) ... ok

----------------------------------------------------------------------
Ran 159 tests in 0.249s

OK
```
