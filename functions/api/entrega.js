import { NOMES } from "./_catalogo.js";
import { liberados, json } from "./_mp.js";
import { garantirConta, criarReset, enviarEmail, botao, normEmail } from "./_conta.js";
const DIAS = 30;
// Pagamento aprovado: link de download imediato + conta na área do cliente (e-mail com acesso, uma vez só)
export async function onRequestGet({ request, env }) {
  const id = new URL(request.url).searchParams.get("payment_id");
  const l = await liberados(env, id);
  if (l.erro) return json({ ok: false, motivo: l.erro });
  const email = normEmail(l.email);
  let tok = await env.PRODUTOS.get("pag:" + id);
  let semSenha = false;
  if (!tok) {
    tok = crypto.randomUUID().replace(/-/g, "");
    const ttl = DIAS * 86400;
    await env.PRODUTOS.put("dl:" + tok, JSON.stringify({ arquivos: l.arquivos, usos: 0 }), { expirationTtl: ttl });
    await env.PRODUTOS.put("pag:" + id, tok, { expirationTtl: ttl });
    if (email) {
      const r = await garantirConta(env, email, l.arquivos);
      semSenha = r.semSenha;
      const site = new URL(request.url).origin;
      const corpo = semSenha
        ? `<h2>Bem-vinda ao NeuroFoco! 🎉</h2><p>Seus e-books já estão na sua <b>área do cliente</b>. Crie sua senha para acessar quando quiser:</p>${botao(`${site}/senha?t=${await criarReset(env, email, 7)}`, "Criar minha senha")}<p>Seu login é este e-mail: <b>${email}</b></p>`
        : `<h2>Seu novo material chegou! 🎉</h2><p>Já está na sua área do cliente.</p>${botao(`${site}/area`, "Abrir minha área")}`;
      await enviarEmail(env, email, "Seu acesso ao NeuroFoco", corpo);
    }
  } else if (email) {
    const c = await env.PRODUTOS.get("conta:" + email, "json");
    semSenha = !c?.hash;
  }
  return json({ ok: true, email, semSenha, arquivos: l.arquivos.map(a => ({ nome: NOMES[a], url: `/api/baixar?t=${tok}&f=${a}` })) });
}
