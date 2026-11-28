/* ===== Rastreio de chamadas e gravação de passos ===== */
let TR = [];
function T(arq, fn) { const k = arq + '|' + fn; const e = TR.find(x => x.k === k); if (e) e.n++; else TR.push({ k, arq, fn, n: 1 }); }
function rastro() { const r = TR; TR = []; return r; }
let PASSOS = [], GRAVA = false;
function P(k, marca, txt, vis, ult) { if (GRAVA) PASSOS.push({ k, marca, txt, vis: vis || {}, ult: !!ult }); }
const K = {
  bubble: 'algoritmos/ordenacao.py|bubble_sort', merge: 'algoritmos/ordenacao.py|merge_sort', quick: 'algoritmos/ordenacao.py|quick_sort', inv: 'algoritmos/ordenacao.py|primeira_inversao',
  enq: 'estruturas/fila.py|Fila.enqueue', deq: 'estruturas/fila.py|Fila.dequeue', frente: 'estruturas/fila.py|Fila.frente',
  push: 'estruturas/pilha.py|Pilha.push', pop: 'estruturas/pilha.py|Pilha.pop', topo: 'estruturas/pilha.py|Pilha.topo',
  insfim: 'estruturas/lista_ligada.py|ListaDupla.inserir_fim', avlins: 'estruturas/avl.py|ArvoreAVL.inserir', avlbus: 'estruturas/avl.py|ArvoreAVL.buscar',
  cust: 'jogo/regras_triagem.py|pode_custodiar', reter: 'jogo/regras_triagem.py|pode_reter', desc: 'jogo/regras_triagem.py|pode_descartar',
  viz: 'modelo/grafo.py|Grafo.vizinhos', chave: 'modelo/estado.py|Estado.chave', acoes: 'jogo/regras_mapa.py|acoes_validas', aplicar: 'jogo/regras_mapa.py|aplicar', bloq: 'jogo/regras_mapa.py|explicar_bloqueio',
  bfs: 'algoritmos/busca.py|bfs', dfs: 'algoritmos/busca.py|dfs_recursiva',
};

