/* Urna Lógica na web.
   Esta página só desenha. Quem joga é o servidor: cada clique pede uma ação
   em /api/acao e recebe de volta o estado do jogo e os passos gravados da
   execução real do código Python. Nenhuma regra de jogo existe aqui. */

/* ===== Estado da página ===== */
const FASES = ['Arquivo', 'Triagem', 'Mapa', 'Cofre', 'Auditoria'];
const VELS = { lento: 650, normal: 260, rapido: 80 };
const S = {
  rota: 'inicio', seed: null, selos: [false, false, false, false, false], selosAntes: null,
  intros: {}, f1: null, f2: null, f3: null, f4: null, f5: null,
  instrucoes: [],     // blocos de texto da tela de Instruções
  resultados: null,   // selos, reinícios e histórico, para a tela de Resultados
  encerrado: null,    // mensagem do servidor depois de Sair; a partir daí a página não joga mais
  escolha: { criterio: 'zona', algoritmo: 'bubble', numero: '40' },
  painel: { resumo: [], tecnico: { conceito: '', chips: [], custo: null, valores: [], chamadas: [] } },
  passos: [], pi: 0, tocando: false, vel: 'normal', timer: null,
  cod: null,          // função escolhida na lista "Funções desta jogada", ou null para seguir o passo
  fontes: {},         // cache do código-fonte: "arquivo|funcao" -> resposta de /api/fonte
  aviso: null,        // mensagem de erro de comunicação com o servidor
  msg: null,          // mensagem da última jogada: { texto, ok }
};

const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const NUM = n => String(n).padStart(2, '0');

/* ===== Conversa com o servidor ===== */
async function pedir(caminho, corpo) {
  const opcoes = corpo ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(corpo) } : {};
  const resposta = await fetch(caminho, opcoes);
  const dados = await resposta.json();
  if (!resposta.ok) throw new Error(dados.erro || 'erro no servidor');
  return dados;
}
async function carregarJogo() {
  const jogo = await pedir('/api/jogo');
  S.seed = jogo.seed; S.selos = jogo.selos; S.intros = jogo.intros; S.f1 = jogo.fases['1']; S.f2 = jogo.fases['2']; S.f3 = jogo.fases['3']; S.f4 = jogo.fases['4']; S.f5 = jogo.fases['5'];
  S.instrucoes = jogo.instrucoes; S.resultados = jogo.resultados;
  document.getElementById('lote-id').textContent = 'lote ' + jogo.seed;
}
async function acao(fase, tipo, params) {
  parar(); S.selosAntes = S.selos.slice(); S.aviso = null;
  try {
    const r = await pedir('/api/acao', { fase, tipo, params: params || {} });
    S.selos = r.selos; S.msg = tipo === 'reiniciar' || tipo === 'avl_esvaziar' ? null : { texto: r.mensagem, ok: r.ok };
    S['f' + fase] = r.estado;
    painel(r.resumo, r.tecnico, r.passos);
  } catch (erro) {
    S.aviso = 'Não foi possível falar com o servidor: ' + erro.message;
  }
  desenhar();
}
/* Código-fonte real de uma função, buscado uma vez e guardado. */
const chaveFonte = f => f.arquivo + '|' + f.funcao;
function fonteDe(f) {
  const k = chaveFonte(f);
  if (S.fontes[k] === undefined) {
    S.fontes[k] = null;   // marca "pedido em andamento"
    pedir('/api/fonte?arquivo=' + encodeURIComponent(f.arquivo) + '&funcao=' + encodeURIComponent(f.funcao))
      .then(d => { S.fontes[k] = d; desenhar(true); })
      .catch(() => { S.fontes[k] = { linha_inicial: 1, linhas: ['(não foi possível carregar este trecho)'] }; desenhar(true); });
  }
  return S.fontes[k];
}

/* ===== Painéis e reprodução dos passos ===== */
function painel(resumo, tecnico, passos) {
  S.painel = { resumo, tecnico }; S.cod = null;
  S.passos = passos || []; S.pi = 0; parar();
  if (S.passos.length > 1) { S.tocando = true; agendar(); }
}
const fim = () => S.pi >= S.passos.length - 1;
const temSelo = i => (fim() ? S.selos : (S.selosAntes || S.selos))[i];
const passo = () => S.passos[S.pi] || null;
const vis = () => (passo() ? passo().vis : {});
/* O "retrato" do jogo no passo atual é o último snap gravado até ele. */
function snap() { for (let i = Math.min(S.pi, S.passos.length - 1); i >= 0; i--) if (S.passos[i].vis.snap !== undefined) return S.passos[i].vis.snap; return undefined; }
function atraso() { const base = VELS[S.vel]; return S.vel === 'lento' ? base : Math.max(40, Math.min(base, 14000 / Math.max(1, S.passos.length))); }
function parar() { if (S.timer) clearTimeout(S.timer); S.timer = null; S.tocando = false; }
function agendar() {
  if (S.timer) clearTimeout(S.timer);
  S.timer = setTimeout(() => {
    if (!S.tocando) return;
    if (fim()) { parar(); desenhar(); return; }
    S.pi++; S.cod = null;
    if (fim()) parar(); else agendar();
    desenhar();
  }, atraso());
}
/* `alvo` é opcional: o id de uma parte da tela para onde rolar (o Solver, na Fase 3). */
function ir(rota, alvo) {
  S.rota = rota; S.aviso = null; S.msg = null;
  const intro = S.intros[rota] || S.intros.inicio;
  painel(intro.resumo, Object.assign({ chamadas: [] }, intro.tecnico), []);
  desenhar();
  try { history.replaceState(null, '', '#' + rota); } catch (e) { location.hash = rota; }
  window.scrollTo(0, 0);
  const parte = alvo ? document.getElementById(alvo) : null;
  if (parte) parte.scrollIntoView();
  /* Os resultados mudam a cada jogada: ao abrir a tela, pede ao servidor os dados de agora. */
  if (rota === 'resultados') carregarJogo().then(() => desenhar()).catch(erro => { S.aviso = 'Não foi possível falar com o servidor: ' + erro.message; desenhar(); });
}
const rotaValida = r => r === 'inicio' || r === 'instrucoes' || r === 'resultados' || r === 'sair' || /^fase-[1-5]$/.test(r);

