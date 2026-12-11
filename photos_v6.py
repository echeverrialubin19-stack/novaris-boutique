# photos_v6.py = photos_v5.py (inchange) + suivi des ventes Google Ads (bandeau cookies).
import os, re, json, subprocess, sys
# ====================== SUIVI DES VENTES GOOGLE ADS ======================
# La balise Google n'est chargee QU'APRES l'accord du visiteur (bandeau Accepter / Refuser).
# Sans accord, aucun cookie et aucune donnee n'est envoye a Google.
# Sur merci.html, la balise ne se charge que juste apres un vrai paiement (pas au rechargement de la page).
SUIVI_ID = "suivi-ads-novarys"
SUIVI_JS = r'''<script id="suivi-ads-novarys">(function(){var TAG="GTM-NZQR7C6V",CLE="novarys_cookies",DUREE=15552000000,charge=false,w=window;
w.dataLayer=w.dataLayer||[];function gtag(){w.dataLayer.push(arguments);}
gtag("consent","default",{ad_storage:"denied",ad_user_data:"denied",ad_personalization:"denied",analytics_storage:"denied"});
var enPaiement=/[?&]paiement=ok/.test(location.search),surMerci=/\/merci(\.html)?\/?$/.test(location.pathname);
try{if(enPaiement)sessionStorage.setItem("novarys_achat","1");}catch(e){}
function lire(){try{var v=JSON.parse(localStorage.getItem(CLE));if(v&&(v.c==="oui"||v.c==="non")&&Date.now()-v.t<DUREE)return v.c;}catch(e){}return null;}
function ecrire(c){try{localStorage.setItem(CLE,JSON.stringify({c:c,t:Date.now()}));}catch(e){}}
function nettoyer(){try{var h=location.hostname.split("."),d=[location.hostname,"."+location.hostname],i;for(i=1;i<h.length-1;i++)d.push("."+h.slice(i).join("."));
document.cookie.split(";").forEach(function(x){var n=x.split("=")[0].trim();if(/^(_gcl_|_ga|_gac_)/.test(n))d.forEach(function(m){document.cookie=n+"=;expires=Thu, 01 Jan 1970 00:00:00 GMT;path=/;domain="+m;});});}catch(e){}}
function charger(){if(charge||enPaiement)return;
if(surMerci){var ok=false;try{ok=sessionStorage.getItem("novarys_achat")==="1";}catch(e){}if(!ok)return;try{sessionStorage.removeItem("novarys_achat");}catch(e){}}
charge=true;gtag("consent","update",{ad_storage:"granted",ad_user_data:"granted"});gtag("js",new Date());
var s=document.createElement("script");s.async=true;s.src="https://www.googletagmanager.com/gtm.js?id="+TAG;(document.head||document.documentElement).appendChild(s);}
function bandeau(){if(document.getElementById("bandeau-cookies-novarys"))return;
var st=document.createElement("style");st.textContent="#bandeau-cookies-novarys{position:fixed;left:.8rem;right:.8rem;bottom:.8rem;z-index:2147483000;max-width:760px;margin:0 auto;background:#141414;color:#efe6d2;border:1px solid #a98a4c;padding:.9rem 1.1rem;font:1rem/1.45 Georgia,serif;box-shadow:0 6px 30px rgba(0,0,0,.6)}#bandeau-cookies-novarys p{margin:0 0 .7rem}#bandeau-cookies-novarys a{color:#d9b266}#bandeau-cookies-novarys div{display:flex;gap:.6rem;flex-wrap:wrap}#bandeau-cookies-novarys button{flex:1 1 8rem;background:#0a0a0a;color:#d9b266;border:1px solid #d9b266;font:inherit;letter-spacing:.08em;padding:.55rem 1rem;cursor:pointer}#bandeau-cookies-novarys button:hover,#bandeau-cookies-novarys button:focus-visible{background:#d9b266;color:#0a0a0a}";
var d=document.createElement("div");d.id="bandeau-cookies-novarys";d.setAttribute("role","dialog");d.setAttribute("aria-label","Cookies");
d.innerHTML='<p>Avec votre accord, NOVARYS utilise un cookie de mesure de Google Ads pour savoir quelles publicités mènent à une commande. Sans votre accord, rien n’est envoyé à Google. <a href="/mentions-legales.html#cookies">En savoir plus</a></p><div><button type="button" data-c="non">Refuser</button><button type="button" data-c="oui">Accepter</button></div>';
d.addEventListener("click",function(e){var c=e.target&&e.target.getAttribute&&e.target.getAttribute("data-c");if(!c)return;ecrire(c);if(d.parentNode)d.parentNode.removeChild(d);if(c==="oui")charger();else nettoyer();});
document.head.appendChild(st);document.body.appendChild(d);}
w.novarysCookies={modifier:function(){try{localStorage.removeItem(CLE);}catch(e){}nettoyer();location.reload();}};
var c=lire();
if(c==="oui")charger();else if(c==="non")nettoyer();
else if(!enPaiement){if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",bandeau);else bandeau();}
})();</script>'''

