# photos_v8.py = photos_v7.py (inchange) + galerie de photos HD + descriptions detaillees sur les fiches produits.
# Les photos sont telechargees a part par GitHub Actions (scripts/lego_photos.py) dans photos/sets/<ref>/.
# Une fiche sans photos HD reste exactement comme avant. En cas de probleme, rien n'est modifie.
import os, re, json, html, subprocess, sys
MANIFEST = "photos/sets/manifest.json"
MARQUE = "galerie-novarys"
CSS = """<style id="galerie-novarys-css">
.fiche>*{min-width:0}
.galerie{display:flex;flex-direction:column;gap:.6rem;min-width:0;max-width:100%}
.galerie .grande{aspect-ratio:1/1;background:#fff;position:relative;border:1px solid #2a2418;overflow:hidden;cursor:zoom-in;touch-action:pan-y}
.galerie .grande img{position:absolute;top:0;left:0;width:100%;height:100%;object-fit:contain;transition:opacity .2s}
.galerie .nb{position:absolute;right:.5rem;bottom:.5rem;background:rgba(10,10,10,.75);color:#efe6d2;font-size:.85rem;padding:.1rem .5rem;border-radius:999px;pointer-events:none}
.galerie .fl{position:absolute;top:50%;transform:translateY(-50%);background:rgba(10,10,10,.55);color:#efe6d2;border:0;width:2.4rem;height:2.4rem;border-radius:50%;font-size:1.4rem;cursor:pointer;z-index:2}
.galerie .fl.g{left:.4rem}.galerie .fl.d{right:.4rem}
.galerie .minis{display:flex;gap:.5rem;overflow-x:auto;scrollbar-width:none}.galerie .minis::-webkit-scrollbar{display:none}
.galerie .minis button{flex:none;width:68px;height:68px;padding:0;background:#fff;border:2px solid transparent;cursor:pointer}
.galerie .minis button[aria-current=true]{border-color:var(--or)}
.galerie .minis img{width:100%;height:100%;object-fit:contain;display:block}
#visionneuse{position:fixed;inset:0;z-index:2147483001;background:#fff;display:none;touch-action:none}
#visionneuse.ouverte{display:block}
#visionneuse img{position:absolute;top:0;left:0;width:100%;height:100%;object-fit:contain;transform-origin:center;transition:transform .15s}
#visionneuse button{position:absolute;background:rgba(10,10,10,.7);color:#fff;border:0;width:2.8rem;height:2.8rem;border-radius:50%;font-size:1.5rem;cursor:pointer;z-index:2}
#visionneuse .x{top:.8rem;right:.8rem}#visionneuse .g{left:.8rem;top:50%}#visionneuse .d{right:.8rem;top:50%}
#visionneuse .nb{position:absolute;left:50%;bottom:1rem;transform:translateX(-50%);background:rgba(10,10,10,.7);color:#fff;padding:.2rem .8rem;border-radius:999px;font:1rem Georgia,serif}
</style>"""
JS = r"""<script id="galerie-novarys">(function(){
var G=window.__GALERIE||[];if(G.length<1)return;var i=0;
var gr=document.querySelector(".galerie .grande img"),nb=document.querySelector(".galerie .nb"),bt=document.querySelectorAll(".galerie .minis button");
function voir(k){i=(k+G.length)%G.length;gr.src=G[i].src;gr.width=G[i].w;gr.height=G[i].h;if(nb)nb.textContent=(i+1)+" / "+G.length;
bt.forEach(function(b,j){b.setAttribute("aria-current",j===i?"true":"false");});if(v&&v.classList.contains("ouverte"))vvoir();}
bt.forEach(function(b,j){b.onclick=function(){voir(j);};});
var fg=document.querySelector(".galerie .fl.g"),fd=document.querySelector(".galerie .fl.d");
if(fg)fg.onclick=function(e){e.stopPropagation();voir(i-1);};if(fd)fd.onclick=function(e){e.stopPropagation();voir(i+1);};
function glisser(el,fn){var x0=null,y0=null;el.addEventListener("touchstart",function(e){if(e.touches.length===1){x0=e.touches[0].clientX;y0=e.touches[0].clientY;}},{passive:true});
el.addEventListener("touchend",function(e){if(x0===null)return;var dx=e.changedTouches[0].clientX-x0,dy=e.changedTouches[0].clientY-y0;x0=null;if(Math.abs(dx)>45&&Math.abs(dx)>Math.abs(dy))fn(dx<0?1:-1);},{passive:true});}
var cadre=document.querySelector(".galerie .grande");glisser(cadre,function(s){voir(i+s);});
var v=document.createElement("div");v.id="visionneuse";v.setAttribute("role","dialog");v.setAttribute("aria-label","Photos en grand");
v.innerHTML='<img alt=""><button class="x" aria-label="Fermer">×</button><button class="g" aria-label="Photo precedente">‹</button><button class="d" aria-label="Photo suivante">›</button><div class="nb"></div>';
document.body.appendChild(v);var vi=v.querySelector("img"),zoom=false;
function vvoir(){vi.src=G[i].src;vi.alt=G[i].alt;v.querySelector(".nb").textContent=(i+1)+" / "+G.length;zoom=false;vi.style.transform="";}
function ouvrir(){v.classList.add("ouverte");vvoir();document.documentElement.style.overflow="hidden";}
function fermer(){v.classList.remove("ouverte");document.documentElement.style.overflow="";}
cadre.addEventListener("click",ouvrir);
v.querySelector(".x").onclick=fermer;v.querySelector(".g").onclick=function(){voir(i-1);};v.querySelector(".d").onclick=function(){voir(i+1);};
vi.addEventListener("click",function(e){zoom=!zoom;if(zoom){var r=vi.getBoundingClientRect();vi.style.transformOrigin=((e.clientX-r.left)/r.width*100)+"% "+((e.clientY-r.top)/r.height*100)+"%";vi.style.transform="scale(2.5)";}else vi.style.transform="";});
glisser(v,function(s){if(!zoom)voir(i+s);});
document.addEventListener("keydown",function(e){if(!v.classList.contains("ouverte"))return;if(e.key==="Escape")fermer();if(e.key==="ArrowLeft")voir(i-1);if(e.key==="ArrowRight")voir(i+1);});
G.forEach(function(g,k){if(k){var im=new Image();im.src=g.src;}});
})();</script>"""

