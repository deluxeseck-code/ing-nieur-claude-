"""EXPLIQUÉ n° 31, version « maison » (17/12/2026) : un seul lieu, la caméra s'y promène (D-016 à D-022).

Consigne de l'utilisateur (vidéo 30) : « Dans un endroit où tout se passe quasiment, les caméras tournent, des rotations,
des zooms arrière, avant, monte, descend, transit, et ainsi de suite. » Ici, le lieu est la maison de la famille, le soir.

Un seul grand séjour (4400 × 2160 points) où tout est installé, de gauche à droite : la bibliothèque (livres et jeux),
le fauteuil et l'horloge, l'album (une grande photo encadrée : les parents et Adam bébé), la table du dîner (les parents
assis, Adam et Noé debout devant), la télé (les chiffres des études), la porte d'entrée, la fenêtre (la ville au
crépuscule : les emplois des deux frères, sur des toits de plus en plus hauts). La caméra ne coupe jamais (world_camera) :
elle avance, recule, monte, descend, traverse la pièce et pivote ; pour les chiffres, le souvenir et la vie d'adulte,
elle plonge dans la télé, l'album ou la fenêtre, puis en ressort. Dans la télé, les écrans glissent l'un après l'autre
(pas de coupe). Noé va voir la télé pendant l'étude européenne, puis revient à table pendant « point de départ ».
Hook « iris » (D-019 ; la vidéo 30 avait « glitch » en version REC et « caméra » en version maison).
Tout est dessiné par code (D-001). La 1re image reste la couverture (videos/X31_couverture.png, faite dans ce
séjour par « python3 covers.py 31 » : à refaire avant le rendu si le décor change).

Usage : python3 render_R31_maison.py SORTIE.mp4
        python3 render_R31_maison.py --planche t1,t2,… SORTIE.png   (images choisies, pour vérifier)
        python3 render_R31_maison.py --monde SORTIE.png [--cadres]   (le séjour vu d'un coup ; --cadres : cadrage de chaque plan)
        python3 render_R31_maison.py --check                          (cadrages, et quelques images par plan)
"""
import os, sys, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import render_R31 as R
import rec_base as RB
import camera_rig as CR
import world_camera as WC
from world_camera import K

HERE = os.path.dirname(os.path.abspath(__file__))
COVER = os.path.join(HERE, "..", "videos", "X31_couverture.png")
E, P, V = R.E, R.P, R.V
W, H = R.W, R.H
tag, font, ease, back, pop_k = R.tag, R.font, R.ease, R.back, R.pop_k
ADC, NOC, CORAL, GOLD, WHITE, INK, MINT, VIOLET, RECRED, CAFB = R.ADC, R.NOC, R.CORAL, R.GOLD, R.WHITE, R.INK, R.MINT, R.VIOLET, R.RECRED, R.CAFB
T = V.T
SPAN = {p[1]: (p[0], p[3]) for p in V.PLANS}

# ---------- le séjour (coordonnées du monde) ----------
WW, WH = 4400, 2160
CEIL, BASE = 84, 1362              # bas de la corniche, pied du mur
FEET = 1490                        # « pieds » des frères debout : têtes vers y = 1030, chaussures vers y = 1630
ADAM_X, NOE_X = 1830, 2370         # Adam et Noé, debout devant la table
PERE_X, MERE_X = 1995, 2205        # les parents, assis derrière la table
NOE_TV = 2800                      # Noé à côté de la télé
TABLE = (1740, 1232, 2460)         # table : x0, bord avant du plateau, x1
LAMP_X = 2100                      # suspension au-dessus de la table
CLK = (760, 470, 92)               # horloge, au-dessus du fauteuil
SHELF = (120, 300, 560, 1420)      # bibliothèque : x0, haut, x1, bas
P_ALB, P_TV, P_WIN = (1010, 480, 300), (2980, 430, 340), (3740, 450, 330)   # portails (x0, y0, largeur ; format 9:16)
DOOR = (3470, 560, 3630)
TV_SEQ = ["numbers", "norway", "usa", "study", "gap14", "closed"]


def _portal_box(p):
    x0, y0, w = p; return x0, y0, x0 + w, y0 + H * w / W


# ---------- décor fixe (dessiné une fois) ----------
def _glow(im, box, col, alpha, blur, shape="rect"):
    x0, y0, x1, y1 = box; m = int(blur * 3)
    lay = Image.new("RGBA", (int(x1 - x0) + 2 * m, int(y1 - y0) + 2 * m), col + (0,))
    q = ImageDraw.Draw(lay); (q.rectangle if shape == "rect" else q.ellipse)([m, m, m + x1 - x0, m + y1 - y0], fill=col + (alpha,))
    lay = lay.filter(ImageFilter.GaussianBlur(blur)); im.paste(lay, (int(x0) - m, int(y0) - m), lay)


def _plant(d, x, base, s=1.0):
    d.rounded_rectangle([x - 40 * s, base - 100 * s, x + 40 * s, base], int(10 * s), fill=(196, 118, 88))
    d.rectangle([x - 46 * s, base - 108 * s, x + 46 * s, base - 92 * s], fill=(180, 104, 78))
    for dx, dy, rx, ry in ((-30, -150, 24, 52), (0, -196, 24, 56), (30, -144, 24, 50), (-12, -116, 20, 44), (18, -236, 18, 42), (-34, -214, 18, 40)):
        d.ellipse([x + (dx - rx) * s, base - 100 * s + (dy - ry) * s, x + (dx + rx) * s, base - 100 * s + (dy + ry) * s],
                  fill=(92, 146, 98) if dx <= 0 else (80, 132, 88))


BOOKS = [(176, 84, 72), (72, 104, 150), (214, 176, 96), (96, 140, 110), (150, 92, 130), (226, 214, 190), (90, 86, 110), (200, 120, 70)]


def _bookshelf(d):
    x0, top, x1, bot = SHELF
    d.rectangle([x0 - 16, top - 20, x1 + 16, bot], fill=(146, 106, 76)); d.rectangle([x0, top, x1, bot - 30], fill=(112, 80, 58))
    r = random.Random(7)
    for k in range(5):
        y = top + 20 + k * 212; floor_y = y + 190
        d.rectangle([x0, floor_y, x1, floor_y + 16], fill=(160, 118, 84))
        x = x0 + 12
        while x < x1 - 40:
            if k == 3 and 330 < x < 520:   # étagère des jeux : boîtes posées à plat
                for j, (c, hh) in enumerate((((196, 70, 64), 34), ((70, 120, 170), 30), ((230, 190, 90), 36))):
                    d.rounded_rectangle([x, floor_y - hh * (j + 1) - 2 * j, x + 170, floor_y - hh * j - 2 * j], 4, fill=c)
                d.text((x + 85, floor_y - 17), "JEU", font=font(18), fill=WHITE, anchor="mm")
                x += 190; continue
            w = r.randint(20, 36); h = r.randint(120, 175); c = r.choice(BOOKS)
            lean = r.random() < 0.08
            if lean: d.polygon([(x, floor_y), (x + w, floor_y), (x + w + 26, floor_y - h), (x + 26, floor_y - h)], fill=c); x += w + 30; continue
            d.rectangle([x, floor_y - h, x + w, floor_y], fill=c)
            d.line([(x + 4, floor_y - h + 16), (x + w - 4, floor_y - h + 16)], fill=tuple(min(255, v + 40) for v in c), width=3)
            x += w + 2


def _armchair(d, x0, x1, base):
    col, dark, light = (196, 150, 74), (170, 126, 60), (214, 172, 96)
    for lx in (x0 + 34, x1 - 54): d.rectangle([lx, base - 40, lx + 20, base], fill=(96, 72, 54))
    d.rounded_rectangle([x0 + 40, base - 380, x1 - 40, base - 150], 60, fill=col)
    d.rounded_rectangle([x0 + 60, base - 360, x1 - 60, base - 180], 50, fill=light)
    d.rounded_rectangle([x0 + 20, base - 190, x1 - 20, base - 40], 34, fill=dark)
    for ax in (x0, x1 - 90): d.rounded_rectangle([ax, base - 280, ax + 90, base - 40], 40, fill=col)


