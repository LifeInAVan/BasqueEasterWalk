"""Collect free-licence photos from English Wikipedia articles (Commons files), build contact sheets."""
import json, os, re, sys, time, io, requests
from PIL import Image, ImageDraw

DL = sys.argv[1]
UA = {"User-Agent": "TripPlannerBot/1.0 (personal trip page)"}
API = "https://en.wikipedia.org/w/api.php"
ART = {
    "biarritz": "Biarritz", "rocher": "Rocher de la Vierge", "bidart": "Bidart", "guethary": "Guéthary",
    "sjdl": "Saint-Jean-de-Luz", "hondarribia": "Hondarribia", "jaizkibel": "Jaizkibel", "pasaia": "Pasaia",
    "ulia": "Ulia", "sansebastian": "San Sebastián", "concha": "La Concha", "urgull": "Monte Urgull",
    "guggenheim": "Guggenheim Museum Bilbao", "bilbao": "Bilbao", "arriaga": "Arriaga Theatre",
    "camposeliseos": "Campos Elíseos Theatre", "victoriaeugenia": "Victoria Eugenia Theatre",
    "kursaal": "Kursaal Congress Centre and Auditorium", "euskalduna": "Euskalduna Conference Centre and Concert Hall",
    "holyweek": "Holy Week in Spain", "pintxo": "Pincho", "cider": "Sagardotegi", "albaola": "Albaola",
    "abbadia": "Château d'Abbadia", "victorhugo": "Pasai Donibane",
}
SKIP = re.compile(r"(map|flag|coat|escudo|logo|locator|svg|icon|commons-logo|plano|blason|signature|location)", re.I)
meta = {}
if os.path.exists(os.path.join(DL, "wpmeta.json")):
    meta = json.load(open(os.path.join(DL, "wpmeta.json")))


def get(params):
    for a in range(4):
        r = requests.get(API, params=params, headers=UA, timeout=60)
        if r.status_code == 200:
            return r.json()
        time.sleep(10 * (a + 1))
    print("fail", params.get("titles"), r.status_code)
    return None


for slug, title in ART.items():
    if slug in meta:
        continue
    j = get({"action": "query", "format": "json", "generator": "images", "titles": title, "gimlimit": 40, "redirects": 1,
             "prop": "imageinfo", "iiprop": "url|extmetadata|size|mime", "iiurlwidth": 1400})
    time.sleep(1.5)
    if not j or "query" not in j:
        print(slug, "none"); continue
    cands = []
    for p in j["query"]["pages"].values():
        t = p.get("title", "")
        ii = (p.get("imageinfo") or [{}])[0]
        if SKIP.search(t) or ii.get("mime") != "image/jpeg" or ii.get("width", 0) < 1000:
            continue
        em = ii.get("extmetadata", {})
        lic = em.get("LicenseShortName", {}).get("value", "")
        artist = re.sub("<[^>]+>", "", em.get("Artist", {}).get("value", "")).strip()
        cands.append({"title": t, "thumb": ii.get("thumburl"), "page": ii.get("descriptionurl"), "license": lic,
                      "artist": artist[:80], "w": ii.get("width"), "h": ii.get("height")})
    d = os.path.join(DL, "wp", slug); os.makedirs(d, exist_ok=True)
    kept, thumbs = [], []
    for i, c in enumerate(cands[:8]):
        try:
            g = requests.get(c["thumb"], headers=UA, timeout=60)
            im = Image.open(io.BytesIO(g.content)); im.load()
        except Exception as e:
            print(" dl fail", slug, e); time.sleep(2); continue
        im.convert("RGB").save(os.path.join(d, f"{i}.jpg"), quality=88)
        c["i"] = i; kept.append(c)
        t = im.convert("RGB"); t.thumbnail((360, 240)); thumbs.append((i, t))
        time.sleep(1.2)
    meta[slug] = kept
    if thumbs:
        sheet = Image.new("RGB", (4 * 370, ((len(thumbs) + 3) // 4) * 270), "white")
        dr = ImageDraw.Draw(sheet)
        for k, (i, t) in enumerate(thumbs):
            x, y = (k % 4) * 370, (k // 4) * 270
            sheet.paste(t, (x + 5, y + 5)); dr.text((x + 8, y + 250), f"{slug} #{i}", fill="black")
        sheet.save(os.path.join(DL, "wp", f"sheet_{slug}.jpg"), quality=80)
    print(slug, len(kept))
    json.dump(meta, open(os.path.join(DL, "wpmeta.json"), "w"), indent=1)
