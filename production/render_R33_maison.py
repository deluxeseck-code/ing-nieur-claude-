"""EXPLIQUÉ n° 33, version « maison » (19/12/2026) : un seul lieu, la caméra s'y promène (D-016 à D-023).

Le lieu est la colocation de Kenza et Rayan, un soir de décembre. Un seul grand décor (4400 × 2160 points), de gauche
à droite :
- le coin cuisine (frigo, plan de travail) ;
- la fenêtre (la ville la nuit) ;
- le bureau de Kenza : son écran vertical (un portail : la page « Mon Compte »), Kenza assise, son téléphone ;
- le canapé, Rayan assis, la table basse ; au-dessus, le planning « décembre 2026 | janvier 2027 » (le 22 entouré)
  et le tableau blanc de la coloc (le forfait, la bascule, les barres) ;
- le lampadaire, les portes des deux chambres.
La caméra ne coupe jamais (world_camera). Pour la démarche, elle plonge dans l'écran de Kenza, puis elle en ressort ;
pendant ce temps, Rayan a quitté le canapé : il est debout à côté de Kenza (on ne le voit pas se lever).
Hook « freeze » (D-019 : 26 iris, 27 whip, 28 freeze, 29 flash, 30 glitch, 31 iris, 32 whip, 33 freeze) : après la
couverture, l'image se fige (flash blanc, gris) sur Rayan et son alerte ; seule l'alerte reste en couleur ; la
couleur et le mouvement reviennent sur « l'aide au logement ».
Sons (D-020, D-023) : chaque catégorie garde un sens ; le détail est dans register_sounds().
Tout est dessiné par code (D-001). La 1re image reste la couverture (videos/X33_couverture.png, faite dans ce décor par
« python3 covers.py 33 » : à refaire avant le rendu si le décor change).

Usage : python3 render_R33_maison.py SORTIE.mp4
        python3 render_R33_maison.py --planche t1,t2,… SORTIE.png   (images choisies, pour vérifier)
        python3 render_R33_maison.py --monde SORTIE.png [--cadres]   (le décor vu d'un coup ; --cadres : cadrage de chaque plan)
        python3 render_R33_maison.py --check                          (cadrages, et quelques images par plan)
"""
import os, sys, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageOps
import render_R33 as R
import rec_base as RB
import camera_rig as CR
import world_camera as WC
from world_camera import K

HERE = os.path.dirname(os.path.abspath(__file__))
COVER = os.path.join(HERE, "..", "videos", "X33_couverture.png")
E, V = R.E, R.V
W, H = R.W, R.H
tag, font, ease, pop_k = R.tag, R.font, R.ease, R.pop_k
GOLD, WHITE, INK, MINT, RECRED, CAFB = R.GOLD, R.WHITE, R.INK, R.MINT, R.RECRED, R.CAFB
KAC, RAC, ALR, UIB = R.KAC, R.RAC, R.ALR, R.UIB
T = V.T
SPAN = {p[1]: (p[0], p[3]) for p in V.PLANS}

# ---------- la colocation (coordonnées du monde) ----------
WW, WH = 4400, 2160
CEIL, BASE = 84, 1362                  # bas de la corniche, pied du mur
KX, K_FEET, K_H = 1830, 1424, 400      # Kenza assise derrière son bureau : tête vers y = 1010 (le bureau cache le bas)
RX, R_FEET, R_H = 2420, 1543, 400      # Rayan assis sur le canapé : tête vers y = 1130, assise vers y = 1395
SEAT = 1395
RX2, R2_FEET = 2050, 1312              # Rayan debout derrière le bureau, à côté de Kenza (fin) : tête vers y = 898
DESK = (1300, 1236, 2080)              # bureau : x0, bord avant du plateau, x1 (le plateau commence à y = 1206)
SOFA = (2200, 3100)
WIN = (760, 430, 1160, 1150)           # fenêtre (la ville la nuit)
CAL = (2210, 410)                      # planning : coin haut gauche (520 × 300 : deux mois côte à côte)
WB = (2830, 440, 3410, 880)            # tableau blanc de la coloc
P_MON = (1360, 690, 270)               # écran vertical de Kenza (portail, format 9:16)
KPHONE = (1990, 1170)                  # téléphone de Kenza, debout sur son support
RPHONE = (RX, 1296)                    # téléphone de Rayan, dans ses mains
KCALL, RCALL, CALL_S = (2010, 930), (2230, 1050), 1.3   # téléphones agrandis (bulles)
FACE_K, FACE_R, FACE_RS = 1010, 1130, 898
LAMP_X = 3510
FZ0 = 0.28                             # le décor apparaît (fin de la couverture) : l'image se fige…
FZ1 = T(0, "l'aide") - 0.05            # … et repart sur « l'aide au logement »
RUP = SPAN["clickalert"][0]            # Rayan est passé au bureau (la caméra est dans l'écran depuis plus d'une seconde)
MONTHS = (("DÉCEMBRE 2026", 1, (196, 64, 60)), ("JANVIER 2027", 4, (52, 92, 150)))   # 1er décembre 2026 : mardi ; 1er janvier 2027 : vendredi


def _portal_box(p):
    x0, y0, w = p; return x0, y0, x0 + w, y0 + H * w / W


def cal_xy(m, day):   # centre de la case d'un jour (m = 0 : décembre 2026, m = 1 : janvier 2027)
    i = MONTHS[m][1] + day - 1
    return CAL[0] + m * 260 + 22 + (i % 7) * 36, CAL[1] + 88 + (i // 7) * 42


# ---------- décor fixe (dessiné une fois) ----------
def _glow(im, box, col, alpha, blur, shape="rect"):
    x0, y0, x1, y1 = box; m = int(blur * 3)
    lay = Image.new("RGBA", (int(x1 - x0) + 2 * m, int(y1 - y0) + 2 * m), col + (0,))
    q = ImageDraw.Draw(lay); (q.rectangle if shape == "rect" else q.ellipse)([m, m, m + x1 - x0, m + y1 - y0], fill=col + (alpha,))
    lay = lay.filter(ImageFilter.GaussianBlur(blur)); im.paste(lay, (int(x0) - m, int(y0) - m), lay)


def _plant(d, x, base, s=1.0):
    d.rounded_rectangle([x - 40 * s, base - 100 * s, x + 40 * s, base], int(10 * s), fill=(206, 128, 96))
    d.rectangle([x - 46 * s, base - 108 * s, x + 46 * s, base - 92 * s], fill=(190, 112, 84))
    for dx, dy, rx, ry in ((-30, -150, 24, 52), (0, -196, 24, 56), (30, -144, 24, 50), (-12, -116, 20, 44), (18, -236, 18, 42), (-34, -214, 18, 40)):
        d.ellipse([x + (dx - rx) * s, base - 100 * s + (dy - ry) * s, x + (dx + rx) * s, base - 100 * s + (dy + ry) * s],
                  fill=(92, 156, 98) if dx <= 0 else (80, 142, 88))


def _city():   # la vue de la fenêtre : ciel de nuit, lune, immeubles aux fenêtres allumées
    x0, y0, x1, y1 = WIN; w, h = x1 - x0, y1 - y0
    im = Image.new("RGB", (w, h)); d = ImageDraw.Draw(im); rnd = random.Random(33)
    for y in range(0, h, 4):
        k = y / h; d.rectangle([0, y, w, y + 4], fill=(int(26 + 46 * k), int(32 + 34 * k), int(72 + 50 * k)))
    for _ in range(28):
        sx, sy = rnd.uniform(0, w), rnd.uniform(0, h * 0.45); r = rnd.choice((1.5, 2, 2.5))
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(222, 228, 250))
    d.ellipse([w - 120, 40, w - 52, 108], fill=(250, 242, 210)); d.ellipse([w - 104, 32, w - 38, 98], fill=(30, 36, 78))   # croissant de lune
    x = -10
    while x < w:
        bw, bh = rnd.randint(70, 130), rnd.randint(250, 560); col = rnd.choice(((34, 38, 66), (42, 46, 80), (30, 34, 58)))
        d.rectangle([x, h - bh, x + bw, h], fill=col)
        for yy in range(h - bh + 22, h - 24, 34):
            for xx in range(x + 12, x + bw - 18, 24):
                if rnd.random() < 0.36: d.rectangle([xx, yy, xx + 12, yy + 16], fill=rnd.choice(((255, 214, 140), (255, 232, 172), (250, 196, 120))))
        x += bw + rnd.randint(4, 18)
    return im


def _calendar(d):   # planning mural : décembre 2026 | janvier 2027 (le 22 janvier est entouré pendant la vidéo)
    x0, y0 = CAL; x1, y1 = x0 + 520, y0 + 300
    d.rounded_rectangle([x0 + 10, y0 + 12, x1 + 10, y1 + 12], 14, fill=(170, 150, 126))
    d.rounded_rectangle([x0, y0, x1, y1], 14, fill=(252, 250, 244))
    for m, (name, st, col) in enumerate(MONTHS):
        px = x0 + m * 260
        d.rounded_rectangle([px, y0, px + 260, y0 + 44], 14, fill=col)
        d.rectangle([px + (14 if m == 0 else 0), y0, px + 260 - (14 if m == 1 else 0), y0 + 44], fill=col); d.rectangle([px, y0 + 22, px + 260, y0 + 44], fill=col)
        d.text((px + 130, y0 + 23), name, font=font(24), fill=WHITE, anchor="mm")
        for i, c in enumerate("LMMJVSD"): d.text((px + 22 + i * 36, y0 + 60), c, font=font(16), fill=(120, 120, 134), anchor="mm")
        for day in range(1, 32):
            cx, cy = cal_xy(m, day)
            d.rounded_rectangle([cx - 16, cy - 18, cx + 16, cy + 18], 5, outline=(220, 214, 204), width=2)
            d.text((cx, cy), str(day), font=font(18), fill=(70, 70, 84), anchor="mm")
    d.line([(x0 + 260, y0 + 44), (x0 + 260, y1 - 8)], fill=(214, 208, 198), width=3)
    for sx in (x0 + 80, x0 + 260, x0 + 440): d.rounded_rectangle([sx - 6, y0 - 16, sx + 6, y0 + 14], 4, fill=(120, 120, 130))


