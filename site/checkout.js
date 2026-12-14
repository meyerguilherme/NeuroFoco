// Página de compra: preços vêm de /api/produtos (fonte única), dados ficam salvos se o pagamento não for concluído
const caixaBump = document.getElementById('cbump'), totalEl = document.getElementById('total'),
  botaoPagar = document.getElementById('pagar'), erroEl = document.getElementById('erro'), emailEl = document.getElementById('email');
const reais = v => 'R$ ' + v.toFixed(2).replace('.', ',');
let precos = { kit: 29.9, bump: 9.9 };
const TEXTO_BOTAO = 'Pagar com Pix ou cartão →';

function atualizarTotal() {
  totalEl.textContent = reais(precos.kit + (caixaBump.checked ? precos.bump : 0));
  document.getElementById('bump').classList.toggle('on', caixaBump.checked);
}

fetch('/api/produtos').then(r => r.json()).then(p => {
  precos = { kit: p.kit.preco, bump: p.bump.preco };
  document.querySelector('[data-preco=kit]').textContent = reais(p.kit.preco);
  document.querySelector('[data-preco=de]').textContent = reais(p.kit.de);
  document.querySelector('[data-preco=bump]').textContent = reais(p.bump.preco);
  atualizarTotal();
}).catch(() => {});

// restaura o que a pessoa preencheu antes de ir ao Mercado Pago
try {
  const salvo = JSON.parse(localStorage.getItem('nf_checkout') || '{}');
  if (salvo.email) emailEl.value = salvo.email;
  if (salvo.bump) caixaBump.checked = true;
} catch {}
if (new URLSearchParams(location.search).has('voltou')) document.getElementById('voltou').hidden = false;
atualizarTotal();
caixaBump.addEventListener('change', atualizarTotal);
emailEl.addEventListener('keydown', e => { if (e.key === 'Enter') pagar(); });
botaoPagar.addEventListener('click', pagar);

async function pagar() {
  const email = emailEl.value.trim();
  erroEl.textContent = '';
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) { erroEl.textContent = 'Digite um e-mail válido.'; emailEl.focus(); return; }
  if (botaoPagar.disabled) return;
  botaoPagar.disabled = true; botaoPagar.textContent = 'Abrindo pagamento…';
  try { localStorage.setItem('nf_checkout', JSON.stringify({ email, bump: caixaBump.checked })); } catch {}
  try {
    const r = await fetch('/api/checkout', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ email, bump: caixaBump.checked }) });
    const j = await r.json();
    if (j.url) { location.href = j.url; return; }
    erroEl.textContent = (j.erro || 'Erro ao abrir o pagamento.') + ' Se continuar, fale com @neurofoco.aprende.';
  } catch { erroEl.textContent = 'Sem conexão. Confira a internet e tente de novo.'; }
  botaoPagar.disabled = false; botaoPagar.textContent = TEXTO_BOTAO;
}