def _background():
    im = Image.new("RGB", (WW, WH), (226, 212, 192)); d = ImageDraw.Draw(im)
    top, bot = (210, 194, 172), (232, 218, 198)
    for y in range(CEIL, BASE, 6):
        k = min(1.0, (y - CEIL) / 760); d.rectangle([0, y, WW, y + 6], fill=tuple(int(top[i] + (bot[i] - top[i]) * k) for i in range(3)))
    lay = Image.new("L", (WW, WH), 0); q = ImageDraw.Draw(lay)   # papier peint à rayures discrètes
    for x in range(0, WW, 72): q.rectangle([x, CEIL, x + 30, BASE], fill=14)
    im.paste(Image.new("RGB", (WW, WH), (150, 120, 96)), (0, 0), lay); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, WW, CEIL], fill=(244, 238, 228))
    d.rectangle([0, CEIL - 14, WW, CEIL + 6], fill=(250, 246, 238)); d.line([(0, CEIL + 7), (WW, CEIL + 7)], fill=(204, 192, 176), width=3)
    # sol : parquet en perspective, tapis sous la table
    d.rectangle([0, BASE, WW, WH], fill=(170, 128, 94))
    for x in range(-1700, WW + 1700, 116): d.line([(x, BASE), (x + (x - LAMP_X) * 0.6, WH)], fill=(156, 116, 84), width=3)
    for j in range(10): d.line([(0, BASE + 2 + j * 4), (WW, BASE + 2 + j * 4)], fill=tuple(int(c * (0.86 + 0.014 * j)) for c in (170, 128, 94)), width=4)
    d.polygon([(1560, 1440), (2640, 1440), (2780, 1780), (1420, 1780)], fill=(132, 64, 60))
    d.polygon([(1590, 1454), (2610, 1454), (2740, 1766), (1460, 1766)], fill=(176, 96, 78))
    d.polygon([(1640, 1478), (2560, 1478), (2670, 1742), (1530, 1742)], fill=(150, 78, 66))
    d.rectangle([0, BASE - 18, WW, BASE + 2], fill=(248, 242, 232)); d.line([(0, BASE - 18), (WW, BASE - 18)], fill=(218, 206, 190), width=2)
    # ombres portées (une couche floutée)
    sh = Image.new("L", (WW, WH), 0); q = ImageDraw.Draw(sh)
    for p, m in ((P_ALB, 30), (P_TV, 18), (P_WIN, 22)):
        x0, y0, x1, y1 = _portal_box(p); q.rectangle([x0 - m + 10, y0 - m + 14, x1 + m + 10, y1 + m + 14], fill=255)
    q.rectangle([SHELF[0] - 6, SHELF[1] - 10, SHELF[2] + 30, SHELF[3]], fill=200)
    q.rectangle([2930, 1150, 3400, 1410], fill=220); q.rectangle([DOOR[0] - 20, DOOR[1] - 20, DOOR[2] + 30, BASE], fill=160)
    q.rectangle([TABLE[0] + 20, 1240, TABLE[2] + 20, 1470], fill=150)
    im.paste(Image.new("RGB", (WW, WH), (112, 86, 64)), (0, 0), sh.filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * 0.22)))
    # lumières du soir : suspension, lampe du fauteuil, fenêtre
    _glow(im, (LAMP_X - 520, 560, LAMP_X + 520, 1300), (255, 226, 170), 95, 90, "ellipse")
    _glow(im, (840, 980, 1120, 1260), (255, 226, 170), 90, 50, "ellipse")
    x0, y0, x1, y1 = _portal_box(P_WIN); _glow(im, (x0 - 90, y0 - 60, x1 + 90, y1 + 220), (250, 210, 190), 90, 70)
    d = ImageDraw.Draw(im)
    # bibliothèque, fauteuil, lampe d'appoint, horloge
    _bookshelf(d)
    _armchair(d, 590, 930, 1470)
    d.rounded_rectangle([950, 1300, 1110, 1316], 5, fill=(150, 112, 82)); d.rectangle([1020, 1316, 1040, 1460], fill=(130, 98, 72))
    d.rectangle([1024, 1180, 1036, 1300], fill=(110, 100, 90)); d.polygon([(985, 1180), (1075, 1180), (1060, 1110), (1000, 1110)], fill=(236, 206, 150))
    # l'album : grand cadre en bois, passe-partout clair, petite plaque
    x0, y0, x1, y1 = _portal_box(P_ALB)
    d.rectangle([x0 - 34, y0 - 34, x1 + 34, y1 + 34], fill=(120, 84, 56)); d.rectangle([x0 - 26, y0 - 26, x1 + 26, y1 + 26], fill=(98, 66, 44))
    d.rectangle([x0 - 16, y0 - 16, x1 + 16, y1 + 16], fill=(250, 246, 238)); d.rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], fill=(206, 196, 182))
    d.rounded_rectangle([(x0 + x1) / 2 - 70, y1 + 44, (x0 + x1) / 2 + 70, y1 + 74], 6, fill=(200, 170, 104))
    d.text(((x0 + x1) / 2, y1 + 59), "SOUVENIRS", font=font(16), fill=(90, 64, 30), anchor="mm")
    for (fx0, fy0, fx1, fy1), c in (((1370, 520, 1500, 680), (196, 214, 232)), ((1370, 730, 1500, 860), (230, 206, 180)), ((1540, 610, 1640, 740), (206, 226, 196))):
        d.rectangle([fx0 - 10, fy0 - 10, fx1 + 10, fy1 + 10], fill=(150, 112, 80)); d.rectangle([fx0, fy0, fx1, fy1], fill=c)
        cx, cy = (fx0 + fx1) / 2, (fy0 + fy1) / 2
        for dx in (-22, 22): d.ellipse([cx + dx - 14, cy - 30, cx + dx + 14, cy - 2], fill=(206, 158, 120)); d.rounded_rectangle([cx + dx - 20, cy, cx + dx + 20, cy + 40], 12, fill=(110, 120, 150) if dx < 0 else (190, 110, 80))
    # la table : chaises derrière les parents (le reste de la table est dessiné devant eux, à chaque image)
    for x in (PERE_X, MERE_X):
        d.rectangle([x - 86, 1146, x - 70, 1240], fill=(126, 88, 60)); d.rectangle([x + 70, 1146, x + 86, 1240], fill=(126, 88, 60))
        d.rounded_rectangle([x - 92, 1132, x + 92, 1156], 8, fill=(146, 104, 72))
    # la suspension
    d.line([(LAMP_X, CEIL + 6), (LAMP_X, 540)], fill=(80, 74, 70), width=4)
    d.polygon([(LAMP_X - 46, 540), (LAMP_X + 46, 540), (LAMP_X + 110, 624), (LAMP_X - 110, 624)], fill=(44, 92, 88))
    d.chord([LAMP_X - 60, 606, LAMP_X + 60, 640], 0, 180, fill=(255, 244, 214))
    # télé et son meuble, plante
    x0, y0, x1, y1 = _portal_box(P_TV); cx = (x0 + x1) / 2
    d.rounded_rectangle([2920, 1150, 3380, 1176], 6, fill=(120, 88, 66)); d.rectangle([2934, 1176, 3366, 1404], fill=(150, 114, 86))
    for xx in (3078, 3222): d.line([(xx, 1186), (xx, 1396)], fill=(124, 94, 70), width=3)
    for xx in (3058, 3098, 3202, 3242): d.ellipse([xx - 5, 1286, xx + 5, 1296], fill=(96, 72, 54))
    d.rectangle([cx - 20, y1 + 16, cx + 20, 1146], fill=(58, 60, 70)); d.rounded_rectangle([cx - 86, 1138, cx + 86, 1150], 5, fill=(58, 60, 70))
    d.rounded_rectangle([x0 - 18, y0 - 18, x1 + 18, y1 + 18], 14, fill=(26, 28, 36)); d.rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], fill=(12, 12, 16))
    d.ellipse([cx - 4, y1 + 7, cx + 4, y1 + 15], fill=(200, 60, 50))
    _plant(d, 3440, 1430, 1.2)
    # porte d'entrée
    x0, y0, x1 = DOOR
    d.rectangle([x0 - 18, y0 - 18, x1 + 18, BASE - 16], fill=(246, 240, 230)); d.rectangle([x0, y0, x1, BASE - 16], fill=(150, 104, 70))
    for yy in (y0 + 40, y0 + 420): d.rectangle([x0 + 22, yy, x1 - 22, yy + 330], outline=(126, 86, 58), width=6)
    d.ellipse([x1 - 34, 960, x1 - 18, 976], fill=(220, 190, 110))
    # la fenêtre (la ville), rideaux, radiateur
    x0, y0, x1, y1 = _portal_box(P_WIN)
    d.rectangle([x0 - 22, y0 - 22, x1 + 22, y1 + 22], fill=(250, 248, 242)); d.rectangle([x0 - 4, y0 - 4, x1 + 4, y1 + 4], fill=(214, 212, 206))
    d.rounded_rectangle([x0 - 46, y1 + 18, x1 + 46, y1 + 40], 4, fill=(246, 240, 230)); d.line([(x0 - 46, y1 + 40), (x1 + 46, y1 + 40)], fill=(206, 196, 182), width=3)
    d.rounded_rectangle([x0 + 20, 1110, x1 - 20, 1290], 10, fill=(240, 238, 232))
    for xx in range(int(x0) + 40, int(x1) - 30, 28): d.line([(xx, 1120), (xx, 1280)], fill=(214, 210, 202), width=6)
    for cx0 in (x0 - 122, x1 + 30):
        d.rounded_rectangle([cx0, 404, cx0 + 92, 1342], 26, fill=(150, 160, 186))
        for k in range(1, 4): d.line([(cx0 + k * 23, 420), (cx0 + k * 23 + (6 if k % 2 else -6), 1330)], fill=(130, 140, 168), width=4)
    d.rounded_rectangle([x0 - 146, 390, x1 + 146, 402], 5, fill=(110, 92, 74))
    for ex in (x0 - 152, x1 + 138): d.ellipse([ex, 386, ex + 14, 406], fill=(110, 92, 74))
    _plant(d, 4290, 1430, 1.3)
    return im


