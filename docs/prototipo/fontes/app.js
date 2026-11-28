/* ===== Estado do protótipo ===== */
const FASES = ['Arquivo', 'Triagem', 'Mapa', 'Cofre', 'Auditoria'];
const ENERGIA = 6;
const VELS = { lento: 650, normal: 260, rapido: 80 };
const S = { rota: 'inicio', selos: [false, false, false, false, false], painel: null, chamadas: [], cod: null, passos: [], pi: 0, tocando: false, vel: 'normal', timer: null };
const REG = {}; LOTE.forEach(r => REG[r.id] = r);
const EV = {}; EVIDENCIAS.forEach(e => EV[e.c] = e);
const ORDEM_FINAL = {}; (function () { const v = LOTE.slice(); v.sort((a, b) => cmpChave(CRITERIOS.completo.f(a), CRITERIOS.completo.f(b))); v.forEach((r, i) => ORDEM_FINAL[r.id] = i + 1); })();
function resetF1() { S.f1 = { lote: LOTE.slice(), crit: (S.f1 && S.f1.crit) || 'zona', alg: (S.f1 && S.f1.alg) || 'bubble', res: null, runs: (S.f1 && S.f1.runs) || [] }; }
function resetF2() { S.f2 = { st: novaTriagem(), hist: new Pilha(), msg: null, ok: true }; }
function resetF3() { const e = novoEstado(ENERGIA); S.f3 = { e, hist: new Pilha(), caminho: ['A'], vistos: new AVL(), msg: null, tipo: 'info', solver: null }; S.f3.vistos.inserir(chave(e)); }
function resetF4() { S.f4 = { i: 0, acertos: 0, ultimo: null, avl: new AVL(), cofre: new AVL(), log: [], val: '40' }; S.f4.avl.trace = true; }
resetF1(); resetF2(); resetF3(); resetF4(); S.f5 = { rel: null }; rastro();

const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
function linhaDe(p) { const ls = (COD[p.k] || '').split('\n'); if (p.ult) { for (let i = ls.length - 1; i >= 0; i--) if (ls[i].includes(p.marca)) return i; return -1; } return ls.findIndex(l => l.includes(p.marca)); }
function comecar() { rastro(); PASSOS = []; GRAVA = true; }
function terminar() { GRAVA = false; const p = PASSOS; PASSOS = []; return p; }
function painel(simples, tec, passos) {
  S.painel = { simples, tec }; S.chamadas = rastro(); S.cod = null;
  S.passos = passos || []; S.pi = 0; parar();
  if (S.passos.length > 1) { S.tocando = true; agendar(); }
}
/* reprodução dos passos */
const fim = () => S.pi >= S.passos.length - 1;
const temSelo = i => (fim() ? S.selos : (S.selosAntes || S.selos))[i];
const passo = () => S.passos[S.pi] || null;
const vis = () => (passo() ? passo().vis : {});
function snap() { for (let i = Math.min(S.pi, S.passos.length - 1); i >= 0; i--) if (S.passos[i].vis.snap !== undefined) return S.passos[i].vis.snap; return undefined; }
function atraso() { const base = VELS[S.vel]; return S.vel === 'lento' ? base : Math.max(40, Math.min(base, 14000 / Math.max(1, S.passos.length))); }
function parar() { if (S.timer) clearTimeout(S.timer); S.timer = null; S.tocando = false; }
function agendar() { if (S.timer) clearTimeout(S.timer); S.timer = setTimeout(() => { if (!S.tocando) return; if (fim()) { parar(); desenhar(); return; } S.pi++; S.cod = null; if (fim()) parar(); else agendar(); desenhar(); }, atraso()); }

/* ===== Painéis de entrada de cada tela ===== */
const INTRO = {
  inicio: () => painel([
    ['Como usar esta tela', 'À esquerda fica o jogo. Depois de cada jogada, estas duas colunas mostram o que aconteceu, passo a passo.'],
    ['Duas formas de ler', 'Esta coluna conta cada passo em linguagem comum. A coluna ao lado mostra o código e acende a linha que está sendo executada naquele passo.'],
    ['Controle o ritmo', 'Use Pausar, Anterior e Próximo para ir no seu tempo, ou Ir para o fim para pular a animação.']],
    { conceito: 'Visão geral', chips: ['5 fases', 'modo manual', 'solver'], custo: null, extra: [], foco: K.bubble }),
  'fase-1': () => painel([
    ['O que esta fase pede', 'Deixar os 12 registros em ordem de zona, depois seção, depois horário. Você escolhe por quais colunas ordenar e qual algoritmo usar.'],
    ['A ideia por trás: ordenação', 'Ordenar é comparar dois itens por vez e ir trocando de lugar até ninguém estar fora de ordem. Os três algoritmos chegam ao mesmo resultado; o que muda é quantas comparações cada um gasta.'],
    ['Como ler a tabela', 'A barra à direita de cada linha mostra a posição em que o registro deve terminar. Quando as barras formam uma escada, o lote está em ordem.']],
    { conceito: 'Ordenação por chave composta', chips: ['vetor de registros', 'Bubble', 'Merge', 'Quick'], custo: 'Bubble O(n²) · Merge O(n log n) · Quick O(n log n) em média', extra: [], foco: K.bubble }),
  'fase-2': () => painel([
    ['O que esta fase pede', 'Levar todas as evidências CONFERIDAS para a lista de custódia em ordem crescente de lacre, e descartar as DIVERGENTES.'],
    ['Fila, pilha e lista', 'Fila: quem chegou primeiro sai primeiro, como fila de banco. Pilha: o último que entrou é o primeiro a sair, como pilha de pratos. Lista ligada: itens encadeados, cada um apontando para o próximo.'],
    ['Para que serve a pilha aqui', 'E1 chega primeiro, mas tem lacre 3. Você precisa guardá-la em algum lugar até E2 e E4 entrarem. Esse lugar é a pilha de retenção.']],
    { conceito: 'Fila, pilha e lista ligada', chips: ['FIFO', 'LIFO', 'validadores'], custo: 'Cada jogada é O(1): só mexe nas pontas das estruturas', extra: [], foco: K.deq }),
  'fase-3': () => painel([
    ['O que esta fase pede', 'Sair da Central (A) e chegar à Validação (F). Cada movimento gasta 1 de energia. Passagens tracejadas só abrem com a pista certa.'],
    ['A ideia por trás: grafo', 'Um grafo é um mapa feito de pontos e ligações. Cada local é um ponto e cada corredor é uma ligação. O jogo guarda, para cada local, a lista dos vizinhos.'],
    ['Cuidado com o atalho', 'O caminho mais curto no desenho (A, C, E, F) passa por duas portas trancadas. Você precisa buscar as pistas antes.']],
    { conceito: 'Grafo por lista de adjacência', chips: ['estado', 'portas e pistas', 'BFS e DFS'], custo: 'Uma jogada custa O(grau do vértice)', extra: [['Estado inicial', chaveLegivel(S.f3.e)]], foco: K.acoes }),
  'fase-4': () => painel([
    ['O que esta fase pede', 'Dizer se duas situações do mapa são o mesmo estado ou não.'],
    ['O que é um estado', 'É a foto completa da situação: onde você está, quais pistas tem, quais portas abriu e quanta energia sobra. O caminho que você fez para chegar ali não entra na foto.'],
    ['Para que serve a AVL', 'O solver anota cada foto que já viu para não investigar a mesma duas vezes. A AVL é o caderno onde ele anota: uma árvore que se mantém equilibrada, então achar uma anotação é sempre rápido.']],
    { conceito: 'Árvore AVL e chave de estado', chips: ['busca', 'inserção', 'rotações'], custo: 'Buscar e inserir custam O(log n)', extra: [], foco: K.avlins }),
  'fase-5': () => painel([
    ['O que esta fase pede', 'Juntar tudo: conferir se cada etapa foi cumprida pelas regras e comparar as duas estratégias de busca.'],
    ['BFS e DFS em uma frase', 'BFS explora em ondas: primeiro tudo a 1 passo, depois tudo a 2 passos. Por isso acha o caminho com menos movimentos. DFS vai fundo por um caminho até não dar mais, e só então volta.'],
    ['O que olhar na tabela', 'Compare o custo do caminho e quantos estados cada busca precisou explorar.']],
    { conceito: 'Integração e comparação de buscas', chips: ['BFS', 'DFS', 'Merge Sort no relatório'], custo: 'O espaço de busca cresce com vértices × 2^pistas × energia', extra: [], foco: K.bfs }),
};
function ir(rota) { S.rota = rota; rastro(); (INTRO[rota] || INTRO.inicio)(); desenhar(); try { history.replaceState(null, '', '#' + rota); } catch (e) { location.hash = rota; } window.scrollTo(0, 0); }