def _background():
    im = Image.new("RGB", (WW, WH), (232, 220, 200)); d = ImageDraw.Draw(im)
    top, bot = (222, 206, 184), (238, 226, 206)   # mur du soir, chaud
    for y in range(CEIL, BASE, 6):
        k = min(1.0, (y - CEIL) / 760); d.rectangle([0, y, WW, y + 6], fill=tuple(int(top[i] + (bot[i] - top[i]) * k) for i in range(3)))
    lay = Image.new("L", (WW, WH), 0); q = ImageDraw.Draw(lay)   # papier peint à petits losanges très discrets
    for x in range(0, WW, 120):
        for y in range(CEIL + 60, BASE - 40, 120): q.polygon([(x + 60, y - 10), (x + 70, y), (x + 60, y + 10), (x + 50, y)], fill=16)
    im.paste(Image.new("RGB", (WW, WH), (150, 116, 84)), (0, 0), lay); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, WW, CEIL], fill=(244, 236, 222))
    d.rectangle([0, CEIL - 14, WW, CEIL + 6], fill=(248, 242, 230)); d.line([(0, CEIL + 7), (WW, CEIL + 7)], fill=(206, 192, 172), width=3)
    # sol : parquet, tapis devant le canapé
    d.rectangle([0, BASE, WW, WH], fill=(168, 124, 88))
    for x in range(-1700, WW + 1700, 116): d.line([(x, BASE), (x + (x - 2300) * 0.6, WH)], fill=(152, 110, 76), width=3)
    for j in range(10): d.line([(0, BASE + 2 + j * 4), (WW, BASE + 2 + j * 4)], fill=tuple(int(c * (0.84 + 0.015 * j)) for c in (168, 124, 88)), width=4)
    d.polygon([(2330, 1546), (3170, 1546), (3290, 1846), (2210, 1846)], fill=(226, 214, 190))
    for j in range(1, 6):
        v = j / 6; d.line([(2330 - 120 * v, 1546 + 300 * v), (3170 + 120 * v, 1546 + 300 * v)], fill=(206, 186, 156), width=5)
    d.rectangle([0, BASE - 18, WW, BASE + 2], fill=(246, 238, 226)); d.line([(0, BASE - 18), (WW, BASE - 18)], fill=(214, 200, 182), width=2)
    # ombres portées (une couche floutée)
    sh = Image.new("L", (WW, WH), 0); q = ImageDraw.Draw(sh)
    q.rectangle([70, 650, 366, 1440], fill=220); q.rectangle([360, 520, 680, 800], fill=120); q.rectangle([360, 1060, 680, 1440], fill=170)
    x0, y0, x1, y1 = _portal_box(P_MON); q.rectangle([x0 - 4, y0 + 6, x1 + 30, y1 + 30], fill=200)
    q.rectangle([WB[0] + 8, WB[1] + 12, WB[2] + 24, WB[3] + 24], fill=200); q.rectangle([CAL[0] + 8, CAL[1] + 12, CAL[0] + 540, CAL[1] + 320], fill=170)
    q.rounded_rectangle([SOFA[0] - 10, 1130, SOFA[1] + 30, 1450], 50, fill=200); q.rectangle([1310, 1236, 2100, 1450], fill=120)
    for dx in (3640, 4040): q.rectangle([dx - 10, 550, dx + 240, BASE], fill=150)
    im.paste(Image.new("RGB", (WW, WH), (100, 72, 52)), (0, 0), sh.filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * 0.22)))
    # lumières : lampadaire, écran, guirlande
    _glow(im, (LAMP_X - 260, 600, LAMP_X + 260, 1300), (255, 214, 150), 90, 90, "ellipse")
    x0, y0, x1, y1 = _portal_box(P_MON); _glow(im, (x0 - 50, y0 - 50, x1 + 50, y1 + 50), (200, 222, 255), 80, 40)
    _glow(im, (2100, 150, 3640, 260), (255, 220, 150), 50, 40)
    d = ImageDraw.Draw(im)
    # coin cuisine : frigo, placards, crédence, plan de travail
    fx0, fy0, fx1, fy1 = 60, 640, 340, 1440
    d.rounded_rectangle([fx0, fy0, fx1, fy1], 20, fill=(226, 230, 234), outline=(176, 182, 190), width=4)
    d.line([(fx0 + 6, 880), (fx1 - 6, 880)], fill=(176, 182, 190), width=4)
    d.rounded_rectangle([fx1 - 36, 720, fx1 - 24, 850], 6, fill=(150, 158, 168)); d.rounded_rectangle([fx1 - 36, 910, fx1 - 24, 1170], 6, fill=(150, 158, 168))
    for (mx, my, c) in ((110, 700, (236, 120, 110)), (250, 760, (246, 196, 84)), (120, 960, (120, 186, 196)), (230, 1040, (140, 200, 130))):
        d.ellipse([mx - 12, my - 12, mx + 12, my + 12], fill=c)
    d.rectangle([150, 940, 270, 1020], fill=(252, 252, 246)); d.text((210, 966), "COLOC", font=font(20), fill=(60, 90, 170), anchor="mm")
    d.line([(166, 992), (254, 992)], fill=(170, 176, 190), width=3)
    d.rectangle([360, 520, 660, 790], fill=(248, 246, 240))
    for x in (360, 510): d.rectangle([x + 8, 528, x + 142, 782], outline=(222, 218, 208), width=3); d.rounded_rectangle([x + 60, 760, x + 90, 768], 3, fill=(150, 150, 160))
    d.rectangle([360, 790, 660, 1046], fill=(236, 240, 238))
    for x in range(360, 661, 50): d.line([(x, 790), (x, 1046)], fill=(206, 214, 212), width=2)
    for y in range(790, 1047, 38): d.line([(360, y), (660, y)], fill=(206, 214, 212), width=2)
    d.rectangle([360, 1066, 660, 1440], fill=(248, 246, 240)); d.rectangle([352, 1046, 668, 1068], fill=(196, 170, 130))
    for x in (360, 510): d.rectangle([x + 8, 1090, x + 142, 1430], outline=(222, 218, 208), width=3); d.rounded_rectangle([x + 60, 1110, x + 90, 1118], 3, fill=(150, 150, 160))
    d.rounded_rectangle([384, 950, 456, 1046], 14, fill=(214, 70, 64)); d.rectangle([396, 934, 444, 954], fill=(60, 62, 70)); d.arc([440, 970, 476, 1020], 270, 90, fill=(60, 62, 70), width=8)   # bouilloire
    for (ax, c) in ((500, (250, 250, 246)), (540, (120, 186, 196))):
        d.rounded_rectangle([ax - 18, 1004, ax + 18, 1046], 6, fill=c, outline=(190, 190, 196), width=2); d.arc([ax + 12, 1012, ax + 30, 1034], 270, 90, fill=(190, 190, 196), width=4)
    d.rounded_rectangle([586, 960, 636, 1046], 10, fill=(236, 240, 244), outline=(190, 196, 206), width=3)   # bocal de pâtes
    for j in range(6): d.line([(598 + j * 6, 990), (604 + j * 6, 1040)], fill=(240, 200, 110), width=4)
    # la fenêtre (la ville), rideaux, radiateur
    x0, y0, x1, y1 = WIN
    d.rectangle([x0 - 22, y0 - 22, x1 + 22, y1 + 22], fill=(250, 248, 242))
    im.paste(_city(), (x0, y0)); d = ImageDraw.Draw(im)
    d.rectangle([(x0 + x1) / 2 - 7, y0, (x0 + x1) / 2 + 7, y1], fill=(250, 248, 242)); d.rectangle([x0, y0 + 250, x1, y0 + 262], fill=(250, 248, 242))
    d.rounded_rectangle([x0 - 46, y1 + 18, x1 + 46, y1 + 40], 4, fill=(246, 240, 230)); d.line([(x0 - 46, y1 + 40), (x1 + 46, y1 + 40)], fill=(206, 196, 182), width=3)
    d.rounded_rectangle([x0 + 30, 1190, x1 - 30, 1320], 10, fill=(244, 242, 236))
    for xx in range(x0 + 50, x1 - 40, 28): d.line([(xx, 1200), (xx, 1310)], fill=(218, 214, 206), width=6)
    for cx0 in (x0 - 118, x1 + 28):
        d.rounded_rectangle([cx0, 404, cx0 + 90, 1342], 26, fill=(146, 168, 140))
        for k in range(1, 4): d.line([(cx0 + k * 22, 420), (cx0 + k * 22 + (6 if k % 2 else -6), 1330)], fill=(128, 150, 122), width=4)
    d.rounded_rectangle([x0 - 140, 390, x1 + 140, 402], 5, fill=(150, 120, 90))
    for ex in (x0 - 146, x1 + 132): d.ellipse([ex, 386, ex + 14, 406], fill=(150, 120, 90))
    # bureau de Kenza : étagère, écran (le portail est posé dedans), pied de l'écran
    d.rounded_rectangle([1700, 606, 2070, 620], 4, fill=(176, 134, 92))
    for j, (bx, bw, bh, c) in enumerate(((1716, 26, 92, (196, 76, 70)), (1744, 22, 80, (70, 110, 170)), (1768, 30, 100, (230, 186, 80)), (1800, 24, 86, (90, 150, 110)))):
        d.rectangle([bx, 606 - bh, bx + bw, 606], fill=c)
    _plant(d, 1990, 606, 0.55)
    d.rectangle([1880, 540, 1940, 606], fill=(150, 112, 80)); d.rectangle([1886, 546, 1934, 600], fill=(232, 220, 200))   # cadre photo
    d.ellipse([1896, 556, 1914, 574], fill=R.R9.SKINS["kenza"]); d.ellipse([1912, 558, 1930, 576], fill=R.R9.SKINS["rayan"])
    x0, y0, x1, y1 = _portal_box(P_MON)
    d.rounded_rectangle([x0 - 16, y0 - 16, x1 + 16, y1 + 16], 12, fill=(28, 30, 38)); d.rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], fill=(10, 10, 14))
    d.rectangle([(x0 + x1) / 2 - 16, y1 + 16, (x0 + x1) / 2 + 16, 1212], fill=(58, 60, 70))
    # canapé : dossier, coussins, assise (le devant est redessiné devant Rayan) ; plaid et coussins déco à droite
    sx0, sx1 = SOFA
    d.rounded_rectangle([sx0, 1120, sx1, 1412], 46, fill=(176, 94, 72))
    for cx_ in (2420, 2650, 2880): d.rounded_rectangle([cx_ - 110, 1150, cx_ + 110, 1384], 40, fill=(192, 108, 84))
    d.rounded_rectangle([sx0 + 30, 1362, sx1 - 30, 1414], 20, fill=(204, 118, 94))
    d.rounded_rectangle([2760, 1250, 2890, 1372], 30, fill=(240, 228, 204)); d.rounded_rectangle([2900, 1236, 3030, 1372], 30, fill=(230, 186, 80))
    d.polygon([(2940, 1124), (3060, 1124), (3080, 1330), (2990, 1350)], fill=(236, 226, 206))
    for j in range(3): d.line([(2960 + j * 30, 1128), (3000 + j * 26, 1340)], fill=(196, 86, 70), width=5)
    _calendar(d)
    # tableau blanc de la coloc (le contenu se dessine pendant la vidéo)
    x0, y0, x1, y1 = WB
    d.rounded_rectangle([x0, y0, x1, y1], 10, fill=(190, 196, 206)); d.rectangle([x0 + 14, y0 + 14, x1 - 14, y1 - 14], fill=(250, 251, 252))
    d.rounded_rectangle([x0 + 80, y1 - 4, x1 - 80, y1 + 12], 4, fill=(170, 176, 188))
    for j, c in enumerate(((40, 70, 160), (210, 50, 50), (30, 140, 90))): d.rounded_rectangle([x0 + 120 + j * 60, y1 - 14, x0 + 166 + j * 60, y1 - 2], 4, fill=c)
    # lampadaire
    d.rounded_rectangle([LAMP_X - 44, 1426, LAMP_X + 44, 1446], 8, fill=(70, 66, 64)); d.rectangle([LAMP_X - 6, 860, LAMP_X + 6, 1430], fill=(70, 66, 64))
    d.polygon([(LAMP_X - 70, 860), (LAMP_X + 70, 860), (LAMP_X + 48, 760), (LAMP_X - 48, 760)], fill=(250, 226, 170))
    d.line([(LAMP_X - 70, 860), (LAMP_X + 70, 860)], fill=(230, 196, 130), width=4)
    # les deux chambres : portes, plaques « K » et « R », plante entre les deux
    for dx, letter, col in ((3640, "K", KAC), (4040, "R", RAC)):
        d.rectangle([dx - 18, 560 - 18, dx + 238, BASE - 16], fill=(246, 240, 230)); d.rectangle([dx, 560, dx + 220, BASE - 16], fill=(240, 234, 224))
        for yy in (600, 960): d.rectangle([dx + 22, yy, dx + 198, yy + 330], outline=(214, 206, 194), width=6)
        d.ellipse([dx + 178, 960, dx + 196, 978], fill=(190, 170, 110))
        d.line([(dx + 110, 690), (dx + 110, 720)], fill=(150, 130, 110), width=3)
        d.ellipse([dx + 70, 716, dx + 150, 796], fill=col); d.text((dx + 110, 756), letter, font=font(46), fill=WHITE, anchor="mm")
    _plant(d, 3950, 1440, 1.0)
    # guirlande lumineuse (le fil ; les ampoules scintillent pendant la vidéo)
    for a, b in ((2120, 2620), (2620, 3120), (3120, 3620)):
        pts = [(a + (b - a) * u / 30, 170 + 46 * math.sin(math.pi * u / 30)) for u in range(31)]
        d.line(pts, fill=(80, 90, 70), width=3)
    return im