# ---------- contenus des portails ----------
_CACHE = {}
def cached(key, fn):
    if key not in _CACHE: _CACHE[key] = fn()
    return _CACHE[key]


def blank(): return Image.new("RGB", (W, H))


def tv_off():   # télé éteinte : écran sombre et reflet
    im = blank(); d = ImageDraw.Draw(im)
    for y in range(0, H, 8): k = y / H; d.rectangle([0, y, W, y + 8], fill=(int(22 + 10 * k), int(24 + 12 * k), int(32 + 16 * k)))
    d.polygon([(0, 380), (W, -60), (W, 180), (0, 620)], fill=(40, 44, 58))
    return im


def tv_panel(n, tt):   # écran n à l'instant tt (figé à la fin de son plan)
    s0, e = SPAN[n]
    if tt >= e - 0.02: return cached(("tv", n), lambda: tv_panel_live(n, e - 0.02))
    return tv_panel_live(n, tt)


def tv_panel_live(n, tt):
    E.NOW = tt; im = blank(); R.TV[n](V, im, tt); return im


SLIDE = (0.25, 0.15)   # l'écran suivant glisse de 0,25 s avant à 0,15 s après le début de son plan


def tv_feed(tt):
    on = SPAN["numbers"][0] - 0.15
    if tt < on: return cached("tv_off", tv_off)
    i = 0
    for j, n in enumerate(TV_SEQ):
        if tt >= SPAN[n][0] - SLIDE[0]: i = j
    n = TV_SEQ[i]; a = SPAN[n][0]
    if i == 0:   # la télé s'allume : l'image s'ouvre depuis une ligne blanche
        im = tv_panel(n, tt); k = (tt - on) / 0.3
        if k < 1:
            off = cached("tv_off", tv_off).copy(); hh = max(4, int(H * ease(k)))
            m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rectangle([0, H / 2 - hh / 2, W, H / 2 + hh / 2], fill=255)
            off.paste(Image.blend(im, Image.new("RGB", (W, H), (255, 255, 255)), 0.6 * (1 - k)), (0, 0), m); im = off
        return im
    u = (tt - (a - SLIDE[0])) / (SLIDE[0] + SLIDE[1])
    if u >= 1: return tv_panel(n, tt)
    p = CR.smoother(u); old, new = tv_panel(TV_SEQ[i - 1], tt), tv_panel(n, max(tt, a))
    im = blank(); off = int(round(W * p))
    im.paste(old.crop((off, 0, W, H)), (0, 0)); im.paste(new.crop((0, 0, off, H)), (W - off, 0)) if off > 0 else None
    return im


def alb_feed(tt):
    s0, e = SPAN["alone"]
    base = lambda: cached("album", lambda: R.album_photo(V, blank(), 1.0, tags=False))
    if s0 - 0.6 <= tt < e + 0.3:
        im = R.album_photo(V, blank(), tt, tags=True)
        f = (tt - e) / 0.3   # les étiquettes s'effacent pendant que la caméra sort de l'album
        return Image.blend(im, base(), f) if f > 0 else im
    return base()


WIN_PLANS = [n for n in R.CAREER]


def win_feed(tt):
    sw = SPAN["switch"][0]; st_e = SPAN["start"][1]
    if tt < sw - 0.05: return cached("ville", lambda: R.career(V, blank(), 0.0))
    if tt >= st_e + 0.4: return cached("ville_fin", lambda: win_feed_live(st_e + 0.39))
    return win_feed_live(tt)


def win_feed_live(tt):
    E.NOW = tt; j = V.plan_at(tt); s0, name, k, e = V.PLANS[j]
    plan = name if name in WIN_PLANS else None
    im = R.career(V, blank(), tt, plan)
    if j > 0 and tt < s0 + 0.3 and V.PLANS[j - 1][1] in WIN_PLANS:   # les étiquettes du plan précédent s'effacent
        sp, nprev, _, ep = V.PLANS[j - 1]; before = im.copy()
        R.career_tags(V, im, nprev, tt, sp)
        im = Image.blend(before, im, 1.0 - CR.smoother((tt - s0) / 0.3))
    if plan: R.career_tags(V, im, plan, tt, s0)
    return im


# ---------- accessoires animés ----------
def _ov(t, a, b): return max(0.0, min(t, b) - a)


def clock_hours(t):   # 19 h 40 ; l'horloge s'emballe pendant « sur des années »
    return 19.65 + 0.02 * t + 7.0 * _ov(t, SPAN["years"][0] + 0.15, SPAN["years"][1])


def _mix(c, k): return tuple(int(255 + (v - 255) * k) for v in c)   # couleur c posée sur le cadran blanc, à l'opacité k


def clock_sector(d, a20, a30, k):   # secteur doré sur le cadran : 20 minutes (plein), prolongé jusqu'à 30 minutes (plus clair)
    x, y, r = CLK; r = r * 0.8
    if a30 > 0: d.pieslice([x - r, y - r, x + r, y + r], -90, -90 + 180 * ease(min(1.0, a30 / 0.35)), fill=_mix((246, 222, 150), k))
    if a20 > 0: d.pieslice([x - r, y - r, x + r, y + r], -90, -90 + 120 * ease(min(1.0, a20 / 0.35)), fill=_mix((232, 184, 80), k))


def clock_hands(d, hours):
    x, y, r = CLK; ah = hours / 12 * 2 * math.pi; am = (hours % 1) * 2 * math.pi
    d.line([(x, y), (x + math.sin(ah) * r * 0.5, y - math.cos(ah) * r * 0.5)], fill=INK, width=max(4, int(r * 0.08)))
    d.line([(x, y), (x + math.sin(am) * r * 0.75, y - math.cos(am) * r * 0.75)], fill=INK, width=max(3, int(r * 0.05)))
    d.ellipse([x - r * 0.07, y - r * 0.07, x + r * 0.07, y + r * 0.07], fill=RECRED)


