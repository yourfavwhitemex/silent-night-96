"""SILENT NIGHT '96 - builds the world map Santa flies across.
  python3 tools/world_map.py <natural-earth-vector folder> <kgcpy folder>
Coasts, lakes, rivers, borders, mountain ranges, ice and cities: Natural Earth (public domain).
Climate zones: Koeppen-Geiger map after Rubel et al. 2016, from the kgcpy package.
Writes geo/world.png  R = how much of the cell is land, G = climate class * 16, B = how mountainous (on water: distance to shore)
       geo/world.json rivers, borders and cities in map pixels (20 px per degree, Mercator)"""
import json, math, sys, csv
from pathlib import Path
import numpy as np, cv2
from shapely.geometry import shape, LineString
cv2.setNumThreads(2)
NE, KG = Path(sys.argv[1]) / 'geojson', Path(sys.argv[2]); OUT = Path(__file__).resolve().parent.parent / 'geo'; OUT.mkdir(exist_ok=True)
PPD, TOP, BOT = 20, 84.0, -60.0            # map px per degree of longitude, latitude range
my = lambda la: math.degrees(math.asinh(math.tan(math.radians(la))))
Y0 = my(TOP); H = int((Y0 - my(BOT)) * PPD) // 2 * 2; W = 360 * PPD
RW, RH = W // 2, H // 2                    # the raster is half that size
XY = lambda lo, la: ((lo + 180) * PPD, (Y0 - my(max(-89, min(89, la)))) * PPD)
load = lambda n: json.load(open(NE / f'ne_{n}.geojson'))['features']
S = 4                                      # supersampling for soft coast edges
def rings(g):
    if g is None: return
    for poly in ([g['coordinates']] if g['type'] == 'Polygon' else g['coordinates'] if g['type'] == 'MultiPolygon' else []): yield poly
def fill(img, feats, v, keep=lambda p: True):
    k = S / 2 * 16
    for f in feats:
        if not keep(f['properties']): continue
        for poly in rings(f['geometry']):
            pts = [np.array([[x * k, y * k] for x, y in (XY(*c[:2]) for c in r)], np.int32) for r in poly]
            cv2.fillPoly(img, pts, v, cv2.LINE_8, 4)
big = np.zeros((RH * S, RW * S), np.uint8)
fill(big, load('10m_land'), 255); fill(big, load('10m_minor_islands'), 255)
fill(big, load('10m_lakes'), 0, lambda p: (p.get('scalerank') or 0) <= 6)
land = cv2.resize(big, (RW, RH), interpolation=cv2.INTER_AREA)
# mountains: range polygons, softened so peaks thin out at the edges
m = np.zeros((RH * S, RW * S), np.uint8)
fill(m, load('10m_geography_regions_polys'), 255, lambda p: (p.get('FEATURECLA') or p.get('featurecla')) == 'Range/mtn')
mt = cv2.GaussianBlur(cv2.resize(m, (RW, RH), interpolation=cv2.INTER_AREA), (0, 0), 3)
ic = np.zeros((RH * S, RW * S), np.uint8); fill(ic, load('10m_glaciated_areas'), 255); ice = cv2.resize(ic, (RW, RH), interpolation=cv2.INTER_AREA)
# climate
kg = cv2.imread(str(KG / 'kgcpy/kmz_int_reshape.png'), cv2.IMREAD_UNCHANGED); print('kg', kg.shape, kg.dtype)
if kg.ndim == 3: kg = kg[..., 0]
names = {int(r[0]): r[1] for r in csv.reader(open(KG / 'kgcpy/kg_zoneNum.csv')) if r[0].strip().isdigit()}; print(names)
def cls(n):
    if n in ('Af', 'Am'): return 1
    if n in ('Aw', 'As'): return 2
    if n == 'BWh': return 3
    if n == 'BWk': return 4
    if n in ('BSh', 'BSk'): return 5
    if n.startswith('Cs'): return 6
    if n.startswith('C'): return 7
    if n in ('Dfa', 'Dfb', 'Dwa', 'Dwb', 'Dsa', 'Dsb'): return 8
    if n.startswith('D'): return 9
    if n == 'ET': return 10
    if n == 'EF': return 11
    return 0
lut = np.zeros(256, np.uint8)
for k, v in names.items(): lut[k] = cls(v)
kc = lut[kg]; kh, kw = kc.shape
ys = np.array([math.degrees(math.atan(math.sinh(math.radians(Y0 - (j + .5) * 2 / PPD)))) for j in range(RH)])
r = np.clip(((90 - ys) / 180 * kh).astype(int), 0, kh - 1); c = ((np.arange(RW) + .5) / RW * kw).astype(int)
bio = kc[r][:, c]
for _ in range(60):                        # carry climate out over coasts the climate map misses
    hole = bio == 0
    if not (hole & (land > 0)).any(): break
    d = cv2.dilate(bio, np.ones((3, 3), np.uint8)); bio = np.where(hole, d, bio)
