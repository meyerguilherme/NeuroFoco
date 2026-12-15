// Contas de clientes (KV): conta:<email> -> {hash, sal, arquivos[]}; sess:<token> -> email; reset:<token> -> email
const enc = new TextEncoder();
const hex = b => [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, "0")).join("");
export const novoToken = () => hex(crypto.getRandomValues(new Uint8Array(24)));
export const normEmail = e => String(e || "").trim().toLowerCase().slice(0, 120);
export const emailValido = e => /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(e);
const DIA = 86400;

export async function hashSenha(senha, sal) {
  const k = await crypto.subtle.importKey("raw", enc.encode(senha), "PBKDF2", false, ["deriveBits"]);
  return hex(await crypto.subtle.deriveBits({ name: "PBKDF2", hash: "SHA-256", salt: enc.encode(sal), iterations: 100000 }, k, 256));
}
export const lerConta = (env, email) => env.PRODUTOS.get("conta:" + email, "json");
export const salvarConta = (env, email, c) => env.PRODUTOS.put("conta:" + email, JSON.stringify(c));

// Garante a conta do comprador e junta os arquivos comprados
export async function garantirConta(env, email, arquivos) {
  const c = (await lerConta(env, email)) || { arquivos: [] };
  const novo = !c.hash;
  c.arquivos = [...new Set([...c.arquivos, ...arquivos])].sort();
  await salvarConta(env, email, c);
  return { conta: c, semSenha: novo };
}
export async function definirSenha(env, email, senha) {
  const c = await lerConta(env, email);
  if (!c) return false;
  c.sal = novoToken(); c.hash = await hashSenha(senha, c.sal);
  await salvarConta(env, email, c);
  return true;
}
export async function criarSessao(env, email) {
  const t = novoToken();
  await env.PRODUTOS.put("sess:" + t, email, { expirationTtl: 30 * DIA });
  return `nf_sessao=${t}; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=${30 * DIA}`;
}
export async function emailDaSessao(env, request) {
  const m = /(?:^|;\s*)nf_sessao=([a-f0-9]{48})/.exec(request.headers.get("cookie") || "");
  return m ? env.PRODUTOS.get("sess:" + m[1]) : null;
}
export async function criarReset(env, email, dias = 1) {
  const t = novoToken();
  await env.PRODUTOS.put("reset:" + t, email, { expirationTtl: dias * DIA });
  return t;
}
export const senhaValida = s => typeof s === "string" && s.length >= 6 && s.length <= 100;

// E-mail transacional pelo Brevo (grátis até 300/dia). Segredos: BREVO_API_KEY e EMAIL_REMETENTE
export async function enviarEmail(env, para, assunto, corpo) {
  if (!env.BREVO_API_KEY || !env.EMAIL_REMETENTE) return false;
  const html = `<div style="font-family:Arial,sans-serif;max-width:520px;margin:auto;color:#1E293B;line-height:1.5">${corpo}
<p style="color:#64748B;font-size:13px;margin-top:24px">Dúvidas? Fale com a gente no Instagram @neurofoco.aprende</p></div>`;
  const r = await fetch("https://api.brevo.com/v3/smtp/email", { method: "POST", headers: { "api-key": env.BREVO_API_KEY, "content-type": "application/json", accept: "application/json" },
    body: JSON.stringify({ sender: { name: "NeuroFoco", email: env.EMAIL_REMETENTE }, to: [{ email: para }], subject: assunto, htmlContent: html }) }).catch(() => null);
  return !!r?.ok;
}
export const botao = (url, txt) => `<p><a href="${url}" style="display:inline-block;background:#FACC15;color:#0A0F1F;font-weight:800;padding:14px 22px;border-radius:12px;text-decoration:none">${txt}</a></p>`;
