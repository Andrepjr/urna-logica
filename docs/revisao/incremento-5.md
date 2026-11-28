# Incremento 5 — Estado e regras do mapa

Arquivos novos: `modelo/estado.py`, `jogo/regras_mapa.py`, `jogo/fase3.py`, `tests/test_estado.py`, `tests/test_regras.py`. Alterados: `modelo/grafo.py` (nome e pista por vértice, classe `Mapa`), `dados/carregador.py` (`carregar_mapa`, `montar_mapa`), `interface/render.py` e `interface/menu.py` (tela da Fase 3), `tests/test_render.py`.

Além dos testes, joguei a Fase 3 com entrada simulada: A→C aceito, C→E recusado com "Bloqueado: a passagem para E exige a pista SEQ", desfazer, depois A-B-D-E-F com as duas pistas coletadas e o Selo 3.

Os cenários da seção 7 que dependem do solver (25, 18 e 17 estados expandidos) entram em `test_regras.py` no Incremento 6, junto com a AVL. Os que só dependem das regras já estão testados aqui: forçar A-C-E sem SEQ, a rota A-B-D-E-F, a alternativa por H e I, e a variante sem a pista SEQ.

## modelo/estado.py

`Estado` é um `dataclass(frozen=True)` com `posicao`, `pistas`, `portas` e `energia`. `chave()` devolve `(posicao, tupla ordenada das pistas, tupla ordenada das portas, energia)`. As tuplas ordenadas fazem dois conjuntos iguais darem sempre a mesma chave, e tuplas do Python já se comparam campo a campo, que é o que a AVL vai precisar.

| Operação | Complexidade | Por quê |
| --- | --- | --- |
| `chave` | O(p log p) | ordena as p pistas e portas; p é no máximo um punhado |

Perguntas de verificação:

1. Por que estar em D com a pista AUT e estar em D sem ela precisam de chaves diferentes?
2. O que daria errado na AVL se a chave usasse `tuple(self.pistas)` sem ordenar?
3. Por que a energia faz parte da chave, e que efeito isso tem no número de estados?

## modelo/grafo.py (acréscimos) e dados/carregador.py

Cada vértice passou a guardar `nome` e `pista`, consultados por `Grafo.nome` e `Grafo.pista` em O(1). `Mapa` é um `dataclass(frozen=True)` que junta o grafo com início, destino e energia inicial.

`carregar_mapa` lê `dados/mapa_veridia.json` e chama `montar_mapa`, que cria os vértices e as arestas. `montar_mapa` recebe o dicionário já lido, o que permite aos testes montar variantes do mapa sem criar arquivos.

| Operação | Complexidade |
| --- | --- |
| `carregar_mapa`, `montar_mapa` | O(V + E) |

Perguntas de verificação:

1. Por que a pista é um dado do vértice e a porta é um dado da aresta?
2. O que você mudaria no JSON, e só nele, para criar um mapa em que a pista SEQ não existe?
3. Por que `Mapa` é separado de `Grafo`, em vez de início e destino serem atributos do grafo?

## jogo/regras_mapa.py

É a única porta de entrada das regras do mapa.

- `estado_inicial(mapa)`: no início, sem pistas, com a energia cheia.
- `explicar_bloqueio(estado, destino, grafo)`: testa, nesta ordem, se o destino existe, se há aresta, se a energia cobre o custo e se a pista da porta já foi coletada. Devolve o motivo, ou `""` se o movimento é permitido. É a regra R3.1 escrita uma vez só.
- `acoes_validas(estado, grafo)`: percorre os vizinhos da posição e devolve uma `Acao` para cada um que `explicar_bloqueio` libera.
- `aplicar(estado, acao, grafo)`: chama `explicar_bloqueio`; se há motivo, levanta `MovimentoInvalidoError` com ele. Senão devolve um `Estado` novo com a posição trocada, a energia descontada e, se o destino guarda uma pista ainda não coletada, a pista em `pistas` e as portas dela em `portas` (R3.2).
- `portas_da_pista(pista, grafo)`: lista as arestas com aquela porta, no formato `"C-E"`.

