import { KIT, BUMP } from "./_catalogo.js";
export const json = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" } });
export async function mp(env, path, init = {}) {
  const r = await fetch("https://api.mercadopago.com" + path, { ...init, headers: { Authorization: `Bearer ${env.MP_ACCESS_TOKEN}`, "Content-Type": "application/json", ...(init.headers || {}) } });
  return { ok: r.ok, status: r.status, data: await r.json().catch(() => ({})) };
}
// external_reference = "nf:kit+amigos:uuid" -> ["kit","amigos"]
export const itensDaRef = ref => { const m = /^nf:([a-z+]+):[\w-]+$/.exec(ref || ""); return m ? m[1].split("+") : null; };
// Confere no Mercado Pago: aprovado, veio do nosso checkout e o valor pago cobre os itens
export async function liberados(env, paymentId) {
  if (!/^\d{5,20}$/.test(String(paymentId || ""))) return { erro: "invalido" };
  const r = await mp(env, `/v1/payments/${paymentId}`);
  if (r.status >= 500 || r.status === 429) return { erro: "indisponivel" };
  if (!r.ok) return { erro: "nao_encontrado" };
  if (r.data.status !== "approved") return { erro: "pendente" };
  const itens = itensDaRef(String(r.data.external_reference || ""));
  if (!itens || !itens.includes("kit")) return { erro: "nao_encontrado" };
  const comBump = itens.includes("amigos");
  const esperado = KIT.unit_price + (comBump ? BUMP.unit_price : 0);
  if (Number(r.data.transaction_amount) + 0.01 < esperado) return { erro: "nao_encontrado" };
  return { arquivos: [...KIT.arquivos, ...(comBump ? BUMP.arquivos : [])] };
}
