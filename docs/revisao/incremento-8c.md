# Incremento 8c — Fases 4 e 5 na web, correção dos pares e acabamento

Alterados: `jogo/fase4.py` (a correção dos pares, única mudança permitida em `jogo/`), `tests/test_fase4.py`, `interface_web/` (`narracao.py`, `resumos.py`, `sessao.py`, `api.py`, `static/app.js`, `static/estilo.css`), os quatro arquivos de teste da interface web, `README.md`, `CLAUDE.md`, `docs/estudo/guia-de-estudo.md` (seção da Fase 4) e `docs/revisao/`.

Além dos testes, abri a página no Chrome: laboratório da AVL inserindo 10, 20, 30 (a rotação aparece e o 20 sobe para a raiz), os três pares respondidos até o Selo 4, o relatório da Fase 5 com as cinco verificações e a tabela de nove buscas, e a tela inicial com as cinco fases liberadas. Nenhum erro no console.

## A correção dos pares da Fase 4

O par antigo "em D com AUT × em D sem AUT" descrevia uma situação impossível: entrar em D sempre coleta a AUT, então "em D sem AUT" precisava ser montado à mão. Os três pares novos são todos alcançáveis andando pelo mapa, e `montar_pares` passou a calcular as seis situações só com `percorrer`:

| Par | Situação 1 | Situação 2 | O que muda | Resposta |
| --- | --- | --- | --- | --- |
| 1 | em G, vindo por A-B-G | em G, vindo por A-C-G | só a primeira tem a pista SEQ | diferentes |
| 2 | em B, vindo por A-B | em B, vindo por A-B-A-B | energia 5 e energia 3 | diferentes |
| 3 | em D, vindo por A-B-A-B-D | em D, vindo por A-B-G-B-D | nada: só o caminho | iguais |

O terminal usa a mesma `montar_pares`, então foi corrigido junto. `tests/test_fase4.py` ganhou um teste que confere que toda situação é alcançável pela trilha da própria descrição.

## Em palavras simples: o que entrou na web

**Fase 4.** A tela mostra o par da vez. A resposta chama `CofreDosEstados.responder`, o mesmo método do terminal. Os passos mostram a chave de cada situação sendo montada, a comparação das duas e a inserção na AVL do cofre; quando as chaves são iguais, a segunda é recusada como duplicata.

**Laboratório da AVL.** Uma árvore separada, de números, que não vale selo. Cada inserção chama `ArvoreAVL.inserir` de verdade, e os passos mostram a descida (menor para a esquerda, maior para a direita), a folha entrando e, quando há desequilíbrio, a árvore com o nó problemático em vermelho antes da rotação e a árvore equilibrada depois.

**Fase 5.** O botão "Emitir relatório" aplica as cinco funções de verificação de `jogo/fase5.py` ao que foi feito nas Fases 1 a 3 desta partida e roda `comparar_buscas` em três cenários de energia (4, 6 e 8). Essa jogada não é gravada linha a linha: são nove buscas de uma vez.

**Tela inicial.** As cinco fases ficam liberadas e o índice mostra os selos conquistados.

## Como o desenho da AVL é gravado

A dificuldade: durante a inserção, `self._raiz` só é atualizado no fim (`self._raiz = self._inserir(...)`). No meio da recursão, a árvore está parcialmente religada.

A solução foi escolher dois momentos em que a árvore, vista a partir da raiz, está coerente:

1. **Antes da rotação.** A regra casa com a linha `self.rotacoes["RR"] += 1` (e as outras três). Nesse ponto a folha nova já está ligada ao pai e a rotação ainda não aconteceu: o retrato mostra a árvore desequilibrada.
2. **Depois da inserção.** A regra casa com `self._raiz = self._inserir(self._raiz, chave)`, do tipo "depois": o retrato mostra a árvore final.

O retrato é feito por `narracao.serializar_avl`, que percorre os nós e monta dicionários com chave, altura, FB e filhos. Ele só lê.

Custo: serializar a árvore é O(n) por passo que traz retrato; no laboratório a árvore tem poucos nós.

## Perguntas de verificação