Como `Estado` é imutável, `aplicar` nunca altera o estado recebido: uma jogada recusada não tem como corromper nada.

| Operação | Complexidade | Por quê |
| --- | --- | --- |
| `estado_inicial` | O(1) | |
| `explicar_bloqueio` | O(grau) | `grafo.aresta` percorre a lista do vértice |
| `acoes_validas` | O(grau²) no pior caso | um `explicar_bloqueio` por vizinho; o grau máximo aqui é 4 |
| `aplicar` | O(grau), ou O(V + E) quando coleta pista | `portas_da_pista` percorre todas as arestas |
| `portas_da_pista` | O(V + E) | percorre todas as listas de adjacência |

Perguntas de verificação:

1. Onde está escrita a regra "a passagem para E exige a pista SEQ"? Em quantos lugares do código ela aparece?
2. Por que `acoes_validas` e `aplicar` usam a mesma `explicar_bloqueio`, e o que poderia dar errado se cada uma tivesse o seu próprio `if`?
3. Em `portas_da_pista`, para que serve a condição `vertice < aresta.destino`?

## jogo/fase3.py

`ExploracaoDoMapa` é o modo manual. Guarda o `estado` atual, a `trilha` de posições (uma `ListaDupla`) e `_anteriores`, uma `Pilha` de estados.

- `mover(destino)` chama `aplicar`. Se vier `MovimentoInvalidoError`, devolve `(False, motivo)` sem tocar em nada. Se o movimento vale, empilha o estado antigo, troca o estado e acrescenta a posição à trilha.
- `desfazer()` desempilha o estado anterior e remove o fim da trilha. Não há o que "calcular de volta": o estado antigo inteiro estava guardado.
- `chegou()` é a regra R3.5; `sem_saida()` é não ter chegado e `acoes_validas` estar vazia.

| Operação | Complexidade | Por quê |
| --- | --- | --- |
| `mover` | a de `aplicar` | mais um `push` e um `inserir_fim`, ambos O(1) |
| `desfazer`, `reiniciar`, `chegou`, `custo` | O(1) | `pop` e `remover_fim` |
| `sem_saida` | a de `acoes_validas` | |
| `caminho` | O(n) | copia a trilha para uma lista |

Perguntas de verificação:

1. Por que o desfazer do mapa é só um `pop`, enquanto o da triagem precisa reexecutar o histórico?
2. Em `mover`, por que o estado antigo é empilhado só depois de `aplicar` dar certo?
3. Como você mostraria que o modo manual e o solver usam as mesmas regras?

## interface (acréscimos)