/* ===== Fase 1 ===== */
function f1Ordenar() {
  const f = S.f1, v = LOTE.slice(), alg = ALGS[f.alg], crit = CRITERIOS[f.crit];
  comecar();
  P(K[f.alg], 'def ' + f.alg + '_sort', 'Começa com o lote embaralhado. Critério escolhido: ' + crit.nome.toLowerCase() + '.', { snap: ids(v) });
  const m = alg.f(v, crit.f), inv = primeiraInversao(v, CRITERIOS.completo.f);
  const ps = terminar();
  const integro = v.length === LOTE.length && new Set(v.map(r => r.id)).size === LOTE.length;
  f.lote = v; f.res = { m, inv, alg: alg.nome, crit: crit.nome, ok: inv === null && integro };
  f.runs.push({ alg: alg.nome, crit: crit.nome, c: m.comparacoes, mv: m.movimentacoes, ok: f.res.ok });
  if (f.res.ok) S.selos[0] = true;
  const como = { bubble: 'O Bubble Sort percorreu a lista comparando cada registro com o vizinho de baixo e trocando os dois quando estavam invertidos. Repetiu isso até uma passada inteira sem troca.',
    merge: 'O Merge Sort dividiu a lista ao meio várias vezes, até sobrar pedaços de um registro, e depois foi juntando os pedaços já em ordem.',
    quick: 'O Quick Sort escolheu um registro de referência (o pivô), jogou os menores para um lado e os maiores para o outro, e repetiu o processo em cada lado.' }[f.alg];
  const simples = [['Resumo da jogada', como + ' Foram ' + m.comparacoes + ' comparações e ' + m.movimentacoes + ' movimentações.']];
  if (f.res.ok) simples.push(['Por que foi aceito', 'Você ordenou pelas três colunas da regra. O jogo percorreu a lista conferindo cada par de vizinhos e não achou nenhum fora de ordem. Também conferiu que os 12 registros continuam lá.']);
  else { const a = v[inv], b = v[inv + 1]; simples.push(['Por que foi recusado', 'Você ordenou "' + crit.nome.toLowerCase() + '", mas a regra pede zona, depois seção, depois horário. Na posição ' + (inv + 1) + ', ' + a.id + ' (zona ' + a.zona + ', seção ' + a.secao + ', ' + a.hora + ') ficou antes de ' + b.id + ' (zona ' + b.zona + ', seção ' + b.secao + ', ' + b.hora + ').']); }
  simples.push(['Para comparar', 'Rode os três algoritmos com o mesmo critério e veja a tabela de execuções: a lista final é a mesma, o esforço não.']);
  painel(simples, { conceito: alg.nome + ' com chave composta', chips: ['vetor de 12 registros', crit.nome], foco: K[f.alg],
    custo: { bubble: 'O(n²): compara quase todos os pares. Com 12 registros, até 66 comparações.', merge: 'O(n log n): cada nível de divisão custa n, e há log n níveis.', quick: 'O(n log n) em média; O(n²) no pior caso, se o pivô for sempre ruim.' }[f.alg],
    extra: [['Chave usada', f.crit === 'completo' ? '(zona, secao, timestamp, id_registro)' : f.crit === 'zonasecao' ? '(zona, secao)' : f.crit === 'zona' ? '(zona,)' : '(timestamp,)'], ['Comparações', m.comparacoes], ['Movimentações', m.movimentacoes]] }, ps);
}

/* ===== Fase 2 ===== */
function f2Jogar(tipo) {
  const f = S.f2; comecar();
  const [ok, msg] = jogarTriagem(f.st, tipo);
  f.ok = ok; f.msg = msg;
  if (ok && tipo !== 'consultar') { f.hist.push(tipo); P(K.push, 'self._topo = _No(item, proximo=self._topo)', 'A ação "' + tipo + '" vai para o topo do histórico, para poder ser desfeita.', { snap: snapTri(f.st) }); }
  const ps = terminar();
  const venceu = triagemVenceu(f.st), beco = triagemSemSaida(f.st);
  if (venceu) { S.selos[1] = true; f.msg += ' Custódia completa: selo 2 conquistado.'; }
  const nomes = { consultar: 'Consultar a frente da fila', aceitar: 'Aceitar na custódia', reter: 'Reter na pilha', recuperar: 'Recuperar da pilha', descartar: 'Descartar' };
  const simples = [];
  if (!ok) simples.push(['Jogada recusada', msg + ' Nada mudou de lugar: o jogo confere a regra antes de mexer em qualquer coisa.']);
  else simples.push(['Resumo da jogada', msg]);
  simples.push(['A regra por trás', { consultar: 'Consultar só olha quem está na frente da fila. Não tira ninguém de lá.', aceitar: 'A fila entrega sempre quem chegou primeiro. A lista de custódia só aceita lacre maior que o do último que entrou.',
    reter: 'A pilha guarda evidências que chegaram cedo demais. Lembre que só dá para tirar a que está no topo.', recuperar: 'A pilha devolve a última evidência guardada. Ela só entra na lista se o lacre for maior que o do último.', descartar: 'Só evidências DIVERGENTES podem ser descartadas.' }[tipo]]);
  if (beco) simples.push(['Beco sem saída', 'Não sobrou jogada útil. Isso acontece quando uma evidência de lacre alto entra na lista cedo demais. Use Desfazer ou reinicie a fase.']);
  else if (!venceu) simples.push(['Dica', 'A lista precisa terminar com os lacres 1, 2, 3, 4. Quem está na frente da fila com lacre alto precisa esperar na pilha.']);
  painel(simples, { conceito: nomes[tipo], chips: ['Fila (FIFO)', 'Pilha (LIFO)', 'Lista ligada'], custo: 'O(1): a jogada só mexe na frente da fila, no topo da pilha e no fim da lista.', foco: K.cust,
    extra: [['Resultado do validador', ok ? 'True' : 'False'], ['Fila', f.st.fila.itens().map(e => e.c).join(', ') || 'vazia'], ['Pilha (topo primeiro)', f.st.pilha.itens().map(e => e.c).join(', ') || 'vazia'], ['Lista', f.st.lista.itens().map(e => e.c).join(' → ') || 'vazia']] }, ps);
}
function f2Desfazer() {
  const f = S.f2; comecar();
  if (f.hist.vazia()) { terminar(); f.ok = false; f.msg = 'Não há ação para desfazer.'; painel([['Nada para desfazer', 'O histórico de ações está vazio.']], { conceito: 'Desfazer com pilha', chips: ['Pilha (LIFO)'], custo: null, extra: [] }); return; }
  P(K.pop, 'valor = self._topo.valor', 'Olha o topo do histórico: a última ação foi "' + f.hist.t.v + '".', { snap: snapTri(f.st) });
  const desfeita = f.hist.pop(), resto = f.hist.itens().reverse();
  P(K.pop, 'self._topo = self._topo.proximo', 'Tira essa ação do topo. Sobram ' + resto.length + ' no histórico.', {});
  GRAVA = false; f.st = novaTriagem(); resto.forEach(t => jogarTriagem(f.st, t)); GRAVA = true;
  P(K.pop, 'return valor', 'Volta as estruturas ao início e refaz as ' + resto.length + ' ações que sobraram. O resultado é o jogo como estava antes.', { snap: snapTri(f.st) });
  const ps = terminar();
  f.ok = true; f.msg = 'Ação "' + desfeita + '" desfeita.';
  painel([['Resumo da jogada', 'O jogo tirou a última ação do histórico, voltou as estruturas ao início e refez as ' + resto.length + ' ações que sobraram.'],
    ['Por que uma pilha', 'Desfazer sempre cancela a ação mais recente. A pilha entrega justamente o último item que entrou, então ela é o histórico natural.']],
    { conceito: 'Desfazer por reexecução do histórico', chips: ['Pilha (LIFO)', 'replay'], custo: 'O(n): refaz as n ações restantes. Evita devolver item à frente da fila, o que quebraria o FIFO.', foco: K.pop, extra: [['Histórico agora', resto.join(', ') || 'vazio']] }, ps);
}

