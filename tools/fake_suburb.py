"""Synthetic Overpass JSON: a high-desert subdivision (arterials, curvy residential streets, cul-de-sacs,
house footprints with backyard pools, a park, a school, a strip mall with parking). For offline tests only."""
import json, math, random, sys
random.seed(7); lat0, lon0 = 34.6868, -118.1542
mLat, mLon = 110540, 111320 * math.cos(math.radians(lat0))
ll = lambda x, y: {'lat': lat0 - y / mLat, 'lon': lon0 + x / mLon}   # x east, y south, metres
els = []; wid = [1]
def way(tags, pts):
    wid[0] += 1; els.append({'type': 'way', 'id': wid[0], 'tags': tags, 'geometry': [ll(x, y) for x, y in pts]})
def rect(cx, cy, w, h, a):
    c, s = math.cos(a), math.sin(a); p = [(cx + c * dx - s * dy, cy + s * dx + c * dy) for dx, dy in ((-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2))]; return p + [p[0]]
way({'highway': 'primary', 'name': 'Avenue J'}, [(-300, -150), (300, -150)])
way({'highway': 'secondary', 'name': '20th St W'}, [(-120, -300), (-120, 300)])
way({'landuse': 'residential'}, [(-300, -140), (300, -140), (300, 300), (-300, 300), (-300, -140)])
streets = []
for k, y0 in enumerate(range(-90, 300, 75)):   # gently curving residential streets
    pts = [(x, y0 + 10 * math.sin(x / 70 + k)) for x in range(-110, 300, 20)]; streets.append(pts); way({'highway': 'residential'}, pts)
for x0 in (40, 180):                           # cross streets ending in cul-de-sacs
    way({'highway': 'residential'}, [(x0, -150), (x0 + 8, 40), (x0, 160)])
for pts in streets:
    for i in range(0, len(pts) - 1):
        x, y = pts[i]; nx, ny = pts[i + 1]; a = math.atan2(ny - y, nx - x)
        for side in (-1, 1):
            if random.random() < 0.15: continue
            cx, cy = x + 10 - math.sin(a) * side * 22, y + math.cos(a) * side * 22
            if abs(cx - 40) < 16 or abs(cx - 180) < 16 or cx > 290: continue
            way({'building': random.choice(['house', 'house', 'yes', 'detached'])}, rect(cx, cy, random.uniform(12, 16), random.uniform(10, 13), a))
            if random.random() < 0.35: way({'leisure': 'swimming_pool'}, rect(cx - math.sin(a) * side * 14, cy + math.cos(a) * side * 14, 7, 4, a))
way({'leisure': 'park', 'name': 'Mariposa Park'}, [(-290, -130), (-140, -130), (-140, -20), (-290, -20), (-290, -130)])
way({'leisure': 'pitch'}, rect(-215, -75, 60, 36, 0))
way({'amenity': 'school'}, [(-290, 0), (-140, 0), (-140, 140), (-290, 140), (-290, 0)])
way({'building': 'school'}, rect(-215, 60, 70, 30, 0))
way({'amenity': 'parking'}, [(-100, -290), (120, -290), (120, -170), (-100, -170), (-100, -290)])
way({'building': 'retail'}, rect(10, -270, 200, 30, 0))
way({'natural': 'scrub'}, [(150, -300), (300, -300), (300, -160), (150, -160), (150, -300)])
for i in range(12): els.append({'type': 'node', 'lat': ll(random.uniform(-280, -150), random.uniform(-120, -30))['lat'], 'lon': ll(random.uniform(-280, -150), 0)['lon'], 'tags': {'natural': 'tree'}})
json.dump({'elements': els}, open(sys.argv[1], 'w')); print(len(els), 'elements', sum('building' in e.get('tags', {}) for e in els), 'buildings')
