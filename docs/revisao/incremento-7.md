# Incremento 7 — Integração e medição

Arquivos novos: `jogo/fase5.py`, `metricas/benchmark.py`, `metricas/resultados/` (três CSVs e `avl_evidencias.txt`), `tests/test_fase5.py`, `tests/test_integracao.py`, `tests/test_gerador.py`, `tests/test_benchmark.py`, `docs/revisao/dados-para-relatorio.md`, `docs/revisao/RESUMO.md`. Alterados: `dados/gerador.py` (`gerar_mapa`), `interface/render.py`, `interface/menu.py`, `main.py`, `tests/test_render.py`, `tests/apoio_busca.py`.

O que **não** foi feito, de propósito ou por não ser possível aqui:

- O relatório técnico não foi escrito. Só os dados estão em `dados-para-relatorio.md`.
- "Uma pessoa de fora jogando sem ajuda" (seção 11 da arquitetura) depende de uma pessoa; ficou em `pendencias.md`.

Além dos testes, joguei uma partida completa com entrada simulada: as cinco fases em sequência, os cinco selos, relatório consistente e a mensagem do Cofre de Verificação aberto. O roteiro de teclas está em `RESUMO.md`.

## dados/gerador.py — `gerar_mapa`

Gera o mapa do cenário grande com o `random.Random` recebido, em quatro passos comentados no código:

1. **Ligações.** Cada vértice novo se liga a um vértice anterior sorteado. Isso forma uma árvore, o que garante que todo local se conecta ao início. Depois entram `total_vertices // 2` ligações extras sorteadas, que criam ciclos e caminhos alternativos.
2. **Pistas.** `rng.sample` escolhe locais distintos, fora do início e do fim, para guardar P1, P2 e P3.
3. **Portas.** Toda ligação que chega ao fim exige P1; cada uma das outras pistas fecha duas ligações sorteadas.
4. **Montagem.** Cria o `Grafo` e devolve o `Mapa`.

O mapa pode sair sem solução (por exemplo, uma pista atrás da própria porta). O gerador não confere isso; quem confere é `preparar_cenario_grande`, em `jogo/fase5.py`.

| Operação | Complexidade | Por quê |
| --- | --- | --- |
| `gerar_mapa` | O(V + E) sorteios, mais O(E²) na checagem de ligação repetida | `(origem, chegada) not in ligacoes` percorre a lista; com 23 ligações é irrelevante |

Perguntas de verificação:

1. Por que ligar cada vértice novo a um anterior garante que o mapa inteiro é conexo?
2. Dê um exemplo de mapa gerado que não teria solução. Onde o código trata esse caso?
3. Por que o mesmo `rng` precisa ser usado em todos os sorteios para o mapa ser reproduzível pela seed?

## jogo/fase5.py

**Verificações.** Cinco funções, cada uma devolvendo uma `Verificacao(descricao, passou, detalhe)`:

| Função | O que confere | Como |
| --- | --- | --- |
| `verificar_lote_ordenado` | R1.1 | `primeira_inversao(ordenado, chave_auditoria)` é `None` |
| `verificar_lote_integro` | R1.2 | `verificar_integridade` da Fase 1 |
| `verificar_custodia` | custódia completa e em ordem | `triagem.venceu()` e lacres estritamente crescentes ao percorrer a `ListaDupla` |
| `verificar_caminho` | caminho válido | `percorrer` reexecuta cada passo com `aplicar` e o final está no destino |
| `verificar_pistas` | pistas exigidas presentes | junta as portas das arestas atravessadas e confere que cada pista está no estado final |

**`AuditoriaFinal`** guarda o lote (gerado pela seed escolhida), a `Triagem`, a `ExploracaoDoMapa` e o caminho final. `ordenar` é a etapa 1. `registrar_caminho_manual` guarda o caminho que o jogador percorreu e roda a BFS para comparar o custo dele com o mínimo (`ValidacaoDoCaminho.movimentos_a_mais`). `pedir_caminho_ao_solver` roda a busca escolhida e guarda o caminho dela. `relatorio()` aplica as cinco verificações e devolve um `RelatorioDeEncerramento`, cuja propriedade `consistente` só é verdadeira se todas passaram.

