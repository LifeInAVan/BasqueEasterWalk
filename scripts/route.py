"""Route the two walking days on foot paths, sample elevation, write data/walks.json."""
import json, math, sys, time, os, requests

OUT = sys.argv[1]  # data dir
UA = {"User-Agent": "trip-planner/1.0"}

WALKS = {
    "fri": [
        ("Biarritz (Hôtel Alcyon)", 43.4823, -1.5598),
        ("Côte des Basques", 43.4765, -1.5675),
        ("Milady", 43.4655, -1.5735),
        ("Bidart, Erretegia", 43.4485, -1.5850),
        ("Bidart", 43.4385, -1.5945),
        ("Guéthary port", 43.4258, -1.6107),
        ("Cenitz", 43.4145, -1.6290),
        ("Lafitenia", 43.4080, -1.6385),
        ("Pointe Sainte-Barbe", 43.3940, -1.6560),
        ("Saint-Jean-de-Luz station", 43.3865, -1.6610),
    ],
    "sat1": [
        ("Hondarribia (Palacio Obispo)", 43.3640, -1.7930),
        ("Guadalupe sanctuary", 43.3745, -1.8295),
        ("Jaizkibel summit", 43.3449, -1.8590),
        ("Pasai Donibane", 43.3260, -1.9280),
    ],
    "sat2": [
        ("Pasai San Pedro", 43.3240, -1.9320),
        ("Monte Ulía", 43.3290, -1.9590),
        ("Zurriola beach", 43.3255, -1.9775),
        ("San Sebastián (Pensión Garibai)", 43.3197, -1.9836),
    ],
}


def hav(a, b):
    R = 6371000
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    d = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * R * math.asin(math.sqrt(d))


def route(pts):
    coords = ";".join(f"{lo},{la}" for _, la, lo in pts)
    url = f"https://routing.openstreetmap.de/routed-foot/route/v1/driving/{coords}?overview=full&geometries=geojson"
    r = requests.get(url, headers=UA, timeout=60)
    r.raise_for_status()
    j = r.json()["routes"][0]
    return j["distance"], [(c[1], c[0]) for c in j["geometry"]["coordinates"]]


def elevations(line, n=200):
    # resample n points evenly along line
    cum = [0]
    for i in range(1, len(line)):
        cum.append(cum[-1] + hav(line[i - 1], line[i]))
    total = cum[-1]
    pts = []
    j = 0
    for k in range(n):
        t = total * k / (n - 1)
        while j < len(cum) - 2 and cum[j + 1] < t:
            j += 1
        seg = cum[j + 1] - cum[j] or 1
        f = (t - cum[j]) / seg
        pts.append((line[j][0] + f * (line[j + 1][0] - line[j][0]), line[j][1] + f * (line[j + 1][1] - line[j][1]), t))
    els = []
    for s in range(0, n, 100):
        chunk = pts[s:s + 100]
        loc = "|".join(f"{p[0]:.5f},{p[1]:.5f}" for p in chunk)
        r = requests.get(f"https://api.opentopodata.org/v1/eudem25m?locations={loc}", headers=UA, timeout=60)
        r.raise_for_status()
        els += [res["elevation"] or 0 for res in r.json()["results"]]
        time.sleep(1.1)
    climb = sum(max(0, els[i] - els[i - 1]) for i in range(1, len(els)))
    profile = [[round(p[2] / 1000, 2), round(e)] for p, e in zip(pts, els)]
    return climb, max(els), profile


out = {}
for k, pts in WALKS.items():
    d, line = route(pts)
    time.sleep(1.1)
    climb, top, prof = elevations(line)
    # thin geometry for the map
    step = max(1, len(line) // 400)
    out[k] = {
        "stops": [{"name": n, "lat": la, "lon": lo} for n, la, lo in pts],
        "km": round(d / 1000, 1),
        "climb_m": round(climb),
        "top_m": round(top),
        "line": [[round(a, 5), round(b, 5)] for a, b in line[::step]] + [[round(line[-1][0], 5), round(line[-1][1], 5)]],
        "profile": prof,
    }
    print(k, out[k]["km"], "km", out[k]["climb_m"], "m climb", out[k]["top_m"], "m top")

with open(os.path.join(OUT, "walks.json"), "w") as f:
    json.dump(out, f)
