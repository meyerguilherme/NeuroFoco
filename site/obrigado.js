// Página de obrigado: confere o pagamento e mostra os downloads
const params = new URLSearchParams(location.hash.slice(1));
const pagamentoId = params.get('id'), chave = params.get('k') || '';
const titulo = document.getElementById('tit'), subtitulo = document.getElementById('sub'),
  lista = document.getElementById('lista'), acoes = document.getElementById('acoes');
const MAX_TENTATIVAS = 20;
let tentativas = 0;

function mostrar(t, s, comBotao) { titulo.textContent = t; subtitulo.textContent = s; acoes.hidden = !comBotao; }

async function verificar() {
  if (!pagamentoId) return mostrar('Pagamento não encontrado', 'Se você já comprou, entre na área do cliente com seu e-mail e senha.', false);
  let j;
  try { j = await fetch('/api/entrega?payment_id=' + encodeURIComponent(pagamentoId) + '&chave=' + encodeURIComponent(chave)).then(r => r.json()); }
  catch { return mostrar('Sem conexão', 'Confira sua internet e toque em "Verificar de novo".', true); }
  if (j.ok) {
    titulo.innerHTML = 'Pronto! Seus e-books <em>chegaram</em> 🎉';
    subtitulo.textContent = 'Toque para baixar:'; acoes.hidden = true;
    lista.hidden = false; document.getElementById('dica').hidden = false;
    lista.replaceChildren(...j.arquivos.map(a => {
      const link = document.createElement('a'); link.className = 'dl'; link.href = a.url; link.textContent = '📘 ' + a.nome;
      const s = document.createElement('span'); s.textContent = 'Baixar PDF ↓'; link.append(s);
      return link;
    }));
    if (j.semSenha) { document.getElementById('criar').hidden = false; document.getElementById('criarTxt').textContent = 'Seu login é ' + j.email + '. Crie uma senha para entrar na área do cliente quando quiser.'; }
    return;
  }
  if (j.motivo === 'invalido' || j.motivo === 'nao_encontrado') return mostrar('Pagamento não encontrado', 'Confira se abriu o link certo, ou fale com a gente no Instagram.', true);
  if (j.motivo === 'recusado') return mostrar('Este pagamento não foi concluído', 'Nada foi liberado. Você pode tentar de novo na página de compra.', false);
  if (j.motivo === 'indisponivel') return mostrar('O Mercado Pago está instável', 'Seu pagamento está seguro. Toque em "Verificar de novo" em instantes.', true);
  if (++tentativas < MAX_TENTATIVAS) { mostrar('Aguardando a confirmação…', 'Se pagou com Pix, isso leva alguns segundos.', false); setTimeout(verificar, 4000); }
  else mostrar('Pagamento ainda não aprovado', 'Assim que o Mercado Pago aprovar, toque em "Verificar de novo".', true);
}
document.getElementById('denovo').addEventListener('click', () => { tentativas = 0; mostrar('Conferindo…', 'Só um instante.', false); verificar(); });
verificar();

document.getElementById('criarBtn').addEventListener('click', async () => {
  const senha = document.getElementById('novaSenha').value, erro = document.getElementById('criarErro');
  erro.textContent = '';
  if (senha.length < 6) { erro.textContent = 'A senha precisa ter pelo menos 6 caracteres.'; return; }
  const r = await fetch('/api/conta/criar', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ payment_id: pagamentoId, chave, senha }) }).then(r => r.json()).catch(() => ({ erro: 'Sem conexão.' }));
  if (r.ok) location.href = '/area'; else erro.textContent = r.erro || 'Não foi possível criar a senha.';
});