/* ===== Desenho: cabeçalho, navegação e tela inicial ===== */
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
  const itens = [['O Arquivo Embaralhado', 'Ordene 12 registros com Bubble, Merge ou Quick Sort.'], ['A Central de Triagem', 'Mova evidências entre fila, pilha e lista ligada.'], ['O Mapa das Seções', 'Atravesse um grafo com portas e pistas, ou peça ao solver.'], ['O Cofre dos Estados', 'Reconheça estados iguais e veja a AVL se equilibrar.'], ['A Auditoria Final', 'Emita o relatório e compare BFS com DFS.']];
  return '<header class="hero"><p class="eyebrow"><span class="code-tag">CIV</span>Processo de verificação · Verídia, 2042</p><h1 class="mega">O enigma da eleição de Verídia</h1><p class="lead">Uma falha de sincronização embaralhou os registros da auditoria de Verídia, uma cidade fictícia. Recupere os cinco selos, um por fase. Nada aqui se refere a eleições reais.</p>' +
    '<div class="row" role="group" aria-label="Menu inicial"><button class="btn pri" data-a="ir" data-r="fase-1">Jogar</button><button class="btn" data-a="ir" data-r="fase-3" data-alvo="solver">Resolver</button><button class="btn" data-a="ir" data-r="instrucoes">Instruções</button><button class="btn" data-a="ir" data-r="resultados">Resultados</button><button class="btn" data-a="ir" data-r="sair">Sair</button></div></header>' +
    '<section class="card"><h2>Índice do processo</h2><ol class="indice">' +
    itens.map((f, i) => '<li><button data-a="ir" data-r="fase-' + (i + 1) + '"><span class="n">' + NUM(i + 1) + '</span><span class="t">' + f[0] + '<span class="x">' + f[1] + '</span></span><span class="d" aria-hidden="true"></span><span class="s' + (S.selos[i] ? ' ok' : '') + '">' + (S.selos[i] ? 'selo conquistado' : 'a jogar') + '</span></button></li>').join('') + '</ol></section>';
}

/* ===== Desenho: Instruções, Resultados e Sair ===== */
function cabMenu(titulo, lead) {
  return '<header class="cab"><div class="cab-l"><p class="eyebrow"><span class="code-tag">CIV</span>Menu inicial</p><h1>' + titulo + '</h1><p class="lead">' + lead + '</p></div></header>';
}
const voltar = '<div class="row"><button class="btn" data-a="ir" data-r="inicio">Voltar ao início</button></div>';
function vInstrucoes() {
  return cabMenu('Instruções', 'O que cada fase pede e como usar esta página.') +
    S.instrucoes.map(b => '<section class="card"><h2>' + esc(b.titulo) + '</h2><p>' + esc(b.texto) + '</p></section>').join('') + voltar;
}
function vResultados() {
  const r = S.resultados;
  let h = cabMenu('Resultados', 'Selos, reinícios e histórico de ações desta partida (seed ' + S.seed + ').');
  h += '<section class="card"><h2>Selos de auditoria</h2><div class="scroll"><table><thead><tr><th>Fase</th><th>Selo</th><th>Reinícios</th></tr></thead><tbody>' +
    r.fases.map(f => '<tr><td>' + f.numero + ' · ' + esc(f.nome) + '</td><td>' + (f.selo ? 'conquistado' : 'pendente') + '</td><td>' + f.reinicios + '</td></tr>').join('') + '</tbody></table></div>' +
    '<p><b>Cofre de Verificação: ' + (r.cofre_aberto ? 'ABERTO' : 'fechado') + '.</b> ' + (r.cofre_aberto ? 'Os cinco selos estão reunidos.' : 'Ele abre quando os cinco selos estiverem reunidos.') + '</p></section>';
  h += '<section class="card"><h2>Histórico de ações (' + r.historico.length + ')</h2>' +
    (r.historico.length ? '<ol class="log">' + r.historico.map(l => '<li>' + esc(l) + '</li>').join('') + '</ol>' : '<p class="vazio">Nenhuma ação registrada ainda.</p>') + '</section>';
  return h + voltar;
}
function vSair() {
  return cabMenu('Sair', 'Encerrar a partida desliga o servidor do jogo.') +
    '<section class="card"><p>Os selos e o histórico desta partida não são guardados. Para jogar de novo, será preciso rodar <code>python main.py --web</code> outra vez.</p><div class="row"><button class="btn pri" data-a="sair">Encerrar a partida</button><button class="btn" data-a="ir" data-r="inicio">Voltar ao início</button></div></section>';
}

