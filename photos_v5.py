# Mise en ligne NOVARYS (v5) : photos + correction de l'affichage + liens directs pour les pubs (Netlify).
# Nouveau : une page par article (/lego/REF/) avec photo, prix, description, bouton Acheter ; clic sur un article = sa page.
# Aussi : boutique.html?q=75446 ouvre la boutique avec l'article deja trouve (utile pour Google Ads).
# 1) Corrige l'affichage de la boutique : les photos hautes ne sont plus coupees en haut et en bas.
# 2) Photos d'Avenue de la Brique (photos-adlb3.txt) : elles remplacent les anciennes si elles sont bonnes.
# 3) Photos de secours (Brickset / BrickLink) pour les autres nouveaux articles de photos-liste.txt.
# Ne bloque jamais la mise en ligne. Ecrit photos-resultat.txt et photos-controle.html (page de controle).
import os, re, base64, struct, urllib.request, urllib.parse, time
from concurrent.futures import ThreadPoolExecutor

UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15",
      "Accept-Language": "fr-FR,fr;q=0.9"}
SECOURS = ["https://images.brickset.com/sets/images/{ref}-1.jpg", "https://img.bricklink.com/ItemImage/SN/0/{ref}-1.png"]
PLACEHOLDER = base64.b64decode("/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAoHBwgHBgoICAgLCgoLDhgQDg0NDh0VFhEYIx8lJCIfIiEmKzcvJik0KSEiMEExNDk7Pj4+JS5ESUM8SDc9Pjv/2wBDAQoLCw4NDhwQEBw7KCIoOzs7Ozs7Ozs7Ozs7Ozs7Ozs7Ozs7Ozs7Ozs7Ozs7Ozs7Ozs7Ozs7Ozs7Ozs7Ozs7Ozv/wAARCAGQAZADASIAAhEBAxEB/8QAHwAAAQUBAQEBAQEAAAAAAAAAAAECAwQFBgcICQoL/8QAtRAAAgEDAwIEAwUFBAQAAAF9AQIDAAQRBRIhMUEGE1FhByJxFDKBkaEII0KxwRVS0fAkM2JyggkKFhcYGRolJicoKSo0NTY3ODk6Q0RFRkdISUpTVFVWV1hZWmNkZWZnaGlqc3R1dnd4eXqDhIWGh4iJipKTlJWWl5iZmqKjpKWmp6ipqrKztLW2t7i5usLDxMXGx8jJytLT1NXW19jZ2uHi4+Tl5ufo6erx8vP09fb3+Pn6/8QAHwEAAwEBAQEBAQEBAQAAAAAAAAECAwQFBgcICQoL/8QAtREAAgECBAQDBAcFBAQAAQJ3AAECAxEEBSExBhJBUQdhcRMiMoEIFEKRobHBCSMzUvAVYnLRChYkNOEl8RcYGRomJygpKjU2Nzg5OkNERUZHSElKU1RVVldYWVpjZGVmZ2hpanN0dXZ3eHl6goOEhYaHiImKkpOUlZaXmJmaoqOkpaanqKmqsrO0tba3uLm6wsPExcbHyMnK0tPU1dbX2Nna4uPk5ebn6Onq8vP09fb3+Pn6/9oADAMBAAIRAxEAPwD1aiiipGFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABVLUp3hNqElkjEk21zEm9sbGPAwe4HartNeJJHjZ1yYm3Ic9Dgj+RNIDJTUb2Bp2mi8yOG3ErbiEYLuk5xj7xVQccDjtUl7qs0NrPLFCoA81InL9XQMTkY6fK3ft2zV+W1gm87zEz58flScnleeP/AB4/nUb6dayNIzxZ8wMGBY4+YYOBnAJ9RQBHDqDySxq8AVJJGiVg+fnXOeMDj5W59unNVW1WeC0mlmi3KJLhY3VwCShcgYxgcKRnnpWhHY28UolRG3Dpl2IBPU4J6n161GdLsyJAYiRLv3AuxHzZ3YGeM5PSgBkWpGa88lbd/LLtH5mG6rnOeMYyCOtVn1e4bTWnFskTyWb3EWZN3QDrx/tD6+1aK2duk/nqhD5J+8cAnqQOgPvTfsFqYkiMWUSEwKMnhDjI/wDHRQBRu9WnispZVgRTiVY28zPzoGJ4x0+VseuO2a1V3FQWADY5AOQD9arHTLQ7g0RYOpUhnYjkYPBPUjqetWVUIoUZwBgZOT+ZoAWiiimAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFAH/2Q==")
DEBUT = time.time()
LIMITE = 300  # secondes : au-dela on arrete de telecharger (les anciennes photos restent)
FIX_ID = "fix-visuel-novarys"
FIX_CSS = '<style id="fix-visuel-novarys">.visuel{position:relative}.visuel img{position:absolute;top:0;left:0;width:100%;height:100%;object-fit:contain}</style>'

def lire(nom):
    try:
        return [l.strip() for l in open(nom, encoding="utf-8") if l.strip()]
    except Exception:
        return []

def get(url, referer=None, timeout=15):
    h = dict(UA)
    if referer:
        h["Referer"] = referer
    return urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=timeout).read()

def corriger_affichage():
    """Ajoute une regle CSS dans les pages boutique : toute la photo est visible (plus de produit coupe)."""
    faits = []
    for chemin in ("boutique.html", "boutique_partie1_code_et_photos/boutique.html"):
        try:
            if not os.path.exists(chemin):
                continue
            s = open(chemin, encoding="utf-8").read()
            if FIX_ID in s or "</head>" not in s:
                continue
            open(chemin, "w", encoding="utf-8").write(s.replace("</head>", FIX_CSS + "\n</head>", 1))
            faits.append(chemin)
        except Exception as e:
            print("affichage: erreur ignoree", chemin, e)
    print("affichage corrige :", faits)


LIEN_ID = "lien-pub-novarys"
LIEN_JS = ('<script id="lien-pub-novarys">(function(){try{var q=new URLSearchParams(location.search).get("q");if(!q)return;'
           'var c=document.getElementById("recherche");if(!c)return;setTimeout(function(){c.value=q;'
           'c.dispatchEvent(new Event("input",{bubbles:true}));var p=document.querySelector(".produit:not(.masque)");'
           'var b=p||document.getElementById("boiteRecherche");if(b)b.scrollIntoView({block:"center"});},250);}catch(e){}})();</script>')

def lien_recherche():
    """boutique.html?q=REF : remplit la recherche toute seule (pour que chaque pub arrive sur le bon article)."""
    faits = []
    for chemin in ("boutique.html", "boutique_partie1_code_et_photos/boutique.html"):
        try:
            if not os.path.exists(chemin):
                continue
            s = open(chemin, encoding="utf-8").read()
            if LIEN_ID in s or "</body>" not in s:
                continue
            i = s.rfind("</body>")
            open(chemin, "w", encoding="utf-8").write(s[:i] + LIEN_JS + "\n" + s[i:])
            faits.append(chemin)
        except Exception as e:
            print("lien pub: erreur ignoree", chemin, e)
    print("lien pub ajoute :", faits)

# ====================== FICHES ARTICLES ======================
import json, html as _h

THEMES_BASE_RE = re.compile(r'\{\s*id:\s*"([^"]+)"\s*,\s*titre:\s*"((?:[^"\\]|\\.)*)"\s*\}')
PROD_BASE_RE = re.compile(r'^\s*\{\s*theme:\s*"([^"]+)"\s*,\s*nom:\s*"((?:[^"\\]|\\.)*)"\s*,\s*prix:\s*([0-9.]+|null)', re.M)

def charger_catalogue():
    """Lit les articles dans boutique.html + nouveautes.js (memes regles que la boutique et que le paiement)."""
    dossier = "boutique_partie1_code_et_photos"
    s = open(os.path.join(dossier, "boutique.html"), encoding="utf-8").read()
    n = open(os.path.join(dossier, "nouveautes.js"), encoding="utf-8").read()
    themes = {}
    for i, t in THEMES_BASE_RE.findall(s):
        themes[i] = json.loads('"' + t + '"')
    for m in re.finditer(r'\{\s*"id"\s*:\s*"([^"]+)"\s*,\s*"titre"\s*:\s*"((?:[^"\\]|\\.)*)"\s*\}', n):
        themes[m.group(1)] = json.loads('"' + m.group(2) + '"')
    prods = []
    for th, nom, prix in PROD_BASE_RE.findall(s):
        prods.append({"theme": th, "nom": json.loads('"' + nom + '"'), "prix": None if prix == "null" else float(prix), "vendu": False})
    for l in n.splitlines():
        l = l.strip().rstrip(",")
        if l.startswith('{"theme"'):
            d = json.loads(l)
            prods.append({"theme": d["theme"], "nom": d["nom"], "prix": d.get("prix"), "vendu": bool(d.get("vendu", False))})
    i = n.find("modifs:")
    if i >= 0:
        for m in re.finditer(r'"((?:[^"\\]|\\.)*)"\s*:\s*(\{[^{}]*\})', n[i:]):
            nom = json.loads('"' + m.group(1) + '"')
            try:
                mod = json.loads(m.group(2))
            except Exception:
                continue
            for p in prods:
                if p["nom"] == nom:
                    p.update(mod)
    return themes, prods