def props(im, d, tt, view):
    vis = lambda box, m=80: WC.World.visible(box, view, m)
    x, y, r = CLK
    if vis((x - r - 10, y - r - 10, x + r + 10, y + r + 10)):
        P.clock(d, x, y, r, clock_hours(tt))
        a20, e = tt - T(6, "vingt"), SPAN["years"][1]   # le secteur reste jusqu'à « ça compte », puis s'efface
        if a20 > 0 and tt < e + 0.3:
            clock_sector(d, a20, tt - T(6, "trente"), 1.0 if tt < e else 1.0 - (tt - e) / 0.3)
            clock_hands(d, clock_hours(tt))


# ---------- personnages ----------
LEGS_N = [(49.3, 50.9, NOE_TV), (74.6, 76.2, NOE_X)]   # Noé va voir la télé (on est dans l'écran), puis revient à table (on est dans la fenêtre)
EXPR_A = {"hook": ("dot", "smile", 0.4), "faux": ("happy", "smile", 0.2), "intro": ("happy", "smile", 0.3), "adam": ("happy", "smile", 0.1),
          "adam_job": ("happy", "smile", 0.1), "noe": ("dot", "smile", 0.6), "noe_which": ("dot", "smirk", 0.6), "table": ("happy", "smile", 0.2),
          "smile": ("happy", "smile", 0.6), "none": ("dot", "smile", 0.6), "lost": ("dot", "flat", 0.6), "luck": ("dot", "smile", 0.6),
          "dare": ("happy", "smile", 0.6), "askyou": ("happy", "smile", 0.3), "comment": ("happy", "smile", 0.3), "share": ("happy", "big", 0.2),
          "loop": ("happy", "smile", 0.3)}
EXPR_N = {"hook": ("happy", "smile", -0.2), "faux": ("wide", "o", -0.4), "tease": ("dot", "smile", -0.3), "intro": ("happy", "smile", -0.3),
          "adam": ("dot", "smile", -0.6), "adam_job": ("dot", "smile", -0.6), "noe": ("happy", "smile", -0.1), "noe_which": ("happy", "smile", -0.1),
          "table": ("dot", "flat", -0.5), "smile": ("happy", "smirk", -0.2), "none": ("line", "flat", 0.0), "why": ("dot", "flat", 0.0),
          "lost": ("line", "flat", 0.1), "how": ("wide", "o", 0.7), "avg": ("dot", "smile", 0.5), "luck": ("happy", "smile", -0.2),
          "dare": ("happy", "big", -0.2), "askyou": ("happy", "smile", -0.3), "comment": ("happy", "big", -0.3), "share": ("happy", "smile", -0.3),
          "loop": ("happy", "smile", -0.2)}
EXPR_P = {"table": ("dot", "smile", -0.9), "smile": ("happy", "big", 0.9), "numbers": ("dot", "smile", 0.9), "adam": ("dot", "smile", -0.8),
          "adam_job": ("happy", "smile", -0.8), "noe": ("dot", "smile", 0.8), "noe_which": ("dot", "o", 0.8), "faux": ("dot", "smile", -0.5),
          "same": ("happy", "smile", 0.0), "intro": ("happy", "smile", 0.0), "lost": ("dot", "flat", 0.7), "luck": ("dot", "smile", 0.7),
          "dare": ("happy", "smile", 0.7), "askyou": ("happy", "smile", 0.0), "loop": ("happy", "smile", 0.0)}


def pos(t, x0, legs):
    x = x0
    for a, b, x1 in legs:
        if t >= b: x = x1; continue
        if t > a: return x + (x1 - x) * CR.smoother((t - a) / (b - a)), (1 if x1 > x else -1)
        break
    return x, 0


_SH = []
def shadow(im, x, y=1630, w=1.0):
    if not _SH:
        lay = Image.new("RGBA", (300, 80), (40, 24, 16, 0)); ImageDraw.Draw(lay).ellipse([40, 24, 260, 56], fill=(40, 24, 16, 90))
        _SH.append(lay.filter(ImageFilter.GaussianBlur(8)))
    im.paste(_SH[0], (int(x - 150), int(y - 40)), _SH[0])


def seated(im, fn, x, feet, h, ex, m=170):   # parent assis : seulement ce qui dépasse de la table (m différent : ils ne clignent pas ensemble)
    box = (int(x - m), 800, int(x + m), TABLE[1] + 4)
    lay = Image.new("RGBA", (box[2] - box[0], box[3] - box[1]), (0, 0, 0, 0)); q = ImageDraw.Draw(lay)
    hd = fn(q, x - box[0], feet - box[1], h, ex[0], ex[1], ex[2])
    im.paste(lay, box[:2], lay)
    return hd[0] + box[0], hd[1] + box[1], hd[2]


def table_front(im, d, tt):   # plateau (vu un peu d'en haut), couvert, nappe, pieds
    x0, top, x1 = TABLE
    d.polygon([(x0 + 40, top - 34), (x1 - 40, top - 34), (x1, top), (x0, top)], fill=(248, 246, 240))
    for px in (PERE_X, MERE_X):
        d.ellipse([px - 62, top - 30, px + 62, top - 6], fill=(214, 220, 228)); d.ellipse([px - 44, top - 26, px + 44, top - 10], fill=(250, 252, 254))
        d.rectangle([px + 70, top - 46, px + 74, top - 12], fill=(190, 194, 204)); d.rectangle([px - 76, top - 44, px - 72, top - 12], fill=(190, 194, 204))
    d.ellipse([LAMP_X - 70, top - 40, LAMP_X + 70, top - 4], fill=(196, 120, 80)); d.ellipse([LAMP_X - 58, top - 46, LAMP_X + 58, top - 20], fill=(120, 170, 96))
    d.rounded_rectangle([LAMP_X + 120, top - 70, LAMP_X + 150, top - 8], 8, fill=(206, 230, 240), outline=(170, 196, 210), width=3)
    d.rectangle([x0, top, x1, top + 150], fill=(236, 232, 224)); d.line([(x0, top + 2), (x1, top + 2)], fill=(210, 204, 194), width=4)
    for x in range(x0 + 30, x1, 60): d.line([(x, top + 10), (x - 6, top + 146)], fill=(226, 220, 210), width=3)
    for lx in (x0 + 26, x1 - 50): d.rectangle([lx, top + 150, lx + 24, 1470], fill=(120, 86, 60))


def people(im, d, tt, name, k):
    xn, dn = pos(tt, NOE_X, LEGS_N)
    sp = R.SPK[k]
    pdef = ("dot", "smile", -0.7 if sp == "adam" else (0.7 if sp == "noe" else 0.0))
    pe = EXPR_P.get(name, pdef)
    blinkp = (pe[0], pe[1], pe[2] - 0.1)
    hp = seated(im, R.pere, PERE_X, 1478, 405, pe)
    hmr = seated(im, R.mere, MERE_X, 1470, 395, blinkp, m=196)
    table_front(im, d, tt)
    ea = EXPR_A.get(name, ("dot", "smile", 0.3)); en = EXPR_N.get(name, ("dot", "smile", -0.3))
    if dn: en = ("dot", "smile", 0.6 * dn)
    ma = R.talk(V, tt, k, ea[1]) if sp == "adam" else ea[1]
    mn = R.talk(V, tt, k, en[1]) if sp == "noe" else en[1]
    shadow(im, ADAM_X); shadow(im, xn)
    ha = R.adam(d, ADAM_X, FEET, 450, ea[0], ma, ea[2])
    hn = R.noe(d, xn, FEET, 430, en[0], mn, en[2], bob=7 * abs(math.sin(tt * 10)) if dn else 0.0)
    return ha, hn, hp, hmr