/* ===== Desenho: Fase 1 ===== */
function vTabela(lote, v) {
  const f = S.f1, total = f.lote.length;
  const em = (arr, i) => arr && (i === arr[0] || i === arr[1]);
  return '<div class="scroll"><table class="lote"><thead><tr><th>#</th><th>id</th><th>zona</th><th>seção</th><th>horário</th><th>situação</th><th>lugar final</th></tr></thead><tbody>' +
    lote.map((r, i) => {
      let c = '';
      if (em(v.bad, i)) c = 'bad'; else if (em(v.swap, i)) c = 'swp'; else if (em(v.cmp, i)) c = 'cmp';
      if (v.pivo === i) c += ' piv';
      if (v.faixa && (i < v.faixa[0] || i >= v.faixa[1])) c += ' fora';
      const lugar = f.ordem_final[r.id];
      return '<tr class="' + c + '"><td>' + (i + 1) + '</td><td>' + esc(r.id) + '</td><td><span class="zn z' + r.zona + '">' + NUM(r.zona) + '</span></td><td>' + String(r.secao).padStart(3, '0') + '</td><td>' + esc(r.hora) + '</td><td>' + esc(r.status.toLowerCase()) + '</td><td><span class="barra"><i style="width:' + (lugar / total * 100) + '%"></i></span><span class="bn">' + lugar + '</span></td></tr>';
    }).join('') + '</tbody></table></div>';
}
function vF1() {
  const f = S.f1, r = f.resultado, sn = snap(), pronto = fim();
  const porId = {}; f.lote.forEach(reg => porId[reg.id] = reg);
  const lote = sn ? sn.map(id => porId[id]) : f.lote;
  const opcoes = (lista, atual) => lista.map(o => '<option value="' + o.chave + '"' + (o.chave === atual ? ' selected' : '') + '>' + esc(o.nome) + '</option>').join('');
  let h = cab(1, 'O Arquivo Embaralhado', 'O lote só é aceito quando estiver ordenado por zona, depois por seção e, em caso de empate, por horário.');
  h += '<section class="card"><div class="form"><div class="campo"><label for="crit">Critério de ordenação</label><select id="crit" data-c="criterio">' + opcoes(f.criterios, S.escolha.criterio) + '</select></div>' +
    '<div class="campo"><label for="alg">Algoritmo</label><select id="alg" data-c="algoritmo">' + opcoes(f.algoritmos, S.escolha.algoritmo) + '</select></div>' +
    '<button class="btn pri" data-a="f1-ordenar">Ordenar o lote</button><button class="btn" data-a="f1-reset">Embaralhar de novo</button></div></section>';
  if (S.msg && pronto) h += vMsg(S.msg.texto, S.msg.ok ? 'ok' : 'erro');
  const destaque = pronto && r && !r.ok && r.inversao !== null ? { bad: [r.inversao, r.inversao + 1] } : vis();
  h += '<section class="card"><h2>' + (r ? (pronto ? 'Lote depois da ordenação' : 'Ordenando…') : 'Lote embaralhado') + '</h2>' + vTabela(lote, destaque) +
    '<div class="legenda"><span><i class="qd cmp"></i>comparando</span><span><i class="qd swp"></i>trocou de lugar</span><span><i class="qd bad"></i>fora de ordem</span><span><i class="qd piv"></i>pivô</span></div>';
  if (r && pronto) h += '<div class="stats"><div><span>Algoritmo</span><b>' + esc(r.algoritmo) + '</b></div><div><span>Critério</span><b>' + esc(r.criterio) + '</b></div><div><span>Comparações</span><b>' + r.comparacoes + '</b></div><div><span>Movimentações</span><b>' + r.movimentacoes + '</b></div></div>';
  h += '</section>';
  if (f.execucoes.length && pronto) h += '<section class="card"><h2>Execuções desta sessão</h2><div class="scroll"><table><thead><tr><th>Algoritmo</th><th>Critério</th><th>Comparações</th><th>Movimentações</th><th>Resultado</th></tr></thead><tbody>' + f.execucoes.map(x => '<tr><td>' + esc(x.algoritmo) + '</td><td>' + esc(x.criterio) + '</td><td>' + x.comparacoes + '</td><td>' + x.movimentacoes + '</td><td>' + (x.ok ? 'aceito' : 'recusado') + '</td></tr>').join('') + '</tbody></table></div></section>';
  return h;
}

/* ===== Desenho: Fase 2 ===== */
function vEv(c, extra, v) {
  const e = S.f2.evidencias[c], div = e.status === 'DIVERGENTE';
  return '<div class="ev' + (div ? ' div' : '') + (v.foco === c ? ' foco' : '') + (v.foco2 === c ? ' foco2' : '') + '"><b>' + esc(c) + '</b><span>' + (div ? 'divergente' : 'lacre ' + e.lacre) + '</span>' + (extra ? '<i>' + extra + '</i>' : '') + '</div>';
}
function vF2() {
  const f = S.f2, v = vis(), pronto = fim(), sn = snap() || f;
  const fila = sn.fila, pilha = sn.pilha, lista = sn.lista, desc = sn.desc;
  let h = cab(2, 'A Central de Triagem', 'Leve todas as evidências CONFERIDAS para a lista de custódia em ordem crescente de lacre. Descarte as DIVERGENTES. A pilha de retenção tem ' + f.capacidade + ' lugares.');
  if (pronto) {
    if (S.msg) h += vMsg(S.msg.texto, S.msg.ok ? (f.venceu ? 'ok' : 'info') : 'erro');
    if (f.sem_saida) h += vMsg('Não sobrou jogada útil. Use Desfazer ou reinicie a fase.', 'erro');
  }
  h += '<section class="card estr"><div class="zona-e"><h2>Fila de entrada <span class="mut">sai pela frente</span></h2><div class="linha trilho">' + (fila.length ? fila.map((c, i) => vEv(c, i === 0 ? 'frente' : '', v)).join('') : '<span class="vazio">vazia</span>') + '</div></div>' +
    (sn.mao ? '<div class="mao"><span class="mut">em trânsito</span>' + vEv(sn.mao, '', { foco: sn.mao }) + '</div>' : '') +
    '<div class="duas"><div class="zona-e"><h2>Pilha de retenção <span class="mut">' + pilha.length + ' de ' + f.capacidade + '</span></h2><div class="coluna poco">' + (pilha.length ? pilha.map((c, i) => vEv(c, i === 0 ? 'topo' : '', v)).join('') : '<span class="vazio">vazia</span>') + '</div></div>' +
    '<div class="zona-e"><h2>Descarte</h2><div class="linha">' + (desc.length ? desc.map(c => vEv(c, '', v)).join('') : '<span class="vazio">vazio</span>') + '</div></div></div>' +
    '<div class="zona-e"><h2>Lista de custódia <span class="mut">entra pelo fim</span></h2><div class="linha">' + (lista.length ? lista.map(c => vEv(c, '', v)).join('<span class="seta" aria-hidden="true">→</span>') : '<span class="vazio">vazia</span>') + '</div></div></section>';
  h += '<section class="card"><div class="row"><button class="btn" data-a="f2" data-t="consultar">Consultar a frente</button><button class="btn pri" data-a="f2" data-t="aceitar">Aceitar na custódia</button><button class="btn pri" data-a="f2" data-t="reter">Reter na pilha</button><button class="btn pri" data-a="f2" data-t="recuperar">Recuperar da pilha</button><button class="btn pri" data-a="f2" data-t="descartar">Descartar</button><span class="sp"></span><button class="btn" data-a="f2" data-t="desfazer">Desfazer</button><button class="btn" data-a="f2" data-t="reiniciar">Reiniciar fase</button></div></section>';
  return h;
}

