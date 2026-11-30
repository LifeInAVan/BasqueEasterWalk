import json, sys
from shapely.geometry import shape, box, mapping
src, cpath, out = sys.argv[1], sys.argv[2], sys.argv[3]
B = box(-3.4, 42.9, -0.3, 45.1)
land = json.load(open(src))
geoms = []
for f in land["features"]:
    g = shape(f["geometry"])
    if g.intersects(B):
        geoms.append(g.intersection(B).simplify(0.0008, preserve_topology=True))
from shapely.ops import unary_union
L = unary_union(geoms)
c = json.load(open(cpath))
border = None
for f in c["features"]:
    if f["properties"].get("ADM0_A3") in ("FRA", "ESP"):
        g = shape(f["geometry"]).intersection(B)
        border = g if border is None else border.intersection(g.buffer(0.0005)) if False else border
# France-Spain border = boundary shared
fr = [shape(f["geometry"]) for f in c["features"] if f["properties"].get("ADM0_A3") == "FRA"][0].intersection(B)
es = [shape(f["geometry"]) for f in c["features"] if f["properties"].get("ADM0_A3") == "ESP"][0].intersection(B)
bl = fr.boundary.intersection(es.buffer(0.01)).simplify(0.002)
def rnd(o):
    if isinstance(o, float): return round(o, 4)
    if isinstance(o, (list, tuple)): return [rnd(x) for x in o]
    if isinstance(o, dict): return {k: rnd(v) for k, v in o.items()}
    return o
json.dump({"land": rnd(mapping(L)), "border": rnd(mapping(bl))}, open(out, "w"), separators=(",", ":"))