**`preparar_cenario_grande(seed)`** cria o `random.Random(seed)` e chama `gerar_mapa` até a BFS encontrar um caminho.

**`comparar_buscas(cenarios)`** roda BFS, DFS recursiva e DFS iterativa em cada cenário, cada uma com uma AVL nova, monta uma `LinhaDeComparacao` por execução e ordena a tabela com o `merge_sort` próprio pela chave `(estados expandidos, cenário, busca)`. É o uso de ordenação fora da Fase 1 pedido na seção 9.3 do enunciado.

**`limite_de_estados(mapa)`** calcula vértices × 2^pistas × (energia + 1).

| Operação | Complexidade | Por quê |
| --- | --- | --- |
| verificações do lote | O(n) | um percurso do vetor |
| `verificar_custodia` | O(n) | um percurso da lista |
| `verificar_caminho`, `verificar_pistas` | O(passos × grau) | um `aplicar` por passo |
| `relatorio` | soma das cinco verificações | |
| `registrar_caminho_manual`, `pedir_caminho_ao_solver` | o custo de uma busca | O(V + E) estados, vezes O(log n) da AVL |
| `comparar_buscas` | 3 buscas por cenário, mais O(k log k) do Merge Sort | k = número de linhas (6) |
| `limite_de_estados` | O(V) | conta os vértices com pista |

Perguntas de verificação:

1. O que faz o relatório dizer "inconsistente"? Mostre no código que nenhuma linha do relatório é texto fixo.
2. Por que a BFS serve para dizer se o caminho manual do jogador é mínimo, e em que condição essa conclusão deixaria de valer?
3. No cenário grande, a BFS expande 224 estados e a DFS 198, mas o caminho da DFS custa 12 e o da BFS custa 8. Explique os dois números.

## interface (acréscimos)

- `render.desenhar_arvore_de_busca(resultado)`: monta, a partir de `arvore` (filho → pai), a lista de filhos de cada estado e imprime um estado por linha, recuado pela profundidade. Os estados de `barrados` aparecem sob o pai que os gerou, marcados `(repetido)`; os do caminho levam `*`.
- `render.desenhar_relatorio` e `render.tabela_comparacao`: texto do relatório de encerramento e da tabela BFS × DFS.
- `menu.jogar_fase5`: menu com as etapas da auditoria. As telas das Fases 1 a 3 foram reorganizadas em três funções reutilizadas pela Fase 5: `mostrar_ordenacao`, `laco_da_triagem` e `laco_do_mapa`. As regras continuam todas em `jogo/`.
- A tela Resultados passou a mostrar se o Cofre de Verificação está aberto.

Perguntas de verificação:

1. Como `desenhar_arvore_de_busca` descobre os filhos de um estado, se `arvore` guarda só o pai de cada um?
2. Por que a árvore de busca da BFS tem mais linhas `(repetido)` do que a da DFS no mesmo mapa?
3. `laco_da_triagem` é usado na Fase 2 e na Fase 5. O que garante que as duas fases aplicam as mesmas regras?

## metricas/benchmark.py

`python -m metricas.benchmark [seed]` roda três experimentos e grava em `metricas/resultados/`:

- **`medir_ordenacao`** → `ordenacao.csv`. Para n = 100, 1.000 e 5.000 e para as entradas aleatória, ordenada e inversa, roda cada sort 5 vezes em cópias da mesma entrada. Comparações e movimentações são as mesmas em toda repetição; o tempo é a mediana.
- **`medir_busca`** → `busca.csv`. BFS e as duas DFS nos dois cenários, com a AVL e com `SemControle`: estados expandidos, repetidos barrados, maior fronteira, movimentos, custo e tempo.
- **`medir_avl`** → `avl.csv`. Altura final e contagem de cada rotação na AVL de visitados de cada busca e em inserções de inteiros em ordem crescente, decrescente e aleatória, com o limite 1,44·log₂(n + 2) ao lado.
- **`evidencias_avl`** → `avl_evidencias.txt`. A árvore antes e depois de cada um dos quatro casos de rotação, uma busca por chave existente, uma por inexistente e uma duplicata recusada.