/* ===== Desenho: Fase 3 ===== */
/* Posição de cada local no desenho. É só layout: as ligações, portas e pistas vêm do servidor. */
const POSICAO = { A: [78, 165], B: [236, 60], C: [236, 270], D: [398, 60], E: [398, 270], F: [560, 270], G: [236, 165], H: [560, 60], I: [560, 165] };
function locaisDoMapa() {
  const m = S.f3.mapa, locais = {};
  m.locais.forEach((l, i) => {
    const p = POSICAO[l.id] || [80 + (i % 4) * 160, 60 + Math.floor(i / 4) * 105];
    const curto = l.nome.length > 13 ? l.nome.split(' ').pop() : l.nome;   // nomes longos não cabem na caixa
    const sub = l.id === m.inicio ? 'início' : l.id === m.destino ? 'destino' : l.pista ? 'guarda a pista ' + l.pista : '';
    locais[l.id] = { nome: curto, pista: l.pista, x: p[0], y: p[1], sub };
  });
  return locais;
}
function estadoMapa() { const sn = snap(); return sn && sn.pos ? sn : S.f3.estado; }
function vMapa() {
  const f = S.f3, m = f.mapa, LOCAIS = locaisDoMapa(), e = estadoMapa(), v = vis(), sv = v.sv || null, pronto = fim();
  const validas = pronto && e.pos === f.estado.pos && !f.chegou ? f.validos : [];
  const noCam = (c, u, w) => { for (let i = 0; i + 1 < c.length; i++) if ((c[i] === u && c[i + 1] === w) || (c[i] === w && c[i + 1] === u)) return true; return false; };
  const sol = (sv && sv.cam) || (pronto && f.solver && f.solver.caminho) || null;
  const eh = (par, u, w) => par && ((par[0] === u && par[1] === w) || (par[0] === w && par[1] === u));
  let g = '';
  m.arestas.forEach(([u, w, p]) => {
    const a = LOCAIS[u], b = LOCAIS[w]; let x1 = a.x, y1 = a.y, x2 = b.x, y2 = b.y;
    if (a.x === b.x) { y1 += a.y < b.y ? 23 : -23; y2 += a.y < b.y ? -23 : 23; } else if (a.y === b.y) { x1 += a.x < b.x ? 62 : -62; x2 += a.x < b.x ? -62 : 62; } else { x1 += a.x < b.x ? 62 : -62; x2 += a.x < b.x ? -62 : 62; y1 += a.y < b.y ? 12 : -12; y2 += a.y < b.y ? -12 : 12; }
    const aberta = p && e.pistas.includes(p); let cls = 'ar' + (p ? ' ' + p.toLowerCase() + (aberta ? ' aberta' : ' trancada') : '');
    if (eh(v.aresta, u, w)) cls += v.ok ? ' chk-ok' : ' chk-no';
    else if (sv && sv.alvo && eh([sv.exp, sv.alvo], u, w)) cls += sv.dup ? ' chk-no' : ' chk-ok';
    else if (sol && noCam(sol, u, w)) cls += ' sol'; else if (!sv && noCam(e.caminho, u, w)) cls += ' feito';
    g += '<line class="' + cls + '" x1="' + x1 + '" y1="' + y1 + '" x2="' + x2 + '" y2="' + y2 + '"></line>';
    if (p) g += '<text class="porta ' + p.toLowerCase() + '" x="' + ((x1 + x2) / 2 + (a.x === b.x ? 8 : 0)) + '" y="' + ((y1 + y2) / 2 + (a.x === b.x ? 4 : -8)) + '" text-anchor="' + (a.x === b.x ? 'start' : 'middle') + '">' + esc(p) + (aberta ? ' aberta' : '') + '</text>';
  });
  Object.keys(LOCAIS).forEach(k => {
    const l = LOCAIS[k], aqui = k === e.pos, pode = validas.includes(k);
    let cls = 'no' + (aqui ? ' aqui' : '') + (pode ? ' pode' : '') + (e.caminho.includes(k) && !aqui ? ' visto' : '');
    if (sv && sv.exp === k) cls += ' exp'; if (sv && sv.alvo === k) cls += sv.dup ? ' alvo-no' : ' alvo';
    g += '<g class="' + cls + '"' + (pode ? ' data-a="f3" data-d="' + k + '" role="button" tabindex="0" aria-label="Ir para ' + k + ', ' + esc(l.nome) + '"' : '') + '><rect x="' + (l.x - 62) + '" y="' + (l.y - 23) + '" width="124" height="46" rx="8"></rect><text class="nm" x="' + l.x + '" y="' + (l.y - 3) + '" text-anchor="middle">' + k + ' · ' + esc(l.nome) + '</text><text class="sb" x="' + l.x + '" y="' + (l.y + 13) + '" text-anchor="middle">' + (aqui ? 'você está aqui' : esc(l.sub)) + '</text>' +
      (l.pista ? '<circle class="pst ' + l.pista.toLowerCase() + (e.pistas.includes(l.pista) ? ' pega' : '') + '" cx="' + (l.x + 50) + '" cy="' + (l.y - 23) + '" r="7"></circle>' : '') + '</g>';
  });
  const me = LOCAIS[e.pos]; g += '<circle class="eu" cx="' + (me.x - 50) + '" cy="' + (me.y - 23) + '" r="8"></circle>';
  return '<svg class="mapa" viewBox="0 0 640 330" role="group" aria-label="' + esc(m.nome) + '. Você está em ' + e.pos + '.">' + g + '</svg>';
}
function vF3() {
  const f = S.f3, m = f.mapa, e = estadoMapa(), pronto = fim(), sv = vis().sv || null, total = m.energia_inicial;
  const pistasDoMapa = m.locais.filter(l => l.pista).map(l => l.pista);
  let h = cab(3, 'O Mapa das Seções', 'Saia da Central (' + m.inicio + ') e chegue à Validação (' + m.destino + '). Clique em um local vizinho para andar. Cada movimento gasta 1 de energia, e passagens tracejadas só abrem com a pista certa.');
  h += '<section class="card"><div class="hud"><div class="hb"><span>Energia</span><div class="pips">' + Array.from({ length: total }, (_, i) => '<i class="' + (i < e.energia ? 'on' : '') + '"></i>').join('') + '<b>' + e.energia + ' de ' + total + '</b></div></div>' +
    '<div class="hb"><span>Pistas</span><div class="pips">' + pistasDoMapa.map(p => '<em class="pt ' + p.toLowerCase() + (e.pistas.includes(p) ? ' on' : '') + '">' + esc(p) + '</em>').join('') + '</div></div>' +
    '<div class="hb gr"><span>Caminho</span><b>' + e.caminho.join(' → ') + '</b></div></div>' + vMapa() +
    (sv ? '<div class="fronteira"><span class="mut">' + esc(sv.tipo) + (sv.tipo === 'Fila' ? ' (a frente está à esquerda)' : ' (a chamada mais recente está à esquerda)') + '</span><div class="chips">' + (sv.fr.length ? sv.fr.slice(0, 14).map((x, i) => '<span class="chip' + (i === 0 ? ' pri' : '') + '">' + esc(x) + '</span>').join('') + (sv.fr.length > 14 ? '<span class="chip">+' + (sv.fr.length - 14) + '</span>' : '') : '<span class="vazio">vazia</span>') + '</div></div>' : '') +
    '<div class="legenda"><span><i class="lg tr"></i>porta trancada</span><span><i class="lg ab"></i>porta aberta</span><span><i class="lg fe"></i>seu caminho</span><span><i class="lg so"></i>caminho do solver</span><span><i class="qd cmp"></i>estado que o solver está examinando</span></div></section>';
  if (pronto && S.msg) h += vMsg(S.msg.texto, S.msg.ok ? 'ok' : 'erro');
  if (pronto && f.sem_saida) h += vMsg('Sem movimentos possíveis a partir daqui. Use Desfazer ou reinicie a fase.', 'erro');
  h += '<section class="card"><div class="row">' + (f.chegou ? '' : f.vizinhos.map(a => '<button class="btn pri" data-a="f3" data-d="' + a.destino + '">Ir para ' + a.destino + '</button>').join('')) + '<span class="sp"></span><button class="btn" data-a="f3-desfazer">Desfazer</button><button class="btn" data-a="f3-reset">Reiniciar fase</button></div></section>';
  h += '<section class="card" id="solver"><h2>Solver</h2><p class="mut">O computador resolve o mapa do início, com ' + total + ' de energia, usando as mesmas regras. Acompanhe no mapa qual estado ele examina a cada passo.</p><div class="row"><button class="btn" data-a="f3-solver" data-g="bfs">Resolver com BFS</button><button class="btn" data-a="f3-solver" data-g="dfs">Resolver com DFS</button></div>';
  if (f.solver && pronto) { const r = f.solver; h += '<div class="stats"><div><span>Caminho (' + esc(r.algoritmo) + ')</span><b>' + (r.caminho ? r.caminho.join(' → ') : 'sem solução') + '</b></div><div><span>Custo</span><b>' + (r.caminho ? r.custo : '—') + '</b></div><div><span>Estados expandidos</span><b>' + r.expandidos + '</b></div><div><span>Repetidos barrados</span><b>' + r.repetidos + '</b></div><div><span>Tempo</span><b>' + r.tempo_ms.toFixed(3) + ' ms</b></div></div>' +
    '<h3>Árvore de busca</h3><p class="mut">Cada linha é um estado, escrito como local/energia+pistas, recuado sob o estado de onde o solver chegou a ele. Em destaque, o caminho encontrado. Os riscados são estados repetidos, que a AVL barrou.</p>' +
    '<div class="scroll"><ul class="busca">' + r.arvore.map(n => '<li class="' + (n.caminho ? 'cam' : n.repetido ? 'rep' : '') + '" style="margin-left:' + (n.nivel * 20) + 'px">' + esc(n.rotulo) + (n.caminho ? ' <span class="mut">caminho</span>' : n.repetido ? ' <span class="mut">repetido</span>' : '') + '</li>').join('') + '</ul></div>'; }
  return h + '</section>';
}