/* ===== Fase 3 ===== */
const snapMapa = (e, caminho) => ({ pos: e.pos, pistas: e.pistas.slice(), energia: e.energia, caminho: caminho.slice() });
function f3Mover(dest) {
  const f = S.f3, antes = f.e;
  if (antes.pos === DESTINO) return;
  comecar();
  P(K.acoes, 'if estado.energia < 1', 'Você tem ' + antes.energia + ' de energia. ' + (antes.energia < 1 ? 'Não dá para se mover.' : 'Dá para se mover.'), { snap: snapMapa(antes, f.caminho) });
  if (antes.energia >= 1) {
    P(K.acoes, 'for aresta in grafo.vizinhos(estado.posicao)', 'Pergunta ao grafo: quais são os vizinhos de ' + antes.pos + '? Resposta: ' + ADJ[antes.pos].map(a => a.d).join(', ') + '.', {});
    ADJ[antes.pos].forEach(a => { const ok = !a.porta || antes.pistas.includes(a.porta);
      P(K.acoes, ok ? 'acoes.append(Acao(destino=aresta.destino))' : 'if aresta.porta is None or aresta.porta in estado.pistas', 'Passagem ' + antes.pos + '–' + a.d + ': ' + (!a.porta ? 'sem porta, liberada.' : ok ? 'exige ' + a.porta + ' e você tem. Liberada.' : 'exige ' + a.porta + ' e você não tem. Bloqueada.'), { aresta: [antes.pos, a.d], ok }); });
  }
  const validas = acoesValidas(antes);
  if (!validas.includes(dest)) {
    const a = ADJ[antes.pos].find(x => x.d === dest);
    const motivo = !a ? 'Não existe passagem direta de ' + antes.pos + ' para ' + dest + '.' : antes.energia < 1 ? 'Energia insuficiente: você não tem mais movimentos.' : 'Bloqueado: a passagem para ' + dest + ' exige a pista ' + a.porta + '.';
    T('jogo/regras_mapa.py', 'explicar_bloqueio');
    P(K.bloq, !a ? 'return "não existe passagem direta."' : antes.energia < 1 ? 'return "energia insuficiente."' : 'return f"a passagem exige a pista', dest + ' não está na lista de movimentos válidos. ' + motivo, a ? { aresta: [antes.pos, dest], ok: false } : {});
    const ps = terminar(); f.msg = motivo; f.tipo = 'erro';
    painel([['Movimento recusado', motivo + ' Você continua em ' + antes.pos + ' e não gastou energia.'], ['A regra por trás', 'Antes de mover, o jogo pergunta ao grafo quais vizinhos estão liberados para o seu estado atual. Se o destino não está nessa lista, nada muda.']],
      { conceito: 'Validação de movimento no grafo', chips: ['lista de adjacência', 'portas'], custo: 'O(grau do vértice)', foco: K.bloq, extra: [['Estado (não mudou)', chaveLegivel(antes)], ['Movimentos válidos', validas.join(', ') || 'nenhum']] }, ps);
    return;
  }
  f.hist.push({ e: antes, caminho: f.caminho.slice() });
  const depois = aplicar(antes, dest), novaPista = depois.pistas.find(p => !antes.pistas.includes(p)), temPista = LOCAIS[dest].pista;
  P(K.aplicar, 'aresta = grafo.aresta(estado.posicao, acao.destino)', dest + ' está na lista: o movimento é válido. Pega a passagem ' + antes.pos + '–' + dest + '.', { aresta: [antes.pos, dest], ok: true });
  P(K.aplicar, 'pistas = estado.pistas | grafo.pista_em(acao.destino)', novaPista ? 'Em ' + dest + ' está guardada a pista ' + novaPista + ': ela se junta às suas pistas.' : temPista ? 'A pista de ' + dest + ' você já tinha.' : 'Em ' + dest + ' não há pista. Suas pistas continuam as mesmas.', { aresta: [antes.pos, dest], ok: true });
  f.e = depois; f.caminho.push(dest); f.solver = null;
  P(K.aplicar, 'return Estado(posicao=acao.destino', 'Cria um estado novo: posição ' + dest + ', energia ' + depois.energia + '. O estado antigo não é alterado.', { snap: snapMapa(depois, f.caminho) });
  const kd = chave(depois);
  P(K.chave, 'return (self.posicao,', 'Monta a chave do novo estado: ' + chaveLegivel(depois) + '.', {});
  const visto = f.vistos.buscar(kd);
  P(K.avlbus, visto ? 'return True' : 'return False', 'Procura essa chave na AVL de estados já vistos: ' + (visto ? 'já estava lá. Você repetiu uma configuração.' : 'não está. É uma situação nova, e a chave é guardada.'), {});
  if (!visto) { GRAVA = false; f.vistos.inserir(kd); GRAVA = true; }
  T('estruturas/pilha.py', 'Pilha.push');
  P(K.push, 'self._topo = _No(item, proximo=self._topo)', 'Guarda o estado anterior no topo da pilha, para o Desfazer.', {});
  const ps = terminar();
  let msg = 'Movimento aceito: ' + antes.pos + ' → ' + dest + '.'; f.tipo = 'ok';
  if (novaPista) msg += ' Você coletou a pista ' + novaPista + '.';
  if (visto) msg += ' Você já esteve nesta mesma configuração.';
  const simples = [['Resumo da jogada', 'Você saiu de ' + antes.pos + ' (' + LOCAIS[antes.pos].nome + ') e entrou em ' + dest + ' (' + LOCAIS[dest].nome + '). Isso gastou 1 de energia; sobram ' + depois.energia + '.' + (novaPista ? ' Em ' + dest + ' estava a pista ' + novaPista + ', e agora ela é sua.' : '')]];
  if (novaPista) simples.push(['O que a pista muda', novaPista === 'SEQ' ? 'As passagens para a Unidade Oeste (E) deixaram de estar trancadas.' : 'As passagens para a Validação (F) deixaram de estar trancadas.']);
  if (depois.pos === DESTINO) { S.selos[2] = true; msg += ' Você chegou à Validação: selo 3 conquistado.'; simples.push(['Fim da fase', 'Seu caminho teve ' + (f.caminho.length - 1) + ' movimentos. Use o solver para descobrir se existia um caminho mais curto.']); }
  else if (depois.energia < 1) { f.tipo = 'erro'; msg += ' A energia acabou antes do destino.'; simples.push(['Sem energia', 'Você não pode mais se mover. Use Desfazer ou reinicie a fase.']); }
  else { GRAVA = false; simples.push(['E agora?', 'De ' + dest + ' você pode ir para ' + ADJ[dest].filter(a => !a.porta || depois.pistas.includes(a.porta)).map(a => a.d).join(', ') + '.']); }
  if (visto) simples.push(['Estado repetido', 'Mesmo local, mesmas pistas e mesma energia de uma situação anterior. Para o solver, isso é trabalho repetido, e é a AVL que avisa.']);
  f.msg = msg;
  painel(simples, { conceito: 'Grafo por lista de adjacência', chips: ['Estado', 'Pilha · desfazer', 'AVL · estados já vistos'], custo: 'O(grau do vértice) para listar vizinhos, mais O(log n) para consultar a AVL.', foco: K.aplicar,
    extra: [['Estado antes', chaveLegivel(antes)], ['Estado depois', chaveLegivel(depois)], ['Estados já vistos', f.vistos.n]] }, ps);
}
function f3Desfazer() {
  const f = S.f3; comecar();
  if (f.hist.vazia()) { terminar(); f.msg = 'Não há movimento para desfazer.'; f.tipo = 'erro'; painel([['Nada para desfazer', 'Você ainda está no ponto de partida.']], { conceito: 'Desfazer com pilha de estados', chips: ['Pilha (LIFO)'], custo: null, extra: [] }); return; }
  P(K.pop, 'valor = self._topo.valor', 'Olha o topo da pilha: lá está o estado de antes do último movimento.', { snap: snapMapa(f.e, f.caminho) });
  const ant = f.hist.pop(); f.e = ant.e; f.caminho = ant.caminho; f.solver = null;
  P(K.pop, 'return valor', 'Tira esse estado da pilha e volta para ele: posição ' + ant.e.pos + ', energia ' + ant.e.energia + '.', { snap: snapMapa(f.e, f.caminho) });
  const ps = terminar(); f.msg = 'Movimento desfeito. Você voltou para ' + ant.e.pos + '.'; f.tipo = 'info';
  painel([['Resumo da jogada', 'O jogo tirou do topo da pilha o estado anterior e voltou para ele: local, pistas e energia de antes.'], ['Por que é simples', 'Cada jogada cria um estado novo em vez de alterar o antigo. Desfazer é só recuperar o estado guardado.']],
    { conceito: 'Desfazer com pilha de estados', chips: ['Pilha (LIFO)', 'estado imutável'], custo: 'O(1)', foco: K.pop, extra: [['Estado restaurado', chaveLegivel(f.e)]] }, ps);
}
function explicaSolver(r) {
  const simples = [['O que o computador fez', r.alg === 'BFS' ? 'A busca em largura (BFS) explora em ondas: primeiro todos os estados a 1 movimento, depois a 2, e assim por diante. Por isso, o primeiro caminho que ela encontra é o de menos movimentos.' : 'A busca em profundidade (DFS) escolhe um caminho e vai até o fim dele. Só volta atrás quando não dá mais para avançar. Ela acha um caminho, mas não necessariamente o mais curto.']];
  if (r.caminho) simples.push(['Resultado', 'Caminho ' + r.caminho.join(' → ') + ', com ' + (r.caminho.length - 1) + ' movimentos. Para chegar a ele, o solver examinou ' + r.expandidos + ' estados e descartou ' + r.repetidos + ' por já ter visto.']);
  else simples.push(['Resultado', 'Não existe caminho com ' + r.energia + ' de energia. O solver examinou os ' + r.expandidos + ' estados alcançáveis e nenhum era o destino.']);
  if (r.alg === 'DFS' && r.caminho && r.caminho.length - 1 > 4) simples.push(['Repare no vai e volta', 'A DFS ficou indo e voltando entre A e B. Para ela, "A com 6 de energia" e "A com 4" são estados diferentes, então não conta como repetição.']);
  simples.push(['Mesmas regras', 'O solver usa exatamente as mesmas funções de regra que você usa ao jogar. Ele não tem atalho nem resposta pronta.']);
  return simples;
}
function f3Solver(alg) {
  const f = S.f3; comecar();
  const r = alg === 'bfs' ? bfs(ENERGIA) : dfs(ENERGIA); const ps = terminar(); f.solver = r;
  f.msg = r.alg + ' terminou: ' + (r.caminho ? 'caminho ' + r.caminho.join(' → ') + '.' : 'sem solução.'); f.tipo = 'info';
  painel(explicaSolver(r), { conceito: alg === 'bfs' ? 'Busca em largura (BFS) com fila' : 'Busca em profundidade (DFS) recursiva', chips: [alg === 'bfs' ? 'Fila (FIFO)' : 'recursão', 'AVL · visitados', 'árvore de busca'],
    custo: 'O(estados + transições). Cada consulta à AVL custa O(log n).', foco: alg === 'bfs' ? K.bfs : K.dfs,
    extra: [['Estados expandidos', r.expandidos], ['Repetidos barrados pela AVL', r.repetidos], [alg === 'bfs' ? 'Maior tamanho da fila' : 'Maior profundidade da recursão', r.maxFronteira], ['Altura final da AVL', r.alturaAVL], ['Rotações', 'LL ' + r.rot.LL + ' · RR ' + r.rot.RR + ' · LR ' + r.rot.LR + ' · RL ' + r.rot.RL]] }, ps);
}

