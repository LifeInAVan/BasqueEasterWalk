"""Search Openverse, download candidates, build contact sheets for review."""
import json, os, sys, time, io, requests
from PIL import Image, ImageDraw

DL = sys.argv[1]
UA = {"User-Agent": "trip-planner/1.0"}
Q = {
    "arriaga": "Teatro Arriaga Bilbao",
    "victoriaeugenia": "Teatro Victoria Eugenia San Sebastian",
    "camposeliseos": "Teatro Campos Eliseos Bilbao",
    "principal": "Teatro Principal Donostia",
    "euskalduna": "Palacio Euskalduna Bilbao",
    "hondaprocession": "Hondarribia Semana Santa",
    "bilbaoprocession": "Semana Santa Bilbao procesion",
    "caminoshell": "Camino de Santiago concha flecha amarilla",
    "caminonorte": "Camino del Norte Pasaia",
    "pilgrims": "peregrinos Camino del Norte",
    "ulia": "Ulia Donostia",
    "bidart": "Bidart",
    "cascoviejo": "Casco Viejo Bilbao",
    "plazanueva": "Plaza Nueva Bilbao",
    "partevieja": "Parte Vieja Donostia",
    "sjdlchurch": "Saint-Jean-de-Luz eglise Saint-Jean-Baptiste",
}
mp = os.path.join(DL, "meta.json")
meta = json.load(open(mp)) if os.path.exists(mp) else {}
done=set(x for x in __import__("os").listdir(DL) if __import__("os").path.isdir(__import__("os").path.join(DL,x)))
old={}
for slug, q in Q.items():
    if slug in done and old.get(slug): meta[slug]=old[slug]; continue
    if meta.get(slug):
        continue
    for attempt in range(6):
        r = requests.get("https://api.openverse.org/v1/images/", params={"q": q, "page_size": 8, "mature": "false"}, headers=UA, timeout=60)
        if r.status_code != 429:
            break
        time.sleep(20 * (attempt + 1))
    time.sleep(8)
    if r.status_code != 200:
        print(slug, "search", r.status_code, flush=True); continue
    res = r.json().get("results", [])
    d = os.path.join(DL, slug); os.makedirs(d, exist_ok=True)
    thumbs = []
    meta[slug] = []
    for i, it in enumerate(res):
        url = it.get("url")
        try:
            g = requests.get(url, headers=UA, timeout=40)
            im = Image.open(io.BytesIO(g.content)); im.load()
        except Exception as e:
            continue
        p = os.path.join(d, f"{i}.jpg")
        im.convert("RGB").save(p, quality=90)
        meta[slug].append({"i": i, "title": it.get("title"), "creator": it.get("creator"), "license": it.get("license"),
                           "license_version": it.get("license_version"), "landing": it.get("foreign_landing_url"),
                           "w": im.width, "h": im.height})
        t = im.convert("RGB"); t.thumbnail((360, 240)); thumbs.append((i, t))
        time.sleep(0.5)
    if thumbs:
        sheet = Image.new("RGB", (4 * 370, ((len(thumbs) + 3) // 4) * 270), "white")
        dr = ImageDraw.Draw(sheet)
        for k, (i, t) in enumerate(thumbs):
            x, y = (k % 4) * 370, (k // 4) * 270
            sheet.paste(t, (x + 5, y + 5)); dr.text((x + 8, y + 250), f"{slug} #{i}", fill="black")
        sheet.save(os.path.join(DL, f"sheet_{slug}.jpg"), quality=80)
    print(slug, len(thumbs), flush=True)
    json.dump(meta, open(mp, "w"), indent=1)
json.dump(meta, open(os.path.join(DL, "meta2.json"), "w"), indent=1)