def pages_html():
    """Toutes les pages .html du site (hors dossiers techniques)."""
    for dossier, sous, fichiers in os.walk("."):
        sous[:] = [d for d in sous if d not in (".git", "node_modules", "photos", "netlify")]
        for f in fichiers:
            if f.endswith(".html"):
                yield os.path.join(dossier, f)

def suivi_ads():
    """Ajoute le petit script de suivi (bandeau + balise Google apres accord) dans toutes les pages."""
    n = 0
    for chemin in pages_html():
        try:
            s = open(chemin, encoding="utf-8").read()
            if SUIVI_ID in s or "</head>" not in s:
                continue
            open(chemin, "w", encoding="utf-8").write(s.replace("</head>", SUIVI_JS + "\n</head>", 1))
            n += 1
        except Exception as e:
            print("suivi: erreur ignoree", chemin, e)
    print("suivi ads : pages equipees", n)

COOKIES_HTML = ('<h2 id="cookies">Cookies et stockage local</h2>\n'
    '<p>Le contenu de votre panier est conservé sur votre appareil, dans le stockage local de votre navigateur, uniquement pour que vous le retrouviez d\'une page à l\'autre.</p>\n'
    '<p>Avec votre accord uniquement (bandeau affiché lors de votre première visite), le site utilise la balise de mesure publicitaire de Google Ads (Google Ireland Limited). '
    'Elle dépose des cookies sur votre appareil et transmet à Google des informations sur votre visite (pages consultées, annonce sur laquelle vous avez cliqué, commande passée) '
    'afin de mesurer quelles annonces mènent à une commande. Si vous refusez, ou tant que vous n\'avez pas répondu, aucune balise Google n\'est chargée et aucune donnée n\'est envoyée à Google. '
    'Votre choix est conservé 6 mois et vous pouvez le modifier à tout moment. Pour en savoir plus : <a href="https://policies.google.com/privacy">règles de confidentialité de Google</a>.</p>\n'
    '<p><button type="button" onclick="window.novarysCookies&amp;&amp;novarysCookies.modifier()" style="background:#0a0a0a;color:#d9b266;border:1px solid #d9b266;font:inherit;padding:.5rem 1rem;cursor:pointer">Modifier mon choix sur les cookies</button></p>')

def maj_mentions():
    """Met a jour le texte 'Cookies' des mentions legales (il disait qu'il n'y avait aucun suivi)."""
    n = 0
    for chemin in pages_html():
        if os.path.basename(chemin) != "mentions-legales.html":
            continue
        try:
            s = open(chemin, encoding="utf-8").read()
            if 'id="cookies"' in s:
                continue
            m = re.search(r"<h2>Cookies et stockage local</h2>\s*<p>.*?</p>", s, re.S)
            if not m:
                continue
            open(chemin, "w", encoding="utf-8").write(s[:m.start()] + COOKIES_HTML + s[m.end():])
            n += 1
        except Exception as e:
            print("mentions: erreur ignoree", chemin, e)
    print("mentions legales mises a jour :", n)



if __name__ == "__main__":
    try:
        subprocess.run([sys.executable, "photos_v5.py"], check=False)
    except Exception as e:
        print("v5 erreur ignoree", e)
    for f in (suivi_ads, maj_mentions):
        try:
            f()
        except Exception as e:
            print("suivi: erreur ignoree", e)
