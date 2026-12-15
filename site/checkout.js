// Página de compra: dados, Pix com QR Code e cartão sem sair do site. Os preços vêm de /api/produtos.
const $ = id => document.getElementById(id);
const reais = v => 'R$ ' + v.toFixed(2).replace('.', ',');
const PRAZO_PIX = 30 * 60e3;
let precos = { kit: 29.9, bump: 9.9 }, chavePublica = null, brick = null, relogio = null, enviando = false;

const guardar = (k, v) => { try { v ? localStorage.setItem(k, JSON.stringify(v)) : localStorage.removeItem(k); } catch {} };
const ler = k => { try { return JSON.parse(localStorage.getItem(k)); } catch { return null; } };
const total = () => Math.round((precos.kit + ($('cbump').checked ? precos.bump : 0)) * 100) / 100;
const erro = t => { $('erro').textContent = t || ''; };
const etapa = qual => ['dados', 'pagamento', 'pix'].forEach(id => { $(id).hidden = id !== qual; });

function atualizarTotal() {
  $('total').textContent = reais(total());
  $('bump').classList.toggle('on', $('cbump').checked);
  $('itemBump').hidden = !$('cbump').checked;
}

const produtos = fetch('/api/produtos').then(r => r.json()).then(p => {
  precos = { kit: p.kit.preco, bump: p.bump.preco }; chavePublica = p.mpPublicKey;
  document.querySelector('[data-preco=de]').textContent = reais(p.kit.de);
  document.querySelector('[data-preco=bump]').textContent = reais(p.bump.preco);
  $('metodos').hidden = !chavePublica;
  atualizarTotal();
}).catch(() => {});

const salvo = ler('nf_checkout') || {};
$('nome').value = salvo.nome || ''; $('email').value = salvo.email || ''; $('cbump').checked = !!salvo.bump;
atualizarTotal();
$('cbump').addEventListener('change', atualizarTotal);

const dados = () => ({ nome: $('nome').value.trim(), email: $('email').value.trim(), bump: $('cbump').checked });

$('dados').addEventListener('submit', async e => {
  e.preventDefault(); erro();
  const d = dados();
  if (d.nome.length < 2) { erro('Digite seu nome.'); return $('nome').focus(); }
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(d.email)) { erro('Digite um e-mail válido.'); return $('email').focus(); }
  guardar('nf_checkout', d);
  await produtos;
  etapa('pagamento'); escolher('pix');
});
$('editar').addEventListener('click', () => { erro(); desmontarCartao(); etapa('dados'); });

// ---------- escolha do meio ----------
function escolher(metodo) {
  erro();
  document.querySelectorAll('[data-metodo]').forEach(b => b.setAttribute('aria-pressed', b.dataset.metodo === metodo));
  $('viaPix').hidden = metodo !== 'pix'; $('viaCartao').hidden = metodo !== 'cartao';
  metodo === 'cartao' ? montarCartao() : desmontarCartao();
}
document.querySelectorAll('[data-metodo]').forEach(b => b.addEventListener('click', () => escolher(b.dataset.metodo)));

async function cobrar(cartao) {
  if (enviando) return null;
  enviando = true; erro();
  try {
    const r = await fetch('/api/pagar', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ ...dados(), cartao }) });
    const j = await r.json();
    if (r.ok) return j;
    erro((j.erro || 'Não foi possível pagar agora.') + ' Se continuar, fale com @neurofoco.aprende.');
  } catch { erro('Sem conexão. Confira a internet e tente de novo.'); }
  finally { enviando = false; }
  return null;
}
const irParaEntrega = p => { guardar('nf_pix'); location.href = '/obrigado#id=' + p.id + '&k=' + p.chave; };

// ---------- cartão (campos seguros do Mercado Pago) ----------
const carregarSDK = () => window.MercadoPago ? Promise.resolve() : new Promise((ok, falha) => {
  const s = document.createElement('script'); s.src = 'https://sdk.mercadopago.com/js/v2'; s.onload = ok; s.onerror = falha; document.head.append(s);
});
function desmontarCartao() { if (brick) { brick.unmount(); brick = null; } }
async function montarCartao() {
  desmontarCartao();
  try {
    await carregarSDK();
    brick = await new MercadoPago(chavePublica, { locale: 'pt-BR' }).bricks().create('cardPayment', 'brick', {
      initialization: { amount: total(), payer: { email: dados().email } },
      customization: { paymentMethods: { maxInstallments: 3 }, visual: { style: { theme: 'dark', customVariables: { baseColor: '#FACC15', buttonTextColor: '#0A0F1F', formBackgroundColor: '#111A33' } } } },
      callbacks: {
        onReady: () => {}, onError: e => console.warn('mp', e),
        onSubmit: async cartao => {
          const p = await cobrar(cartao);
          if (p && p.status !== 'rejected') return irParaEntrega(p);
          if (p) erro('O cartão recusou o pagamento. Tente outro cartão ou pague com Pix.');
          montarCartao();
        },
      },
    });
  } catch { erro('Não deu para abrir o cartão. Recarregue a página ou pague com Pix.'); }
}

// ---------- Pix ----------
$('gerarPix').addEventListener('click', async () => {
  const b = $('gerarPix'); b.disabled = true; b.textContent = 'Gerando Pix…';
  const p = await cobrar();
  b.disabled = false; b.textContent = 'Gerar Pix';
  if (!p) return;
  const aberto = { ...p, fim: Date.now() + PRAZO_PIX };
  guardar('nf_pix', aberto); mostrarPix(aberto);
});
function mostrarPix(p) {
  etapa('pix'); erro();
  $('qr').src = 'data:image/png;base64,' + p.pix.qr;
  $('copiaTxt').value = p.pix.copia;
  $('pixValor').textContent = reais(p.valor);
  $('pixFim').textContent = new Date(p.fim).toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' });
  clearInterval(relogio);
  const conferir = async () => {
    const j = await fetch('/api/entrega?payment_id=' + p.id + '&chave=' + p.chave).then(r => r.json()).catch(() => null);
    if (j?.ok) { clearInterval(relogio); return irParaEntrega(p); }
    if (j?.motivo === 'recusado' || Date.now() > p.fim + 60e3) { recomecar(); erro('Este Pix venceu e nada foi cobrado. Gere um novo para continuar.'); }
  };
  relogio = setInterval(conferir, 4000); conferir();
}
function recomecar() { clearInterval(relogio); guardar('nf_pix'); etapa('dados'); erro(); }
$('cancelar').addEventListener('click', recomecar);
$('copiar').addEventListener('click', async () => {
  const b = $('copiar');
  try { await navigator.clipboard.writeText($('copiaTxt').value); b.textContent = 'Copiado!'; }
  catch { $('copiaTxt').select(); b.textContent = 'Selecionado'; }
  setTimeout(() => { b.textContent = 'Copiar'; }, 1600);
});

// recarregou a página com um Pix aberto: mostra o mesmo, sem gerar outro
const aberto = ler('nf_pix');
if (aberto?.pix && aberto.fim > Date.now()) mostrarPix(aberto); else guardar('nf_pix');
