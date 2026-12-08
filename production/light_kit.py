"""Décors clairs (D-019) pour refaire les vidéos 19, 20 et 21 au nouveau style, sans toucher aux scripts d'origine.
Chaque fonction remplace celle du même nom dans le script de base (même signature). Tout est dessiné par code (D-001)."""
import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import render_X09 as E
from rec_base import W, H
from render_R14 import FLOOR
from render_R18 import spot

def _dim(im, a):
    if a: im.paste(Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), a * 0.3))
    return ImageDraw.Draw(im)

def _sky(im, top, bot):
    d = ImageDraw.Draw(im)
    for y in range(0, H, 6):
        k = y / H; d.rectangle([0, y, W, y + 6], fill=tuple(int(top[i] + (bot[i] - top[i]) * k) for i in range(3)))
    return d

def night(im, tt, seed=1, dim=0.0, place="night"):   # fond clair et chaud, bokeh doux
    d = _sky(im, (232, 222, 206), (204, 190, 172)) if place != "bricks" else _sky(im, (220, 206, 194), (192, 174, 162))
    rnd = random.Random(seed)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); q = ImageDraw.Draw(lay)
    for j in range(14):
        x, y, r = rnd.randint(0, W), rnd.randint(0, 800), rnd.randint(30, 80)
        a = int(36 + 26 * math.sin(tt * 1.3 + j))
        q.ellipse([x - r, y - r, x + r, y + r], fill=rnd.choice([(255, 226, 170), (255, 244, 226), (236, 214, 200)]) + (a,))
    im.paste(Image.alpha_composite(im.convert("RGBA"), lay.filter(ImageFilter.GaussianBlur(14))).convert("RGB"))
    return _dim(im, dim)

def stage(im, tt, cx=360, dim=0.0):   # scène « idée » : bleu ardoise clair + projecteur chaud (texte blanc encore lisible)
    d = ImageDraw.Draw(im)
    for y in range(0, H, 8): d.rectangle([0, y, W, y + 8], fill=(int(70 + 22 * y / H), int(84 + 18 * y / H), int(112 + 8 * y / H)))
    d.line([(0, FLOOR + 140), (W, FLOOR + 140)], fill=(130, 140, 166), width=3)
    spot(im, cx, 80, 300, 95)
    return _dim(im, dim)

def road_bg(im, tt, dim=0.0, move=0.0):   # trajet de jour : ciel clair, immeubles, route
    d = _sky(im, (178, 210, 236), (226, 234, 240))
    d.ellipse([540, 70, 650, 180], fill=(255, 238, 180))
    for j in range(9):
        x = j * 90 - 20; hh = 140 + (j * 73) % 170
        d.rectangle([x, FLOOR - 60 - hh, x + 78, FLOOR - 60], fill=(214, 200, 186) if j % 2 else (196, 186, 176))
        for i in range(int(hh / 40)):
            d.rectangle([x + 16, FLOOR - 60 - hh + 16 + i * 40, x + 30, FLOOR - 60 - hh + 30 + i * 40], fill=(150, 176, 200) if (i + j) % 3 else (236, 222, 180))
    d.rectangle([0, FLOOR - 60, W, H], fill=(112, 116, 124)); d.rectangle([0, FLOOR - 64, W, FLOOR - 56], fill=(200, 200, 204))
    off = (move * 400) % 120
    for j in range(8): d.rectangle([j * 120 - off, FLOOR + 70, j * 120 - off + 60, FLOOR + 80], fill=(240, 236, 216))
    return _dim(im, dim)

def map_bg(im, tt, dim=0.0):   # plan de ville clair (teinte moyenne : les étiquettes blanches restent lisibles)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, H], fill=(112, 142, 162))
    for i in range(7):
        for k in range(5): d.rounded_rectangle([20 + k * 140, 120 + i * 130, 130 + k * 140, 220 + i * 130], 10, fill=(134, 166, 150) if (i * 5 + k) % 7 == 3 else (138, 166, 186))
    for k in range(6): d.rectangle([5 + k * 140, 100, 15 + k * 140, 1000], fill=(196, 210, 220))
    for i in range(8): d.rectangle([0, 105 + i * 130, W, 115 + i * 130], fill=(196, 210, 220))
    return _dim(im, dim)