def tag_out(im, txt, cx, cy, a, a_out, *args):
    """Étiquette qui apparaît à a = 0 puis s'efface en 0,25 s à partir de a = a_out."""
    if a < 0: return
    f = 1.0 if a < a_out else 1.0 - (a - a_out) / 0.25
    if f <= 0: return
    if f >= 1: tag(im, txt, cx, cy, a, *args); return
    box = (int(max(0, cx - 450)), int(max(0, cy - 160)), int(min(im.width, cx + 450)), int(min(im.height, cy + 160)))
    before = im.crop(box); tag(im, txt, cx, cy, a, *args)
    im.paste(Image.blend(before, im.crop(box), f), box[:2])


def phone_w(d, x, y, k, pressed):
    x0, y0, x1, y1 = P.phone(d, x, y, 0.7 * k, (40, 60, 90))
    d.rounded_rectangle([x0 + 14 * k, y0 + 40 * k, x1 - 14 * k, y0 + 110 * k], int(16 * k), fill=GOLD)
    d.text(((x0 + x1) / 2, y0 + 75 * k), "à mon frère", font=font(max(8, int(22 * k))), fill=INK, anchor="mm")
    d.rounded_rectangle([x0 + 30 * k, y1 - 110 * k, x1 - 30 * k, y1 - 40 * k], int(30 * k), fill=(120, 120, 130) if pressed else CAFB)
    d.text(((x0 + x1) / 2, y1 - 75 * k), "ENVOYÉ" if pressed else "ENVOYER", font=font(max(8, int(26 * k))), fill=WHITE, anchor="mm")


# ---------- étiquettes et objets de chaque plan (posés dans le décor) ----------
# Hauteurs (monde) : visages des frères vers y = 1050 (haut des têtes vers 990) ; étiquettes au-dessus, en rangées
# y = 905, 820 et 740. Les cadrages (F) mettent les visages à 42 % de la hauteur de l'écran : les sous-titres
# passent sur les bustes et la table, et aucune étiquette ne monte sous les boutons du haut de TikTok (y < 150).
def overlays(im, name, tt, s0, e, ha, hn):
    d = ImageDraw.Draw(im); lt = tt - s0
    xn = hn[0]
    if name in ("hook", "faux"):
        a_r = tt - T(0, "riche") + 0.1
        if name == "faux": a_r = 9.0
        k = pop_k(a_r)
        if k > 0.05: R.moneybag(d, NOE_X + 140, 1010, 0.8 * k)
        tag(im, "LE PETIT DERNIER", NOE_X, 905, (tt - T(0, "petit")) if name == "hook" else 9.0, NOC, WHITE, 34, 3)
        tag(im, "LE PLUS RICHE ?", NOE_X, 820, a_r - 0.1, GOLD, INK, 36, -2)
        if name == "faux":
            R.stamp(im, "FAUX", NOE_X + 10, 865, tt - T(0, "Faux"), RECRED, 76, -12)
            tag(im, "EN MOYENNE", ADAM_X, 740, tt - T(0, "moyenne,"), WHITE, INK, 28, -2)
            tag(im, "L'AÎNÉ", ADAM_X, 820, tt - T(0, "l'aîné"), ADC, WHITE, 36, -3)
            a = tt - T(0, "gagne") + 0.05; k = pop_k(a)
            if k > 0.05: R.moneybag(ImageDraw.Draw(im), ADAM_X - 145, 1010, 0.8 * k)
            tag(im, "GAGNE LE PLUS", ADAM_X, 905, a, GOLD, INK, 34, 2)
    elif name == "tease":   # « l'avance » : une jauge qui se vide sur « disparaître », puis « en 10 ans »
        a = tt - T(0, "avance")
        if a > 0:
            k = pop_k(a); x0, x1, y = 1950, 2250, 822
            d.rounded_rectangle([x0 - 6, y - 26 * k, x1 + 6, y + 26 * k], 24, fill=WHITE, outline=(150, 156, 170), width=3)
            f = 1.0 - ease((tt - T(0, "disparaître")) / 0.9)
            if f > 0.02: d.rounded_rectangle([x0, y - 20 * k, x0 + (x1 - x0) * f, y + 20 * k], 20, fill=ADC)
        tag(im, "L'AVANCE DE L'AÎNÉ", 2100, 745, a, ADC, WHITE, 30, -2)
        tag(im, "DISPARAÎT EN 10 ANS", 2100, 905, tt - T(0, "dix"), GOLD, INK, 32, 2)
    elif name == "intro":
        tag(im, "ADAM", ADAM_X - 40, 905, tt - T(1, "Adam,"), ADC, WHITE, 46, -3)
        tag(im, "L'AÎNÉ", ADAM_X - 20, 820, tt - T(1, "l'aîné,"), WHITE, INK, 30, 2)
        tag(im, "NOÉ", NOE_X, 905, tt - T(1, "Noé,"), NOC, WHITE, 46, 3)
        tag(im, "LE PETIT DERNIER", NOE_X, 820, tt - T(1, "petit"), WHITE, INK, 30, -2)
    elif name == "same":
        tag(im, "MÊMES PARENTS", 2100, 920, tt - T(1, "parents,"), GOLD, INK, 34, -2)
        tag(im, "MÊME MAISON", 2100, 600, tt - T(1, "maison."), WHITE, INK, 84, 2)
    elif name in ("adam", "adam_job"):
        a = tt - T(2, "école") if name == "adam" else 9.0
        k = pop_k(a)
        if k > 0.05: R.diploma(d, ADAM_X - 150, 1020, 0.65 * k)
        tag(im, "ÉCOLE D'INGÉNIEUR", ADAM_X + 10, 905, tt - T(2, "d'ingénieur."), ADC, WHITE, 30, -2)
        if name == "adam_job":
            tag(im, "MÉTIER SÉRIEUX", ADAM_X, 820, tt - T(2, "sérieux,"), WHITE, INK, 30, 2)
            tag(im, "SALAIRE STABLE", ADAM_X, 740, tt - T(2, "stable."), GOLD, INK, 32, -2)
    elif name in ("noe", "noe_which"):
        R.bulb(im, NOE_X + 150, 1000, tt - T(3, "projet.") + 0.15 if name == "noe" else 9.0, 0.9)
        tag(im, "UN PROJET", NOE_X, 905, tt - T(3, "lancer"), NOC, WHITE, 34, 3)
        if name == "noe_which":
            tag(im, "LEQUEL ?", NOE_X, 820, tt - T(3, "lequel."), WHITE, INK, 36, -3)
            for j, (qx, qy) in enumerate(((NOE_X - 165, 850), (NOE_X + 245, 880), (NOE_X + 190, 802))):
                a = tt - T(3, "sais") - j * 0.15
                if a > 0: E.slam_text(im, "?", qx, qy, a, 46, GOLD, (-10, 8, -4)[j])
    elif name == "table":
        tag(im, "ON ÉCOUTE ADAM", ADAM_X + 30, 905, tt - T(4, "écoute"), ADC, WHITE, 32, -2)
    elif name == "smile":
        R.bulb(im, NOE_X + 140, 1000, tt - T(4, "idées"), 0.9)
        tag(im, "LES IDÉES DE NOÉ", NOE_X + 10, 860, tt - T(4, "idées"), NOC, WHITE, 30, 3)
        a = tt - T(4, "sourire.") + 0.1
        E.bubble(im, "HA HA !", PERE_X + 20, 950, a, 28, "left")
        E.bubble(im, "HI HI !", MERE_X - 10, 948, a - 0.2, 26, "right")
    elif name == "none":
        tag(im, "LE PETIT DERNIER", NOE_X, 915, lt - 0.05, NOC, WHITE, 32, 3)
        R.stamp(im, "AUCUN AVANTAGE", NOE_X + 10, 830, tt - T(5, "aucun"), RECRED, 38, -8)
    elif name == "why":
        E.slam_text(im, "POURQUOI ?", NOE_X + 25, 840, lt - 0.02, 60, GOLD, -3)
    elif name == "minutes":
        x = CLK[0]
        tag(im, "ÉTATS-UNIS", x, 300, tt - T(6, "États-Unis,"), WHITE, INK, 28, -2)
        tag(im, "À ÂGE ÉGAL", x, 640, tt - T(6, "égal,"), WHITE, INK, 30, 2)
        tag(im, "+20 À 30 MIN / JOUR", x, 730, tt - T(6, "minutes"), GOLD, INK, 36, -2)
        tag(im, "QU'UN 2E ENFANT", x, 822, tt - T(6, "deuxième"), NOC, WHITE, 28, 2)
    elif name == "read":
        a = tt - T(6, "Lecture,") + 0.1; k = pop_k(a)
        if k > 0.05:   # un livre ouvert sort de la bibliothèque
            cx, cy, s = 280, 770, k
            d.polygon([(cx - 150 * s, cy - 70 * s), (cx, cy - 50 * s), (cx, cy + 80 * s), (cx - 150 * s, cy + 60 * s)], fill=(250, 248, 240), outline=(176, 84, 72))
            d.polygon([(cx + 150 * s, cy - 70 * s), (cx, cy - 50 * s), (cx, cy + 80 * s), (cx + 150 * s, cy + 60 * s)], fill=(246, 244, 236), outline=(176, 84, 72))
            for j in range(4):
                for sg in (-1, 1): d.line([(cx + sg * 30 * s, cy - 20 * s + j * 22 * s), (cx + sg * 120 * s, cy - 32 * s + j * 22 * s)], fill=(190, 186, 176), width=max(2, int(4 * s)))
        tag(im, "LECTURE", 280, 640, a - 0.05, WHITE, INK, 34, -3)
        b = tt - T(6, "jeux…") + 0.1
        if b > 0:
            R.die(d, 400, 1000, 0.9 * pop_k(b), 5); R.die(d, 490, 1020, 0.8 * pop_k(b - 0.08), 3)
        tag(im, "JEUX", 450, 900, b - 0.05, GOLD, INK, 34, 3)
    elif name == "years":
        tag(im, "SUR DES ANNÉES", 620, 650, tt - T(6, "années,"), GOLD, INK, 48, -2)
        tag(im, "ÇA COMPTE", 620, 760, tt - T(6, "compte."), CORAL, WHITE, 44, 2)
    elif name == "lost":
        tag(im, "PERDU D'AVANCE ?", NOE_X, 905, tt - T(7, "Noé") - 0.1, NOC, WHITE, 32, -2)   # posée quand la caméra arrive
    elif name == "how":
        E.slam_text(im, "?", xn + 20, 840, tt - T(8, "Comment"), 130, GOLD, 6)
    elif name == "avg":
        tag(im, "CE SONT DES MOYENNES", 2320, 640, tt - T(10, "moyennes"), GOLD, INK, 70, -2)
        tag(im, "CHAQUE FAMILLE EST DIFFÉRENTE", 2320, 770, tt - T(10, "famille"), WHITE, INK, 52, 2)
    elif name == "luck":
        a = tt - T(10, "chance.") + 0.1
        if a > 0:
            R.clover(d, NOE_X + 185, 820, 0.9 * pop_k(a)); R.die(d, NOE_X + 185, 960, 0.9 * pop_k(a - 0.08), 6)
            E.cross(d, NOE_X + 185, 820, 70, (a - 0.2) / 0.15); E.cross(d, NOE_X + 185, 960, 60, (a - 0.3) / 0.15)
        tag(im, "PAS LA CHANCE", NOE_X - 30, 905, tt - T(10, "pas", 2), WHITE, INK, 32, -2)
    elif name == "dare":
        E.slam_text(im, "OSER CHANGER", NOE_X - 20, 815, tt - T(10, "d'oser"), 50, GOLD, -3)
        a = tt - T(10, "mieux.")
        if a > 0: R.arrow(d, NOE_X + 200, 1010, NOE_X + 200, 1010 - 170 * ease(a / 0.35), MINT, 14)
        tag(im, "POUR MIEUX", NOE_X - 10, 905, a, MINT, WHITE, 34, 3)
    elif name == "askyou":
        E.slam_text(im, "ET TOI ?", 2100, 700, lt - 0.02, 84, GOLD, -3)
        tag(im, "L'AÎNÉ", ADAM_X, 905, tt - T(11, "l'aîné,"), ADC, WHITE, 32, -3)
        tag(im, "CELUI DU MILIEU", 2100, 820, tt - T(11, "milieu"), VIOLET, WHITE, 30, 2)
        tag(im, "LE PETIT DERNIER", NOE_X - 50, 905, tt - T(11, "dernier"), NOC, WHITE, 28, 3)
    elif name == "comment":
        k = back((lt - 0.05) / 0.3) if lt < 0.35 else 1.0
        if k > 0.1:
            cx, cy, kk = 2300, 810, min(1.0, k)
            d.rounded_rectangle([cx - 200 * k, cy - 110 * k, cx + 200 * k, cy + 90 * k], int(40 * k), fill=WHITE, outline=(150, 156, 164), width=3)
            d.polygon([(cx + 20 * k, cy + 88 * k), (cx + 70 * k, cy + 150 * k), (cx + 90 * k, cy + 88 * k)], fill=WHITE)
            d.text((cx, cy - 42 * k), "MOI, JE SUIS…", font=font(max(8, int(32 * kk))), fill=INK, anchor="mm")
            d.text((cx, cy + 22 * k), "______", font=font(max(8, int(42 * kk))), fill=CAFB, anchor="mm")
        tag(im, "DIS-LE EN COMMENTAIRE", 2250, 650, lt - 0.05, GOLD, INK, 32, -2)
    elif name == "share":
        k = pop_k(lt)
        if k > 0.05: phone_w(d, 2100, 1040, 0.86 * k, lt > 0.45)
        E.slam_text(im, "ENVOIE ÇA", 2100, 735, lt - 0.02, 72, GOLD, -4)
        tag(im, "À TON FRÈRE OU TA SŒUR", 2100, 808, tt - T(11, "frère"), WHITE, INK, 28, 2)
    elif name == "loop":   # « et abonne-toi. » : bouton entre les deux frères, puis retour au cadre du début
        b = lt - 0.05
        if b > 0:
            kb = back(b / 0.2) if b < 0.2 else 1.0; pressed = b > 0.35; cx, cy = 2100, 905
            if kb > 0.1:
                d.rounded_rectangle([cx - 160 * kb, cy - 50 * kb, cx + 160 * kb, cy + 50 * kb], int(26 * kb), fill=(120, 120, 130) if pressed else R.RECRED)
                d.text((cx, cy), "ABONNÉ" if pressed else "S'ABONNER", font=font(int(36 * min(1, kb))), fill=WHITE, anchor="mm")