def galerie(ref, nom, images):
    e = html.escape
    alts = ["%s, photo %d sur %d" % (nom, k + 1, len(images)) for k in range(len(images))]
    a = images[0]
    fl = ('<button class="fl g" type="button" aria-label="Photo precedente">&#8249;</button>'
          '<button class="fl d" type="button" aria-label="Photo suivante">&#8250;</button>') if len(images) > 1 else ""
    minis = "".join('<button type="button" aria-current="%s" aria-label="Voir la photo %d"><img loading="lazy" src="%s" alt="" width="68" height="68"></button>'
                    % ("true" if k == 0 else "false", k + 1, im["mini"]) for k, im in enumerate(images)) if len(images) > 1 else ""
    donnees = json.dumps([{"src": im["src"], "w": im["w"], "h": im["h"], "alt": alts[k]} for k, im in enumerate(images)], ensure_ascii=False).replace("</", "<\\/")
    return ('<div class="galerie"><div class="grande"><img src="%s" alt="%s" width="%d" height="%d" fetchpriority="high">%s<span class="nb">1 / %d</span></div>'
            '<div class="minis">%s</div></div><script>window.__GALERIE=%s;</script>'
            % (a["src"], e(alts[0], quote=True), a["w"], a["h"], fl, len(images), minis, donnees))

def ajouter_galeries():
    try:
        m = json.load(open(MANIFEST, encoding="utf-8"))
    except Exception:
        print("galerie : pas de photos HD pour l'instant"); return
    faits = 0
    for ref, info in m.items():
        imgs = info.get("images") or []
        chemin = "lego/%s/index.html" % ref
        if info.get("etat") != "ok" or not imgs or not os.path.exists(chemin):
            continue
        if not all(os.path.exists(im["src"].lstrip("/")) for im in imgs):
            continue
        try:
            s = open(chemin, encoding="utf-8").read()
            if MARQUE in s:
                continue
            bloc = re.search(r'<div class="photo"><img src="/photos/lego%s\.jpg" alt="([^"]*)"></div>' % ref, s)
            if not bloc:
                print("galerie", ref, ": fiche differente de celle attendue, rien modifie"); continue
            nom = html.unescape(bloc.group(1))
            s = s.replace(bloc.group(0), galerie(ref, nom, imgs), 1)
            base = "https://novarys-boutique.fr"
            s = s.replace('<meta property="og:image" content="%s/photos/lego%s.jpg">' % (base, ref),
                          '<meta property="og:image" content="%s%s">' % (base, imgs[0]["src"]), 1)
            s = s.replace('"image": "%s/photos/lego%s.jpg"' % (base, ref),
                          '"image": %s' % json.dumps([base + im["src"] for im in imgs]), 1)
            if "</head>" not in s or "</body>" not in s:
                print("galerie", ref, ": fiche incomplete, rien modifie"); continue
            s = s.replace("</head>", CSS + "</head>", 1)
            k = s.rfind("</body>")
            s = s[:k] + JS + "\n" + s[k:]
            open(chemin, "w", encoding="utf-8").write(s)
            faits += 1
        except Exception as ex:
            print("galerie", ref, ": erreur ignoree", ex)
    print("galerie : %d fiches avec photos HD" % faits)