def eur(x):
    return ("%.2f" % x).replace(".", ",") + " €"

CSS_FICHE = """
:root{--noir:#0a0a0a;--noir2:#141414;--or:#d9b266;--or-doux:#a98a4c;--texte:#efe6d2;--gris:#8d8574;--serif:"Cormorant Garamond","Palatino Linotype",Palatino,Georgia,serif}
*{box-sizing:border-box;margin:0;padding:0}html{background:var(--noir)}
body{font-family:var(--serif);background:var(--noir);color:var(--texte);font-size:1.15rem;line-height:1.6;min-height:100vh}
a{color:var(--or)}:focus-visible{outline:2px solid var(--or);outline-offset:3px}
.cadre{max-width:1000px;margin:1.2rem auto;padding:0 1.2rem}.bordure{border:1px solid var(--or-doux);padding:clamp(1rem,3.5vw,2.6rem)}
.haut{display:flex;justify-content:space-between;align-items:center;gap:1rem;flex-wrap:wrap;padding-bottom:1.2rem;border-bottom:1px solid var(--or-doux);margin-bottom:1.4rem}
.marque{color:var(--or);letter-spacing:.45em;font-size:1.4rem;text-decoration:none}
.haut nav{display:flex;gap:1.2rem;flex-wrap:wrap;font-size:1.05rem}.haut nav a{text-decoration:none}
.fil{color:var(--gris);font-size:1rem;margin-bottom:1.2rem}.fil a{color:var(--gris)}
.fiche{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:clamp(1.2rem,4vw,2.6rem);align-items:start}
@media(max-width:720px){.fiche{grid-template-columns:1fr}}
.photo{aspect-ratio:1/1;background:#fff;position:relative;border:1px solid #2a2418}
.photo img{position:absolute;top:0;left:0;width:100%;height:100%;object-fit:contain}
h1{font-weight:500;font-size:clamp(1.6rem,4.5vw,2.2rem);line-height:1.2;color:var(--texte)}
.etat{color:var(--gris);margin-top:.4rem}
.prix{color:var(--or);font-size:2rem;margin:.8rem 0 .2rem}
.livr{color:var(--gris);font-size:1rem;margin-bottom:1rem}
.desc{margin:1rem 0 1.2rem}
.bouton{display:block;width:100%;text-align:center;text-decoration:none;margin-top:.7rem;padding:.8rem 1rem;background:var(--or);color:var(--noir);font-family:inherit;font-size:1.15rem;font-weight:600;border:1px solid var(--or);cursor:pointer}
.bouton:hover{background:transparent;color:var(--or)}.bouton.second{background:transparent;color:var(--or)}.bouton.second:hover{background:var(--or);color:var(--noir)}
.bouton[disabled]{opacity:.6;cursor:default}
.vendu{color:var(--gris);border:1px solid var(--gris);padding:.8rem 1rem;text-align:center}
.points{list-style:none;margin-top:1.2rem;color:var(--gris);font-size:1rem}.points li{padding:.15rem 0}.points li::before{content:"\\2726  ";color:var(--or-doux)}
.panier-lien{display:none;margin-top:.7rem;text-align:center}
h2{font-weight:500;font-size:1.4rem;color:var(--or);margin:2.4rem 0 1rem;padding-bottom:.4rem;border-bottom:1px solid var(--or-doux)}
.autres{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:1rem}
.autre{background:var(--noir2);border:1px solid #2a2418;text-decoration:none;color:var(--texte);display:block}
.autre .p{aspect-ratio:1/1;background:#fff;position:relative}.autre .p img{position:absolute;top:0;left:0;width:100%;height:100%;object-fit:contain}
.autre span{display:block;padding:.5rem .6rem .1rem;font-size:.95rem;line-height:1.25}.autre b{display:block;padding:0 .6rem .6rem;color:var(--or);font-weight:500}
footer{margin-top:2.6rem;padding-top:1.2rem;border-top:1px solid var(--or-doux);color:var(--gris);font-size:1rem}
footer nav{display:flex;gap:1.2rem;flex-wrap:wrap;margin-top:.5rem}
"""

JS_FICHE = """
(function(){
var CLE="novaris_panier";
function lire(){try{return JSON.parse(localStorage.getItem(CLE))||[];}catch(e){return window.__panier||[];}}
function ecrire(l){window.__panier=l;try{localStorage.setItem(CLE,JSON.stringify(l));}catch(e){}}
function maj(){var n=0;lire().forEach(function(a){n+=a.qte;});var e=document.getElementById("nPanier");if(e)e.textContent=n;}
maj();
var P=window.__PRODUIT;
var ach=document.getElementById("acheter");
if(ach)ach.onclick=function(){
  var b=ach;b.disabled=true;b.textContent="Redirection vers le paiement\\u2026";
  fetch("/.netlify/functions/checkout",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({items:[{nom:P.nom,qte:1}]})})
  .then(function(r){return r.json().then(function(j){if(!r.ok||!j.url)throw new Error(j.erreur||"Erreur");location.href=j.url;});})
  .catch(function(e){alert("Le paiement n'a pas pu d\\u00e9marrer : "+e.message+"\\nTu peux nous \\u00e9crire par e-mail.");b.disabled=false;b.textContent="Acheter maintenant";});
};
var aj=document.getElementById("ajouter");
if(aj)aj.onclick=function(){
  var x=lire(),a=x.filter(function(z){return z.nom===P.nom;})[0];
  if(a)a.qte++;else x.push({nom:P.nom,prix:P.prix,qte:1});
  ecrire(x);maj();aj.textContent="\\u2713 Ajout\\u00e9 au panier";
  document.getElementById("voirPanier").style.display="block";
};
})();
"""

