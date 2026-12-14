import { KIT, BUMP, json, mp } from "./_mp.js";
export async function onRequestPost({ request, env }) {
  const b = await request.json().catch(() => ({}));
  const email = String(b.email || "").trim().slice(0, 120);
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) return json({ erro: "E-mail inválido" }, 400);
  const itens = [KIT, ...(b.bump ? [BUMP] : [])];
  const site = env.SITE || new URL(request.url).origin;
  const pref = {
    items: itens.map(i => ({ id: i.id, title: i.title, quantity: 1, unit_price: i.unit_price, currency_id: "BRL" })),
    payer: { email },
    external_reference: "nf:" + itens.map(i => i.id).join("+") + ":" + crypto.randomUUID().slice(0, 8),
    back_urls: { success: site + "/obrigado", pending: site + "/obrigado", failure: site + "/checkout" },
    auto_return: "approved",
    statement_descriptor: "NEUROFOCO",
    payment_methods: { installments: 3 },
  };
  const r = await mp(env, "/checkout/preferences", { method: "POST", body: JSON.stringify(pref) });
  if (!r.ok) return json({ erro: "Não foi possível abrir o pagamento. Tente de novo." }, 502);
  return json({ url: r.data.init_point });
}
