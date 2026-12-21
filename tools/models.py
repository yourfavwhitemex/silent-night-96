"""SILENT NIGHT '96 - sprite-stack models, sculpted with the sprite-stacking skill's VoxelVolume
(github.com/danielwh2/sprite-stacking, MIT, Daniel White). Front of every model = +y (down in a slice).
Exports full, centred volumes (no trimming) so every stack spins about its middle."""
import sys, json, math
from pathlib import Path
import numpy as np
from PIL import Image

import os
sys.path.insert(0, os.environ.get("SPRITE_STACKING", "../sprite-stacking/skills/sprite-stacking/scripts"))
from articulate import VoxelVolume, MAT_GLASS, MAT_CHROME  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "sprites"; OUT.mkdir(parents=True, exist_ok=True)
META = {}

# '90s night palette
RED = (196, 36, 44); RED_D = (128, 20, 36); GOLD = (232, 180, 56); GOLD_D = (168, 110, 30)
WHITE = (236, 240, 248); SNOW = (222, 232, 246); SNOW_D = (170, 186, 214)
SKIN = (238, 176, 140); BLACK = (30, 26, 34); BROWN = (122, 76, 44); BROWN_D = (84, 50, 30)
TAN = (196, 158, 108); GREEN = (40, 120, 72); GREEN_D = (22, 74, 52); PINE = (30, 92, 64)
OLIVE = (92, 98, 70); OLIVE_D = (62, 66, 50); STEEL = (118, 126, 140); STEEL_D = (72, 78, 92)
GREY = (150, 156, 168); WIN = (255, 214, 110); FIRE = (255, 150, 40); BRICK = (150, 64, 50)
GLASS = (90, 170, 220)


def export(vol: VoxelVolume, name: str, extra=None, shade=True):
    if shade:
        vol.shade_surface()
    rgba = vol.to_rgba_volume()  # [H, L, W, 4]
    strip = np.concatenate(list(rgba), axis=1)
    Image.fromarray(strip).save(OUT / f"{name}.png")
    m = {"w": vol.W, "l": vol.L, "h": vol.H, "src": f"sprites/{name}.png"}
    if (vol.occ & vol.emi).any():
        emi = np.zeros_like(rgba)
        emi[..., 3] = rgba[..., 3]
        mk = vol.occ & vol.emi
        emi[mk, :3] = vol.rgb[mk]  # emissive keep colour, rest black (occludes in additive pass)
        Image.fromarray(np.concatenate(list(emi), axis=1)).save(OUT / f"{name}_e.png")
        m["emi"] = f"sprites/{name}_e.png"
    if extra:
        m.update(extra)
    META[name] = m


# ---------------- Santa's sleigh + reindeer team ----------------
def reindeer(v, cx, cy, rudolph=False, ph=0):
    z0 = 4
    sw = [0, 2, 0, -2][ph]; bob = [0, 1, 0, -1][ph]  # gallop: legs swing fore/aft
    v.ellipsoid(cx, cy, z0 + 3, 2.0, 4.2, 2.2, BROWN)              # body
    v.ellipsoid(cx, cy - 3, z0 + 3.4, 1.8, 1.4, 1.6, TAN)          # rump patch
    for dx in (-1.2, 1.2):                                         # legs, galloping through the air
        v.box(cx + dx - 0.5, cx + dx + 0.5, cy + 1 + sw * 1.5, cy + 3 + sw * 1.5, z0 - (1 if sw else 0), z0 + 1, BROWN_D)
        v.box(cx + dx - 0.5, cx + dx + 0.5, cy - 4 - sw * 1.5, cy - 2 - sw * 1.5, z0 - (1 if sw else 0), z0 + 1, BROWN_D)
    v.box(cx - 1, cx + 1, cy + 3, cy + 5, z0 + 4, z0 + 7, BROWN)    # neck
    z0 += bob * 0.6
    v.ellipsoid(cx, cy + 6, z0 + 7.5, 1.6, 2.2, 1.6, BROWN)        # head
    v.box(cx - 1, cx + 1, cy + 7, cy + 8.6, z0 + 6, z0 + 7, TAN)   # muzzle
    if rudolph:
        v.box(cx - 1, cx + 1, cy + 8.6, cy + 9.6, z0 + 6, z0 + 8, (255, 40, 40), emissive=True)
    for sx in (-1, 1):                                             # antlers, 2px wide
        v.box(cx + sx * 1.5 - 0.5, cx + sx * 1.5 + 0.5, cy + 5, cy + 6, z0 + 9, z0 + 12, TAN)
        v.box(cx + sx * 2.5 - 0.5, cx + sx * 2.5 + 0.5, cy + 4, cy + 6, z0 + 12, z0 + 13, TAN)
    # harness strap (gold bells)
    v.box(cx - 2, cx + 2, cy + 2, cy + 3, z0 + 4, z0 + 5, RED_D)
    v.box(cx - 0.5, cx + 0.5, cy + 3, cy + 3.6, z0 + 3, z0 + 3.6, GOLD)


def sleigh(ph=0, name='sleigh'):
    v = VoxelVolume(24, 56, 22)
    cx = 11.5
    # runners
    for x in (4, 19):
        v.box(x, x + 1, 2, 22, 0, 1, GOLD, material=MAT_CHROME)
        v.box(x, x + 1, 22, 24, 1, 4, GOLD, material=MAT_CHROME)
        v.box(x, x + 1, 23, 24, 4, 6, GOLD, material=MAT_CHROME)
        for y in (6, 16):
            v.box(x, x + 1, y, y + 1, 2, 3, GOLD_D)
    # body
    v.box(3, 20, 2, 20, 3, 9, RED)
    v.box(5, 18, 4, 18, 6, 9, fill=False)
    v.box(3, 20, 18, 22, 3, 12, RED)            # tall curled front
    v.box(4, 19, 21, 22, 12, 13, RED_D)
    v.box(3, 20, 2, 20, 5, 5, GOLD)             # trim stripe
    v.box(3, 20, 18, 22, 10, 10, GOLD)
    v.box(3, 20, 1, 3, 3, 10, RED_D)            # back rest
    # sack of presents (back)
    v.ellipsoid(cx, 6, 11, 4.5, 3.5, 4.5, BROWN)
    v.box(cx - 1, cx + 1, 5, 7, 15, 16, BROWN_D)
    v.box(6, 9, 8, 11, 8, 12, GREEN)
    v.box(14, 17, 7, 10, 8, 13, (60, 100, 200))
    v.box(15, 16, 7, 10, 8, 13, GOLD)
    # Santa
    v.ellipsoid(cx, 13, 11, 4.2, 3.4, 4.2, RED)
    v.box(cx - 4, cx + 4, 11, 16, 10, 10, BLACK)  # belt
    v.box(cx - 1, cx + 1, 16, 16.6, 10, 10, GOLD)
    v.ellipsoid(cx, 14, 16, 2.6, 2.4, 2.4, SKIN)  # head
    v.ellipsoid(cx, 15.6, 14.6, 2.6, 1.6, 2.4, WHITE)  # beard
    v.box(cx - 3, cx + 3, 12, 16, 17, 18, WHITE)  # hat brim
    v.box(cx - 2, cx + 2, 12, 15, 18, 19, RED)
    v.box(cx - 1, cx + 1, 11, 13, 19, 20, RED)
    v.box(cx - 1, cx + 1, 9, 11, 19, 21, WHITE)   # pompom
    # arms holding reins
    for sx in (-1, 1):
        v.box(cx + sx * 4 - 1, cx + sx * 4 + 1, 13, 18, 10, 12, RED)
        v.box(cx + sx * 3 - 1, cx + sx * 3 + 1, 18, 19, 10, 11, BLACK)
    # harness pole
    v.box(cx - 0.5, cx + 0.5, 22, 46, 4, 5, BROWN_D)
    reindeer(v, cx - 4, 31, ph=ph)
    reindeer(v, cx + 4, 31, ph=(ph + 2) % 4)
    reindeer(v, cx, 45, rudolph=True, ph=(ph + 1) % 4)
    export(v, name)