DESC = "data/descriptions.json"
DESC_CSS = '<style id="desc-novarys-css">.desc p{margin:0 0 .8rem}.desc .boite{color:var(--or);font-size:1.05rem}.desc .neuf{color:var(--gris);font-size:1rem}</style>'

def descriptions_detaillees():
    """Remplace la description courte de chaque fiche par la description detaillee (data/descriptions.json)."""
    try:
        d = json.load(open(DESC, encoding="utf-8"))
    except Exception:
        print("descriptions : fichier absent, rien modifie"); return
    faits = 0
    for ref, texte in d.items():
        chemin = "lego/%s/index.html" % ref
        if not os.path.exists(chemin):
            continue
        try:
            s = open(chemin, encoding="utf-8").read()
            if "desc-novarys-css" in s:
                continue
            m = re.search(r'<p class="desc">.*?</p>', s, re.S)
            if not m:
                print("descriptions", ref, ": fiche differente, rien modifie"); continue
            paras = [p.strip() for p in texte.split("\n\n") if p.strip()]
            def para(p):
                c = ' class="boite"' if p.startswith("Dans la boîte") else (' class="neuf"' if p.startswith("Set LEGO") else "")
                return "<p%s>%s</p>" % (c, html.escape(p))
            s = s.replace(m.group(0), '<div class="desc">%s</div>' % "".join(para(p) for p in paras), 1)
            meta = html.escape((paras[0] + " Neuf et scellé, livraison suivie en 4 à 8 jours ouvrés. Boutique indépendante NOVARYS.")[:300], quote=True)
            s = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda x: x.group(1) + meta + x.group(2), s, count=1)
            s = re.sub(r'(<meta property="og:description" content=")[^"]*(")', lambda x: x.group(1) + meta + x.group(2), s, count=1)
            ld = re.search(r'(<script type="application/ld\+json">)(.*?)(</script>)', s, re.S)
            if ld:
                try:
                    o = json.loads(ld.group(2))
                    if o.get("@type") == "Product":
                        o["description"] = " ".join(paras)
                        s = s[:ld.start(2)] + json.dumps(o, ensure_ascii=False).replace("</", "<\\/") + s[ld.end(2):]
                except Exception:
                    pass
            s = s.replace("</head>", DESC_CSS + "</head>", 1)
            open(chemin, "w", encoding="utf-8").write(s)
            faits += 1
        except Exception as ex:
            print("descriptions", ref, ": erreur ignoree", ex)
    print("descriptions : %d fiches mises a jour" % faits)

SITE = "https://novarys-boutique.fr"
LIVRAISON_SEUIL, LIVRAISON_PRIX = 60.0, 3.90

def _jsonld(s):
    m = re.search(r'(<script type="application/ld\+json">)(.*?)(</script>)', s, re.S)
    return m, (json.loads(m.group(2)) if m else None)

