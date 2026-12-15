import { KIT, BUMP, MP_PUBLIC_KEY } from "./_catalogo.js";
import { json } from "./_mp.js";
export const onRequestGet = () => json({ kit: { preco: KIT.unit_price, de: KIT.de }, bump: { preco: BUMP.unit_price }, mpPublicKey: MP_PUBLIC_KEY });
