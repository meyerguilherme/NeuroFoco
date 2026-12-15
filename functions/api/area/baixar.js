import { NOMES } from "../_catalogo.js";
import { emailDaSessao, lerConta } from "../_conta.js";
export async function onRequestGet({ request, env }) {
  const f = new URL(request.url).searchParams.get("f") || "";
  const email = await emailDaSessao(env, request);
  const c = email && await lerConta(env, email);
  if (!c) return Response.redirect(new URL("/area", request.url), 302);
  if (!c.arquivos.includes(f)) return new Response("Este material não está na sua conta.", { status: 403 });
  const pdf = await env.PRODUTOS.get("pdf:" + f, "arrayBuffer");
  if (!pdf) return new Response("Arquivo indisponível.", { status: 404 });
  const nome = NOMES[f].normalize("NFD").replace(/[^\w ]/g, "").replace(/ /g, "-");
  return new Response(pdf, { headers: { "content-type": "application/pdf", "content-disposition": `attachment; filename="NeuroFoco-${nome}.pdf"`, "cache-control": "private, no-store" } });
}