/* ===== Desenho: Fase 4 ===== */
function vAvl(raiz, foco) {
  if (!raiz) return '<p class="vazio">Árvore vazia. Insira um número.</p>';
  /* Posição de cada nó: a coluna vem do percurso em ordem; a linha, da profundidade. */
  const nos = []; let i = 0, alt = 0;
  const andar = (n, d, pai) => { if (!n) return; andar(n.e, d + 1, n); n._x = i++; n._d = d; if (d + 1 > alt) alt = d + 1; nos.push([n, pai]); andar(n.d, d + 1, n); };
  andar(raiz, 0, null);
  const W = Math.max(320, i * 62), H = alt * 64 + 16, px = n => 31 + n._x * 62 + (W - i * 62) / 2, py = n => 30 + n._d * 64;
  let g = '';
  nos.forEach(([n, p]) => { if (p) g += '<line class="ar" x1="' + px(p) + '" y1="' + (py(p) + 20) + '" x2="' + px(n) + '" y2="' + (py(n) - 20) + '"></line>'; });
  nos.forEach(([n]) => { g += '<g class="no avl' + (n.k === foco ? ' exp' : '') + (Math.abs(n.fb) > 1 ? ' ruim' : '') + '"><rect x="' + (px(n) - 27) + '" y="' + (py(n) - 20) + '" width="54" height="40" rx="8"></rect><text class="nm" x="' + px(n) + '" y="' + (py(n) - 3) + '" text-anchor="middle">' + esc(n.k) + '</text><text class="sb" x="' + px(n) + '" y="' + (py(n) + 12) + '" text-anchor="middle">h' + n.h + ' · FB ' + (n.fb > 0 ? '+' : '') + n.fb + '</text></g>'; });
  return '<div class="scroll"><svg class="arvore" viewBox="0 0 ' + W + ' ' + H + '" style="width:' + W + 'px;max-width:none" role="img" aria-label="Árvore AVL com ' + nos.length + ' nós">' + g + '</svg></div>';
}
function vF4() {
  const f = S.f4, pronto = fim(), v = vis(), sn = snap();
  /* Durante uma inserção no laboratório, o retrato do passo é a própria árvore. */
  const arvore = sn !== undefined && (sn === null || sn.k !== undefined) ? sn : f.arvore;
  const animandoPar = !pronto && S.passos.some(p => p.vis.lado !== undefined);
  let h = cab(4, 'O Cofre dos Estados', 'Um estado é local, pistas, portas e energia. O caminho que levou até ele não conta. Diga se as duas situações são o mesmo estado.');
  if (pronto && S.msg) h += vMsg(S.msg.texto, S.msg.ok ? 'ok' : 'erro');
  const par = animandoPar && f.ultimo ? f.ultimo.par : f.par, numero = animandoPar && f.ultimo ? f.ultimo.numero : f.indice + 1;
  if (par) {
    const sit = (x, lado) => '<div class="sit' + (v.lado === lado ? ' foco' : '') + '"><b>' + esc(x.rot) + '</b><span>Local: ' + esc(x.pos) + ' · ' + esc(x.nome) + '</span><span>Pistas: ' + (x.pistas.join(', ') || 'nenhuma') + '</span><span>Energia: ' + x.energia + '</span></div>';
    h += '<section class="card"><h2>Par ' + numero + ' de ' + f.total + '</h2><div class="duas">' + sit(par.a, 0) + sit(par.b, 1) + '</div><div class="row"><button class="btn pri" data-a="f4" data-r="iguais">São o mesmo estado</button><button class="btn pri" data-a="f4" data-r="diferentes">São estados diferentes</button><span class="sp"></span><button class="btn" data-a="f4-reset">Reiniciar fase</button></div></section>';
  } else {
    h += '<section class="card"><h2>Pares respondidos</h2><p class="mut">Você acertou ' + f.acertos + ' de ' + f.total + ' pares.' + (f.venceu ? '' : ' Para o selo é preciso acertar todos.') + '</p><div class="row"><button class="btn" data-a="f4-reset">Reiniciar fase</button></div></section>';
  }
  h += '<section class="card"><h2>Laboratório da AVL</h2><p class="mut">Insira números e veja a árvore se reequilibrar. Não vale selo; é para entender as rotações. Nós em vermelho estão desequilibrados.</p><div class="form"><div class="campo"><label for="avlv">Número</label><input id="avlv" type="number" inputmode="numeric" data-c="numero" value="' + esc(S.escolha.numero) + '"></div><button class="btn pri" data-a="avl-ins">Inserir</button><button class="btn" data-a="avl-seq" data-s="10,20,30">Inserir 10, 20, 30</button><button class="btn" data-a="avl-seq" data-s="30,10,20">Inserir 30, 10, 20</button><button class="btn" data-a="avl-reset">Esvaziar</button></div>' + vAvl(arvore, v.no) +
    (f.log.length && pronto ? '<ul class="log">' + f.log.map(l => '<li>' + esc(l) + '</li>').join('') + '</ul>' : '') + '</section>';
  return h;
}

