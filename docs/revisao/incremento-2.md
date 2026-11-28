# Incremento 2 — Registros e ordenação

Arquivos novos: `modelo/registro.py`, `dados/gerador.py`, `algoritmos/ordenacao.py`, `tests/test_registro.py`, `tests/test_ordenacao.py`.

## modelo/registro.py

`Registro` é um `dataclass(frozen=True)` com os seis campos do enunciado. Por ser imutável, ordenar nunca altera um registro: só muda a posição dele no vetor.

`carregar_lote(registros)` é a carga (regra R1.3). Percorre o vetor uma vez guardando os ids já vistos; no primeiro repetido levanta `IdRepetidoError` com o id na mensagem. Se tudo passa, devolve uma **cópia** do vetor, para que quem ordena não mexa na lista original.

| Operação | Complexidade | Por quê |
| --- | --- | --- |
| `carregar_lote` | O(n) | um laço; consulta e inserção no conjunto de ids vistos são O(1) em média |

Perguntas de verificação:

1. Por que `Registro` é `frozen=True`, e o que isso garante durante a ordenação?
2. Por que `carregar_lote` devolve uma lista nova em vez da mesma que recebeu?
3. Quanto custaria detectar id repetido sem o conjunto auxiliar, comparando cada registro com todos os anteriores?

## dados/gerador.py

`gerar_registros(quantidade, rng)` sorteia os campos de cada registro com o `random.Random` recebido (nunca o `random` global). Os ids saem de `rng.sample`, que sorteia sem reposição, então nunca se repetem. A partir de 4 registros a função força dois pares: posições 0 e 1 com mesma zona e seção e horários diferentes; posições 2 e 3 com mesmo horário e zonas diferentes. São os empates que fazem os critérios incompletos da Fase 1 falharem.

`embaralhar(vetor, rng)` é o Fisher-Yates: vai do fim para o início e troca a posição `i` com uma posição sorteada entre `0` e `i`.

| Operação | Complexidade | Por quê |
| --- | --- | --- |
| `gerar_registros` | O(n) | um sorteio por campo por registro |
| `embaralhar` | O(n) | um laço com uma troca por posição |

Perguntas de verificação:

1. Por que a mesma seed sempre produz o mesmo lote, e o que quebraria isso se a função usasse `random.randint` direto?
2. No Fisher-Yates, por que o sorteio é entre `0` e `i` inclusive, e não entre `0` e `n - 1`?
3. Para que servem os dois pares forçados nas posições 0–1 e 2–3?

## algoritmos/ordenacao.py

Os três algoritmos ordenam o vetor no lugar e devolvem um `Metricas`. Toda comparação passa por `_vem_antes`, que incrementa `comparacoes`; toda troca passa por `_trocar`, que soma 2 em `movimentacoes` (duas posições do vetor são escritas). No Merge Sort cada cópia para o auxiliar e cada cópia de volta conta 1. O tempo é medido com `time.perf_counter()` dentro de cada função.

**Bubble Sort.** Compara vizinhos e troca os invertidos. Depois de cada passada o maior do trecho está no fim, então `ultimo` recua uma posição. A variável `trocou` encerra o laço quando uma passada inteira não troca nada.

**Merge Sort.** `_merge_sort` divide o trecho `[inicio, fim)` ao meio, chama a si mesmo nas duas metades e depois `_intercalar` junta as duas metades ordenadas. O caso-base é o trecho com zero ou um elemento. Em empate, `_intercalar` pega o elemento da esquerda, e é isso que o torna estável.

**Quick Sort.** `_particionar` escolhe o pivô pela mediana de três (primeiro, meio e último do trecho), leva o pivô para o fim e aplica a partição de Lomuto: `fronteira` marca até onde já foram colocados os menores que o pivô. No final o pivô vai para `fronteira`, e `_quick_sort` se chama para os dois lados.

**`primeira_inversao`.** Percorre o vetor e devolve o primeiro `i` em que `vetor[i + 1]` deveria vir antes de `vetor[i]`, ou `None`. É a verificação da regra R1.1.

| Algoritmo | Melhor caso | Caso médio | Pior caso | Espaço extra | Estável |
| --- | --- | --- | --- | --- | --- |
| `bubble_sort` | O(n), já ordenado: uma passada, `n - 1` comparações | O(n²) | O(n²), ordem inversa: `n(n-1)/2` comparações | O(1) | sim |
| `merge_sort` | O(n log n) | O(n log n) | O(n log n) | O(n), o vetor auxiliar | sim |
| `quick_sort` | O(n log n) | O(n log n) | O(n²) | O(log n) de pilha de recursão no caso médio | não |
| `primeira_inversao` | O(1) | O(n) | O(n) | O(1) | — |

Limitação conhecida do Quick Sort: com muitas chaves iguais a partição de Lomuto joga todos os empatados para o mesmo lado, e o algoritmo vai para O(n²) com recursão profunda. Não afeta o jogo (12 registros) nem o benchmark (chave da auditoria, sem empates). Detalhes em `decisoes.md`.

Perguntas de verificação:

1. No Bubble Sort, por que um vetor já ordenado custa exatamente `n - 1` comparações e zero movimentações?
2. No `_intercalar`, o que mudaria no resultado se, em caso de empate, entrasse o elemento da direita?
3. Por que a mediana de três evita o pior caso em vetor já ordenado, e em que entrada o Quick Sort ainda cai em O(n²)?

## Saída do unittest

`python -m unittest discover -s tests -v`

```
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

----------------------------------------------------------------------
Ran 88 tests in 0.127s

OK
```
