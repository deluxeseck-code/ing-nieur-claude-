"""MR SECK — décors du feuilleton « Le compteur », dessinés par code (aucune IA, D-001).

bg(name, t) renvoie une copie du décor à l'instant t (variantes animées pré-calculées) :
  "room"  : salle à manger le soir (lampe chaude au-dessus de la table, rideaux, ville de nuit
            avec lune et fenêtres qui scintillent, horloge qui tourne, tapis, parquet, grande plante)
  "final" : fond « studio » des cartons (dégradé profond, halo doré, rayons qui tournent, bokeh)
  "board" : tableau noir dans le salon
table(d, t) : table dressée (nappe, assiettes, verres, bougie dont la flamme vacille).
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 720, 1280
INK = (24, 24, 32)
GOLD = (255, 209, 102)
NV = 12          # variantes animées
VFPS = 5         # changement de variante par seconde

def _grad(c0, c1, h=H):
    k = np.linspace(0, 1, h)[:, None, None]
    a = (np.array(c0)[None, None, :] * (1 - k) + np.array(c1)[None, None, :] * k)
    return np.repeat(a, W, axis=1)

def _radial(cx, cy, rx, ry, power=2.0):
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
    return np.clip(1 - r, 0, 1) ** power

def _add_light(im, cx, cy, rx, ry, col, amount, power=2.0):
    a = np.asarray(im).astype(np.float32)
    g = _radial(cx, cy, rx, ry, power)[:, :, None] * np.array(col)[None, None, :] * (amount / 255.0)
    return Image.fromarray(np.clip(a + g, 0, 255).astype(np.uint8))

def _vignette(im, k=0.55):
    a = np.asarray(im).astype(np.float32)
    v = 1 - k * (1 - _radial(W / 2, H / 2 - 80, W * 0.95, H * 0.75, 0.8))
    return Image.fromarray(np.clip(a * v[:, :, None], 0, 255).astype(np.uint8))

# ---------------- salle à manger ----------------
def _room_static():
    a = _grad((44, 36, 78), (70, 44, 70))
    im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
    # papier peint : rayures + motifs losanges discrets
    for x in range(0, W, 48):
        d.rectangle([x, 0, x + 20, 820], fill=(52, 42, 86))
    for y in range(30, 800, 64):
        for x in range(24 + (y // 64 % 2) * 24, W, 48):
            d.polygon([(x, y - 7), (x + 6, y), (x, y + 7), (x - 6, y)], fill=(78, 62, 112))
    # soubassement en bois
    d.rectangle([0, 820, W, 1000], fill=(96, 56, 50)); d.rectangle([0, 812, W, 826], fill=(150, 98, 64))
    for x in range(20, W, 140): d.rectangle([x, 846, x + 110, 980], outline=(70, 40, 36), width=4)
    # parquet en perspective
    d.rectangle([0, 1000, W, H], fill=(120, 76, 48))
    for k in range(-8, 9):
        d.line([(W / 2 + k * 40, 1000), (W / 2 + k * 150, H)], fill=(96, 60, 38), width=3)
    for y in (1050, 1115, 1195):
        d.line([(0, y), (W, y)], fill=(96, 60, 38), width=3)
    d.rectangle([0, 994, W, 1004], fill=(70, 44, 30))
    # tapis rouge à motifs sous la table
    d.ellipse([40, 1010, 680, 1150], fill=(150, 36, 46), outline=(220, 170, 90), width=6)
    d.ellipse([110, 1030, 610, 1130], outline=(220, 170, 90), width=3)
    # horloge (aiguilles dessinées à chaque image)
    d.ellipse([560, 130, 680, 250], fill=(150, 98, 64), outline=INK, width=4)
    d.ellipse([572, 142, 668, 238], fill=(250, 244, 230), outline=INK, width=2)
    for h in range(12):
        a_ = h * math.tau / 12
        d.line([(620 + 40 * math.cos(a_), 190 + 40 * math.sin(a_)), (620 + 46 * math.cos(a_), 190 + 46 * math.sin(a_))], fill=INK, width=3)
    # étagère, livres, trophée, petite plante
    d.rectangle([420, 330, 690, 346], fill=(150, 98, 64), outline=INK, width=2)
    rnd = random.Random(3); bx = 432
    for c in [(214, 70, 70), (70, 140, 214), (240, 190, 80), (100, 190, 120), (190, 110, 200)]:
        h_ = rnd.randint(54, 80); d.rectangle([bx, 330 - h_, bx + 24, 330], fill=c, outline=INK, width=2)
        d.line([(bx + 4, 330 - h_ + 10), (bx + 20, 330 - h_ + 10)], fill=(255, 240, 200), width=2); bx += 28
    d.polygon([(600, 330), (612, 296), (628, 296), (640, 330)], fill=GOLD, outline=INK)  # trophée
    d.ellipse([598, 268, 642, 304], fill=GOLD, outline=INK, width=2)
    d.rectangle([652, 300, 680, 330], fill=(200, 110, 70), outline=INK, width=2)
    for k in range(3): d.ellipse([650 + k * 10, 270 + (k % 2) * 6, 670 + k * 10, 300], fill=(80, 170, 100))
    # tableau : coucher de soleil
    d.rectangle([450, 400, 650, 540], fill=(150, 98, 64), outline=INK, width=4)
    for y in range(412, 528):
        k = (y - 412) / 116; d.line([(462, y), (638, y)], fill=(int(250 - 40 * k), int(150 - 60 * k), int(90 + 40 * k)))
    d.ellipse([520, 450, 570, 500], fill=(255, 230, 140))
    d.polygon([(462, 528), (520, 480), (570, 510), (638, 470), (638, 528)], fill=(60, 40, 70))
    return im

def _window(d, phase):
    x0, y0, x1, y1 = 34, 150, 270, 520
    d.rectangle([x0 - 14, y0 - 14, x1 + 14, y1 + 14], fill=(150, 98, 64), outline=INK, width=4)
    for y in range(y0, y1):
        k = (y - y0) / (y1 - y0); d.line([(x0, y), (x1, y)], fill=(int(20 + 40 * k), int(22 + 20 * k), int(70 + 40 * k)))
    rnd = random.Random(11)
    for _ in range(26):
        sx, sy = rnd.randint(x0, x1), rnd.randint(y0, y0 + 160)
        if (rnd.random() + phase * 0.13) % 1 > 0.25: d.point((sx, sy), fill=(255, 255, 230)); d.point((sx + 1, sy), fill=(255, 255, 230))
    d.ellipse([190, 180, 240, 230], fill=(255, 246, 210)); d.ellipse([205, 176, 250, 222], fill=(int(20 + 40 * 0.1), 26, 76))  # croissant de lune
    for layer, (col, lit, base) in enumerate((((44, 40, 90), 0.25, 0), ((26, 22, 54), 0.5, 1))):
        rnd = random.Random(20 + layer); x = x0
        while x < x1:
            bw = rnd.randint(30, 56); bh = rnd.randint(120, 260) - layer * 40
            d.rectangle([x, y1 - bh, min(x + bw, x1), y1], fill=col)
            for wy in range(y1 - bh + 12, y1 - 8, 22):
                for wx in range(x + 6, min(x + bw, x1) - 8, 14):
                    v = rnd.random()
                    on = v < lit and ((v * 1000 + phase) % 7) > 0.6
                    if on: d.rectangle([wx, wy, wx + 6, wy + 9], fill=(255, 205, 110) if v < lit * 0.8 else (170, 220, 255))
            x += bw + 3
    d.line([(152, y0), (152, y1)], fill=(150, 98, 64), width=10); d.line([(x0, 335), (x1, 335)], fill=(150, 98, 64), width=10)
    # rideaux bordeaux avec plis
    for side in (-1, 1):
        cx = x0 - 6 if side < 0 else x1 + 6
        pts = [(cx - side * 0, 120), (cx + side * 70, 120)]
        d.polygon([(cx - side * 30, 110), (cx + side * 40, 110), (cx + side * 26, 560), (cx - side * 40, 580)], fill=(150, 30, 50), outline=INK)
        for k in range(3): d.line([(cx + side * (k * 22 - 10), 120), (cx + side * (k * 16 - 20), 560)], fill=(110, 20, 40), width=4)
    d.rectangle([0, 104, 316, 116], fill=(200, 160, 80), outline=INK, width=2)  # tringle

def _lamp(im, pulse):
    d = ImageDraw.Draw(im)
    d.line([(360, 0), (360, 120)], fill=INK, width=4)
    d.polygon([(300, 190), (420, 190), (390, 120), (330, 120)], fill=(240, 180, 70), outline=INK)
    d.ellipse([344, 182, 376, 204], fill=(255, 250, 220))
    im = _add_light(im, 360, 640, 520, 560, (255, 170, 80), 105 * pulse, 1.5)   # flaque de lumière chaude
    im = _add_light(im, 360, 200, 160, 110, (255, 220, 150), 90 * pulse, 2.0)  # halo de l'abat-jour
    return im

def _big_plant(d):
    d.polygon([(600, 900), (690, 900), (675, 1000), (615, 1000)], fill=(200, 110, 70), outline=INK)
    for k, (ang, ln) in enumerate(((-1.0, 150), (-0.55, 190), (-0.1, 210), (0.35, 180), (0.8, 140))):
        bx, by = 645, 900
        tx, ty = bx + ln * math.sin(ang), by - ln * math.cos(ang)
        d.line([(bx, by), (tx, ty)], fill=(40, 110, 60), width=5)
        d.ellipse([tx - 34, ty - 22, tx + 34, ty + 22], fill=(60, 150, 90) if k % 2 else (80, 175, 105), outline=INK, width=2)

_ROOM = None
def _room_variants():
    global _ROOM
    if _ROOM: return _ROOM
    base = _room_static(); out = []
    for p in range(NV):
        im = base.copy(); d = ImageDraw.Draw(im); _window(d, p); _big_plant(d)
        im = _lamp(im, 1.0 + 0.04 * math.sin(p / NV * math.tau))
        out.append(_vignette(im, 0.5))
    _ROOM = out; return out

def _clock(d, t):
    s = (t * 6) % 60; m = (17 + t / 10) % 60
    for ang, ln, w in ((m / 60 * math.tau, 30, 4), (s / 60 * math.tau, 40, 2)):
        d.line([(620, 190), (620 + ln * math.sin(ang), 190 - ln * math.cos(ang))], fill=INK if w > 2 else (214, 40, 40), width=w)
    d.ellipse([616, 186, 624, 194], fill=INK)

# ---------------- fond studio des cartons ----------------
_FINAL = None
def _final_variants():
    global _FINAL
    if _FINAL: return _FINAL
    base = Image.fromarray(_grad((58, 30, 96), (14, 16, 44)).astype(np.uint8))
    d = ImageDraw.Draw(base)
    for y in range(0, H, 90):  # motif « € » très discret
        for x in range(30 + (y // 90 % 2) * 45, W, 90):
            d.text((x, y), "€", fill=(66, 44, 104))
    rnd = random.Random(5)
    bok = [(rnd.randint(0, W), rnd.randint(0, H), rnd.randint(10, 46), rnd.random()) for _ in range(22)]
    out = []
    for p in range(NV):
        im = base.copy()
        rays = Image.new("L", (W, H), 0); rd = ImageDraw.Draw(rays)
        cx, cy = W / 2, 520; rot = p / NV * (math.tau / 16)
        for k in range(16):
            a0 = k * math.tau / 16 + rot
            rd.polygon([(cx, cy), (cx + 1400 * math.cos(a0), cy + 1400 * math.sin(a0)), (cx + 1400 * math.cos(a0 + 0.12), cy + 1400 * math.sin(a0 + 0.12))], fill=26)
        rays = rays.filter(ImageFilter.GaussianBlur(6))
        a = np.asarray(im).astype(np.float32) + np.asarray(rays)[:, :, None].astype(np.float32) * np.array([1.0, 0.8, 0.5])[None, None, :]
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        im = _add_light(im, cx, cy, 520, 520, (255, 180, 90), 55, 1.8)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        for bx, by, r, ph in bok:
            y = (by - p * 6) % H; al = int(30 + 30 * math.sin(ph * 6 + p / NV * math.tau))
            od.ellipse([bx - r, y - r, bx + r, y + r], fill=(255, 220, 150, al))
        ov = ov.filter(ImageFilter.GaussianBlur(3)); im.paste(ov, (0, 0), ov)
        out.append(_vignette(im, 0.45))
    _FINAL = out; return out

_BOARD = None
def _board():
    global _BOARD
    if _BOARD: return _BOARD
    out = []
    for v in _room_variants():
        im = v.copy(); d = ImageDraw.Draw(im)
        d.rounded_rectangle([24, 140, 696, 812], 14, fill=(140, 90, 58), outline=INK, width=5)
        d.rectangle([44, 160, 676, 792], fill=(34, 82, 64))
        sm = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sm)
        for k in range(7): sd.ellipse([80 + k * 85, 600 + (k % 3) * 50, 220 + k * 85, 690 + (k % 3) * 50], fill=(255, 255, 255, 14))
        sm = sm.filter(ImageFilter.GaussianBlur(14)); im.paste(sm, (0, 0), sm); d = ImageDraw.Draw(im)
        d.rectangle([60, 792, 660, 806], fill=(120, 76, 48)); d.rectangle([110, 784, 160, 794], fill=(250, 250, 250)); d.rectangle([180, 786, 210, 794], fill=(255, 209, 102))
        out.append(im)
    _BOARD = out; return out

def bg(name, t):
    k = int(t * VFPS) % NV
    if name == "room":
        im = _room_variants()[k].copy(); _clock(ImageDraw.Draw(im), t); return im
    if name == "final": return _final_variants()[k].copy()
    if name == "board": return _board()[k].copy()
    raise KeyError(name)

def table(d, t=0.0):
    # nappe blanche à liseré rouge
    d.polygon([(60, 900), (660, 900), (680, 960), (40, 960)], fill=(248, 244, 236), outline=INK)
    d.rectangle([40, 960, 680, 1000], fill=(248, 244, 236), outline=INK, width=4)
    d.line([(44, 984), (676, 984)], fill=(214, 40, 40), width=6)
    d.rectangle([90, 1000, 112, 1070], fill=(120, 78, 50), outline=INK, width=2); d.rectangle([608, 1000, 630, 1070], fill=(120, 78, 50), outline=INK, width=2)
    for px in (230, 490):  # assiettes et verres
        d.ellipse([px - 72, 902, px + 72, 932], fill=(255, 255, 255), outline=INK, width=3)
        d.ellipse([px - 46, 908, px + 46, 926], outline=(210, 210, 220), width=2)
        gx = px + 92
        d.polygon([(gx - 12, 868), (gx + 12, 868), (gx + 8, 902), (gx - 8, 902)], fill=(200, 230, 255), outline=INK)
        d.rectangle([gx - 10, 884, gx + 10, 900], fill=(160, 30, 50))
    # bougie au centre, flamme qui vacille
    d.rectangle([352, 856, 368, 910], fill=(250, 240, 220), outline=INK, width=2)
    f = 1 + 0.18 * math.sin(t * 23) + 0.1 * math.sin(t * 37)
    d.ellipse([350, 856 - 30 * f, 370, 860], fill=(255, 190, 60))
    d.ellipse([355, 852 - 18 * f, 365, 858], fill=(255, 250, 200))