def fairy_pts():
    out = []
    for a, b in ((2120, 2620), (2620, 3120), (3120, 3620)):
        for u in range(1, 10): out.append((a + (b - a) * u / 10, 170 + 46 * math.sin(math.pi * u / 10) + 10))
    return out
FAIRY = fairy_pts()
FAIRY_COL = ((255, 214, 120), (255, 120, 100), (140, 220, 150), (150, 190, 255))


# ---------- contenus du portail (l'écran de Kenza) ----------
_CACHE = {}
def cached(key, fn):
    if key not in _CACHE: _CACHE[key] = fn()
    return _CACHE[key]


def blank(): return Image.new("RGB", (W, H))


def mon_doc():   # avant la démarche : ses notes de cours (traitement de texte générique)
    im = blank(); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, H], fill=(226, 230, 238)); d.rectangle([0, 0, W, 90], fill=(60, 64, 80))
    d.text((40, 45), "Notes de cours", font=font(30), fill=WHITE, anchor="lm")
    d.rectangle([60, 140, 660, 1240], fill=WHITE)
    d.rounded_rectangle([110, 200, 470, 236], 6, fill=(60, 64, 80))
    rnd = random.Random(5)
    for j in range(22):
        y = 290 + j * 42; w = rnd.randint(300, 500) if j % 6 else 220
        if j % 6 == 5: continue
        d.rounded_rectangle([110, y, 110 + w, y + 14], 6, fill=(196, 200, 212))
    return im


def mon_home_page():
    im = blank(); d = ImageDraw.Draw(im); R.mon_bg(d); R.mon_home(d, 1.0, 0.0); return im


def mon_live(tt, marks=True):
    E.NOW = tt; im = blank(); R.mon_page(V, im, tt, None, marks); return im


def mon_feed(tt):
    a0, e = SPAN["app"][0], SPAN["honest"][1]
    if tt < T(8, "compte.") - 0.05: return cached("doc", mon_doc)
    if tt < a0: return cached("home", mon_home_page)
    if tt >= e - 0.02:   # en sortant de l'écran, les étiquettes d'explication s'effacent : il reste la vraie page
        f = (tt - e) / 0.25
        if f >= 1: return cached("clean", lambda: mon_live(e - 0.02, False))
        done = cached("done", lambda: mon_live(e - 0.02))
        return done if f <= 0 else Image.blend(done, cached("clean", lambda: mon_live(e - 0.02, False)), f)
    return mon_live(tt)


# ---------- accessoires animés ----------
def fairy(d, tt):
    for j, (x, y) in enumerate(FAIRY):
        on = 0.55 + 0.45 * math.sin(tt * 2.1 + j * 1.7)
        c = tuple(int(255 - (255 - v) * on) for v in FAIRY_COL[j % 4])
        d.line([(x, y - 12), (x, y - 4)], fill=(80, 90, 70), width=3)
        d.ellipse([x - 7, y - 6, x + 7, y + 10], fill=c)


