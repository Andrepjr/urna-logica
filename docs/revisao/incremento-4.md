# Incremento 4 — Grafo e busca no grafo pequeno

Arquivos novos: `modelo/grafo.py`, `algoritmos/busca.py`, `tests/test_grafo.py`, `tests/test_busca.py` e `tests/apoio_busca.py` (apoio, não é arquivo de teste).

As ordens de visita do grafo de 6 vértices do enunciado foram calculadas à mão antes de rodar (o passo a passo está no cabeçalho de `tests/test_busca.py`) e o código reproduziu todas na primeira execução.

| De A até F | Ordem de visita | Caminho | Custo | Expandidos | Repetidos | Maior fronteira |
| --- | --- | --- | --- | --- | --- | --- |
| BFS | A B C D E F | A-B-D-F | 3 | 6 | 5 | 6 (fila) |
| DFS recursiva | A B D C E F | A-B-D-C-E-F | 5 | 6 | 5 | 6 (profundidade) |
| DFS iterativa | A B D C E F | A-B-D-C-E-F | 5 | 6 | 5 | 5 (pilha) |

## modelo/grafo.py

`Aresta` é um `dataclass(frozen=True)` com destino, custo (padrão 1) e porta (padrão `None`).

`Grafo` é não dirigido e usa lista de adjacência: um `dict` que leva cada vértice à lista das arestas que saem dele. `adicionar_aresta` insere a ligação nas listas dos dois vértices, cada uma mantida em ordem alfabética de destino por `_inserir_em_ordem` (uma inserção ordenada, sem `sort`). Aresta repetida é ignorada; laço no próprio vértice e vértice desconhecido levantam `ValueError`. `vizinhos` devolve uma cópia da lista.

| Operação | Complexidade | Por quê |
| --- | --- | --- |
| `adicionar_vertice`, `tem_vertice` | O(1) | acesso ao `dict` |
| `adicionar_aresta` | O(grau) | procura duplicata e acha a posição nas duas listas |
| `vizinhos`, `aresta` | O(grau) | percorre só a lista do vértice |
| `vertices` | O(V) | copia as chaves |
| `total_de_arestas` | O(V) | soma os tamanhos das listas e divide por 2 |

Espaço: O(V + E). Uma matriz de adjacência ocuparia O(V²) e exigiria percorrer uma linha inteira para listar vizinhos.

Perguntas de verificação:

1. Por que cada ligação aparece em duas listas, e por que `total_de_arestas` divide a soma por 2?
2. Qual é a vantagem da lista de adjacência sobre a matriz neste mapa, que tem 12 arestas de 36 possíveis?
3. Para que serve manter os vizinhos em ordem alfabética, se o grafo seria o mesmo em qualquer ordem?

## algoritmos/busca.py

As três buscas têm a mesma assinatura: `(inicial, eh_objetivo, sucessores, visitados)`. Elas não importam nada do jogo. O que exigem do estado é o método `chave()`, que devolve uma tupla cujo primeiro campo é a posição. `sucessores(estado)` devolve pares `(estado seguinte, custo do passo)`.

Regra comum às três: a chave só é inserida em `visitados` quando o estado **sai** da fronteira para ser expandido. Se `visitados.inserir(chave)` devolve `False`, o estado é contado em `estados_repetidos`, anotado em `barrados` e descartado.

- **`bfs`** usa a `Fila` própria. Cada item da fila é `(estado, chave do pai, custo acumulado)`. Como a fila é FIFO, os estados saem por camadas de distância, e o primeiro objetivo encontrado é o de menos passos.
- **`dfs_iterativa`** é o mesmo laço com a `Pilha` própria. Os sucessores são empilhados de trás para frente, para o primeiro da lista sair primeiro.
- **`dfs_recursiva`** chama `_visitar`, onde estão marcados os três casos-base (estado repetido; estado é o objetivo; nenhum sucessor levou ao objetivo), a chamada recursiva (uma por sucessor) e o retorno (o `True` sobe assim que um filho encontra o objetivo).
- **`ResultadoBusca`** guarda caminho, custo, contadores, `ordem_visita` e `arvore` (chave do filho → chave do pai). `_reconstruir_caminho` sobe na árvore do objetivo até a raiz empilhando as posições e depois desempilha, o que as devolve do início para o fim.

| Operação | Complexidade | Por quê |
| --- | --- | --- |
| `bfs`, `dfs_iterativa`, `dfs_recursiva` | O(V + E) operações de fronteira | cada estado é expandido uma vez; cada aresta gera uma inserção na fronteira |
| custo do controle de visitados | uma chamada a `inserir` por item retirado da fronteira | com a AVL (Incremento 6) cada uma custa O(log n) |
| `_reconstruir_caminho` | O(comprimento do caminho) | um passo por nível da árvore |

Aqui V e E são os estados alcançáveis e as transições entre eles, não só os vértices do mapa.

Perguntas de verificação:

1. Por que a BFS devolve A-B-D-F e a DFS devolve A-B-D-C-E-F no mesmo grafo? O que na fila e na pilha causa a diferença?
2. Em `_visitar`, quais são os casos-base e o que cada um devolve? Onde a recursão "para de descer"?
3. Em que condição o caminho da BFS é também o de menor custo? Que teste de `test_busca.py` mostra um caso em que não é?

