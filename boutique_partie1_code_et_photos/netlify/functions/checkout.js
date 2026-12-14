// NOVARIS - Paiement du panier avec Stripe Checkout (fonction Netlify)
// La clé secrète Stripe se met dans Netlify (STRIPE_SECRET_KEY), jamais dans ce fichier.
// Les prix sont ceux ci-dessous : le client ne peut pas les modifier depuis son navigateur.

const LIVRAISON_NORMALE = 3.90;   // livraison standard suivie, en euros
const SEUIL_GRATUIT = 60;         // livraison offerte à partir de ce montant d'articles (en euros)
const DELAI_MIN = 4;              // jours ouvrés (fournisseur + préparation + transport)
const DELAI_MAX = 8;
const PAYS = ["FR", "BE", "LU", "DE", "ES", "IT", "NL", "CH"];

const CATALOGUE = {
  "LEGO 43022 : Casque Lewis Hamilton, Scuderia Ferrari HP": 85.99,
  "LEGO 43014 : Casque Charles Leclerc, Scuderia Ferrari HP": 85.99,
  "LEGO 43023 : Casque Lando Norris, McLaren Mastercard F1 Team": 85.99,
  "LEGO 43017 : Casque Oscar Piastri, McLaren Mastercard F1 Team": 85.99,
  "LEGO 43024 : Casque Ayrton Senna": 85.99,
  "LEGO Speed Champions 77251 : McLaren F1 Team MCL38": 23.99,
  "LEGO Speed Champions 77243 : Oracle Red Bull Racing RB20": 23.99,
  "LEGO Speed Champions 77259 : Audi Revolut F1 Team R26": 24.99,
  "LEGO Speed Champions 77258 : Voiture de course F1 Academy": 24.99,
  "LEGO Speed Champions 77246 : Voiture F1 Visa Cash App RB (Red Bull)": 23.99,
  "LEGO Speed Champions 77242 : Ferrari SF-24": 23.99,
  "LEGO Speed Champions 77244 : Mercedes-AMG PETRONAS F1 Team W15 E Performance": 23.99,
  "LEGO Speed Champions 77248 : BWT Alpine F1 Team A524": 23.99,
  "LEGO Icons 10313 : Bouquet de fleurs sauvages": 55.99,
  "LEGO Botanicals 10374 : Bouquet de roses roses": 55.99,
  "LEGO Botanicals 11509 : Cactus fleuri": 25.99,
  "LEGO Botanicals 11508 : Les marguerites": 12.99,
  "LEGO Botanicals 11510 : Magnolia": 45.99,
  "LEGO Botanicals 11502 : Bouquet de tournesols": 55.99,
  "LEGO Botanicals 11504 : Les fleurs de lune (Peace Lily)": 55.99,
  "LEGO Botanicals 11501 : Bouquet de tulipes": 55.99,
  "LEGO Botanicals 10348 : Bonsaï d'érable rouge du Japon": 55.99,
  "LEGO Botanicals 11505 : Les champignons des bois": 69.99,
  "LEGO Icons 40460 : Les Roses": 14.99,
  "LEGO Icons 40524 : Les Tournesols": 14.99,
  "LEGO Botanicals 10368 : Le chrysanthème": 27.99,
  "LEGO Icons 10369 : Les fleurs de prunier": 27.99,
  "LEGO Botanicals 10344 : Le bambou de la chance": 27.99,
  "LEGO Botanicals 10343 : L’orchidée miniature": 27.99,
  "LEGO Disney 43249 : Stitch": 59.99,
  "LEGO Disney 43286 : Marie des Aristochats": 34.99,
  "LEGO Disney 43257 : Angel (Stitch)": 59.99,
  "LEGO Disney 43300 : Figurine Winnie l'Ourson": 135.99,
  "LEGO Disney 43296 : Scrump et Stitch": 62.99,
  "LEGO Disney 43260 : L'île amusante de Vaiana": 17.99,
  "LEGO Disney 43272 : Heihei, le coq de Vaiana": 35.99,
  "LEGO Speed Champions 77255 : Flash McQueen": 24.99,
  "LEGO Architecture 21066 : New York, The Big Apple": 132.99,
  "LEGO Minecraft 21582 : Poule chevauchée": 27.99,
  "LEGO Minecraft 21592 : L’attaque du désert du Poulet chevauché": 23.99,
  "LEGO Minecraft 21586 : Le Jardin Pâle": 17.99,
  "LEGO Minecraft 21585 : La Ferme à Poulet": 17.99,
  "LEGO Iconic 40812 : Bonhommes de neige (décorations)": 11.99,
  "LEGO Iconic 40814 : Bébé éléphant dans le ciel": 27.99,
  "LEGO Iconic 40815 : Gâteau d’anniversaire": 14.99,
  "LEGO Iconic 40807 : Chiffres d’anniversaire": 17.99,
  "LEGO Icons 40638 : Décoration en forme de cœur": 12.99,
  "LEGO One Piece 75639 : Le bateau pirate Vogue Merry": 123.99,
  "LEGO One Piece 75642 : L’affrontement avec le capitaine Smoker": 55.99,
  "LEGO One Piece 75644 : Dorry contre Brogy – Les géants de Little Garden": 74.99,
  "LEGO One Piece 75643 : Tony Tony Chopper": 63.99,
  "LEGO One Piece 75641 : Le repaire du docteur Hiluluk": 27.99,
  "LEGO One Piece 75646 : Le navire de la marine de Garp": 162.99,
  "LEGO One Piece 75645 : Bataille au château de Drum": 92.99,
  "LEGO Looney Tunes 40824 : Titi Amoureux (modèle à exposer)": 32.99,
  "LEGO Fortnite 77075 : Le camp de Banane et Mécano": 19.99,
  "LEGO Sonic 77001 : Conflit au feu de camp": 17.99,
  "LEGO 72046 : Game Boy": 55.99,
  "LEGO Super Mario 72032 : Mario Kart Standard": 18.99,
  "LEGO DC 76330 : Logo de Batman": 73.99,
  "LEGO DC 76331 : Batmobile Batman v Superman": 27.99,
  "LEGO Icons 10353 : Williams Racing FW14B et Nigel Mansell": 75.99,
  "LEGO Icons 10359 : Jardin andalou (Fountain Garden)": 95.99,
  "LEGO Art 31218 : Les cerisiers en fleurs": 112.99,
  "LEGO Speed Champions 77264 : Jaguar F-Type Project 7 et Land Rover Defender Classic": 47.99,
  "LEGO Speed Champions 77257 : McLaren W1": 24.99,
  "LEGO Speed Champions 77254 : Ferrari SF90 XX Stradale": 24.99,
  "LEGO Speed Champions 77253 : Bugatti Vision Gran Turismo": 24.99,
  "LEGO Speed Champions 77240 : Bugatti Centodieci": 24.99,
  "LEGO Speed Champions 76934 : Ferrari F40 Supercar": 24.99,
  "LEGO Speed Champions 77238 : Lamborghini Revuelto et Huracán STO": 45.99,
  "LEGO Speed Champions 77239 : Porsche 911 GT3 RS": 23.99,
  "LEGO Speed Champions 77237 : Dodge Challenger SRT Hellcat": 23.99,
  "LEGO Technic 42204 : Fast & Furious Toyota Supra MK4": 53.99,
  "LEGO Technic 42227 : Jeep Wrangler Rubicon": 60.99,
  "LEGO Technic 42224 : Porsche 911 GT3 R Rexy (AO Racing)": 132.99,
  "LEGO Technic 42226 : BMW M4 GT3 EVO": 57.99,
  "LEGO Technic 42222 : Bugatti Chiron Pur Sport": 57.99,
  "LEGO Technic 42225 : Moto jaune": 9.99,
  "LEGO Technic 42219 : Monster Jam Grave Digger": 27.99,
  "LEGO Technic 42220 : Monster Jam Sparkle Smash": 26.99,
  "LEGO Technic 42171 : Mercedes-AMG F1 W14 E Performance (échelle 1:8)": 207.99,
  "LEGO Technic 42197 : Tractopelle": 9.99,
  "LEGO Technic 42203 : Camion benne": 46.99,
  "LEGO Technic 42200 : Monster Jam ThunderROARus": 25.99,
  "LEGO Technic 42236 : Custom Garage Ford Mustang GT": 84.99,
  "LEGO Harry Potter 76459 : Hagrid et Harry, la fuite de Privet Drive": 17.99,
  "LEGO Harry Potter 76460 : La cérémonie du Choixpeau magique": 12.99,
  "LEGO Harry Potter 76474 : Les plantes de la serre de Poudlard": 92.99,
  "LEGO Harry Potter 76471 : Les boutiques de l'allée des Embrumes": 92.99,
  "LEGO Harry Potter 76419 : Le château et le domaine de Poudlard": 163.99,
  "LEGO Harry Potter 76469 : Dobby l'elfe libre": 29.99,
  "LEGO Harry Potter 76424 : La Ford Anglia volante": 12.99,
  "LEGO Marvel 11211 : Loki contre la Team Iron Man": 45.99,
  "LEGO Marvel 76343 : Combat Hulkbuster contre Hulk": 45.99,
  "LEGO Marvel 76338 : Combat de robots Spider-Man contre Docteur Octopus": 27.99,
  "LEGO Ninjago 71866 : Présentoir de figurines, 15e anniversaire (édition limitée)": 35.99,
  "LEGO Star Wars 75441 : Croiseur d'attaque de classe Venator": 75.99,
  "LEGO Creator 31390 : Tableau floral (3 en 1)": 27.99,
  "LEGO Friends 42682 : La cabane dans la nature": 22.99,
  "LEGO City 60497 : La station de lavage automatique": 49.99,
  "LEGO City 60443 : Le stand F1 avec l'équipe et la voiture Ferrari": 29.99,
  "LEGO Technic 42206 : Voiture de course F1 Oracle Red Bull Racing RB20": 210.99,
  "LEGO City 60400 : Les karts et les pilotes de course": 9.99,
  "LEGO City 60414 : La caserne et le camion de pompiers": 72.99,
  "LEGO City 60455 : La course-poursuite en moto de police": 9.99,
  "LEGO City 60451 : L'ambulance de secours": 17.99,
  "LEGO City 60447 : Le camion 4x4 tout-terrain": 17.99,
  "LEGO City 60454 : Le camping-car des aventures": 27.99,
  "LEGO City 60464 : Voitures de course F1 Williams Racing et Haas": 17.99,
  "LEGO City 60481 : Véhicule camion de police (Rides)": 9.99,
  "LEGO City 60482 : Véhicule camion de pompiers (Rides)": 9.99,
  "LEGO City 60483 : Véhicule chargeuse de chantier (Rides)": 9.99,
  "LEGO City 60485 : Le hot rod": 9.99,
  "LEGO City 60484 : Véhicule de course de jeu vidéo (Rides)": 9.99,
  "LEGO City 60487 : Le taxi jaune": 14.99,
  "LEGO City 60490 : La déneigeuse": 22.99,
  "LEGO City 60488 : Le food-truck de frites": 17.99,
  "LEGO City 60479 : Le fourgon pénitentiaire": 17.99,
  "LEGO City 60489 : Le jet contre la voiture de course": 27.99,
  "LEGO City 60500 : Le van LEGO": 27.99,
  "LEGO City 60505 : Avion, camion et aéroglisseur (Mix & Match)": 63.99,
  "LEGO City 60478 : La bétonnière": 35.99,
  "LEGO City 60499 : Le camion de pompiers de l'aéroport": 63.99,
  "LEGO City 60502 : L'aéroport et l'avion": 92.99,
  "LEGO City 60493 : Camion de F1 avec voiture de course de F1 Audi": 40.99,
  "LEGO City 60492 : L'avion de tourisme": 27.99,
  "LEGO City 60496 : La pizzeria et ses véhicules de livraison": 45.99,
  "LEGO Friends 42693 : Le fleuriste": 27.99,
  "LEGO Friends 42610 : Le karaoké (dès 6 ans)": 17.99,
  "LEGO Friends 42649 : La confiserie de Heartlake City": 27.99,
  "LEGO Friends 42692 : Le stand de glaces avec ballons": 9.99,
  "LEGO Friends 42681 : Le bateau d'aventure axolotl": 9.99,
  "LEGO Friends 42695 : La remorque du cheval et du poulain": 27.99,
  "LEGO Friends 42679 : L'hôtel des lapins": 22.99,
  "LEGO Friends 42678 : Le van d'accessoires pour animaux": 17.99,
  "LEGO Creator 40647 : Fleurs de lotus": 12.99,
  "LEGO Creator 31149 : Fleurs dans l'arrosoir (3 en 1)": 27.99,
  "LEGO Creator 31159 : L'araignée surprenante (3 en 1)": 12.99,
  "LEGO Creator 31380 : Console de jeu rétro (3 en 1)": 17.99,
  "LEGO Creator 31382 : Adorable chiot joueur (3 en 1)": 27.99,
  "LEGO Creator 31384 : Colibri coloré (3 en 1)": 27.99,
  "LEGO Creator 31392 : Décoration musicale, piano et chat (3 en 1)": 37.99,
  "LEGO Star Wars 75444 : L'attaque de l'AT-RT": 40.99,
  "LEGO Star Wars 75436 : Le Mandalorien et le speeder bike de Grogu": 9.99,
  "LEGO Star Wars 75443 : La ferme de Grogu": 17.99,
  "LEGO Star Wars 75437 : Le speeder de Cobb Vanth": 27.99,
  "LEGO Ninjago 71780 : Voiture de course Ninja EVO de Kai (véhicule transformable, dès 6 ans)": 9.99,
  "LEGO Ninjago 71828 : Véhicule de course à rétrofriction de Lloyd": 22.99,
  "LEGO Ninjago 71849 : Nya contre la toupie du monstre mutant": 9.99,
  "LEGO Ninjago 71850 : Lloyd contre la toupie du monstre de terre": 9.99,
  "LEGO Ninjago 71853 : Combat de robot dragon de Jay": 17.99,
  "LEGO Ninjago 71864 : Véhicules combinables de Kai et Cole": 25.99,
  "LEGO City 60445 : Le camion transporteur F1 avec les voitures RB20 et AMR24": 95.99,
  "LEGO Technic 42207 : Ferrari SF-24 F1": 205.99,
  "LEGO Technic 42141 : Voiture de course McLaren Formule 1": 195.99,
  "LEGO Technic 42240 : Voiture de course F1 Aston Martin Aramco AMR25": 205.99,
  "LEGO Icons 11375 : La Ferrari F2004 et Michael Schumacher": 90.99,
  "LEGO Icons 10330 : McLaren MP4/4 et Ayrton Senna": 75.99,
  "LEGO Speed Champions 77261 : Ferrari 499P": 27.99,
  "LEGO Technic 42228 : Voiture de course F1 McLaren MCL39": 205.99
};

