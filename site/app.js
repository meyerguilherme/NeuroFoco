// NeuroFoco · interações da landing page
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];

// LINK DO MERCADO PAGO: cole aqui quando o checkout estiver pronto e todos os botões de compra passam a usá-lo
const CHECKOUT_URL = '/checkout';

// barra de compra: sempre visível, some só quando o bloco de compra está na tela
const barra = $('.barra'); barra.classList.add('on');
new IntersectionObserver(es => es.forEach(e => barra.classList.toggle('on', !e.isIntersecting)), { threshold: .3 }).observe($('#comprar'));

// boletim: alternar antes/depois e virar sozinho quando aparece na tela
const papel = $('.papel');
const estado = e => {
  papel.dataset.estado = e;
  $$('.troca button').forEach(b => b.setAttribute('aria-selected', b.dataset.estado === e));
  $$('.papel .n').forEach(td => td.textContent = td.dataset[e === 'antes' ? 'a' : 'd']);
};
$$('.troca button').forEach(b => b.addEventListener('click', () => estado(b.dataset.estado)));
new IntersectionObserver((es, o) => es.forEach(x => { if (x.isIntersecting) { setTimeout(() => estado('depois'), 1400); o.disconnect(); } }), { threshold: .6 }).observe(papel);

// cartões que viram
$$('.flip').forEach(b => b.addEventListener('click', () => b.setAttribute('aria-pressed', b.getAttribute('aria-pressed') !== 'true')));

// timer visual (demo 30x mais rápido)
const timer = $('.timer'), tempo = $('.tempo'), play = $('#play'), reset = $('#reset');
let total = 600, resta = 600, id = null;
const fmt = s => `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
const desenha = () => { tempo.textContent = fmt(resta); timer.style.setProperty('--p', (resta / total) * 100); };
const para = () => { clearInterval(id); id = null; play.textContent = 'Continuar bloco'; };
play.addEventListener('click', () => {
  if (id) return para();
  if (resta <= 0) resta = total;
  play.textContent = 'Pausar';
  id = setInterval(() => {
    resta = Math.max(0, resta - 3);
    desenha();
    if (!resta) { para(); play.textContent = 'Começar de novo'; $('.feito').textContent = 'Bloco concluído! Hora da pausa com movimento.'; }
  }, 100);
});
reset.addEventListener('click', () => { para(); play.textContent = 'Começar bloco'; resta = total; desenha(); });
$$('.idades button').forEach(b => b.addEventListener('click', () => {
  $$('.idades button').forEach(x => x.setAttribute('aria-checked', x === b));
  para(); play.textContent = 'Começar bloco';
  total = resta = +b.dataset.min * 60; desenha();
}));

// checklist com comemoração
const caixas = $$('.lista input');
caixas.forEach(c => c.addEventListener('change', () => {
  const n = caixas.filter(x => x.checked).length;
  $('.feito').textContent = n === caixas.length ? '🎉 Tudo feito! +3 pontos na tabela.' : n ? `${n} de ${caixas.length} feitos. Próximo passo!` : '';
  if (n === caixas.length && !matchMedia('(prefers-reduced-motion: reduce)').matches) confete();
}));
function confete() {
  const cores = ['#F4B942', '#E76F51', '#1F7A70', '#2A9D8F'];
  for (let i = 0; i < 40; i++) {
    const p = document.createElement('i');
    Object.assign(p.style, { position: 'fixed', left: '50%', top: '55%', width: '10px', height: '14px', background: cores[i % 4], borderRadius: '3px', zIndex: 99, pointerEvents: 'none' });
    document.body.append(p);
    const a = Math.random() * Math.PI * 2, d = 120 + Math.random() * 260;
    p.animate([{ transform: 'translate(-50%,-50%)', opacity: 1 }, { transform: `translate(${Math.cos(a) * d}px,${Math.sin(a) * d + 160}px) rotate(${Math.random() * 720}deg)`, opacity: 0 }], { duration: 1200 + Math.random() * 600, easing: 'cubic-bezier(.2,.8,.3,1)' }).onfinish = () => p.remove();
  }
}

// botões de compra: sem link ainda, os do topo levam ao bloco de compra
$$('[data-checkout]').forEach(a => {
  if (CHECKOUT_URL) { a.href = CHECKOUT_URL; return; }
  if (a.closest('#comprar')) a.addEventListener('click', e => { e.preventDefault(); alert('Checkout do Mercado Pago em configuração. Em breve!'); });
});
