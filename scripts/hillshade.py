"""Sample EU-DEM on a grid via opentopodata and render a transparent hillshade PNG."""
import json, math, sys, time, requests
import numpy as np
from PIL import Image

out_png, out_json = sys.argv[1], sys.argv[2]
W0, S0, E0, N0 = -2.06, 43.27, -1.50, 43.50
NX, NY = 240, 110
UA = {"User-Agent": "trip-planner/1.0"}
lons = np.linspace(W0, E0, NX)
lats = np.linspace(N0, S0, NY)
pts = [(la, lo) for la in lats for lo in lons]
el = []
for i in range(0, len(pts), 100):
    chunk = pts[i:i + 100]
    loc = "|".join(f"{a:.5f},{b:.5f}" for a, b in chunk)
    for a in range(5):
        r = requests.get(f"https://api.opentopodata.org/v1/eudem25m?locations={loc}", headers=UA, timeout=60)
        if r.status_code == 200:
            break
        time.sleep(5 * (a + 1))
    r.raise_for_status()
    el += [x["elevation"] if x["elevation"] is not None else np.nan for x in r.json()["results"]]
    time.sleep(1.05)
Z = np.array(el, dtype=float).reshape(NY, NX)
sea = np.isnan(Z) | (Z <= 0)
Z = np.where(np.isnan(Z), 0, Z)
# cell size in metres
dx = (E0 - W0) / (NX - 1) * 111320 * math.cos(math.radians((N0 + S0) / 2))
dy = (N0 - S0) / (NY - 1) * 110540
gy, gx = np.gradient(Z, dy, dx)
slope = np.arctan(np.hypot(gx, gy) * 1.6)
aspect = np.arctan2(-gx, gy)
az, alt = math.radians(315), math.radians(40)
shade = np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - aspect)
shade = np.clip(shade, 0, 1)
# darkness alpha: shadows dark, lit slopes transparent
a = np.clip((0.82 - shade) / 0.55, 0, 1) * 210
a[sea] = 0
rgba = np.zeros((NY, NX, 4), dtype=np.uint8)
rgba[..., 0:3] = 30
rgba[..., 3] = a.astype(np.uint8)
img = Image.fromarray(rgba, "RGBA").resize((NX * 5, NY * 5), Image.BICUBIC)
img.save(out_png, optimize=True)
json.dump({"bounds": [[S0, W0], [N0, E0]], "max_m": float(Z.max())}, open(out_json, "w"))
print("max", Z.max(), "sea cells", int(sea.sum()))