/* ===== Estruturas com nós encadeados ===== */
class Pilha {
  constructor() { this.t = null; this.n = 0; }
  push(v) { T('estruturas/pilha.py', 'Pilha.push'); this.t = { v, p: this.t }; this.n++; }
  pop() { T('estruturas/pilha.py', 'Pilha.pop'); if (!this.t) throw new Error('vazia'); const v = this.t.v; this.t = this.t.p; this.n--; return v; }
  topo() { T('estruturas/pilha.py', 'Pilha.topo'); if (!this.t) throw new Error('vazia'); return this.t.v; }
  vazia() { return this.t === null; }
  itens() { const r = []; for (let x = this.t; x; x = x.p) r.push(x.v); return r; }
}
class Fila {
  constructor() { this.f = null; this.u = null; this.n = 0; }
  enqueue(v) { T('estruturas/fila.py', 'Fila.enqueue'); const no = { v, p: null }; if (this.u) this.u.p = no; else this.f = no; this.u = no; this.n++; }
  dequeue() { T('estruturas/fila.py', 'Fila.dequeue'); if (!this.f) throw new Error('vazia'); const v = this.f.v; this.f = this.f.p; if (!this.f) this.u = null; this.n--; return v; }
  frente() { T('estruturas/fila.py', 'Fila.frente'); if (!this.f) throw new Error('vazia'); return this.f.v; }
  vazia() { return this.f === null; }
  itens() { const r = []; for (let x = this.f; x; x = x.p) r.push(x.v); return r; }
}
class ListaDupla {
  constructor() { this.i = null; this.f = null; this.n = 0; }
  inserirFim(v) { T('estruturas/lista_ligada.py', 'ListaDupla.inserir_fim'); const no = { v, a: this.f, p: null }; if (this.f) this.f.p = no; else this.i = no; this.f = no; this.n++; }
  fim() { T('estruturas/lista_ligada.py', 'ListaDupla.fim'); return this.f ? this.f.v : null; }
  vazia() { return this.i === null; }
  itens() { const r = []; for (let x = this.i; x; x = x.p) r.push(x.v); return r; }
}
const ROT_NOME = { LL: 'rotação simples à direita (caso esquerda-esquerda)', RR: 'rotação simples à esquerda (caso direita-direita)', LR: 'rotação dupla esquerda-direita', RL: 'rotação dupla direita-esquerda' };
function serAvl(n) { return n ? { k: n.k, h: n.h, fb: AVL.fb(n), e: serAvl(n.e), d: serAvl(n.d) } : null; }
function insSemBalancear(n, k) {                      // só para desenhar o "antes da rotação"
  if (!n) return { k, h: 1, fb: 0, e: null, d: null };
  const c = { k: n.k, e: n.e, d: n.d };
  if (k < n.k) c.e = insSemBalancear(n.e, k); else if (k > n.k) c.d = insSemBalancear(n.d, k);
  const he = c.e ? c.e.h : 0, hd = c.d ? c.d.h : 0; c.h = 1 + Math.max(he, hd); c.fb = he - hd; return c;
}
class AVL {
  constructor() { this.r = null; this.n = 0; this.rot = { LL: 0, RR: 0, LR: 0, RL: 0 }; this.ultima = null; this.trace = false; }
  static h(n) { return n ? n.h : 0; }
  static fb(n) { return n ? AVL.h(n.e) - AVL.h(n.d) : 0; }
  static up(n) { n.h = 1 + Math.max(AVL.h(n.e), AVL.h(n.d)); }
  rotDir(y) { T('estruturas/avl.py', 'ArvoreAVL._rotacao_direita'); const x = y.e; y.e = x.d; x.d = y; AVL.up(y); AVL.up(x); return x; }
  rotEsq(x) { T('estruturas/avl.py', 'ArvoreAVL._rotacao_esquerda'); const y = x.d; x.d = y.e; y.e = x; AVL.up(x); AVL.up(y); return y; }
  inserir(k) {
    T('estruturas/avl.py', 'ArvoreAVL.inserir');
    const tr = this.trace, Q = (m, t, v, u) => { if (tr) P(K.avlins, m, t, v, u); };
    this.ultima = null; let novo = true;
    const antes = tr ? insSemBalancear(serAvl(this.r), k) : null;
    Q('def _inserir', 'Vai inserir ' + k + '. Começa pela raiz.', { snap: serAvl(this.r) });
    const rot = (tipo, n) => { this.rot[tipo]++; this.ultima = { tipo, em: n.k }; };
    const ins = (n) => {
      if (!n) { Q('return _No(chave)', 'Achou um lugar vazio: cria o nó ' + k + ' aqui.', { snap: antes, no: k }); return { k, e: null, d: null, h: 1 }; }
      if (k < n.k) { Q('if chave < no.chave', k + ' é menor que ' + n.k + ': desce para a esquerda.', { no: n.k }); n.e = ins(n.e); }
      else if (k > n.k) { Q('elif chave > no.chave', k + ' é maior que ' + n.k + ': desce para a direita.', { no: n.k }); n.d = ins(n.d); }
      else { Q('self._duplicada = True', k + ' já existe na árvore: a inserção é recusada.', { no: n.k }); novo = false; return n; }
      AVL.up(n); const b = AVL.fb(n);
      if (Math.abs(b) > 1) Q('fb = alt(no.esq) - alt(no.dir)', 'Na volta, recalcula o nó ' + n.k + ': FB = ' + (b > 0 ? '+' : '') + b + '. Um lado ficou dois níveis mais alto.', { no: n.k });
      if (b > 1 && k < n.e.k) { rot('LL', n); Q('if fb > 1 and chave < no.esq.chave', 'Caso esquerda-esquerda: rotação simples à direita em ' + n.k + '.', { no: n.k }); return this.rotDir(n); }
      if (b < -1 && k > n.d.k) { rot('RR', n); Q('if fb < -1 and chave > no.dir.chave', 'Caso direita-direita: rotação simples à esquerda em ' + n.k + '.', { no: n.k }); return this.rotEsq(n); }
      if (b > 1 && k > n.e.k) { rot('LR', n); Q('no.esq = self._rotacao_esquerda(no.esq)', 'Caso esquerda-direita: rotação dupla. Primeiro à esquerda no filho, depois à direita em ' + n.k + '.', { no: n.k }); n.e = this.rotEsq(n.e); return this.rotDir(n); }
      if (b < -1 && k < n.d.k) { rot('RL', n); Q('no.dir = self._rotacao_direita(no.dir)', 'Caso direita-esquerda: rotação dupla. Primeiro à direita no filho, depois à esquerda em ' + n.k + '.', { no: n.k }); n.d = this.rotDir(n.d); return this.rotEsq(n); }
      return n;
    };
    this.r = ins(this.r); if (novo) this.n++;
    Q('return no', novo ? 'Pronto: ' + k + ' está na árvore, que continua equilibrada. Altura ' + this.altura() + '.' : 'Nada mudou na árvore.', { snap: serAvl(this.r), no: novo ? k : undefined }, true);
    return novo;
  }
  buscar(k) { T('estruturas/avl.py', 'ArvoreAVL.buscar'); let n = this.r; while (n) { if (k === n.k) return true; n = k < n.k ? n.e : n.d; } return false; }
  altura() { return AVL.h(this.r); }
}

