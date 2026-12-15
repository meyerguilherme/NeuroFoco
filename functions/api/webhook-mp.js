import { liberados, json } from "./_mp.js";
import { liberarCompra } from "./_entrega.js";
// Aviso do Mercado Pago: libera o acesso mesmo se o cliente fechar a página. Não confia no corpo, busca o pagamento na API.
export async function onRequestPost({ request, env }) {
  const url = new URL(request.url), corpo = await request.json().catch(() => ({}));
  const id = String(url.searchParams.get("data.id") || corpo?.data?.id || "");
  const tipo = url.searchParams.get("type") || corpo?.type;
  if (tipo !== "payment" || !/^\d{5,20}$/.test(id)) return json({ ok: true });
  const l = await liberados(env, id);
  if (l.erro === "indisponivel") return json({ erro: "temporario" }, 503); // o Mercado Pago tenta de novo
  if (!l.erro) await liberarCompra(env, id, l, url.origin);
  return json({ ok: true });
}