def register_sounds():   # sons des plans, calés sur les mots
    s = V.sfx
    V.hook_sounds(); s("pop", T(0, "petit")); s("coin", T(0, "riche"))
    s("stamp", T(0, "Faux")); s("pop", T(0, "l'aîné")); s("cash", T(0, "gagne"))
    s("ui_tick", T(0, "avance")); s("slide_down", T(0, "disparaître")); s("tictac", T(0, "dix"))
    s("ui_tick", T(1, "Adam,")); s("ui_tick", T(1, "Noé,"), key="n"); s("pop", T(1, "parents,")); s("shimmer", T(1, "maison."))
    s("paper", T(2, "école")); s("pop", T(2, "d'ingénieur.")); s("ui_tick", T(2, "sérieux,")); s("ding", T(2, "stable."))
    s("switch", T(3, "projet.") - 0.12); s("shimmer", T(3, "projet.")); s("pop", T(3, "lequel."))
    s("clink", SPAN["table"][0] + 0.1); s("clink", T(4, "Adam.") + 0.2, key="c2"); s("laugh", T(4, "sourire.")); s("clink", T(4, "idées"), key="c3")
    s("switch", SPAN["numbers"][0] - 0.15, key="tv"); s("ui_tick", T(5, "chiffres"))
    s("pop", T(5, "Norvège,")); s("slide_down", T(5, "baisse"))
    for j in range(4): s("ui_tick", T(5, "salaire") - 0.1 + j * 0.18, key=("bar", j))
    s("pop", T(5, "États-Unis,")); s("paper", T(5, "l'avance")); s("cash", T(5, "paie."))
    s("stamp", T(5, "aucun")); s("slam", SPAN["why"][0])
    s("paper", SPAN["alone"][0] + 0.05); s("shimmer", T(6, "seul."))
    s("ui_tick", T(6, "égal,")); s("tictac", T(6, "vingt")); s("pop", T(6, "minutes")); s("ui_tick", T(6, "deuxième"))
    s("paper", T(6, "Lecture,")); s("coin", T(6, "jeux…")); s("tictac", SPAN["years"][0] + 0.15); s("pop", T(6, "années,"))
    s("sting", T(7, "perdu")); s("pop", T(7, "européenne")); s("ui_tick", T(7, "hommes")); s("pop", T(7, "trente"))
    s("pop", T(7, "premier", 1)); s("counter", T(7, "gagnaient")); s("pop", T(7, "quatorze")); s("ding", T(7, "disparu."))
    s("pop", T(8, "Comment"))
    s("pop", SPAN["switch"][0] + 0.05); s("boing", T(9, "tôt") - 0.2); s("cash", T(9, "payés.")); s("boing", T(9, "risque.") - 0.35, key="j2")
    s("hit", T(9, "risque.") + 0.25); s("shimmer", T(9, "placé")); s("paper", T(9, "études.")); s("ui_tick", T(9, "bouge"))
    s("ui_tick", T(10, "moyennes")); s("pop", T(10, "famille")); s("ui_tick", T(10, "point")); s("whoosh", T(10, "arrivée."))
    s("pop", T(10, "chance.")); s("scratch", T(10, "chance.") + 0.25); s("slam", T(10, "d'oser")); s("sparkle", T(10, "mieux."))
    if R.CTA:   # réplique 12, retirée le 17/12/2026
        s("slam", SPAN["askyou"][0]); s("ui_tick", T(11, "l'aîné,")); s("ui_tick", T(11, "milieu")); s("ui_tick", T(11, "dernier"))
        s("plop", SPAN["comment"][0] + 0.05); s("slam", SPAN["share"][0]); s("click", SPAN["share"][0] + 0.45)
        lp = SPAN["loop"][0]; s("click", lp + 0.4, key="sub"); s("sparkle", lp + 0.42)