def donnees_google():
    """Ajoute livraison + retours aux donnees produit (JSON-LD) de chaque fiche : Google les lit pour les fiches gratuites."""
    faits = 0
    for chemin in sorted(__import__("glob").glob("lego/*/index.html")):
        try:
            s = open(chemin, encoding="utf-8").read()
            m, d = _jsonld(s)
            if not d or "offers" not in d:
                continue
            o = d["offers"]
            prix = float(o["price"])
            o["shippingDetails"] = {"@type": "OfferShippingDetails",
                "shippingRate": {"@type": "MonetaryAmount", "value": "0.00" if prix >= LIVRAISON_SEUIL else "%.2f" % LIVRAISON_PRIX, "currency": "EUR"},
                "shippingDestination": {"@type": "DefinedRegion", "addressCountry": "FR"},
                "deliveryTime": {"@type": "ShippingDeliveryTime",
                    "handlingTime": {"@type": "QuantitativeValue", "minValue": 1, "maxValue": 3, "unitCode": "DAY"},
                    "transitTime": {"@type": "QuantitativeValue", "minValue": 3, "maxValue": 5, "unitCode": "DAY"}}}
            o["hasMerchantReturnPolicy"] = {"@type": "MerchantReturnPolicy", "applicableCountry": "FR",
                "returnPolicyCategory": "https://schema.org/MerchantReturnFiniteReturnWindow", "merchantReturnDays": 14,
                "returnMethod": "https://schema.org/ReturnByMail", "returnFees": "https://schema.org/ReturnFeesCustomerResponsibility"}
            d["mpn"] = d.get("sku")
            neuf = json.dumps(d, ensure_ascii=False).replace("</", "<\\/")
            s = s[:m.start(2)] + neuf + s[m.end(2):]
            open(chemin, "w", encoding="utf-8").write(s)
            faits += 1
        except Exception as ex:
            print("donnees google", chemin, ": erreur ignoree", ex)
    print("donnees google : %d fiches" % faits)

def flux_google():
    """Cree /google-shopping.xml : le flux produits lu par Google Merchant Center (fiches gratuites)."""
    e = lambda x: html.escape(str(x), quote=False)
    items, sautes = [], 0
    for chemin in sorted(__import__("glob").glob("lego/*/index.html")):
        try:
            s = open(chemin, encoding="utf-8").read()
            m, d = _jsonld(s)
            ref = d["sku"]; o = d["offers"]; prix = float(o["price"])
            imgs = d["image"] if isinstance(d["image"], list) else [d["image"]]
            loc = [u for u in imgs if os.path.exists(u.replace(SITE + "/", ""))]
            if not loc:
                sautes += 1; continue
            dispo = "in_stock" if o.get("availability", "").endswith("InStock") else "out_of_stock"
            port = "0.00" if prix >= LIVRAISON_SEUIL else "%.2f" % LIVRAISON_PRIX
            fil = re.search(r'<div class="fil">(.*?)</div>', s, re.S)
            rayon = html.unescape(re.findall(r">([^<]+)</a>", fil.group(1))[-1]) if fil and re.findall(r">([^<]+)</a>", fil.group(1)) else ""
            it = ["<item>", "<g:id>%s</g:id>" % e(ref), "<g:title>%s</g:title>" % e(d["name"][:150]),
                  "<g:description>%s</g:description>" % e(d.get("description", "")[:5000]),
                  "<g:link>%s</g:link>" % e(o["url"]), "<g:image_link>%s</g:image_link>" % e(loc[0])]
            it += ["<g:additional_image_link>%s</g:additional_image_link>" % e(u) for u in loc[1:11]]
            it += ["<g:availability>%s</g:availability>" % dispo, "<g:price>%.2f EUR</g:price>" % prix,
                   "<g:condition>new</g:condition>", "<g:brand>LEGO</g:brand>", "<g:mpn>%s</g:mpn>" % e(ref),
                   "<g:google_product_category>Toys &amp; Games &gt; Toys &gt; Building Toys &gt; Construction Set Toys</g:google_product_category>"]
            if rayon:
                it.append("<g:product_type>%s</g:product_type>" % e("LEGO > " + rayon))
            it.append("<g:shipping><g:country>FR</g:country><g:service>Livraison suivie</g:service><g:price>%s EUR</g:price>"
                      "<g:min_handling_time>1</g:min_handling_time><g:max_handling_time>3</g:max_handling_time>"
                      "<g:min_transit_time>3</g:min_transit_time><g:max_transit_time>5</g:max_transit_time></g:shipping>" % port)
            it.append("</item>")
            items.append("".join(it))
        except Exception as ex:
            print("flux google", chemin, ": erreur ignoree", ex); sautes += 1
    x = ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:g="http://base.google.com/ns/1.0"><channel>'
         "<title>NOVARYS - sets LEGO neufs</title><link>%s/</link><description>Sets LEGO neufs et scelles</description>\n%s\n</channel></rss>\n"
         % (SITE, "\n".join(items)))
    open("google-shopping.xml", "w", encoding="utf-8").write(x)
    print("flux google : %d articles (%d sans photo, ignores)" % (len(items), sautes))

