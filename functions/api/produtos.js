import { KIT, BUMP } from "./_catalogo.js";
import { json } from "./_mp.js";
export const onRequestGet = ({ env }) => json({ kit: { preco: KIT.unit_price, de: KIT.de }, bump: { preco: BUMP.unit_price }, mpPublicKey: env.MP_PUBLIC_KEY || null });