# ---------------- house with chimney ----------------
def house(name, wall, trim, roof_edge, roof_top=SNOW, lights=False, logs=False):
    W = L = 32
    v = VoxelVolume(W, L, 26)
    x0, x1, y0, y1 = 5, 26, 6, 25
    v.box(x0, x1, y0, y1, 0, 11, wall)
    v.box(x0, x1, y0, y1, 0, 0, trim)
    if logs:
        for z in range(1, 12, 2):
            v.box(x0, x1, y0, y1, z, z, trim)
    # windows (emissive) + door on front (+y) and sides
    for wx in (8, 21):
        v.box(wx, wx + 2, y1, y1, 5, 8, WIN, emissive=True)
        v.box(wx, wx + 2, y0, y0, 5, 8, WIN, emissive=True)
    v.box(14.5, 16.5, y1, y1, 0, 6, BROWN_D)
    for wy in (10, 19):
        v.box(x0, x0, wy, wy + 2, 5, 8, WIN, emissive=True)
        v.box(x1, x1, wy, wy + 2, 5, 8, WIN, emissive=True)
    v.box(14, 17, y1 + 1, y1 + 2, 0, 0, SNOW_D)  # step
    # gable roof along x, snow on top
    for k in range(11):
        z = 12 + k
        ya, yb = y0 - 2 + k, y1 + 2 - k
        if ya > yb:
            break
        v.box(x0 - 2, x1 + 2, ya, yb, z, z, roof_top if k > 0 else roof_edge)
        v.box(x0 - 2, x0 - 2, ya, yb, z, z, roof_edge)
        v.box(x1 + 2, x1 + 2, ya, yb, z, z, roof_edge)
    v.box(x0 - 2, x1 + 2, 6, 25, 12, 12, roof_edge)
    # chimney on a flat ridge strip
    cxa, cya = 20, 11
    v.box(cxa, cxa + 3, cya, cya + 3, 12, 24, BRICK)
    v.box(cxa - 1, cxa + 4, cya - 1, cya + 4, 22, 22, roof_top if roof_top == SNOW else BRICK)
    v.box(cxa + 1, cxa + 2, cya + 1, cya + 2, 21, 24, fill=False)
    v.box(cxa + 1, cxa + 2, cya + 1, cya + 2, 18, 20, (255, 120, 40), emissive=True)  # fire glow inside
    if lights:  # string lights along both eaves
        cols = [(255, 60, 60), (60, 255, 110), (80, 140, 255), (255, 210, 60)]
        for i, x in enumerate(range(x0 - 2, x1 + 3, 2)):
            for yy in (y0 - 2, y1 + 2):
                v.set(x, yy, 12, cols[(i + (yy > 20)) % 4], emissive=True)
    # wreath on door side
    v.box(15, 16, y1 + 1, y1 + 1, 7, 8, GREEN)
    export(v, name, {"chim": [cxa + 2 - W / 2, cya + 2 - L / 2], "target": True})


# ---------------- apartment block (bomb-damaged) ----------------
def apartment():
    v = VoxelVolume(36, 30, 40)
    v.box(3, 32, 3, 26, 0, 34, (112, 106, 118))
    v.box(3, 32, 3, 26, 34, 35, SNOW)
    rng = np.random.default_rng(7)
    for z in range(4, 32, 6):
        for x in range(6, 30, 5):
            lit = rng.random() < 0.45
            col = WIN if lit else (40, 44, 60)
            v.box(x, x + 1, 26, 26, z, z + 2, col, emissive=lit)
            lit2 = rng.random() < 0.35
            v.box(x, x + 1, 3, 3, z, z + 2, WIN if lit2 else (40, 44, 60), emissive=lit2)
        for y in range(7, 24, 5):
            lit = rng.random() < 0.4
            v.box(3, 3, y, y + 1, z, z + 2, WIN if lit else (40, 44, 60), emissive=lit)
            v.box(32, 32, y, y + 1, z, z + 2, (40, 44, 60))
    v.ellipsoid(32, 4, 34, 9, 8, 10, fill=False)     # blown-out corner
    v.ellipsoid(31, 6, 26, 3, 3, 2, FIRE, emissive=True)
    v.box(26, 33, 2, 9, 0, 3, (90, 86, 96))            # rubble
    v.box(10, 13, 12, 15, 35, 37, STEEL_D)             # roof unit
    export(v, "apartment")


# ---------------- tank hull + turret ----------------
def tank():
    v = VoxelVolume(22, 30, 9)
    for x in (2, 16):
        v.box(x, x + 3, 2, 27, 0, 4, (52, 54, 58))
        for y in range(3, 27, 3):
            v.box(x, x + 3, y, y, 0, 0, (34, 36, 40))
    v.box(5, 16, 3, 26, 1, 5, (196, 204, 210))         # winter camo hull
    v.box(6, 11, 6, 12, 5, 5, (150, 158, 168))
    v.box(12, 15, 16, 22, 5, 5, (150, 158, 168))
    v.box(5, 16, 26, 27, 1, 3, (150, 158, 168))
    export(v, "tank")
    t = VoxelVolume(24, 40, 6)
    t.ellipsoid(12, 20, 1.5, 6, 7, 3.4, (200, 208, 214))
    t.box(11, 13, 26, 39, 2, 3, (120, 128, 136))
    t.box(10.5, 13.5, 38, 39, 1.5, 3.5, (90, 96, 104))
    t.box(9, 11, 16, 18, 4, 5, STEEL_D)
    export(t, "turret")


# ---------------- SAM launcher truck ----------------
def sam():
    v = VoxelVolume(22, 34, 16)
    for y in (6, 13, 24):
        for x in (3, 18):
            v.box(x, x + 1, y, y + 3, 0, 3, (36, 38, 42))
    v.box(4, 17, 3, 30, 2, 5, OLIVE)
    v.box(5, 16, 25, 31, 5, 10, OLIVE)                 # cab
    v.box(6, 15, 31, 31, 7, 9, GLASS, material=MAT_GLASS)
    v.box(6, 7, 31, 31, 5, 6, WIN, emissive=True)
    v.box(14, 15, 31, 31, 5, 6, WIN, emissive=True)
    # 4-tube rack tilted up toward the front
    for i, y in enumerate(range(5, 23, 2)):
        z = 6 + i // 1
        v.box(6, 15, y, y + 2, z, z + 3, OLIVE_D)
    for x in (7, 9, 12, 14):
        v.box(x, x + 1, 21, 22, 13, 14, (200, 60, 50))  # missile noses
    export(v, "sam")