/* ===== Fase 4 ===== */
const PARES = [
  { a: { rot: 'Em G, vindo por A → B → G', e: { pos: 'G', pistas: ['SEQ'], energia: 4 } }, b: { rot: 'Em G, vindo por A → C → G', e: { pos: 'G', pistas: [], energia: 4 } }, iguais: false,
    porque: 'Mesmo local e mesma energia, mas só quem passou por B tem a pista SEQ. O primeiro consegue entrar em E; o segundo não. Ações diferentes, estados diferentes.' },
  { a: { rot: 'Em B, vindo por A → B', e: { pos: 'B', pistas: ['SEQ'], energia: 5 } }, b: { rot: 'Em B, vindo por A → B → A → B', e: { pos: 'B', pistas: ['SEQ'], energia: 3 } }, iguais: false,
    porque: 'Mesmo local e mesmas pistas, mas a energia é outra. Com 3 de energia você alcança menos lugares do que com 5.' },
  { a: { rot: 'Em D, vindo por A → B → A → B → D', e: { pos: 'D', pistas: ['AUT', 'SEQ'], energia: 2 } }, b: { rot: 'Em D, vindo por A → B → G → B → D', e: { pos: 'D', pistas: ['AUT', 'SEQ'], energia: 2 } }, iguais: true,
    porque: 'Local, pistas e energia são idênticos. Os caminhos foram diferentes, mas o caminho não faz parte do estado: daqui para frente, as duas situações permitem exatamente as mesmas jogadas.' },
];
function f4Responder(resp) {
  const f = S.f4, par = PARES[f.i]; f.animPar = true; comecar();
  const certo = (resp === 'iguais') === par.iguais;
  const k1 = chave(par.a.e); P(K.chave, 'return (self.posicao,', 'Monta a chave da primeira situação: ' + chaveLegivel(par.a.e) + '.', { lado: 0 });
  const i1 = f.cofre.inserir(k1); P(K.avlins, i1 ? 'return _No(chave)' : 'self._duplicada = True', 'Insere essa chave no cofre: ' + (i1 ? 'é nova, entra.' : 'já estava lá.'), { lado: 0 });
  const k2 = chave(par.b.e); P(K.chave, 'return (self.posicao,', 'Monta a chave da segunda situação: ' + chaveLegivel(par.b.e) + '.', { lado: 1 });
  const i2 = f.cofre.inserir(k2); P(K.avlins, i2 ? 'return _No(chave)' : 'self._duplicada = True', 'Insere a segunda chave: ' + (i2 ? 'é diferente de todas, entra. São estados diferentes.' : 'a árvore encontra uma chave idêntica e recusa. É o mesmo estado.'), { lado: 1 });
  const ps = terminar();
  f.ultimo = { certo, par, i1, i2 };
  if (certo) { f.acertos++; f.i++; if (f.i >= PARES.length) S.selos[3] = true; }
  painel([[certo ? 'Resposta certa' : 'Resposta errada', par.porque],
    ['O que a AVL fez', 'O jogo inseriu as duas chaves no cofre. A primeira ' + (i1 ? 'entrou' : 'já estava lá') + '. A segunda ' + (i2 ? 'entrou como chave nova.' : 'foi recusada: a chave é idêntica à da primeira, então é o mesmo estado.')],
    ['Para o solver', 'É assim que ele evita trabalho repetido: antes de explorar um estado, tenta inseri-lo na AVL. Se a inserção é recusada, ele pula.']],
    { conceito: 'Chave canônica de estado', chips: ['AVL', 'inserção', 'duplicata'], custo: 'O(log n) por inserção', foco: K.chave,
      extra: [['Chave da primeira', chaveLegivel(par.a.e)], ['Chave da segunda', chaveLegivel(par.b.e)], ['inserir() devolveu', (i1 ? 'True' : 'False') + ' e ' + (i2 ? 'True' : 'False')], ['Estados no cofre', f.cofre.n]] }, ps);
}
function f4Inserir(vals) {
  const f = S.f4; f.animPar = false; comecar(); let ultimaRot = null;
  vals.forEach(v => { const novo = f.avl.inserir(v); const u = f.avl.ultima; f.log.unshift(v + ': ' + (!novo ? 'já existia, recusada' : u ? 'inserida, com ' + ROT_NOME[u.tipo] + ' em ' + u.em : 'inserida sem rotação')); if (u) ultimaRot = u; });
  const ps = terminar(), simples = [];
  if (ultimaRot) simples.push(['Houve rotação', 'Depois de inserir, o nó ' + ultimaRot.em + ' ficou com um lado dois níveis mais alto que o outro. A árvore fez uma ' + ROT_NOME[ultimaRot.tipo] + ' para voltar ao equilíbrio.']);
  else simples.push(['Resumo da jogada', 'A árvore desceu comparando: menor vai para a esquerda, maior para a direita. Nenhum nó ficou desequilibrado, então não houve rotação.']);
  simples.push(['Como ler o desenho', 'Em cada nó, h é a altura e FB é o fator de balanceamento (altura da esquerda menos a da direita). A AVL só aceita FB igual a −1, 0 ou 1.'], ['Experimente', 'Esvazie e insira 10, 20, 30 nessa ordem. Sem rotação, a árvore viraria uma fila torta. Com rotação, o 20 sobe para a raiz.']);
  painel(simples, { conceito: 'Inserção na AVL com rebalanceamento', chips: ['altura', 'fator de balanceamento', 'rotações'], custo: 'O(log n): desce um caminho da raiz até uma folha e faz no máximo uma rotação (simples ou dupla).', foco: K.avlins,
    extra: [['Altura da árvore', f.avl.altura()], ['Nós', f.avl.n], ['Rotações', 'LL ' + f.avl.rot.LL + ' · RR ' + f.avl.rot.RR + ' · LR ' + f.avl.rot.LR + ' · RL ' + f.avl.rot.RL]] }, ps);
}

/* ===== Fase 5 ===== */
function f5Emitir() {
  rastro(); GRAVA = false;
  const linhas = []; [4, 6, 8].forEach(en => { linhas.push(bfs(en)); linhas.push(dfs(en)); });
  mergeSort(linhas, r => [r.expandidos, r.alg, r.energia]);
  const f3 = S.f3; let caminhoOk = false;
  if (S.selos[2]) { let e = novoEstado(ENERGIA); caminhoOk = true; for (let i = 1; i < f3.caminho.length; i++) { if (!acoesValidas(e).includes(f3.caminho[i])) { caminhoOk = false; break; } e = aplicar(e, f3.caminho[i]); } caminhoOk = caminhoOk && e.pos === DESTINO; }
  const checks = [['Lote ordenado por zona, seção e horário, sem perda de registro', S.selos[0], 'Fase 1'], ['Custódia completa e em ordem de lacre', S.selos[1], 'Fase 2'],
    ['Caminho até a Validação refeito passo a passo pelas regras', caminhoOk, 'Fase 3'], ['Estados reconhecidos corretamente', S.selos[3], 'Fase 4']];
  const tudo = checks.every(c => c[1]); if (tudo) S.selos[4] = true;
  S.f5.rel = { checks, linhas, tudo };
  const b6 = linhas.find(r => r.alg === 'BFS' && r.energia === 6), d6 = linhas.find(r => r.alg === 'DFS' && r.energia === 6);
  painel([[tudo ? 'Trilha consistente' : 'Trilha incompleta', tudo ? 'As quatro verificações passaram. Cada uma foi conferida por uma função de regra, não por um texto fixo.' : 'Falta concluir: ' + checks.filter(c => !c[1]).map(c => c[2]).join(', ') + '. Volte a essas fases e emita o relatório de novo.'],
    ['BFS contra DFS', 'Com 6 de energia, a BFS achou um caminho de ' + (b6.caminho.length - 1) + ' movimentos explorando ' + b6.expandidos + ' estados. A DFS achou um de ' + (d6.caminho.length - 1) + ' movimentos explorando ' + d6.expandidos + '. A DFS trabalhou menos, mas entregou um caminho pior.'],
    ['Por que a energia importa', 'Mais energia significa mais estados possíveis: o mesmo local com 8, 7, 6... de energia conta como situações diferentes. O espaço de busca cresce, e a DFS tem mais por onde se perder.']],
    { conceito: 'Relatório de consistência e comparação', chips: ['BFS', 'DFS', 'Merge Sort ordena a tabela'], custo: 'Limite do espaço de busca: 9 vértices × 2² pistas × (energia + 1).', foco: K.bfs, extra: [['Tabela ordenada por', 'estados expandidos (Merge Sort)']] });
}

