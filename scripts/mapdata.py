import json
from shapely.geometry import shape, box, mapping
from shapely.ops import unary_union
def rnd(o,n=5):
    if isinstance(o, float): return round(o, n)
    if isinstance(o, (list, tuple)): return [rnd(x,n) for x in o]
    if isinstance(o, dict): return {k: rnd(v,n) for k, v in o.items()}
    return o
B = box(-3.10, 43.18, -1.40, 43.62)
ne = shape(json.load(open('data/land.json'))['land'])
osm = shape(json.load(open('data/osmland.json')))
land = unary_union([ne.difference(B), osm])
L = json.load(open('data/land.json')); L['land'] = rnd(mapping(land))
json.dump(L, open('data/land2.json','w'), separators=(',',':'))
# inset: north Spain coast for Camino overview
src = json.load(open('dl/ne/land.geojson'))
IB = box(-9.6, 42.4, -1.0, 44.0)
g = unary_union([shape(f['geometry']).intersection(IB) for f in src['features'] if shape(f['geometry']).intersects(IB)]).simplify(0.02, preserve_topology=True)
json.dump(rnd(mapping(g),3), open('data/inset.json','w'), separators=(',',':'))
import os; print(os.path.getsize('data/land2.json'), os.path.getsize('data/inset.json'))