1. Por que o par "em D sem AUT" era impossível neste mapa, e como o teste novo garante que os três pares atuais são alcançáveis?
2. No laboratório, em que linha do código real o gravador tira o retrato da árvore desequilibrada, e por que não na linha da rotação em si?
3. A Fase 5 da web usa as mesmas verificações do terminal? Mostre onde isso é testado.
4. Por que o relatório da Fase 5 não tem passos na barra de reprodução?
5. Se o jogador erra o primeiro par, o que acontece na web e no terminal? De onde vem esse comportamento?

## Diferenças em relação ao protótipo

Nenhuma exigiu decisão de regra: em todas, a web segue o motor do jogo, que é o mesmo do terminal.

- **Resposta errada na Fase 4.** No protótipo, errar mantinha o jogador no mesmo par. No motor (`CofreDosEstados.responder`), toda resposta avança para o par seguinte e o selo exige os três acertos; quem erra reinicia a fase. A web faz como o motor.
- **Verificações da Fase 5.** O protótipo tinha quatro linhas, uma por fase, incluindo "estados reconhecidos" (Fase 4). O motor tem cinco verificações, todas sobre lote, custódia e caminho. A web mostra as cinco do motor; o Selo 4 continua contando para abrir o Cofre de Verificação.
- **Tabela BFS × DFS.** O protótipo rodava seis buscas (BFS e DFS em três energias). `comparar_buscas` roda três buscas por cenário (BFS, DFS recursiva e DFS iterativa), então a tabela tem nove linhas.
- **Árvore do cofre.** As chaves de estado são tuplas longas e não cabem nos nós do desenho. Como no protótipo, a árvore desenhada é a do laboratório.
- **Fontes.** A página usa as fontes do sistema; os arquivos de Archivo, Public Sans e JetBrains Mono não foram empacotados (alternativa prevista na seção 2 da especificação).

## Critérios de aceite (seção 10 da especificação)

| Critério | Situação |
| --- | --- |
| `python main.py --web` abre sem instalar nada e sem internet | sim; um teste confere que a página não cita endereço externo |
| as cinco fases jogáveis rendem os cinco selos | sim; `test_cinco_selos_abrem_o_cofre_de_verificacao` |
| a linha destacada é do arquivo real | sim; o servidor lê o arquivo do projeto a cada pedido de código |
| layout e comportamento equivalentes ao protótipo | conferido por mim no Chrome nas cinco fases; falta a conferência lado a lado do aluno |
| `git diff` sem alteração nas pastas protegidas, exceto a seção 7 | sim; só `jogo/fase4.py` mudou |
| suíte verde com os quatro arquivos novos | sim |

## Saída do unittest

`python -m unittest discover -s tests -v`

