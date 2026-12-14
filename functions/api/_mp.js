// Produtos e utilidades do Mercado Pago (token fica só no segredo MP_ACCESS_TOKEN do Cloudflare)
export const KIT = { id: "kit", title: "Kit NeuroFoco (4 e-books)", unit_price: 29.9, arquivos: ["01", "02", "03", "04"] };
export const BUMP = { id: "amigos", title: "Amigos & Brincadeiras (e-book extra)", unit_price: 9.9, arquivos: ["05"] };
export const NOMES = { "01": "Método NeuroFoco para TDAH", "02": "Aprender do Jeito Autista", "03": "Kit Imprimível", "04": "Guia Escola Parceira", "05": "Amigos & Brincadeiras" };
export const json = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" } });
export async function mp(env, path, init = {}) {
  const r = await fetch("https://api.mercadopago.com" + path, { ...init, headers: { Authorization: `Bearer ${env.MP_ACCESS_TOKEN}`, "Content-Type": "application/json", ...(init.headers || {}) } });
  return { ok: r.ok, status: r.status, data: await r.json().catch(() => ({})) };
}
// Confere no Mercado Pago se o pagamento foi aprovado e quais arquivos ele libera
export async function liberados(env, paymentId) {
  if (!/^\d{5,20}$/.test(String(paymentId || ""))) return null;
  const r = await mp(env, `/v1/payments/${paymentId}`);
  if (!r.ok || r.data.status !== "approved") return null;
  const ref = String(r.data.external_reference || "");
  if (!ref.startsWith("nf:")) return null;
  const arq = [...KIT.arquivos, ...(ref.includes("amigos") ? BUMP.arquivos : [])];
  return { arquivos: arq, email: r.data.payer?.email || "" };
}