`descrever_ambiente` monta as linhas de cabeçalho (processador, núcleos, memória, sistema, Python, data, seed, repetições) e `gravar_csv` as escreve como comentários `# ...` antes dos dados. `mediana` ordena os tempos com o `merge_sort` próprio. A execução completa leva cerca de 50 segundos nesta máquina, quase tudo no Bubble Sort com 5.000 registros.

| Operação | Complexidade |
| --- | --- |
| `medir_ordenacao` | dominada pelo Bubble Sort: O(n²) por execução, 5 repetições, 3 entradas |
| `medir_busca`, `medir_avl` | o custo das buscas e de n inserções O(log n) |
| `mediana` | O(k log k) para k repetições |

Perguntas de verificação:

1. Por que o tempo registrado é a mediana de 5 execuções e não a média ou uma execução só?
2. Por que comparações e movimentações não precisam de repetição, mas o tempo precisa?
3. Na tabela da AVL, inserir 5.000 chaves em ordem crescente dá altura 13 e só rotações RR. Por que só RR, e qual seria a altura sem balanceamento?

## Saída do unittest

`python -m unittest discover -s tests -v`

```
test_altura_guardada_e_a_altura_real (test_avl.TestBalanceamento.test_altura_guardada_e_a_altura_real) ... ok
test_chaves_em_ordem_crescente_nao_degeneram_em_lista (test_avl.TestBalanceamento.test_chaves_em_ordem_crescente_nao_degeneram_em_lista) ... ok
test_chaves_em_ordem_decrescente_tambem_ficam_balanceadas (test_avl.TestBalanceamento.test_chaves_em_ordem_decrescente_tambem_ficam_balanceadas) ... ok
test_fb_de_todo_no_fica_entre_menos_um_e_um_apos_mil_insercoes (test_avl.TestBalanceamento.test_fb_de_todo_no_fica_entre_menos_um_e_um_apos_mil_insercoes) ... ok
test_propriedades_valem_depois_de_cada_insercao (test_avl.TestBalanceamento.test_propriedades_valem_depois_de_cada_insercao)
Depois de cada inserção: em_ordem ordenado e altura <= 1,44 * log2(n + 2). ... ok
test_arvore_vazia (test_avl.TestBasico.test_arvore_vazia) ... ok
test_busca_existente_e_inexistente (test_avl.TestBasico.test_busca_existente_e_inexistente) ... ok
test_chave_duplicada_e_recusada (test_avl.TestBasico.test_chave_duplicada_e_recusada) ... ok
test_em_ordem_devolve_as_chaves_ordenadas (test_avl.TestBasico.test_em_ordem_devolve_as_chaves_ordenadas) ... ok
test_uma_chave (test_avl.TestBasico.test_uma_chave) ... ok
test_busca_por_chave_de_estado (test_avl.TestChavesDeEstado.test_busca_por_chave_de_estado) ... ok
test_estado_equivalente_e_recusado_como_duplicata (test_avl.TestChavesDeEstado.test_estado_equivalente_e_recusado_como_duplicata) ... ok
test_mesma_posicao_com_energia_diferente_sao_duas_chaves (test_avl.TestChavesDeEstado.test_mesma_posicao_com_energia_diferente_sao_duas_chaves) ... ok
test_mesma_posicao_com_pistas_diferentes_sao_duas_chaves (test_avl.TestChavesDeEstado.test_mesma_posicao_com_pistas_diferentes_sao_duas_chaves) ... ok
test_antes_da_terceira_insercao_nao_ha_rotacao (test_avl.TestRotacoes.test_antes_da_terceira_insercao_nao_ha_rotacao) ... ok
test_desenho_mostra_altura_e_fator_de_cada_no (test_avl.TestRotacoes.test_desenho_mostra_altura_e_fator_de_cada_no) ... ok
test_direita_direita_rotacao_simples_a_esquerda (test_avl.TestRotacoes.test_direita_direita_rotacao_simples_a_esquerda) ... ok
test_direita_esquerda_rotacao_dupla (test_avl.TestRotacoes.test_direita_esquerda_rotacao_dupla) ... ok
test_esquerda_direita_rotacao_dupla (test_avl.TestRotacoes.test_esquerda_direita_rotacao_dupla) ... ok
test_esquerda_esquerda_rotacao_simples_a_direita (test_avl.TestRotacoes.test_esquerda_esquerda_rotacao_simples_a_direita) ... ok
test_rotacao_no_meio_da_arvore_religa_o_pai (test_avl.TestRotacoes.test_rotacao_no_meio_da_arvore_religa_o_pai) ... ok
test_executar_grava_os_tres_csv_e_as_evidencias (test_benchmark.TestArquivos.test_executar_grava_os_tres_csv_e_as_evidencias) ... ok
test_texto_traz_os_quatro_casos_e_as_buscas (test_benchmark.TestEvidenciasDaAvl.test_texto_traz_os_quatro_casos_e_as_buscas) ... ok
test_nao_altera_a_lista_recebida (test_benchmark.TestMediana.test_nao_altera_a_lista_recebida) ... ok
test_quantidade_impar (test_benchmark.TestMediana.test_quantidade_impar) ... ok
test_quantidade_par (test_benchmark.TestMediana.test_quantidade_par) ... ok
test_um_valor (test_benchmark.TestMediana.test_um_valor) ... ok
test_avl_com_chaves_crescentes_so_faz_rotacao_rr (test_benchmark.TestMedicoes.test_avl_com_chaves_crescentes_so_faz_rotacao_rr) ... ok
test_avl_fica_abaixo_do_limite_teorico (test_benchmark.TestMedicoes.test_avl_fica_abaixo_do_limite_teorico) ... ok
test_bubble_em_entrada_inversa_faz_todas_as_comparacoes (test_benchmark.TestMedicoes.test_bubble_em_entrada_inversa_faz_todas_as_comparacoes) ... ok
test_bubble_em_entrada_ordenada_faz_n_menos_um_comparacoes (test_benchmark.TestMedicoes.test_bubble_em_entrada_ordenada_faz_n_menos_um_comparacoes) ... ok
test_busca_mede_dois_cenarios_tres_buscas_com_e_sem_controle (test_benchmark.TestMedicoes.test_busca_mede_dois_cenarios_tres_buscas_com_e_sem_controle) ... ok
test_ordenacao_reproduz_os_contadores_com_a_mesma_seed (test_benchmark.TestMedicoes.test_ordenacao_reproduz_os_contadores_com_a_mesma_seed) ... ok
test_ordenacao_tem_uma_linha_por_algoritmo_entrada_e_tamanho (test_benchmark.TestMedicoes.test_ordenacao_tem_uma_linha_por_algoritmo_entrada_e_tamanho) ... ok
test_sem_controle_de_visitados_sempre_expande_mais (test_benchmark.TestMedicoes.test_sem_controle_de_visitados_sempre_expande_mais) ... ok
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
test_a_avl_termina_com_uma_chave_por_estado_expandido (test_busca.TestControleDeVisitados.test_a_avl_termina_com_uma_chave_por_estado_expandido) ... ok
test_avl_ja_preenchida_barra_o_estado_inicial (test_busca.TestControleDeVisitados.test_avl_ja_preenchida_barra_o_estado_inicial) ... ok
test_nenhum_estado_e_expandido_duas_vezes (test_busca.TestControleDeVisitados.test_nenhum_estado_e_expandido_duas_vezes) ... ok
test_sem_controle_aceita_chave_repetida (test_busca.TestControleDeVisitados.test_sem_controle_aceita_chave_repetida) ... ok
test_sem_controle_expande_estados_repetidos (test_busca.TestControleDeVisitados.test_sem_controle_expande_estados_repetidos) ... ok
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
test_a_resposta_errada_nao_muda_o_que_a_avl_faz (test_fase4.TestCofre.test_a_resposta_errada_nao_muda_o_que_a_avl_faz) ... ok
test_estados_diferentes_geram_duas_insercoes_aceitas (test_fase4.TestCofre.test_estados_diferentes_geram_duas_insercoes_aceitas) ... ok
test_estados_iguais_tem_a_segunda_insercao_recusada (test_fase4.TestCofre.test_estados_iguais_tem_a_segunda_insercao_recusada) ... ok
test_fase_nova_comeca_do_primeiro_par (test_fase4.TestCofre.test_fase_nova_comeca_do_primeiro_par) ... ok
test_respostas_certas_dao_o_selo (test_fase4.TestCofre.test_respostas_certas_dao_o_selo) ... ok
test_um_erro_impede_o_selo (test_fase4.TestCofre.test_um_erro_impede_o_selo) ... ok
test_aponta_cada_campo_diferente (test_fase4.TestExplicacao.test_aponta_cada_campo_diferente) ... ok
test_aponta_varios_campos_de_uma_vez (test_fase4.TestExplicacao.test_aponta_varios_campos_de_uma_vez) ... ok
test_estados_iguais (test_fase4.TestExplicacao.test_estados_iguais) ... ok
test_par_1_mesmo_vertice_com_e_sem_a_pista_aut (test_fase4.TestPares.test_par_1_mesmo_vertice_com_e_sem_a_pista_aut) ... ok
test_par_2_mesmo_vertice_com_energias_diferentes (test_fase4.TestPares.test_par_2_mesmo_vertice_com_energias_diferentes) ... ok
test_par_3_caminhos_diferentes_levam_ao_mesmo_estado (test_fase4.TestPares.test_par_3_caminhos_diferentes_levam_ao_mesmo_estado) ... ok
test_sao_tres_pares (test_fase4.TestPares.test_sao_tres_pares) ... ok
test_auditoria_nova_tem_tudo_pendente (test_fase5.TestAuditoria.test_auditoria_nova_tem_tudo_pendente) ... ok
test_caminho_pedido_ao_solver_fica_registrado (test_fase5.TestAuditoria.test_caminho_pedido_ao_solver_fica_registrado) ... ok
test_criterio_errado_deixa_o_lote_recusado (test_fase5.TestAuditoria.test_criterio_errado_deixa_o_lote_recusado) ... ok
test_lote_da_auditoria_vem_da_seed_escolhida (test_fase5.TestAuditoria.test_lote_da_auditoria_vem_da_seed_escolhida) ... ok
test_validacao_do_caminho_manual_mais_longo (test_fase5.TestAuditoria.test_validacao_do_caminho_manual_mais_longo) ... ok
test_validacao_do_caminho_manual_minimo (test_fase5.TestAuditoria.test_validacao_do_caminho_manual_minimo) ... ok
test_cenario_e_maior_que_o_mapa_de_veridia (test_fase5.TestCenarioGrande.test_cenario_e_maior_que_o_mapa_de_veridia) ... ok
test_cenario_sempre_tem_solucao (test_fase5.TestCenarioGrande.test_cenario_sempre_tem_solucao) ... ok
test_mesma_seed_gera_o_mesmo_mapa (test_fase5.TestCenarioGrande.test_mesma_seed_gera_o_mesmo_mapa) ... ok
test_bfs_nunca_custa_mais_que_a_dfs (test_fase5.TestComparacao.test_bfs_nunca_custa_mais_que_a_dfs) ... ok
test_linha_traz_a_altura_da_avl (test_fase5.TestComparacao.test_linha_traz_a_altura_da_avl) ... ok
test_linhas_do_cenario_pequeno_batem_com_os_cenarios_da_arquitetura (test_fase5.TestComparacao.test_linhas_do_cenario_pequeno_batem_com_os_cenarios_da_arquitetura) ... ok
test_tabela_sai_ordenada_por_estados_expandidos (test_fase5.TestComparacao.test_tabela_sai_ordenada_por_estados_expandidos) ... ok
test_tem_tres_buscas_por_cenario (test_fase5.TestComparacao.test_tem_tres_buscas_por_cenario) ... ok
test_cada_pista_dobra_o_limite (test_fase5.TestLimiteDeEstados.test_cada_pista_dobra_o_limite) ... ok
test_mapa_de_veridia (test_fase5.TestLimiteDeEstados.test_mapa_de_veridia) ... ok
test_triagem_concluida_passa (test_fase5.TestVerificacaoDaCustodia.test_triagem_concluida_passa) ... ok
test_triagem_incompleta_falha (test_fase5.TestVerificacaoDaCustodia.test_triagem_incompleta_falha) ... ok
test_caminho_que_nao_chega_ao_destino_falha (test_fase5.TestVerificacoesDoCaminho.test_caminho_que_nao_chega_ao_destino_falha) ... ok
test_caminho_que_viola_uma_porta_falha_com_o_motivo (test_fase5.TestVerificacoesDoCaminho.test_caminho_que_viola_uma_porta_falha_com_o_motivo) ... ok
test_caminho_sem_energia_suficiente_falha (test_fase5.TestVerificacoesDoCaminho.test_caminho_sem_energia_suficiente_falha) ... ok
test_caminho_valido_passa (test_fase5.TestVerificacoesDoCaminho.test_caminho_valido_passa) ... ok
test_pistas_das_portas_atravessadas (test_fase5.TestVerificacoesDoCaminho.test_pistas_das_portas_atravessadas) ... ok
test_pistas_em_caminho_invalido_falha (test_fase5.TestVerificacoesDoCaminho.test_pistas_em_caminho_invalido_falha) ... ok
test_pistas_em_caminho_sem_portas (test_fase5.TestVerificacoesDoCaminho.test_pistas_em_caminho_sem_portas) ... ok
test_sem_caminho_registrado_falha (test_fase5.TestVerificacoesDoCaminho.test_sem_caminho_registrado_falha) ... ok
test_integridade_falha_com_registro_perdido_ou_duplicado (test_fase5.TestVerificacoesDoLote.test_integridade_falha_com_registro_perdido_ou_duplicado) ... ok
test_integridade_passa_com_os_mesmos_registros (test_fase5.TestVerificacoesDoLote.test_integridade_passa_com_os_mesmos_registros) ... ok
test_lote_em_ordem_passa (test_fase5.TestVerificacoesDoLote.test_lote_em_ordem_passa) ... ok
test_lote_embaralhado_falha_e_diz_a_posicao (test_fase5.TestVerificacoesDoLote.test_lote_embaralhado_falha_e_diz_a_posicao) ... ok
test_lote_nao_ordenado_ainda_falha (test_fase5.TestVerificacoesDoLote.test_lote_nao_ordenado_ainda_falha) ... ok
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
test_mesma_seed_gera_o_mesmo_mapa (test_gerador.TestGerarMapa.test_mesma_seed_gera_o_mesmo_mapa) ... ok
test_parametros_invalidos (test_gerador.TestGerarMapa.test_parametros_invalidos) ... ok
test_seeds_diferentes_geram_mapas_diferentes (test_gerador.TestGerarMapa.test_seeds_diferentes_geram_mapas_diferentes) ... ok
test_sem_contar_as_portas_todo_local_se_liga_ao_inicio (test_gerador.TestGerarMapa.test_sem_contar_as_portas_todo_local_se_liga_ao_inicio) ... ok
test_tamanho_escolhido (test_gerador.TestGerarMapa.test_tamanho_escolhido) ... ok
test_tamanho_padrao (test_gerador.TestGerarMapa.test_tamanho_padrao) ... ok
test_tem_tres_pistas_fora_do_inicio_e_do_fim (test_gerador.TestGerarMapa.test_tem_tres_pistas_fora_do_inicio_e_do_fim) ... ok
test_toda_ligacao_que_chega_ao_fim_exige_a_primeira_pista (test_gerador.TestGerarMapa.test_toda_ligacao_que_chega_ao_fim_exige_a_primeira_pista) ... ok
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
test_lote_ordenado_pelo_criterio_errado_deixa_a_trilha_inconsistente (test_integracao.TestAuditoriaCompleta.test_lote_ordenado_pelo_criterio_errado_deixa_a_trilha_inconsistente) ... ok
test_partida_com_o_solver_gera_relatorio_consistente (test_integracao.TestAuditoriaCompleta.test_partida_com_o_solver_gera_relatorio_consistente) ... ok
test_partida_manual_completa_gera_relatorio_consistente (test_integracao.TestAuditoriaCompleta.test_partida_manual_completa_gera_relatorio_consistente) ... ok
test_refazer_a_etapa_que_falhou_conserta_o_relatorio (test_integracao.TestAuditoriaCompleta.test_refazer_a_etapa_que_falhou_conserta_o_relatorio) ... ok
test_uma_etapa_faltando_deixa_a_trilha_inconsistente (test_integracao.TestAuditoriaCompleta.test_uma_etapa_faltando_deixa_a_trilha_inconsistente) ... ok
test_caminho_do_solver_refeito_a_mao_no_cenario_grande (test_integracao.TestSolverEManual.test_caminho_do_solver_refeito_a_mao_no_cenario_grande) ... ok
test_caminho_do_solver_refeito_a_mao_no_mapa_de_veridia (test_integracao.TestSolverEManual.test_caminho_do_solver_refeito_a_mao_no_mapa_de_veridia) ... ok
test_jogada_que_o_manual_recusa_o_solver_nunca_usa (test_integracao.TestSolverEManual.test_jogada_que_o_manual_recusa_o_solver_nunca_usa) ... ok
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
test_energia_3_nao_tem_solucao (test_regras.TestCenariosDoSolver.test_energia_3_nao_tem_solucao) ... ok
test_energia_4_bfs_e_dfs (test_regras.TestCenariosDoSolver.test_energia_4_bfs_e_dfs) ... ok
test_energia_6_bfs (test_regras.TestCenariosDoSolver.test_energia_6_bfs) ... ok
test_energia_6_dfs_iterativa_repete_a_recursiva (test_regras.TestCenariosDoSolver.test_energia_6_dfs_iterativa_repete_a_recursiva) ... ok
test_energia_6_dfs_recursiva (test_regras.TestCenariosDoSolver.test_energia_6_dfs_recursiva) ... ok
test_mapa_variante_sem_a_pista_seq (test_regras.TestCenariosDoSolver.test_mapa_variante_sem_a_pista_seq) ... ok
test_solver_nunca_aceita_caminho_que_viola_as_portas (test_regras.TestCenariosDoSolver.test_solver_nunca_aceita_caminho_que_viola_as_portas) ... ok
test_todo_caminho_do_solver_e_aceito_por_aplicar (test_regras.TestCenariosDoSolver.test_todo_caminho_do_solver_e_aceito_por_aplicar) ... ok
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
test_caminho_de_um_vertice_e_o_estado_inicial (test_regras.TestPercorrerCaminho.test_caminho_de_um_vertice_e_o_estado_inicial) ... ok
test_recusa_caminho_que_viola_uma_porta (test_regras.TestPercorrerCaminho.test_recusa_caminho_que_viola_uma_porta) ... ok
test_recusa_caminho_vazio_ou_que_nao_comeca_no_inicio (test_regras.TestPercorrerCaminho.test_recusa_caminho_vazio_ou_que_nao_comeca_no_inicio) ... ok
test_reexecuta_o_caminho_e_devolve_o_estado_final (test_regras.TestPercorrerCaminho.test_reexecuta_o_caminho_e_devolve_o_estado_final) ... ok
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
test_avl_guarda_uma_chave_por_estado_expandido (test_regras.TestSolverEAVL.test_avl_guarda_uma_chave_por_estado_expandido) ... ok
test_espaco_de_estados_com_energia_6 (test_regras.TestSolverEAVL.test_espaco_de_estados_com_energia_6)
66 estados alcançáveis; 42 distintos gerados pela BFS até achar o objetivo. ... ok
test_modo_manual_avisa_configuracao_repetida (test_regras.TestSolverEAVL.test_modo_manual_avisa_configuracao_repetida) ... ok
test_modo_manual_nao_confunde_mesma_posicao_com_energia_diferente (test_regras.TestSolverEAVL.test_modo_manual_nao_confunde_mesma_posicao_com_energia_diferente) ... ok
test_reiniciar_mantem_a_memoria_de_configuracoes (test_regras.TestSolverEAVL.test_reiniciar_mantem_a_memoria_de_configuracoes) ... ok
test_repetidos_sao_barrados_e_contados (test_regras.TestSolverEAVL.test_repetidos_sao_barrados_e_contados) ... ok
test_sem_controle_de_visitados_o_solver_expande_mais (test_regras.TestSolverEAVL.test_sem_controle_de_visitados_o_solver_expande_mais) ... ok
test_desenhar_nao_altera_a_estrutura (test_render.TestEstruturasLineares.test_desenhar_nao_altera_a_estrutura) ... ok
test_estruturas_vazias (test_render.TestEstruturasLineares.test_estruturas_vazias) ... ok
test_fila_aparece_da_frente_para_o_fim (test_render.TestEstruturasLineares.test_fila_aparece_da_frente_para_o_fim) ... ok
test_formatador_e_aplicado_a_cada_item (test_render.TestEstruturasLineares.test_formatador_e_aplicado_a_cada_item) ... ok
test_lista_aparece_nos_dois_sentidos (test_render.TestEstruturasLineares.test_lista_aparece_nos_dois_sentidos) ... ok
test_pilha_aparece_do_topo_para_a_base (test_render.TestEstruturasLineares.test_pilha_aparece_do_topo_para_a_base) ... ok
test_arvore_de_busca_recuada_por_profundidade (test_render.TestFase5.test_arvore_de_busca_recuada_por_profundidade) ... ok
test_arvore_de_busca_vazia (test_render.TestFase5.test_arvore_de_busca_vazia) ... ok
test_arvore_marca_o_caminho_com_asterisco (test_render.TestFase5.test_arvore_marca_o_caminho_com_asterisco) ... ok
test_arvore_marca_os_repetidos_sob_o_pai_que_os_gerou (test_render.TestFase5.test_arvore_marca_os_repetidos_sob_o_pai_que_os_gerou) ... ok
test_arvore_sem_solucao_nao_marca_caminho (test_render.TestFase5.test_arvore_sem_solucao_nao_marca_caminho) ... ok
test_relatorio_consistente (test_render.TestFase5.test_relatorio_consistente) ... ok
test_relatorio_inconsistente (test_render.TestFase5.test_relatorio_inconsistente) ... ok
test_tabela_de_comparacao (test_render.TestFase5.test_tabela_de_comparacao) ... ok
test_estado_mostra_os_quatro_campos (test_render.TestMapa.test_estado_mostra_os_quatro_campos) ... ok
test_mapa_lista_os_nove_locais_com_marcas (test_render.TestMapa.test_mapa_lista_os_nove_locais_com_marcas) ... ok
test_mapa_mostra_onde_ha_pista_e_quando_foi_coletada (test_render.TestMapa.test_mapa_mostra_onde_ha_pista_e_quando_foi_coletada) ... ok
test_trilha (test_render.TestMapa.test_trilha) ... ok
test_ordem_de_visita_quebra_em_linhas (test_render.TestSolver.test_ordem_de_visita_quebra_em_linhas) ... ok
test_resultado_da_busca_mostra_caminho_e_contadores (test_render.TestSolver.test_resultado_da_busca_mostra_caminho_e_contadores) ... ok
test_resultado_sem_caminho (test_render.TestSolver.test_resultado_sem_caminho) ... ok
test_resumo_da_avl (test_render.TestSolver.test_resumo_da_avl) ... ok
test_rotulo_curto_da_chave (test_render.TestSolver.test_rotulo_curto_da_chave) ... ok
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
Ran 373 tests in 1.173s

OK
```
