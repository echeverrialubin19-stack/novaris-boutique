# Mise en ligne NOVARYS : photos + correction de l'affichage (Netlify).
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

try:
    main()
except Exception as e:
    print("photos: erreur ignoree", e)
