export async function onRequestPost({ request, env }) {
  const m = /(?:^|;\s*)nf_sessao=([a-f0-9]{48})/.exec(request.headers.get("cookie") || "");
  if (m) await env.PRODUTOS.delete("sess:" + m[1]);
  return new Response('{"ok":true}', { headers: { "content-type": "application/json", "set-cookie": "nf_sessao=; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Lax" } });
}
