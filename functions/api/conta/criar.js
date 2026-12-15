import { liberados, json, limite, lerJson } from "../_mp.js";
import { lerConta, definirSenha, criarSessao, normEmail, senhaValida } from "../_conta.js";
// Cria a senha logo após a compra (a prova de posse é o pagamento aprovado)
export async function onRequestPost({ request, env }) {
  if (await limite(env, request, "criar", 10)) return json({ erro: "Muitas tentativas. Espere um minuto." }, 429);
  const b = await lerJson(request);
  if (!b || !senhaValida(b.senha)) return json({ erro: "A senha precisa ter pelo menos 6 caracteres." }, 400);
  const l = await liberados(env, b.payment_id);
  if (l.erro) return json({ erro: "Pagamento não encontrado." }, 403);
  const email = normEmail(l.email), c = await lerConta(env, email);
  if (!c) return json({ erro: "Conta não encontrada." }, 404);
  if (c.hash) return json({ erro: "Esta conta já tem senha. Entre pela área do cliente." }, 409);
  await definirSenha(env, email, b.senha);
  return new Response(JSON.stringify({ ok: true }), { headers: { "content-type": "application/json", "set-cookie": await criarSessao(env, email) } });
}