def accueil():
    """Remplit la page d'accueil : nombre de sets, coups de coeur, rayons, visuel. Sans donnees, la page reste telle quelle."""
    import glob
    e = lambda x: html.escape(str(x))
    man = {}
    try:
        man = json.load(open(MANIFEST, encoding="utf-8"))
    except Exception:
        pass
    def hd(ref):
        m = man.get(ref) or {}
        im = m.get("images") or []
        if m.get("etat") == "ok" and im and all(os.path.exists(x["src"].lstrip("/")) for x in im):
            return im[0]
        return None
    prods = {}
    for chemin in glob.glob("lego/*/index.html"):
        try:
            s = open(chemin, encoding="utf-8").read()
            m, d = _jsonld(s)
            f = re.search(r'<a href="/boutique\.html#([^"]+)">([^<]+)</a></div>', s)
            ref = d["sku"]; h = hd(ref)
            prods[ref] = {"ref": ref, "nom": d["name"], "prix": float(d["offers"]["price"]),
                "dispo": d["offers"].get("availability", "").endswith("InStock"),
                "th": f.group(1) if f else "", "tt": html.unescape(f.group(2)) if f else "",
                "mini": h["mini"] if h else "/photos/lego%s.jpg" % ref, "grand": h["src"] if h else "/photos/lego%s.jpg" % ref, "hd": bool(h)}
        except Exception as ex:
            print("accueil", chemin, ": ignore", ex)
    if not prods:
        print("accueil : aucune fiche, page inchangee"); return
    s = open("index.html", encoding="utf-8").read()
    prix = lambda x: ("%.2f" % x).replace(".", ",") + " €"
    nom_court = lambda n: re.sub(r"^LEGO .*?\d{4,6}\s*:\s*", "", n)
    def remp(s, cle, val):
        return re.sub(r"<!--%s-->.*?<!--/%s-->" % (cle, cle), lambda m: "<!--%s-->%s<!--/%s-->" % (cle, val, cle), s, count=1, flags=re.S)
    dispo = [p for p in prods.values() if p["dispo"]]
    s = remp(s, "NB", "%d" % len(dispo))
    b = open(os.path.join("boutique_partie1_code_et_photos", "boutique.html"), encoding="utf-8").read()
    cc = re.search(r"COUPS_DE_COEUR\s*=\s*\[([^\]]*)\]", b)
    refs = re.findall(r'"(\d+)"', cc.group(1)) if cc else []
    sel = [prods[r] for r in refs if r in prods and prods[r]["dispo"]]
    for p in sorted(dispo, key=lambda p: (not p["hd"], -p["prix"])):
        if len(sel) >= 8: break
        if p not in sel: sel.append(p)
    sel = sel[:8]
    cartes = "".join('<a class="produit" href="/lego/%s/"><div class="p"><img loading="lazy" src="%s" alt="%s"></div><span>%s</span><b>%s</b></a>'
                     % (p["ref"], e(p["mini"]), e(p["nom"]), e(nom_court(p["nom"])), prix(p["prix"])) for p in sel)
    s = remp(s, "SELECTION", '<section><div class="titre"><h2>Nos coups de cœur</h2><a href="/boutique.html#coups-de-coeur">Voir la boutique →</a></div><div class="grille">%s</div></section>' % cartes)
    th = {}
    for p in dispo:
        if p["th"]: th.setdefault(p["th"], []).append(p)
    top = sorted(th.items(), key=lambda kv: -len(kv[1]))[:7]
    tuiles = ""
    for tid, l in top:
        taille = lambda p: os.path.getsize(p["mini"].lstrip("/")) if os.path.exists(p["mini"].lstrip("/")) else 0
        ph = sorted(l, key=lambda p: (not p["hd"], taille(p) < 10000, -p["prix"]))[0]
        tuiles += '<a class="rayon" href="/boutique.html#%s"><img loading="lazy" src="%s" alt=""><span>%s<small>%d sets</small></span></a>' % (e(tid), e(ph["mini"]), e(l[0]["tt"]), len(l))
    tuiles += '<a class="rayon tous" href="/boutique.html">Tous les rayons (%d) →</a>' % len(th)
    s = remp(s, "RAYONS", tuiles)
    vis = ([p for p in sel if p["hd"]] + sorted([p for p in dispo if p["hd"] and p not in sel], key=lambda p: -p["prix"]))[:6] or sel[:1]
    if vis:
        L = [{"i": p["grand"], "n": p["nom"], "u": "/lego/%s/" % p["ref"], "h": "%s · <b>%s</b>" % (e(nom_court(p["nom"])), prix(p["prix"]))} for p in vis]
        v0 = L[0]
        s = remp(s, "VISUEL", '<div class="visuel" data-defile="%s"><img src="%s" alt="%s" fetchpriority="high"><a class="etiquette" href="%s">%s</a></div>'
                 % (e(json.dumps(L, ensure_ascii=False)), e(v0["i"]), e(v0["n"]), v0["u"], v0["h"]))
    open("index.html", "w", encoding="utf-8").write(s)
    print("accueil : %d sets, %d coups de coeur, %d rayons, %d visuels" % (len(dispo), len(sel), len(top), len(vis)))

