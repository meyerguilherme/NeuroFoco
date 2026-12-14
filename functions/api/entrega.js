import { NOMES } from "./_catalogo.js";
import { liberados, json } from "./_mp.js";
const DIAS = 30;
// Troca o payment_id aprovado por um código secreto de download (vale 30 dias, até 40 downloads)
export async function onRequestGet({ request, env }) {
  const id = new URL(request.url).searchParams.get("payment_id");
  const l = await liberados(env, id);
  if (l.erro) return json({ ok: false, motivo: l.erro });
  let tok = await env.PRODUTOS.get("pag:" + id);
  if (!tok) {
    tok = crypto.randomUUID().replace(/-/g, "");
    const ttl = DIAS * 86400;
    await env.PRODUTOS.put("dl:" + tok, JSON.stringify({ arquivos: l.arquivos, usos: 0 }), { expirationTtl: ttl });
    await env.PRODUTOS.put("pag:" + id, tok, { expirationTtl: ttl });
  }
  return json({ ok: true, arquivos: l.arquivos.map(a => ({ nome: NOMES[a], url: `/api/baixar?t=${tok}&f=${a}` })) });
}
