# photos_v7.py = photos_v6.py (inchange) + amelioration de la page boutique :
#  - barre des rayons sur une seule ligne qui defile, collee en haut de l'ecran
#  - section "Nos coups de coeur" en tete de page
# Securite : si un morceau du code de la boutique n'est pas trouve tel quel, RIEN n'est modifie.
import subprocess, sys, os
PAGE = os.path.join("boutique_partie1_code_et_photos", "boutique.html")
MARQUE = "COUPS_DE_COEUR"

CSS_AVANT = """.themes{display:flex;flex-wrap:wrap;gap:.6rem;margin-bottom:2.2rem}
.themes a{border:1px solid var(--or-doux);color:var(--or);text-decoration:none;padding:.35rem .9rem;font-size:1.05rem}
.themes a:hover{background:var(--or);color:var(--noir)}
.rayon{margin-bottom:3rem;scroll-margin-top:1rem}"""
CSS_APRES = """.themes{display:flex;flex-wrap:nowrap;gap:.6rem;margin:0 0 2rem;padding:.65rem 0;overflow-x:auto;-webkit-overflow-scrolling:touch;scrollbar-width:none;position:sticky;top:0;z-index:40;background:rgba(10,10,10,.95);border-bottom:1px solid var(--or-doux);-webkit-mask-image:linear-gradient(90deg,#000 94%,transparent);mask-image:linear-gradient(90deg,#000 94%,transparent)}
.themes::-webkit-scrollbar{display:none}
.themes a{flex:none;white-space:nowrap;border:1px solid var(--or-doux);border-radius:999px;color:var(--or);text-decoration:none;padding:.35rem 1rem;font-size:1.05rem}
.themes a:hover{background:var(--or);color:var(--noir)}
.themes a.coeur{background:var(--or);color:var(--noir);font-weight:600}
.themes a.coeur:hover{background:transparent;color:var(--or)}
.rayon{margin-bottom:3rem;scroll-margin-top:4.5rem}"""

JS1_AVANT = "THEMES.forEach(t => {\n  const liste = PRODUITS.filter(p => p.theme === t.id);"
JS1_APRES = '''/* ---- Coups de coeur (en tete de page) : references a modifier ici ---- */
const COUPS_DE_COEUR = ["43014", "43022", "75646", "76419", "11375", "42224", "76344", "21066", "11384", "60502", "42688", "75645", "76474", "43023", "10359", "42207"];
(function(){
  const liste = COUPS_DE_COEUR.map(r => PRODUITS.find(p => p.nom.indexOf(r) !== -1 && !p.vendu)).filter(Boolean);
  if (!liste.length) return;
  const rayon = el("section", "rayon"); rayon.id = "coups-de-coeur";
  rayon.appendChild(el("h2", "", "Nos coups de cœur (" + liste.length + ")"));
  const g = el("div", "grille");
  liste.forEach(p => g.appendChild(carteProduit(p)));
  rayon.appendChild(g);
  rayons.appendChild(rayon);
  const lien = el("a", "coeur", "★ Coups de cœur"); lien.href = "#coups-de-coeur";
  navThemes.appendChild(lien);
})();

THEMES.forEach(t => {
  const liste = PRODUITS.filter(p => p.theme === t.id);'''

JS2_AVANT = "    rayonsEls.forEach((rayon, i) => {\n      const cartes = Array.from(rayon.querySelectorAll(\".produit\"));"
JS2_APRES = '''    rayonsEls.forEach((rayon, i) => {
      if (rayon.id === "coups-de-coeur") {
        rayon.classList.toggle("masque", mots.length > 0);
        if (liens[i]) liens[i].classList.toggle("masque", mots.length > 0);
        return;
      }
      const cartes = Array.from(rayon.querySelectorAll(".produit"));'''

JS3_AVANT = "/* ---- Tri par prix (à l'intérieur de chaque rayon) ---- */"
JS3_APRES = '''/* ---- Barre des rayons : la molette de la souris la fait defiler de cote ---- */
navThemes.addEventListener("wheel", e => {
  if (Math.abs(e.deltaY) > Math.abs(e.deltaX) && navThemes.scrollWidth > navThemes.clientWidth) { navThemes.scrollLeft += e.deltaY; e.preventDefault(); }
}, { passive: false });

/* ---- Tri par prix (à l'intérieur de chaque rayon) ---- */'''

def ameliorer_boutique():
    try:
        s = open(PAGE, encoding="utf-8").read()
        if MARQUE in s:
            print("boutique : deja a jour"); return
        for avant in (CSS_AVANT, JS1_AVANT, JS2_AVANT, JS3_AVANT):
            if s.count(avant) != 1:
                print("boutique : code different de celui attendu, rien modifie"); return
        for avant, apres in ((CSS_AVANT, CSS_APRES), (JS1_AVANT, JS1_APRES), (JS2_AVANT, JS2_APRES), (JS3_AVANT, JS3_APRES)):
            s = s.replace(avant, apres, 1)
        open(PAGE, "w", encoding="utf-8").write(s)
        print("boutique : rayons et coups de coeur ajoutes")
    except Exception as e:
        print("boutique : erreur ignoree", e)

if __name__ == "__main__":
    try:
        subprocess.run([sys.executable, "photos_v6.py"], check=False)
    except Exception as e:
        print("v6 erreur ignoree", e)
    ameliorer_boutique()