TAG_MERCHANT = "GTM-MDKVTGFJ"
TAG_PINTEREST = "2613992210124"
def suivi_merchant():
    """Ajoute la balise Google Merchant Center (suivi des achats) au chargement deja soumis a l'accord cookies,
    adapte le texte du bandeau, et complete les mentions legales (suivi Shopping + Google Avis clients)."""
    ancien = 'var s=document.createElement("script");s.async=true;s.src="https://www.googletagmanager.com/gtm.js?id="+TAG;(document.head||document.documentElement).appendChild(s);}'
    neuf = ancien[:-1] + ('var s2=document.createElement("script");s2.async=true;s2.src="https://www.googletagmanager.com/gtm.js?id=%s";(document.head||document.documentElement).appendChild(s2);'
            '!function(e){if(!window.pintrk){window.pintrk=function(){window.pintrk.queue.push(Array.prototype.slice.call(arguments))};var n=window.pintrk;n.queue=[],n.version="3.0";var t=document.createElement("script");t.async=!0,t.src=e;(document.head||document.documentElement).appendChild(t)}}("https://s.pinimg.com/ct/core.js");'
            'pintrk("load","%s");pintrk("page");}') % (TAG_MERCHANT, TAG_PINTEREST)
    b_ancien = "utilise un cookie de mesure de Google Ads pour savoir quelles publicités mènent à une commande"
    b_neuf = "utilise des cookies de mesure de Google (Ads et Shopping) et de Pinterest pour savoir quelles annonces et quels résultats mènent à une commande"
    m_fin = '<a href="https://policies.google.com/privacy">règles de confidentialité de Google</a>.</p>'
    m_ajout = ('<p id="merchant-novarys">La même autorisation couvre la balise de mesure de Google Merchant Center et la balise Pinterest (Pinterest Europe Ltd.), qui indiquent à Google et à Pinterest quels produits vus sur leurs services ont été consultés ou achetés (pages vues, montant et références de la commande). '
               'Après une commande, la page de confirmation vous propose de recevoir l\'enquête Google Avis clients : uniquement si vous cliquez sur « Oui, je veux bien », '
               'votre adresse e-mail, votre numéro de commande, votre pays et la date de livraison estimée sont transmis à Google pour vous envoyer cette enquête.</p>')
    n = m = 0
    for racine, dossiers, fichiers in os.walk("."):
        if "/.git" in racine or "node_modules" in racine:
            continue
        for f in fichiers:
            if not f.endswith(".html"):
                continue
            chemin = os.path.join(racine, f)
            try:
                t = open(chemin, encoding="utf-8").read()
                u = t
                if ancien in u and TAG_MERCHANT not in u:
                    u = u.replace(ancien, neuf, 1); n += 1
                u = u.replace(b_ancien, b_neuf)
                if f == "mentions-legales.html" and m_fin in u and "merchant-novarys" not in u:
                    u = u.replace(m_fin, m_fin + "\n" + m_ajout, 1); m += 1
                if u != t:
                    open(chemin, "w", encoding="utf-8").write(u)
            except Exception as ex:
                print("suivi merchant", chemin, ": erreur ignoree", ex)
    print("suivi merchant : balise ajoutee sur %d pages, mentions %d" % (n, m))

BUDGETS = [("moins-de-20", "Moins de 20 €", 0, 20), ("20-50", "De 20 à 50 €", 20, 50),
           ("50-100", "De 50 à 100 €", 50, 100), ("plus-de-100", "Plus de 100 €", 100, 10**6)]