`render.desenhar_mapa` lista cada local com suas conexões, as portas e a situação da pista; `desenhar_estado` mostra os quatro campos do estado, aproveitando que `chave()` já traz pistas e portas ordenadas. `menu.jogar_fase3` oferece todos os vizinhos, inclusive os bloqueados, para que tentar um movimento inválido mostre o motivo.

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
test_chave_nao_depende_da_ordem_em_que_as_pistas_entraram (test_estado.TestEstado.test_chave_nao_depende_da_ordem_em_que_as_pistas_entraram) ... ok
test_chave_tem_os_quatro_campos (test_estado.TestEstado.test_chave_tem_os_quatro_campos) ... ok
test_chaves_sao_comparaveis_entre_si (test_estado.TestEstado.test_chaves_sao_comparaveis_entre_si) ... ok
test_estado_e_imutavel (test_estado.TestEstado.test_estado_e_imutavel) ... ok
test_estados_iguais_tem_a_mesma_chave (test_estado.TestEstado.test_estados_iguais_tem_a_mesma_chave) ... ok
test_mesma_posicao_com_energia_diferente_da_chaves_diferentes (test_estado.TestEstado.test_mesma_posicao_com_energia_diferente_da_chaves_diferentes) ... ok
test_mesma_posicao_com_pistas_diferentes_da_chaves_diferentes (test_estado.TestEstado.test_mesma_posicao_com_pistas_diferentes_da_chaves_diferentes) ... ok
test_mesma_posicao_com_portas_diferentes_da_chaves_diferentes (test_estado.TestEstado.test_mesma_posicao_com_portas_diferentes_da_chaves_diferentes) ... ok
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
test_caminho_mais_curto_em_arestas_e_invalido (test_regras.TestCaminhos.test_caminho_mais_curto_em_arestas_e_invalido) ... ok
test_rota_alternativa_por_h_e_i (test_regras.TestCaminhos.test_rota_alternativa_por_h_e_i) ... ok
test_rota_valida_mais_curta_chega_com_as_duas_pistas (test_regras.TestCaminhos.test_rota_valida_mais_curta_chega_com_as_duas_pistas) ... ok
test_variante_sem_seq_so_chega_por_h_e_i (test_regras.TestCaminhos.test_variante_sem_seq_so_chega_por_h_e_i) ... ok
test_chegar_ao_destino_sem_energia_nao_e_beco (test_regras.TestExploracaoManual.test_chegar_ao_destino_sem_energia_nao_e_beco) ... ok
test_comeca_no_inicio (test_regras.TestExploracaoManual.test_comeca_no_inicio) ... ok
test_conclusao_ao_chegar_em_f (test_regras.TestExploracaoManual.test_conclusao_ao_chegar_em_f) ... ok
test_desfazer_devolve_a_energia_e_tira_a_pista (test_regras.TestExploracaoManual.test_desfazer_devolve_a_energia_e_tira_a_pista) ... ok
test_desfazer_sem_movimentos (test_regras.TestExploracaoManual.test_desfazer_sem_movimentos) ... ok
test_desfazer_volta_um_movimento (test_regras.TestExploracaoManual.test_desfazer_volta_um_movimento) ... ok
test_mensagem_avisa_da_pista_coletada (test_regras.TestExploracaoManual.test_mensagem_avisa_da_pista_coletada) ... ok
test_movimento_aceito (test_regras.TestExploracaoManual.test_movimento_aceito) ... ok
test_movimento_recusado_nao_altera_nada (test_regras.TestExploracaoManual.test_movimento_recusado_nao_altera_nada) ... ok
test_reinicio_volta_ao_estado_inicial (test_regras.TestExploracaoManual.test_reinicio_volta_ao_estado_inicial) ... ok
test_sem_saida_quando_a_energia_acaba_fora_do_destino (test_regras.TestExploracaoManual.test_sem_saida_quando_a_energia_acaba_fora_do_destino) ... ok
test_dados_de_partida (test_regras.TestMapaDeVeridia.test_dados_de_partida) ... ok
test_mapa_dirigido_e_recusado (test_regras.TestMapaDeVeridia.test_mapa_dirigido_e_recusado) ... ok
test_pistas_ficam_em_b_e_d (test_regras.TestMapaDeVeridia.test_pistas_ficam_em_b_e_d) ... ok
test_portas_de_cada_pista (test_regras.TestMapaDeVeridia.test_portas_de_cada_pista) ... ok
test_r3_3_toda_aresta_que_chega_em_e_tem_porta_seq (test_regras.TestMapaDeVeridia.test_r3_3_toda_aresta_que_chega_em_e_tem_porta_seq) ... ok
test_r3_4_toda_aresta_que_chega_em_f_tem_porta_aut (test_regras.TestMapaDeVeridia.test_r3_4_toda_aresta_que_chega_em_f_tem_porta_aut) ... ok
test_tem_9_vertices_e_12_conexoes (test_regras.TestMapaDeVeridia.test_tem_9_vertices_e_12_conexoes) ... ok
test_acoes_validas_no_inicio (test_regras.TestRegras.test_acoes_validas_no_inicio) ... ok
test_centro_de_validacao_exige_a_pista_aut (test_regras.TestRegras.test_centro_de_validacao_exige_a_pista_aut) ... ok
test_energia_acaba_no_meio_do_caminho (test_regras.TestRegras.test_energia_acaba_no_meio_do_caminho) ... ok
test_energia_insuficiente (test_regras.TestRegras.test_energia_insuficiente) ... ok
test_estado_inicial (test_regras.TestRegras.test_estado_inicial) ... ok
test_forcar_a_c_e_sem_seq_e_recusado_e_o_estado_nao_muda (test_regras.TestRegras.test_forcar_a_c_e_sem_seq_e_recusado_e_o_estado_nao_muda) ... ok
test_jogada_invalida_para_local_inexistente (test_regras.TestRegras.test_jogada_invalida_para_local_inexistente) ... ok
test_jogada_invalida_sem_conexao (test_regras.TestRegras.test_jogada_invalida_sem_conexao) ... ok
test_jogada_valida_gasta_energia_e_muda_a_posicao (test_regras.TestRegras.test_jogada_valida_gasta_energia_e_muda_a_posicao) ... ok
test_jogada_valida_nao_altera_o_estado_de_origem (test_regras.TestRegras.test_jogada_valida_nao_altera_o_estado_de_origem) ... ok
test_movimento_permitido_nao_tem_bloqueio (test_regras.TestRegras.test_movimento_permitido_nao_tem_bloqueio) ... ok
test_o_que_acoes_validas_nao_oferece_aplicar_recusa (test_regras.TestRegras.test_o_que_acoes_validas_nao_oferece_aplicar_recusa) ... ok
test_pista_coletada_ao_entrar_no_vertice (test_regras.TestRegras.test_pista_coletada_ao_entrar_no_vertice) ... ok
test_porta_abre_depois_de_coletar_a_pista (test_regras.TestRegras.test_porta_abre_depois_de_coletar_a_pista) ... ok
test_porta_bloqueada_sem_a_pista (test_regras.TestRegras.test_porta_bloqueada_sem_a_pista) ... ok
test_toda_acao_valida_e_aceita_por_aplicar (test_regras.TestRegras.test_toda_acao_valida_e_aceita_por_aplicar)
Percorre todos os estados alcançáveis: o que acoes_validas oferece, aplicar aceita. ... ok
test_voltar_a_um_vertice_com_pista_nao_muda_as_pistas (test_regras.TestRegras.test_voltar_a_um_vertice_com_pista_nao_muda_as_pistas) ... ok
test_desenhar_nao_altera_a_estrutura (test_render.TestEstruturasLineares.test_desenhar_nao_altera_a_estrutura) ... ok
test_estruturas_vazias (test_render.TestEstruturasLineares.test_estruturas_vazias) ... ok
test_fila_aparece_da_frente_para_o_fim (test_render.TestEstruturasLineares.test_fila_aparece_da_frente_para_o_fim) ... ok
test_formatador_e_aplicado_a_cada_item (test_render.TestEstruturasLineares.test_formatador_e_aplicado_a_cada_item) ... ok
test_lista_aparece_nos_dois_sentidos (test_render.TestEstruturasLineares.test_lista_aparece_nos_dois_sentidos) ... ok
test_pilha_aparece_do_topo_para_a_base (test_render.TestEstruturasLineares.test_pilha_aparece_do_topo_para_a_base) ... ok
test_estado_mostra_os_quatro_campos (test_render.TestMapa.test_estado_mostra_os_quatro_campos) ... ok
test_mapa_lista_os_nove_locais_com_marcas (test_render.TestMapa.test_mapa_lista_os_nove_locais_com_marcas) ... ok
test_mapa_mostra_onde_ha_pista_e_quando_foi_coletada (test_render.TestMapa.test_mapa_mostra_onde_ha_pista_e_quando_foi_coletada) ... ok
test_trilha (test_render.TestMapa.test_trilha) ... ok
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
Ran 241 tests in 0.261s

OK
```
