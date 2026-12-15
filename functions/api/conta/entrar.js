import { json, limite, lerJson } from "../_mp.js";
import { lerConta, hashSenha, criarSessao, normEmail } from "../_conta.js";
export async function onRequestPost({ request, env }) {
  if (await limite(env, request, "entrar", 8)) return json({ erro: "Muitas tentativas. Espere um minuto." }, 429);
  const b = await lerJson(request);
  const email = normEmail(b?.email), senha = String(b?.senha || "");
  const c = email && await lerConta(env, email);
  if (!c?.hash || (await hashSenha(senha, c.sal)) !== c.hash) return json({ erro: "E-mail ou senha incorretos." }, 401);
  return new Response(JSON.stringify({ ok: true }), { headers: { "content-type": "application/json", "set-cookie": await criarSessao(env, email) } });
}