## tests/apoio_busca.py

`Local` é o estado mínimo (só a posição) para buscar em um grafo comum. `VisitadosEmLista` é um controle de visitados provisório sobre a `ListaDupla`, usado enquanto a AVL não existe; no Incremento 6 ele é trocado pela `ArvoreAVL`.

## Saída do unittest

`python -m unittest discover -s tests -v`

```
test_arvore_de_busca_guarda_o_pai_de_cada_estado (test_busca.TestBfs.test_arvore_de_busca_guarda_o_pai_de_cada_estado) ... ok
test_barrados_registram_pai_e_estado_repetido (test_busca.TestBfs.test_barrados_registram_pai_e_estado_repetido) ... ok
test_caminho_tem_o_menor_numero_de_arestas (test_busca.TestBfs.test_caminho_tem_o_menor_numero_de_arestas) ... ok
test_contadores (test_busca.TestBfs.test_contadores) ... ok
test_ordem_de_visita (test_busca.TestBfs.test_ordem_de_visita) ... ok
test_bfs_minimiza_arestas_e_nao_custo (test_busca.TestCasosLimite.test_bfs_minimiza_arestas_e_nao_custo) ... ok
test_cada_vertice_e_expandido_uma_unica_vez (test_busca.TestCasosLimite.test_cada_vertice_e_expandido_uma_unica_vez) ... ok
test_custo_soma_os_custos_das_arestas (test_busca.TestCasosLimite.test_custo_soma_os_custos_das_arestas) ... ok
test_inicio_ja_e_o_objetivo (test_busca.TestCasosLimite.test_inicio_ja_e_o_objetivo) ... ok
test_objetivo_inalcancavel_esgota_o_que_da_para_alcancar (test_busca.TestCasosLimite.test_objetivo_inalcancavel_esgota_o_que_da_para_alcancar) ... ok
test_dfs_nao_garante_o_caminho_mais_curto (test_busca.TestDfs.test_dfs_nao_garante_o_caminho_mais_curto) ... ok
test_iterativa_visita_na_mesma_ordem_da_recursiva (test_busca.TestDfs.test_iterativa_visita_na_mesma_ordem_da_recursiva) ... ok
test_ordem_de_visita_e_caminho_da_recursiva (test_busca.TestDfs.test_ordem_de_visita_e_caminho_da_recursiva) ... ok
test_profundidade_maxima_da_recursao (test_busca.TestDfs.test_profundidade_maxima_da_recursao) ... ok
test_tamanho_maximo_da_pilha_da_iterativa (test_busca.TestDfs.test_tamanho_maximo_da_pilha_da_iterativa) ... ok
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
test_aresta_duplicada_mantem_a_primeira (test_grafo.TestConstrucao.test_aresta_duplicada_mantem_a_primeira) ... ok
test_aresta_duplicada_nao_gera_vizinho_repetido (test_grafo.TestConstrucao.test_aresta_duplicada_nao_gera_vizinho_repetido) ... ok
test_aresta_guarda_custo_e_porta (test_grafo.TestConstrucao.test_aresta_guarda_custo_e_porta) ... ok
test_aresta_inexistente (test_grafo.TestConstrucao.test_aresta_inexistente) ... ok
test_aresta_padrao_custa_um_e_nao_tem_porta (test_grafo.TestConstrucao.test_aresta_padrao_custa_um_e_nao_tem_porta) ... ok
test_aresta_vale_nos_dois_sentidos (test_grafo.TestConstrucao.test_aresta_vale_nos_dois_sentidos) ... ok
test_grafo_vazio (test_grafo.TestConstrucao.test_grafo_vazio) ... ok
test_laco_no_proprio_vertice_e_recusado (test_grafo.TestConstrucao.test_laco_no_proprio_vertice_e_recusado) ... ok
test_vertice_desconhecido_levanta_erro (test_grafo.TestConstrucao.test_vertice_desconhecido_levanta_erro) ... ok
test_vertice_isolado_nao_tem_vizinhos (test_grafo.TestConstrucao.test_vertice_isolado_nao_tem_vizinhos) ... ok
test_vertice_repetido_nao_apaga_as_arestas (test_grafo.TestConstrucao.test_vertice_repetido_nao_apaga_as_arestas) ... ok
test_vizinhos_devolve_copia (test_grafo.TestConstrucao.test_vizinhos_devolve_copia) ... ok
test_vizinhos_ficam_em_ordem_alfabetica (test_grafo.TestConstrucao.test_vizinhos_ficam_em_ordem_alfabetica) ... ok
test_caminhos_alternativos (test_grafo.TestGrafoComBusca.test_caminhos_alternativos) ... ok
test_ciclo_nao_prende_a_busca (test_grafo.TestGrafoComBusca.test_ciclo_nao_prende_a_busca) ... ok
test_destino_inalcancavel (test_grafo.TestGrafoComBusca.test_destino_inalcancavel) ... ok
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
Ran 190 tests in 0.264s

OK
```