def page_fiche(p, ref, desc, themes, voisins):
    nom = p["nom"]
    titre_court = re.sub(r"^LEGO[^:]*?\d{4,6}\s*:\s*", "", nom)
    prix = p["prix"]
    vendu = bool(p.get("vendu")) or prix is None
    url = "https://novarys-boutique.fr/lego/%s/" % ref
    img = "https://novarys-boutique.fr/photos/lego%s.jpg" % ref
    theme = themes.get(p["theme"], "")
    meta = ("%s Neuf et scellé, livraison suivie en 4 à 8 jours ouvrés. Boutique indépendante NOVARYS." % desc)[:300]
    e = _h.escape
    if vendu:
        achat = '<div class="vendu">Cet article n’est plus disponible</div>'
        prix_html = ""
        livr = ""
    else:
        achat = ('<button class="bouton" id="acheter" type="button">Acheter maintenant</button>'
                 '<button class="bouton second" id="ajouter" type="button">Ajouter au panier</button>'
                 '<p class="panier-lien" id="voirPanier"><a href="/boutique.html">Voir mon panier et payer →</a></p>')
        prix_html = '<div class="prix">%s</div>' % eur(prix)
        livr = ('<div class="livr">Livraison offerte</div>' if prix >= 60 else
                '<div class="livr">+ livraison suivie 3,90 € (offerte dès 60 € d’achat)</div>')
    ld = {"@context": "https://schema.org", "@type": "Product", "name": nom, "image": img, "description": desc,
          "sku": ref, "brand": {"@type": "Brand", "name": "LEGO"}}
    if not vendu:
        ld["offers"] = {"@type": "Offer", "url": url, "priceCurrency": "EUR", "price": "%.2f" % prix,
                        "availability": "https://schema.org/InStock", "itemCondition": "https://schema.org/NewCondition",
                        "seller": {"@type": "Organization", "name": "NOVARYS"}}
    autres = "".join('<a class="autre" href="/lego/%s/"><div class="p"><img loading="lazy" src="/photos/lego%s.jpg" alt="%s"></div><span>%s</span>%s</a>'
                     % (r2, r2, e(q["nom"]), e(re.sub(r"^LEGO[^:]*?\d{4,6}\s*:\s*", "", q["nom"])), ("<b>%s</b>" % eur(q["prix"])) if q.get("prix") is not None and not q.get("vendu") else "")
                     for r2, q in voisins)
    prod_js = json.dumps({"nom": nom, "prix": prix}, ensure_ascii=False).replace("</", "<\\/")
    return ("""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(t)s — NOVARYS</title>
<meta name="description" content="%(m)s">
<link rel="canonical" href="%(u)s">
<link rel="icon" type="image/svg+xml" href="/favicon.svg"><link rel="icon" type="image/png" sizes="64x64" href="/favicon.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#0a0a0a">
<meta property="og:type" content="product"><meta property="og:locale" content="fr_FR"><meta property="og:site_name" content="NOVARYS">
<meta property="og:title" content="%(n)s"><meta property="og:description" content="%(m)s"><meta property="og:url" content="%(u)s"><meta property="og:image" content="%(i)s">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">%(ld)s</script>
<style>%(css)s</style></head>
<body><div class="cadre"><div class="bordure">
<div class="haut"><a class="marque" href="/boutique.html">NOVARYS</a><nav><a href="/boutique.html">Boutique</a><a href="/boutique.html">\U0001F6D2 Panier (<span id="nPanier">0</span>)</a></nav></div>
<div class="fil"><a href="/boutique.html">Boutique</a> › <a href="/boutique.html#%(th)s">%(tt)s</a></div>
<main class="fiche">
<div class="photo"><img src="/photos/lego%(r)s.jpg" alt="%(n)s"></div>
<div>
<h1>%(n)s</h1>
<div class="etat">Référence %(r)s · Neuf, scellé</div>
%(ph)s%(lv)s
<p class="desc">%(d)s</p>
%(a)s
<ul class="points"><li>Paiement sécurisé par carte (Stripe)</li><li>Livraison suivie en 4 à 8 jours ouvrés</li><li>Boutique indépendante, un doute ? <a href="mailto:novarys.ecvr@gmail.com?subject=Question%%20%(r)s">Écris-nous</a></li></ul>
</div></main>
<h2>Dans le même rayon</h2><div class="autres">%(au)s</div>
<footer><div>NOVARYS, Lubin Echeverria — Boutique indépendante, non affiliée au groupe LEGO. LEGO® est une marque du groupe LEGO.</div>
<nav><a href="/index.html">Accueil</a><a href="/mentions-legales.html">Mentions légales</a><a href="/cgv.html">CGV</a><a href="/livraison-retours.html">Livraison et retours</a></nav></footer>
</div></div>
<script>window.__PRODUIT=%(pj)s;</script><script>%(js)s</script>
</body></html>
""" % {"t": e(nom), "m": e(meta, quote=True), "u": url, "n": e(nom, quote=True), "i": img, "ld": json.dumps(ld, ensure_ascii=False).replace("</", "<\\/"),
       "css": CSS_FICHE, "th": e(p["theme"]), "tt": e(theme), "r": ref, "ph": prix_html, "lv": livr, "d": e(desc), "a": achat,
       "au": autres, "pj": prod_js, "js": JS_FICHE})

def generer_fiches():
    """Cree /lego/REF/index.html pour chaque article + les ajoute au sitemap."""
    try:
        themes, prods = charger_catalogue()
        desc = json.loads(DESCRIPTIONS_JSON)
        par_theme = {}
        for p in prods:
            m = re.search(r"\b(\d{4,6})\b", p["nom"])
            if not m:
                continue
            p["ref"] = m.group(1)
            par_theme.setdefault(p["theme"], []).append(p)
        faits, urls = 0, []
        for p in prods:
            ref = p.get("ref")
            if not ref:
                continue
            groupe = par_theme[p["theme"]]
            i = groupe.index(p)
            voisins = []
            for k in range(1, len(groupe)):
                q = groupe[(i + k) % len(groupe)]
                if not q.get("vendu"):
                    voisins.append((q["ref"], q))
                if len(voisins) == 4:
                    break
            d = desc.get(ref) or "Set LEGO neuf et scellé, à construire."
            os.makedirs("lego/" + ref, exist_ok=True)
            open("lego/%s/index.html" % ref, "w", encoding="utf-8").write(page_fiche(p, ref, d, themes, voisins))
            urls.append("https://novarys-boutique.fr/lego/%s/" % ref)
            faits += 1
        try:
            s = open("sitemap.xml", encoding="utf-8").read()
            s = re.sub(r"\s*<url><loc>https://novarys-boutique\.fr/lego/[^<]*</loc></url>", "", s)
            s = s.replace("</urlset>", "".join("  <url><loc>%s</loc></url>\n" % u for u in urls) + "</urlset>", 1)
            open("sitemap.xml", "w", encoding="utf-8").write(s)
        except Exception as e:
            print("sitemap: erreur ignoree", e)
        print("fiches creees :", faits)
    except Exception as e:
        print("fiches: erreur ignoree", e)

FICHES_ID = "fiches-novarys"
FICHES_CSS = ('<style id="fiches-css-novarys">.infos h3 a{color:inherit;text-decoration:none}.infos h3 a:hover{color:var(--or)}'
              '.lien-fiche-img{position:absolute;top:0;left:0;right:0;bottom:0;z-index:1}'
              '.voir-fiche{color:var(--gris);font-size:.95rem;text-decoration:underline}.voir-fiche:hover{color:var(--or)}</style>')
FICHES_JS = ('<script id="fiches-novarys">(function(){try{document.querySelectorAll(".produit").forEach(function(c){'
             'var h=c.querySelector("h3");if(!h)return;var m=h.textContent.match(/\\b(\\d{4,6})\\b/);if(!m)return;'
             'var u="/lego/"+m[1]+"/",t=h.textContent;var a=document.createElement("a");a.href=u;a.textContent=t;h.textContent="";h.appendChild(a);'
             'var v=c.querySelector(".visuel");if(v){var o=document.createElement("a");o.href=u;o.className="lien-fiche-img";'
             'o.setAttribute("aria-label","Voir la fiche : "+t);v.appendChild(o);}'
             'var px=c.querySelector(".prix");if(px){var w=document.createElement("a");w.href=u;w.className="voir-fiche";w.textContent="Voir la fiche";'
             'px.parentNode.insertBefore(w,px.nextSibling);}'
             '});}catch(e){}})();</script>')

def liens_fiches():
    """Dans la boutique : cliquer sur la photo ou le titre d'un article ouvre sa fiche."""
    faits = []
    for chemin in ("boutique.html", "boutique_partie1_code_et_photos/boutique.html"):
        try:
            if not os.path.exists(chemin):
                continue
            s = open(chemin, encoding="utf-8").read()
            if FICHES_ID in s or "</body>" not in s or "</head>" not in s:
                continue
            s = s.replace("</head>", FICHES_CSS + "\n</head>", 1)
            i = s.rfind("</body>")
            s = s[:i] + FICHES_JS + "\n" + s[i:]
            open(chemin, "w", encoding="utf-8").write(s)
            faits.append(chemin)
        except Exception as e:
            print("liens fiches: erreur ignoree", chemin, e)
    print("liens fiches ajoutes :", faits)


def dimensions(data):
    # largeur, hauteur pour JPEG / PNG ; None si inconnu
    try:
        if data[:8] == b"\x89PNG\r\n\x1a\n":
            return struct.unpack(">II", data[16:24])
        if data[:3] == b"\xff\xd8\xff":
            i = 2
            while i < len(data) - 9:
                if data[i] != 0xFF:
                    i += 1
                    continue
                m = data[i + 1]
                if m in (0xC0, 0xC1, 0xC2):
                    h, w = struct.unpack(">HH", data[i + 5:i + 9])
                    return w, h
                i += 2 + struct.unpack(">H", data[i + 2:i + 4])[0]
    except Exception:
        pass
    return None

def image_valide(data, mini=350, minoctets=6000):
    if len(data) < minoctets:
        return False
    if not (data[:3] == b"\xff\xd8\xff" or data[:4] == b"\x89PNG" or data[:4] == b"RIFF"):
        return False
    d = dimensions(data)
    if d and (d[0] < mini or d[1] < mini):
        return False
    return True

def liens_depuis_og(ref, og):
    m = re.match(r"^(.*/img/produits/[^/]+)/([^/]+)\.(jpg|png)$", og)
    liens = []
    if m:
        liens.append("%s/thumbs/%s_1000x0.%s" % (m.group(1), m.group(2), m.group(3)))
    liens.append(og)
    return liens