def idees_cadeaux():
    """Cree /idees-cadeaux/ (sets classes par budget) et l'ajoute au sitemap et a l'accueil."""
    import glob
    e = lambda x: html.escape(str(x))
    man = {}
    try:
        man = json.load(open(MANIFEST, encoding="utf-8"))
    except Exception:
        pass
    prods = []
    for chemin in glob.glob("lego/*/index.html"):
        try:
            t = open(chemin, encoding="utf-8").read()
            m, d = _jsonld(t)
            if not d.get("offers", {}).get("availability", "").endswith("InStock"):
                continue
            f = re.search(r'<a href="/boutique\.html#([^"]+)">([^<]+)</a></div>', t)
            ref = d["sku"]; im = (man.get(ref) or {}).get("images") or []
            hd = (man.get(ref) or {}).get("etat") == "ok" and im and os.path.exists(im[0]["mini"].lstrip("/"))
            prods.append({"ref": ref, "nom": d["name"], "prix": float(d["offers"]["price"]), "th": f.group(2) if f else "",
                          "img": im[0]["mini"] if hd else "/photos/lego%s.jpg" % ref, "hd": bool(hd)})
        except Exception as ex:
            print("cadeaux", chemin, ": ignore", ex)
    if not prods:
        print("cadeaux : aucune fiche"); return
    prix = lambda x: ("%.2f" % x).replace(".", ",") + " €"
    court = lambda n: re.sub(r"^LEGO .*?\d{4,6}\s*:\s*", "", n)
    sections, tuiles = "", ""
    for cle, titre, a, b in BUDGETS:
        l = [q for q in prods if a <= q["prix"] < b]
        if not l: continue
        par = {}
        for q in sorted(l, key=lambda q: (not q["hd"], -q["prix"])):
            par.setdefault(q["th"], []).append(q)
        choix = []
        while len(choix) < 12 and any(par.values()):
            for th in sorted(par, key=lambda t: -len(par[t])):
                if par[th] and len(choix) < 12:
                    choix.append(par[th].pop(0))
        cartes = "".join('<a class="produit" href="/lego/%s/"><div class="p"><img loading="lazy" src="%s" alt="%s"></div><span>%s</span><b>%s</b></a>'
                         % (q["ref"], e(q["img"]), e(q["nom"]), e(court(q["nom"])), prix(q["prix"])) for q in choix)
        sections += ('<section id="%s"><div class="titre"><h2>%s</h2><span class="nb">%d sets dans ce budget</span></div><div class="grille">%s</div></section>'
                     % (cle, e(titre), len(l), cartes))
        tuiles += '<a class="budget" href="/idees-cadeaux/#%s"><b>%s</b><span>%d sets</span></a>' % (cle, e(titre), len(l))
    acc = open("index.html", encoding="utf-8").read()
    style = re.search(r"<style>.*?</style>", acc, re.S).group(0)
    style = style.replace("</style>", ".chips{display:flex;flex-wrap:wrap;gap:.6rem;margin:1.2rem 0 0}.chips a{border:1px solid var(--or-doux);padding:.45rem .9rem;text-decoration:none}.nb{color:var(--gris);font-size:1rem}.intro{color:#cfc5b0;font-size:1.2rem;max-width:44rem}</style>")
    tete = re.search(r'<header class="haut">.*?</header>', acc, re.S).group(0)
    pied = re.search(r"<footer>.*?</footer>", acc, re.S).group(0)
    script = re.search(r"<script>\s*\(function\(\)\{try\{var n=0.*?</script>", acc, re.S)
    chips = "".join('<a href="#%s">%s</a>' % (c, e(t)) for c, t, a, b in BUDGETS if any(a <= q["prix"] < b for q in prods))
    page = ('<!DOCTYPE html>\n<html lang="fr">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            '<title>Idées cadeaux LEGO® par budget : sets neufs et scellés — NOVARYS</title>\n'
            '<meta name="description" content="Idées cadeaux LEGO® neufs et scellés classées par budget : moins de 20 €, 20 à 50 €, 50 à 100 € et plus de 100 €. Livraison suivie, offerte dès 60 €.">\n'
            '<link rel="canonical" href="https://novarys-boutique.fr/idees-cadeaux/">\n<link rel="icon" type="image/svg+xml" href="/favicon.svg">\n'
            '<meta property="og:title" content="Idées cadeaux LEGO® par budget — NOVARYS">\n<meta property="og:url" content="https://novarys-boutique.fr/idees-cadeaux/">\n'
            '<meta property="og:image" content="https://novarys-boutique.fr/og-image.jpg">\n<meta name="theme-color" content="#0a0a0a">\n'
            + style + '\n</head>\n<body>\n<div class="cadre">\n' + tete +
            '\n<section style="padding-top:2rem"><p class="surtitre">Sets LEGO® neufs et scellés</p><h1>Idées cadeaux <em>LEGO</em> par budget</h1>'
            '<p class="intro">Une sélection de sets à offrir, des petits prix aux grands sets d\'exposition. Tous neufs, en boîte d\'origine, avec livraison suivie (offerte dès 60 €).</p>'
            '<div class="chips">' + chips + '<a href="/boutique.html">Tous les sets →</a></div></section>\n'
            + sections + '\n' + pied + '\n</div>\n' + (script.group(0) if script else "") + '\n</body>\n</html>\n')
    os.makedirs("idees-cadeaux", exist_ok=True)
    open("idees-cadeaux/index.html", "w", encoding="utf-8").write(page)
    # accueil : lien + tuiles budget
    if "/idees-cadeaux/" not in acc:
        acc = acc.replace('<nav><a href="/boutique.html">Boutique</a>', '<nav><a href="/idees-cadeaux/">Idées cadeaux</a><a href="/boutique.html">Boutique</a>', 1)
        acc = acc.replace("</style>", ".budgets{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:1rem}@media(max-width:620px){.budgets{grid-template-columns:1fr 1fr;gap:.7rem}}.budget{display:block;text-decoration:none;border:1px solid var(--or-doux);background:var(--noir3);padding:1.1rem 1rem;text-align:center}.budget b{display:block;color:var(--or);font-weight:500;font-size:1.25rem}.budget span{color:var(--gris);font-size:1rem}.budget:hover{background:var(--noir2)}</style>", 1)
        acc = acc.replace('<section id="rayons">', '<section><div class="titre"><h2>Idées cadeaux par budget</h2><a href="/idees-cadeaux/">Voir la sélection →</a></div><div class="budgets">%s</div></section>\n\n  <section id="rayons">' % tuiles, 1)
        open("index.html", "w", encoding="utf-8").write(acc)
    try:
        sm = open("sitemap.xml", encoding="utf-8").read()
        if "/idees-cadeaux/" not in sm:
            sm = sm.replace("</urlset>", "<url><loc>https://novarys-boutique.fr/idees-cadeaux/</loc><changefreq>weekly</changefreq></url>\n</urlset>")
            open("sitemap.xml", "w", encoding="utf-8").write(sm)
    except Exception as ex:
        print("sitemap cadeaux : ignore", ex)
    print("cadeaux : %d sets classes en %d budgets" % (len(prods), sections.count("<section")))

