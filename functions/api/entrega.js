import { NOMES } from "./_catalogo.js";
import { liberados, json } from "./_mp.js";
import { liberarCompra } from "./_entrega.js";
// A tela do Pix e a página de obrigado perguntam aqui se já foi pago. A chave impede espiar compras de outros.
export async function onRequestGet({ request, env }) {
  const u = new URL(request.url), id = u.searchParams.get("payment_id");
  const l = await liberados(env, id, u.searchParams.get("chave") || "");
  if (l.erro) return json({ ok: false, motivo: l.erro });
  const { tok, email, semSenha } = await liberarCompra(env, id, l, u.origin);
  return json({ ok: true, email, semSenha, arquivos: l.arquivos.map(a => ({ nome: NOMES[a], url: `/api/baixar?t=${tok}&f=${a}` })) });
}