def adlb(ref, page, fichier):
    """Photo principale Avenue de la Brique. Renvoie (octets, info) ou (None, raison)."""
    base = "https://www.avenuedelabrique.com/img/produits/%s/" % ref
    # 1) lien direct (nom de fichier connu)
    if fichier:
        n, ext = os.path.splitext(fichier)
        for u in (base + "thumbs/" + n + "_1000x0" + ext, base + fichier):
            try:
                data = get(u, referer="https://www.avenuedelabrique.com/")
                if image_valide(data):
                    return data, "ADLB"
            except Exception:
                continue
    # 2) en secours : on relit la page produit
    if not page:
        return None, "pas de page ADLB"
    html = get(page, referer="https://www.avenuedelabrique.com/").decode("utf-8", "ignore")
    cand = []
    for pat in (r'property=["\']og:image["\'][^>]*content=["\']([^"\']+)', r'content=["\']([^"\']+)["\'][^>]*property=["\']og:image["\']'):
        m = re.search(pat, html)
        if m:
            cand.append(m.group(1))
            break
    if not cand:
        cand = re.findall(r'(?:https?:)?//[^"\'\s]*/img/produits/%s/[^"\'\s]+\.(?:jpg|png)' % ref, html)[:1]
    if not cand:
        return None, "pas d'image sur la page"
    og = urllib.parse.urljoin(page, cand[0].replace("&amp;", "&"))
    if "/img/produits/%s/" % ref not in og:
        return None, "image d'un autre produit"
    for u in liens_depuis_og(ref, og):
        try:
            data = get(u, referer=page)
            if image_valide(data):
                return data, "ADLB"
        except Exception:
            continue
    return None, "image trop petite ou introuvable"

def secours(ref):
    for src in SECOURS:
        try:
            data = get(src.format(ref=ref))
            if image_valide(data, 0, 4000):
                return data, "secours"
        except Exception:
            continue
    return None, ""

def traiter(item):
    ref, page, fichier, dansliste = item
    dest = "photos/lego%s.jpg" % ref
    existait = os.path.exists(dest)
    if time.time() - DEBUT > LIMITE:
        return ref, ("ANCIENNE GARDEE" if existait else "RIEN"), "temps depasse"
    if page or fichier:
        try:
            data, info = adlb(ref, page, fichier)
        except Exception as e:
            data, info = None, "erreur " + type(e).__name__
        if data:
            open(dest, "wb").write(data)
            return ref, "ADLB", ""
        raison = info
    else:
        raison = "pas de lien ADLB"
    if existait:
        return ref, "ANCIENNE GARDEE", raison
    if dansliste:
        data, info = secours(ref)
        if data:
            open(dest, "wb").write(data)
            return ref, "SECOURS", raison
        open(dest, "wb").write(PLACEHOLDER)
        return ref, "MANQUE", raison
    return ref, "RIEN", raison

def main():
    corriger_affichage()
    lien_recherche()
    liens_fiches()
    generer_fiches()
    os.makedirs("photos", exist_ok=True)
    liste = [l for l in lire("photos-liste.txt") if l.isdigit()]
    adl = {}
    for l in lire("photos-adlb3.txt"):
        p = [x.strip() for x in l.split("|")]
        if p and p[0].isdigit():
            adl[p[0]] = (p[1] if len(p) > 1 else "", p[2] if len(p) > 2 else "")
    items = []
    for r, (u, fch) in adl.items():
        items.append((r, u, fch, r in liste))
    for r in liste:
        if r in adl:
            continue
        if os.path.exists("photos/lego%s.jpg" % r):
            continue  # deja la, on n'y touche pas
        items.append((r, None, None, True))
    with ThreadPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(traiter, items))
    ordre = {"ADLB": 0, "SECOURS": 1, "ANCIENNE GARDEE": 2, "MANQUE": 3, "RIEN": 4}
    res.sort(key=lambda x: (ordre.get(x[1], 9), x[0]))
    with open("photos-resultat.txt", "w", encoding="utf-8") as f:
        for r, s, raison in res:
            f.write("%s : %s%s\n" % (r, s, (" (" + raison + ")") if raison else ""))
    # page de controle : meme cadre que la boutique (carre blanc)
    cartes = []
    for r, s, raison in res:
        if r in adl:
            cartes.append('<div class="c"><div class="v"><img src="photos/lego%s.jpg" alt="%s"></div><b>%s</b><span class="%s">%s</span></div>' % (r, r, r, "ok" if s == "ADLB" else "ko", s))
    html = ('<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="robots" content="noindex"><meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>Controle des photos</title><style>body{font-family:Arial,sans-serif;background:#111;color:#eee;margin:0;padding:12px}'
            '.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px}.c{background:#1c1c1c;padding:6px;border-radius:6px;text-align:center;font-size:13px}'
            '.v{position:relative;aspect-ratio:1/1;background:#fff;overflow:hidden}.v img{position:absolute;top:0;left:0;width:100%;height:100%;object-fit:contain}'
            '.ok{color:#7ddc7d;display:block}.ko{color:#ff8a8a;display:block}</style></head><body><h3>Controle des photos (__N__)</h3><div class="g">'
            + "".join(cartes) + "</div></body></html>").replace("__N__", str(len(cartes)))
    open("photos-controle.html", "w", encoding="utf-8").write(html)
    n = {}
    for r, s, raison in res:
        n[s] = n.get(s, 0) + 1
    print("photos :", n, "en", int(time.time() - DEBUT), "s")