/* ===== Ordenação com contagem ===== */
function cmpChave(a, b) { for (let i = 0; i < a.length; i++) { if (a[i] < b[i]) return -1; if (a[i] > b[i]) return 1; } return 0; }
const ids = v => v.map(r => r.id);
function bubbleSort(v, chave) {
  T('algoritmos/ordenacao.py', 'bubble_sort');
  const m = { comparacoes: 0, movimentacoes: 0 };
  for (let fim = v.length - 1; fim > 0; fim--) {
    let trocou = false;
    P(K.bubble, 'for fim in range', 'Nova passada pelas posições 1 a ' + (fim + 1) + '. O maior que sobrar vai parar na posição ' + (fim + 1) + '.', { faixa: [0, fim + 1] });
    for (let i = 0; i < fim; i++) {
      m.comparacoes++;
      const inv = cmpChave(chave(v[i]), chave(v[i + 1])) > 0;
      P(K.bubble, 'if chave(vetor[i]) > chave(vetor[i + 1])', 'Compara ' + v[i].id + ' com ' + v[i + 1].id + ': ' + (inv ? 'estão invertidos.' : 'já estão na ordem.'), { faixa: [0, fim + 1], cmp: [i, i + 1] });
      if (inv) { const t = v[i]; v[i] = v[i + 1]; v[i + 1] = t; m.movimentacoes += 2; trocou = true;
        P(K.bubble, 'vetor[i], vetor[i + 1] =', 'Troca os dois de lugar.', { faixa: [0, fim + 1], swap: [i, i + 1], snap: ids(v) }); }
    }
    if (!trocou) { P(K.bubble, 'if not trocou', 'Passada inteira sem nenhuma troca: a lista já está em ordem, pode parar.', {}); break; }
  }
  P(K.bubble, 'return m', 'Ordenação concluída: ' + m.comparacoes + ' comparações e ' + m.movimentacoes + ' movimentações.', { snap: ids(v) });
  return m;
}
function mergeSort(v, chave) {
  T('algoritmos/ordenacao.py', 'merge_sort');
  const m = { comparacoes: 0, movimentacoes: 0 };
  const rec = (lo, hi) => {
    if (hi - lo <= 1) return;
    const meio = lo + ((hi - lo) >> 1);
    P(K.merge, 'meio = len(a) // 2', 'Divide o trecho das posições ' + (lo + 1) + ' a ' + hi + ' em duas metades.', { faixa: [lo, hi] });
    rec(lo, meio); rec(meio, hi);
    const e = v.slice(lo, meio), d = v.slice(meio, hi), r = []; let i = 0, j = 0;
    while (i < e.length && j < d.length) {
      m.comparacoes++; const le = cmpChave(chave(e[i]), chave(d[j])) <= 0;
      P(K.merge, 'if chave(esq[i]) <= chave(dir[j])', 'Compara ' + e[i].id + ' com ' + d[j].id + ': ' + (le ? e[i].id : d[j].id) + ' vai primeiro para a saída.', { faixa: [lo, hi], cmp: [lo + i, meio + j] });
      r.push(le ? e[i++] : d[j++]); m.movimentacoes++;
    }
    while (i < e.length) { r.push(e[i++]); m.movimentacoes++; }
    while (j < d.length) { r.push(d[j++]); m.movimentacoes++; }
    for (let t = 0; t < r.length; t++) v[lo + t] = r[t];
    P(K.merge, 'saida += esq[i:] + dir[j:]', 'Junta o que sobrou. O trecho das posições ' + (lo + 1) + ' a ' + hi + ' agora está em ordem.', { faixa: [lo, hi], swap: [lo, hi - 1], snap: ids(v) });
  };
  rec(0, v.length);
  P(K.merge, 'return m', 'Ordenação concluída: ' + m.comparacoes + ' comparações e ' + m.movimentacoes + ' movimentações.', { snap: ids(v) });
  return m;
}
function quickSort(v, chave) {
  T('algoritmos/ordenacao.py', 'quick_sort');
  const m = { comparacoes: 0, movimentacoes: 0 };
  const maior = (a, b) => { m.comparacoes++; return cmpChave(chave(a), chave(b)) > 0; };
  const troca = (i, j) => { if (i !== j) { const t = v[i]; v[i] = v[j]; v[j] = t; m.movimentacoes += 2; } };
  const rec = (lo, hi) => {
    if (lo >= hi) return;
    const mid = (lo + hi) >> 1;
    if (maior(v[lo], v[mid])) troca(lo, mid);
    if (maior(v[lo], v[hi])) troca(lo, hi);
    if (maior(v[mid], v[hi])) troca(mid, hi);
    troca(mid, hi);
    const piv = v[hi]; let i = lo;
    P(K.quick, 'pivo = mediana_de_tres', 'No trecho das posições ' + (lo + 1) + ' a ' + (hi + 1) + ', o pivô escolhido é ' + piv.id + ' (a mediana entre o primeiro, o do meio e o último).', { faixa: [lo, hi + 1], pivo: hi, snap: ids(v) });
    for (let j = lo; j < hi; j++) {
      const menor = !maior(v[j], piv) && v[j] !== piv;
      P(K.quick, 'if chave(vetor[j]) < chave(pivo)', 'Compara ' + v[j].id + ' com o pivô: ' + (menor ? 'é menor, fica do lado esquerdo.' : 'não é menor, fica do lado direito.'), { faixa: [lo, hi + 1], pivo: hi, cmp: [j, hi] });
      if (menor) { if (i !== j) { troca(i, j); P(K.quick, 'trocar(vetor, i, j, m); i += 1', 'Leva ' + v[i].id + ' para o lado dos menores.', { faixa: [lo, hi + 1], pivo: hi, swap: [i, j], snap: ids(v) }); } i++; }
    }
    troca(i, hi);
    P(K.quick, 'trocar(vetor, i, hi, m)', 'O pivô ' + piv.id + ' vai para a posição ' + (i + 1) + ', que é o lugar definitivo dele.', { faixa: [lo, hi + 1], pivo: i, snap: ids(v) });
    rec(lo, i - 1); rec(i + 1, hi);
  };
  rec(0, v.length - 1);
  P(K.quick, 'return m', 'Ordenação concluída: ' + m.comparacoes + ' comparações e ' + m.movimentacoes + ' movimentações.', { snap: ids(v) });
  return m;
}
function primeiraInversao(v, chave) {
  T('algoritmos/ordenacao.py', 'primeira_inversao');
  P(K.inv, 'for i in range(len(vetor) - 1)', 'Agora a auditoria confere o resultado, par por par, pela regra completa: zona, seção e horário.', { snap: ids(v) });
  for (let i = 0; i + 1 < v.length; i++) {
    const inv = cmpChave(chave(v[i]), chave(v[i + 1])) > 0;
    P(K.inv, 'if chave(vetor[i]) > chave(vetor[i + 1])', 'Posições ' + (i + 1) + ' e ' + (i + 2) + ': ' + (inv ? 'fora de ordem.' : 'em ordem.'), inv ? { bad: [i, i + 1] } : { cmp: [i, i + 1] });
    if (inv) { P(K.inv, 'return i', 'A ordem quebra na posição ' + (i + 1) + ': ' + v[i].id + ' não poderia vir antes de ' + v[i + 1].id + '. Lote recusado.', { bad: [i, i + 1] }); return i; }
  }
  P(K.inv, 'return None', 'Nenhum par fora de ordem: o lote está aceito.', {});
  return null;
}
const ALGS = { bubble: { nome: 'Bubble Sort', f: bubbleSort }, merge: { nome: 'Merge Sort', f: mergeSort }, quick: { nome: 'Quick Sort', f: quickSort } };
const CRITERIOS = {
  horario: { nome: 'Por horário', f: r => [r.hora] },
  zona: { nome: 'Por zona', f: r => [r.zona] },
  zonasecao: { nome: 'Por zona e seção', f: r => [r.zona, r.secao] },
  completo: { nome: 'Por zona, seção e horário', f: r => [r.zona, r.secao, r.hora, r.id] },
};
const LOTE = [
  ['VR-9873', '04', '010', '404', '17:56:10', 'CONFERIDO'], ['VR-4051', '01', '007', '101', '17:13:46', 'CONFERIDO'],
  ['VR-0118', '02', '009', '404', '17:54:09', 'PENDENTE'], ['VR-2471', '03', '010', '404', '18:04:56', 'CONFERIDO'],
  ['VR-6903', '03', '009', '404', '17:22:38', 'CONFERIDO'], ['VR-3831', '03', '017', '404', '17:17:10', 'PENDENTE'],
  ['VR-1661', '05', '018', '303', '17:33:54', 'PENDENTE'], ['VR-1376', '01', '015', '404', '17:54:21', 'DIVERGENTE'],
  ['VR-8033', '04', '017', '101', '17:28:27', 'DIVERGENTE'], ['VR-8282', '05', '004', '202', '17:17:10', 'PENDENTE'],
  ['VR-5495', '04', '010', '404', '17:48:38', 'CONFERIDO'], ['VR-5040', '04', '002', '101', '18:09:13', 'PENDENTE'],
].map(a => ({ id: a[0], zona: a[1], secao: a[2], opcao: a[3], hora: a[4], status: a[5] }));

