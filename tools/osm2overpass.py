"""Convert an .osm/.pbf extract into an Overpass 'out geom' JSON for a box around (lat, lon).
Usage: python3 -I osm2overpass.py <file> <lat> <lon> <half_m> <out.json>"""
import sys, json, math, osmium
f, lat0, lon0, half, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
dLat, dLon = half / 110540, half / (111320 * math.cos(math.radians(lat0)))
S, N, W, E = lat0 - dLat, lat0 + dLat, lon0 - dLon, lon0 + dLon
inb = lambda la, lo: S <= la <= N and W <= lo <= E
KEYS = ('highway', 'building', 'landuse', 'leisure', 'natural', 'amenity', 'waterway')
els = []
class H(osmium.SimpleHandler):
    def node(self, n):
        if n.tags.get('natural') == 'tree' and inb(n.location.lat, n.location.lon):
            els.append({'type': 'node', 'lat': n.location.lat, 'lon': n.location.lon, 'tags': dict(n.tags)})
    def way(self, w):
        if not any(k in w.tags for k in KEYS): return
        try: g = [{'lat': nd.location.lat, 'lon': nd.location.lon} for nd in w.nodes]
        except osmium.InvalidLocationError: return
        if not any(inb(p['lat'], p['lon']) for p in g): return
        els.append({'type': 'way', 'id': w.id, 'tags': dict(w.tags), 'geometry': g})
WG = {}
class G(osmium.SimpleHandler):
    def way(self, w):
        try: WG[w.id] = [{'lat': nd.location.lat, 'lon': nd.location.lon} for nd in w.nodes]
        except osmium.InvalidLocationError: pass
class Rel(osmium.SimpleHandler):
    def relation(self, r):
        t = dict(r.tags)
        if not (t.get('natural') in ('water', 'wood') or t.get('leisure') == 'park'): return
        mem = [{'type': 'way', 'role': m.role, 'geometry': WG[m.ref]} for m in r.members if m.type == 'w' and m.ref in WG]
        if not any(inb(p['lat'], p['lon']) for m in mem for p in m['geometry']): return
        els.append({'type': 'relation', 'tags': t, 'members': mem})
H().apply_file(f, locations=True)
G().apply_file(f, locations=True)
Rel().apply_file(f)
json.dump({'elements': els}, open(out, 'w'))
from collections import Counter
print(len(els), Counter(next((k for k in KEYS if k in e['tags']), 'tree') for e in els))