/* ===== Desenho ===== */
const NUM = n => String(n).padStart(2, '0');
function cab(n, titulo, lead) {
  return '<header class="cab"><div class="cab-l"><p class="eyebrow"><span class="code-tag">F' + n + '</span>Fase ' + n + ' de 5</p><h1>' + titulo + '</h1><p class="lead">' + lead + '</p></div>' +
    (temSelo(n - 1) ? '<div class="stamp" role="img" aria-label="Selo ' + n + ' conquistado"><b>Selo ' + n + '</b><span>conferido</span></div>' : '') + '</header>';
}
function vNav() {
  return '<nav class="nav" aria-label="Fases"><button class="navb' + (S.rota === 'inicio' ? ' on' : '') + '" data-a="ir" data-r="inicio"><span class="num">00</span>Início</button>' +
    FASES.map((n, i) => '<button class="navb' + (S.rota === 'fase-' + (i + 1) ? ' on' : '') + '" data-a="ir" data-r="fase-' + (i + 1) + '"><span class="num">' + NUM(i + 1) + '</span>' + n + '</button>').join('') + '</nav>';
}
function vSelos() { return S.selos.map((_, i) => temSelo(i)).map((s, i) => '<span class="sl' + (s ? ' tem' : '') + '" title="Selo ' + (i + 1) + (s ? ' conquistado' : ' pendente') + '">' + (i + 1) + '</span>').join(''); }
function vMsg(msg, tipo) { return msg ? '<div class="msg ' + tipo + '" role="status">' + esc(msg) + '</div>' : ''; }
function vInicio() {
  return '<header class="hero"><p class="eyebrow"><span class="code-tag">CIV</span>Processo de verificação · Verídia, 2042</p><h1 class="mega">O enigma da eleição de Verídia</h1><p class="lead">Uma falha de sincronização embaralhou os registros da auditoria de Verídia, uma cidade fictícia. Recupere os cinco selos, um por fase. Nada aqui se refere a eleições reais.</p>' +
    '<div class="row"><button class="btn pri" data-a="ir" data-r="fase-1">Abrir a Fase 1</button></div></header>' +
    '<section class="card"><h2>Índice do processo</h2><ol class="indice">' +
    [['O Arquivo Embaralhado', 'Ordene 12 registros com Bubble, Merge ou Quick Sort.'], ['A Central de Triagem', 'Mova evidências entre fila, pilha e lista ligada.'], ['O Mapa das Seções', 'Atravesse um grafo com portas e pistas, ou peça ao solver.'], ['O Cofre dos Estados', 'Reconheça estados iguais e veja a AVL se equilibrar.'], ['A Auditoria Final', 'Emita o relatório e compare BFS com DFS.']]
      .map((f, i) => '<li><button data-a="ir" data-r="fase-' + (i + 1) + '"><span class="n">' + NUM(i + 1) + '</span><span class="t">' + f[0] + '<span class="x">' + f[1] + '</span></span><span class="d" aria-hidden="true"></span><span class="s' + (S.selos[i] ? ' ok' : '') + '">' + (S.selos[i] ? 'selo conquistado' : 'a jogar') + '</span></button></li>').join('') + '</ol></section>';
}
function vTabela(lote, v) {
  const em = (arr, i) => arr && (i === arr[0] || i === arr[1]);
  return '<div class="scroll"><table class="lote"><thead><tr><th>#</th><th>id</th><th>zona</th><th>seção</th><th>horário</th><th>situação</th><th>lugar final</th></tr></thead><tbody>' +
    lote.map((r, i) => { let c = ''; if (em(v.bad, i)) c = 'bad'; else if (em(v.swap, i)) c = 'swp'; else if (em(v.cmp, i)) c = 'cmp'; if (v.pivo === i) c += ' piv'; if (v.faixa && (i < v.faixa[0] || i >= v.faixa[1])) c += ' fora';
      return '<tr class="' + c + '"><td>' + (i + 1) + '</td><td>' + r.id + '</td><td><span class="zn z' + Number(r.zona) + '">' + r.zona + '</span></td><td>' + r.secao + '</td><td>' + r.hora + '</td><td>' + r.status.toLowerCase() + '</td><td><span class="barra"><i style="width:' + (ORDEM_FINAL[r.id] / 12 * 100) + '%"></i></span><span class="bn">' + ORDEM_FINAL[r.id] + '</span></td></tr>'; }).join('') + '</tbody></table></div>';
}
function vF1() {
  const f = S.f1, r = f.res, sn = snap(), lote = sn ? sn.map(id => REG[id]) : f.lote, pronto = fim();
  let h = cab(1, 'O Arquivo Embaralhado', 'O lote só é aceito quando estiver ordenado por zona, depois por seção e, em caso de empate, por horário.');
  h += '<section class="card"><div class="form"><div class="campo"><label for="crit">Critério de ordenação</label><select id="crit" data-c="crit">' + Object.keys(CRITERIOS).map(k => '<option value="' + k + '"' + (k === f.crit ? ' selected' : '') + '>' + CRITERIOS[k].nome + '</option>').join('') + '</select></div>' +
    '<div class="campo"><label for="alg">Algoritmo</label><select id="alg" data-c="alg">' + Object.keys(ALGS).map(k => '<option value="' + k + '"' + (k === f.alg ? ' selected' : '') + '>' + ALGS[k].nome + '</option>').join('') + '</select></div>' +
    '<button class="btn pri" data-a="f1-ordenar">Ordenar o lote</button><button class="btn" data-a="f1-reset">Embaralhar de novo</button></div></section>';
  if (r && pronto) h += vMsg(r.ok ? 'Lote ACEITO: está em ordem e nenhum registro se perdeu. Selo 1 conquistado.' : 'Lote RECUSADO. A ordem quebra na posição ' + (r.inv + 1) + ' (linhas destacadas).', r.ok ? 'ok' : 'erro');
  h += '<section class="card"><h2>' + (r ? (pronto ? 'Lote depois da ordenação' : 'Ordenando…') : 'Lote embaralhado') + '</h2>' + vTabela(lote, pronto && r && !r.ok ? { bad: [r.inv, r.inv + 1] } : vis()) +
    '<div class="legenda"><span><i class="qd cmp"></i>comparando</span><span><i class="qd swp"></i>trocou de lugar</span><span><i class="qd bad"></i>fora de ordem</span><span><i class="qd piv"></i>pivô</span></div>';
  if (r && pronto) h += '<div class="stats"><div><span>Algoritmo</span><b>' + r.alg + '</b></div><div><span>Critério</span><b>' + r.crit + '</b></div><div><span>Comparações</span><b>' + r.m.comparacoes + '</b></div><div><span>Movimentações</span><b>' + r.m.movimentacoes + '</b></div></div>';
  h += '</section>';
  if (f.runs.length && pronto) h += '<section class="card"><h2>Execuções desta sessão</h2><div class="scroll"><table><thead><tr><th>Algoritmo</th><th>Critério</th><th>Comparações</th><th>Movimentações</th><th>Resultado</th></tr></thead><tbody>' + f.runs.map(x => '<tr><td>' + x.alg + '</td><td>' + x.crit + '</td><td>' + x.c + '</td><td>' + x.mv + '</td><td>' + (x.ok ? 'aceito' : 'recusado') + '</td></tr>').join('') + '</tbody></table></div></section>';
  return h;
}
function vEv(c, extra, v) { const e = EV[c]; return '<div class="ev' + (e.st === 'DIVERGENTE' ? ' div' : '') + (v.foco === c ? ' foco' : '') + (v.foco2 === c ? ' foco2' : '') + '"><b>' + e.c + '</b><span>' + (e.st === 'DIVERGENTE' ? 'divergente' : 'lacre ' + e.lacre) + '</span>' + (extra ? '<i>' + extra + '</i>' : '') + '</div>'; }
function vF2() {
  const f = S.f2, s = f.st, v = vis(), pronto = fim();
  const sn = snap() || snapTri(s), fila = sn.fila, pilha = sn.pilha, lista = sn.lista, desc = sn.desc;
  let h = cab(2, 'A Central de Triagem', 'Leve todas as evidências CONFERIDAS para a lista de custódia em ordem crescente de lacre. Descarte as DIVERGENTES. A pilha de retenção tem 2 lugares.');
  if (pronto) { h += vMsg(f.msg, f.ok ? (triagemVenceu(s) ? 'ok' : 'info') : 'erro'); if (triagemSemSaida(s)) h += vMsg('Não sobrou jogada útil. Use Desfazer ou reinicie a fase.', 'erro'); }
  h += '<section class="card estr"><div class="zona-e"><h2>Fila de entrada <span class="mut">sai pela frente</span></h2><div class="linha trilho">' + (fila.length ? fila.map((c, i) => vEv(c, i === 0 ? 'frente' : '', v)).join('') : '<span class="vazio">vazia</span>') + '</div></div>' +
    (sn.mao ? '<div class="mao"><span class="mut">em trânsito</span>' + vEv(sn.mao, '', { foco: sn.mao }) + '</div>' : '') +
    '<div class="duas"><div class="zona-e"><h2>Pilha de retenção <span class="mut">' + pilha.length + ' de 2</span></h2><div class="coluna poco">' + (pilha.length ? pilha.map((c, i) => vEv(c, i === 0 ? 'topo' : '', v)).join('') : '<span class="vazio">vazia</span>') + '</div></div>' +
    '<div class="zona-e"><h2>Descarte</h2><div class="linha">' + (desc.length ? desc.map(c => vEv(c, '', v)).join('') : '<span class="vazio">vazio</span>') + '</div></div></div>' +
    '<div class="zona-e"><h2>Lista de custódia <span class="mut">entra pelo fim</span></h2><div class="linha">' + (lista.length ? lista.map(c => vEv(c, '', v)).join('<span class="seta" aria-hidden="true">→</span>') : '<span class="vazio">vazia</span>') + '</div></div></section>';
  h += '<section class="card"><div class="row"><button class="btn" data-a="f2" data-t="consultar">Consultar a frente</button><button class="btn pri" data-a="f2" data-t="aceitar">Aceitar na custódia</button><button class="btn pri" data-a="f2" data-t="reter">Reter na pilha</button><button class="btn pri" data-a="f2" data-t="recuperar">Recuperar da pilha</button><button class="btn pri" data-a="f2" data-t="descartar">Descartar</button><span class="sp"></span><button class="btn" data-a="f2-desfazer">Desfazer</button><button class="btn" data-a="f2-reset">Reiniciar fase</button></div></section>';
  return h;
}
function estadoMapa() { const f = S.f3, sn = snap(); return sn && sn.pos ? sn : snapMapa(f.e, f.caminho); }
function vMapa() {
  const f = S.f3, e = estadoMapa(), v = vis(), sv = v.sv || null, pronto = fim();
  const validas = pronto && e.energia > 0 && e.pos !== DESTINO ? ADJ[e.pos].filter(a => !a.porta || e.pistas.includes(a.porta)).map(a => a.d) : [];
  const noCam = (c, u, w) => { for (let i = 0; i + 1 < c.length; i++) if ((c[i] === u && c[i + 1] === w) || (c[i] === w && c[i + 1] === u)) return true; return false; };
  const sol = (sv && sv.cam) || (pronto && f.solver && f.solver.caminho) || null;
  const eh = (par, u, w) => par && ((par[0] === u && par[1] === w) || (par[0] === w && par[1] === u));
  let g = '';
  ARESTAS.forEach(([u, w, p]) => {
    const a = LOCAIS[u], b = LOCAIS[w]; let x1 = a.x, y1 = a.y, x2 = b.x, y2 = b.y;
    if (a.x === b.x) { y1 += a.y < b.y ? 23 : -23; y2 += a.y < b.y ? -23 : 23; } else if (a.y === b.y) { x1 += a.x < b.x ? 62 : -62; x2 += a.x < b.x ? -62 : 62; } else { x1 += a.x < b.x ? 62 : -62; x2 += a.x < b.x ? -62 : 62; y1 += a.y < b.y ? 12 : -12; y2 += a.y < b.y ? -12 : 12; }
    const aberta = p && e.pistas.includes(p); let cls = 'ar' + (p ? ' ' + p.toLowerCase() + (aberta ? ' aberta' : ' trancada') : '');
    if (eh(v.aresta, u, w)) cls += v.ok ? ' chk-ok' : ' chk-no';
    else if (sv && sv.alvo && eh([sv.exp, sv.alvo], u, w)) cls += sv.dup ? ' chk-no' : ' chk-ok';
    else if (sol && noCam(sol, u, w)) cls += ' sol'; else if (!sv && noCam(e.caminho, u, w)) cls += ' feito';
    g += '<line class="' + cls + '" x1="' + x1 + '" y1="' + y1 + '" x2="' + x2 + '" y2="' + y2 + '"></line>';
    if (p) g += '<text class="porta ' + p.toLowerCase() + '" x="' + ((x1 + x2) / 2 + (a.x === b.x ? 8 : 0)) + '" y="' + ((y1 + y2) / 2 + (a.x === b.x ? 4 : -8)) + '" text-anchor="' + (a.x === b.x ? 'start' : 'middle') + '">' + p + (aberta ? ' aberta' : '') + '</text>';
  });
  Object.keys(LOCAIS).forEach(k => {
    const l = LOCAIS[k], aqui = k === e.pos, pode = validas.includes(k);
    let cls = 'no' + (aqui ? ' aqui' : '') + (pode ? ' pode' : '') + (e.caminho.includes(k) && !aqui ? ' visto' : '');
    if (sv && sv.exp === k) cls += ' exp'; if (sv && sv.alvo === k) cls += sv.dup ? ' alvo-no' : ' alvo';
    g += '<g class="' + cls + '"' + (pode ? ' data-a="f3" data-d="' + k + '" role="button" tabindex="0" aria-label="Ir para ' + k + ', ' + l.nome + '"' : '') + '><rect x="' + (l.x - 62) + '" y="' + (l.y - 23) + '" width="124" height="46" rx="8"></rect><text class="nm" x="' + l.x + '" y="' + (l.y - 3) + '" text-anchor="middle">' + k + ' · ' + l.nome + '</text><text class="sb" x="' + l.x + '" y="' + (l.y + 13) + '" text-anchor="middle">' + (aqui ? 'você está aqui' : l.sub) + '</text>' +
      (l.pista ? '<circle class="pst ' + l.pista.toLowerCase() + (e.pistas.includes(l.pista) ? ' pega' : '') + '" cx="' + (l.x + 50) + '" cy="' + (l.y - 23) + '" r="7"></circle>' : '') + '</g>';
  });
  const me = LOCAIS[e.pos]; g += '<circle class="eu" cx="' + (me.x - 50) + '" cy="' + (me.y - 23) + '" r="8"></circle>';
  return '<svg class="mapa" viewBox="0 0 640 330" role="group" aria-label="Mapa de Verídia. Você está em ' + e.pos + '.">' + g + '</svg>';
}
function vF3() {
  const f = S.f3, e = estadoMapa(), pronto = fim(), sv = vis().sv || null, chegou = e.pos === DESTINO;
  let h = cab(3, 'O Mapa das Seções', 'Saia da Central (A) e chegue à Validação (F). Clique em um local vizinho para andar. Cada movimento gasta 1 de energia, e passagens tracejadas só abrem com a pista certa.');
  h += '<section class="card"><div class="hud"><div class="hb"><span>Energia</span><div class="pips">' + Array.from({ length: ENERGIA }, (_, i) => '<i class="' + (i < e.energia ? 'on' : '') + '"></i>').join('') + '<b>' + e.energia + ' de ' + ENERGIA + '</b></div></div>' +
    '<div class="hb"><span>Pistas</span><div class="pips"><em class="pt seq' + (e.pistas.includes('SEQ') ? ' on' : '') + '">SEQ</em><em class="pt aut' + (e.pistas.includes('AUT') ? ' on' : '') + '">AUT</em></div></div>' +
    '<div class="hb gr"><span>Caminho</span><b>' + e.caminho.join(' → ') + '</b></div></div>' + vMapa() +
    (sv ? '<div class="fronteira"><span class="mut">' + sv.tipo + (sv.tipo === 'Fila' ? ' (a frente está à esquerda)' : ' (o topo está à esquerda)') + '</span><div class="chips">' + (sv.fr.length ? sv.fr.slice(0, 14).map((x, i) => '<span class="chip' + (i === 0 ? ' pri' : '') + '">' + x + '</span>').join('') + (sv.fr.length > 14 ? '<span class="chip">+' + (sv.fr.length - 14) + '</span>' : '') : '<span class="vazio">vazia</span>') + '</div></div>' : '') +
    '<div class="legenda"><span><i class="lg tr"></i>porta trancada</span><span><i class="lg ab"></i>porta aberta</span><span><i class="lg fe"></i>seu caminho</span><span><i class="lg so"></i>caminho do solver</span><span><i class="qd cmp"></i>estado que o solver está examinando</span></div></section>';
  if (pronto) h += vMsg(f.msg, f.tipo === 'erro' ? 'erro' : f.tipo === 'ok' ? 'ok' : 'info');
  h += '<section class="card"><div class="row">' + (chegou ? '' : ADJ[e.pos].map(a => '<button class="btn pri" data-a="f3" data-d="' + a.d + '">Ir para ' + a.d + '</button>').join('')) + '<span class="sp"></span><button class="btn" data-a="f3-desfazer">Desfazer</button><button class="btn" data-a="f3-reset">Reiniciar fase</button></div></section>';
  h += '<section class="card"><h2>Solver</h2><p class="mut">O computador resolve o mapa do início, com ' + ENERGIA + ' de energia, usando as mesmas regras. Acompanhe no mapa qual estado ele examina a cada passo.</p><div class="row"><button class="btn" data-a="f3-solver" data-g="bfs">Resolver com BFS</button><button class="btn" data-a="f3-solver" data-g="dfs">Resolver com DFS</button></div>';
  if (f.solver && pronto) { const r = f.solver; h += '<div class="stats"><div><span>Caminho (' + r.alg + ')</span><b>' + (r.caminho ? r.caminho.join(' → ') : 'sem solução') + '</b></div><div><span>Custo</span><b>' + (r.caminho ? r.caminho.length - 1 : '—') + '</b></div><div><span>Estados expandidos</span><b>' + r.expandidos + '</b></div><div><span>Repetidos barrados</span><b>' + r.repetidos + '</b></div></div>'; }
  return h + '</section>';
}
function vAvl(raiz, foco) {
  if (!raiz) return '<p class="vazio">Árvore vazia. Insira um número.</p>';
  const nos = []; let i = 0, alt = 0; const walk = (n, d, pai) => { if (!n) return; walk(n.e, d + 1, n); n._x = i++; n._d = d; if (d + 1 > alt) alt = d + 1; nos.push([n, pai]); walk(n.d, d + 1, n); }; walk(raiz, 0, null);
  const W = Math.max(320, i * 62), H = alt * 64 + 16, px = n => 31 + n._x * 62 + (W - i * 62) / 2, py = n => 30 + n._d * 64;
  let g = ''; nos.forEach(([n, p]) => { if (p) g += '<line class="ar" x1="' + px(p) + '" y1="' + (py(p) + 20) + '" x2="' + px(n) + '" y2="' + (py(n) - 20) + '"></line>'; });
  nos.forEach(([n]) => { g += '<g class="no avl' + (n.k === foco ? ' exp' : '') + (Math.abs(n.fb) > 1 ? ' ruim' : '') + '"><rect x="' + (px(n) - 27) + '" y="' + (py(n) - 20) + '" width="54" height="40" rx="8"></rect><text class="nm" x="' + px(n) + '" y="' + (py(n) - 3) + '" text-anchor="middle">' + n.k + '</text><text class="sb" x="' + px(n) + '" y="' + (py(n) + 12) + '" text-anchor="middle">h' + n.h + ' · FB ' + (n.fb > 0 ? '+' : '') + n.fb + '</text></g>'; });
  return '<div class="scroll"><svg class="arvore" viewBox="0 0 ' + W + ' ' + H + '" style="width:' + W + 'px;max-width:none" role="img" aria-label="Árvore AVL com ' + nos.length + ' nós">' + g + '</svg></div>';
}
function vF4() {
  const f = S.f4, acabou = f.i >= PARES.length, pronto = fim(), v = vis(), sn = snap();
  const arvore = sn !== undefined && (sn === null || sn.k !== undefined) ? sn : serAvl(f.avl.r);
  let h = cab(4, 'O Cofre dos Estados', 'Um estado é local, pistas, portas e energia. O caminho que levou até ele não conta. Diga se as duas situações são o mesmo estado.');
  if (f.ultimo && pronto) h += vMsg((f.ultimo.certo ? 'Certo. ' : 'Errado. ') + f.ultimo.par.porque, f.ultimo.certo ? 'ok' : 'erro');
  if (acabou && pronto) h += vMsg('Cofre aberto: selo 4 conquistado.', 'ok');
  const par = !pronto && f.animPar ? f.ultimo.par : (acabou ? null : PARES[f.i]);
  if (par) { const sit = (x, lado) => '<div class="sit' + (v.lado === lado ? ' foco' : '') + '"><b>' + x.rot + '</b><span>Local: ' + x.e.pos + ' · ' + LOCAIS[x.e.pos].nome + '</span><span>Pistas: ' + (x.e.pistas.join(', ') || 'nenhuma') + '</span><span>Energia: ' + x.e.energia + '</span></div>';
    h += '<section class="card"><h2>Par ' + (PARES.indexOf(par) + 1) + ' de ' + PARES.length + '</h2><div class="duas">' + sit(par.a, 0) + sit(par.b, 1) + '</div><div class="row"><button class="btn pri" data-a="f4" data-r="iguais">São o mesmo estado</button><button class="btn pri" data-a="f4" data-r="diferentes">São estados diferentes</button><span class="sp"></span><button class="btn" data-a="f4-reset">Reiniciar fase</button></div></section>'; }
  h += '<section class="card"><h2>Laboratório da AVL</h2><p class="mut">Insira números e veja a árvore se reequilibrar. Não vale selo; é para entender as rotações. Nós em vermelho estão desequilibrados.</p><div class="form"><div class="campo"><label for="avlv">Número</label><input id="avlv" type="number" inputmode="numeric" data-c4="val" value="' + esc(f.val) + '"></div><button class="btn pri" data-a="avl-ins">Inserir</button><button class="btn" data-a="avl-seq" data-s="10,20,30">Inserir 10, 20, 30</button><button class="btn" data-a="avl-seq" data-s="30,10,20">Inserir 30, 10, 20</button><button class="btn" data-a="avl-reset">Esvaziar</button></div>' + vAvl(arvore, v.no) +
    (f.log.length && pronto ? '<ul class="log">' + f.log.slice(0, 6).map(l => '<li>' + esc(l) + '</li>').join('') + '</ul>' : '') + '</section>';
  return h;
}
function vF5() {
  const r = S.f5.rel;
  let h = cab(5, 'A Auditoria Final', 'O relatório confere cada etapa pelas regras e compara as duas buscas em três cenários de energia.') + '<div class="row"><button class="btn pri" data-a="f5">Emitir relatório de encerramento</button></div>';
  if (!r) return h;
  h += vMsg(r.tudo ? 'Trilha CONSISTENTE segundo as regras de Verídia. Selo 5 conquistado: o Cofre de Verificação está aberto.' : 'Trilha INCOMPLETA: há etapas ainda não cumpridas.', r.tudo ? 'ok' : 'erro');
  h += '<section class="card"><h2>Verificações</h2><ul class="checks">' + r.checks.map(c => '<li class="' + (c[1] ? 'sim' : 'nao') + '"><b>' + (c[1] ? 'Confere' : 'Pendente') + '</b><span>' + c[0] + ' <span class="mut">(' + c[2] + ')</span></span></li>').join('') + '</ul></section>';
  const mx = Math.max.apply(null, r.linhas.map(x => x.expandidos));
  h += '<section class="card"><h2>BFS contra DFS</h2><p class="mut">Linhas ordenadas por estados expandidos, com o Merge Sort do próprio jogo.</p><div class="scroll"><table><thead><tr><th>Busca</th><th>Energia</th><th>Caminho</th><th>Custo</th><th>Estados expandidos</th><th>Repetidos barrados</th></tr></thead><tbody>' +
    r.linhas.map(x => '<tr><td>' + x.alg + '</td><td>' + x.energia + '</td><td>' + (x.caminho ? x.caminho.join(' → ') : 'sem solução') + '</td><td>' + (x.caminho ? x.caminho.length - 1 : '—') + '</td><td><span class="barra"><i style="width:' + (x.expandidos / mx * 100) + '%"></i></span><span class="bn">' + x.expandidos + '</span></td><td>' + x.repetidos + '</td></tr>').join('') + '</tbody></table></div></section>';
  return h;
}
const IC = {
  ant: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 5h2.5v14H6zM19 5v14l-9.5-7z"/></svg>',
  prox: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15.5 5H18v14h-2.5zM5 5l9.5 7L5 19z"/></svg>',
  play: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4.5v15l12-7.5z"/></svg>',
  pausa: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.5 5h4v14h-4zM13.5 5h4v14h-4z"/></svg>',
  rever: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5V2L7 6l5 4V7a5 5 0 1 1-5 5H5a7 7 0 1 0 7-7z"/></svg>',
  fim: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5l7 7-7 7zM11 5l7 7-7 7zM18.5 5H21v14h-2.5z"/></svg>',
};
function rotuloPasso() { const p = passo(); if (!p) return ''; const x = p.k.split('|'); return x[0] + ' · ' + x[1]; }
function vDock() {
  const n = S.passos.length;
  if (n < 2) return '<div class="dock-in"><p class="tr-vazio">Faça uma jogada para ver a execução passo a passo: a linha do código, a explicação e o jogo andam juntos.</p></div>';
  const tocaIc = S.tocando ? IC.pausa : fim() ? IC.rever : IC.play, tocaTx = S.tocando ? 'Pausar' : fim() ? 'Rever do início' : 'Continuar';
  return '<div class="dock-in"><div class="tr-btns"><button class="ib" data-a="pl" data-v="ant" aria-label="Passo anterior" title="Passo anterior"' + (S.pi === 0 ? ' disabled' : '') + '>' + IC.ant + '</button>' +
    '<button class="ib go" data-a="pl" data-v="toca" aria-label="' + tocaTx + '" title="' + tocaTx + '">' + tocaIc + '</button>' +
    '<button class="ib" data-a="pl" data-v="prox" aria-label="Próximo passo" title="Próximo passo"' + (fim() ? ' disabled' : '') + '>' + IC.prox + '</button>' +
    '<button class="ib" data-a="pl" data-v="fim" aria-label="Ir para o fim" title="Ir para o fim"' + (fim() ? ' disabled' : '') + '>' + IC.fim + '</button></div>' +
    '<div class="tr-scrub"><input type="range" id="scrub" min="0" max="' + (n - 1) + '" value="' + S.pi + '" aria-label="Passo da execução"><div class="tr-meta"><b id="passo-n">Passo ' + (S.pi + 1) + ' de ' + n + '</b><span class="tr-fn" id="passo-fn">' + esc(rotuloPasso()) + '</span></div></div>' +
    '<span class="seg" role="group" aria-label="Velocidade">' + [['lento', 'Lento'], ['normal', 'Normal'], ['rapido', 'Rápido']].map(x => '<button class="' + (S.vel === x[0] ? 'on' : '') + '" data-a="vel" data-v="' + x[0] + '" aria-pressed="' + (S.vel === x[0]) + '">' + x[1] + '</button>').join('') + '</span></div>';
}
function vNotas() {
  const p = S.painel, ps = passo(), temPassos = S.passos.length > 1, pronto = fim();
  let h = '<div class="col-h"><b>Em linguagem simples</b><span>o que está acontecendo</span></div><div class="pc">';
  if (temPassos) h += '<div class="agora" aria-live="polite"><h3>Agora · passo ' + (S.pi + 1) + '</h3><p>' + esc(ps.txt) + '</p></div>';
  if (!temPassos || pronto) h += p.simples.map(s => '<div class="bloco"><h3>' + esc(s[0]) + '</h3><p>' + esc(s[1]) + '</p></div>').join('');
  else h += '<p class="mut peq">O resumo da jogada aparece quando a execução chegar ao fim.</p>';
  return h + '</div>';
}
function vMaquina() {
  const t = S.painel.tec, ps = passo(), temPassos = S.passos.length > 1, pronto = fim();
  const kcod = S.cod || (temPassos ? ps.k : t.foco) || null, ln = temPassos && !S.cod ? linhaDe(ps) : -1;
  let h = '';
  if (kcod && COD[kcod]) { const x = kcod.split('|'), arq = x[0].split('/');
    h += '<div class="m-tab"><span class="f">' + esc(arq[arq.length - 1]) + '</span><span class="fn">' + esc(x[0]) + ' · ' + esc(x[1]) + '</span><span class="st">' + (ln >= 0 ? 'linha ' + (ln + 1) : 'referência') + '</span></div>' +
      '<div class="scroll"><div class="lns">' + COD[kcod].split('\n').map((l, i) => '<div class="ln' + (i === ln ? ' on' : '') + '"><span class="nl">' + (i === ln ? '▶ ' : '') + (i + 1) + '</span><span class="tx">' + (esc(l) || ' ') + '</span></div>').join('') + '</div></div>' +
      '<p class="m-note">Trecho de referência em Python escrito para este protótipo. Na versão final, esta área mostra o código do arquivo do projeto.</p>'; }
  h += '<div class="m-sec"><h3>Conceito em uso</h3><p class="conc">' + esc(t.conceito) + '</p><div class="chips">' + t.chips.map(c => '<span class="chip">' + esc(c) + '</span>').join('') + '</div>' + (t.custo ? '<p>' + esc(t.custo) + '</p>' : '') + '</div>';
  h += '<div class="m-sec"><h3>Funções desta jogada</h3>';
  if (!S.chamadas.length) h += '<p class="mut">Faça uma jogada para ver aqui, em ordem, as funções que ela usou.</p>';
  else h += '<div class="calls">' + S.chamadas.map((c, i) => '<button class="call' + (c.k === kcod ? ' on' : '') + '" data-a="cod" data-k="' + esc(c.k) + '"><span class="ix">' + NUM(i + 1) + '</span><span class="cx"><code><span class="arq">' + esc(c.arq) + ' ·</span> ' + esc(c.fn) + '()</code><span class="mut">' + esc(NOTA[c.k] || '') + (c.n > 1 ? ' · chamada ' + c.n + ' vezes' : '') + '</span></span></button>').join('') + '</div>';
  h += '</div>';
  if (t.extra && t.extra.length && pronto) h += '<div class="m-sec"><h3>Valores ao fim da jogada</h3><dl class="kv">' + t.extra.map(x => '<div><dt>' + esc(x[0]) + '</dt><dd>' + esc(x[1]) + '</dd></div>').join('') + '</dl></div>';
  return h;
}
function desenhar(semDock) {
  const telas = { inicio: vInicio, 'fase-1': vF1, 'fase-2': vF2, 'fase-3': vF3, 'fase-4': vF4, 'fase-5': vF5 };
  document.getElementById('nav').innerHTML = vNav();
  document.getElementById('selos').innerHTML = vSelos();
  document.getElementById('jogo').innerHTML = (telas[S.rota] || vInicio)();
  document.getElementById('notas').innerHTML = vNotas();
  document.getElementById('maquina').innerHTML = vMaquina();
  if (semDock) { const a = document.getElementById('passo-n'), b = document.getElementById('passo-fn'); if (a) a.textContent = 'Passo ' + (S.pi + 1) + ' de ' + S.passos.length; if (b) b.textContent = rotuloPasso(); }
  else document.getElementById('dock').innerHTML = vDock();
}