def resto(im, tt, dim=0.0):   # resto chaleureux et éclairé
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, H], fill=(150, 112, 88))
    for j in range(9): d.rectangle([j * 84, 0, j * 84 + 6, FLOOR], fill=(166, 126, 98))
    d.rectangle([0, FLOOR - 20, W, H], fill=(104, 76, 62))
    for x in (180, 540):
        d.line([(x, 0), (x, 150)], fill=(60, 46, 40), width=4); d.chord([x - 70, 120, x + 70, 210], 180, 360, fill=(255, 220, 150))
    g = E.glow_layer(lambda q: [q.ellipse([x - 100, 150, x + 100, 280], fill=(255, 210, 140, 160)) for x in (180, 540)], 40); im.paste(g, (0, 0), g)
    spot(im, 360, 160, 360, 60)
    return _dim(im, dim)

def cafe(im, tt, dim=0.0):   # café de jour, grande vitrine
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, H], fill=(206, 196, 180))
    d.rectangle([60, 160, 660, 520], fill=(196, 222, 236)); d.rectangle([60, 160, 660, 520], outline=(120, 100, 84), width=14); d.line([(360, 160), (360, 520)], fill=(120, 100, 84), width=10)
    g = E.glow_layer(lambda q: q.rectangle([60, 160, 660, 520], fill=(255, 255, 255, 90)), 40); im.paste(g, (0, 0), g)
    d = ImageDraw.Draw(im); d.rectangle([0, FLOOR - 20, W, H], fill=(150, 124, 102))
    return _dim(im, dim)

def meeting(im, tt, dim=0.0):   # salle de réunion claire, baie vitrée
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, FLOOR + 40], fill=(214, 220, 226)); d.rectangle([0, FLOOR + 40, W, H], fill=(150, 150, 156))
    d.rectangle([600, 100, W, FLOOR], fill=(200, 224, 240)); d.line([(660, 100), (660, FLOOR)], fill=(170, 176, 186), width=6)
    d.rectangle([140, 120, 580, 360], fill=(248, 250, 252)); d.rectangle([140, 120, 580, 360], outline=(130, 136, 150), width=10)
    for j, hh in enumerate((90, 140, 60, 170)): d.rectangle([200 + j * 90, 330 - hh, 250 + j * 90, 330], fill=(110, 150, 200))
    g = E.glow_layer(lambda q: q.rectangle([600, 100, W, FLOOR], fill=(255, 255, 255, 80)), 40); im.paste(g, (0, 0), g)
    return _dim(im, dim)

_BAND = Image.new("L", (W, H), 0); _qb = ImageDraw.Draw(_BAND)
for _y in range(930, 1100): _qb.line([(0, _y), (W, _y)], fill=int(175 * min(1, (_y - 930) / 45, (1100 - _y) / 45)))
def grade_light(im):   # D-019 : bande sombre sous les sous-titres + étalonnage clair
    im.paste(Image.composite(Image.new("RGB", (W, H), (30, 38, 50)), im, _BAND))
    im = ImageEnhance.Brightness(im).enhance(1.06); im = ImageEnhance.Color(im).enhance(0.96)
    return ImageEnhance.Contrast(im).enhance(1.05)

def office(im, tt, table=True, dim=0.0):   # bureau de jour, baie vitrée sur la ville
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, FLOOR + 40], fill=(222, 222, 218)); d.rectangle([0, FLOOR + 40, W, H], fill=(166, 160, 152))
    d.rectangle([60, 150, 660, 470], fill=(186, 214, 236))
    for j in range(7):
        x = 70 + j * 86; hh = 120 + (j * 57) % 140
        d.rectangle([x, 470 - hh, x + 70, 470], fill=(210, 214, 222) if j % 2 else (196, 202, 214))
        for i in range(int(hh / 34)):
            for k in range(2): d.rectangle([x + 12 + k * 30, 470 - hh + 12 + i * 34, x + 26 + k * 30, 470 - hh + 26 + i * 34], fill=(160, 184, 206))
    for x in (60, 260, 460, 660): d.rectangle([x - 5, 150, x + 5, 470], fill=(150, 154, 164))
    d.rectangle([55, 145, 665, 155], fill=(150, 154, 164)); d.rectangle([55, 465, 665, 475], fill=(150, 154, 164))
    g = E.glow_layer(lambda q: q.rectangle([60, 150, 660, 470], fill=(255, 255, 255, 70)), 40); im.paste(g, (0, 0), g)
    d = ImageDraw.Draw(im)
    if table:
        d.rounded_rectangle([40, FLOOR - 40, 680, FLOOR + 10], 12, fill=(176, 140, 108)); d.rectangle([80, FLOOR + 10, 100, FLOOR + 120], fill=(130, 100, 80)); d.rectangle([620, FLOOR + 10, 640, FLOOR + 120], fill=(130, 100, 80))
    return _dim(im, dim)