def write_on(im, txt, x, y, size, col, p, anchor="mm"):
    """Texte au feutre qui s'écrit de gauche à droite (p : 0 → 1)."""
    if p <= 0: return
    f = font(size)
    if p >= 1: ImageDraw.Draw(im).text((x, y), txt, font=f, fill=col, anchor=anchor); return
    tw = f.getlength(txt); lay = Image.new("RGBA", (int(tw + 12), int(size * 1.6)), (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((6, lay.height / 2), txt, font=f, fill=col + (255,), anchor="lm")
    lay = lay.crop((0, 0, max(1, int(lay.width * p)), lay.height))
    x0 = x - (tw + 12) / 2 if anchor[0] == "m" else x - 6
    im.paste(lay, (int(x0), int(y - lay.height / 2)), lay)


BLUE_M, RED_M, GREEN_M, BLACK_M = (40, 70, 160), (210, 50, 50), (30, 140, 90), (40, 40, 48)
B_A0 = SPAN["realinc"][0] - 0.45   # le tableau s'efface : la liste de courses laisse la place à l'explication
B_B0 = SPAN["amounts"][0] - 0.15   # deuxième effacement : les barres


def board_chores(im, d, tt):
    x0, y0 = WB[0], WB[1]
    d.text((x0 + 60, y0 + 60), "COURSES", font=font(30), fill=BLUE_M, anchor="lm")
    for j, t_ in enumerate(("- pâtes", "- lait", "- café")): d.text((x0 + 70, y0 + 108 + j * 42), t_, font=font(26), fill=BLACK_M, anchor="lm")
    d.text((x0 + 320, y0 + 60), "MÉNAGE", font=font(30), fill=RED_M, anchor="lm")
    d.text((x0 + 330, y0 + 108), "K : cuisine", font=font(26), fill=BLACK_M, anchor="lm")
    d.text((x0 + 330, y0 + 150), "R : poubelles", font=font(26), fill=BLACK_M, anchor="lm")
    cx, cy = x0 + 150, y0 + 330   # petit sapin
    d.polygon([(cx, cy - 70), (cx + 54, cy + 30), (cx - 54, cy + 30)], outline=GREEN_M, width=5)
    d.line([(cx, cy + 30), (cx, cy + 56)], fill=(150, 100, 60), width=6)
    d.arc([x0 + 380, y0 + 270, x0 + 460, y0 + 350], 0, 360, fill=BLUE_M, width=5)   # bonhomme qui sourit
    d.arc([x0 + 398, y0 + 290, x0 + 442, y0 + 334], 20, 160, fill=BLUE_M, width=4)
    for ex in (x0 + 406, x0 + 434): d.ellipse([ex - 4, y0 + 296, ex + 4, y0 + 304], fill=BLUE_M)


def seesaw_angle(tt):   # > 0 : le côté gauche (forfait) descend
    a = ease((tt - T(4, "bas,") + 0.15) / 0.4) * 7
    b = ease((tt - T(5, "haut,") + 0.15) / 0.5) * 16
    return a - b


def board_a(im, d, tt):
    x0, y0, x1, y1 = WB
    a = tt - T(4, "loue,") + 0.3
    if a > 0:
        R.house_icon(d, x0 + 58, y0 + 58, 0.24 * min(1.0, a / 0.2), BLUE_M)
        write_on(im, "ÉTUDIANT QUI LOUE", x0 + 92, y0 + 56, 30, BLUE_M, a / 0.5, "lm")
    write_on(im, "VRAIS REVENUS", 3120, y0 + 122, 44, BLACK_M, (tt - T(4, "vrais") + 0.1) / 0.45)
    s = (tt - T(4, "revenus:") - 0.2) / 0.25
    if s > 0:
        p = min(1.0, s); d.line([(2930, y0 + 132), (2930 + 380 * p, y0 + 112 - 6 * p)], fill=RED_M, width=8)
    write_on(im, "un montant fixe", 3120, y0 + 172, 24, BLUE_M, (tt - T(4, "montant") + 0.05) / 0.4)
    f = tt - T(4, "forfait.") + 0.1
    if f > 0:
        write_on(im, "UN FORFAIT", 3120, y0 + 226, 46, RED_M, f / 0.4)
        if f > 0.35: d.rounded_rectangle([2985, y0 + 196, 3255, y0 + 256], 10, outline=RED_M, width=5)
    b = tt - T(4, "bas") + 0.05
    if b > 0:   # le forfait est plus bas pour un boursier
        p = min(1.0, b / 0.3); R.arrow(d, 2905, y0 + 190, 2905, y0 + 190 + 58 * p, RED_M, 8)
    k = (tt - SPAN["seesaw"][0] + 0.05) / 0.3
    if k > 0: seesaw(im, d, tt, min(1.0, k))


def seesaw(im, d, tt, k):
    cx, cy = 3120, 812
    d.polygon([(cx, cy), (cx + 38 * k, cy + 50), (cx - 38 * k, cy + 50)], fill=(120, 126, 140))
    th = math.radians(seesaw_angle(tt)); L = 210 * k
    ex, ey = math.cos(th) * L, math.sin(th) * L   # bout droit : (cx + ex, cy - ey) ; bout gauche : (cx - ex, cy + ey)
    d.line([(cx - ex, cy + ey), (cx + ex, cy - ey)], fill=BLACK_M, width=10)
    up = tt - T(4, "haute.") + 0.05; down = tt - T(5, "basse.") + 0.05
    for sg, lab in ((-1, "FORFAIT"), (1, "AIDE")):
        bx, by = cx + sg * ex * 0.86, cy - sg * ey * 0.86
        w, h = 66 * k, 26 * k
        box = [bx - w, by - 2 * h - 4, bx + w, by - 4]
        fill = WHITE; out = RED_M if sg < 0 else GREEN_M; txt_col = out
        if sg > 0 and up > 0 and down <= 0: fill, txt_col = (214, 240, 226), GREEN_M
        if sg > 0 and down > 0: fill, out, txt_col = (250, 222, 220), RED_M, RED_M
        d.rounded_rectangle(box, 8, fill=fill, outline=out, width=5)
        if k > 0.6: d.text((bx, by - h - 4), lab, font=font(max(8, int(24 * k))), fill=txt_col, anchor="mm")
    gone = ease((tt - T(5, "haut,") + 0.15) / 0.2)
    if up > 0 and gone < 1:   # l'aide monte : des pièces au-dessus (elles disparaissent quand la bascule repart)
        bx, by = cx + ex * 0.86, cy - ey * 0.86
        for j in range(3):
            q = pop_k(up - j * 0.09, 0.2) * (1 - gone)
            if q > 0.05: R.coin(d, bx - 18 + j * 34, by - 72, 16, q)
    if down > 0:   # l'aide baisse : flèche au-dessus de la boîte (dans le tableau)
        bx, by = cx + ex * 0.86, cy - ey * 0.86
        p = min(1.0, down / 0.3); R.arrow(d, bx, by - 128, bx, by - 128 + 58 * p, RED_M, 8)


BAR = dict(base=845, scale=0.028, x1=2960, x2=3280, w=78)


def board_b(im, d, tt):
    x0, y0, x1, y1 = WB
    write_on(im, "MONTANTS 2026", 3120, y0 + 40, 32, BLUE_M, (tt - T(6, "2026,") + 0.15) / 0.45)
    write_on(im, "en location", 3120, y0 + 78, 22, BLUE_M, (tt - T(6, "location:") + 0.1) / 0.35)
    base = BAR["base"]
    if tt > B_B0 + 0.5: d.line([(2870, base), (3370, base)], fill=BLACK_M, width=5)
    for x, wd, amount, lab, col in ((BAR["x1"], "6 900", 6900, "BOURSIER", (60, 160, 130)), (BAR["x2"], "8 600", 8600, "NON-BOURSIER", (150, 156, 172))):
        a = tt - T(6, wd) + 0.05
        if a <= 0: continue
        p = ease(min(1.0, a / 0.5)); top = base - amount * BAR["scale"] * p
        if top < base - 4: d.rectangle([x - BAR["w"], top, x + BAR["w"], base - 3], fill=col)   # la barre part de zéro
        if p > 0.6: d.text((x, base - 22), lab, font=font(17 if len(lab) > 9 else 20), fill=WHITE, anchor="mm")
        if a > 0.45: d.text((x, top - 24), wd + " €", font=font(28), fill=BLACK_M, anchor="mm")
    g = tt - T(6, "1 700") + 0.05
    if g > 0:   # l'écart : le haut de la 2e barre passe en doré, avec le niveau de la 1re en pointillé
        lv, top2 = base - 6900 * BAR["scale"], base - 8600 * BAR["scale"]
        for xx in range(BAR["x1"] + BAR["w"], BAR["x2"] - BAR["w"], 16): d.line([(xx, lv), (xx + 8, lv)], fill=BLACK_M, width=3)
        p = ease(min(1.0, g / 0.3)); d.rectangle([BAR["x2"] - BAR["w"], lv - (lv - top2) * p, BAR["x2"] + BAR["w"], lv], fill=GOLD)


def board(im, d, tt):
    if tt < B_A0 + 0.45: stage, w = board_chores, (tt - B_A0) / 0.45
    elif tt < B_B0 + 0.45: stage, w = board_a, (tt - B_B0) / 0.45
    else: stage, w = board_b, -1.0
    stage(im, d, tt)
    if 0 < w < 1:   # le tableau s'efface de gauche à droite (effaceur)
        x0, y0, x1, y1 = WB; xe = x0 + 14 + (x1 - x0 - 28) * ease(w)
        d.rectangle([x0 + 14, y0 + 14, xe, y1 - 14], fill=(250, 251, 252))
        d.rounded_rectangle([xe - 30, y0 + 160, xe + 30, y0 + 250], 8, fill=(60, 62, 72)); d.rectangle([xe - 30, y0 + 236, xe + 30, y0 + 250], fill=(230, 220, 200))


def planner_marks(im, d, tt):
    a = tt - T(0, "22") + 0.05
    if a > 0:   # le 22 janvier entouré au feutre rouge
        x, y = cal_xy(1, 22); p = min(1.0, a / 0.35)
        d.arc([x - 25, y - 24, x + 25, y + 24], -100, -100 + 370 * p, fill=RED_M, width=5)


def cal_band(im, p, col=(236, 80, 80)):   # la période de réponse (1er décembre → 22 janvier) surlignée, de gauche à droite
    days = [(0, d_) for d_ in range(1, 32)] + [(1, d_) for d_ in range(1, 23)]
    n = int(len(days) * min(1.0, p) + 0.999)
    if n <= 0: return
    x0, y0 = CAL; lay = Image.new("RGBA", (520, 300), (0, 0, 0, 0)); q = ImageDraw.Draw(lay)
    for m, d_ in days[:n]:
        x, y = cal_xy(m, d_); q.rounded_rectangle([x - 17 - x0, y - 19 - y0, x + 17 - x0, y + 19 - y0], 5, fill=col + (70,))
    im.paste(lay, (x0, y0), lay)


def props(im, d, tt, view):
    vis = lambda box, m=80: WC.World.visible(box, view, m)
    if vis((2100, 120, 3640, 260)): fairy(d, tt)
    if vis(WB): board(im, d, tt)
    if vis((CAL[0], CAL[1], CAL[0] + 520, CAL[1] + 300)): planner_marks(im, d, tt)


# ---------- personnages ----------
EXPR_R = {"hook": ("dot", "flat", 0.0), "crous": ("dot", "smile", 0.0), "notenough": ("dot", "flat", 0.0), "deadline": ("dot", "flat", 0.0),
          "duo": ("happy", "smile", -0.5), "both": ("happy", "smile", -0.5), "alert": ("dot", "smile", 0.0),
          "rayan_says": ("happy", "smirk", -0.4), "kenza_says": ("dot", "smirk", -0.7), "zap": ("dot", "smirk", 0.0),
          "badidea": ("dot", "smirk", 0.0), "nocent": ("wide", "o", 0.0), "rayan_shock": ("wide", "o", -0.3), "together": ("dot", "smile", -0.8)}
EXPR_R2 = {"crous_end": ("happy", "smile", -0.8), "caf_end": ("happy", "smile", -0.8), "confirmed": ("happy", "big", -0.3), "end": ("happy", "smile", -0.3)}
EXPR_K = {"duo": ("happy", "smile", 0.5), "both": ("happy", "smile", 0.5), "alert": ("dot", "smile", 0.3), "rayan_says": ("dot", "flat", 0.7),
          "kenza_says": ("dot", "smile", 0.7), "zap": ("dot", "flat", 0.7), "badidea": ("dot", "flat", 0.7), "rayan_shock": ("dot", "flat", 0.7),
          "together": ("happy", "smile", 0.7), "crous_end": ("happy", "smile", -0.6), "caf_end": ("happy", "smile", -0.6),
          "confirmed": ("happy", "smile", 0.4), "end": ("happy", "smile", 0.3)}


def kenza_phone(d, tt):   # sur son support, posé sur le bureau ; l'écran suit l'alerte
    x, y = KPHONE
    d.polygon([(x - 26, 1218), (x + 26, 1218), (x + 10, 1180), (x - 10, 1180)], fill=(70, 72, 84))
    x0, y0, x1, y1 = R.phone_body(d, x, y, 0.34)
    if tt < T(1, "alerte") + 0.14:
        d.rectangle([x0, y0, x1, y1], fill=(34, 38, 54)); return
    ok = tt >= T(3, "réponds") + 0.05
    d.rectangle([x0, y0, x1, y0 + (y1 - y0) * 0.17], fill=UIB)
    d.rectangle([x0 + 3, y0 + (y1 - y0) * 0.3, x1 - 3, y0 + (y1 - y0) * 0.52], fill=(40, 150, 96) if ok else ALR)


def desk_front(d, tt):   # plateau, façade, clavier, souris, pied de l'écran, tasse, téléphone de Kenza
    x0, top, x1 = DESK
    d.polygon([(x0 + 26, 1206), (x1 - 26, 1206), (x1, top), (x0, top)], fill=(214, 176, 130))
    d.rectangle([x0, top, x1, 1500], fill=(190, 148, 106)); d.line([(x0, top + 1), (x1, top + 1)], fill=(228, 194, 150), width=3)
    d.rectangle([x0 + 40, top + 40, x1 - 40, 1470], outline=(172, 132, 94), width=4)
    d.rounded_rectangle([(x0 + x1) / 2 - 50, top + 70, (x0 + x1) / 2 + 50, top + 84], 6, fill=(150, 112, 80))
    mx = P_MON[0] + P_MON[2] / 2
    d.rounded_rectangle([mx - 56, 1206, mx + 56, 1218], 5, fill=(58, 60, 70))
    d.rounded_rectangle([1420, 1214, 1600, 1230], 5, fill=(236, 236, 240), outline=(190, 190, 198), width=2)
    for j in range(8): d.line([(1432 + j * 21, 1219), (1444 + j * 21, 1219)], fill=(200, 200, 208), width=3)
    d.ellipse([1630, 1214, 1660, 1232], fill=(236, 236, 240), outline=(190, 190, 198), width=2)
    d.rounded_rectangle([2040, 1172, 2070, 1216], 6, fill=(120, 186, 196)); d.arc([2062, 1180, 2084, 1204], 270, 90, fill=(120, 186, 196), width=5)
    kenza_phone(d, tt)


def kenza_hands(d, point=0.0):
    skin, col = R.R9.SKINS["kenza"], R.R9.SUITS["kenza"]; dark = tuple(int(v * 0.86) for v in col)
    for sg in (-1, 1):
        if sg < 0 and point > 0: continue
        x = KX + sg * 64
        d.rounded_rectangle([x - 24, 1182, x + 24, 1226], 14, fill=dark)
        d.ellipse([x - 18 + sg * 4, 1210, x + 18 + sg * 4, 1232], fill=skin)
    if point > 0:   # « On le fait ensemble » : elle montre l'écran
        sx, sy = KX - 87, 1188
        hx, hy = sx + (1668 - sx) * point, sy + (1066 - sy) * point
        d.line([(sx, sy), (hx, hy)], fill=dark, width=30)
        d.ellipse([hx - 17, hy - 15, hx + 17, hy + 15], fill=skin)


def rayan_seated(im, d, tt, ex):
    """Rayan sur le canapé : le haut du corps (coupé à l'assise), puis le devant du canapé, les jambes, les mains et le téléphone."""
    box = (int(RX - 210), 1000, int(RX + 210), int(SEAT + 14))
    lay = Image.new("RGBA", (box[2] - box[0], box[3] - box[1]), (0, 0, 0, 0)); q = ImageDraw.Draw(lay)
    hd = R.rayan(q, RX - box[0], R_FEET - box[1], R_H, ex[0], ex[1], ex[2])
    im.paste(lay, box[:2], lay)
    sofa_front(d)
    jeans, shoe, sole = (46, 58, 88), (236, 236, 240), (168, 168, 178)
    x, hip = RX, SEAT
    d.rounded_rectangle([x - 78, hip - 8, x + 78, hip + 44], 22, fill=jeans)
    for sg in (-1, 1):
        d.ellipse([x + sg * 40 - 34, hip + 16, x + sg * 40 + 34, hip + 70], fill=jeans)
        d.rounded_rectangle([x + sg * 40 - 26, hip + 44, x + sg * 40 + 26, 1590], 14, fill=jeans)
        d.rounded_rectangle([x + sg * 46 - 38, 1574, x + sg * 46 + 38, 1602], 12, fill=shoe); d.rectangle([x + sg * 46 - 38, 1598, x + sg * 46 + 38, 1606], fill=sole)
    skin, col = R.R9.SKINS["rayan"], R.R9.SUITS["rayan"]; dark = tuple(int(v * 0.85) for v in col)
    px, py = RPHONE
    d.rounded_rectangle([px - 21, py - 40, px + 21, py + 40], 9, fill=(40, 42, 54)); d.ellipse([px - 14, py - 32, px - 4, py - 22], fill=(90, 94, 110))   # dos du téléphone
    for sg in (-1, 1):
        d.line([(x + sg * 87, 1396), (px + sg * 26, py + 22)], fill=dark, width=28)
        d.ellipse([px + sg * 24 - 15, py + 8, px + sg * 24 + 15, py + 36], fill=skin)
    return hd[0] + box[0], hd[1] + box[1], hd[2]


def sofa_front(d):   # devant de l'assise, accoudoirs, pieds (dessinés devant Rayan)
    sx0, sx1 = SOFA; col, dark = (176, 94, 72), (156, 80, 60)
    d.rounded_rectangle([sx0 + 10, 1400, sx1 - 10, 1504], 24, fill=col)
    d.line([(sx0 + 40, 1408), (sx1 - 40, 1408)], fill=(204, 118, 94), width=6)
    for ax in (sx0 + 20, sx1 - 20):
        d.rounded_rectangle([ax - 56, 1236, ax + 56, 1506], 40, fill=dark); d.rounded_rectangle([ax - 56, 1236, ax + 56, 1290], 30, fill=(188, 104, 80))
    for lx in (sx0 + 40, sx1 - 60): d.rectangle([lx, 1504, lx + 20, 1532], fill=(110, 80, 56))


def coffee_table(d):
    d.polygon([(2620, 1478), (2980, 1478), (3000, 1496), (2600, 1496)], fill=(204, 164, 118))
    d.rectangle([2600, 1496, 3000, 1512], fill=(176, 134, 92))
    for lx in (2616, 2970): d.rectangle([lx, 1512, lx + 14, 1600], fill=(150, 110, 76))
    d.rectangle([2650, 1460, 2800, 1480], fill=(236, 222, 196), outline=(196, 176, 140), width=2); d.text((2725, 1470), "PIZZA", font=font(14), fill=(196, 86, 70), anchor="mm")
    d.rounded_rectangle([2872, 1434, 2898, 1480], 4, fill=(214, 52, 52)); d.rectangle([2872, 1440, 2898, 1446], fill=(236, 236, 240))
    d.rounded_rectangle([2930, 1448, 2958, 1480], 5, fill=(250, 250, 246), outline=(196, 196, 200), width=2)


def people(im, d, tt, name, k):
    ek = EXPR_K.get(name, ("dot", "smile", -0.6))
    if R.SPK[k] == "kenza": ek = (ek[0], R.talk(V, tt, k, ek[1]), ek[2])
    point = 0.0
    if name == "together":
        b = tt - T(8, "ensemble.") + 0.15
        if b > 0: point = ease(min(1.0, b / 0.3)); ek = (ek[0], ek[1], -0.8)
    d.rounded_rectangle([KX - 94, 1030, KX + 94, 1240], 30, fill=(58, 60, 70))   # dossier de la chaise
    box = (int(KX - 210), 900, int(KX + 210), 1240)   # Kenza assise : rien sous le plateau du bureau
    lay = Image.new("RGBA", (box[2] - box[0], box[3] - box[1]), (0, 0, 0, 0))
    hk = R.kenza(ImageDraw.Draw(lay), KX - box[0], K_FEET - box[1], K_H, *ek)
    im.paste(lay, box[:2], lay); hk = (hk[0] + box[0], hk[1] + box[1], hk[2])
    up = tt >= RUP
    if up:
        er = EXPR_R2.get(name, ("happy", "smile", -0.6))
        hr = R.rayan(d, RX2, R2_FEET, R_H, *er)
    desk_front(d, tt)
    kenza_hands(d, point)
    if up: sofa_front(d)
    else:
        er = EXPR_R.get(name, ("dot", "smile", 0.0))
        if R.SPK[k] == "rayan": er = (er[0], R.talk(V, tt, k, er[1]), er[2])
        hr = rayan_seated(im, d, tt, er)
    coffee_table(d)
    return hk, hr


# ---------- téléphones agrandis (bulles) ----------
def call_k(tt, on, off):   # apparition (pop) puis disparition (0,2 s)
    if tt < on or tt >= off + 0.2: return 0.0
    k = pop_k(tt - on) if on > 0 else 1.0
    return k * (1.0 - max(0.0, (tt - off) / 0.2))


def callouts(im, tt):
    # chaque bulle se retire quand la caméra cadre l'autre personnage (les deux bulles sont voisines : pas de bulle coupée au bord)
    kr = max(call_k(tt, -1.0, SPAN["deadline"][0] + 0.6), call_k(tt, T(1, "alerte"), SPAN["kenza_says"][0] + 0.1),
             call_k(tt, SPAN["zap"][0] - 0.15, SPAN["realinc"][0] + 0.35))
    if kr > 0.02:
        z = T(4, "zappe"); st, p = ("gone", (tt - z) / 0.35) if tt >= z else ("alert", 1.0)
        box = R.big_phone(im, *RCALL, CALL_S, kr, st, "Rayan", p, frm=(RPHONE[0], RPHONE[1] - 40))
        u = (tt - z + 0.12) / 0.5
        if box and 0 < u < 1:   # le pouce balaie l'alerte
            x0, y0, x1, y1 = box; h = y1 - y0; d = ImageDraw.Draw(im)
            tx = x0 + (x1 - x0) * (0.1 + 1.0 * ease(u)); ty = y0 + h * 0.48
            skin = R.R9.SKINS["rayan"]
            d.rounded_rectangle([tx - 17, ty - 10, tx + 17, ty + 60], 16, fill=skin, outline=tuple(int(v * 0.8) for v in skin), width=2)
            d.rounded_rectangle([tx - 10, ty - 4, tx + 10, ty + 16], 7, fill=(226, 196, 176))
    kk = max(call_k(tt, T(1, "alerte") + 0.14, SPAN["rayan_says"][0] + 0.1), call_k(tt, SPAN["kenza_says"][0] - 0.15, SPAN["zap"][0] + 0.05))
    if kk > 0.02:
        st = "done" if tt >= T(3, "réponds") + 0.05 else "alert"
        R.big_phone(im, *KCALL, CALL_S, kk, st, "Kenza", 1.0, frm=(KPHONE[0], KPHONE[1] - 40))
        c = tt - T(3, "réponds") - 0.15
        if c > 0 and kk > 0.9: R.check_mark(ImageDraw.Draw(im), KCALL[0] + 86, KCALL[1] - 166, 28, c / 0.3)


# ---------- étiquettes et objets de chaque plan (posés dans le décor) ----------
# Hauteurs (monde) : tête de Kenza vers y = 1010 (haut vers 960), de Rayan assis vers 1130 (haut vers 1075), de Rayan debout
# vers 898. Les cadrages gardent les étiquettes entre y = 140 et y = 925 à l'écran (onglets de TikTok, sous-titres).
def tag_out(im, txt, cx, cy, a, a_out, *args):
    """Étiquette qui apparaît à a = 0 puis s'efface en 0,25 s à partir de a = a_out."""
    if a < 0: return
    f = 1.0 if a < a_out else 1.0 - (a - a_out) / 0.25
    if f <= 0: return
    if f >= 1: tag(im, txt, cx, cy, a, *args); return
    box = (int(max(0, cx - 450)), int(max(0, cy - 160)), int(min(im.width, cx + 450)), int(min(im.height, cy + 160)))
    before = im.crop(box); tag(im, txt, cx, cy, a, *args)
    im.paste(Image.blend(before, im.crop(box), f), box[:2])


def overlays(im, name, tt, s0, e):
    d = ImageDraw.Draw(im); lt = tt - s0
    if name == "hook":
        tag(im, "ÉTUDIANT BOURSIER", 2330, 760, tt - T(0, "Étudiant"), WHITE, INK, 38, -2)
        tag(im, "+ AIDE AU LOGEMENT", 2330, 832, tt - T(0, "l'aide"), CAFB, WHITE, 36, 2)
    elif name == "crous":
        tag(im, "LE CROUS", 2330, 760, tt - T(0, "Crous"), WHITE, INK, 38, -2)
        a = tt - T(0, "bourse…")
        tag(im, "TA BOURSE", 2370, 834, a, GOLD, INK, 38, 2)
        if a > 0: R.coin(d, 2190, 834, 30, pop_k(a))
    elif name == "notenough":
        tag(im, "POUR LA CAF", 2300, 724, tt - T(0, "CAF,"), CAFB, WHITE, 38, -2)
        E.slam_text(im, "ÇA NE SUFFIT PAS", 2300, 806, tt - T(0, "suffit"), 48, RECRED, -3)
    elif name == "deadline":
        tag(im, "AVANT LE 22 JANVIER", 2470, 770, tt - T(0, "janvier,"), WHITE, INK, 36, -2)
        a = tt - T(0, "baisse.")
        tag(im, "TON AIDE BAISSE", 2450, 352, a, RECRED, WHITE, 38, 2)
        if a > 0.1: R.arrow(d, 2712, 318, 2712, 318 + 70 * ease(min(1.0, (a - 0.1) / 0.3)), RECRED, 10)
    elif name == "duo":
        tag(im, "KENZA", 1860, 880, tt - T(1, "Kenza"), KAC, WHITE, 46, -3)
        tag(im, "RAYAN", 2400, 990, tt - T(1, "Rayan,"), RAC, WHITE, 46, 3)
        tag(im, "COLOC", 2130, 760, tt - T(1, "colocation."), WHITE, INK, 40, -2)
    elif name == "both":
        tag(im, "BOURSIÈRE", 1900, 880, tt - T(1, "boursiers,"), KAC, WHITE, 40, -3)
        tag(im, "BOURSIER", 2350, 990, tt - T(1, "boursiers,") - 0.2, RAC, WHITE, 40, 3)
        tag(im, "AIDE AU LOGEMENT", 2130, 760, tt - T(1, "logement."), CAFB, WHITE, 38, -2)
    elif name == "alert":
        tag(im, "LA MÊME ALERTE", 2120, 712, tt - T(1, "même"), ALR, WHITE, 38, -2)
    elif name == "zap":
        R.stamp(im, "ZAPPÉE", RCALL[0], RCALL[1] - 30, tt - T(4, "l'alerte."), RECRED, 46, -12)
    elif name == "badidea":
        R.stamp(im, "ZAPPÉE", RCALL[0], RCALL[1] - 30, 9.0, RECRED, 46, -12)
        E.slam_text(im, "MAUVAISE IDÉE", 2330, 860, tt - T(4, "Mauvaise"), 46, RECRED, -3)
    elif name == "forfait":
        tag(im, "MONTANT FIXE", 3120, 926, tt - T(4, "fixe,"), WHITE, INK, 32, -2)
    elif name == "lower":
        tag(im, "PLUS BAS SI BOURSIER", 3120, 926, tt - T(4, "bas"), GOLD, INK, 32, 2)
    elif name == "seesaw":
        tag(im, "AIDE PLUS HAUTE", 3120, 926, tt - T(4, "haute."), MINT, WHITE, 34, -2)
    elif name in ("winter", "noanswer"):
        a = tt - T(5, "hiver,") if name == "winter" else 9.0
        tag(im, "CHAQUE HIVER", 2470, 333, a, WHITE, INK, 36, -2)
        b = tt - T(5, "demande") if name == "winter" else 9.0
        if b > 0:   # l'alerte arrive en décembre
            k = pop_k(b); x, y = CAL[0] + 256, CAL[1] - 6
            d.ellipse([x - 22 * k, y - 22 * k, x + 22 * k, y + 22 * k], fill=ALR, outline=WHITE, width=4)
            if k > 0.6: d.text((x, y + 1), "!", font=font(max(8, int(30 * k))), fill=WHITE, anchor="mm")
        c = tt - T(5, "confirmer") + 0.1 if name == "winter" else 9.0
        if c > 0: cal_band(im, c / 0.6)
        if name == "winter": tag(im, "CONFIRME TON STATUT", 2470, 768, c - 0.1, ALR, WHITE, 32, 2)
        else:
            R.stamp(im, "NON-BOURSIER", 2520, 600, tt - T(5, "non-boursier:"), RECRED, 44, -10)
    elif name == "flip":
        tag(im, "AIDE PLUS BASSE", 3120, 926, tt - T(5, "basse."), RECRED, WHITE, 34, 2)
    elif name == "aplals":
        tag(im, "APL", 3000, 926, tt - T(5, "l'APL"), CAFB, WHITE, 40, -3)
        tag(im, "ALS", 3240, 926, tt - T(5, "l'ALS."), CAFB, WHITE, 40, 3)
    elif name == "gap":
        a = tt - T(6, "1 700")
        tag(im, "+1 700 €", 3120, 610, a, GOLD, INK, 30, -3)
        tag(im, "REVENUS COMPTÉS", 3120, 926, a - 0.3, WHITE, INK, 30, 2)
    elif name == "nocent":
        E.slam_text(im, "SANS GAGNER", 2420, 900, tt - T(6, "sans", 2), 46, WHITE, -3)
        E.slam_text(im, "UN CENTIME", 2420, 968, tt - T(6, "centime."), 52, GOLD, -3)
    elif name == "foyer":
        tag(im, "LOGEMENT-FOYER : AUTRES MONTANTS", 3100, 392, tt - T(6, "logement-foyer,"), WHITE, INK, 26, -2)
        a = tt - T(6, "règle")
        tag(im, "MÊME RÈGLE", 3100, 926, a, MINT, WHITE, 36, 2)
        if a > 0.1: R.check_mark(d, 3100 - font(36).getlength("MÊME RÈGLE") / 2 - 62, 926, 26, (a - 0.1) / 0.3)
    elif name == "rayan_shock":
        tag(im, "+1 700 € COMPTÉS", 2420, 930, tt - T(7, "plus?"), GOLD, INK, 34, -2)
    elif name in ("crous_end", "caf_end"):
        tag(im, "LA BOURSE = LE CROUS", 1790, 650, tt - T(10, "Crous.") if name == "crous_end" else 9.0, GOLD, INK, 36, -2)
        if name == "caf_end": tag(im, "L'AIDE AU LOGEMENT = LA CAF", 1790, 732, tt - T(10, "CAF."), CAFB, WHITE, 30, 2)
    elif name == "confirmed":
        E.slam_text(im, "TU N'ES BOURSIER", 1800, 650, tt - T(10, "n'es"), 50, WHITE, -3)
        E.slam_text(im, "QUE SI TU L'AS CONFIRMÉ", 1800, 732, tt - T(10, "que"), 38, GOLD, -3)
    elif name == "end":
        tag(im, "CHAQUE ANNÉE", 2400, 800, tt - T(10, "année,") - 0.2, GOLD, INK, 50, -2)
        a = tt - T(10, "limite.")
        tag(im, "AVANT LA DATE LIMITE", 2350, 882, a, WHITE, INK, 40, 2)
        if a > 0.15:
            x, y = cal_xy(1, 22); R.check_mark(d, x + 22, y - 22, 20, (a - 0.15) / 0.3)


def register_sounds():   # sons calés sur les mots. D-023 : chaque catégorie garde un sens ; les gestes gardent des sons réels.
    s = V.sfx
    # Hook « freeze » : l'alerte (Banque : notification), le disque s'arrête et l'image se fige (Révélation : impact),
    # le cœur bat dans le silence (Psychologie), un tic quand l'image repart.
    s("ding", 0.12, key="h_ding"); s("scratch", FZ0 - 0.04, key="h_scr"); s("cine_hit", FZ0, key="h_hit")
    s("heartbeat", 0.55, key="h_hb1"); s("heartbeat", 1.15, key="h_hb2"); s("tick", FZ1 - 0.02, key="h_tick")
    s("ui_tick", T(0, "Étudiant")); s("ui_tick", T(0, "l'aide"), key="t_aide")
    s("ui_tick", T(0, "Crous")); s("coin", T(0, "bourse…"))                        # Argent : la bourse
    s("ui_tick", T(0, "CAF,"), key="t_caf"); s("hit", T(0, "suffit"))              # Révélation : ça ne suffit pas
    s("marker", T(0, "22") - 0.05); s("ui_tick", T(0, "janvier,"), key="t_jan"); s("low_tone", T(0, "baisse."))   # Danger : l'aide baisse
    for j in range(5): s("type", SPAN["duo"][0] + 0.15 + j * 0.13, key=("clavier", j))   # Kenza tape (geste)
    s("ui_tick", T(1, "Kenza"), key="t_k"); s("ui_tick", T(1, "Rayan,"), key="t_r"); s("ui_tick", T(1, "colocation."), key="t_coloc")
    s("ui_tick", T(1, "boursiers,"), key="t_b1"); s("ui_tick", T(1, "boursiers,") + 0.2, key="t_b2"); s("ui_tick", T(1, "logement."), key="t_apl")
    s("ding", T(1, "alerte"), key="d_r"); s("ding", T(1, "alerte") + 0.14, key="d_k")   # Banque : les deux notifications
    s("click", T(3, "réponds")); s("notif_ok", T(3, "réponds") + 0.12)               # geste, puis Succès : statut confirmé
    s("swipe", T(4, "zappe")); s("stamp", T(4, "l'alerte."))                          # le pouce balaie l'alerte ; tampon
    s("buzzer", T(4, "Mauvaise"))                                                      # Danger (court, pendant la voix off)
    s("erase", B_A0, key="erase1"); s("marker", T(4, "loue,") - 0.25, key="m1"); s("marker", T(4, "vrais") - 0.1, key="m2")
    s("whoosh", T(4, "revenus:") + 0.2)                                                # Révélation : pas les vrais revenus
    s("marker", T(4, "montant"), key="m3"); s("hit", T(4, "forfait."), key="h_forfait")   # Révélation : un forfait
    s("ui_tick", T(4, "bas"), key="t_bas")
    s("creak", T(4, "bas,") - 0.15, key="c1")
    for j in range(3): s("coin", T(4, "haute.") + j * 0.09, key=("piece", j))      # Argent : l'aide monte
    s("ui_tick", T(5, "hiver,"), key="t_hiver"); s("ding", T(5, "demande"), key="d_dem"); s("ui_tick", T(5, "confirmer"), key="t_conf")
    s("alarm_short", T(5, "non-boursier:"))                                            # Danger : compté non-boursier
    s("creak", T(5, "haut,") - 0.15, key="c2"); s("low_tone", T(5, "basse."), key="lt2")   # Danger : aide plus basse
    s("ui_tick", T(5, "l'APL"), key="t_apl2"); s("ui_tick", T(5, "l'ALS."), key="t_als")
    s("erase", B_B0, key="erase2"); s("marker", T(6, "2026,") - 0.15, key="m4"); s("marker", T(6, "location:") - 0.1, key="m5")
    s("counter", T(6, "6 900") - 0.05, key="bar1"); s("counter", T(6, "8 600") - 0.05, key="bar2")   # Calcul
    s("calc", T(6, "1 700") - 0.3)                                                     # Calcul : l'écart
    s("hit", T(6, "centime."), key="h_cent")                                           # Révélation : sans gagner un centime
    s("ui_tick", T(6, "logement-foyer,"), key="t_foyer"); s("ui_tick", T(6, "règle"), key="t_regle")
    s("heartbeat", T(7, "plus?"), key="hb3")                                           # Psychologie : l'erreur
    for j in range(6): s("type", T(8, "compte.") + 0.2 + j * 0.11, key=("clavier2", j))
    s("click", T(8, "ensemble."), key="c_ens")
    s("click", T(9, "l'appli"), key="c_app")
    for j in range(5): s("type", T(9, "caf.fr,") + j * 0.1, key=("clavier3", j))
    s("click", T(9, "Compte,"), key="c_mc"); s("click", T(9, "l'alerte") + 0.05, key="c_al"); s("ui_tick", T(9, "et") - 0.05, key="t_form")
    s("click", T(9, "Boursier"), key="c_b")
    s("ui_tick", T(9, "Non-boursier"), key="t_nb"); s("stamp", T(9, "déclaration,"), key="st_dec")
    s("click", T(9, "hasard."), key="c_val"); s("notif_ok", T(9, "hasard.") + 0.1, key="ok2")   # Succès : enregistré
    s("ui_tick", T(10, "Crous."), key="t_crous2"); s("ui_tick", T(10, "CAF."), key="t_caf2")
    s("slam", T(10, "n'es")); s("slam", T(10, "que"), key="slam2")
    s("shimmer", T(10, "année,") + 0.2); s("ui_tick", T(10, "limite."), key="t_lim")   # Succès : halo doux, sans fanfare


FADE = {}   # durée d'effacement des étiquettes du plan précédent (0,3 s par défaut)
FADE_IN = {}
_BG = []


def draw_world(tt, view):
    if not _BG: _BG.append(_background())
    tw = FZ0 if FZ0 <= tt < FZ1 else tt   # pendant le figement, rien ne bouge dans la pièce
    E.NOW, E.POP = tw, False
    im = _BG[0].copy(); d = ImageDraw.Draw(im)
    for p in PORTALS:
        if WC.World.visible(p.rect(), view, 10):
            pim = RIG.portal_image(p.name, tw) if RIG is not None else p.feed(tw)
            im.paste(pim.resize((round(p.w), round(p.h)), Image.BILINEAR, reducing_gap=2.0), (round(p.x0), round(p.y0)))
    props(im, d, tw, view)
    j = V.plan_at(tt); s0, name, k, e = V.PLANS[j]
    people(im, d, tw, name, k)
    fz = 1.0 if FZ0 <= tt < FZ1 else (1.0 - CR.smoother((tt - FZ1) / 0.3) if FZ1 <= tt < FZ1 + 0.3 else 0.0)
    if fz > 0:   # image figée : la pièce passe en gris ; l'alerte et les étiquettes restent en couleur
        bb = tuple(int(v) for v in view); reg = im.crop(bb)
        im.paste(Image.blend(reg, ImageOps.grayscale(reg).convert("RGB"), 0.92 * fz), bb[:2])
    E.NOW = tt
    callouts(im, tt)
    fd = FADE.get(name, 0.3)
    if j > 0 and fd > 0 and tt < s0 + fd:   # les étiquettes du plan précédent s'effacent
        sp, nprev, _, ep = V.PLANS[j - 1]
        bb = tuple(int(v) for v in view); saved = im.crop(bb)
        overlays(im, nprev, tt, sp, ep)
        im.paste(Image.blend(saved, im.crop(bb), 1.0 - CR.smoother((tt - s0) / fd)), bb[:2])
    fi = FADE_IN.get(name, 0.0)
    if fi > 0 and tt < s0 + fi:
        bb = tuple(int(v) for v in view); saved = im.crop(bb)
        overlays(im, name, tt, s0, e)
        im.paste(Image.blend(saved, im.crop(bb), CR.smoother((tt - s0) / fi)), bb[:2])
    else:
        overlays(im, name, tt, s0, e)
    return im


def post(im, tt):   # hook « freeze » : flash blanc quand l'image se fige
    a = tt - FZ0
    if 0 <= a < 0.14: im = Image.blend(im, Image.new("RGB", (W, H), (255, 255, 255)), 0.75 * (1 - a / 0.14))
    return im


# ---------- caméra ----------
# Cadrages : point visé (coordonnées de la colocation ; pour les plans dans l'écran, coordonnées de la scène 720 × 1280),
# zoom, inclinaison.
def FR(t, x, z, r=0.0, k=0.44):   # visage de Rayan assis à k × la hauteur de l'écran
    return K(t, x, FACE_R + (0.5 - k) * H / z, z, r)


def FK(t, x, z, r=0.0, k=0.42):   # visage de Kenza
    return K(t, x, FACE_K + (0.5 - k) * H / z, z, r)


def DUO(t, x, z, r=0.0, k=0.42):  # Kenza au bureau et Rayan sur le canapé
    return K(t, x, (FACE_K + FACE_R) / 2 + (0.5 - k) * H / z, z, r)


def END(t, x, z, r=0.0, k=0.40):  # Kenza assise et Rayan debout, au bureau
    return K(t, x, (FACE_K + FACE_RS) / 2 + (0.5 - k) * H / z, z, r)


CAM = {
    "hook": [FR(0.0, 2330, 1.05, 0, 0.47), FR("logement?+0.3", 2335, 1.06, -1, 0.47), FR(1.0, 2335, 1.06, -1, 0.47)],
    "crous": [FR(0.0, 2335, 1.06, 0, 0.47), FR("bourse…", 2340, 1.08, 1, 0.47), FR(1.0, 2340, 1.08, 1, 0.47)],
    "notenough": [K(0.0, 2300, 1060, 1.25), K("suffit", 2300, 1060, 1.3, -1), K(1.0, 2300, 1060, 1.31, -1)],
    "deadline": [K(0.0, 2470, 640, 1.2), K("janvier,", 2470, 630, 1.3, 1), K(1.0, 2470, 630, 1.31, 1)],
    "duo": [DUO(0.0, 2125, 0.82), DUO("Rayan,", 2135, 0.86, -1), DUO(1.0, 2135, 0.87, -1)],
    "both": [DUO(0.0, 2135, 0.87), DUO("logement.", 2125, 0.9, 1), DUO(1.0, 2125, 0.91, 1)],
    "alert": [DUO(0.0, 2125, 0.9), DUO("alerte", 2125, 0.95, -1), DUO(1.0, 2125, 0.96, -1)],
    "rayan_says": [FR(0.0, 2330, 1.15), FR("boursier.", 2340, 1.25, 1), FR(1.0, 2340, 1.26, 1)],
    "kenza_says": [FK(0.0, 1860, 1.15), FK("réponds", 1850, 1.25, -1), FK(1.0, 1850, 1.26, -1)],
    "zap": [FR(0.0, 2330, 1.2), FR("zappe", 2300, 1.32, 1), FR(1.0, 2300, 1.33, 1)],
    "badidea": [FR(0.0, 2300, 1.33, 1), FR(1.0, 2310, 1.3, -1)],
    "realinc": [K(0.0, 3120, 760, 1.1), K("vrais", 3120, 760, 1.15, -1), K(1.0, 3120, 760, 1.16, -1)],
    "forfait": [K(0.0, 3120, 760, 1.16), K("forfait.", 3130, 750, 1.2, 1), K(1.0, 3130, 750, 1.21, 1)],
    "lower": [K(0.0, 3130, 760, 1.18), K("boursier.", 3120, 780, 1.2, -1), K(1.0, 3120, 780, 1.21, -1)],
    "seesaw": [K(0.0, 3120, 780, 1.15), K("haute.", 3120, 790, 1.22, 1), K(1.0, 3120, 790, 1.23, 1)],
    "winter": [K(0.0, 2470, 640, 1.2), K("confirmer", 2470, 630, 1.28, -1), K(1.0, 2470, 630, 1.29, -1)],
    "noanswer": [K(0.0, 2470, 630, 1.28), K("non-boursier:", 2500, 620, 1.32, 1), K(1.0, 2500, 620, 1.33, 1)],
    "flip": [K(0.0, 3120, 780, 1.18), K("basse.", 3120, 790, 1.25, -1), K(1.0, 3120, 790, 1.26, -1)],
    "aplals": [K(0.0, 3120, 770, 1.2), K(1.0, 3120, 760, 1.24, 1)],
    "amounts": [K(0.0, 3120, 760, 1.12), K("location:", 3120, 760, 1.16, -1), K(1.0, 3120, 760, 1.17, -1)],
    "bar1": [K(0.0, 3120, 770, 1.17), K("boursier,", 3110, 770, 1.2, 1), K(1.0, 3110, 770, 1.21, 1)],
    "bar2": [K(0.0, 3110, 770, 1.2), K("bourse.", 3130, 770, 1.2, -1), K(1.0, 3130, 770, 1.21, -1)],
    "gap": [K(0.0, 3130, 770, 1.2), K("1 700", 3140, 750, 1.28, 1), K(1.0, 3140, 750, 1.29, 1)],
    "nocent": [FR(0.0, 2420, 1.25, 0, 0.41), FR("centime.", 2420, 1.35, -1, 0.41), FR(1.0, 2420, 1.36, -1, 0.41)],
    "foyer": [K(0.0, 3080, 760, 1.0), K("règle", 3090, 760, 1.04, 1), K(1.0, 3090, 760, 1.05, 1)],
    "rayan_shock": [FR(0.0, 2400, 1.28, 0, 0.40), FR("alerte?", 2400, 1.38, -1, 0.40), FR(1.0, 2400, 1.39, -1, 0.40)],
    "together": [FK(0.0, 1760, 1.05), FK("ensemble.", 1700, 0.97, 1), FK(1.0, 1700, 0.96, 1)],
    "app": [K(0.0, 360, 640, 1.0, 0), K("Mon", 360, 560, 1.12, -1), K(1.0, 360, 560, 1.13, -1)],
    "clickalert": [K(0.0, 360, 560, 1.13), K("l'alerte", 380, 520, 1.2, 1), K(1.0, 380, 520, 1.21, 1)],
    "status": [K(0.0, 360, 620, 1.08), K(1.0, 360, 620, 1.1)],
    "yes": [K(0.0, 360, 620, 1.1), K("toujours.", 360, 610, 1.15, -1), K(1.0, 360, 610, 1.16, -1)],
    "honest": [K(0.0, 360, 620, 1.1), K("déclaration,", 360, 625, 1.12, 1), K("hasard.", 360, 640, 1.1, -1), K(1.0, 360, 640, 1.1, -1)],
    "crous_end": [END(0.0, 1800, 0.95), END("Crous.", 1790, 1.0, -1), END(1.0, 1790, 1.01, -1)],
    "caf_end": [END(0.0, 1790, 1.01), END("CAF.", 1800, 1.03, 1), END(1.0, 1800, 1.04, 1)],
    "confirmed": [END(0.0, 1800, 1.02), END("confirmé.", 1810, 1.06, -1), END(1.0, 1810, 1.07, -1)],
    "end": [K(0.0, 2180, 880, 0.75, 0), K("limite.", 2200, 870, 0.72, 0), K(1.0, 2210, 870, 0.7, 0)],
}
PORTAL_PLANS = ("app", "clickalert", "status", "yes", "honest")
SPACES = {n: "ecran" for n in PORTAL_PLANS}
MOVES = {"flip": dict(D=0.62, shift=0.3),   # le tampon NON-BOURSIER tient avant le départ vers le tableau
         "end": dict(shift=0.2)}              # « que si tu l'as confirmé » reste à l'image avant le recul final

PORTALS = [WC.Portal("ecran", *P_MON, mon_feed)]

V.hook_style = "freeze"   # D-019 (la vidéo 32 avait « whip ») ; sons du hook réglés à la main dans register_sounds()
V.bed = [(0.0, FZ1, "none"), (FZ1, V.TOTAL, "home")]; V.bed_gain = 0.45   # D-020 : silence pendant le figement, puis l'appartement le soir
_a0, _a1 = SPAN["app"][0], SPAN["honest"][1]
_c1 = V.STARTS[10] + V.CLIPS[10]["words"][-1][2]   # la musique redescend après le dernier mot
V.score = [(0.0, FZ1, 0.0), (FZ1, _a0, 0.4), (_a0, _a1, 0.8), (_a1, _c1, 0.7), (_c1, V.TOTAL, 0.25)]; V.score_kind = "bright"; V.score_gain = 0.2
V.clip_fx = {k: "aecho=0.8:0.5:22|40:0.10|0.06" for k in (2, 3, 7, 8)}   # acoustique de la pièce pour Rayan et Kenza
register_sounds()
RIG = None
RIG = WC.World(V, (WW, WH), draw_world, PORTALS, CAM, spaces=SPACES, cover=COVER if os.path.exists(COVER) else None,
               moves=MOVES, post=post, burst=0.5, roll_scale=0.3)
_cam = RIG.cam
RIG.cam = lambda t: _cam(FZ1 if t < FZ1 else t)   # pendant le figement, la caméra ne bouge pas (pas d'arrivée depuis la couverture)
V = RIG.install()


def monde(out, cadres=False, tt=50.0, sc=0.42):   # la colocation vue d'un coup (avec le cadrage de repos de chaque plan si demandé)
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
    elif sys.argv[1] == "--none":
        pass
    else:
        if RIG.cover is None: print("ATTENTION : pas de couverture (lancer d'abord : python3 covers.py 33)")
        V.render(sys.argv[1])
