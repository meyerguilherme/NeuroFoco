import { NOMES } from "../_catalogo.js";
import { json } from "../_mp.js";
import { emailDaSessao, lerConta } from "../_conta.js";
export async function onRequestGet({ request, env }) {
  const email = await emailDaSessao(env, request);
  const c = email && await lerConta(env, email);
  if (!c) return json({ ok: false }, 401);
  return json({ ok: true, email, arquivos: c.arquivos.map(a => ({ nome: NOMES[a], url: `/api/area/baixar?f=${a}` })) });
}