/* ===== Fase 2: triagem ===== */
const EVIDENCIAS = [
  { c: 'E1', st: 'CONFERIDA', lacre: 3 }, { c: 'E2', st: 'CONFERIDA', lacre: 1 }, { c: 'E3', st: 'DIVERGENTE', lacre: 0 },
  { c: 'E4', st: 'CONFERIDA', lacre: 2 }, { c: 'E5', st: 'DIVERGENTE', lacre: 0 }, { c: 'E6', st: 'CONFERIDA', lacre: 4 },
];
const CAP_PILHA = 2;
const snapTri = (s, mao) => ({ fila: s.fila.itens().map(e => e.c), pilha: s.pilha.itens().map(e => e.c), lista: s.lista.itens().map(e => e.c), desc: s.descarte.itens().map(e => e.c), mao: mao || null });
function podeCustodiar(lista, e) {
  T('jogo/regras_triagem.py', 'pode_custodiar');
  if (e.st !== 'CONFERIDA') { const msg = e.c + ' não pode entrar na custódia: está DIVERGENTE.'; P(K.cust, 'if evidencia.status != "CONFERIDA"', e.c + ' está conferida? Não, está divergente.', { foco: e.c }); P(K.cust, 'está DIVERGENTE."', 'Regra violada: jogada recusada.', { foco: e.c }); return [false, msg]; }
  P(K.cust, 'if evidencia.status != "CONFERIDA"', e.c + ' está conferida? Sim.', { foco: e.c });
  if (!lista.vazia()) {
    const u = lista.fim();
    P(K.cust, 'ultimo = lista.fim()', 'Olha o último da lista de custódia: ' + u.c + ', lacre ' + u.lacre + '.', { foco: e.c, foco2: u.c });
    if (e.lacre <= u.lacre) { P(K.cust, 'if evidencia.ordem_custodia <= ultimo.ordem_custodia', 'O lacre ' + e.lacre + ' de ' + e.c + ' é maior que ' + u.lacre + '? Não.', { foco: e.c, foco2: u.c }); P(K.cust, 'a lista só aceita lacre crescente."', 'Regra violada: jogada recusada.', { foco: e.c });
      return [false, e.c + ' (lacre ' + e.lacre + ') não pode entrar depois de ' + u.c + ' (lacre ' + u.lacre + '): a lista só aceita lacre crescente.']; }
    P(K.cust, 'if evidencia.ordem_custodia <= ultimo.ordem_custodia', 'O lacre ' + e.lacre + ' de ' + e.c + ' é maior que ' + u.lacre + '? Sim.', { foco: e.c, foco2: u.c });
  } else P(K.cust, 'if not lista.esta_vazia()', 'A lista de custódia está vazia: qualquer conferida pode ser a primeira.', { foco: e.c });
  P(K.cust, 'return True, ""', 'Regra cumprida: ' + e.c + ' pode entrar.', { foco: e.c });
  return [true, ''];
}
function podeReter(pilha, e) {
  T('jogo/regras_triagem.py', 'pode_reter');
  const cheia = pilha.n >= CAP_PILHA;
  P(K.reter, 'if len(pilha) >= CAPACIDADE_RETENCAO', 'A pilha tem ' + pilha.n + ' de ' + CAP_PILHA + ' lugares ocupados. ' + (cheia ? 'Está cheia.' : 'Tem lugar.'), { foco: e.c });
  if (cheia) { P(K.reter, 'return False', 'Regra violada: jogada recusada.', { foco: e.c }); return [false, 'A pilha de retenção está cheia (' + CAP_PILHA + ' lugares).']; }
  P(K.reter, 'return True, ""', 'Regra cumprida: ' + e.c + ' pode ser retida.', { foco: e.c });
  return [true, ''];
}
function podeDescartar(e) {
  T('jogo/regras_triagem.py', 'pode_descartar');
  const div = e.st === 'DIVERGENTE';
  P(K.desc, 'if evidencia.status != "DIVERGENTE"', e.c + ' está divergente? ' + (div ? 'Sim.' : 'Não, está conferida.'), { foco: e.c });
  if (!div) { P(K.desc, 'return False', 'Regra violada: jogada recusada.', { foco: e.c }); return [false, e.c + ' não pode ser descartada: está CONFERIDA.']; }
  P(K.desc, 'return True, ""', 'Regra cumprida: ' + e.c + ' pode ser descartada.', { foco: e.c });
  return [true, ''];
}
function novaTriagem() { const s = { fila: new Fila(), pilha: new Pilha(), lista: new ListaDupla(), descarte: new ListaDupla() }; EVIDENCIAS.forEach(e => s.fila.enqueue(e)); return s; }
function sairDaFila(s, e) { s.fila.dequeue(); P(K.deq, 'self._frente = self._frente.proximo', e.c + ' sai da frente da fila. Quem vinha atrás passa a ser a frente.', { snap: snapTri(s, e.c), foco: e.c }); }
function entrarNaLista(s, lista, e, nome) { const vazia = lista.vazia(); lista.inserirFim(e); P(K.insfim, vazia ? 'self._inicio = no' : 'self._fim.proximo = no', e.c + (vazia ? ' é o primeiro nó ' : ' é ligada depois do último nó ') + nome + '.', { snap: snapTri(s), foco: e.c }); }
function jogarTriagem(s, tipo) {
  if (tipo === 'recuperar') {
    if (s.pilha.vazia()) { P(K.topo, 'if self._topo is None', 'A pilha de retenção está vazia: não há o que recuperar.', { snap: snapTri(s) }); return [false, 'A pilha de retenção está vazia: não há o que recuperar.']; }
    const e = s.pilha.topo(); P(K.topo, 'return self._topo.valor', 'Olha o topo da pilha: ' + e.c + '.', { snap: snapTri(s), foco: e.c });
    const [ok, msg] = podeCustodiar(s.lista, e); if (!ok) return [false, msg];
    s.pilha.pop(); P(K.pop, 'self._topo = self._topo.proximo', e.c + ' sai do topo. O item de baixo passa a ser o topo.', { snap: snapTri(s, e.c), foco: e.c });
    entrarNaLista(s, s.lista, e, 'da lista de custódia'); return [true, e.c + ' saiu do topo da pilha e entrou no fim da lista de custódia.'];
  }
  if (s.fila.vazia()) { P(K.frente, 'if self._frente is None', 'A fila de entrada está vazia.', { snap: snapTri(s) }); return [false, 'A fila de entrada está vazia.']; }
  const e = s.fila.frente(); P(K.frente, 'return self._frente.valor', 'Olha quem está na frente da fila: ' + e.c + '. Só olha, não tira.', { snap: snapTri(s), foco: e.c });
  if (tipo === 'consultar') return [true, 'Na frente da fila está ' + e.c + ': ' + e.st + (e.lacre ? ', lacre ' + e.lacre : '') + '.'];
  if (tipo === 'aceitar') { const [ok, msg] = podeCustodiar(s.lista, e); if (!ok) return [false, msg]; sairDaFila(s, e); entrarNaLista(s, s.lista, e, 'da lista de custódia'); return [true, e.c + ' saiu da frente da fila e entrou no fim da lista de custódia.']; }
  if (tipo === 'reter') { const [ok, msg] = podeReter(s.pilha, e); if (!ok) return [false, msg]; sairDaFila(s, e); s.pilha.push(e); P(K.push, 'self._topo = _No(item, proximo=self._topo)', e.c + ' vira o novo topo da pilha de retenção.', { snap: snapTri(s), foco: e.c }); return [true, e.c + ' saiu da fila e foi para o topo da pilha de retenção.']; }
  if (tipo === 'descartar') { const [ok, msg] = podeDescartar(e); if (!ok) return [false, msg]; sairDaFila(s, e); entrarNaLista(s, s.descarte, e, 'do descarte'); return [true, e.c + ' foi descartada.']; }
  return [false, 'Ação desconhecida.'];
}
function triagemVenceu(s) { return s.fila.vazia() && s.pilha.vazia() && s.lista.n === EVIDENCIAS.filter(e => e.st === 'CONFERIDA').length; }
function triagemSemSaida(s) {
  if (triagemVenceu(s)) return false;
  const u = s.lista.f ? s.lista.f.v : null, cabe = e => e.st === 'CONFERIDA' && (!u || e.lacre > u.lacre);
  if (s.pilha.t && cabe(s.pilha.t.v)) return false;
  if (s.fila.f) { const e = s.fila.f.v; if (cabe(e) || e.st === 'DIVERGENTE' || s.pilha.n < CAP_PILHA) return false; }
  return true;
}

