// NOUVEAUTES : articles ajoutes apres la mise en ligne de la boutique.
// Ce fichier sert a la fois a la boutique (navigateur) et a la fonction de paiement (Netlify).
// - themes  : nouveaux rayons
// - produits: nouveaux articles (paiement direct par carte, pas de lien Stripe a creer)
// - modifs  : changements sur un article existant, par son nom exact, ex. {"LEGO ... : Nom": { "prix": 99.99 }} ou { "vendu": true }
const NOUVEAUTES = {
  themes: [
    { "id": "ideas", "titre": "Ideas (collection adulte)" },
    { "id": "jurassic", "titre": "Jurassic World" }
  ],
  produits: [
    {"theme": "ideas", "nom": "LEGO Ideas 21368 : Peanuts, la niche de Snoopy", "prix": 75.99, "image": "photos/lego21368.jpg"},
    {"theme": "fleurs", "nom": "LEGO Botanicals 10329 : Mini plantes", "prix": 49.99, "image": "photos/lego10329.jpg"},
    {"theme": "creator", "nom": "LEGO Creator 31385 : Les magnifiques dauphins (3 en 1)", "prix": 47.99, "image": "photos/lego31385.jpg"},
    {"theme": "friends", "nom": "LEGO Friends 42696 : La clinique vétérinaire", "prix": 29.99, "image": "photos/lego42696.jpg"},
    {"theme": "creator", "nom": "LEGO Creator 31379 : Les dinosaures féroces (3 en 1)", "prix": 24.99, "image": "photos/lego31379.jpg"},
    {"theme": "friends", "nom": "LEGO Friends 42688 : L'écurie et l'école d'équitation", "prix": 77.99, "image": "photos/lego42688.jpg"},
    {"theme": "friends", "nom": "LEGO Friends 42652 : La cabane dans l'arbre de l'amitié", "prix": 67.99, "image": "photos/lego42652.jpg"},
    {"theme": "icons", "nom": "LEGO Icons 11384 : Chiot Golden Retriever", "prix": 129.99, "image": "photos/lego11384.jpg"},
    {"theme": "jurassic", "nom": "LEGO Jurassic World 77985 : Fossiles de dinosaure, Tricératops", "prix": 93.99, "image": "photos/lego77985.jpg"}
  ],
  modifs: {}
};
if (typeof module !== "undefined") module.exports = NOUVEAUTES;