/* ===== Desenho: Fase 5 ===== */
function vF5() {
  const r = S.f5.relatorio;
  let h = cab(5, 'A Auditoria Final', 'O relatório confere cada etapa pelas regras e compara as buscas em três cenários de energia.') + '<div class="row"><button class="btn pri" data-a="f5">Emitir relatório de encerramento</button></div>';
  if (!r) return h;
  if (S.msg) h += vMsg(S.msg.texto, S.msg.ok ? 'ok' : 'erro');
  h += '<section class="card"><h2>Verificações</h2><ul class="checks">' + r.verificacoes.map(c => '<li class="' + (c.passou ? 'sim' : 'nao') + '"><b>' + (c.passou ? 'Confere' : 'Pendente') + '</b><span>' + esc(c.descricao) + ' <span class="mut">(' + esc(c.detalhe) + ')</span></span></li>').join('') + '</ul></section>';
  const maior = Math.max.apply(null, r.linhas.map(x => x.expandidos));
  h += '<section class="card"><h2>BFS contra DFS</h2><p class="mut">Linhas ordenadas por estados expandidos, com o Merge Sort do próprio jogo.</p><div class="scroll"><table><thead><tr><th>Busca</th><th>Cenário</th><th>Caminho</th><th>Custo</th><th>Estados expandidos</th><th>Repetidos barrados</th></tr></thead><tbody>' +
    r.linhas.map(x => '<tr><td>' + esc(x.algoritmo) + '</td><td>' + esc(x.cenario) + '</td><td>' + (x.caminho ? x.caminho.join(' → ') : 'sem solução') + '</td><td>' + (x.caminho ? x.custo : '—') + '</td><td><span class="barra"><i style="width:' + (x.expandidos / maior * 100) + '%"></i></span><span class="bn">' + x.expandidos + '</span></td><td>' + x.repetidos + '</td></tr>').join('') + '</tbody></table></div></section>';
  return h;
}