FADE = {}   # durée d'effacement des étiquettes du plan précédent (0,3 s par défaut)
_BG = []


def draw_world(tt, view):
    if not _BG: _BG.append(_background())
    E.NOW, E.POP = tt, False
    im = _BG[0].copy(); d = ImageDraw.Draw(im)
    for p in PORTALS:
        if WC.World.visible(p.rect(), view, 10):
            pim = RIG.portal_image(p.name, tt) if RIG is not None else p.feed(tt)
            im.paste(pim.resize((round(p.w), round(p.h)), Image.BILINEAR, reducing_gap=2.0), (round(p.x0), round(p.y0)))
    props(im, d, tt, view)
    j = V.plan_at(tt); s0, name, k, e = V.PLANS[j]
    ha, hn, hp, hm = people(im, d, tt, name, k)
    fd = FADE.get(name, 0.3)
    if j > 0 and fd > 0 and tt < s0 + fd:   # les étiquettes du plan précédent s'effacent
        sp, nprev, _, ep = V.PLANS[j - 1]
        bb = tuple(int(v) for v in view); saved = im.crop(bb)
        overlays(im, nprev, tt, sp, ep, ha, hn)
        im.paste(Image.blend(saved, im.crop(bb), 1.0 - CR.smoother((tt - s0) / fd)), bb[:2])
    overlays(im, name, tt, s0, e, ha, hn)
    return im


def post(im, tt):   # hook « iris » : la lumière s'ouvre depuis le centre, juste après la couverture
    a = tt - (RIG.cs if RIG is not None else 0.28)
    if 0 <= a < 0.42:
        r = 150 + 950 * E.ease(a / 0.42); m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).ellipse([W / 2 - r, H * 0.45 - r, W / 2 + r, H * 0.45 + r], fill=255)
        im = Image.composite(im, Image.new("RGB", (W, H), (8, 8, 12)), m.filter(ImageFilter.GaussianBlur(36)))
    return im


# ---------- caméra ----------
# Cadrages : point visé (coordonnées du séjour ; pour les plans dans un portail, coordonnées de la scène 720 × 1280), zoom, inclinaison.
FACE_Y = 1050


def F(t, x, z, r=0.0, k=0.42):   # cadrage sur les visages : ils sont à k × la hauteur de l'écran (au-dessus des sous-titres)
    return K(t, x, FACE_Y + (0.5 - k) * H / z, z, r)


