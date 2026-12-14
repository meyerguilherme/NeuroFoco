// Página de obrigado: confere o pagamento e mostra os downloads
const params = new URLSearchParams(location.search);
const pagamentoId = params.get('payment_id') || params.get('collection_id');
const titulo = document.getElementById('tit'), subtitulo = document.getElementById('sub'),
  lista = document.getElementById('lista'), acoes = document.getElementById('acoes');
const MAX_TENTATIVAS = 20;
let tentativas = 0;

function mostrar(t, s, comBotao) { titulo.textContent = t; subtitulo.textContent = s; acoes.hidden = !comBotao; }

async function verificar() {
  if (!pagamentoId) return mostrar('Pagamento não encontrado', 'Abra esta página pelo botão "Voltar ao site" do Mercado Pago, logo após pagar.', false);
  let j;
  try { j = await fetch('/api/entrega?payment_id=' + encodeURIComponent(pagamentoId)).then(r => r.json()); }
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
    return;
  }
  if (j.motivo === 'invalido' || j.motivo === 'nao_encontrado') return mostrar('Pagamento não encontrado', 'Confira se abriu o link certo, ou fale com a gente no Instagram.', true);
  if (j.motivo === 'indisponivel') return mostrar('O Mercado Pago está instável', 'Seu pagamento está seguro. Toque em "Verificar de novo" em instantes.', true);
  if (++tentativas < MAX_TENTATIVAS) { mostrar('Aguardando a confirmação…', 'Se pagou com Pix, isso leva alguns segundos.', false); setTimeout(verificar, 4000); }
  else mostrar('Pagamento ainda não aprovado', 'Assim que o Mercado Pago aprovar, toque em "Verificar de novo".', true);
}
document.getElementById('denovo').addEventListener('click', () => { tentativas = 0; mostrar('Conferindo…', 'Só um instante.', false); verificar(); });
verificar();