/* ===== Desenho: barra de transporte ===== */
const IC = {
  ant: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 5h2.5v14H6zM19 5v14l-9.5-7z"/></svg>',
  prox: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15.5 5H18v14h-2.5zM5 5l9.5 7L5 19z"/></svg>',
  play: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4.5v15l12-7.5z"/></svg>',
  pausa: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.5 5h4v14h-4zM13.5 5h4v14h-4z"/></svg>',
  rever: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5V2L7 6l5 4V7a5 5 0 1 1-5 5H5a7 7 0 1 0 7-7z"/></svg>',
  fim: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5l7 7-7 7zM11 5l7 7-7 7zM18.5 5H21v14h-2.5z"/></svg>',
};
function rotuloPasso() { const p = passo(); return p ? p.arquivo + ' · ' + p.funcao : ''; }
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

/* ===== Desenho: as duas colunas de explicação ===== */
function vNotas() {
  const p = S.painel, ps = passo(), temPassos = S.passos.length > 1, pronto = fim();
  let h = '<div class="col-h"><b>Em linguagem simples</b><span>o que está acontecendo</span></div><div class="pc">';
  if (S.aviso) h += vMsg(S.aviso, 'erro');
  if (temPassos) h += '<div class="agora" aria-live="polite"><h3>Agora · passo ' + (S.pi + 1) + '</h3><p>' + esc(ps.texto) + '</p></div>';
  if (!temPassos || pronto) h += p.resumo.map(s => '<div class="bloco"><h3>' + esc(s.titulo) + '</h3><p>' + esc(s.texto) + '</p></div>').join('');
  else h += '<p class="mut peq">O resumo da jogada aparece quando a execução chegar ao fim.</p>';
  return h + '</div>';
}
/* Cores do código: o servidor manda cada linha dividida em pedaços [texto, tipo];
   aqui só se escolhe a classe de cor de cada pedaço. Sem pedaços, a linha sai sem cor. */
function pintar(pedacos, linha) {
  if (!pedacos) return esc(linha);
  return pedacos.map(p => p[1] ? '<span class="t-' + p[1] + '">' + esc(p[0]) + '</span>' : esc(p[0])).join('');
}
function vMaquina() {
  const t = S.painel.tecnico, ps = passo(), temPassos = S.passos.length > 1, pronto = fim();
  /* Qual função mostrar: a escolhida na lista, ou a do passo atual, ou a de referência da tela. */
  const alvo = S.cod || (temPassos ? { arquivo: ps.arquivo, funcao: ps.funcao } : t.foco) || null;
  const linhaAtiva = temPassos && !S.cod ? ps.linha : -1;
  let h = '';
  if (alvo) {
    const fonte = fonteDe(alvo), nomeArq = alvo.arquivo.split('/').pop();
    h += '<div class="m-tab"><span class="f">' + esc(nomeArq) + '</span><span class="fn">' + esc(alvo.arquivo) + ' · ' + esc(alvo.funcao) + '</span><span class="st">' + (linhaAtiva >= 0 ? 'linha ' + linhaAtiva : 'código do projeto') + '</span></div>';
    if (!fonte) h += '<div class="scroll"><div class="lns"><div class="ln"><span class="nl"></span><span class="tx">carregando…</span></div></div></div>';
    else h += '<div class="scroll"><div class="lns">' + fonte.linhas.map((l, i) => { const n = fonte.linha_inicial + i, on = n === linhaAtiva;
      return '<div class="ln' + (on ? ' on' : '') + '"><span class="nl">' + (on ? '▶ ' : '') + n + '</span><span class="tx">' + (pintar(fonte.cores && fonte.cores[i], l) || ' ') + '</span></div>'; }).join('') + '</div></div>';
  }
  h += '<div class="m-sec"><h3>Conceito em uso</h3><p class="conc">' + esc(t.conceito) + '</p><div class="chips">' + t.chips.map(c => '<span class="chip">' + esc(c) + '</span>').join('') + '</div>' + (t.custo ? '<p>' + esc(t.custo) + '</p>' : '') + '</div>';
  h += '<div class="m-sec"><h3>Funções desta jogada</h3>';
  const chamadas = t.chamadas || [];
  if (!chamadas.length) h += '<p class="mut">Faça uma jogada para ver aqui, em ordem, as funções que ela usou.</p>';
  else h += '<div class="calls">' + chamadas.map((c, i) => '<button class="call' + (alvo && chaveFonte(c) === chaveFonte(alvo) ? ' on' : '') + '" data-a="cod" data-i="' + i + '"><span class="ix">' + NUM(i + 1) + '</span><span class="cx"><code><span class="arq">' + esc(c.arquivo) + ' ·</span> ' + esc(c.funcao) + '()</code><span class="mut">' + esc(c.nota || '') + (c.n > 1 ? ' · chamada ' + c.n + ' vezes' : '') + '</span></span></button>').join('') + '</div>';
  h += '</div>';
  if (t.valores && t.valores.length && pronto) h += '<div class="m-sec"><h3>Valores ao fim da jogada</h3><dl class="kv">' + t.valores.map(x => '<div><dt>' + esc(x[0]) + '</dt><dd>' + esc(x[1]) + '</dd></div>').join('') + '</dl></div>';
  return h;
}
/* semDock = true evita recriar a barra de transporte enquanto o usuário a arrasta. */
function desenhar(semDock) {
  if (S.encerrado) {   // depois de Sair não há mais servidor: sobra só o aviso
    parar();
    document.getElementById('jogo').innerHTML = '<header class="hero"><h1 class="mega">Partida encerrada</h1><p class="lead">' + esc(S.encerrado) + '</p></header>';
    ['nav', 'notas', 'maquina', 'dock'].forEach(id => { document.getElementById(id).innerHTML = ''; });
    return;
  }
  const telas = { inicio: vInicio, instrucoes: vInstrucoes, resultados: vResultados, sair: vSair, 'fase-1': vF1, 'fase-2': vF2, 'fase-3': vF3, 'fase-4': vF4, 'fase-5': vF5 };
  document.getElementById('nav').innerHTML = vNav();
  document.getElementById('selos').innerHTML = vSelos();
  document.getElementById('jogo').innerHTML = (telas[S.rota] || vInicio)();
  document.getElementById('notas').innerHTML = vNotas();
  document.getElementById('maquina').innerHTML = vMaquina();
  const ativa = document.querySelector('#maquina .ln.on');
  if (ativa) ativa.scrollIntoView({ block: 'nearest' });
  if (semDock) { const a = document.getElementById('passo-n'), b = document.getElementById('passo-fn'); if (a) a.textContent = 'Passo ' + (S.pi + 1) + ' de ' + S.passos.length; if (b) b.textContent = rotuloPasso(); }
  else document.getElementById('dock').innerHTML = vDock();
}

