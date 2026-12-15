// Área do cliente: login com e-mail e senha, lista os PDFs comprados
const $ = id => document.getElementById(id);
const post = (url, dados) => fetch(url, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(dados) }).then(r => r.json()).catch(() => ({ erro: 'Sem conexão. Tente de novo.' }));

async function carregar() {
  const j = await fetch('/api/area').then(r => r.json()).catch(() => ({}));
  if (!j.ok) { $('login').hidden = false; $('painel').hidden = true; return; }
  $('login').hidden = true; $('painel').hidden = false;
  $('quem').textContent = 'Conectado como ' + j.email;
  $('lista').replaceChildren(...j.arquivos.map(a => {
    const link = document.createElement('a'); link.className = 'dl'; link.href = a.url; link.textContent = '📘 ' + a.nome;
    const s = document.createElement('span'); s.textContent = 'Baixar PDF ↓'; link.append(s); return link;
  }));
}
async function entrar() {
  $('erro').textContent = '';
  const email = $('email').value.trim(), senha = $('senha').value;
  if (!email || !senha) { $('erro').textContent = 'Preencha e-mail e senha.'; return; }
  $('entrar').disabled = true;
  const j = await post('/api/conta/entrar', { email, senha });
  $('entrar').disabled = false;
  if (j.ok) carregar(); else $('erro').textContent = j.erro || 'Não foi possível entrar.';
}
$('entrar').addEventListener('click', entrar);
$('senha').addEventListener('keydown', e => { if (e.key === 'Enter') entrar(); });
$('esqueci').addEventListener('click', () => { $('erro').textContent = 'Chame a gente no Instagram @neurofoco.aprende com o e-mail da compra que liberamos uma nova senha.'; });
$('sair').addEventListener('click', async () => { await post('/api/conta/sair', {}); carregar(); });
carregar();
