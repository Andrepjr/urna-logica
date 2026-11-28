/* Urna Lógica na web.
   Esta página só desenha. Quem joga é o servidor: cada clique pede uma ação
   em /api/acao e recebe de volta o estado do jogo e os passos gravados da
   execução real do código Python. Nenhuma regra de jogo existe aqui. */

/* ===== Estado da página ===== */
const FASES = ['Arquivo', 'Triagem', 'Mapa', 'Cofre', 'Auditoria'];
const FASES_NA_WEB = 1;   // fases já jogáveis no navegador; as demais continuam no terminal
const VELS = { lento: 650, normal: 260, rapido: 80 };
const S = {
  rota: 'inicio', seed: null, selos: [false, false, false, false, false], selosAntes: null,
  intros: {}, f1: null, escolha: { criterio: 'zona', algoritmo: 'bubble' },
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
  S.seed = jogo.seed; S.selos = jogo.selos; S.intros = jogo.intros; S.f1 = jogo.fases['1'];
  document.getElementById('lote-id').textContent = 'lote ' + jogo.seed;
}
async function acao(fase, tipo, params) {
  parar(); S.selosAntes = S.selos.slice(); S.aviso = null;
  try {
    const r = await pedir('/api/acao', { fase, tipo, params: params || {} });
    S.selos = r.selos; S.msg = r.passos.length ? { texto: r.mensagem, ok: r.ok } : null;
    if (fase === 1) S.f1 = r.estado;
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
function ir(rota) {
  S.rota = rota; S.aviso = null; S.msg = null;
  const intro = S.intros[rota] || S.intros.inicio;
  painel(intro.resumo, Object.assign({ chamadas: [] }, intro.tecnico), []);
  desenhar();
  try { history.replaceState(null, '', '#' + rota); } catch (e) { location.hash = rota; }
  window.scrollTo(0, 0);
}
const rotaValida = r => r === 'inicio' || (/^fase-[1-5]$/.test(r) && Number(r.slice(5)) <= FASES_NA_WEB);

/* ===== Desenho: cabeçalho, navegação e tela inicial ===== */
function cab(n, titulo, lead) {
  return '<header class="cab"><div class="cab-l"><p class="eyebrow"><span class="code-tag">F' + n + '</span>Fase ' + n + ' de 5</p><h1>' + titulo + '</h1><p class="lead">' + lead + '</p></div>' +
    (temSelo(n - 1) ? '<div class="stamp" role="img" aria-label="Selo ' + n + ' conquistado"><b>Selo ' + n + '</b><span>conferido</span></div>' : '') + '</header>';
}
const NO_TERMINAL = 'Esta fase ainda não está na versão web. Jogue-a no terminal: python main.py';
function vNav() {
  return '<nav class="nav" aria-label="Fases"><button class="navb' + (S.rota === 'inicio' ? ' on' : '') + '" data-a="ir" data-r="inicio"><span class="num">00</span>Início</button>' +
    FASES.map((n, i) => '<button class="navb' + (S.rota === 'fase-' + (i + 1) ? ' on' : '') + '" data-a="ir" data-r="fase-' + (i + 1) + '"' +
      (i < FASES_NA_WEB ? '' : ' disabled title="' + NO_TERMINAL + '"') + '><span class="num">' + NUM(i + 1) + '</span>' + n + '</button>').join('') + '</nav>';
}
function vSelos() { return S.selos.map((_, i) => temSelo(i)).map((s, i) => '<span class="sl' + (s ? ' tem' : '') + '" title="Selo ' + (i + 1) + (s ? ' conquistado' : ' pendente') + '">' + (i + 1) + '</span>').join(''); }
function vMsg(msg, tipo) { return msg ? '<div class="msg ' + tipo + '" role="status">' + esc(msg) + '</div>' : ''; }
function vInicio() {
  const itens = [['O Arquivo Embaralhado', 'Ordene 12 registros com Bubble, Merge ou Quick Sort.'], ['A Central de Triagem', 'Mova evidências entre fila, pilha e lista ligada.'], ['O Mapa das Seções', 'Atravesse um grafo com portas e pistas, ou peça ao solver.'], ['O Cofre dos Estados', 'Reconheça estados iguais e veja a AVL se equilibrar.'], ['A Auditoria Final', 'Emita o relatório e compare BFS com DFS.']];
  return '<header class="hero"><p class="eyebrow"><span class="code-tag">CIV</span>Processo de verificação · Verídia, 2042</p><h1 class="mega">O enigma da eleição de Verídia</h1><p class="lead">Uma falha de sincronização embaralhou os registros da auditoria de Verídia, uma cidade fictícia. Recupere os cinco selos, um por fase. Nada aqui se refere a eleições reais.</p>' +
    '<div class="row"><button class="btn pri" data-a="ir" data-r="fase-1">Abrir a Fase 1</button></div></header>' +
    '<section class="card"><h2>Índice do processo</h2><ol class="indice">' +
    itens.map((f, i) => { const naWeb = i < FASES_NA_WEB;
      return '<li><button data-a="ir" data-r="fase-' + (i + 1) + '"' + (naWeb ? '' : ' disabled title="' + NO_TERMINAL + '"') + '><span class="n">' + NUM(i + 1) + '</span><span class="t">' + f[0] + '<span class="x">' + f[1] + '</span></span><span class="d" aria-hidden="true"></span><span class="s' + (S.selos[i] ? ' ok' : '') + '">' + (S.selos[i] ? 'selo conquistado' : naWeb ? 'a jogar' : 'no terminal') + '</span></button></li>'; }).join('') + '</ol></section>';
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
      return '<div class="ln' + (on ? ' on' : '') + '"><span class="nl">' + (on ? '▶ ' : '') + n + '</span><span class="tx">' + (esc(l) || ' ') + '</span></div>'; }).join('') + '</div></div>';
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
  const telas = { inicio: vInicio, 'fase-1': vF1 };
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
  if (a === 'ir') return ir(el.dataset.r);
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
}
document.addEventListener('click', ev => { const el = ev.target.closest('[data-a]'); if (el && !el.disabled) agir(el); });
document.addEventListener('change', ev => { const c = ev.target.dataset && ev.target.dataset.c; if (c) S.escolha[c] = ev.target.value; if (ev.target.id === 'scrub') desenhar(); });
document.addEventListener('input', ev => { if (ev.target.id === 'scrub') { parar(); S.cod = null; S.pi = Number(ev.target.value); desenhar(true); } });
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
