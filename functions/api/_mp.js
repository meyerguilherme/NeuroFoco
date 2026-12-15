import { KIT, BUMP } from "./_catalogo.js";
export const json = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" } });
export async function mp(env, path, init = {}) {
  const r = await fetch("https://api.mercadopago.com" + path, { ...init, headers: { Authorization: `Bearer ${env.MP_ACCESS_TOKEN}`, "Content-Type": "application/json", ...(init.headers || {}) } });
  return { ok: r.ok, status: r.status, data: await r.json().catch(() => ({})) };
}
// external_reference = "nf:kit+amigos:uuid" -> ["kit","amigos"]
export const itensDaRef = ref => { const m = /^nf:([a-z+]+):[\w-]+$/.exec(ref || ""); return m ? m[1].split("+") : null; };
// chave: segredo devolvido só a quem criou o pagamento (o webhook chama sem ela)
// Confere no Mercado Pago: aprovado, veio do nosso checkout e o valor pago cobre os itens
export async function liberados(env, paymentId, chave) {
  if (!/^\d{5,20}$/.test(String(paymentId || ""))) return { erro: "invalido" };
  const r = await mp(env, `/v1/payments/${paymentId}`);
  if (r.status >= 500 || r.status === 429) return { erro: "indisponivel" };
  if (!r.ok) return { erro: "nao_encontrado" };
  if (chave !== undefined && (!r.data.metadata?.chave || r.data.metadata.chave !== chave)) return { erro: "nao_encontrado" };
  if (["rejected", "cancelled", "refunded", "charged_back"].includes(r.data.status)) return { erro: "recusado" };
  if (r.data.status !== "approved") return { erro: "pendente" };
  const itens = itensDaRef(String(r.data.external_reference || ""));
  if (!itens || !itens.includes("kit")) return { erro: "nao_encontrado" };
  const comBump = itens.includes("amigos");
  const esperado = KIT.unit_price + (comBump ? BUMP.unit_price : 0);
  if (Number(r.data.transaction_amount) + 0.01 < esperado) return { erro: "nao_encontrado" };
  return { arquivos: [...KIT.arquivos, ...(comBump ? BUMP.arquivos : [])], email: r.data.metadata?.email || r.data.payer?.email || "" };
}
// limite simples por IP e por minuto (KV)
export async function limite(env, request, nome, max) {
  const ip = request.headers.get("cf-connecting-ip") || "x", k = `rl:${nome}:${ip}:${Math.floor(Date.now() / 60000)}`;
  const n = Number(await env.PRODUTOS.get(k)) || 0;
  if (n >= max) return true;
  await env.PRODUTOS.put(k, String(n + 1), { expirationTtl: 120 });
  return false;
}
export async function lerJson(request) {
  const t = await request.text();
  if (t.length > 2000) return null;
  try { const j = JSON.parse(t); return j && typeof j === "object" ? j : null; } catch { return null; }
}
