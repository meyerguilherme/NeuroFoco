import { NOMES } from "./_catalogo.js";
const MAX_USOS = 40;
export async function onRequestGet({ request, env }) {
  const u = new URL(request.url), t = u.searchParams.get("t") || "", f = u.searchParams.get("f") || "";
  if (!/^[a-f0-9]{32}$/.test(t)) return new Response("Link inválido.", { status: 403 });
  const d = await env.PRODUTOS.get("dl:" + t, "json");
  if (!d || !d.arquivos.includes(f)) return new Response("Link expirado ou inválido. Abra de novo a página de obrigado ou fale com @neurofoco.aprende.", { status: 403 });
  if (d.usos >= MAX_USOS) return new Response("Limite de downloads atingido. Fale com @neurofoco.aprende no Instagram.", { status: 429 });
  const pdf = await env.PRODUTOS.get("pdf:" + f, "arrayBuffer");
  if (!pdf) return new Response("Arquivo indisponível.", { status: 404 });
  d.usos++; await env.PRODUTOS.put("dl:" + t, JSON.stringify(d), { expirationTtl: 30 * 86400 });
  const nome = NOMES[f].normalize("NFD").replace(/[^\w ]/g, "").replace(/ /g, "-");
  return new Response(pdf, { headers: { "content-type": "application/pdf", "content-disposition": `attachment; filename="NeuroFoco-${nome}.pdf"`, "cache-control": "private, no-store", "referrer-policy": "no-referrer" } });
}
