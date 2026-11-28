/* Urna Lógica, versão publicada (GitHub Pages).
   Aqui não existe servidor. Este arquivo baixa o Pyodide (o Python que roda
   dentro do navegador), abre o código do jogo que veio em projeto.zip e passa
   a responder aos pedidos "/api/..." da página chamando esse mesmo código
   Python. O app.js não sabe a diferença: continua usando fetch. */

const buscarDeVerdade = window.fetch.bind(window);

/* Prepara o Python uma vez só; todos os pedidos esperam por esta promessa. */
const ponteDoJogo = (async () => {
  if (typeof loadPyodide === 'undefined') throw new Error('o Python para navegador (Pyodide) não pôde ser baixado; confira a conexão com a internet');
  const pyodide = await loadPyodide();
  const resposta = await buscarDeVerdade('projeto.zip');
  if (!resposta.ok) throw new Error('o arquivo projeto.zip não foi encontrado');
  pyodide.unpackArchive(await resposta.arrayBuffer(), 'zip', { extractDir: '/jogo' });
  pyodide.runPython('import sys\nsys.path.insert(0, "/jogo")');
  const seed = new URLSearchParams(location.search).get('seed') || '';
  return pyodide.pyimport('publicacao.ponte').Ponte(seed);
})();

/* Pedidos para /api/... vão para o Python no navegador; os outros seguem pela rede. */
window.fetch = async (endereco, opcoes) => {
  if (typeof endereco !== 'string' || !endereco.startsWith('/api/')) return buscarDeVerdade(endereco, opcoes);
  const ponte = await ponteDoJogo;
  const devolvido = ponte.atender((opcoes && opcoes.method) || 'GET', endereco, (opcoes && opcoes.body) || '');
  const [status, texto] = devolvido.toJs();
  devolvido.destroy();
  return new Response(texto, { status, headers: { 'Content-Type': 'application/json; charset=utf-8' } });
};
