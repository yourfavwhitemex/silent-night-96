"""Pack the Santa flight + loop-the-loop animations into game atlases.
Usage: python3 -I pack_anims.py <pack_dir> <sprites_dir> <2|3>
fly  = normal_flight_loop (8 frames, loops)        -> overhead flight, heading up the screen
loop = rear_view_loop_the_loop (12 frames, once)    -> the LOOP dodge in the overhead view
side = side_view_loop_the_loop (12 frames, once)    -> side-on scenes (ending flyby, title globe)
Frames keep their place inside the animation (shared crop per animation) so the motion survives;
the loop's pivot is set so its first frame sits exactly on the flight pose."""
import sys, json
from pathlib import Path
from PIL import Image
import numpy as np

src, out, K = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 2
SUF = '' if K == 2 else str(K)
S_FLY = 0.30 * K / 2 * 1.12            # same scale as the 8-direction team (north frames)
OUTLINE = (11, 10, 20, 255)

def frames(name):
    return [Image.open(p).convert('RGBA') for p in sorted((src / 'frames' / name).glob('*.png'))]

def bbox(im):
    a = np.array(im)[..., 3]; ys, xs = np.where(a >= 120)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1

def union(ims):
    bs = [bbox(i) for i in ims]
    return min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs)

def clean(im, scale):
    w, h = im.size
    sm = im.resize((max(1, round(w * scale)), max(1, round(h * scale))), Image.LANCZOS)
    a = np.array(sm); solid = a[..., 3] >= 120
    a[..., 3] = np.where(solid, 255, 0)
    pad = np.pad(solid, 1)
    ring = (pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:]) & ~solid
    a[ring] = OUTLINE
    return Image.fromarray(a)

fly = frames('normal_flight_loop'); loop = frames('rear_view_loop_the_loop'); side = frames('side_view_loop_the_loop')
fb, lb0 = bbox(fly[0]), bbox(loop[0])
S_LOOP = S_FLY * (fb[2] - fb[0]) / (lb0[2] - lb0[0])      # match the sleigh's width on the first loop frame
S_SIDE = S_LOOP

anims, cells = {}, []
def add(name, ims, scale, pivot):
    x0, y0, x1, y1 = union(ims); pad = 6
    box = (x0 - pad, y0 - pad, x1 + pad, y1 + pad)
    cl = [clean(i.crop(box), scale) for i in ims]
    anims[name] = {'w': cl[0].width, 'h': cl[0].height, 'ax': (pivot[0] - box[0]) * scale, 'ay': (pivot[1] - box[1]) * scale, 'n': len(cl), 'frames': []}
    cells.append((name, cl))

fu = union(fly)
add('fly', fly, S_FLY, ((fu[0] + fu[2]) / 2, (fu[1] + fu[3]) / 2))
# loop pivot: the point in the loop cell that lines frame 1 up with the flight pose's centre
fc = ((fb[0] + fb[2]) / 2 - (fu[0] + fu[2]) / 2, (fb[1] + fb[3]) / 2 - (fu[1] + fu[3]) / 2)   # fly frame-1 centre offset from fly pivot (src px)
k = S_FLY / S_LOOP
add('loop', loop, S_LOOP, ((lb0[0] + lb0[2]) / 2 - fc[0] * k, (lb0[1] + lb0[3]) / 2 - fc[1] * k))
cw, ch = side[0].size
add('side', side, S_SIDE, (cw / 2, ch / 2))

W = max(sum(c.width + 1 for c in cl) for _, cl in cells); Hh = sum(cl[0].height + 2 for _, cl in cells)
atlas = Image.new('RGBA', (W, Hh), (0, 0, 0, 0)); y = 0
for name, cl in cells:
    x = 0
    for c in cl: atlas.paste(c, (x, y)); anims[name]['frames'].append([x, y]); x += c.width + 1
    y += cl[0].height + 2
atlas.save(out / f'santa_anim{SUF}.png')
(out / f'santa_anim{SUF}.json').write_text(json.dumps({'k': K, 'fps': 12, 'anims': anims}))
print(K, {n: (a['w'], a['h'], a['n']) for n, a in anims.items()}, atlas.size)
