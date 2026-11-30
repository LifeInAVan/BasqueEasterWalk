import json, sys, shapefile
from shapely.geometry import shape, box, mapping
from shapely.ops import unary_union
shp, out = sys.argv[1], sys.argv[2]
B = box(-3.10, 43.18, -1.40, 43.62)   # Bilbao to north of Biarritz
r = shapefile.Reader(shp)
geoms = []
for i, rec in enumerate(r.iterShapes()):
    x0, y0, x1, y1 = rec.bbox
    if x1 < B.bounds[0] or x0 > B.bounds[2] or y1 < B.bounds[1] or y0 > B.bounds[3]:
        continue
    g = shape(rec.__geo_interface__)
    if g.intersects(B):
        geoms.append(g.intersection(B))
L = unary_union(geoms).simplify(0.00025, preserve_topology=True)
def rnd(o):
    if isinstance(o, float): return round(o, 5)
    if isinstance(o, (list, tuple)): return [rnd(x) for x in o]
    if isinstance(o, dict): return {k: rnd(v) for k, v in o.items()}
    return o
d = json.load(open(out)) if False else {}
json.dump(rnd(mapping(L)), open(out, "w"), separators=(",", ":"))
print(len(geoms))