def message_panier_fiches():
    """Sur les fiches : apres 'Ajouter au panier', indique ce qu'il manque pour la livraison offerte."""
    import glob
    a = 'document.getElementById("voirPanier").style.display="block";'
    b = (a + 'var t=0;lire().forEach(function(z){t+=z.prix*z.qte;});var vp=document.getElementById("voirPanier");'
         'var mq=document.getElementById("manqueLiv");if(!mq){mq=document.createElement("p");mq.id="manqueLiv";mq.style.cssText="margin:.4rem 0 0;color:#a98a4c;font-size:1rem";vp.parentNode.insertBefore(mq,vp.nextSibling);}'
         'mq.textContent=t>=60?"\\u2713 Livraison offerte sur ton panier":"Plus que "+(60-t).toFixed(2).replace(".",",")+" \\u20ac pour la livraison offerte";')
    n = 0
    for chemin in glob.glob("lego/*/index.html"):
        t = open(chemin, encoding="utf-8").read()
        if a in t and "manqueLiv" not in t:
            open(chemin, "w", encoding="utf-8").write(t.replace(a, b, 1)); n += 1
    print("message panier : %d fiches" % n)

if __name__ == "__main__":
    try:
        subprocess.run([sys.executable, "photos_v7.py"], check=False)
    except Exception as ex:
        print("v7 erreur ignoree", ex)
    ajouter_galeries()
    descriptions_detaillees()
    for etape in (donnees_google, flux_google, accueil, idees_cadeaux, message_panier_fiches, suivi_merchant):
        try:
            etape()
        except Exception as ex:
            print(etape.__name__, 'erreur ignoree', ex)