/* ===== Eventos ===== */
function agir(el) {
  const a = el.dataset.a;
  if (a === 'ir') return ir(el.dataset.r);
  if (a === 'cod') { parar(); S.cod = S.cod === el.dataset.k ? null : el.dataset.k; return desenhar(); }
  if (a === 'vel') { S.vel = el.dataset.v; if (S.tocando) agendar(); return desenhar(); }
  if (a === 'pl') { const v = el.dataset.v; S.cod = null;
    if (v === 'ant') { parar(); if (S.pi > 0) S.pi--; }
    else if (v === 'prox') { parar(); if (!fim()) S.pi++; }
    else if (v === 'fim') { parar(); S.pi = S.passos.length - 1; }
    else if (S.tocando) parar(); else { if (fim()) S.pi = 0; S.tocando = true; agendar(); }
    return desenhar(); }
  parar(); S.selosAntes = S.selos.slice();
  if (a === 'f1-ordenar') f1Ordenar();
  else if (a === 'f1-reset') { resetF1(); rastro(); INTRO['fase-1'](); }
  else if (a === 'f2') f2Jogar(el.dataset.t);
  else if (a === 'f2-desfazer') f2Desfazer();
  else if (a === 'f2-reset') { resetF2(); rastro(); INTRO['fase-2'](); }
  else if (a === 'f3') f3Mover(el.dataset.d);
  else if (a === 'f3-desfazer') f3Desfazer();
  else if (a === 'f3-reset') { resetF3(); rastro(); INTRO['fase-3'](); }
  else if (a === 'f3-solver') f3Solver(el.dataset.g);
  else if (a === 'f4') f4Responder(el.dataset.r);
  else if (a === 'f4-reset') { const avl = S.f4.avl, log = S.f4.log, val = S.f4.val; resetF4(); S.f4.avl = avl; S.f4.log = log; S.f4.val = val; rastro(); INTRO['fase-4'](); }
  else if (a === 'avl-ins') { const v = parseInt(S.f4.val, 10); if (!isNaN(v)) f4Inserir([v]); }
  else if (a === 'avl-seq') f4Inserir(el.dataset.s.split(',').map(Number));
  else if (a === 'avl-reset') { S.f4.avl = new AVL(); S.f4.avl.trace = true; S.f4.log = []; rastro(); INTRO['fase-4'](); }
  else if (a === 'f5') f5Emitir();
  desenhar();
}
document.addEventListener('click', ev => { const el = ev.target.closest('[data-a]'); if (el && !el.disabled) agir(el); });
document.addEventListener('keydown', ev => { if ((ev.key === 'Enter' || ev.key === ' ') && ev.target.matches && ev.target.matches('g[data-a]')) { ev.preventDefault(); agir(ev.target); } });
document.addEventListener('change', ev => { const c = ev.target.dataset && ev.target.dataset.c; if (c) S.f1[c] = ev.target.value; });
document.addEventListener('input', ev => { const t = ev.target; if (t.id === 'scrub') { parar(); S.cod = null; S.pi = Number(t.value); desenhar(true); return; } const c = t.dataset && t.dataset.c4; if (c) S.f4[c] = t.value; });
document.addEventListener('change', ev => { if (ev.target.id === 'scrub') desenhar(); });
document.addEventListener('keydown', ev => { const tg = ev.target.tagName; if (tg === 'INPUT' || tg === 'SELECT' || tg === 'TEXTAREA' || S.passos.length < 2) return; if (ev.key === 'ArrowRight' && !fim()) { parar(); S.cod = null; S.pi++; desenhar(); } else if (ev.key === 'ArrowLeft' && S.pi > 0) { parar(); S.cod = null; S.pi--; desenhar(); } });
window.addEventListener('hashchange', () => { const r = location.hash.slice(1); if (r && r !== S.rota && (r === 'inicio' || /^fase-[1-5]$/.test(r))) ir(r); });
(function () { const r = location.hash.slice(1); S.rota = (r === 'inicio' || /^fase-[1-5]$/.test(r)) ? r : 'inicio'; rastro(); (INTRO[S.rota])(); desenhar(); })();