/* ===== Fase 3: mapa, estado e buscas ===== */
const LOCAIS = {
  A: { nome: 'Central', sub: 'início', x: 78, y: 165 }, B: { nome: 'Arquivo Norte', sub: 'guarda a pista SEQ', pista: 'SEQ', x: 236, y: 60 },
  C: { nome: 'Arquivo Sul', sub: 'sem pista', x: 236, y: 270 }, D: { nome: 'Unidade Leste', sub: 'guarda a pista AUT', pista: 'AUT', x: 398, y: 60 },
  E: { nome: 'Unidade Oeste', sub: 'entrada exige SEQ', x: 398, y: 270 }, F: { nome: 'Validação', sub: 'destino, exige AUT', x: 560, y: 270 },
  G: { nome: 'Conferência', sub: 'posto neutro', x: 236, y: 165 }, H: { nome: 'Lacres', sub: 'depósito', x: 560, y: 60 }, I: { nome: 'Cópias', sub: 'sala de cópias', x: 560, y: 165 },
};
const ARESTAS = [['A', 'B'], ['A', 'C'], ['B', 'D'], ['B', 'G'], ['C', 'G'], ['G', 'D'], ['D', 'H'], ['H', 'I'], ['C', 'E', 'SEQ'], ['D', 'E', 'SEQ'], ['E', 'F', 'AUT'], ['I', 'F', 'AUT']];
const ADJ = {};
ARESTAS.forEach(([u, v, p]) => { (ADJ[u] = ADJ[u] || []).push({ d: v, porta: p || null }); (ADJ[v] = ADJ[v] || []).push({ d: u, porta: p || null }); });
Object.keys(ADJ).forEach(k => ADJ[k].sort((a, b) => a.d < b.d ? -1 : 1));
const INICIO = 'A', DESTINO = 'F';
function vizinhos(u) { T('modelo/grafo.py', 'Grafo.vizinhos'); return ADJ[u]; }
function novoEstado(energia) { return { pos: INICIO, pistas: [], energia }; }
function chave(e) { T('modelo/estado.py', 'Estado.chave'); return e.pos + '|' + e.pistas.join(',') + '|' + e.pistas.join(',') + '|' + String(e.energia).padStart(2, '0'); }
function chaveLegivel(e) { const p = e.pistas.map(x => '"' + x + '"').join(', '); const t = e.pistas.length === 1 ? '(' + p + ',)' : '(' + p + ')'; return '("' + e.pos + '", ' + t + ', ' + t + ', ' + e.energia + ')'; }
const rot = e => e.pos + (e.pistas.length ? '+' + e.pistas.join('+') : '') + ' e' + e.energia;
function acoesValidas(e) { T('jogo/regras_mapa.py', 'acoes_validas'); if (e.energia < 1) return []; return vizinhos(e.pos).filter(a => !a.porta || e.pistas.includes(a.porta)).map(a => a.d); }
function aplicar(e, destino) {
  T('jogo/regras_mapa.py', 'aplicar');
  const pistas = e.pistas.slice(); const p = LOCAIS[destino].pista;
  if (p && !pistas.includes(p)) { pistas.push(p); pistas.sort(); }
  return { pos: destino, pistas, energia: e.energia - 1 };
}
function caminhoDe(pais, k, estados) { const c = []; while (k) { c.push(estados[k].pos); k = pais[k]; } return c.reverse(); }
function bfs(energia) {
  T('algoritmos/busca.py', 'bfs');
  const ini = novoEstado(energia), vis = new AVL(), fila = new Fila(), pais = {}, est = {}, ordem = [];
  const k0 = chave(ini); vis.inserir(k0); pais[k0] = null; est[k0] = ini; fila.enqueue(ini);
  const fr = () => fila.itens().map(rot);
  P(K.bfs, 'fila.enqueue(inicial)', 'O solver começa colocando o estado inicial na fila: ' + rot(ini) + '.', { sv: { fr: fr(), tipo: 'Fila' } });
  let exp = 0, rep = 0, maxF = 1;
  const fim = (cam) => ({ alg: 'BFS', energia, caminho: cam, expandidos: exp, repetidos: rep, maxFronteira: maxF, ordem, alturaAVL: vis.altura(), rot: vis.rot });
  while (!fila.vazia()) {
    const e = fila.dequeue(), k = chave(e); exp++; ordem.push(e);
    P(K.bfs, 'estado = fila.dequeue()', 'Tira da frente da fila o estado que espera há mais tempo: ' + rot(e) + '.', { sv: { exp: e.pos, fr: fr(), tipo: 'Fila', n: exp } });
    if (e.pos === DESTINO) { const cam = caminhoDe(pais, k, est); P(K.bfs, 'return reconstruir(estado)', 'É o destino. Refaz o caminho seguindo os pais: ' + cam.join(' → ') + '.', { sv: { exp: e.pos, fr: fr(), tipo: 'Fila', cam } }); return fim(cam); }
    for (const d of acoesValidas(e)) {
      const n = aplicar(e, d), kn = chave(n);
      if (vis.inserir(kn)) { pais[kn] = k; est[kn] = n; fila.enqueue(n); if (fila.n > maxF) maxF = fila.n;
        P(K.bfs, 'fila.enqueue(prox)', 'O vizinho ' + rot(n) + ' é um estado novo: entra no fim da fila.', { sv: { exp: e.pos, alvo: d, fr: fr(), tipo: 'Fila' } }); }
      else { rep++; P(K.bfs, 'if visitados.inserir(prox.chave())', 'O vizinho ' + rot(n) + ' já foi visto: a AVL recusa e ele é ignorado.', { sv: { exp: e.pos, alvo: d, dup: true, fr: fr(), tipo: 'Fila' } }); }
    }
  }
  P(K.bfs, 'return None', 'A fila esvaziou sem chegar ao destino: não existe caminho com essa energia.', { sv: { fr: [], tipo: 'Fila' } });
  return fim(null);
}
function dfs(energia) {
  T('algoritmos/busca.py', 'dfs_recursiva');
  const ini = novoEstado(energia), vis = new AVL(), pais = {}, est = {}, ordem = [], pilha = [];
  let exp = 0, rep = 0, maxP = 0;
  const fr = () => pilha.slice().reverse();
  const rec = (e, k, prof) => {
    exp++; ordem.push(e); if (prof > maxP) maxP = prof; pilha.push(rot(e));
    const chegou = e.pos === DESTINO;
    P(K.dfs, 'if eh_objetivo(estado)', 'Entra em ' + rot(e) + ', profundidade ' + prof + '. É o destino? ' + (chegou ? 'Sim.' : 'Não.'), { sv: { exp: e.pos, fr: fr(), tipo: 'Pilha de chamadas', n: exp } });
    if (chegou) { const cam = caminhoDe(pais, k, est); P(K.dfs, 'return [estado]', 'Chegou. O caminho é a própria pilha de chamadas: ' + cam.join(' → ') + '.', { sv: { exp: e.pos, fr: fr(), tipo: 'Pilha de chamadas', cam } }); return k; }
    for (const d of acoesValidas(e)) {
      const n = aplicar(e, d), kn = chave(n);
      if (vis.inserir(kn)) { pais[kn] = k; est[kn] = n;
        P(K.dfs, 'resto = _dfs(prox)', 'O vizinho ' + rot(n) + ' é novo: mergulha nele antes de olhar os outros.', { sv: { exp: e.pos, alvo: d, fr: fr(), tipo: 'Pilha de chamadas' } });
        const r = rec(n, kn, prof + 1); if (r) return r; }
      else { rep++; P(K.dfs, 'if visitados.inserir(prox.chave())', 'O vizinho ' + rot(n) + ' já foi visto: pula.', { sv: { exp: e.pos, alvo: d, dup: true, fr: fr(), tipo: 'Pilha de chamadas' } }); }
    }
    P(K.dfs, 'return None', 'Nenhum vizinho novo a partir de ' + rot(e) + ': volta um passo.', { sv: { exp: e.pos, fr: fr(), tipo: 'Pilha de chamadas' } });
    pilha.pop(); return null;
  };
  const k0 = chave(ini); vis.inserir(k0); pais[k0] = null; est[k0] = ini;
  const f = rec(ini, k0, 1);
  return { alg: 'DFS', energia, caminho: f ? caminhoDe(pais, f, est) : null, expandidos: exp, repetidos: rep, maxFronteira: maxP, ordem, alturaAVL: vis.altura(), rot: vis.rot };
}
