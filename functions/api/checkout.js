import { KIT, BUMP } from "./_catalogo.js";
import { json, mp, limite } from "./_mp.js";
export async function onRequestPost({ request, env }) {
  const site = new URL(request.url).origin;
  const origem = request.headers.get("origin");
  if (origem && origem !== site) return json({ erro: "Origem não permitida" }, 403);
  if (await limite(env, request, "checkout", 8)) return json({ erro: "Muitas tentativas. Espere um minuto." }, 429);
  const txt = await request.text();
  if (txt.length > 2000) return json({ erro: "Pedido inválido" }, 413);
  let b; try { b = JSON.parse(txt); } catch { b = null; }
  if (!b || typeof b !== "object") return json({ erro: "Pedido inválido" }, 400);
  const email = typeof b.email === "string" ? b.email.trim().slice(0, 120) : "";
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) return json({ erro: "E-mail inválido" }, 400);
  const itens = [KIT, ...(b.bump === true ? [BUMP] : [])];
  const pref = {
    items: itens.map(i => ({ id: i.id, title: i.title, quantity: 1, unit_price: i.unit_price, currency_id: "BRL" })),
    payer: { email },
    metadata: { email },
    external_reference: "nf:" + itens.map(i => i.id).join("+") + ":" + crypto.randomUUID().slice(0, 8),
    back_urls: { success: site + "/obrigado", pending: site + "/obrigado", failure: site + "/checkout?voltou=1" },
    auto_return: "approved",
    statement_descriptor: "NEUROFOCO",
    payment_methods: { installments: 3 },
  };
  const r = await mp(env, "/checkout/preferences", { method: "POST", body: JSON.stringify(pref) });
  if (!r.ok) return json({ erro: "Não foi possível abrir o pagamento. Tente de novo em instantes." }, 502);
  return json({ url: r.data.init_point });
}
