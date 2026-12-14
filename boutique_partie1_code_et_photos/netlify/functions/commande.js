// Lit une commande Stripe juste apres le paiement, pour la page merci.html :
// - suivi des achats Google Merchant Center (montant, articles)
// - enquete Google Avis clients (e-mail, pays, date de livraison estimee)
// Ne renvoie rien si la session n'est pas payee ou date de plus de 48 h.
exports.handler = async (event) => {
  const rep = (code, obj) => ({ statusCode: code, headers: { "Content-Type": "application/json", "Cache-Control": "no-store" }, body: JSON.stringify(obj) });
  const cle = process.env.STRIPE_SECRET_KEY;
  const id = (event.queryStringParameters || {}).commande || "";
  if (!cle) return rep(500, { erreur: "config" });
  if (!/^cs_(live|test)_[A-Za-z0-9]{10,200}$/.test(id)) return rep(400, { erreur: "commande" });
  try {
    const r = await fetch("https://api.stripe.com/v1/checkout/sessions/" + id + "?expand[]=line_items", { headers: { "Authorization": "Bearer " + cle } });
    if (!r.ok) return rep(404, { erreur: "introuvable" });
    const s = await r.json();
    if (s.payment_status !== "paid" || Date.now() / 1000 - s.created > 172800) return rep(404, { erreur: "introuvable" });
    const cd = s.customer_details || {};
    const ship = (s.collected_information && s.collected_information.shipping_details) || s.shipping_details || {};
    const pays = ((ship.address || {}).country) || ((cd.address || {}).country) || "FR";
    const articles = ((s.line_items || {}).data || []).map(l => {
      const m = String(l.description || "").match(/\b(\d{4,6})\b/);
      return { ref: m ? m[1] : "", nom: l.description || "", qte: l.quantity || 1, prix: Math.round((l.amount_total || 0) / (l.quantity || 1)) / 100 };
    });
    return rep(200, { commande: id.slice(-12), email: cd.email || "", pays: pays, total: (s.amount_total || 0) / 100, livraison: ((s.total_details || {}).amount_shipping || 0) / 100, articles: articles });
  } catch (e) {
    return rep(502, { erreur: "stripe" });
  }
};