alp = ((bio == 10) | (bio == 11)) & (np.abs(ys)[:, None] < 57)
mt = np.maximum(mt, cv2.GaussianBlur((alp * 255).astype(np.uint8), (0, 0), 2))
bio[(ice > 110) & (np.abs(ys)[:, None] > 57)] = 11
wet = land == 0; far = cv2.erode(wet.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0; bio[far] = 0; mt[wet] = 0   # open sea compresses to nothing
mt = (mt // 16) * 16
sea = land < 128; ds = cv2.distanceTransform(np.hstack([sea[:, -40:], sea, sea[:, :40]]).astype(np.uint8), cv2.DIST_L2, 5)[:, 40:-40]
mt = np.where(sea, np.minimum(15, np.round(ds)).astype(np.uint8) * 16, mt)      # over water, B holds the distance to shore instead
cv2.imwrite(str(OUT / 'world.png'), np.dstack([mt, bio * 16, land]), [cv2.IMWRITE_PNG_COMPRESSION, 9, cv2.IMWRITE_PNG_STRATEGY, 0])
# lines, delta-coded
def lines(feats, tol, keep=lambda p: True, minlen=0, tag=None):
    out = []
    for f in feats:
        if not keep(f['properties']) or not f['geometry']: continue
        g = shape(f['geometry'])
        for ln in (g.geoms if hasattr(g, 'geoms') else [g]):
            q = LineString([XY(*c[:2]) for c in ln.coords]).simplify(tol)
            if q.length < minlen: continue
            p = [(round(x), round(y)) for x, y in q.coords if -5 < y < H + 5]
            if len(p) < 2: continue
            a = [*p[0]]
            for (x0, y0), (x1, y1) in zip(p, p[1:]):
                if (x0, y0) != (x1, y1): a += [x1 - x0, y1 - y0]
            if len(a) > 2: out.append([tag(f['properties'])] + a if tag else a)
    return out
riv = lines(load('10m_rivers_lake_centerlines'), .7, lambda p: (p.get('scalerank') or 9) <= 7 and p.get('featurecla') != 'Lake Centerline', 14, lambda p: 1 if (p.get('scalerank') or 9) <= 4 else 0)
bor = lines(load('50m_admin_0_boundary_lines_land'), .6)
sta = lines(load('50m_admin_1_states_provinces_lines'), .6)
NAMES = {'KOBENHAVN': 'COPENHAGEN', 'RANGOON': 'YANGON', 'KIEV': 'KYIV', 'GUATEMALA': 'GUATEMALA CITY', 'NDJAMENA': "N'DJAMENA", 'TEL AVIV-YAFO': 'TEL AVIV'}
COUNTRY = {'CONGO (KINSHASA)': 'DR CONGO', 'CONGO (BRAZZAVILLE)': 'CONGO', 'GUINEA BISSAU': 'GUINEA-BISSAU', **{k: '' for k in ('TAIWAN', 'KOSOVO', 'SOMALILAND', 'WESTERN SAHARA', 'ISRAEL', 'PALESTINE', 'NORTHERN CYPRUS')}}  # '' = just show the town's name
cit = []
for f in load('10m_populated_places_simple'):
    p = f['properties']; la, lo = p['latitude'], p['longitude']
    cap = p['featurecla'] == 'Admin-0 capital'; pop = p['pop_max'] or 0
    if not (BOT + 3 < la < TOP - 3) or not (cap or p['scalerank'] <= 5): continue
    x, y = XY(lo, la); n = p['nameascii'].upper().replace('`', "'")
    n = NAMES.get(n, n); co = p['adm0name'].upper(); co = COUNTRY.get(co, co)
    if any(ch not in "ABCDEFGHIJKLMNOPQRSTUVWXYZ .-'" for ch in n): continue
    cit.append([n, round(x), round(y), 3 if pop > 4e6 else 2 if pop > 1e6 else 1, int(cap), co if cap else '', pop])
cit.sort(key=lambda c: -c[6]); keep = []
for c in cit:                              # no two on top of each other
    if all(abs(c[1] - k[1]) + abs(c[2] - k[2]) > (16 if c[4] else 26) for k in keep): keep.append(c)
json.dump({'ppd': PPD, 'w': W, 'h': H, 'top': TOP, 'rivers': riv, 'borders': bor, 'states': sta, 'cities': [c[:6] for c in keep]}, open(OUT / 'world.json', 'w'), separators=(',', ':'))
print(W, H, 'rivers', len(riv), 'borders', len(bor), 'states', len(sta), 'cities', len(keep), [(p.name, p.stat().st_size // 1000) for p in OUT.iterdir()])
cv2.imwrite('/home/claude/ref/world_chk.png', cv2.resize(cv2.applyColorMap(np.where(land > 127, bio * 20, 0).astype(np.uint8), cv2.COLORMAP_TURBO) // 2 + mt[..., None] // 2, (1800, 1222), interpolation=cv2.INTER_AREA))
