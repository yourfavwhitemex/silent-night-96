import json, math
import os; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
M = json.load(open(ROOT + "/sprites/models.json"))
SQ = 0.75
def render(name, ang):
    m = M[name]; w, l, h = m["w"], m["l"], m["h"]
    strip = Image.open(ROOT + "/" + m["src"]).convert("RGBA")
    D = int(math.ceil(math.hypot(w, l))) + 4
    out = Image.new("RGBA", (D, int(D * SQ) + h + 4), (0, 0, 0, 0))
    px = strip.load(); op = out.load()
    c, s = math.cos(ang), math.sin(ang)
    for z in range(h):
        oy = out.size[1] - 2 - int(D * SQ / 2) - z
        for X in range(D):
            for Y in range(-int(D * SQ / 2) - 1, int(D * SQ / 2) + 2):
                # inverse map screen -> slice
                ux, uy = X - D / 2 + 0.5, Y / SQ
                sx = c * ux + s * uy + (w - 1) / 2
                sy = -s * ux + c * uy + (l - 1) / 2
                ix, iy = round(sx), round(sy)
                if 0 <= ix < w and 0 <= iy < l:
                    p = px[z * w + ix, iy]
                    if p[3] > 0:
                        yy = oy + Y
                        if 0 <= yy < out.size[1]:
                            op[X, yy] = p
    return out
names = [k for k in M]
angs = [0, math.pi / 4, math.pi / 2, math.pi * 1.25]
tiles = [[render(n, a) for a in angs] for n in names]
cw = max(t.size[0] for r in tiles for t in r) + 4
rh = [max(t.size[1] for t in r) + 4 for r in tiles]
sheet = Image.new("RGBA", (cw * len(angs), sum(rh)), (40, 48, 70, 255))
y = 0
for r, H in zip(tiles, rh):
    for i, t in enumerate(r):
        sheet.alpha_composite(t, (i * cw + 2, y + 2))
    y += H
sheet = sheet.resize((sheet.size[0] * 3, sheet.size[1] * 3), Image.NEAREST)
sheet.save(ROOT + "/check.png")
print(sheet.size)