// Articles ajoutes apres coup (fichier nouveautes.js a la racine du site) : meme liste que la boutique.
try {
  const N = require("../../nouveautes.js");
  (N.produits || []).forEach(p => { if (p && p.nom && p.prix != null) CATALOGUE[p.nom] = Number(p.prix); });
  Object.keys(N.modifs || {}).forEach(nom => {
    const m = N.modifs[nom] || {};
    if (m.vendu === true) delete CATALOGUE[nom];
    else if (m.prix != null && CATALOGUE[nom] !== undefined) CATALOGUE[nom] = Number(m.prix);
  });
} catch (e) { /* pas de nouveautes.js : on garde le catalogue ci-dessus */ }

exports.handler = async (event) => {
  const rep = (code, obj) => ({ statusCode: code, headers: { "Content-Type": "application/json" }, body: JSON.stringify(obj) });
  if (event.httpMethod !== "POST") return rep(405, { erreur: "Méthode non autorisée" });
  const cle = process.env.STRIPE_SECRET_KEY;
  if (!cle) return rep(500, { erreur: "La clé Stripe n'est pas configurée sur Netlify." });

  let items;
  try { items = JSON.parse(event.body).items; } catch (e) { return rep(400, { erreur: "Panier illisible." }); }
  if (!Array.isArray(items) || items.length === 0 || items.length > 40) return rep(400, { erreur: "Panier vide ou trop grand." });

  const d = new URLSearchParams();
  let i = 0;
  let totalArticles = 0;
  for (const it of items) {
    const prix = CATALOGUE[it.nom];
    const qte = Math.floor(Number(it.qte));
    if (prix === undefined) return rep(400, { erreur: "Article inconnu ou plus en vente : " + String(it.nom).slice(0, 80) });
    if (!(qte >= 1 && qte <= 10)) return rep(400, { erreur: "Quantité invalide." });
    d.append("line_items[" + i + "][price_data][currency]", "eur");
    d.append("line_items[" + i + "][price_data][unit_amount]", String(Math.round(prix * 100)));
    d.append("line_items[" + i + "][price_data][product_data][name]", it.nom);
    d.append("line_items[" + i + "][quantity]", String(qte));
    totalArticles += prix * qte;
    i++;
  }

  const origine = (event.headers.origin || event.headers.Origin || ("https://" + (event.headers.host || ""))).replace(/\/$/, "");
  d.append("mode", "payment");
  d.append("success_url", origine + "/boutique.html?paiement=ok&commande={CHECKOUT_SESSION_ID}");
  d.append("cancel_url", origine + "/boutique.html");
  d.append("billing_address_collection", "required");
  d.append("phone_number_collection[enabled]", "true");
  PAYS.forEach((p, k) => d.append("shipping_address_collection[allowed_countries][" + k + "]", p));
  const gratuite = Math.round(totalArticles * 100) >= SEUIL_GRATUIT * 100;
  [gratuite ? ["Livraison offerte (4 à 8 jours ouvrés)", 0] : ["Livraison standard suivie (4 à 8 jours ouvrés)", LIVRAISON_NORMALE]].forEach(([nom, montant], k) => {
    d.append("shipping_options[" + k + "][shipping_rate_data][type]", "fixed_amount");
    d.append("shipping_options[" + k + "][shipping_rate_data][delivery_estimate][minimum][unit]", "business_day");
    d.append("shipping_options[" + k + "][shipping_rate_data][delivery_estimate][minimum][value]", String(DELAI_MIN));
    d.append("shipping_options[" + k + "][shipping_rate_data][delivery_estimate][maximum][unit]", "business_day");
    d.append("shipping_options[" + k + "][shipping_rate_data][delivery_estimate][maximum][value]", String(DELAI_MAX));
    d.append("shipping_options[" + k + "][shipping_rate_data][display_name]", nom);
    d.append("shipping_options[" + k + "][shipping_rate_data][fixed_amount][amount]", String(Math.round(montant * 100)));
    d.append("shipping_options[" + k + "][shipping_rate_data][fixed_amount][currency]", "eur");
  });

  try {
    const r = await fetch("https://api.stripe.com/v1/checkout/sessions", {
      method: "POST",
      headers: { "Authorization": "Bearer " + cle, "Content-Type": "application/x-www-form-urlencoded" },
      body: d.toString()
    });
    const j = await r.json();
    if (!r.ok) return rep(502, { erreur: (j.error && j.error.message) || "Stripe a refusé la commande." });
    return rep(200, { url: j.url });
  } catch (e) {
    return rep(502, { erreur: "Impossible de joindre Stripe." });
  }
};
