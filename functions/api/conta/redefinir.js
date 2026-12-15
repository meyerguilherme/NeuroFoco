import { json, limite, lerJson } from "../_mp.js";
import { definirSenha, criarSessao, senhaValida } from "../_conta.js";
export async function onRequestPost({ request, env }) {
  if (await limite(env, request, "redefinir", 8)) return json({ erro: "Muitas tentativas. Espere um minuto." }, 429);
  const b = await lerJson(request);
  if (!b || !/^[a-f0-9]{48}$/.test(String(b.t)) || !senhaValida(b.senha)) return json({ erro: "A senha precisa ter pelo menos 6 caracteres." }, 400);
  const email = await env.PRODUTOS.get("reset:" + b.t);
  if (!email) return json({ erro: "Link expirado. Peça um novo em \"Esqueci minha senha\"." }, 410);
  await definirSenha(env, email, b.senha);
  await env.PRODUTOS.delete("reset:" + b.t);
  return new Response(JSON.stringify({ ok: true }), { headers: { "content-type": "application/json", "set-cookie": await criarSessao(env, email) } });
}
