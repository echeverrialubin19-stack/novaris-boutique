// Alerte e-mail a chaque commande payee (Stripe -> cette fonction -> e-mail via Resend).
// Variables a creer dans Netlify (jamais dans le code) :
//   STRIPE_SECRET_KEY      (deja la)
//   STRIPE_WEBHOOK_SECRET  (commence par whsec_, donne par Stripe)
//   RESEND_API_KEY         (commence par re_, donne par Resend)
//   NOTIFY_EMAIL           (optionnel, par defaut novarys.ecvr@gmail.com)
const crypto = require("crypto");

const esc = s => String(s == null ? "" : s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const eur = c => (c / 100).toFixed(2).replace(".", ",") + " €";

function signatureValide(corps, entete, secret) {
  if (!entete) return false;
  const parts = {};
  entete.split(",").forEach(p => { const [k, v] = p.split("="); (parts[k] = parts[k] || []).push(v); });
  const t = parts.t && parts.t[0];
  if (!t || !parts.v1) return false;
  if (Math.abs(Date.now() / 1000 - Number(t)) > 600) return false; // evite le rejeu
  const attendu = crypto.createHmac("sha256", secret).update(t + "." + corps).digest("hex");
  return parts.v1.some(v => {
    try { return crypto.timingSafeEqual(Buffer.from(v, "hex"), Buffer.from(attendu, "hex")); } catch (e) { return false; }
  });
}

exports.handler = async (event) => {
  const rep = (code, txt) => ({ statusCode: code, body: txt });
  if (event.httpMethod !== "POST") return rep(405, "Méthode non autorisée");

  const secret = process.env.STRIPE_WEBHOOK_SECRET;
  const cleStripe = process.env.STRIPE_SECRET_KEY;
  const cleMail = process.env.RESEND_API_KEY;
  if (!secret || !cleStripe || !cleMail) return rep(500, "Configuration incomplète sur Netlify.");

  const corps = event.isBase64Encoded ? Buffer.from(event.body, "base64").toString("utf8") : event.body;
  const entete = event.headers["stripe-signature"] || event.headers["Stripe-Signature"];
  if (!signatureValide(corps, entete, secret)) return rep(400, "Signature invalide.");

  let evt;
  try { evt = JSON.parse(corps); } catch (e) { return rep(400, "Corps illisible."); }
  if (evt.type !== "checkout.session.completed") return rep(200, "Ignoré.");
  const sid = evt.data && evt.data.object && evt.data.object.id;
  if (!sid) return rep(400, "Session absente.");

  try {
    const r = await fetch("https://api.stripe.com/v1/checkout/sessions/" + encodeURIComponent(sid) +
      "?expand[]=line_items&expand[]=shipping_cost.shipping_rate", { headers: { "Authorization": "Bearer " + cleStripe } });
    const s = await r.json();
    if (!r.ok) return rep(502, "Stripe a refusé la lecture de la commande.");
    if (s.payment_status !== "paid") return rep(200, "Pas encore payé.");

    const cd = s.customer_details || {};
    const sh = (s.shipping_details && s.shipping_details.address) || cd.address || {};
    const nomLiv = (s.shipping_details && s.shipping_details.name) || cd.name || "";
    const lignes = ((s.line_items && s.line_items.data) || []);
    const livraison = (s.shipping_cost && s.shipping_cost.shipping_rate && s.shipping_cost.shipping_rate.display_name) || "";

    const adresse = [nomLiv, sh.line1, sh.line2, [sh.postal_code, sh.city].filter(Boolean).join(" "), sh.state, sh.country].filter(Boolean).join("<br>");
    const lignesHtml = lignes.map(l =>
      "<tr><td style='padding:4px 10px'>" + esc(l.description) + "</td><td style='padding:4px 10px'>x " + esc(l.quantity) +
      "</td><td style='padding:4px 10px'>" + eur(l.amount_total) + "</td></tr>").join("");

    const html =
      "<h2>Nouvelle commande payée : " + eur(s.amount_total) + "</h2>" +
      "<table style='border-collapse:collapse'>" + lignesHtml + "</table>" +
      "<p><b>Livraison choisie :</b> " + esc(livraison) + (s.shipping_cost ? " (" + eur(s.shipping_cost.amount_total) + ")" : "") + "</p>" +
      "<p><b>Client :</b> " + esc(cd.name) + "<br><b>E-mail :</b> " + esc(cd.email) + "<br><b>Téléphone :</b> " + esc(cd.phone) + "</p>" +
      "<p><b>Adresse de livraison :</b><br>" + adresse + "</p>" +
      "<p style='color:#777'>Référence Stripe : " + esc(s.id) + "</p>";

    const m = await fetch("https://api.resend.com/emails", {
      method: "POST",
      headers: { "Authorization": "Bearer " + cleMail, "Content-Type": "application/json" },
      body: JSON.stringify({
        from: "Boutique NOVARYS <onboarding@resend.dev>",
        to: [process.env.NOTIFY_EMAIL || "novarys.ecvr@gmail.com"],
        subject: "Nouvelle commande " + eur(s.amount_total) + (cd.name ? " - " + cd.name : ""),
        html
      })
    });
    if (!m.ok) return rep(502, "L'envoi de l'e-mail a échoué.");
    return rep(200, "OK");
  } catch (e) {
    return rep(502, "Erreur pendant le traitement."); // Stripe reessaiera tout seul
  }
};
// v2