/* ===== Eventos ===== */
function agir(el) {
  const a = el.dataset.a;
  if (a === 'ir') return ir(el.dataset.r, el.dataset.alvo);
  if (a === 'sair') {
    return pedir('/api/sair', {})
      .then(d => { S.encerrado = d.mensagem; desenhar(); })
      .catch(erro => { S.aviso = 'Não foi possível encerrar: ' + erro.message; desenhar(); });
  }
  if (a === 'cod') { const c = S.painel.tecnico.chamadas[Number(el.dataset.i)]; parar(); S.cod = S.cod && chaveFonte(S.cod) === chaveFonte(c) ? null : { arquivo: c.arquivo, funcao: c.funcao }; return desenhar(); }
  if (a === 'vel') { S.vel = el.dataset.v; if (S.tocando) agendar(); return desenhar(); }
  if (a === 'pl') {
    const v = el.dataset.v; S.cod = null;
    if (v === 'ant') { parar(); if (S.pi > 0) S.pi--; }
    else if (v === 'prox') { parar(); if (!fim()) S.pi++; }
    else if (v === 'fim') { parar(); S.pi = S.passos.length - 1; }
    else if (S.tocando) parar(); else { if (fim()) S.pi = 0; S.tocando = true; agendar(); }
    return desenhar();
  }
  if (a === 'f1-ordenar') return acao(1, 'ordenar', { criterio: S.escolha.criterio, algoritmo: S.escolha.algoritmo });
  if (a === 'f1-reset') return acao(1, 'reiniciar');
  if (a === 'f2') return acao(2, el.dataset.t);
  if (a === 'f3') return acao(3, 'mover', { destino: el.dataset.d });
  if (a === 'f3-desfazer') return acao(3, 'desfazer');
  if (a === 'f3-reset') return acao(3, 'reiniciar');
  if (a === 'f3-solver') return acao(3, 'solver', { algoritmo: el.dataset.g });
  if (a === 'f4') return acao(4, 'responder', { resposta: el.dataset.r });
  if (a === 'f4-reset') return acao(4, 'reiniciar');
  if (a === 'avl-ins') { const n = parseInt(S.escolha.numero, 10); if (!isNaN(n)) return acao(4, 'avl_inserir', { valores: [n] }); return; }
  if (a === 'avl-seq') return acao(4, 'avl_inserir', { valores: el.dataset.s.split(',').map(Number) });
  if (a === 'avl-reset') return acao(4, 'avl_esvaziar');
  if (a === 'f5') return acao(5, 'relatorio');
}
document.addEventListener('click', ev => { const el = ev.target.closest('[data-a]'); if (el && !el.disabled) agir(el); });
document.addEventListener('change', ev => { const c = ev.target.dataset && ev.target.dataset.c; if (c) S.escolha[c] = ev.target.value; if (ev.target.id === 'scrub') desenhar(); });
document.addEventListener('input', ev => { const c = ev.target.dataset && ev.target.dataset.c; if (c && ev.target.tagName === 'INPUT') S.escolha[c] = ev.target.value;
  if (ev.target.id === 'scrub') { parar(); S.cod = null; S.pi = Number(ev.target.value); desenhar(true); } });
/* Os locais do mapa são desenhos (SVG): Enter ou espaço valem como clique. */
document.addEventListener('keydown', ev => { if ((ev.key === 'Enter' || ev.key === ' ') && ev.target.matches && ev.target.matches('g[data-a]')) { ev.preventDefault(); agir(ev.target); } });
document.addEventListener('keydown', ev => {
  const tg = ev.target.tagName;
  if (tg === 'INPUT' || tg === 'SELECT' || tg === 'TEXTAREA' || S.passos.length < 2) return;
  if (ev.key === 'ArrowRight' && !fim()) { parar(); S.cod = null; S.pi++; desenhar(); }
  else if (ev.key === 'ArrowLeft' && S.pi > 0) { parar(); S.cod = null; S.pi--; desenhar(); }
});
window.addEventListener('hashchange', () => { const r = location.hash.slice(1); if (r !== S.rota && rotaValida(r)) ir(r); });

carregarJogo()
  .then(() => { const r = location.hash.slice(1); ir(rotaValida(r) ? r : 'inicio'); })
  .catch(erro => { document.getElementById('jogo').innerHTML = vMsg('Não foi possível carregar o jogo: ' + erro.message, 'erro'); });
