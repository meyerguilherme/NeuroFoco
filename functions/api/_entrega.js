import { garantirConta, lerConta, criarReset, enviarEmail, botao, normEmail } from "./_conta.js";
const TTL = 30 * 86400;
// Cria o link de download e a conta do cliente; o e-mail de acesso sai uma vez só por pagamento
export async function liberarCompra(env, id, l, site) {
  const email = normEmail(l.email);
  const pronto = await env.PRODUTOS.get("pag:" + id);
  if (pronto) return { tok: pronto, email, semSenha: !!email && !(await lerConta(env, email))?.hash };
  const tok = crypto.randomUUID().replace(/-/g, "");
  await env.PRODUTOS.put("dl:" + tok, JSON.stringify({ arquivos: l.arquivos, usos: 0 }), { expirationTtl: TTL });
  await env.PRODUTOS.put("pag:" + id, tok, { expirationTtl: TTL });
  if (!email) return { tok, email, semSenha: false };
  const { semSenha } = await garantirConta(env, email, l.arquivos);
  const corpo = semSenha
    ? `<h2>Seu acesso ao NeuroFoco chegou! 🎉</h2><p>Seus e-books já estão na sua <b>área do cliente</b>. Crie sua senha para acessar quando quiser:</p>${botao(`${site}/senha?t=${await criarReset(env, email, 7)}`, "Criar minha senha")}<p>Seu login é este e-mail: <b>${email.replace(/[<>&"]/g, "")}</b></p>`
    : `<h2>Seu novo material chegou! 🎉</h2><p>Já está na sua área do cliente.</p>${botao(`${site}/area`, "Abrir minha área")}`;
  await enviarEmail(env, email, "Seu acesso ao NeuroFoco", corpo);
  return { tok, email, semSenha };
}
