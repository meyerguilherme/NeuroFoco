import { liberados, NOMES } from "./_mp.js";
export async function onRequestGet({ request, env }) {
  const u = new URL(request.url), id = u.searchParams.get("payment_id"), f = u.searchParams.get("f");
  const l = await liberados(env, id);
  if (!l || !l.arquivos.includes(f)) return new Response("Pagamento não encontrado ou não aprovado.", { status: 403 });
  const pdf = await env.PRODUTOS.get("pdf:" + f, "arrayBuffer");
  if (!pdf) return new Response("Arquivo indisponível.", { status: 404 });
  const nome = (NOMES[f] || "ebook").normalize("NFD").replace(/[^\w ]/g, "").replace(/ /g, "-");
  return new Response(pdf, { headers: { "content-type": "application/pdf", "content-disposition": `attachment; filename="NeuroFoco-${nome}.pdf"`, "cache-control": "private, no-store" } });
}