# ---------------- flak gun emplacement ----------------
def flak():
    v = VoxelVolume(24, 24, 12)
    v.cyl_z(11.5, 11.5, 11, 0, 3, (150, 132, 96), r_in=8)  # sandbags
    for a in range(0, 360, 30):
        x = 11.5 + 9.5 * math.cos(math.radians(a)); y = 11.5 + 9.5 * math.sin(math.radians(a))
        v.box(x - 0.5, x + 0.5, y - 0.5, y + 0.5, 3, 3, SNOW)
    v.cyl_z(11.5, 11.5, 4, 0, 4, STEEL_D)
    v.box(9, 14, 9, 14, 4, 7, STEEL)
    for x in (9.5, 12.5):
        for k in range(8):
            v.box(x, x + 1, 14 + k, 15 + k, 6 + k // 2, 6 + k // 2 + 1, STEEL_D)
    export(v, "flak")


# ---------------- missile ----------------
def missile():
    v = VoxelVolume(8, 20, 8)
    v.cyl_y(3.5, 3.5, 1.6, 3, 16, WHITE)
    v.box(2.5, 4.5, 16, 18, 2.5, 4.5, (220, 50, 40))
    v.box(3, 4, 18, 19, 3, 4, (220, 50, 40))
    for (x0, x1, z0, z1) in ((0, 7, 3, 4), (3, 4, 0, 7)):
        v.box(x0, x1, 3, 6, z0, z1, STEEL)
    v.box(2.5, 4.5, 0, 2, 2.5, 4.5, FIRE, emissive=True)
    export(v, "missile")


# ---------------- jet ----------------
def jet():
    v = VoxelVolume(34, 40, 10)
    cx = 16.5
    v.cyl_y(cx, 4, 2.6, 4, 33, (126, 134, 150))
    v.box(cx - 1, cx + 1, 33, 37, 3, 5, (126, 134, 150))
    v.box(cx - 0.5, cx + 0.5, 37, 39, 3.5, 4.5, STEEL_D)
    v.ellipsoid(cx, 27, 6.4, 1.6, 4, 1.6, GLASS, material=MAT_GLASS)
    for k in range(17):  # swept delta wing
        y = 8 + k
        half = 15 - k * 0.8
        v.box(cx - half, cx + half, y, y, 3, 4, (110, 118, 134))
    for sx in (-1, 1):   # tail fins
        v.box(cx + sx * 4 - 0.5, cx + sx * 4 + 0.5, 4, 10, 5, 9, (96, 104, 120))
        v.box(cx + sx * 9 - 4, cx + sx * 9 + 4, 4, 7, 3, 4, (110, 118, 134))
    v.box(cx - 2, cx + 2, 2, 4, 3, 5, STEEL_D)
    v.box(cx - 1.5, cx + 1.5, 0, 2, 3, 5, FIRE, emissive=True)
    export(v, "jet")


# ---------------- pine tree + snowman + present ----------------
def pine():
    v = VoxelVolume(20, 20, 30)
    v.cyl_z(9.5, 9.5, 1.6, 0, 6, BROWN_D)
    for i, (r, z0, z1) in enumerate(((9, 4, 11), (7, 10, 17), (5, 16, 23), (3, 22, 27))):
        for z in range(z0, z1 + 1):
            rr = r * (1 - (z - z0) / (z1 - z0 + 2))
            v.cyl_z(9.5, 9.5, max(1.2, rr), z, z, PINE)
        v.cyl_z(9.5, 9.5, max(1.0, r * 0.45), z1 - 1, z1, SNOW)
    v.box(9, 10, 9, 10, 27, 29, SNOW)
    export(v, "pine")


def snowman():
    v = VoxelVolume(14, 14, 22)
    v.ellipsoid(6.5, 6.5, 4, 5, 5, 4.2, SNOW)
    v.ellipsoid(6.5, 6.5, 11, 3.8, 3.8, 3.2, SNOW)
    v.ellipsoid(6.5, 6.5, 16, 2.8, 2.8, 2.6, SNOW)
    v.box(4, 9, 4, 9, 18, 18, BLACK); v.box(5, 8, 5, 8, 19, 21, BLACK)
    v.box(6, 7, 9, 11, 15, 16, (240, 130, 40))
    v.box(4, 9, 9, 9, 13, 14, RED)
    export(v, "snowman")


def present(name, box, ribbon):
    v = VoxelVolume(8, 8, 8)
    v.box(1, 6, 1, 6, 0, 5, box)
    v.box(3, 4, 1, 6, 0, 5, ribbon); v.box(1, 6, 3, 4, 0, 5, ribbon)
    v.box(2, 5, 3, 4, 6, 6, ribbon); v.box(3, 4, 2, 5, 6, 7, ribbon)
    export(v, name)


def wreck():
    v = VoxelVolume(18, 26, 8)
    v.box(3, 14, 3, 22, 1, 4, (64, 56, 56))
    v.box(4, 13, 8, 17, 4, 7, (48, 44, 46))
    v.box(5, 12, 9, 12, 7, 7, (34, 32, 34))
    for (x, y) in ((2, 5), (14, 5), (2, 18), (14, 18)):
        v.box(x, x + 1, y, y + 2, 0, 2, BLACK)
    v.ellipsoid(8.5, 14, 6, 2.5, 3, 2, FIRE, emissive=True)
    export(v, "wreck")


sleigh()
for _ph in range(4): sleigh(_ph, f'sleigh_f{_ph}')
house("house_a", (186, 150, 112), (120, 90, 64), (128, 36, 40))
house("house_b", (112, 150, 184), (70, 96, 128), (60, 60, 80))
house("house_c", (150, 176, 120), (90, 112, 72), (110, 60, 40))
apartment(); tank(); sam(); flak(); missile(); jet(); pine(); snowman(); wreck()
present("gift_r", RED, GOLD); present("gift_g", GREEN, WHITE); present("gift_b", (60, 100, 210), (240, 200, 60))
def palm():
    v = VoxelVolume(26, 26, 34)
    for z in range(0, 26):  # gently curved trunk
        cx = 12.5 + math.sin(z / 9) * 2.2
        v.cyl_z(cx, 12.5, 1.5, z, z, (140, 100, 60) if z % 3 else (110, 76, 44))
    top = 12.5 + math.sin(25 / 9) * 2.2
    for a in range(0, 360, 45):
        for k in range(11):
            r = k * 1.05; x = top + math.cos(math.radians(a)) * r; y = 12.5 + math.sin(math.radians(a)) * r
            z = 27 - (k * k) * 0.07
            v.box(x - 1, x + 1, y - 1, y + 1, z, z + 1, (60, 150, 70) if k % 2 else (40, 120, 60))
    v.ellipsoid(top, 12.5, 26, 2, 2, 1.6, (110, 70, 40))
    export(v, "palm")


def broadleaf():
    v = VoxelVolume(22, 22, 26)
    v.cyl_z(10.5, 10.5, 1.8, 0, 10, BROWN_D)
    v.ellipsoid(10.5, 10.5, 15, 9.5, 9.5, 7, (40, 120, 56))
    v.ellipsoid(8, 9, 19, 6, 6, 4.5, (60, 150, 64))
    v.ellipsoid(13, 12, 18, 5, 5, 4, (48, 134, 60))
    export(v, "broadleaf")


def tower_neon():
    v = VoxelVolume(32, 28, 48)
    v.box(3, 28, 3, 24, 0, 44, (70, 70, 92))
    v.box(3, 28, 3, 24, 44, 45, (50, 50, 66))
    rng = np.random.default_rng(11)
    neon = [(255, 60, 170), (60, 230, 255), (255, 220, 60)]
    for z in range(4, 42, 5):
        for x in range(5, 27, 4):
            for y, side in ((24, 1), (3, 0)):
                lit = rng.random() < 0.55
                v.box(x, x + 1, y, y, z, z + 2, WIN if lit else (36, 38, 56), emissive=lit)
        for y in range(6, 22, 4):
            lit = rng.random() < 0.5
            v.box(3, 3, y, y + 1, z, z + 2, WIN if lit else (36, 38, 56), emissive=lit)
            v.box(28, 28, y, y + 1, z, z + 2, (36, 38, 56))
    for i, z in enumerate((12, 26, 38)):  # neon bands
        v.box(2, 29, 24, 25, z, z, neon[i], emissive=True)
        v.box(2, 2, 3, 25, z, z, neon[i], emissive=True)
    v.box(14, 17, 12, 15, 45, 47, (60, 64, 80))
    v.box(15, 16, 13, 14, 47, 47, (255, 40, 40), emissive=True)
    export(v, "tower_neon")


T = (176, 88, 58); T_D = (130, 60, 44)
house("eu_a", (226, 196, 104), (150, 120, 60), (70, 74, 96))
house("eu_b", (214, 146, 156), (150, 90, 100), (70, 74, 96))
house("eu_c", (112, 176, 164), (70, 120, 110), (70, 74, 96))
house("as_a", (206, 204, 200), (130, 130, 130), (50, 54, 70), roof_top=(78, 84, 104))
house("as_b", (176, 150, 128), (120, 100, 84), (50, 54, 70), roof_top=(78, 84, 104))
house("as_c", (150, 164, 176), (100, 110, 120), (50, 54, 70), roof_top=(78, 84, 104))
house("au_a", (236, 228, 208), (170, 160, 140), T_D, roof_top=T)
house("au_b", (190, 214, 230), (130, 150, 170), T_D, roof_top=T)
house("au_c", (232, 206, 160), (170, 140, 100), T_D, roof_top=T)
house("sa_a", (226, 134, 64), (160, 90, 40), T_D, roof_top=T)
house("sa_b", (160, 200, 86), (110, 140, 60), T_D, roof_top=T)
house("sa_c", (84, 136, 206), (60, 90, 150), T_D, roof_top=T)
house("na_a", (186, 150, 112), (120, 90, 64), (128, 36, 40), lights=True)
house("na_b", (200, 200, 206), (130, 130, 140), (60, 60, 80), lights=True)
house("na_c", (120, 150, 104), (80, 100, 70), (110, 60, 40), lights=True)
house("sb_a", (236, 214, 190), (170, 150, 130), T_D, roof_top=T, lights=True)
house("sb_b", (230, 180, 170), (170, 120, 110), T_D, roof_top=T, lights=True)
house("sb_c", (214, 224, 206), (150, 160, 140), T_D, roof_top=T, lights=True)
SH = (84, 80, 92); SH_D = (56, 52, 64)
house("us_a", (186, 150, 112), (120, 90, 64), SH_D, roof_top=SH, lights=True)
house("us_b", (176, 190, 206), (110, 120, 140), SH_D, roof_top=(96, 70, 60), lights=True)
house("us_c", (214, 204, 170), (150, 140, 110), SH_D, roof_top=SH, lights=True)
palm(); broadleaf(); tower_neon()

# ================= landmark kits (each region looks like its place) =================
def kota():  # Sami-style cone hut
    v = VoxelVolume(22, 22, 24)
    for z in range(0, 20):
        r = 9.5 * (1 - z / 21)
        v.cyl_z(10.5, 10.5, max(1.2, r), z, z, (110, 80, 56) if z % 4 else (90, 64, 44))
    for z in range(14, 20):
        v.cyl_z(10.5, 10.5, max(1.0, 9.5 * (1 - z / 21)), z, z, SNOW)
    for k in range(4):
        v.box(10 + (k % 2) * 1 - 0.5, 11 - 0.5, 10, 11, 19 + k, 20 + k, BROWN_D)
    v.box(9, 12, 18, 20, 0, 5, (255, 170, 80), emissive=True)
    export(v, "kota")

def reindeer_stand():
    v = VoxelVolume(10, 16, 14)
    cx, cy, z0 = 4.5, 7, 0
    for dx in (-1.2, 1.2):
        for dy in (-3, 2):
            v.box(cx + dx - 0.5, cx + dx + 0.5, cy + dy, cy + dy + 1, 0, 4, BROWN_D)
    v.ellipsoid(cx, cy, 6, 2.0, 4.2, 2.0, BROWN)
    v.box(cx - 1, cx + 1, cy + 3, cy + 5, 7, 9, BROWN)
    v.ellipsoid(cx, cy + 6, 9.5, 1.6, 2.0, 1.5, BROWN)
    for sx in (-1, 1):
        v.box(cx + sx * 1.5 - 0.5, cx + sx * 1.5 + 0.5, cy + 5, cy + 6, 11, 13, TAN)
    export(v, "deer")

def pagoda():
    v = VoxelVolume(34, 34, 52)
    c = 16.5
    z = 0
    v.box(c - 13, c + 13, c - 13, c + 13, 0, 1, (150, 146, 140))
    for t in range(5):
        hw = 9 - t * 1.3
        v.box(c - hw, c + hw, c - hw, c + hw, z + 2, z + 6, (186, 46, 40))
        for wx in (c - hw, c + hw):
            v.box(wx, wx, c - 1, c + 1, z + 3, z + 5, WIN, emissive=True)
        rw = hw + 4
        v.box(c - rw, c + rw, c - rw, c + rw, z + 7, z + 7, (44, 46, 58))
        v.box(c - rw + 1, c + rw - 1, c - rw + 1, c + rw - 1, z + 8, z + 8, (60, 62, 76))
        for sx in (-1, 1):
            for sy in (-1, 1):
                v.box(c + sx * rw - 0.5, c + sx * rw + 0.5, c + sy * rw - 0.5, c + sy * rw + 0.5, z + 8, z + 9, (44, 46, 58))
        z += 8
    v.box(c - 0.5, c + 0.5, c - 0.5, c + 0.5, z, z + 8, GOLD, material=MAT_CHROME)
    export(v, "pagoda")

def torii():
    v = VoxelVolume(26, 8, 22)
    R_ = (214, 50, 36)
    for x in (5, 19):
        v.box(x, x + 1.6, 3, 4.6, 0, 16, R_)
    v.box(2, 23, 3, 4.6, 14, 15, R_)
    v.box(1, 24, 2.5, 5, 18, 19, (40, 36, 40))
    v.box(1, 24, 2.5, 5, 17, 17, R_)
    v.box(12, 13, 3, 4.6, 15, 17, R_)
    export(v, "torii")

def cherry():
    v = VoxelVolume(22, 22, 24)
    v.cyl_z(10.5, 10.5, 1.6, 0, 9, (90, 60, 50))
    v.ellipsoid(10.5, 10.5, 14, 9, 9, 6.5, (238, 160, 196))
    v.ellipsoid(8, 9, 18, 5.5, 5.5, 4, (250, 196, 220))
    v.ellipsoid(13, 12, 17, 5, 5, 3.5, (226, 140, 180))
    export(v, "cherry")

def stone_lantern():
    v = VoxelVolume(8, 8, 12)
    v.box(2, 5, 2, 5, 0, 5, (150, 150, 146))
    v.box(1.5, 5.5, 1.5, 5.5, 6, 8, (130, 130, 126))
    v.box(2.5, 4.5, 2.5, 4.5, 6.5, 7.5, (255, 200, 110), emissive=True)
    v.box(1, 6, 1, 6, 9, 9, (120, 120, 116)); v.box(3, 4, 3, 4, 10, 11, (120, 120, 116))
    export(v, "lantern")

def opera():  # white sail-shell concert hall on the harbour (generic sails)
    v = VoxelVolume(48, 64, 34)
    v.box(4, 43, 4, 59, 0, 4, (196, 170, 140))
    for x in range(8, 40, 3):
        v.box(x, x, 59, 59, 1, 3, WIN, emissive=True)
    # pointed shells: half-domes open to the back, each taller than the last, two rows
    for cx in (16, 32):
        for i, (cy, ry, rz) in enumerate(((46, 7, 14), (36, 9, 22), (24, 10, 28))):
            rx = 6 if i else 5
            for z in range(4, 4 + rz):
                k = (z - 4) / rz
                f = math.sqrt(max(0.0, 1 - k * k)) * (1 - 0.35 * k)
                for dy in range(0, int(ry * f) + 2):
                    for dx in range(-int(rx * f) - 1, int(rx * f) + 2):
                        e = (dx / (rx * f + 0.6)) ** 2 + (dy / (ry * f + 0.6)) ** 2
                        if 0.3 <= e <= 1.0:
                            col = (248, 246, 238)
                            v.set(cx + dx, cy + dy - k * 6, z, col)
    export(v, "opera")

def arch_bridge():
    v = VoxelVolume(30, 160, 46)
    v.box(4, 25, 0, 159, 16, 18, (96, 100, 112))           # deck
    for x in (4, 25):
        v.box(x, x, 0, 159, 19, 20, (150, 154, 166))       # rails
    for y in range(0, 160):
        k = (y - 80) / 80
        z = int(18 + 26 * (1 - k * k))
        for x in (6, 23):
            v.box(x - 1, x + 1, y, y, z - 1, z + 1, (128, 132, 146))
            if y % 8 == 0 and z > 21:
                v.box(x - 0.5, x + 0.5, y, y, 19, z, (110, 114, 128))
    for y in (6, 153):
        v.box(2, 27, y - 5, y + 5, 0, 22, (176, 164, 140))  # stone pylons
    for y in range(4, 160, 10):
        v.box(14, 15, y, y + 1, 19, 19, WIN, emissive=True)
    export(v, "arch_bridge")

def umbrella(name, col):
    v = VoxelVolume(14, 14, 12)
    v.box(6, 7, 6, 7, 0, 8, (220, 220, 220))
    for z, r in ((9, 6), (10, 4.5), (11, 2.5)):
        v.cyl_z(6.5, 6.5, r, z, z, col)
    v.box(1, 5, 8, 12, 0, 0, (240, 220, 120))
    export(v, name)

def cathedral():
    v = VoxelVolume(40, 56, 64)
    cx = 19.5
    v.box(8, 31, 8, 51, 0, 22, (120, 112, 100))           # nave
    for k in range(9):
        v.box(8 + k, 31 - k, 8, 51, 23 + k, 23 + k, (70, 74, 90))
    for y in range(12, 50, 6):
        for x in (8, 31):
            v.box(x, x, y, y + 1, 6, 16, (90, 120, 200), emissive=True)
    for tx in (10, 25):                                      # twin spires at the front
        v.box(tx, tx + 5, 44, 51, 0, 40, (110, 102, 92))
        for z in range(40, 62):
            r = 3 * (1 - (z - 40) / 23) + 0.5
            v.box(tx + 2.5 - r, tx + 2.5 + r, 47.5 - r, 47.5 + r, z, z, (54, 58, 72))
        v.box(tx + 2, tx + 3, 51, 51, 26, 30, (255, 200, 110), emissive=True)
    v.cyl_y(cx, 26, 3, 51, 52, (200, 120, 200), emissive=True)  # rose window
    v.box(cx - 2, cx + 2, 51, 52, 0, 8, BROWN_D)
    export(v, "cathedral")

def market_stall(name, col):
    v = VoxelVolume(18, 16, 16)
    v.box(3, 14, 3, 12, 0, 8, (150, 100, 60))
    v.box(4, 13, 12, 12, 3, 7, (255, 210, 120), emissive=True)
    for k in range(6):
        v.box(1 + k * 0.6, 16 - k * 0.6, 1 + k, 14 - k, 9 + k, 9 + k, col if k < 5 else SNOW)
    cols = [(255, 60, 60), (60, 255, 110), (255, 210, 60), (80, 140, 255)]
    for i, x in enumerate(range(1, 17, 2)):
        v.set(x, 14, 9, cols[i % 4], emissive=True)
    export(v, name)

def xmas_tree():
    v = VoxelVolume(30, 30, 52)
    v.cyl_z(14.5, 14.5, 2, 0, 6, BROWN_D)
    rng = np.random.default_rng(5)
    for z in range(4, 46):
        r = 13 * (1 - (z - 4) / 44) + 0.6
        v.cyl_z(14.5, 14.5, r, z, z, PINE if z % 5 else (40, 110, 76))
    cols = [(255, 60, 60), (255, 210, 60), (80, 160, 255), (255, 255, 255)]
    for i in range(70):
        z = rng.uniform(6, 44); r = 13 * (1 - (z - 4) / 44) + 0.4; a = rng.uniform(0, 6.283)
        v.set(14.5 + math.cos(a) * r, 14.5 + math.sin(a) * r, z, cols[i % 4], emissive=True)
    v.box(13.5, 15.5, 13.5, 15.5, 46, 50, (255, 230, 90), emissive=True)
    export(v, "xmas_tree")

def fountain():
    v = VoxelVolume(22, 22, 12)
    v.cyl_z(10.5, 10.5, 10, 0, 3, (160, 160, 168), r_in=8.5)
    v.cyl_z(10.5, 10.5, 8.5, 0, 1, (120, 170, 220))
    v.cyl_z(10.5, 10.5, 2, 0, 8, (170, 170, 178))
    v.cyl_z(10.5, 10.5, 4, 8, 9, (170, 170, 178))
    v.cyl_z(10.5, 10.5, 1, 9, 11, (200, 230, 255))
    export(v, "fountain")

def favela():  # hillside of stacked colourful houses, terraced up the slope
    v = VoxelVolume(42, 42, 34)
    rng = np.random.default_rng(9)
    cols = [(226, 120, 70), (240, 200, 80), (110, 180, 200), (200, 110, 150), (150, 200, 110), (230, 230, 220), (180, 90, 70)]
    for gy in range(5):
        base = (4 - gy) * 4                      # slope rises toward the back (-y)
        v.box(1, 40, 1 + gy * 8, 8 + gy * 8, 0, max(0, base - 1), (120, 92, 70))
        for gx in range(5):
            w, l = int(rng.integers(5, 8)), int(rng.integers(5, 8)); h = int(rng.integers(4, 9))
            x, y = 1 + gx * 8 + rng.integers(0, 2), 1 + gy * 8 + rng.integers(0, 2)
            c = cols[int(rng.integers(0, len(cols)))]
            v.box(x, x + w - 1, y, y + l - 1, base, base + h - 1, c)
            v.box(x, x + w - 1, y, y + l - 1, base + h - 1, base + h - 1, (120, 108, 100))
            lit = rng.random() < 0.6
            v.box(x + 1, x + 2, y + l - 1, y + l - 1, base + 2, base + 3, WIN if lit else (50, 44, 50), emissive=lit)
    export(v, "favela")

def rock_dome():
    v = VoxelVolume(56, 56, 56)
    v.ellipsoid(27.5, 29, 0, 24, 20, 46, (128, 116, 110))
    v.ellipsoid(24, 24, 0, 18, 16, 40, (140, 128, 120))
    v.ellipsoid(27.5, 27.5, 0, 26, 23, 14, (60, 120, 64))
    v.ellipsoid(22, 30, 0, 20, 18, 26, (70, 130, 70))
    v.box(26, 29, 27, 30, 45, 47, (180, 180, 190))
    v.box(27, 28, 28, 29, 47, 47, (255, 60, 60), emissive=True)
    export(v, "rock_dome")

def skyscraper(name, h, col, win, top):
    v = VoxelVolume(30, 30, h + 8)
    v.box(3, 26, 3, 26, 0, h, col)
    rng = np.random.default_rng(h)
    for z in range(3, h - 2, 3):
        for x in range(5, 25, 3):
            for (y, yy) in ((26, 26), (3, 3)):
                lit = rng.random() < 0.5
                v.box(x, x + 1, y, yy, z, z + 1, win if lit else (30, 34, 50), emissive=lit)
        for y in range(5, 25, 3):
            for xx in (3, 26):
                lit = rng.random() < 0.45
                v.box(xx, xx, y, y + 1, z, z + 1, win if lit else (30, 34, 50), emissive=lit)
    if top == 'antenna':
        for x in (10, 19):
            v.box(x, x + 1, 13, 14, h, h + 7, (200, 200, 210))
            v.box(x, x + 1, 13, 14, h + 7, h + 7, (255, 40, 40), emissive=True)
    elif top == 'crown':
        v.box(7, 22, 7, 22, h + 1, h + 3, col)
        v.box(11, 18, 11, 18, h + 4, h + 6, (220, 200, 120), emissive=True)
    export(v, name)

def el_track():
    v = VoxelVolume(14, 48, 16)
    for y in (4, 28):
        for x in (2, 11):
            v.box(x, x + 1, y, y + 1, 0, 11, (70, 74, 86))
    v.box(1, 12, 0, 47, 12, 13, (90, 70, 60))
    for x in (3, 10):
        v.box(x, x, 0, 47, 14, 14, (160, 160, 170))
    export(v, "el_track")

def el_train():
    v = VoxelVolume(12, 40, 10)
    v.box(1, 10, 1, 38, 0, 7, (170, 176, 186))
    v.box(1, 10, 1, 38, 4, 5, (40, 44, 60))
    for y in range(4, 36, 4):
        for x in (1, 10):
            v.box(x, x, y, y + 1, 4, 5, WIN, emissive=True)
    v.box(3, 8, 38, 38, 2, 3, (255, 250, 220), emissive=True)
    v.box(3, 8, 1, 1, 2, 3, (255, 60, 60), emissive=True)
    export(v, "el_train")

def water_tower():
    v = VoxelVolume(20, 20, 34)
    for (x, y) in ((4, 4), (15, 4), (4, 15), (15, 15)):
        v.box(x, x + 1, y, y + 1, 0, 20, (90, 94, 104))
    v.cyl_z(9.5, 9.5, 7, 20, 28, (150, 156, 170))
    for z in range(29, 33):
        v.cyl_z(9.5, 9.5, max(1, 7 - (z - 28) * 1.8), z, z, (120, 124, 140))
    v.box(4, 15, 15, 16, 24, 25, (200, 60, 60))
    export(v, "water_tower")

def mission():  # white stucco mission church, red tile roof, bell tower
    v = VoxelVolume(34, 44, 40)
    v.box(6, 27, 6, 37, 0, 14, (236, 228, 212))
    for k in range(8):
        v.box(4 + k, 29 - k, 4, 39, 15 + k, 15 + k, (180, 86, 56))
    v.box(4, 13, 30, 39, 0, 30, (230, 222, 206))           # bell tower
    v.box(5, 12, 31, 38, 31, 32, (180, 86, 56))
    v.box(7, 10, 39, 39, 22, 26, (40, 30, 30)); v.box(8, 9, 39, 39, 23, 25, GOLD)
    v.box(8, 9, 33, 36, 33, 37, (220, 220, 220)); v.box(6, 11, 34, 35, 35, 35, (220, 220, 220))
    v.box(17, 21, 37, 37, 0, 7, BROWN_D)
    for y in range(10, 34, 6):
        v.box(6, 6, y, y + 1, 5, 9, WIN, emissive=True); v.box(27, 27, y, y + 1, 5, 9, WIN, emissive=True)
    export(v, "mission")

def taco_truck():
    v = VoxelVolume(14, 30, 14)
    for y in (6, 22):
        for x in (1, 11):
            v.box(x, x + 1, y, y + 2, 0, 2, BLACK)
    v.box(2, 11, 2, 27, 1, 11, (236, 236, 228))
    v.box(2, 11, 20, 27, 1, 7, (236, 236, 228))
    v.box(11, 11, 6, 17, 5, 8, (255, 210, 110), emissive=True)
    v.box(11.5, 12.5, 6, 17, 9, 9, (220, 60, 50))
    v.box(3, 10, 27, 27, 4, 6, GLASS)
    v.box(2, 11, 2, 27, 10, 11, (220, 60, 50))
    export(v, "taco_truck")

def steeple_church():
    v = VoxelVolume(28, 40, 50)
    v.box(5, 22, 5, 30, 0, 14, (232, 232, 236))
    for k in range(9):
        v.box(4 + k, 23 - k, 4, 31, 15 + k, 15 + k, SNOW)
    v.box(9, 18, 29, 37, 0, 26, (232, 232, 236))
    for z in range(27, 46):
        r = 4.5 * (1 - (z - 27) / 20) + 0.5
        v.box(13.5 - r, 13.5 + r, 33 - r, 33 + r, z, z, (60, 64, 80))
    v.box(13, 14, 37, 37, 18, 22, (255, 210, 110), emissive=True)
    for y in range(8, 28, 5):
        v.box(5, 5, y, y + 1, 5, 10, WIN, emissive=True); v.box(22, 22, y, y + 1, 5, 10, WIN, emissive=True)
    export(v, "steeple")

house("cabin_a", (124, 80, 48), (92, 58, 34), (70, 50, 40), logs=True)
house("cabin_b", (146, 96, 58), (106, 68, 40), (70, 50, 40), logs=True)
kota(); reindeer_stand(); pagoda(); torii(); cherry(); stone_lantern(); opera(); arch_bridge()
umbrella("umb_a", (230, 70, 70)); umbrella("umb_b", (60, 150, 230)); umbrella("umb_c", (240, 200, 60))
cathedral(); market_stall("stall_a", (200, 50, 50)); market_stall("stall_b", (40, 120, 70)); xmas_tree(); fountain()
favela(); rock_dome()
skyscraper("sky_a", 56, (40, 42, 52), WIN, 'antenna'); skyscraper("sky_b", 46, (120, 112, 100), (255, 236, 180), 'crown'); skyscraper("sky_c", 38, (70, 90, 110), (180, 220, 255), None)
el_track(); el_train(); water_tower(); mission(); taco_truck(); steeple_church()

# ================= home biomes: desert, farm =================
def joshua():
    v = VoxelVolume(22, 22, 28)
    TR = (120, 100, 76); TR_D = (92, 76, 58); SP = (110, 140, 70); SP_D = (84, 112, 58)
    v.cyl_z(10.5, 10.5, 1.8, 0, 12, TR)
    arms = [((10.5, 10.5, 12), (4, 8, 19)), ((10.5, 10.5, 12), (17, 12, 21)), ((10.5, 10.5, 12), (11, 17, 18)), ((10.5, 10.5, 12), (10, 4, 24)), ((4, 8, 19), (2, 6, 23))]
    for p0, p1 in arms:
        v.tube(p0, p1, 1.2, TR_D)
    for (x, y, z) in ((4, 8, 19), (17, 12, 21), (11, 17, 18), (10, 4, 24), (2, 6, 23)):
        v.ellipsoid(x, y, z + 1.5, 2.6, 2.6, 2.2, SP)
        v.ellipsoid(x, y, z + 2.5, 1.6, 1.6, 1.4, SP_D)
    export(v, "joshua")

def shrub():
    v = VoxelVolume(12, 12, 6)
    v.ellipsoid(5.5, 5.5, 1, 4.5, 4, 3, (128, 136, 84))
    v.ellipsoid(4, 7, 2, 2.5, 2.5, 2, (148, 150, 96))
    export(v, "shrub")

def boulder():
    v = VoxelVolume(22, 18, 12)
    v.ellipsoid(8, 9, 2, 7, 6, 7, (168, 140, 112))
    v.ellipsoid(15, 8, 1, 5, 5, 5, (150, 124, 100))
    v.ellipsoid(11, 12, 7, 4, 3.5, 3.5, (182, 156, 126))
    export(v, "boulder")

def turbine():  # wind turbine tower + nacelle; the spinning blades are drawn by the game
    v = VoxelVolume(10, 14, 62)
    for z in range(0, 54):
        r = 2.2 - z / 54 * 1.0
        v.cyl_z(4.5, 6.5, r, z, z, (226, 228, 232))
    v.box(3, 6, 3, 11, 54, 57, (236, 236, 240))
    v.box(4, 5, 11, 12, 55, 56, (200, 200, 206))
    v.box(4, 5, 5, 6, 58, 58, (255, 40, 40), emissive=True)
    export(v, "turbine")

def barn():
    v = VoxelVolume(32, 40, 28)
    RD = (170, 40, 36); WT = (236, 232, 224)
    v.box(5, 26, 5, 34, 0, 13, RD)
    for x in (5, 26):
        for z in range(0, 14, 4): v.box(x, x, 5, 34, z, z, (140, 30, 30))
    prof = [(0, 0), (2, 1), (4, 2), (6, 4), (7, 6), (8, 8), (9, 10)]
    for i, (inset, dz) in enumerate(prof):
        v.box(4 + inset, 27 - inset, 4, 35, 14 + dz, 15 + dz, (70, 64, 70) if i < len(prof) - 1 else SNOW)
    v.box(12, 19, 34, 34, 0, 10, WT); v.box(13, 18, 34, 34, 1, 9, (150, 34, 32))
    v.box(14, 17, 34, 34, 16, 19, WIN, emissive=True)
    export(v, "barn")

def silo():
    v = VoxelVolume(16, 16, 38)
    v.cyl_z(7.5, 7.5, 6, 0, 30, (186, 190, 198))
    for z in range(2, 30, 5): v.cyl_z(7.5, 7.5, 6.2, z, z, (150, 154, 164))
    v.ellipsoid(7.5, 7.5, 30, 6, 6, 6, (206, 210, 216))
    export(v, "silo")

joshua(); shrub(); boulder(); turbine(); barn(); silo()

# ================= bosses: war airships =================
def blimp(name, hull, hull_d, fin, glow, big=False):
    L = 110 if big else 96
    v = VoxelVolume(34, L, 30)
    cx, cy, cz = 16.5, L / 2, 15
    v.ellipsoid(cx, cy, cz, 13, L / 2 - 4, 11, hull)
    ry = L / 2 - 4
    for y in range(10, L - 10, 10):                    # hull frame bands, following the hull's curve
        k = math.sqrt(max(0.0, 1 - ((y - cy) / ry) ** 2))
        v.ellipsoid(cx, y, cz, 13 * k + 0.5, 0.6, 11 * k + 0.5, hull_d)
    v.box(cx - 0.5, cx + 0.5, 6, 18, 25, 29, fin); v.box(cx - 0.5, cx + 0.5, 6, 18, 1, 5, fin)       # tail fins
    v.box(cx - 15, cx - 13, 6, 18, 14, 15, fin); v.box(cx + 13, cx + 15, 6, 18, 14, 15, fin)
    v.box(cx - 5, cx + 5, cy - 14, cy + 14, 1, 4, (60, 60, 70))                                      # gondola
    for y in range(int(cy - 12), int(cy + 13), 4):
        v.box(cx - 5, cx - 5, y, y + 1, 2, 3, glow, emissive=True); v.box(cx + 5, cx + 5, y, y + 1, 2, 3, glow, emissive=True)
    for sx in (-1, 1):                                  # engine pods + props
        v.box(cx + sx * 15 - 1.5, cx + sx * 15 + 1.5, cy - 22, cy - 16, 8, 11, (80, 80, 90))
        v.box(cx + sx * 15 - 3, cx + sx * 15 + 3, cy - 23, cy - 23, 9, 10, (150, 150, 160))
    v.box(cx - 2, cx + 2, L - 6, L - 4, 13, 17, glow, emissive=True)                                 # nose searchlight
    if big:
        for sx in (-1, 1): v.box(cx + sx * 6 - 1, cx + sx * 6 + 1, L - 12, L - 10, 18, 20, (255, 40, 40), emissive=True)
        for y in range(14, L - 14, 12): v.box(cx - 1, cx + 1, y, y + 2, 26, 27, (255, 60, 40), emissive=True)
    export(v, name)

blimp("blimp", (120, 126, 112), (88, 94, 82), (70, 74, 66), (255, 214, 110))
blimp("blimp_x", (70, 36, 40), (44, 22, 26), (40, 20, 24), (255, 70, 50), big=True)

# ================= street life: cars, lamps, yards =================
def car(name, body, kind='sedan', taxi=False):
    v = VoxelVolume(9, 16, 9)
    dark = tuple(max(0, int(c * 0.7)) for c in body)
    for (x, y) in ((1, 2), (6, 2), (1, 11), (6, 11)):
        v.box(x, x + 1, y, y + 2, 0, 1, BLACK)                     # wheels
    v.box(1, 7, 1, 14, 1, 3, body)                                 # body
    v.box(1, 7, 1, 14, 1, 1, dark)
    if kind == 'sedan':
        v.box(2, 6, 5, 10, 4, 5, dark); v.box(2, 6, 5, 10, 4, 4, GLASS, material=MAT_GLASS)
        v.box(2, 6, 6, 9, 5, 5, body)
    elif kind == 'pickup':
        v.box(2, 6, 9, 12, 4, 5, dark); v.box(2, 6, 9, 12, 4, 4, GLASS, material=MAT_GLASS)
        v.box(1, 7, 1, 7, 3, 3, dark); v.box(2, 6, 2, 6, 3, 3, (60, 50, 40))   # open bed
    elif kind == 'van':
        v.box(1, 7, 2, 13, 4, 6, body); v.box(1, 7, 10, 13, 4, 5, GLASS, material=MAT_GLASS); v.box(1, 7, 2, 13, 6, 6, dark)
    if taxi:
        v.box(3, 5, 7, 8, 6, 6, (255, 230, 120), emissive=True)
    v.box(2, 2, 15, 15, 2, 2, (255, 250, 220), emissive=True); v.box(6, 6, 15, 15, 2, 2, (255, 250, 220), emissive=True)   # headlights
    v.box(1, 1, 0, 0, 2, 2, (255, 40, 40), emissive=True); v.box(7, 7, 0, 0, 2, 2, (255, 40, 40), emissive=True)          # tail lights
    export(v, name)

def streetlamp():
    v = VoxelVolume(10, 12, 26)
    v.box(3, 5, 3, 5, 0, 1, (60, 62, 72))
    v.box(3.5, 4.5, 3.5, 4.5, 1, 21, (80, 84, 96))
    v.box(3.5, 4.5, 4, 9, 21, 21, (80, 84, 96))
    v.box(3, 5, 8, 10, 19, 20, (255, 222, 150), emissive=True)
    v.box(2.5, 5.5, 7.5, 10.5, 21, 21, (60, 62, 72))
    export(v, "lamp")

def bush(name, col, cap=None):
    v = VoxelVolume(10, 10, 7)
    v.ellipsoid(4.5, 4.5, 2, 4.2, 4, 3.2, col)
    v.ellipsoid(3, 6, 3, 2.2, 2.2, 2, tuple(min(255, c + 18) for c in col))
    if cap: v.ellipsoid(4.5, 4.5, 4.5, 3.2, 3, 1.4, cap)
    export(v, name)

def hedge(name, col, cap=None):
    v = VoxelVolume(6, 40, 6)
    v.box(1, 4, 1, 38, 0, 4, col)
    for y in range(2, 38, 4): v.box(1, 4, y, y, 4, 5, tuple(min(255, c + 14) for c in col))
    if cap: v.box(1, 4, 1, 38, 5, 5, cap)
    export(v, name)

def mailbox():
    v = VoxelVolume(5, 6, 8)
    v.box(2, 2, 2, 2, 0, 4, (90, 70, 50))
    v.box(1, 3, 1, 4, 5, 6, (40, 70, 160)); v.box(1, 3, 1, 4, 7, 7, (60, 90, 180))
    v.box(4, 4, 2, 2, 6, 7, (220, 40, 40))
    export(v, "mailbox")

def hydrant():
    v = VoxelVolume(5, 5, 6)
    v.cyl_z(2, 2, 1.4, 0, 4, (210, 40, 40)); v.box(0, 4, 1.5, 2.5, 2, 2, (210, 40, 40)); v.box(1.5, 2.5, 1.5, 2.5, 5, 5, (230, 200, 60))
    export(v, "hydrant")

def trashbin():
    v = VoxelVolume(6, 6, 7)
    v.box(1, 4, 1, 4, 0, 5, (40, 90, 60)); v.box(1, 4, 1, 4, 6, 6, (30, 70, 46))
    export(v, "bin")

def vending():
    v = VoxelVolume(7, 5, 11)
    v.box(1, 5, 1, 3, 0, 10, (220, 224, 232))
    v.box(1.5, 4.5, 4, 4, 3, 9, (120, 200, 255), emissive=True)
    v.box(2, 4, 4, 4, 1, 2, (40, 40, 50))
    export(v, "vending")

for nm, col in (("car_red", (196, 40, 44)), ("car_blue", (50, 90, 180)), ("car_white", (226, 228, 232)), ("car_black", (44, 46, 56)), ("car_silver", (160, 166, 178)), ("car_green", (60, 120, 80))):
    car(nm, col)
car("truck_tan", (186, 150, 100), 'pickup'); car("truck_red", (150, 40, 36), 'pickup')
car("van_white", (220, 222, 226), 'van'); car("taxi", (240, 200, 40), 'sedan', taxi=True)
streetlamp()
bush("bush", (50, 110, 62)); bush("bush_snow", (40, 92, 60), cap=SNOW); bush("bush_flower", (60, 120, 70))
hedge("hedge", (70, 140, 72)); hedge("hedge_snow", (60, 120, 70), cap=SNOW)
mailbox(); hydrant(); trashbin(); vending()


# ---------------- more house shapes: hip, two-story, ranch, flat-roof stucco, townhouse, A-frame ----------------
def house_shape(name, style, wall, trim, roof_edge, roof_top=SNOW, lights=False):
    tall = style in ("twostory", "townhouse")
    W, L, H = (40, 32, 30) if style == "ranch" else (32, 32, 40 if tall else 30)
    v = VoxelVolume(W, L, H)
    if style == "ranch":   x0, x1, y0, y1 = 3, 36, 9, 24
    elif style == "townhouse": x0, x1, y0, y1 = 9, 22, 5, 26
    elif style == "aframe": x0, x1, y0, y1 = 6, 25, 7, 24
    else: x0, x1, y0, y1 = 5, 26, 6, 25
    wh = {"twostory": 19, "townhouse": 26, "ranch": 9, "flat": 12, "aframe": 3}.get(style, 11)
    v.box(x0, x1, y0, y1, 0, wh, wall); v.box(x0, x1, y0, y1, 0, 0, trim)
    rows = [(5, 8)] if wh < 15 else [(5, 8), (13, 16)] + ([(20, 23)] if wh > 22 else [])
    if style != "aframe":
        for (za, zb) in rows:
            for wx in range(x0 + 3, x1 - 3, 7 if style != "townhouse" else 6):
                v.box(wx, wx + 2, y1, y1, za, zb, WIN, emissive=True); v.box(wx, wx + 2, y0, y0, za, zb, WIN, emissive=True)
            for wy in (y0 + 4, y1 - 6):
                v.box(x0, x0, wy, wy + 2, za, zb, WIN, emissive=True); v.box(x1, x1, wy, wy + 2, za, zb, WIN, emissive=True)
    dx = (x0 + x1) // 2 - 1 if style != "ranch" else x0 + 7
    v.box(dx, dx + 2, y1, y1, 0, 6, BROWN_D); v.box(dx - 1, dx + 3, y1 + 1, y1 + 2, 0, 0, SNOW_D)
    if style == "ranch":   # attached garage with a big door
        v.box(x1 - 11, x1 - 2, y1, y1, 0, 7, (200, 200, 196)); v.box(x1 - 11, x1 - 2, y1, y1, 7, 7, trim)
    z0 = wh + 1
    if style in ("gable", "twostory", "townhouse", "aframe"):
        steep = 2 if style in ("townhouse", "aframe") else 1
        k = 0
        while True:
            z = z0 + k; ya, yb = y0 - 2 + k // steep * 1 + (k if steep == 1 else 0) * 0, y1 + 2 - k // steep
            ya = y0 - 2 + k // steep
            if ya > yb or z >= H - 1: break
            v.box(x0 - 2, x1 + 2, ya, yb, z, z, roof_top if k > 0 else roof_edge)
            v.box(x0 - 2, x0 - 2, ya, yb, z, z, roof_edge); v.box(x1 + 2, x1 + 2, ya, yb, z, z, roof_edge)
            k += 1
        if style == "aframe":   # big triangular glass front
            for k2 in range(0, 9): v.box(x0 + 4 + k2 // 2, x1 - 4 - k2 // 2, y1 + 2, y1 + 2, z0 + k2, z0 + k2, WIN, emissive=(k2 % 3 != 0))
    elif style in ("hip", "ranch"):
        k = 0
        while True:
            z = z0 + (k if style == "hip" else k // 2)
            xa, xb, ya, yb = x0 - 2 + k, x1 + 2 - k, y0 - 2 + k, y1 + 2 - k
            if ya > yb or xa > xb or z >= H - 1: break
            v.box(xa, xb, ya, yb, z, z, roof_top if k > 0 else roof_edge)
            v.box(xa, xb, ya, ya, z, z, roof_edge); v.box(xa, xb, yb, yb, z, z, roof_edge)
            k += 1
    elif style == "flat":   # stucco box, parapet, rooftop AC unit
        v.box(x0, x1, y0, y1, z0, z0, roof_top); v.box(x0, x1, y0, y0, z0 + 1, z0 + 1, trim); v.box(x0, x1, y1, y1, z0 + 1, z0 + 1, trim)
        v.box(x0, x0, y0, y1, z0 + 1, z0 + 1, trim); v.box(x1, x1, y0, y1, z0 + 1, z0 + 1, trim)
        v.box(x0 + 3, x0 + 7, y0 + 3, y0 + 6, z0 + 1, z0 + 3, (190, 194, 200))
        for xb in range(x0 + 2, x1 - 1, 4): v.box(xb, xb, y1 + 1, y1 + 1, wh - 1, wh - 1, (120, 84, 56))  # vigas
    # chimney: on the roof, tall enough to clear it
    cxa, cya = (x1 - 9, y0 + 4) if style != "townhouse" else (x0 + 2, y0 + 3)
    if style == "aframe": cxa, cya = x0 + 4, y0 + 6
    ctop = min(H - 2, z0 + (14 if style in ("gable", "twostory") else 12 if style in ("townhouse", "aframe") else 9 if style == "hip" else 6))
    v.box(cxa, cxa + 3, cya, cya + 3, 1, ctop, BRICK)
    v.box(cxa - 1, cxa + 4, cya - 1, cya + 4, ctop - 2, ctop - 2, roof_top if roof_top == SNOW else BRICK)
    v.box(cxa + 1, cxa + 2, cya + 1, cya + 2, ctop - 3, ctop, fill=False)
    v.box(cxa + 1, cxa + 2, cya + 1, cya + 2, ctop - 6, ctop - 4, (255, 120, 40), emissive=True)
    if lights:
        cols = [(255, 60, 60), (60, 255, 110), (80, 140, 255), (255, 210, 60)]
        for i, x in enumerate(range(x0 - 2, x1 + 3, 2)):
            for yy in (y0 - 2, y1 + 2): v.set(x, yy, z0, cols[(i + (yy > 20)) % 4], emissive=True)
    v.box(dx, dx + 1, y1 + 1, y1 + 1, 7, 8, GREEN)
    export(v, name, {"chim": [cxa + 2 - W / 2, cya + 2 - L / 2], "target": True, "style": style, "big": style in ("twostory", "ranch", "townhouse")})

SHAPES = {  # extra houses per region set, in that region's colours
    "eu": [("twostory", (226, 214, 180), (150, 130, 90), (70, 74, 96)), ("townhouse", (190, 120, 110), (130, 80, 70), (70, 74, 96)), ("hip", (214, 200, 150), (150, 140, 100), (70, 74, 96))],
    "as": [("townhouse", (220, 218, 212), (140, 140, 140), (50, 54, 70), (78, 84, 104)), ("flat", (196, 196, 204), (130, 130, 140), (50, 54, 70), (150, 150, 160)), ("twostory", (186, 170, 150), (120, 110, 96), (50, 54, 70), (78, 84, 104))],
    "au": [("ranch", (226, 214, 196), (170, 150, 130), T_D, T), ("hip", (210, 226, 214), (150, 170, 150), T_D, T), ("flat", (240, 236, 226), (180, 170, 150), T_D, (210, 206, 196))],
    "sa": [("flat", (240, 196, 80), (170, 130, 50), T_D, (220, 210, 190)), ("townhouse", (220, 110, 120), (150, 70, 80), T_D, T), ("hip", (120, 200, 190), (80, 140, 130), T_D, T)],
    "na": [("twostory", (170, 130, 104), (110, 80, 60), (128, 36, 40)), ("hip", (150, 170, 190), (100, 115, 130), (60, 60, 80)), ("ranch", (206, 196, 170), (140, 130, 110), (110, 60, 40))],
    "sb": [("ranch", (232, 210, 178), (170, 146, 120), T_D, T), ("flat", (226, 196, 160), (170, 130, 96), T_D, (214, 200, 176)), ("hip", (220, 226, 214), (160, 166, 150), T_D, T), ("twostory", (240, 222, 200), (176, 156, 130), T_D, T)],
    "us": [("ranch", (196, 170, 140), (130, 110, 84), SH_D, SH), ("twostory", (200, 210, 220), (130, 140, 150), SH_D, (96, 70, 60)), ("hip", (220, 208, 176), (150, 140, 110), SH_D, SH)],
}
for pre, lst in SHAPES.items():
    lit = pre in ("na", "sb", "us")
    for i, sp in enumerate(lst):
        style, wall, trim, edge = sp[:4]; top = sp[4] if len(sp) > 4 else SNOW
        house_shape(f"{pre}_{'defg'[i]}", style, wall, trim, edge, top, lights=lit)
house_shape("lap_d", "aframe", (150, 96, 58), (100, 64, 40), (70, 50, 40), lights=True)
house_shape("lap_e", "hip", (200, 70, 60), (140, 50, 44), (70, 50, 40), lights=True)


# ---------------- the North Pole: where Santa starts if we don't know where you live ----------------
def north_pole():  # a candy-striped pole on a snow mound, gold ball on top
    v = VoxelVolume(24, 24, 46)
    for z in range(0, 4): v.cyl_z(11.5, 11.5, 10 - z * 1.8, z, z, SNOW)
    for z in range(3, 38):
        for x in range(8, 16):
            for y in range(8, 16):
                dx, dy = x - 11.5, y - 11.5
                if dx * dx + dy * dy <= 11.5:
                    k = int(math.floor((math.atan2(dy, dx) / math.tau * 12 + z))) % 12
                    v.box(x, x, y, y, z, z, (214, 40, 52) if k < 6 else (244, 246, 252))
    v.ellipsoid(11.5, 11.5, 40.5, 4.2, 4.2, 4.2, (255, 206, 84))
    v.ellipsoid(11.5, 11.5, 42.5, 2.0, 2.0, 1.6, (255, 240, 170), emissive=True)
    export(v, "north_pole")

def workshop():  # Santa's workshop: a long red lodge, snowy roof, clock tower, lights along the eaves
    v = VoxelVolume(72, 46, 50); R1, R2, T, W_ = (176, 44, 46), (150, 34, 40), (244, 236, 220), (255, 214, 120)
    x0, x1, y0, y1 = 5, 66, 9, 34
    v.box(x0, x1, y0, y1, 0, 14, R1)
    for z in range(2, 14, 3): v.box(x0, x1, y0, y1, z, z, R2)
    v.box(x0 + 1, x1 - 1, y0 + 1, y1 - 1, 0, 14, R2)
    for x in (x0, 25, 46, x1): v.box(x, x, y0, y0, 0, 14, T); v.box(x, x, y1, y1, 0, 14, T)
    for x in (9, 16, 50, 57):                                      # lit windows, both long sides
        for y in (y0, y1): v.box(x, x + 4, y, y, 5, 10, T); v.box(x + 1, x + 3, y, y, 6, 9, W_, emissive=True)
    for y in (13, 20, 27):
        for x in (x0, x1): v.box(x, x, y, y + 3, 5, 10, T); v.box(x, x, y + 1, y + 2, 6, 9, W_, emissive=True)
    mid = (y0 + y1) / 2
    for k in range(0, 15):                                         # snowy gable roof, ridge along x
        a, b = int(y0 - 3 + k), int(y1 + 3 - k)
        if a > b: break
        v.box(x0 - 2, x1 + 2, a, b, 15 + k, 15 + k, SNOW); v.box(x0 - 2, x1 + 2, a, a, 15 + k, 15 + k, (206, 218, 238)); v.box(x0 - 2, x1 + 2, b, b, 15 + k, 15 + k, (206, 218, 238))
    LT = [(255, 80, 80), (90, 230, 120), (255, 210, 80), (110, 180, 255)]
    for i, x in enumerate(range(x0 - 2, x1 + 3, 3)):               # fairy lights along the eaves
        for y in (y0 - 3, y1 + 3): v.box(x, x, y, y, 14, 14, LT[i % 4], emissive=True)
    v.box(27, 44, y1 - 6, y1 + 6, 0, 17, R1); v.box(28, 43, y1 - 5, y1 + 5, 0, 16, R2)   # front hall with the big doors
    for x in (27, 44): v.box(x, x, y1 + 6, y1 + 6, 0, 17, T)
    v.box(31, 40, y1 + 6, y1 + 6, 0, 10, T); v.box(32, 39, y1 + 6, y1 + 6, 0, 9, (62, 120, 70)); v.box(35, 36, y1 + 6, y1 + 6, 0, 9, (44, 90, 52)); v.box(33, 34, y1 + 6, y1 + 6, 5, 7, W_, emissive=True); v.box(37, 38, y1 + 6, y1 + 6, 5, 7, W_, emissive=True)
    v.box(30, 41, 16, 27, 24, 38, R1); v.box(29, 42, 15, 28, 33, 33, T)                    # clock tower
    for f in ((33, 38, 27, 27), (33, 38, 16, 16), (30, 30, 19, 24), (41, 41, 19, 24)): v.box(*f, 27, 32, (255, 244, 206), emissive=True)
    v.box(35, 35, 27, 27, 29, 31, (40, 34, 48)); v.box(35, 37, 27, 27, 29, 29, (40, 34, 48))
    for k in range(0, 8): v.box(28 + k, 43 - k, 14 + k, 29 - k, 38 + k, 38 + k, SNOW)
    v.box(35, 36, 21, 22, 45, 48, (255, 206, 84), emissive=True)
    v.box(12, 17, 14, 19, 22, 33, (120, 60, 52)); v.box(11, 18, 13, 20, 33, 34, SNOW)      # chimney stack
    export(v, "workshop")

north_pole(); workshop()

(OUT / "models.json").write_text(json.dumps(META, indent=1))
print(len(META))