CAM = {
    "hook": [F(0.0, 2100, 0.95), F("petit", 2330, 1.32, 1), F("riche", 2350, 1.45, -2), F(1.0, 2350, 1.46, -2)],
    "faux": [F(0.0, 2350, 1.46, -2), F("Faux", 2340, 1.32, 2), F("l'aîné", 1840, 1.08, -1), F("plus.", 1835, 1.1, 0), F(1.0, 1835, 1.11, 0)],
    "tease": [F(0.0, 2100, 1.0), F("avance", 2100, 1.08, -1), F("dix", 2100, 1.12, 1), F(1.0, 2100, 1.13, 1)],
    "intro": [F(0.0, 2100, 0.95), F("Adam,", 1960, 1.08, -1), F("Noé,", 2240, 1.08, 1), F(1.0, 2240, 1.07, 1)],
    "same": [F(0.0, 2100, 1.15), F("parents,", 2100, 1.3, -1), F("même#2", 2100, 0.66, 0), F(1.0, 2100, 0.64, 0)],
    "adam": [F(0.0, 1880, 1.25), F("d'ingénieur.", 1860, 1.32, -1), F(1.0, 1860, 1.33, -1)],
    "adam_job": [F(0.0, 1860, 1.33, -1), F("sérieux,", 1880, 1.22, 1), F("stable.", 1880, 1.1, 0), F(1.0, 1880, 1.11, 0)],
    "noe": [F(0.0, 2390, 1.25), F("projet.", 2410, 1.32, 1), F(1.0, 2410, 1.33, 1)],
    "noe_which": [F(0.0, 2410, 1.33, 1), F("lequel.", 2420, 1.4, -2), F(1.0, 2420, 1.41, -2)],
    "table": [F(0.0, 2100, 1.0), F("Adam.", 1970, 1.15, -2), F(1.0, 1970, 1.16, -2)],
    "smile": [F(0.0, 2250, 1.05, 2), F("sourire.", 2250, 1.1, 1), F(1.0, 2250, 1.11, 1)],
    "numbers": [K(0.0, 360, 640, 1.0, 0), K("chiffres", 360, 600, 1.06, 1), K("famille.", 360, 640, 1.02, 0), K(1.0, 360, 640, 1.03, 0)],
    "norway": [K(0.0, 360, 640, 1.0, 0), K("Norvège,", 360, 300, 1.3, -1), K("salaire", 360, 600, 1.08, 0), K("naissance.", 360, 620, 1.08, 1), K(1.0, 360, 620, 1.09, 1)],
    "usa": [K(0.0, 360, 320, 1.3, 1), K("l'avance", 230, 560, 1.25, -1), K("paie.", 360, 580, 1.1, 1), K(1.0, 360, 580, 1.11, 1)],
    "none": [F(0.0, 2390, 1.25), F("aucun", 2390, 1.32, -2), F(1.0, 2390, 1.33, -2)],
    "why": [F(0.0, 2390, 1.33, -2), F(1.0, 2390, 1.34, -2)],
    "alone": [K(0.0, 360, 640, 1.0, 0), K("premier", 330, 620, 1.08, -1), K("seul.", 360, 600, 1.12, 1), K(1.0, 360, 600, 1.13, 1)],
    "minutes": [K(0.0, 760, 600, 1.08, 0), K("égal,", 760, 620, 1.12, -1), K("vingt", 760, 560, 1.3, 1), K("deuxième", 760, 620, 1.12, 0), K(1.0, 760, 620, 1.13, 0)],
    "read": [K(0.0, 360, 820, 1.12, -1), K("jeux…", 370, 860, 1.18, 1), K(1.0, 370, 860, 1.19, 1)],
    "years": [K(0.0, 620, 800, 0.84, 0), K("compte.", 640, 800, 0.8, -1), K(1.0, 640, 800, 0.8, -1)],
    "lost": [F(0.0, 2390, 1.25), F("perdu", 2390, 1.36, -2), F(1.0, 2390, 1.37, -2)],
    "study": [K(0.0, 360, 320, 1.25, 0), K("hommes", 360, 520, 1.1, -1), K("trente", 360, 640, 1.12, 1), K(1.0, 360, 640, 1.13, 1)],
    "gap14": [K(0.0, 360, 480, 1.08, 0), K("gagnaient", 330, 600, 1.08, -1), K("quatorze", 400, 580, 1.1, 1), K("cadets.", 360, 600, 1.06, 0), K(1.0, 360, 600, 1.07, 0)],
    "closed": [K(0.0, 360, 620, 1.05, 0), K("l'écart", 400, 620, 1.08, 1), K("disparu.", 420, 600, 1.08, -1), K(1.0, 420, 600, 1.09, -1)],
    "how": [F(0.0, 2960, 1.04), F("Comment", 2860, 1.3, -2), F(1.0, 2860, 1.31, -2)],
    "switch": [K(0.0, 360, 640, 1.0, 0), K("cadets", 200, 620, 1.3, -1), K("tôt", 300, 560, 1.18, 1), K("payés.", 440, 470, 1.3, 0), K(1.0, 440, 470, 1.31, 0)],
    "risk": [K(0.0, 470, 600, 1.2, 0), K("risque.", 540, 600, 1.25, -2), K(1.0, 540, 600, 1.26, -2)],
    "head_start": [K(0.0, 330, 420, 1.22, 1), K("études.", 330, 380, 1.32, -1), K(1.0, 330, 380, 1.33, -1)],
    "stays": [K(0.0, 330, 400, 1.3, -1), K("moins.", 360, 560, 1.0, 0), K(1.0, 360, 560, 1.0, 0)],
    "avg": [F(0.0, 2320, 0.62, 0, 0.47), F("famille", 2320, 0.6, -1, 0.47), F(1.0, 2320, 0.6, -1, 0.47)],
    "start": [K(0.0, 360, 700, 1.15, 0), K("départ,", 360, 740, 1.25, -1), K("pas", 470, 330, 1.18, 2), K(1.0, 470, 330, 1.19, 2)],
    "luck": [F(0.0, 2400, 1.22), F("chance.", 2420, 1.32, -2), F(1.0, 2420, 1.33, -2)],
    "dare": [F(0.0, 2420, 1.33, -2), F("d'oser", 2390, 1.22, 1), F("mieux.", 2400, 1.26, 2), F(1.0, 2400, 1.27, 2)],
    "askyou": [F(0.0, 2100, 0.92), F("milieu", 2100, 0.96, -1), F("dernier", 2100, 0.98, 1), F(1.0, 2100, 0.98, 1)],
    "comment": [F(0.0, 2250, 1.0, 1, 0.47), F(1.0, 2260, 1.04, 1, 0.47)],
    "share": [F(0.0, 2100, 1.08, -1), F(1.0, 2100, 1.09, -1)],
    "loop": [F(0.0, 2100, 1.0), F(0.45, 2100, 1.05, -1), F(1.0, 2100, 0.95, 0)],
}
SPACES = dict({n: "tele" for n in TV_SEQ}, alone="album", **{n: "fenetre" for n in R.CAREER})
MOVES = {"alone": dict(shift=0.15),   # « Pourquoi ? » reste lisible un instant avant de partir vers l'album
         "adam": dict(shift=0.2),     # « même maison » : la vue large tient un peu plus
         "lost": dict(shift=0.25),    # « ça compte » reste lisible avant la traversée du séjour
         "study": dict(shift=0.35),   # « perdu d'avance ? » : on reste sur Noé jusqu'à la fin de la question
         "luck": dict(shift=0.35)}    # « pas une arrivée » reste lisible avant de quitter la fenêtre

PORTALS = [WC.Portal("album", *P_ALB, alb_feed), WC.Portal("tele", *P_TV, tv_feed), WC.Portal("fenetre", *P_WIN, win_feed)]

V.hook_style = "iris"   # couverture → la lumière s'ouvre sur la famille (D-019 : style différent de la vidéo 30)
_OUT = set(R.CAREER)
V.bed = [(a, b, "street" if nm in _OUT else ("none" if nm == "alone" else "home")) for a, nm, k, b in V.PLANS]; V.bed_gain = 0.45   # D-020
_c0 = SPAN["closed"][0]
_c1 = SPAN["dare"][1] if R.CTA else V.STARTS[10] + V.CLIPS[10]["words"][-1][2]   # sans CTA : la musique redescend après le dernier mot
V.score = [(0.0, _c0, 0.45), (_c0, _c1, 0.9), (_c1, V.TOTAL, 0.6 if R.CTA else 0.25)]; V.score_kind = "bright"; V.score_gain = 0.2   # la musique monte au rattrapage
V.clip_fx = {k: "aecho=0.8:0.5:22|40:0.10|0.06" for k in (2, 3, 8)}   # acoustique du séjour pour Adam et Noé
register_sounds()
RIG = None
RIG = WC.World(V, (WW, WH), draw_world, PORTALS, CAM, spaces=SPACES, cover=COVER if os.path.exists(COVER) else None,
               moves=MOVES, post=post, burst=0.5, roll_scale=0.3)
V = RIG.install()


def monde(out, cadres=False, tt=50.0, sc=0.42):   # le séjour vu d'un coup (avec le cadrage de repos de chaque plan si demandé)
    im = draw_world(tt, (0, 0, WW, WH)).resize((round(WW * sc), round(WH * sc)), Image.LANCZOS)
    if cadres:
        d = ImageDraw.Draw(im)
        for j, (s0, name, k, e) in enumerate(V.PLANS):
            x, y, z, r = RIG.rest(j, (s0 + e) / 2); w, h = W / z, H / z
            col = (200, 40, 40) if name not in SPACES else (40, 90, 200)
            d.rectangle([(x - w / 2) * sc, (y - h / 2) * sc, (x + w / 2) * sc, (y + h / 2) * sc], outline=col, width=2)
            d.text((x * sc, (y - h / 2) * sc + 4), name, font=font(14), fill=col, anchor="ma")
    im.save(out)


if __name__ == "__main__":
    if sys.argv[1] == "--planche":
        CR.planche(RIG, [float(x) for x in sys.argv[2].split(",")], sys.argv[3])
    elif sys.argv[1] == "--monde":
        monde(sys.argv[2], cadres="--cadres" in sys.argv)
    elif sys.argv[1] == "--check":   # chaque mot-clé trouvé, puis trois images par plan et le milieu de chaque trajet
        bad = 0
        for j in range(len(V.PLANS)):
            try: RIG.keys(j)
            except Exception as ex: bad += 1; print("ERREUR caméra", V.PLANS[j][1], repr(ex))
        ts = [t for s0, name, k, e in V.PLANS for t in (s0 + 0.04, (s0 + e) / 2, e - 0.04)] + [m["t0"] + m["D"] / 2 for m in RIG.moves]
        for t in sorted(ts):
            try: RIG.frame(t)
            except Exception as ex: bad += 1; print("ERREUR image", round(t, 2), V.PLANS[V.plan_at(t)][1], repr(ex))
        print("vérification :", "OK" if not bad else f"{bad} erreur(s)")
    else:
        if R.PROVISOIRE: print("ATTENTION : voix provisoires (silence) :", ", ".join(R.PROVISOIRE))
        if RIG.cover is None: print("ATTENTION : pas de couverture (lancer d'abord : python3 covers.py 31)")
        V.render(sys.argv[1])