```
test_estado_inicial (test_api.TestCofre.test_estado_inicial) ... ok
test_laboratorio_insere_e_registra_a_rotacao (test_api.TestCofre.test_laboratorio_insere_e_registra_a_rotacao) ... ok
test_laboratorio_nao_da_selo_nem_muda_os_pares (test_api.TestCofre.test_laboratorio_nao_da_selo_nem_muda_os_pares) ... ok
test_pedidos_malformados (test_api.TestCofre.test_pedidos_malformados) ... ok
test_resposta_errada_devolve_ok_false_e_impede_o_selo (test_api.TestCofre.test_resposta_errada_devolve_ok_false_e_impede_o_selo) ... ok
test_respostas_certas_dao_o_selo_4 (test_api.TestCofre.test_respostas_certas_dao_o_selo_4) ... ok
test_estado_inicial (test_api.TestEstadoDoJogo.test_estado_inicial) ... ok
test_estado_vira_json (test_api.TestEstadoDoJogo.test_estado_vira_json) ... ok
test_acha_metodo_de_classe_pelo_nome_qualificado (test_api.TestFonte.test_acha_metodo_de_classe_pelo_nome_qualificado) ... ok
test_devolve_o_codigo_real_da_funcao (test_api.TestFonte.test_devolve_o_codigo_real_da_funcao) ... ok
test_recusa_caminho_fora_do_projeto_e_o_que_nao_e_python (test_api.TestFonte.test_recusa_caminho_fora_do_projeto_e_o_que_nao_e_python) ... ok
test_recusa_funcao_inexistente (test_api.TestFonte.test_recusa_funcao_inexistente) ... ok
test_cada_tipo_de_acao_devolve_o_contrato (test_api.TestMapa.test_cada_tipo_de_acao_devolve_o_contrato) ... ok
test_caminho_ate_o_destino_da_o_selo_3 (test_api.TestMapa.test_caminho_ate_o_destino_da_o_selo_3) ... ok
test_desfazer_e_reiniciar (test_api.TestMapa.test_desfazer_e_reiniciar) ... ok
test_estado_inicial (test_api.TestMapa.test_estado_inicial) ... ok
test_movimento_bloqueado_devolve_ok_false_sem_alterar_o_estado (test_api.TestMapa.test_movimento_bloqueado_devolve_ok_false_sem_alterar_o_estado) ... ok
test_pedidos_malformados (test_api.TestMapa.test_pedidos_malformados) ... ok
test_solver_devolve_caminho_metricas_e_passos_no_mapa (test_api.TestMapa.test_solver_devolve_caminho_metricas_e_passos_no_mapa) ... ok
test_solver_nao_move_o_jogador_nem_da_selo (test_api.TestMapa.test_solver_nao_move_o_jogador_nem_da_selo) ... ok
test_criterio_incompleto_e_recusado_e_nao_da_selo (test_api.TestOrdenar.test_criterio_incompleto_e_recusado_e_nao_da_selo) ... ok
test_execucoes_ficam_registradas (test_api.TestOrdenar.test_execucoes_ficam_registradas) ... ok
test_os_tres_algoritmos_respondem_com_passos (test_api.TestOrdenar.test_os_tres_algoritmos_respondem_com_passos) ... ok
test_reiniciar_volta_ao_lote_embaralhado_e_mantem_o_selo (test_api.TestOrdenar.test_reiniciar_volta_ao_lote_embaralhado_e_mantem_o_selo) ... ok
test_resposta_segue_o_contrato (test_api.TestOrdenar.test_resposta_segue_o_contrato) ... ok
test_pedido_malformado_e_recusado_sem_alterar_o_estado (test_api.TestPedidosInvalidos.test_pedido_malformado_e_recusado_sem_alterar_o_estado) ... ok
test_cinco_selos_abrem_o_cofre_de_verificacao (test_api.TestRelatorio.test_cinco_selos_abrem_o_cofre_de_verificacao) ... ok
test_com_as_tres_etapas_a_trilha_e_consistente_e_da_o_selo_5 (test_api.TestRelatorio.test_com_as_tres_etapas_a_trilha_e_consistente_e_da_o_selo_5) ... ok
test_sem_nada_feito_a_trilha_e_incompleta (test_api.TestRelatorio.test_sem_nada_feito_a_trilha_e_incompleta) ... ok
test_tabela_tem_tres_buscas_por_cenario_ordenadas_por_estados_expandidos (test_api.TestRelatorio.test_tabela_tem_tres_buscas_por_cenario_ordenadas_por_estados_expandidos) ... ok
test_acao_pela_rede (test_api.TestServidorHttp.test_acao_pela_rede) ... ok
test_estado_do_jogo (test_api.TestServidorHttp.test_estado_do_jogo) ... ok
test_fonte_pela_rede (test_api.TestServidorHttp.test_fonte_pela_rede) ... ok
test_json_malformado_devolve_400 (test_api.TestServidorHttp.test_json_malformado_devolve_400) ... ok
test_pagina_e_arquivos_estaticos (test_api.TestServidorHttp.test_pagina_e_arquivos_estaticos) ... ok
test_pagina_nao_depende_de_endereco_externo (test_api.TestServidorHttp.test_pagina_nao_depende_de_endereco_externo) ... ok
test_recusa_caminho_fora_da_pasta_estatica (test_api.TestServidorHttp.test_recusa_caminho_fora_da_pasta_estatica) ... ok
test_rota_desconhecida_devolve_404_e_o_servidor_continua_de_pe (test_api.TestServidorHttp.test_rota_desconhecida_devolve_404_e_o_servidor_continua_de_pe) ... ok
test_beco_sem_saida_aparece_no_estado_e_no_resumo (test_api.TestTriagem.test_beco_sem_saida_aparece_no_estado_e_no_resumo) ... ok
test_cada_tipo_de_acao_devolve_o_contrato (test_api.TestTriagem.test_cada_tipo_de_acao_devolve_o_contrato) ... ok
test_desfazer_devolve_passos_de_alto_nivel_e_restaura_o_estado (test_api.TestTriagem.test_desfazer_devolve_passos_de_alto_nivel_e_restaura_o_estado) ... ok
test_desfazer_sem_historico (test_api.TestTriagem.test_desfazer_sem_historico) ... ok
test_estado_inicial (test_api.TestTriagem.test_estado_inicial) ... ok
test_jogada_invalida_devolve_ok_false_sem_alterar_o_estado (test_api.TestTriagem.test_jogada_invalida_devolve_ok_false_sem_alterar_o_estado) ... ok
test_solucao_completa_da_o_selo_2 (test_api.TestTriagem.test_solucao_completa_da_o_selo_2) ... ok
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
test_par_1_mesmo_local_e_energia_com_pistas_diferentes (test_fase4.TestPares.test_par_1_mesmo_local_e_energia_com_pistas_diferentes) ... ok
test_par_2_mesmo_local_e_pistas_com_energias_diferentes (test_fase4.TestPares.test_par_2_mesmo_local_e_pistas_com_energias_diferentes) ... ok
test_par_3_caminhos_diferentes_levam_ao_mesmo_estado (test_fase4.TestPares.test_par_3_caminhos_diferentes_levam_ao_mesmo_estado) ... ok
test_sao_tres_pares (test_fase4.TestPares.test_sao_tres_pares) ... ok
test_todas_as_situacoes_sao_alcancaveis_andando_pelo_mapa (test_fase4.TestPares.test_todas_as_situacoes_sao_alcancaveis_andando_pelo_mapa)
Nenhuma situação é montada à mão: cada descrição traz a trilha que leva até ela. ... ok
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
test_caminho_relativo_so_aceita_as_quatro_pastas (test_gravador.TestLigaEDesliga.test_caminho_relativo_so_aceita_as_quatro_pastas) ... ok
test_codigo_fora_das_pastas_observadas_nao_gera_passos (test_gravador.TestLigaEDesliga.test_codigo_fora_das_pastas_observadas_nao_gera_passos) ... ok
test_o_trace_e_removido_depois_da_acao (test_gravador.TestLigaEDesliga.test_o_trace_e_removido_depois_da_acao) ... ok
test_o_trace_e_removido_mesmo_quando_a_acao_levanta_excecao (test_gravador.TestLigaEDesliga.test_o_trace_e_removido_mesmo_quando_a_acao_levanta_excecao) ... ok
test_gravar_nao_muda_o_resultado_da_ordenacao (test_gravador.TestOutrosAlgoritmos.test_gravar_nao_muda_o_resultado_da_ordenacao) ... ok
test_lote_recusado_termina_com_o_par_fora_de_ordem (test_gravador.TestOutrosAlgoritmos.test_lote_recusado_termina_com_o_par_fora_de_ordem) ... ok
test_merge_grava_um_passo_por_comparacao (test_gravador.TestOutrosAlgoritmos.test_merge_grava_um_passo_por_comparacao) ... ok
test_quick_narra_pivo_comparacoes_e_trocas (test_gravador.TestOutrosAlgoritmos.test_quick_narra_pivo_comparacoes_e_trocas) ... ok
test_aponta_para_a_linha_real_que_contem_o_trecho (test_gravador.TestPassoManual.test_aponta_para_a_linha_real_que_contem_o_trecho) ... ok
test_trecho_inexistente_levanta_erro (test_gravador.TestPassoManual.test_trecho_inexistente_levanta_erro) ... ok
test_chave_repetida_e_recusada_com_passo (test_gravador.TestPassosDaAvl.test_chave_repetida_e_recusada_com_passo) ... ok
test_insercao_sem_rotacao_mostra_a_descida (test_gravador.TestPassosDaAvl.test_insercao_sem_rotacao_mostra_a_descida) ... ok
test_os_quatro_casos_de_rotacao_sao_narrados (test_gravador.TestPassosDaAvl.test_os_quatro_casos_de_rotacao_sao_narrados) ... ok
test_retrato_da_arvore_bate_com_o_percurso_em_ordem (test_gravador.TestPassosDaAvl.test_retrato_da_arvore_bate_com_o_percurso_em_ordem) ... ok
test_rotacao_mostra_a_arvore_desequilibrada_e_depois_equilibrada (test_gravador.TestPassosDaAvl.test_rotacao_mostra_a_arvore_desequilibrada_e_depois_equilibrada) ... ok
test_aceitar_mostra_a_evidencia_em_transito_entre_a_fila_e_a_lista (test_gravador.TestPassosDaTriagem.test_aceitar_mostra_a_evidencia_em_transito_entre_a_fila_e_a_lista) ... ok
test_estrutura_vazia_vira_passo_e_nao_erro (test_gravador.TestPassosDaTriagem.test_estrutura_vazia_vira_passo_e_nao_erro) ... ok
test_recusa_mostra_a_regra_conferida_e_nenhum_item_sai_do_lugar (test_gravador.TestPassosDaTriagem.test_recusa_mostra_a_regra_conferida_e_nenhum_item_sai_do_lugar) ... ok
test_reter_chama_as_estruturas_reais (test_gravador.TestPassosDaTriagem.test_reter_chama_as_estruturas_reais) ... ok
test_a_linha_gravada_e_a_linha_real_que_contem_o_trecho_da_regra (test_gravador.TestPassosDoBubble.test_a_linha_gravada_e_a_linha_real_que_contem_o_trecho_da_regra) ... ok
test_devolve_o_retorno_da_acao (test_gravador.TestPassosDoBubble.test_devolve_o_retorno_da_acao) ... ok
test_grava_um_passo_por_comparacao (test_gravador.TestPassosDoBubble.test_grava_um_passo_por_comparacao) ... ok
test_grava_um_passo_por_troca (test_gravador.TestPassosDoBubble.test_grava_um_passo_por_troca) ... ok
test_lista_as_funcoes_chamadas_na_ordem_com_contagem (test_gravador.TestPassosDoBubble.test_lista_as_funcoes_chamadas_na_ordem_com_contagem) ... ok
test_passo_de_troca_mostra_o_vetor_depois_da_troca (test_gravador.TestPassosDoBubble.test_passo_de_troca_mostra_o_vetor_depois_da_troca) ... ok
test_primeiro_passo_mostra_o_lote_embaralhado_e_o_ultimo_retrato_o_lote_em_ordem (test_gravador.TestPassosDoBubble.test_primeiro_passo_mostra_o_lote_embaralhado_e_o_ultimo_retrato_o_lote_em_ordem) ... ok
test_todo_passo_tem_arquivo_funcao_linha_e_texto (test_gravador.TestPassosDoBubble.test_todo_passo_tem_arquivo_funcao_linha_e_texto) ... ok
test_instrucao_em_varias_linhas_nao_gera_passo_duplicado (test_gravador.TestPassosDoMapa.test_instrucao_em_varias_linhas_nao_gera_passo_duplicado) ... ok
test_movimento_aceito_termina_com_o_retrato_do_novo_estado (test_gravador.TestPassosDoMapa.test_movimento_aceito_termina_com_o_retrato_do_novo_estado) ... ok
test_movimento_bloqueado_mostra_a_porta_e_nao_muda_o_estado (test_gravador.TestPassosDoMapa.test_movimento_bloqueado_mostra_a_porta_e_nao_muda_o_estado) ... ok
test_bfs_narra_um_passo_por_estado_tirado_da_fila (test_gravador.TestPassosDoSolver.test_bfs_narra_um_passo_por_estado_tirado_da_fila) ... ok
test_dfs_mostra_a_pilha_de_chamadas_crescendo (test_gravador.TestPassosDoSolver.test_dfs_mostra_a_pilha_de_chamadas_crescendo) ... ok
test_gravar_o_solver_nao_muda_o_resultado (test_gravador.TestPassosDoSolver.test_gravar_o_solver_nao_muda_o_resultado) ... ok
test_so_a_busca_e_narrada_mas_todas_as_funcoes_sao_listadas (test_gravador.TestPassosDoSolver.test_so_a_busca_e_narrada_mas_todas_as_funcoes_sao_listadas) ... ok
test_todo_passo_do_solver_traz_a_fila_ou_a_pilha (test_gravador.TestPassosDoSolver.test_todo_passo_do_solver_traz_a_fila_ou_a_pilha) ... ok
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
test_acha_a_regra_pelo_trecho_da_linha (test_narracao.TestProcurar.test_acha_a_regra_pelo_trecho_da_linha) ... ok
test_linha_sem_regra_devolve_none (test_narracao.TestProcurar.test_linha_sem_regra_devolve_none) ... ok
test_o_mesmo_trecho_em_outra_funcao_nao_casa (test_narracao.TestProcurar.test_o_mesmo_trecho_em_outra_funcao_nao_casa) ... ok
test_troca_e_um_passo_do_tipo_depois (test_narracao.TestProcurar.test_troca_e_um_passo_do_tipo_depois) ... ok
test_ha_regras_para_a_triagem_o_mapa_e_as_buscas (test_narracao.TestRegras.test_ha_regras_para_a_triagem_o_mapa_e_as_buscas) ... ok
test_ha_regras_para_o_cofre_e_para_a_avl (test_narracao.TestRegras.test_ha_regras_para_o_cofre_e_para_a_avl) ... ok
test_ha_regras_para_os_tres_algoritmos_e_para_a_conferencia (test_narracao.TestRegras.test_ha_regras_para_os_tres_algoritmos_e_para_a_conferencia) ... ok
test_ha_uma_regra_para_cada_tipo_de_rotacao (test_narracao.TestRegras.test_ha_uma_regra_para_cada_tipo_de_rotacao) ... ok
test_quando_e_antes_ou_depois (test_narracao.TestRegras.test_quando_e_antes_ou_depois) ... ok
test_so_regras_de_funcao_recursiva_pedem_a_pilha_de_chamadas (test_narracao.TestRegras.test_so_regras_de_funcao_recursiva_pedem_a_pilha_de_chamadas) ... ok
test_toda_nota_aponta_para_uma_funcao_que_existe (test_narracao.TestRegras.test_toda_nota_aponta_para_uma_funcao_que_existe) ... ok
test_toda_regra_aponta_para_uma_funcao_que_existe (test_narracao.TestRegras.test_toda_regra_aponta_para_uma_funcao_que_existe) ... ok
test_todo_trecho_aparece_no_codigo_da_funcao (test_narracao.TestRegras.test_todo_trecho_aparece_no_codigo_da_funcao)
Se alguém editar a função e apagar a linha de uma regra, este teste acusa. ... ok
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
test_lote_da_web_e_o_mesmo_do_terminal (test_paridade.TestParidadeDaFase1.test_lote_da_web_e_o_mesmo_do_terminal) ... ok
test_mesma_sequencia_de_acoes_chega_ao_mesmo_estado_e_aos_mesmos_selos (test_paridade.TestParidadeDaFase1.test_mesma_sequencia_de_acoes_chega_ao_mesmo_estado_e_aos_mesmos_selos)
Critério errado, depois o certo: pela API e pelo motor, como faria o terminal. ... ok
test_metricas_e_veredito_iguais_aos_do_motor_em_todas_as_combinacoes (test_paridade.TestParidadeDaFase1.test_metricas_e_veredito_iguais_aos_do_motor_em_todas_as_combinacoes) ... ok
test_ordem_final_da_tela_e_a_ordem_que_o_motor_aceita (test_paridade.TestParidadeDaFase1.test_ordem_final_da_tela_e_a_ordem_que_o_motor_aceita) ... ok
test_beco_com_recusas_e_desfazer (test_paridade.TestParidadeDaFase2.test_beco_com_recusas_e_desfazer) ... ok
test_solucao (test_paridade.TestParidadeDaFase2.test_solucao) ... ok
test_mesmos_movimentos_levam_ao_mesmo_estado (test_paridade.TestParidadeDaFase3.test_mesmos_movimentos_levam_ao_mesmo_estado) ... ok
test_solver_da_web_e_o_mesmo_solver_do_terminal (test_paridade.TestParidadeDaFase3.test_solver_da_web_e_o_mesmo_solver_do_terminal) ... ok
test_laboratorio_usa_a_mesma_avl_do_projeto (test_paridade.TestParidadeDaFase4.test_laboratorio_usa_a_mesma_avl_do_projeto) ... ok
test_mesmas_respostas_dao_os_mesmos_vereditos (test_paridade.TestParidadeDaFase4.test_mesmas_respostas_dao_os_mesmos_vereditos) ... ok
test_relatorio_da_web_tem_as_mesmas_verificacoes_da_auditoria_do_terminal (test_paridade.TestParidadeDaFase5.test_relatorio_da_web_tem_as_mesmas_verificacoes_da_auditoria_do_terminal)
Mesmas etapas feitas pela API e pela AuditoriaFinal: as cinco linhas do relatório batem. ... ok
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
Ran 478 tests in 2.608s

OK
```
