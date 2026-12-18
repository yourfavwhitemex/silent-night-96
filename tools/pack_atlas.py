"""Pack every sprite-stack strip (models.json src + emi) into a few big atlases, so the game
downloads 2-3 images instead of ~190. Usage: python3 -I pack_atlas.py <sprites_dir>
Writes atlas_N.png and atlas.json {name: [atlas, x, y]} (emissive strips as name + '_e')."""
import sys, json
from pathlib import Path
from PIL import Image

root = Path(sys.argv[1]); game = root.parent
M = json.loads((root / 'models.json').read_text())
items = []
for k, m in M.items():
    for key, suf in (('src', ''), ('emi', '_e')):
        if m.get(key):
            im = Image.open(game / m[key]).convert('RGBA'); items.append((k + suf, im))
items.sort(key=lambda t: (-t[1].height, -t[1].width))
MAXW, MAXH, PAD = 4096, 4096, 1
atlases, placed = [], {}
cur = None
def new():
    a = {'shelves': [], 'y': 0, 'w': 0}; atlases.append(a); return a
cur = new()
for name, im in items:
    w, h = im.width + PAD, im.height + PAD
    spot = None
    for a_i, a in enumerate(atlases):
        for sh in a['shelves']:
            if sh['h'] >= h and sh['x'] + w <= MAXW: spot = (a_i, sh); break
        if spot: break
        if a['y'] + h <= MAXH: sh = {'y': a['y'], 'h': h, 'x': 0, 'items': []}; a['shelves'].append(sh); a['y'] += h; spot = (a_i, sh); break
    if not spot:
        a = new(); sh = {'y': 0, 'h': h, 'x': 0, 'items': []}; a['shelves'].append(sh); a['y'] = h; spot = (len(atlases) - 1, sh)
    a_i, sh = spot
    sh['items'].append((name, im, sh['x'])); placed[name] = [a_i, sh['x'], sh['y']]; sh['x'] += w
    atlases[a_i]['w'] = max(atlases[a_i]['w'], sh['x'])
for i, a in enumerate(atlases):
    img = Image.new('RGBA', (a['w'], a['y']), (0, 0, 0, 0))
    for sh in a['shelves']:
        for name, im, x in sh['items']: img.paste(im, (x, sh['y']))
    img.save(root / f'atlas_{i}.png')
    print(f'atlas_{i}.png', img.size)
(root / 'atlas.json').write_text(json.dumps({'n': len(atlases), 'at': placed}, separators=(',', ':')))
print(len(placed), 'strips packed')
