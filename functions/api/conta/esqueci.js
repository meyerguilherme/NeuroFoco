import { json, limite, lerJson } from "../_mp.js";
import { lerConta, criarReset, enviarEmail, botao, normEmail } from "../_conta.js";
// Sempre responde igual (não revela se o e-mail existe)
export async function onRequestPost({ request, env }) {
  if (await limite(env, request, "esqueci", 4)) return json({ erro: "Muitas tentativas. Espere um minuto." }, 429);
  const email = normEmail((await lerJson(request))?.email);
  if (email && await lerConta(env, email)) {
    const site = new URL(request.url).origin;
    await enviarEmail(env, email, "Redefinir sua senha NeuroFoco", `<h2>Redefinir senha</h2><p>Toque no botão para escolher uma nova senha. O link vale 24 horas.</p>${botao(`${site}/senha?t=${await criarReset(env, email, 1)}`, "Escolher nova senha")}<p>Se não foi você, ignore este e-mail.</p>`);
  }
  return json({ ok: true });
}
