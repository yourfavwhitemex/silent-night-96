"""Turn the uploaded 8-direction Santa pack into game atlases.
Usage: python3 -I pack_sleigh.py <pack_dir> <out_dir>
Outputs santa_team.png + santa_team.json, deer_rear.png + deer_rear.json.
Sizes are in HD pixels (2 per logical game pixel)."""
import sys, json
from pathlib import Path
from PIL import Image, ImageFilter
import numpy as np

src, out = Path(sys.argv[1]), Path(sys.argv[2])
DIRS = ['north', 'northeast', 'east', 'southeast', 'south', 'southwest', 'west', 'northwest']
K = int(sys.argv[3]) if len(sys.argv) > 3 else 2   # real pixels per game pixel
SUF = '' if K == 2 else str(K)
S = 0.30 * K / 2 * 1.12       # source px -> real px
OUTLINE = (11, 10, 20, 255)

def clean(im, scale):
    im = im.convert('RGBA')
    w, h = im.size
    sm = im.resize((max(1, round(w * scale)), max(1, round(h * scale))), Image.LANCZOS)
    a = np.array(sm)
    alpha = a[..., 3]
    solid = alpha >= 120
    a[..., 3] = np.where(solid, 255, 0)
    # 1px dark outline (4-neighbour) to match the stacked sprites
    pad = np.pad(solid, 1)
    ring = (pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:]) & ~solid
    a[ring] = OUTLINE
    return Image.fromarray(a)

def union_bbox(ims):
    xs0, ys0, xs1, ys1 = 1e9, 1e9, -1, -1
    for im in ims:
        al = np.array(im)[..., 3]
        ys, xs = np.where(al >= 120)
        xs0, ys0, xs1, ys1 = min(xs0, xs.min()), min(ys0, ys.min()), max(xs1, xs.max()), max(ys1, ys.max())
    return int(xs0), int(ys0), int(xs1) + 1, int(ys1) + 1

frames, meta = [], {}
for d in DIRS:
    raw = [Image.open(src / '02_directional_frames' / d / f'fly_0{i}.png') for i in range(1, 5)]
    sc = S * (421 / 644 if d == 'south' else 1.0)   # south sheet is drawn larger
    x0, y0, x1, y1 = union_bbox(raw)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    pad = 6
    box = (x0 - pad, y0 - pad, x1 + pad, y1 + pad)
    cl = [clean(r.crop(box), sc) for r in raw]
    meta[d] = {'w': cl[0].width, 'h': cl[0].height, 'ax': (cx - box[0]) * sc, 'ay': (cy - box[1]) * sc, 'frames': []}
    frames.append((d, cl))

# pack: one row per direction
W = sum(0 for _ in [])
rowH = [max(c.height for c in cl) for _, cl in frames]
colW = max(sum(c.width for c in cl) + 4 for _, cl in frames)
atlas = Image.new('RGBA', (colW, sum(rowH) + 2 * len(rowH)), (0, 0, 0, 0))
y = 0
for (d, cl), rh in zip(frames, rowH):
    x = 0
    for c in cl:
        atlas.paste(c, (x, y))
        meta[d]['frames'].append([x, y])
        x += c.width + 1
    y += rh + 2
atlas.save(out / f'santa_team{SUF}.png')
(out / f'santa_team{SUF}.json').write_text(json.dumps({'k': K, 'dirs': DIRS, 'meta': meta}))

# rear-view reindeer for the cockpit: top row of the 4x2 sheet
sheet = Image.open(src / '04_character_sheets' / 'reindeer_rear_flying.png').convert('RGBA')
cw, ch = sheet.width // 4, sheet.height // 2
cells = [sheet.crop((i * cw, 0, (i + 1) * cw, ch)) for i in range(4)]
x0, y0, x1, y1 = union_bbox(cells)
bot = []
for c in cells:  # bottom-align each frame (legs) — keep union crop so the bob reads
    bot.append(c.crop((x0 - 4, y0 - 4, x1 + 4, y1 + 4)))
ds = 32 * K / (y1 - y0 + 8)    # 32 game px tall
dl = [clean(c, ds) for c in bot]
dw, dh = dl[0].width, dl[0].height
da = Image.new('RGBA', (dw * 4 + 3, dh), (0, 0, 0, 0))
for i, c in enumerate(dl):
    da.paste(c, (i * (dw + 1), 0))
da.save(out / f'deer_rear{SUF}.png')
(out / f'deer_rear{SUF}.json').write_text(json.dumps({'k': K, 'w': dw, 'h': dh, 'n': 4}))
print(json.dumps({d: (m['w'], m['h']) for d, m in meta.items()}), 'deer', dw, dh, 'atlas', atlas.size)
