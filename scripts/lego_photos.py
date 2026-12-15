# Recupere les photos officielles HD des sets sur lego.com (GitHub Actions, pas sur Netlify).
# Usage : python3 scripts/lego_photos.py scripts/lego-sets.txt
# - une fiche lego.com toutes les ~9 s, jamais en parallele (lego.com bloque les rafales)
# - jusqu'a 6 photos par set : modele, boite, vues de detail (jamais les photos "Lifestyle" avec des personnes)
# - WebP max 1600 px + miniature 360 px dans photos/sets/<ref>/ ; reprise possible (manifest)
import json, os, re, sys, time, io
import requests
from PIL import Image

MANIFEST = "photos/sets/manifest.json"
URLS = "scripts/lego-urls.json"  # adresses des photos deja connues : pas besoin de la page produit
PAUSE_PAGE, PAUSE_IMG = 9, 0.2  # les images viennent du CDN LEGO, qui ne bloque pas
BASE = "https://www.lego.com/cdn/cs/set/assets/"
S = requests.Session()
S.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language": "fr-FR,fr;q=0.9,en;q=0.6",
})
S.cookies.set("age_gated", "false", domain=".lego.com")

def charger():
    try:
        return json.load(open(MANIFEST, encoding="utf-8"))
    except Exception:
        return {}

def sauver(m):
    os.makedirs(os.path.dirname(MANIFEST), exist_ok=True)
    json.dump(m, open(MANIFEST, "w", encoding="utf-8"), ensure_ascii=False, indent=1, sort_keys=True)

def page(ref):
    url = "https://www.lego.com/fr-fr/product/%s?age-gate=grown_up" % ref
    for attente in (0, 30, 60, 120):
        if attente:
            print("   pause %ss (lego.com limite)" % attente); time.sleep(attente)
        try:
            r = S.get(url, timeout=30)
        except Exception as e:
            print("   erreur reseau", e); continue
        if r.status_code == 404:
            return None, "introuvable"
        if r.status_code in (403, 429, 503) or "cf-chl" in r.text[:5000]:
            continue
        if r.ok:
            return r.text, "ok"
    return None, "bloque"

def choisir(ref, html):
    urls = set(re.findall(r'https://www\.lego\.com/cdn/cs/set/assets/[A-Za-z0-9]+/[^"\'\s?,\\<>]+?\.(?:png|jpg|jpeg)', html))
    urls = [u for u in urls if ref in u.rsplit("/", 1)[1]]
    mauvais = re.compile(r"lifestyle|hero|block|_vid|thumbnail|box5|banner|360|shopper|landing|skroll|pdp", re.I)
    urls = [u for u in urls if not mauvais.search(u.rsplit("/", 1)[1])]
    def nom(u): return u.rsplit("/", 1)[1]
    prod = sorted([u for u in urls if re.search(r"_Prod(_|\.|$)", nom(u))], key=lambda u: ("en-gb" in nom(u), nom(u)))
    boite = [u for u in urls if "boxprod" in nom(u).lower()]
    sec = {}
    for u in urls:
        m = re.search(r"WEB_SEC0?(\d+)", nom(u))
        if m:
            k = int(m.group(1))
            if k not in sec or ("NOBG" in nom(u) and "NOBG" not in nom(sec[k])):
                sec[k] = u
    liste = prod[:1] + boite[:1] + [sec[k] for k in sorted(sec)]
    if not liste:
        # anciens sets : photos nommees <ref>.png puis <ref>_alt1, _alt2...
        princ = [u for u in urls if re.fullmatch(r"%s\.(png|jpe?g)" % ref, nom(u))]
        alts = sorted([u for u in urls if re.fullmatch(r"%s_alt(\d+)\.(png|jpe?g)" % ref, nom(u))],
                      key=lambda u: int(re.search(r"_alt(\d+)", nom(u)).group(1)))
        liste = princ[:1] + alts
    vus, res = set(), []
    for u in liste:
        cle = re.sub(r"(_en-gb|_NOBG)", "", nom(u))
        if cle not in vus:
            vus.add(cle); res.append(u)
    return res[:6]

def convertir(data, dest, dest_mini):
    im = Image.open(io.BytesIO(data))
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA"); fond = Image.new("RGB", im.size, (255, 255, 255)); fond.paste(im, mask=im.split()[3]); im = fond
    else:
        im = im.convert("RGB")
    grand = im.copy(); grand.thumbnail((1600, 1600), Image.LANCZOS)
    grand.save(dest, "WEBP", quality=82, method=4)
    mini = im.copy(); mini.thumbnail((360, 360), Image.LANCZOS)
    mini.save(dest_mini, "WEBP", quality=78, method=4)
    return grand.size

def traiter(ref, m, connues):
    if ref in connues:
        urls = choisir(ref, " ".join('"%s"' % u for u in connues[ref]))
    else:
        html, etat = page(ref)
        if not html:
            m[ref] = {"etat": etat}; print(ref, "->", etat, flush=True); return
        urls = choisir(ref, html)
    if not urls:
        m[ref] = {"etat": "aucune image"}; print(ref, "-> aucune image"); return
    dossier = "photos/sets/%s" % ref
    os.makedirs(dossier, exist_ok=True)
    images = []
    for i, u in enumerate(urls, 1):
        time.sleep(PAUSE_IMG)
        try:
            r = S.get(u + "?format=jpg&quality=92", timeout=60)
            r.raise_for_status()
            w, h = convertir(r.content, "%s/%d.webp" % (dossier, i), "%s/%d-mini.webp" % (dossier, i))
            images.append({"src": "/%s/%d.webp" % (dossier, i), "mini": "/%s/%d-mini.webp" % (dossier, i), "w": w, "h": h, "source": u})
        except Exception as e:
            print("   image ratee", u, e, flush=True)
    m[ref] = {"etat": "ok" if images else "images ratees", "images": images}
    print(ref, "->", len(images), "photos", flush=True)

def main():
    refs = [l.strip() for l in open(sys.argv[1], encoding="utf-8") if l.strip().isdigit()]
    m = charger(); debut = time.time()
    try:
        connues = json.load(open(URLS, encoding="utf-8"))
    except Exception:
        connues = {}
    limite = float(os.environ.get("LIMITE_MINUTES", "300")) * 60
    import threading
    from concurrent.futures import ThreadPoolExecutor
    verrou = threading.Lock()
    a_faire = [r for r in refs if m.get(r, {}).get("etat") != "ok"]
    # 1) sets dont on connait deja les adresses des images : 4 en parallele (CDN)
    def un(ref):
        if time.time() - debut > limite:
            return
        try:
            traiter(ref, m, connues)
        except Exception as e:
            print(ref, "-> erreur", e, flush=True)
        with verrou:
            sauver(dict(m))
    with ThreadPoolExecutor(max_workers=4) as ex:
        list(ex.map(un, [r for r in a_faire if r in connues]))
    # 2) les autres : page lego.com une par une, avec pause
    for ref in [r for r in a_faire if r not in connues]:
        if time.time() - debut > limite:
            print("temps limite atteint, la suite au prochain lancement"); break
        traiter(ref, m, connues); sauver(m)
        time.sleep(PAUSE_PAGE)
    sauver(m)
    ok = sum(1 for r in refs if m.get(r, {}).get("etat") == "ok")
    print("termine : %d/%d sets avec photos en %d min" % (ok, len(refs), (time.time() - debut) / 60))

if __name__ == "__main__":
    main()
