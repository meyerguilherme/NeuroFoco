// Fonte única de produtos e preços (o site lê daqui via /api/produtos)
export const KIT = { id: "kit", title: "Kit NeuroFoco (4 e-books)", unit_price: 29.9, de: 97, arquivos: ["01", "02", "03", "04"] };
export const BUMP = { id: "amigos", title: "Amigos & Brincadeiras (e-book extra)", unit_price: 9.9, arquivos: ["05"] };
export const NOMES = { "01": "Método NeuroFoco para TDAH", "02": "Aprender do Jeito Autista", "03": "Kit Imprimível", "04": "Guia Escola Parceira", "05": "Amigos & Brincadeiras" };
// Public Key de produção do Mercado Pago: é pública por natureza, o navegador usa para proteger os dados do cartão
export const MP_PUBLIC_KEY = "APP_USR-7bdd990e-19b3-4dab-a1b1-41b8d51ce138";