DESCRIPTIONS_JSON = r'''{"43022":"Le casque de Lewis Hamilton aux couleurs de la Scuderia Ferrari HP, à construire puis à exposer comme un trophée.","43014":"Le casque de Charles Leclerc aux couleurs de la Scuderia Ferrari HP, un beau modèle à construire et à exposer.","43023":"Le casque de Lando Norris aux couleurs de McLaren, à assembler brique par brique avant de l'exposer.","43017":"Le casque d'Oscar Piastri aux couleurs de McLaren, à construire et à mettre en valeur sur une étagère.","43024":"Le casque mythique d'Ayrton Senna, un hommage à construire et à exposer pour les fans de F1.","77251":"La monoplace McLaren MCL38 de la saison F1 2024 au format Speed Champions, facile à construire et à collectionner.","77243":"La monoplace Oracle Red Bull Racing RB20 au format Speed Champions, avec son pilote, à construire et à exposer.","77259":"La voiture de course Audi Revolut F1 Team R26 au format Speed Champions, à ajouter à la collection.","77258":"Une voiture de course F1 Academy au format Speed Champions, à construire et à faire rouler.","77246":"La monoplace Visa Cash App RB (équipe Red Bull) au format Speed Champions, à construire et à collectionner.","77242":"La Ferrari SF-24 au format Speed Champions, avec son pilote, à construire et à exposer.","77244":"La Mercedes-AMG PETRONAS F1 Team W15 E Performance au format Speed Champions, à assembler et à collectionner.","77248":"La BWT Alpine F1 Team A524 au format Speed Champions, à construire et à exposer.","10353":"La Williams Racing FW14B et Nigel Mansell, un modèle de collection pour les passionnés d'histoire de la F1.","10359":"Un patio andalou avec sa fontaine, à construire et à exposer chez soi.","11375":"La Ferrari F2004 et Michael Schumacher, un modèle de collection à construire pour les fans de F1.","10330":"La McLaren MP4/4 et Ayrton Senna, une légende de la F1 à construire et à exposer.","11384":"Un adorable chiot Golden Retriever à construire, à exposer dans le salon ou la chambre.","10358":"Soundwave, le robot de Transformers, à construire et à exposer.","10360":"Le Shuttle Carrier Aircraft, l'avion qui transportait la navette spatiale, à construire et à exposer.","10367":"Le Balrog du Seigneur des Anneaux dans un book nook, à glisser entre deux livres pour décorer une étagère.","11370":"La maison Creel de Stranger Things, un modèle à construire pour les fans de la série.","11372":"Un jardin aux couleurs de l'automne, un modèle de collection à construire et à exposer.","11373":"Le casque de Sauron du Seigneur des Anneaux, à construire et à exposer.","11376":"La Ford Model T, une voiture ancienne en briques à construire et à exposer.","11378":"L'avion de ligne Douglas DC-3 de la PAN AM, un modèle de collection à construire.","11379":"Une librairie en miniature à glisser entre deux livres, pour décorer une étagère.","11380":"Un vélo de route de course à construire, avec son support, à exposer comme un objet de déco.","11381":"La Jaguar E-Type, une voiture de sport classique à construire et à exposer.","11382":"Le télescope spatial Hubble à construire et à exposer, pour les amateurs d'espace.","11383":"Le manoir du maire, un grand modèle de collection à construire pour les adultes.","11386":"Bikini Bottom, le monde de Bob l'éponge à construire et à exposer.","11389":"Le vaisseau du film Projet Dernière Chance, un modèle à construire et à exposer.","72306":"La console PlayStation d'origine en briques, avec sa manette, pour les nostalgiques du jeu vidéo.","72423":"Shrek, l'Âne et le Chat Potté réunis dans un grand modèle à construire et à exposer.","77264":"La Jaguar F-Type Project 7 et le Land Rover Defender Classic au format Speed Champions, à construire et à collectionner.","77257":"La McLaren W1 au format Speed Champions, une supercar à construire et à exposer.","77254":"La Ferrari SF90 XX Stradale au format Speed Champions, à assembler et à collectionner.","77253":"La Bugatti Vision Gran Turismo au format Speed Champions, un concept car à construire.","77240":"La Bugatti Centodieci au format Speed Champions, une hypercar à construire et à exposer.","76934":"La Ferrari F40, supercar mythique au format Speed Champions, à construire et à collectionner.","77238":"La Lamborghini Revuelto et la Huracán STO au format Speed Champions, deux supercars à construire.","77239":"La Porsche 911 GT3 RS au format Speed Champions, à construire et à exposer.","77237":"La Dodge Challenger SRT Hellcat au format Speed Champions, une muscle car à construire.","77263":"La BMW M3 (E30) au format Speed Champions, un classique à construire et à collectionner.","77262":"La Ford Mustang Hoonicorn V1 de 1965 de Ken Block au format Speed Champions, à construire.","77260":"La Toyota Supra MK4 de Fast and Furious au format Speed Champions, à construire et à collectionner.","77256":"La machine à remonter le temps de Retour vers le futur au format Speed Champions, à construire.","42204":"La Toyota Supra MK4 de Fast & Furious en Technic, à construire pour les fans de la saga.","42227":"Un Jeep Wrangler Rubicon en Technic, à construire avec ses détails de véhicule tout-terrain.","42224":"La Porsche 911 GT3 R Rexy (AO Racing) en Technic, à construire et à exposer.","42226":"La BMW M4 GT3 EVO en Technic, une voiture de course à construire.","42222":"La Bugatti Chiron Pur Sport en Technic, une hypercar à construire pas à pas.","42225":"Une moto jaune en Technic, à construire avec ses éléments mécaniques.","42219":"Le monster truck Grave Digger de Monster Jam en Technic, à construire et à faire rouler.","42220":"Le monster truck Sparkle Smash de Monster Jam en Technic, à construire et à faire rouler.","42171":"La Mercedes-AMG F1 W14 E Performance à l'échelle 1:8 en Technic, un grand modèle de collection.","42197":"Un tractopelle en Technic, à construire avec ses bras articulés.","42203":"Un camion benne en Technic, à construire avec sa benne qui se lève.","42200":"Le monster truck ThunderROARus de Monster Jam en Technic, à construire et à faire rouler.","42236":"Le garage Custom avec sa Ford Mustang GT en Technic, à construire et à personnaliser.","42206":"La monoplace Oracle Red Bull Racing RB20 en Technic, à construire pour les fans de F1.","42207":"La Ferrari SF-24 F1 en Technic, un grand modèle à construire pour les fans de Formule 1.","42141":"La voiture de course McLaren de Formule 1 en Technic, à construire et à exposer.","42240":"La voiture de course F1 Aston Martin Aramco AMR25 en Technic, à construire pas à pas.","42228":"La voiture de course F1 McLaren MCL39 en Technic, un grand modèle à construire.","42210":"La Nissan Skyline GT-R (R34) de 2 Fast 2 Furious en Technic, à construire.","42212":"La Ferrari FXX K en Technic, une supercar à construire et à exposer.","42213":"Le SUV Ford Bronco en Technic, à construire avec ses détails tout-terrain.","42214":"La supercar Lamborghini Revuelto en Technic, à construire et à exposer.","42221":"La fusée SLS de la NASA (programme Artemis) en Technic, à construire et à exposer.","42223":"La voiture de course Ford GT40 MKII de 1966 en Technic, un modèle de collection à construire.","42229":"La Mitsubishi Eclipse de Fast and Furious en Technic, à construire pour les fans de la saga.","42231":"La Dodge Charger R/T de Fast and Furious en Technic, un grand modèle à construire.","42234":"La Dodge Viper GTS-R en Technic, une voiture de course à construire et à exposer.","42235":"La Ferrari 488 PISTA en Technic, à construire et à exposer.","42238":"La moto Ducati Desmo450 MX Factory en Technic, à construire avec ses détails de moto de cross.","42241":"L'hypercar Bugatti Chiron Pur Sport verte en Technic, à construire et à exposer.","42182":"Le véhicule d'exploration lunaire NASA Apollo (LRV) en Technic, à construire pour les passionnés d'espace.","77255":"Flash McQueen, la star du film Cars, au format Speed Champions, à construire et à collectionner.","10313":"Un bouquet de fleurs sauvages à construire, qui ne fane jamais.","10374":"Un bouquet de roses roses à construire, une déco romantique qui dure.","11509":"Un cactus fleuri à construire, une plante qui n'a besoin d'aucun arrosage.","11508":"Un joli bouquet de marguerites à construire et à poser dans la maison.","11510":"Un magnolia en fleurs à construire, une déco délicate pour le salon.","11502":"Un bouquet de tournesols à construire, pour apporter de la lumière à la maison.","11504":"Une plante fleurie (fleur de lune) à construire, qui n'a pas besoin d'entretien.","11501":"Un bouquet de tulipes à construire, un cadeau original qui ne fane pas.","10348":"Un bonsaï d'érable rouge du Japon à construire, un modèle apaisant pour les adultes.","11505":"Des champignons des bois à construire, une déco originale pour la maison.","40460":"Des roses à construire, un petit cadeau fleuri qui ne fane jamais.","40524":"Des tournesols à construire, un petit cadeau lumineux et durable.","10368":"Un chrysanthème à construire, une fleur de collection pour décorer la maison.","10369":"Des fleurs de prunier à construire, une déco délicate inspirée du Japon.","10344":"Un bambou de la chance à construire, une plante qui ne demande aucun entretien.","10343":"Une orchidée miniature à construire, à poser sur une étagère ou un bureau.","10329":"De mini plantes à construire pour composer une petite collection verte.","10311":"Une orchidée à construire, un grand classique de la collection fleurs, sans arrosage.","10342":"Un joli bouquet de fleurs roses à construire, qui ne fane jamais.","10328":"Un bouquet de roses rouges à construire, un cadeau romantique qui dure.","40725":"Des fleurs de cerisier à construire, une branche printanière à garder toute l'année.","11506":"De petites plantes dansantes à construire, un set amusant et coloré pour la déco.","10349":"De petites plantes souriantes à construire, un set coloré et rigolo pour la maison.","11518":"Des plantes adorables à construire, pour apporter de la bonne humeur à la maison.","10347":"Un petit bouquet ensoleillé à construire, une déco joyeuse pour la maison.","11511":"Des nénuphars à construire, une déco zen inspirée des étangs.","10281":"Un bonsaï à construire, une déco zen et apaisante pour les adultes.","11519":"Une orchidée sauvage à construire, une plante élégante qui ne demande aucun entretien.","10340":"Une couronne de fleurs à construire, une déco à accrocher ou à poser.","11507":"Le bouquet de fleurs d'Olivia Rodrigo à construire, un set fleuri pour les fans.","43249":"Stitch à construire, la petite créature de Disney à exposer ou à offrir.","43286":"Marie des Aristochats à construire, un personnage Disney tout en élégance.","43257":"Angel, la compagne de Stitch, à construire pour les fans de Lilo et Stitch.","43300":"Une figurine de Winnie l'Ourson à construire, un doudou Disney à exposer.","43296":"Scrump et Stitch à construire, un duo amusant pour les fans de Lilo et Stitch.","43260":"L'île amusante de Vaiana à construire et à animer avec ses personnages.","43272":"Heihei, le coq distrait de Vaiana, à construire et à exposer.","43280":"Des jeux de plage avec Lilo et Stitch à construire et à faire jouer.","43282":"La maison de village et la pirogue de Vaiana à construire et à animer.","43311":"Le mini-palais de Jasmine à construire, un petit décor Disney Princess.","43310":"Le mini-château d'Aurore à construire, un petit décor Disney Princess.","43271":"Lucky et Penny, deux chiots des 101 Dalmatiens, à construire.","43283":"Le château de Cendrillon et ses amis animaux, à construire et à animer.","43313":"Le palais sous-marin magique d'Ariel à construire et à animer.","43293":"Les Kakamora de Vaiana à construire, des petits personnages pleins d'humour.","43289":"Le château enchanté de la Belle et la Bête à construire et à animer.","43287":"Le pique-nique d'Olaf et Bruni (La Reine des neiges) à construire et à animer.","43295":"La boîte à bijoux de Jasmine à construire, pratique pour ranger ses petits trésors.","43288":"Le pot de fleurs de Sally (L'Étrange Noël de monsieur Jack) à construire et à exposer.","43304":"Le ranch de Blaze de Toy Story 5 à construire et à animer.","43290":"Kevin et Dug du film Là-haut à construire, à exposer comme un objet de collection.","43332":"Judy et Nick de Zootopie à construire, un duo à exposer.","43292":"Pua, le petit cochon de Vaiana, à construire et à exposer.","43279":"WALL-E et ÉVA à construire, un duo de robots Pixar à exposer.","43299":"Le bateau du mariage royal d'Ariel à construire et à animer.","43297":"Le château de Raiponce à construire et à animer avec ses personnages.","43269":"Un chiot des 101 Dalmatiens à construire, un modèle de collection Disney.","43301":"Des serre-livres Zigzag de Toy Story à construire, pour la déco et la bibliothèque.","43294":"La tour de Raiponce à construire et à animer.","43307":"Alien et la fusée Pizza Planet de Toy Story à construire et à exposer.","43276":"La boîte à bijoux de Blanche-Neige à construire, pratique pour ranger ses petits trésors.","43239":"Le cadre photo et la boîte à bijoux de Mirabel à construire (Encanto).","43240":"Maléfique en dragon à construire, avec son décor du château.","43231":"La chaumière d'Asha à construire et à animer (Wish).","43224":"Le château du roi Magnifico à construire et à animer (Wish).","43221":"100 ans d'icônes Disney : un tableau à construire pour fêter le centenaire de Disney.","76459":"Hagrid et Harry en fuite de Privet Drive, un set Harry Potter à construire.","76460":"La cérémonie du Choixpeau magique à construire, avec ses personnages.","76474":"Les plantes de la serre de Poudlard à construire, pour les fans de Harry Potter.","76471":"Les boutiques de l'allée des Embrumes à construire et à animer.","76419":"Le château et le domaine de Poudlard à construire, un grand set Harry Potter.","76469":"Dobby l'elfe libre à construire, un personnage Harry Potter à exposer.","76424":"La Ford Anglia volante de Harry Potter à construire, avec ses personnages.","76444":"Les boutiques magiques du Chemin de Traverse à construire et à animer.","76446":"L'aventure en Magicobus à construire, avec son bus à trois étages.","76454":"La tour principale du château de Poudlard à construire, un grand set de collection.","76461":"Le lutin de Cornouailles à construire et à exposer, un set Harry Potter amusant.","76462":"Le blason des maisons de Poudlard à construire et à exposer.","76463":"L'infirmerie du château de Poudlard à construire et à animer.","76464":"Le chaudron et le cours de potions caché à construire, pour les fans de Harry Potter.","76466":"L'école des sorciers en édition collector, un set Harry Potter à construire et à exposer.","76473":"L'aile Est du château de Poudlard à construire, un grand set de collection.","21582":"Une poule chevauchée de Minecraft à construire et à faire jouer.","21592":"L'attaque du désert du poulet chevauché, un set Minecraft à construire et à jouer.","21586":"Le Jardin Pâle de Minecraft à construire et à explorer.","21585":"La ferme à poulet de Minecraft à construire et à faire jouer.","21597":"La station de Ghast de Minecraft à construire et à explorer.","21596":"L'Évocateur attaque le village : un set Minecraft à construire et à jouer.","21595":"Le Dragon de l'Ender à construire, un grand modèle Minecraft à exposer.","21594":"Le Squelette de Minecraft à construire, un grand personnage à exposer.","21593":"L'aventure de la première nuit de Minecraft à construire et à jouer.","21590":"La bataille du Wither de Minecraft à construire et à jouer.","21589":"Des mini biomes Minecraft à construire pour composer un petit monde.","21588":"Le Renard de Minecraft à construire, un grand animal à exposer.","21587":"Le donjon de zombies de Minecraft à construire et à explorer.","21276":"Le Creeper de Minecraft à construire, un grand personnage à exposer.","21260":"Le jardin des cerisiers en fleurs de Minecraft à construire et à explorer.","40812":"Des bonhommes de neige à construire, une décoration de saison.","40814":"Un bébé éléphant dans le ciel à construire, un petit modèle original pour la déco.","40815":"Un gâteau d'anniversaire à construire, un petit cadeau original.","40807":"Des chiffres d'anniversaire à construire pour fêter un âge en briques.","40638":"Une décoration en forme de cœur à construire, un petit cadeau à offrir.","75639":"Le bateau pirate Vogue Merry de One Piece à construire et à animer.","75642":"L'affrontement avec le capitaine Smoker, un set One Piece à construire et à jouer.","75644":"Dorry contre Brogy, les géants de Little Garden, un set One Piece à construire.","75643":"Tony Tony Chopper de One Piece à construire et à exposer.","75641":"Le repaire du docteur Hiluluk, un set One Piece à construire et à animer.","75646":"Le navire de la marine de Garp, un set One Piece à construire.","75645":"La bataille au château de Drum, un set One Piece à construire et à jouer.","40824":"Titi amoureux de Looney Tunes à construire, un modèle à exposer.","40920":"Bugs Bunny de Looney Tunes à construire et à exposer.","77075":"Le camp de Banane et Mécano de Fortnite à construire et à jouer.","77082":"La Bamboche de Fortnite à construire et à jouer.","77081":"Kit, un personnage de Fortnite à construire et à exposer.","77080":"Le ravitaillement de Fortnite à construire et à jouer.","77073":"Le bus de combat de Fortnite à construire et à jouer.","77071":"Le lama de ravitaillement de Fortnite à construire et à exposer.","77001":"Le conflit au feu de camp de Sonic à construire et à jouer.","77119":"Le Tornado-1 de Tails (Sonic) à construire et à jouer.","76992":"L'île de sauvetage des animaux d'Amy (Sonic) à construire et à jouer.","72046":"La console Game Boy en briques, un modèle nostalgique à construire et à exposer.","72032":"Le kart de Mario Kart à construire, un set Nintendo à jouer et à exposer.","77059":"Une promenade avec Méli et Mélo (Animal Crossing) à construire et à jouer.","72037":"Mario et son kart standard de Mario Kart, à construire et à exposer.","72050":"Luigi et le Proto 8 de Mario Kart, à construire et à exposer.","72051":"Le jeu d'arcade Donkey Kong à construire, un modèle de collection pour les rétrogamers.","77050":"La boutique Nook et la maison de Rosie (Animal Crossing) à construire et à jouer.","71437":"Le train Bowser Express de Super Mario, un set à construire et à jouer.","71436":"Le manoir hanté du Roi Boo de Super Mario, un set à construire et à jouer.","71425":"Un ensemble d'extension Super Mario : la course de chariot de mine de Diddy Kong.","71417":"Un ensemble d'extension Super Mario : l'aventure dans la neige de Morsinet.","76330":"Le logo de Batman en briques, à construire et à exposer.","76331":"La Batmobile de Batman v Superman à construire, un modèle pour les fans de DC.","76332":"La Batmobile de The Batman à construire, un modèle pour les fans de DC.","42239":"La Batmobile Tumbler en Technic, à construire pour les fans de Batman.","76273":"Batman à construire et sa moto Bat-Pod, un grand set DC à exposer.","31218":"Des cerisiers en fleurs en tableau de briques, à construire et à accrocher.","31214":"Le tableau LOVE en briques, à construire et à accrocher au mur.","31215":"Les Tournesols de Van Gogh en tableau de briques, à construire et à accrocher.","31220":"Le bassin aux nymphéas de Claude Monet en tableau de briques, à construire et à accrocher.","31212":"La Voie lactée en tableau de briques, à construire et à accrocher au mur.","11211":"Loki contre la Team Iron Man, un set Marvel à construire et à jouer.","76343":"Le combat Hulkbuster contre Hulk, un set Marvel à construire et à exposer.","76338":"Le combat de robots entre Spider-Man et Docteur Octopus, un set Marvel à construire.","76344":"Iron Man Mark 3 en édition Collector, un modèle Marvel à construire et à exposer.","76345":"Le buste du Docteur Doom à construire, un modèle Marvel à exposer.","76350":"L'affrontement légendaire entre Spider-Man et Hulk, un set Marvel à construire.","76349":"La poursuite en prison mobile de Spider-Man, un set Marvel à construire et à jouer.","76348":"Le combat légendaire Avengers : Doomsday, un set Marvel à construire et à exposer.","76347":"Le Quinjet d'Avengers : Doomsday, un vaisseau Marvel à construire.","76346":"Spider-Man en figurine de héros à construire et à exposer.","76342":"Spider-Man contre Mystério devant le Daily Bugle, un set Marvel à construire.","76341":"Groot en tenue de Ravageur à construire, un personnage Marvel à exposer.","76339":"Les Quatre Fantastiques et H.E.R.B.I.E., un set Marvel à construire et à jouer.","76334":"Le combat légendaire entre Spider-Man et Sandman, un set Marvel à construire.","76284":"La figurine du Bouffon Vert à construire et à exposer.","76266":"Le combat final d'Endgame, un set Marvel à construire et à jouer.","76257":"La figurine de Wolverine à construire et à exposer.","76254":"Le vaisseau de Bébé Rocket à construire, un set Marvel à jouer.","76232":"La Hoopty des Gardiens de la Galaxie à construire et à jouer.","71866":"Un présentoir de figurines pour fêter les 15 ans de Ninjago, en édition limitée.","71780":"La voiture de course Ninja EVO de Kai, un véhicule transformable Ninjago à construire (dès 6 ans).","71828":"Le véhicule de course à rétrofriction de Lloyd, un set Ninjago à construire et à faire rouler.","71849":"Nya contre la toupie du monstre mutant, un set Ninjago à construire et à jouer.","71850":"Lloyd contre la toupie du monstre de terre, un set Ninjago à construire et à jouer.","71853":"Le combat de robot dragon de Jay, un set Ninjago à construire et à jouer.","71864":"Les véhicules combinables de Kai et Cole, un set Ninjago à construire et à jouer.","71858":"La forge des quatre armes pour les 15 ans de Ninjago, un set à construire.","71859":"Le dragon de vie, un grand set Ninjago à construire et à jouer.","71860":"Le robot Titan de Lloyd pour les 15 ans de Ninjago, un set à construire.","71867":"Le chargeur Ninja X-1 pour les 15 ans de Ninjago, un set à construire.","71868":"Le robot dragon transformable de Braséra, un set Ninjago à construire.","71869":"Le Bounty terrestre, un grand véhicule Ninjago à construire et à jouer.","71870":"Les robots Titan jumeaux, un grand set Ninjago à construire et à jouer.","71871":"Un combat sur la lame du dragon, un set Ninjago à construire et à jouer.","71872":"Le combat de l'Ultra Dragon, un grand set Ninjago à construire et à jouer.","71855":"Le combat du Dragon Riyu, un set Ninjago à construire et à jouer.","75441":"Le croiseur d'attaque de classe Venator, un vaisseau Star Wars à construire.","75444":"L'attaque de l'AT-RT, un set Star Wars à construire et à jouer.","75436":"Le Mandalorien et le speeder bike de Grogu, un set Star Wars à construire.","75443":"La ferme de Grogu, un set Star Wars à construire et à jouer.","75437":"Le speeder de Cobb Vanth, un véhicule Star Wars à construire.","40806":"Un AT-AT façon pain d'épices à construire, une décoration Star Wars de saison.","75402":"Le chasseur ARC-170, un vaisseau Star Wars à construire.","75403":"Grogu et son landau, un set Star Wars à construire et à exposer.","75407":"Le logo de Star Wars en briques, à construire et à exposer.","75408":"Le casque de Jango Fett, à construire et à exposer pour les fans de Star Wars.","75416":"Le droïde astromécano Chopper (C1-10P), un modèle Star Wars à construire.","75417":"Le marcheur AT-ST de la collection UCS, un grand modèle Star Wars à construire.","75420":"Le Landspeeder de Luke, un set SMART Play Star Wars à construire et à jouer.","75421":"Le TIE Fighter de Dark Vador, un set SMART Play Star Wars à construire et à jouer.","75422":"La hutte de Yoda et l'entraînement Jedi, un set SMART Play Star Wars à construire.","75423":"Le X-Wing Red Five de Luke, un set SMART Play Star Wars à construire et à jouer.","75424":"L'attaque de l'AT-ST sur Endor, un set SMART Play Star Wars à construire.","75425":"La Cantina de Mos Eisley, un set SMART Play Star Wars à construire et à jouer.","75426":"Le Faucon Millenium en version SMART Play, à construire et à jouer.","75427":"Un duel dans la salle du trône et un chasseur A-Wing, un set SMART Play Star Wars.","75431":"Un pack de combat du 327ème Corps d'armée, un set Star Wars à construire.","75432":"Le V-19 Torrent Starfighter, un vaisseau Star Wars à construire.","75433":"Le vaisseau de Jango Fett, un set Star Wars à construire et à exposer.","75434":"K-2SO, le droïde de sécurité de Star Wars, à construire et à exposer.","75438":"Le buste de Yoda, un modèle Star Wars à construire et à exposer.","75439":"Le buste de Dark Vador, un modèle Star Wars à construire et à exposer.","75440":"Un AT-AT de Star Wars à construire, un grand classique de la saga.","75445":"Le vaisseau des Anzellans, un set Star Wars à construire.","75446":"Grogu, l'apprenti du Mandalorien, à construire et à exposer.","75447":"Le Razor Crest du Mandalorien, un grand vaisseau Star Wars à construire.","75451":"L'attaque du droïde sentinelle dans le palais Hutt, un set Star Wars à construire.","75452":"Le droïde astromécano BB-8, à construire et à exposer.","75453":"Le Sandcrawler d'Offworld et le Mudhorn, un set Star Wars à construire.","75454":"Un AT-AT des vestiges de l'Empire avec INT-4, un set Star Wars à construire.","75455":"Boba Fett à construire, un modèle Star Wars à exposer.","75458":"Le casque de pilote d'AT-RT des vestiges de l'Empire, à construire et à exposer.","75461":"Une minifigurine de Dark Vador grand format à construire et à exposer.","75640":"Le restaurant flottant Baratie de One Piece, un set à construire.","75398":"C-3PO, le droïde de protocole de Star Wars, à construire et à exposer.","75394":"Le Destroyer stellaire de classe Impérial, un vaisseau Star Wars à construire.","75384":"Le Crimson Firehawk, un vaisseau Star Wars à construire.","75379":"R2-D2, le droïde de Star Wars, à construire et à exposer.","75375":"Le Millennium Falcon, le vaisseau culte de Star Wars, à construire.","75358":"Le temple Jedi de Tenoo, un set Star Wars à construire et à animer.","31390":"Un tableau floral 3 en 1 à construire, avec trois modèles possibles.","40647":"Des fleurs de lotus à construire, une petite déco originale.","31149":"Des fleurs dans un arrosoir, un set 3 en 1 à construire.","31159":"Une araignée surprenante, un set 3 en 1 à construire avec trois modèles possibles.","31380":"Une console de jeu rétro, un set 3 en 1 à construire.","31382":"Un adorable chiot joueur, un set 3 en 1 à construire.","31384":"Un colibri coloré, un set 3 en 1 à construire.","31392":"Une décoration musicale avec piano et chat, un set 3 en 1 à construire.","31385":"Les magnifiques dauphins, un set 3 en 1 à construire.","31379":"Les dinosaures féroces, un set 3 en 1 à construire.","31383":"Un flacon de parfum au décor floral, un set 3 en 1 à construire.","31386":"Le lion majestueux, un set 3 en 1 à construire.","31163":"Le chat joueur, un set 3 en 1 à construire.","31161":"Le dragon médiéval, un set 3 en 1 à construire.","31166":"Le beau cheval, un set 3 en 1 à construire.","31387":"Le bateau pirate mythique, un set 3 en 1 à construire.","31381":"Le redoutable requin et le coffre au trésor, un set 3 en 1 à construire.","31165":"La famille de pandas, un set 3 en 1 à construire.","31168":"Le château médiéval des chevaliers, un set 3 en 1 à construire.","31167":"Le manoir hanté, un set 3 en 1 à construire.","31389":"La grande roue légendaire, un set 3 en 1 à construire.","31391":"Un sac fashion avec rangement à construire, un set créatif original.","31170":"Un flamant rose à construire, un set de la gamme Animaux sauvages.","42682":"La cabane dans la nature, un set LEGO Friends à construire et à jouer.","42693":"Le fleuriste, un set LEGO Friends à construire et à jouer.","42610":"Le karaoké, un set LEGO Friends à construire et à jouer (dès 6 ans).","42649":"La confiserie de Heartlake City, un set LEGO Friends à construire et à jouer.","42692":"Le stand de glaces avec ballons, un set LEGO Friends à construire et à jouer.","42681":"Le bateau d'aventure axolotl, un set LEGO Friends à construire et à jouer.","42695":"La remorque du cheval et du poulain, un set LEGO Friends à construire et à jouer.","42679":"L'hôtel des lapins, un set LEGO Friends à construire et à jouer.","42678":"Le van d'accessoires pour animaux, un set LEGO Friends à construire et à jouer.","42696":"La clinique vétérinaire, un set LEGO Friends à construire et à jouer.","42688":"L'écurie et l'école d'équitation, un set LEGO Friends à construire et à jouer.","42652":"La cabane dans l'arbre de l'amitié, un set LEGO Friends à construire et à jouer.","42705":"La cabane chaleureuse dans la forêt, un set LEGO Friends à construire et à jouer.","42704":"Le grand hôtel de Heartlake City, un set LEGO Friends à construire et à jouer.","42702":"La fleur tournoyante et les tasses à thé féériques, un set LEGO Friends à construire.","42700":"La grande roue ornée de bonbons et cupcakes, un set LEGO Friends à construire et à jouer.","42697":"La maison de poupée dans la valise créative, un set LEGO Friends à construire et à jouer.","42687":"La maison de famille de Liann, un set LEGO Friends à construire et à jouer.","42676":"Une fabuleuse journée au parc aquatique, un set LEGO Friends à construire et à jouer.","41724":"La maison de Paisley, un set LEGO Friends à construire et à jouer.","60497":"La station de lavage automatique, un set LEGO City à construire et à jouer.","60443":"Le stand F1 avec l'équipe et la voiture Ferrari, un set LEGO City à construire.","60400":"Les karts et les pilotes de course, un set LEGO City à construire et à jouer.","60414":"La caserne et le camion de pompiers, un set LEGO City à construire et à jouer.","60455":"La course-poursuite en moto de police, un set LEGO City à construire et à jouer.","60451":"L'ambulance de secours, un set LEGO City à construire et à jouer.","60447":"Le camion 4x4 tout-terrain, un set LEGO City à construire et à jouer.","60454":"Le camping-car des aventures, un set LEGO City à construire et à jouer.","60464":"Des voitures de course F1 Williams Racing et Haas, un set LEGO City à construire.","60481":"Un camion de police de la gamme Rides, un véhicule LEGO City à construire.","60482":"Un camion de pompiers de la gamme Rides, un véhicule LEGO City à construire.","60483":"Une chargeuse de chantier de la gamme Rides, un véhicule LEGO City à construire.","60485":"Un hot rod, un set LEGO City à construire et à jouer.","60484":"Un véhicule de course de jeu vidéo de la gamme Rides, à construire.","60487":"Le taxi jaune, un set LEGO City à construire et à jouer.","60490":"La déneigeuse, un set LEGO City à construire et à jouer.","60488":"Le food-truck de frites, un set LEGO City à construire et à jouer.","60479":"Le fourgon pénitentiaire, un set LEGO City à construire et à jouer.","60489":"Le jet contre la voiture de course, un set LEGO City à construire et à jouer.","60500":"Le van LEGO, un set LEGO City à construire et à jouer.","60505":"Avion, camion et aéroglisseur, un set LEGO City Mix & Match à construire.","60478":"La bétonnière, un set LEGO City à construire et à jouer.","60499":"Le camion de pompiers de l'aéroport, un set LEGO City à construire et à jouer.","60502":"L'aéroport et l'avion, un set LEGO City à construire et à jouer.","60493":"Un camion de F1 avec une voiture de course de F1 Audi, un set LEGO City à construire.","60492":"L'avion de tourisme, un set LEGO City à construire et à jouer.","60496":"La pizzeria et ses véhicules de livraison, un set LEGO City à construire et à jouer.","60445":"Le camion transporteur F1 avec les voitures RB20 et AMR24, un set LEGO City à construire.","60498":"Le tracteur, un set LEGO City à construire et à jouer.","60480":"Le tractopelle jaune, un set LEGO City à construire et à jouer.","60456":"La course-poursuite en bateau de police, un set LEGO City à construire et à jouer.","60541":"Le camion de défilé, un set LEGO City à construire et à jouer.","60503":"L'hélicoptère des garde-côtes, un set LEGO City à construire et à jouer.","60534":"Le camion de police et sa voiture banalisée, un set LEGO City à construire et à jouer.","60506":"Le tramway de bord de mer, un set LEGO City à construire et à jouer.","60511":"Le train à vapeur rétro, un set LEGO City à construire et à jouer.","60367":"L'avion de ligne, un set LEGO City à construire et à jouer.","60535":"Le commissariat de police modulaire, un set LEGO City à construire et à jouer.","60504":"Le bateau de sauvetage et l'hélicoptère des garde-côtes, un set LEGO City à construire.","60494":"Le camion-benne et la chargeuse frontale, un set LEGO City à construire et à jouer.","60528":"Le camion F1 et les voitures de course F1 RB22, VCARB et Haas, un set LEGO City à construire.","60508":"Le braquage du train de police, un set LEGO City à construire et à jouer.","60361":"Le défi des cascadeurs ultime, un set LEGO City à construire et à jouer.","77261":"La Ferrari 499P au format Speed Champions, à construire et à collectionner.","21066":"New York, The Big Apple : la skyline à construire et à exposer (LEGO Architecture).","21034":"Londres : la skyline à construire et à exposer (LEGO Architecture).","21064":"Paris, ville de l'amour : la skyline à construire et à exposer (LEGO Architecture).","21062":"La fontaine de Trevi à construire et à exposer (LEGO Architecture).","21061":"Notre-Dame de Paris à construire et à exposer (LEGO Architecture).","21063":"Le château de Neuschwanstein à construire et à exposer (LEGO Architecture).","21067":"Le Tower Bridge à construire et à exposer (LEGO Architecture).","21368":"La niche de Snoopy (Peanuts), un modèle LEGO Ideas à construire et à exposer.","21357":"Luxo Jr., la célèbre lampe de Pixar, un modèle LEGO Ideas à construire.","21359":"La Riviera italienne, un modèle LEGO Ideas à construire et à exposer.","21362":"Une collection de minéraux, un modèle LEGO Ideas à construire et à exposer.","21366":"Des loutres câlines, un modèle LEGO Ideas à construire et à exposer.","21367":"La fusée de Tintin, un modèle LEGO Ideas à construire et à exposer.","21370":"E.T. l'extraterrestre, un modèle LEGO Ideas à construire et à exposer.","21372":"La Catrina, un modèle LEGO Ideas à construire et à exposer.","77985":"Des fossiles de dinosaure (Tricératops) à construire, un set Jurassic World.","76968":"Les fossiles de dinosaures : le Tyrannosaurus rex, un set Jurassic World à construire.","77983":"L'attaque du bateau par le mosasaure, un set Jurassic World à construire et à jouer.","77982":"L'évasion du spinosaure, un set Jurassic World à construire et à jouer.","77978":"Le camion de transport du jeune T-rex, un set Jurassic World à construire et à jouer.","77977":"Un bébé dinosaure, le ptéranodon, à construire, un set Jurassic World.","76976":"Une mission aérienne avec le spinosaure et le quetzalcoatlus, un set Jurassic World à construire.","11216":"Les grand-mères avec Bingo et Bluey, un set Bluey à construire et à jouer.","11221":"L'école avec Rusty et Bluey, un set Bluey à construire et à jouer.","11217":"La famille de Bluey en briques, un set Bluey à construire et à jouer.","11203":"La maison de famille de Bluey, un set Bluey à construire et à jouer.","72150":"Goinfrex (Ronflex), un Pokémon à construire et à exposer.","72151":"Evoli, un Pokémon à construire et à exposer.","72152":"Pikachu et sa Poké Ball, à construire et à exposer.","72154":"Une Poké Ball Moments culte de Dresseur, à construire et à exposer.","72160":"Arcanin, un Pokémon à construire et à exposer.","72168":"Rayquaza, un Pokémon légendaire à construire et à exposer.","72167":"Le combat ultime entre Dracaufeu et Voltali, un set SMART Play Pokémon à construire.","72166":"L'affrontement terrifiant entre Osselait et Ectoplasma, un set SMART Play Pokémon à construire.","72165":"Le combat entre Noctali et Carchacrok, un set SMART Play Pokémon à construire.","72164":"Pikachu et la cabane d'entraînement, un set SMART Play Pokémon à construire.","72163":"L'évasion du labo de Mewtwo, un set SMART Play Pokémon à construire.","72162":"La chasse au trésor d'Évoli et Lokhlass, un set SMART Play Pokémon à construire.","72161":"La recherche de Mew fabuleux en drone, un set SMART Play Pokémon à construire."}'''

try:
    main()
except Exception as e:
    print("photos: erreur ignoree", e)
