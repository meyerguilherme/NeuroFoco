import { liberados, json, NOMES } from "./_mp.js";
export async function onRequestGet({ request, env }) {
  const id = new URL(request.url).searchParams.get("payment_id");
  const l = await liberados(env, id);
  if (!l) return json({ ok: false });
  return json({ ok: true, arquivos: l.arquivos.map(a => ({ id: a, nome: NOMES[a], url: `/api/baixar?payment_id=${id}&f=${a}` })) });
}
