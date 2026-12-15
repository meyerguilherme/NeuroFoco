import { KIT, BUMP } from "./_catalogo.js";
import { json, mp, limite } from "./_mp.js";
import { emailValido, normEmail, novoToken } from "./_conta.js";
// Cria o pagamento direto na API do Mercado Pago (Pix ou cartão), sem sair do site
export async function onRequestPost({ request, env }) {
  const site = new URL(request.url).origin, origem = request.headers.get("origin");
  if (origem && origem !== site) return json({ erro: "Origem não permitida" }, 403);
  if (await limite(env, request, "pagar", 8)) return json({ erro: "Muitas tentativas. Espere um minuto." }, 429);
  const txt = await request.text();
  if (txt.length > 4000) return json({ erro: "Pedido inválido" }, 413);
  let b; try { b = JSON.parse(txt); } catch { b = null; }
  if (!b || typeof b !== "object") return json({ erro: "Pedido inválido" }, 400);
  const email = normEmail(b.email), nome = String(b.nome || "").replace(/[<>]/g, "").replace(/\s+/g, " ").trim().slice(0, 100);
  if (nome.length < 2 || !emailValido(email)) return json({ erro: "Confira o nome e o e-mail." }, 400);

  const itens = [KIT, ...(b.bump === true ? [BUMP] : [])];
  const [primeiro, ...resto] = nome.split(" ");
  const chave = novoToken();
  const corpo = {
    transaction_amount: Math.round(itens.reduce((s, i) => s + i.unit_price, 0) * 100) / 100,
    description: "NeuroFoco - " + itens.map(i => i.title).join(" + "),
    external_reference: "nf:" + itens.map(i => i.id).join("+") + ":" + crypto.randomUUID().slice(0, 8),
    notification_url: site + "/api/webhook-mp",
    statement_descriptor: "NEUROFOCO",
    payer: { email, first_name: primeiro, last_name: resto.join(" ") || undefined },
    metadata: { email, chave },
  };
  const cartao = b.cartao && typeof b.cartao === "object" ? b.cartao : null;
  if (cartao) {
    if (!/^[\w-]{8,200}$/.test(String(cartao.token || "")) || !/^[a-z_]{2,30}$/.test(String(cartao.payment_method_id || ""))) return json({ erro: "Dados do cartão incompletos." }, 400);
    const doc = cartao.payer?.identification, num = String(doc?.number || "").replace(/\D/g, "");
    if (["CPF", "CNPJ"].includes(doc?.type) && /^\d{11,14}$/.test(num)) corpo.payer.identification = { type: doc.type, number: num };
    if (/^\d{1,10}$/.test(String(cartao.issuer_id || ""))) corpo.issuer_id = String(cartao.issuer_id);
    Object.assign(corpo, { token: cartao.token, payment_method_id: cartao.payment_method_id, installments: Math.min(3, Math.max(1, Math.trunc(Number(cartao.installments)) || 1)) });
  } else {
    corpo.payment_method_id = "pix";
    corpo.date_of_expiration = new Date(Date.now() + 30 * 60e3).toISOString().replace("Z", "-00:00");
  }
  const r = await mp(env, "/v1/payments", { method: "POST", body: JSON.stringify(corpo), headers: { "X-Idempotency-Key": crypto.randomUUID() } });
  if (!r.ok) {
    console.log("pagar", r.status, r.data.message, JSON.stringify(r.data.cause || ""));
    return json({ erro: cartao ? "O cartão não foi aceito. Confira os dados ou pague com Pix." : "Não foi possível gerar o Pix agora. Tente de novo em instantes.", codigo: r.data.cause?.[0]?.code }, 502);
  }
  const t = r.data.point_of_interaction?.transaction_data;
  if (!cartao && !t?.qr_code) return json({ erro: "Não foi possível gerar o Pix agora. Tente de novo em instantes." }, 502);
  return json({ id: String(r.data.id), chave, status: r.data.status, valor: corpo.transaction_amount, pix: cartao ? null : { copia: t.qr_code, qr: t.qr_code_base64 } });
}
