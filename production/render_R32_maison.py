"""EXPLIQUÉ n° 32, version « maison » (18/12/2026) : un seul lieu, la caméra s'y promène (D-016 à D-022).

Le lieu est l'appartement de Sarah, le matin. C'est aussi la règle de la vidéo : la garde se fait chez Sarah.
Un seul grand décor (4400 × 2160 points), de gauche à droite :
- la fenêtre (la rue, la maison de Martine en face) ;
- le frigo américain (aimants : « combien ? », le curseur des revenus, la déclaration d'impôts) ;
- la cuisine, puis la table (le contrat, l'ordinateur, le téléphone ; au mur, le planning des matins) ;
- Sarah debout, prête à partir ; Martine dans son fauteuil ; Léo sur le tapis d'éveil avec ses cubes ;
- le buffet (la lettre de retraite), la télé (la fiche du CMG), la porte d'entrée (le manteau de Martine).
La caméra ne coupe jamais (world_camera). Elle avance, recule, monte, descend, traverse la pièce et pivote.
Pour le CMG et le piège, elle plonge dans la télé ou dans la fenêtre, puis elle en ressort.
Hook « whip » (D-019 ; les vidéos 26 à 31 : iris, whip, freeze, flash, glitch, iris) : après la couverture, la caméra
file de la porte d'entrée jusqu'au tapis d'éveil.
Tout est dessiné par code (D-001). La 1re image reste la couverture (videos/X32_couverture.png, faite dans ce décor par
« python3 covers.py 32 » : à refaire avant le rendu si le décor change).

Usage : python3 render_R32_maison.py SORTIE.mp4
        python3 render_R32_maison.py --planche t1,t2,… SORTIE.png   (images choisies, pour vérifier)
        python3 render_R32_maison.py --monde SORTIE.png [--cadres]   (le décor vu d'un coup ; --cadres : cadrage de chaque plan)
        python3 render_R32_maison.py --check                          (cadrages, et quelques images par plan)
"""
import os, sys, math, random
from PIL import Image, ImageDraw, ImageFilter
import render_R32 as R
import rec_base as RB
import camera_rig as CR
import world_camera as WC
from world_camera import K

HERE = os.path.dirname(os.path.abspath(__file__))
COVER = os.path.join(HERE, "..", "videos", "X32_couverture.png")
E, P, V = R.E, R.P, R.V
W, H = R.W, R.H
tag, font, ease, back, pop_k = R.tag, R.font, R.ease, R.back, R.pop_k
CORAL, GOLD, WHITE, INK, MINT, RECRED, CAFB = R.CORAL, R.GOLD, R.WHITE, R.INK, R.MINT, R.RECRED, R.CAFB
SAC, MAC, LEOC = R.SAC, R.MAC, R.LEOC
PJC = (40, 120, 150)   # couleur de l'écran Pajemploi (neutre : pas le logo)
T = V.T
SPAN = {p[1]: (p[0], p[3]) for p in V.PLANS}

# ---------- l'appartement (coordonnées du monde) ----------
WW, WH = 4400, 2160
CEIL, BASE = 84, 1362              # bas de la corniche, pied du mur
FEET = 1490                        # Sarah debout : tête vers y = 1035, chaussures vers y = 1630
SARAH_X = 2190
ARM_X, M_FEET, M_H = 2520, 1549, 400   # Martine assise dans le fauteuil : tête vers y = 1135, assise vers y = 1401
LEO_X, LEO_BASE, LEO_S = 2860, 1640, 1.2   # Léo assis sur le tapis : tête vers y = 1436
TABLE = (1480, 1232, 2060)         # table : x0, bord avant du plateau, x1
TOP_Y = 1214                       # dessus de la table (pied des objets posés)
LAPTOP_X, PAPER_X, PHONE_X = 1590, 1770, 1955
FRIDGE = (760, 640, 1100, 1420)
CAL = (1930, 620)                  # planning des matins, au mur au-dessus de la table
CLK = (1250, 380, 70)              # horloge de la cuisine (8 h passées)
BUFFET = (3090, 1130, 3340, 1420)
DOOR = (3920, 560, 4100)
MPHONE = (2388, 1204)              # le téléphone de Martine, debout sur l'accoudoir gauche
P_WIN, P_TV = (250, 450, 330), (3430, 430, 340)   # portails (x0, y0, largeur ; format 9:16)
FACE_S, FACE_M, FACE_L = 1035, 1135, 1436


def _portal_box(p):
    x0, y0, w = p; return x0, y0, x0 + w, y0 + H * w / W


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


def _armchair_back(d):   # fauteuil de Martine : dossier, oreilles, assise (le devant est redessiné sur elle)
    x = ARM_X; col, dark, light = (120, 150, 134), (98, 126, 112), (144, 174, 156)
    d.rounded_rectangle([x - 150, 1066, x + 150, 1420], 70, fill=col)
    d.rounded_rectangle([x - 124, 1090, x + 124, 1400], 56, fill=light)
    for sg in (-1, 1): d.rounded_rectangle([x + sg * 150 - 40, 1120, x + sg * 150 + 40, 1300], 30, fill=dark)
    d.rounded_rectangle([x - 136, 1380, x + 136, 1440], 24, fill=dark)


def _calendar(d):   # planning mural : 4 semaines × 7 jours (les soleils des matins se posent pendant la vidéo)
    cx, cy = CAL; w, h = 300, 330; x0, y0 = cx - w / 2, cy - h / 2
    d.rounded_rectangle([x0 + 8, y0 + 10, x0 + w + 8, y0 + h + 10], 14, fill=(196, 184, 166))
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], 14, fill=(252, 250, 244))
    d.rounded_rectangle([x0, y0, x0 + w, y0 + 60], 14, fill=RECRED); d.rectangle([x0, y0 + 40, x0 + w, y0 + 60], fill=RECRED)
    d.text((cx, y0 + 31), "PLANNING", font=font(26), fill=WHITE, anchor="mm")
    for sx in (-0.3, 0.3): d.rounded_rectangle([cx + sx * w - 6, y0 - 16, cx + sx * w + 6, y0 + 14], 4, fill=(120, 120, 130))
    for i, c in enumerate("LMMJVSD"): d.text((x0 + 26 + i * 41, y0 + 84), c, font=font(20), fill=(110, 110, 124), anchor="mm")
    for r in range(4):
        for i in range(7):
            cx_, cy_ = x0 + 26 + i * 41, y0 + 126 + r * 52
            d.rounded_rectangle([cx_ - 18, cy_ - 20, cx_ + 18, cy_ + 20], 6, outline=(214, 210, 200), width=2)


CAL_DAYS = (0, 2, 4)   # lundi, mercredi, vendredi : trois matins par semaine
def cal_cell(r, i):
    x0, y0 = CAL[0] - 150, CAL[1] - 165
    return x0 + 26 + i * 41, y0 + 126 + r * 52


def _background():
    im = Image.new("RGB", (WW, WH), (238, 230, 216)); d = ImageDraw.Draw(im)
    top, bot = (230, 222, 206), (244, 238, 226)
    for y in range(CEIL, BASE, 6):
        k = min(1.0, (y - CEIL) / 760); d.rectangle([0, y, WW, y + 6], fill=tuple(int(top[i] + (bot[i] - top[i]) * k) for i in range(3)))
    lay = Image.new("L", (WW, WH), 0); q = ImageDraw.Draw(lay)   # peinture à rayures très discrètes
    for x in range(0, WW, 90): q.rectangle([x, CEIL, x + 44, BASE], fill=8)
    im.paste(Image.new("RGB", (WW, WH), (170, 150, 120)), (0, 0), lay); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, WW, CEIL], fill=(250, 247, 240))
    d.rectangle([0, CEIL - 14, WW, CEIL + 6], fill=(252, 250, 244)); d.line([(0, CEIL + 7), (WW, CEIL + 7)], fill=(210, 200, 184), width=3)
    # crédence carrelée de la cuisine
    d.rectangle([1100, 790, 1400, 1066], fill=(236, 240, 238))
    for x in range(1100, 1401, 50): d.line([(x, 790), (x, 1066)], fill=(206, 214, 212), width=2)
    for y in range(790, 1067, 38): d.line([(1100, y), (1400, y)], fill=(206, 214, 212), width=2)
    # sol : parquet clair en perspective, tapis d'éveil
    d.rectangle([0, BASE, WW, WH], fill=(204, 168, 126))
    for x in range(-1700, WW + 1700, 116): d.line([(x, BASE), (x + (x - 2300) * 0.6, WH)], fill=(190, 154, 114), width=3)
    for j in range(10): d.line([(0, BASE + 2 + j * 4), (WW, BASE + 2 + j * 4)], fill=tuple(int(c * (0.86 + 0.014 * j)) for c in (204, 168, 126)), width=4)
    mat = [(2450, 1470), (3240, 1470), (3330, 1800), (2380, 1800)]
    d.polygon(mat, fill=(120, 186, 196))
    cols = ((246, 196, 84), (236, 120, 110), (140, 200, 130), (150, 160, 230))
    for r in range(3):   # dalles de mousse colorées
        for c in range(6):
            u0, u1, v0, v1 = c / 6, (c + 1) / 6, r / 3, (r + 1) / 3
            def at(u, v): xa = 2450 + (2380 - 2450) * v; xb = 3240 + (3330 - 3240) * v; return xa + (xb - xa) * u, 1470 + 330 * v
            pts = [at(u0 + 0.01, v0 + 0.02), at(u1 - 0.01, v0 + 0.02), at(u1 - 0.01, v1 - 0.02), at(u0 + 0.01, v1 - 0.02)]
            d.polygon(pts, fill=cols[(r + c) % 4])
    d.rectangle([0, BASE - 18, WW, BASE + 2], fill=(250, 246, 238)); d.line([(0, BASE - 18), (WW, BASE - 18)], fill=(220, 208, 192), width=2)
    # soleil du matin : la lumière de la fenêtre tombe sur le parquet
    sun = Image.new("L", (WW, WH), 0); q = ImageDraw.Draw(sun)
    q.polygon([(260, BASE + 6), (590, BASE + 6), (1250, WH), (560, WH)], fill=60)
    q.polygon([(250, 450), (580, 450), (900, 1360), (420, 1360)], fill=16)   # rayon dans l'air
    im.paste(Image.new("RGB", (WW, WH), (255, 238, 196)), (0, 0), sun.filter(ImageFilter.GaussianBlur(26)))
    # ombres portées (une couche floutée)
    sh = Image.new("L", (WW, WH), 0); q = ImageDraw.Draw(sh)
    for p, m in ((P_TV, 18), (P_WIN, 22)):
        x0, y0, x1, y1 = _portal_box(p); q.rectangle([x0 - m + 10, y0 - m + 14, x1 + m + 10, y1 + m + 14], fill=255)
    q.rectangle([FRIDGE[0] + 6, FRIDGE[1] + 10, FRIDGE[2] + 26, FRIDGE[3]], fill=220)
    q.rectangle([1100, 520, 1420, 800], fill=140); q.rectangle([1100, 1066, 1420, 1420], fill=170)
    q.rectangle([3380, 1140, 3830, 1410], fill=220); q.rectangle([DOOR[0] - 20, DOOR[1] - 20, DOOR[2] + 30, BASE], fill=160)
    q.rectangle([BUFFET[0] + 10, BUFFET[1], BUFFET[2] + 24, BUFFET[3]], fill=200)
    q.rectangle([TABLE[0] + 20, 1240, TABLE[2] + 20, 1470], fill=150); q.rounded_rectangle([ARM_X - 140, 1080, ARM_X + 176, 1460], 60, fill=190)
    im.paste(Image.new("RGB", (WW, WH), (112, 86, 64)), (0, 0), sh.filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * 0.2)))
    x0, y0, x1, y1 = _portal_box(P_WIN); _glow(im, (x0 - 110, y0 - 80, x1 + 110, y1 + 200), (255, 244, 214), 110, 70)
    d = ImageDraw.Draw(im)
    # la fenêtre (la rue), rideaux, radiateur, plante
    d.rectangle([x0 - 22, y0 - 22, x1 + 22, y1 + 22], fill=(250, 248, 242)); d.rectangle([x0 - 4, y0 - 4, x1 + 4, y1 + 4], fill=(214, 212, 206))
    d.rounded_rectangle([x0 - 46, y1 + 18, x1 + 46, y1 + 40], 4, fill=(246, 240, 230)); d.line([(x0 - 46, y1 + 40), (x1 + 46, y1 + 40)], fill=(206, 196, 182), width=3)
    d.rounded_rectangle([x0 + 20, 1120, x1 - 20, 1290], 10, fill=(244, 242, 236))
    for xx in range(int(x0) + 40, int(x1) - 30, 28): d.line([(xx, 1130), (xx, 1280)], fill=(218, 214, 206), width=6)
    for cx0 in (x0 - 122, x1 + 30):
        d.rounded_rectangle([cx0, 404, cx0 + 92, 1342], 26, fill=(236, 214, 170))
        for k in range(1, 4): d.line([(cx0 + k * 23, 420), (cx0 + k * 23 + (6 if k % 2 else -6), 1330)], fill=(220, 196, 150), width=4)
    d.rounded_rectangle([x0 - 146, 390, x1 + 146, 402], 5, fill=(150, 120, 90))
    for ex in (x0 - 152, x1 + 138): d.ellipse([ex, 386, ex + 14, 406], fill=(150, 120, 90))
    _plant(d, 60, 1440, 1.25)
    # frigo américain (deux portes), avec quelques aimants et un dessin d'enfant
    fx0, fy0, fx1, fy1 = FRIDGE; mid = (fx0 + fx1) / 2
    d.rounded_rectangle([fx0, fy0, fx1, fy1], 22, fill=(226, 230, 234), outline=(176, 182, 190), width=4)
    d.line([(mid, fy0 + 6), (mid, fy1 - 30)], fill=(176, 182, 190), width=4)
    for sg in (-1, 1): d.rounded_rectangle([mid + sg * 18 - 6, 860, mid + sg * 18 + 6, 1170], 6, fill=(150, 158, 168))
    d.rectangle([fx0 + 10, fy1 - 30, fx1 - 10, fy1 - 14], fill=(160, 166, 176))
    for (mx, my, c) in ((800, 700, (236, 120, 110)), (1060, 690, (246, 196, 84)), (812, 1240, (120, 186, 196)), (1052, 1300, (140, 200, 130))):
        d.ellipse([mx - 13, my - 13, mx + 13, my + 13], fill=c)
    d.rectangle([980, 1200, 1076, 1320], fill=(252, 252, 248)); d.ellipse([1010, 1218, 1046, 1254], fill=(250, 210, 90))   # dessin : soleil, bonhomme
    d.line([(1028, 1262), (1028, 1296)], fill=(60, 90, 170), width=4); d.line([(1012, 1276), (1044, 1276)], fill=(60, 90, 170), width=4)
    d.ellipse([1066 - 9, 1196 - 9, 1066 + 9, 1196 + 9], fill=(236, 120, 110))
    # cuisine : meubles bas, plan de travail, placards hauts, cafetière, corbeille de fruits, biberon
    d.rectangle([1100, 1066, 1400, 1420], fill=(248, 246, 240)); d.rectangle([1094, 1056, 1406, 1076], fill=(196, 170, 130))
    for x in (1100, 1250): d.rectangle([x + 8, 1090, x + 142, 1410], outline=(222, 218, 208), width=3); d.rounded_rectangle([x + 60, 1110, x + 90, 1118], 3, fill=(150, 150, 160))
    d.rectangle([1100, 520, 1400, 790], fill=(248, 246, 240))
    for x in (1100, 1250): d.rectangle([x + 8, 528, x + 142, 782], outline=(222, 218, 208), width=3); d.rounded_rectangle([x + 60, 760, x + 90, 768], 3, fill=(150, 150, 160))
    d.rounded_rectangle([1130, 930, 1210, 1056], 12, fill=(60, 62, 70)); d.rectangle([1146, 1010, 1194, 1040], fill=(36, 36, 42)); d.ellipse([1160, 950, 1180, 970], fill=(200, 80, 70))
    d.chord([1270, 1000, 1390, 1070], 0, 180, fill=(200, 160, 110))
    for (ax, ay, c) in ((1300, 1010, (220, 60, 60)), (1330, 1004, (250, 200, 60)), (1360, 1012, (120, 180, 80))): d.ellipse([ax - 18, ay - 18, ax + 18, ay + 18], fill=c)
    d.rounded_rectangle([1232, 990, 1258, 1056], 8, fill=(240, 244, 250), outline=(190, 200, 214), width=2); d.rectangle([1236, 978, 1254, 992], fill=(120, 186, 196))
    # horloge de la cuisine (le cadran ; les aiguilles bougent à chaque image)
    x, y, r = CLK; d.ellipse([x - r - 8, y - r - 8, x + r + 8, y + r + 8], fill=(90, 86, 84)); d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE)
    for j in range(12):
        a = j * math.pi / 6; d.line([(x + math.sin(a) * r * 0.8, y - math.cos(a) * r * 0.8), (x + math.sin(a) * r * 0.92, y - math.cos(a) * r * 0.92)], fill=(80, 80, 90), width=4)
    # la table : chaises derrière, plateau, ceinture, pieds ; une tasse de café
    for cx_ in (1610, 1930):
        d.rectangle([cx_ - 70, 1060, cx_ - 56, 1230], fill=(150, 110, 76)); d.rectangle([cx_ + 56, 1060, cx_ + 70, 1230], fill=(150, 110, 76))
        d.rounded_rectangle([cx_ - 76, 1050, cx_ + 76, 1076], 8, fill=(170, 126, 88)); d.rectangle([cx_ - 56, 1110, cx_ + 56, 1124], fill=(160, 118, 82))
    x0, top, x1 = TABLE
    d.polygon([(x0 + 40, top - 34), (x1 - 40, top - 34), (x1, top), (x0, top)], fill=(196, 150, 104))
    d.rectangle([x0, top, x1, top + 30], fill=(170, 124, 84)); d.line([(x0, top + 1), (x1, top + 1)], fill=(214, 172, 126), width=3)
    for lx in (x0 + 26, x1 - 50): d.rectangle([lx, top + 30, lx + 24, 1470], fill=(150, 106, 70))
    d.rounded_rectangle([2008, TOP_Y - 44, 2040, TOP_Y - 4], 6, fill=(250, 250, 246), outline=(200, 196, 190), width=2)
    d.arc([2032, TOP_Y - 36, 2052, TOP_Y - 14], 270, 90, fill=(200, 196, 190), width=4); d.ellipse([2012, TOP_Y - 48, 2036, TOP_Y - 40], fill=(110, 70, 44))
    # cadre photo au-dessus de la table : Martine et Léo bébé
    fx0, fy0, fx1, fy1 = 1520, 520, 1700, 700
    d.rectangle([fx0 - 12, fy0 - 12, fx1 + 12, fy1 + 12], fill=(150, 112, 80)); d.rectangle([fx0, fy0, fx1, fy1], fill=(214, 228, 236))
    d.ellipse([1560, 560, 1610, 610], fill=R.R9.SKINS["martine"]); d.chord([1556, 552, 1614, 590], 180, 360, fill=R.HAIR_M)
    d.rounded_rectangle([1546, 612, 1624, 700], 20, fill=R.R9.SUITS["martine"]); d.ellipse([1620, 610, 1660, 650], fill=(224, 178, 142)); d.ellipse([1610, 640, 1676, 690], fill=(196, 222, 240))
    _calendar(d)
    _armchair_back(d)
    # cubes (une tour) et ballon sur le tapis ; panier à jouets
    for j, c in enumerate(((214, 70, 70), (70, 120, 200), (246, 196, 84))):
        d.rectangle([3000 - 26 + (j % 2) * 6, 1640 - 52 * (j + 1), 3000 + 26 + (j % 2) * 6, 1640 - 52 * j], fill=c, outline=tuple(int(v * 0.75) for v in c), width=3)
        d.text((3003 + (j % 2) * 6, 1640 - 52 * j - 26), "OÉL"[j], font=font(24), fill=WHITE if j < 2 else (130, 90, 30), anchor="mm")   # se lit L-É-O de haut en bas
    d.rectangle([3060, 1690, 3110, 1740], fill=(140, 200, 130), outline=(100, 150, 96), width=3)
    d.ellipse([2660, 1690, 2740, 1770], fill=(236, 120, 110)); d.arc([2672, 1700, 2728, 1760], 200, 330, fill=WHITE, width=6)
    d.rounded_rectangle([3110, 1500, 3270, 1600], 20, fill=(214, 186, 140));
    for x in range(3124, 3260, 22): d.line([(x, 1508), (x + 6, 1594)], fill=(190, 160, 116), width=4)
    d.ellipse([3140, 1470, 3190, 1520], fill=(150, 160, 230)); d.rectangle([3196, 1462, 3236, 1510], fill=(246, 196, 84))
    # buffet : lampe, photo, l'enveloppe de la caisse de retraite
    bx0, by0, bx1, by1 = BUFFET
    d.rounded_rectangle([bx0 - 10, by0 - 14, bx1 + 10, by0 + 4], 5, fill=(150, 110, 76)); d.rectangle([bx0, by0 + 4, bx1, by1], fill=(178, 136, 96))
    for xx in ((bx0 + bx1) / 2,): d.line([(xx, by0 + 16), (xx, by1 - 12)], fill=(150, 112, 78), width=3)
    for xx in ((bx0 + bx1) / 2 - 24, (bx0 + bx1) / 2 + 24): d.ellipse([xx - 6, 1270, xx + 6, 1282], fill=(120, 90, 62))
    d.rectangle([bx1 - 50, 1000, bx1 - 42, by0 - 14], fill=(110, 100, 90)); d.polygon([(bx1 - 92, 1000), (bx1 + 0, 1000), (bx1 - 16, 930), (bx1 - 76, 930)], fill=(240, 220, 176))
    d.rectangle([bx0 + 120, 1010, bx0 + 196, 1110], fill=(150, 112, 80)); d.rectangle([bx0 + 128, 1018, bx0 + 188, 1102], fill=(226, 214, 196))
    d.polygon([(bx0 + 24, by0 - 14), (bx0 + 110, by0 - 14), (bx0 + 100, by0 - 30), (bx0 + 34, by0 - 30)], fill=(244, 236, 214))   # enveloppe posée
    # télé et son meuble
    x0, y0, x1, y1 = _portal_box(P_TV); cx = (x0 + x1) / 2
    d.rounded_rectangle([3380, 1150, 3830, 1176], 6, fill=(120, 88, 66)); d.rectangle([3394, 1176, 3816, 1404], fill=(150, 114, 86))
    for xx in (3535, 3675): d.line([(xx, 1186), (xx, 1396)], fill=(124, 94, 70), width=3)
    d.rectangle([cx - 20, y1 + 16, cx + 20, 1146], fill=(58, 60, 70)); d.rounded_rectangle([cx - 86, 1138, cx + 86, 1150], 5, fill=(58, 60, 70))
    d.rounded_rectangle([x0 - 18, y0 - 18, x1 + 18, y1 + 18], 14, fill=(26, 28, 36)); d.rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], fill=(12, 12, 16))
    d.ellipse([cx - 4, y1 + 7, cx + 4, y1 + 15], fill=(200, 60, 50))
    # porte d'entrée, portemanteau : le manteau et le sac de Martine (elle vient d'arriver)
    x0, y0, x1 = DOOR
    d.rectangle([x0 - 18, y0 - 18, x1 + 18, BASE - 16], fill=(246, 240, 230)); d.rectangle([x0, y0, x1, BASE - 16], fill=(240, 236, 228))
    for yy in (y0 + 40, y0 + 420): d.rectangle([x0 + 22, yy, x1 - 22, yy + 330], outline=(214, 208, 198), width=6)
    d.ellipse([x0 + 18, 960, x0 + 34, 976], fill=(190, 170, 110)); d.rectangle([x0 + 70, 700, x1 - 70, 712], fill=(190, 170, 110))
    d.rectangle([4236, 700, 4250, 1420], fill=(120, 90, 62)); d.rounded_rectangle([4196, 1404, 4290, 1424], 6, fill=(120, 90, 62))
    for hx_ in (4206, 4280): d.line([(4243, 720), (hx_, 760)], fill=(120, 90, 62), width=8)
    d.polygon([(4206, 760), (4170, 1150), (4290, 1150), (4262, 760)], fill=(150, 88, 116)); d.rectangle([4196, 760, 4250, 790], fill=(130, 74, 100))
    d.rounded_rectangle([4250, 820, 4330, 920], 14, fill=(110, 70, 56)); d.arc([4262, 776, 4318, 836], 180, 360, fill=(110, 70, 56), width=6)
    _plant(d, 3870, 1440, 0.9)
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


TV_SEQ = ["aid", "cmg"]
TV_END = {"aid": SPAN["aid"][1], "cmg": SPAN["work"][1]}   # la fiche du CMG se remplit pendant « âge » et « travail »


def tv_panel(n, tt):   # écran n à l'instant tt (figé à la fin de sa séquence)
    e = TV_END[n]
    if tt >= e - 0.02: return cached(("tv", n), lambda: tv_panel_live(n, e - 0.02))
    return tv_panel_live(n, tt)


def tv_panel_live(n, tt):
    E.NOW = tt; im = blank(); R.TV[n](V, im, tt); return im


SLIDE = (0.25, 0.15)   # l'écran suivant glisse de 0,25 s avant à 0,15 s après le début de son plan


def tv_feed(tt):
    on = SPAN["aid"][0] - 0.15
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


WIN_PLANS = ("her_house", "agreed")


def win_feed(tt):   # la rue ; pendant le piège : Martine emmène Léo chez elle, croix, badge ; puis tout s'efface
    s0, e = SPAN["her_house"][0], SPAN["agreed"][1]
    base = lambda: cached("rue", lambda: R.street(V, blank(), 0.0, live=False))
    if tt < s0 - 0.7 or tt >= e + 0.45: return base()
    E.NOW = tt
    j = V.plan_at(tt); name = V.PLANS[j][1]
    im = R.street(V, blank(), tt)
    R.win_tags(V, im, tt, name if name in WIN_PLANS else ("agreed" if tt >= e else "her_house"))
    f = (tt - e) / 0.45   # tout s'efface pendant que la caméra sort de la fenêtre
    return Image.blend(im, base(), CR.smoother(f)) if f > 0 else im


# ---------- accessoires animés ----------
def clock_hands(d, tt):   # 8 h 05, l'horloge avance doucement
    x, y, r = CLK; hours = 8.08 + tt / 3600 * 20
    ah, am = hours / 12 * 2 * math.pi, (hours % 1) * 2 * math.pi
    d.line([(x, y), (x + math.sin(ah) * r * 0.5, y - math.cos(ah) * r * 0.5)], fill=INK, width=8)
    d.line([(x, y), (x + math.sin(am) * r * 0.75, y - math.cos(am) * r * 0.75)], fill=INK, width=5)
    d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=RECRED)


def sun_icon(d, x, y, r, k=1.0):
    if k <= 0.02: return
    r = r * k
    for j in range(8):
        a = j * math.pi / 4; d.line([(x + math.cos(a) * r * 1.15, y + math.sin(a) * r * 1.15), (x + math.cos(a) * r * 1.6, y + math.sin(a) * r * 1.6)], fill=(240, 170, 40), width=max(2, int(r * 0.25)))
    d.ellipse([x - r, y - r, x + r, y + r], fill=(250, 200, 60))


def calendar_marks(d, tt):
    a0 = T(1, "Trois") - 0.05
    for r in range(4):
        for n, i in enumerate(CAL_DAYS):
            x, y = cal_cell(r, i)
            a = tt - (a0 + (0.12 * n if r == 0 else 0.35 + r * 0.12 + n * 0.05))
            if a > 0: sun_icon(d, x, y, 11, pop_k(a, 0.2))
            b = tt - (T(5, "heures") - 0.15 + (r * 3 + n) * 0.05)   # « elle déclare les heures » : chaque matin se coche
            if b > 0: R.check_mark(d, x + 10, y + 10, 10, b / 0.25)


def laptop_screen(tt):
    s0 = SPAN["request"][0]
    def scr(d, x0, y0, x1, y1):
        w, h = x1 - x0, y1 - y0
        if tt < s0 - 0.3:   # bureau : fond d'écran
            for j in range(0, int(h), 6): k = j / h; d.rectangle([x0, y0 + j, x1, y0 + j + 6], fill=(int(120 + 60 * k), int(170 + 40 * k), int(220 - 10 * k)))
            d.ellipse([x0 + w * 0.62, y0 + h * 0.18, x0 + w * 0.82, y0 + h * 0.18 + w * 0.2], fill=(255, 236, 170))
            return
        d.rectangle([x0, y0, x1, y0 + h * 0.2], fill=(46, 96, 160))
        d.text(((x0 + x1) / 2, y0 + h * 0.1), "DEMANDE DE CMG", font=font(max(8, int(h * 0.1))), fill=WHITE, anchor="mm")
        for j in range(3):   # les champs se remplissent
            yy = y0 + h * (0.32 + j * 0.15)
            d.rounded_rectangle([x0 + w * 0.08, yy, x1 - w * 0.08, yy + h * 0.1], 6, fill=WHITE, outline=(190, 196, 210), width=2)
            p = min(1.0, max(0.0, (tt - s0 - 0.1 - j * 0.35) / 0.35))
            if p > 0: d.line([(x0 + w * 0.12, yy + h * 0.05), (x0 + w * 0.12 + w * (0.5 - 0.12 * j) * p, yy + h * 0.05)], fill=(120, 126, 140), width=max(2, int(h * 0.03)))
        sent = tt >= T(5, "CAF.")
        bx0, by0, bx1, by1 = x0 + w * 0.26, y0 + h * 0.8, x1 - w * 0.26, y0 + h * 0.94
        d.rounded_rectangle([bx0, by0, bx1, by1], int(h * 0.05), fill=(60, 160, 100) if sent else (46, 96, 160))
        d.text(((bx0 + bx1) / 2, (by0 + by1) / 2), "ENVOYÉE" if sent else "ENVOYER", font=font(max(8, int(h * 0.075))), fill=WHITE, anchor="mm")
    return scr


def phone_screen(tt):
    sd, sp = SPAN["declare"][0], SPAN["pajeplus"][0]
    def scr(d, x0, y0, x1, y1):
        w, h = x1 - x0, y1 - y0
        if tt < sd - 0.3:   # écran verrouillé : l'heure
            for j in range(0, int(h), 5): k = j / h; d.rectangle([x0, y0 + j, x1, y0 + j + 5], fill=(int(70 + 50 * k), int(80 + 40 * k), int(140 + 30 * k)))
            d.text(((x0 + x1) / 2, y0 + h * 0.25), "8:05", font=font(max(8, int(w * 0.34))), fill=WHITE, anchor="mm")
            return
        d.rectangle([x0, y0, x1, y0 + h * 0.16], fill=PJC)
        d.text(((x0 + x1) / 2, y0 + h * 0.08), "PAJEMPLOI +" if tt >= sp - 0.1 else "PAJEMPLOI", font=font(max(8, int(w * 0.13))), fill=WHITE, anchor="mm")
        if tt < sp - 0.1:
            d.text(((x0 + x1) / 2, y0 + h * 0.26), "HEURES DU MOIS", font=font(max(8, int(w * 0.1))), fill=INK, anchor="mm")
            for r in range(4):
                for n in range(3):
                    cx, cy = x0 + w * (0.25 + n * 0.25), y0 + h * (0.38 + r * 0.09)
                    ok = tt >= T(5, "heures") - 0.15 + (r * 3 + n) * 0.05
                    d.rounded_rectangle([cx - w * 0.09, cy - h * 0.035, cx + w * 0.09, cy + h * 0.035], 4, fill=(200, 236, 214) if ok else (236, 238, 244))
            done = tt >= T(5, "Pajemploi.")
            label = "DÉCLARÉ" if done else "DÉCLARER"
        else:
            d.text(((x0 + x1) / 2, y0 + h * 0.34), "SALAIRE", font=font(max(8, int(w * 0.14))), fill=INK, anchor="mm")
            d.text(((x0 + x1) / 2, y0 + h * 0.44), "DE MARTINE", font=font(max(8, int(w * 0.12))), fill=INK, anchor="mm")
            done = tt >= T(6, "verse")
            label = "VERSÉ" if done else "VERSER"
        bx0, by0, bx1, by1 = x0 + w * 0.12, y0 + h * 0.8, x1 - w * 0.12, y0 + h * 0.92
        d.rounded_rectangle([bx0, by0, bx1, by1], int(h * 0.04), fill=(60, 160, 100) if done else PJC)
        d.text(((bx0 + bx1) / 2, (by0 + by1) / 2), label, font=font(max(8, int(w * 0.12))), fill=WHITE, anchor="mm")
    return scr


def mphone_screen(tt):   # téléphone de Martine : le salaire arrive
    a = tt - T(6, "Martine.")
    def scr(d, x0, y0, x1, y1):
        w, h = x1 - x0, y1 - y0
        for j in range(0, int(h), 5): k = j / h; d.rectangle([x0, y0 + j, x1, y0 + j + 5], fill=(int(160 + 40 * k), int(110 + 30 * k), int(140 + 30 * k)))
        if a > 0:
            d.rounded_rectangle([x0 + w * 0.06, y0 + h * 0.3, x1 - w * 0.06, y0 + h * 0.56], 6, fill=WHITE)
            d.text(((x0 + x1) / 2, y0 + h * 0.43), "+ €", font=font(max(8, int(w * 0.3))), fill=(40, 140, 90), anchor="mm")
    return scr


def props(im, d, tt, view):
    vis = lambda box, m=80: WC.World.visible(box, view, m)
    x, y, r = CLK
    if vis((x - r, y - r, x + r, y + r)): clock_hands(d, tt)
    if vis((CAL[0] - 160, CAL[1] - 180, CAL[0] + 160, CAL[1] + 180)): calendar_marks(d, tt)
    if vis((LAPTOP_X - 210, TOP_Y - 320, LAPTOP_X + 210, TOP_Y)): R.laptop(d, LAPTOP_X, TOP_Y, 0.95, laptop_screen(tt))
    if vis((PHONE_X - 70, TOP_Y - 260, PHONE_X + 70, TOP_Y)):
        d.polygon([(PHONE_X - 40, TOP_Y), (PHONE_X + 40, TOP_Y), (PHONE_X + 24, TOP_Y - 26), (PHONE_X - 24, TOP_Y - 26)], fill=(90, 92, 104))
        R.phone_flat(d, PHONE_X, TOP_Y - 20 - 128 * 0.85, 0.85, phone_screen(tt))
    if tt >= SPAN["contract"][0] - 0.05 and vis((PAPER_X - 110, TOP_Y - 40, PAPER_X + 110, TOP_Y)):   # le contrat posé sur la table
        d.polygon([(PAPER_X - 80, TOP_Y - 6), (PAPER_X + 70, TOP_Y - 6), (PAPER_X + 56, TOP_Y - 30), (PAPER_X - 66, TOP_Y - 30)], fill=(252, 250, 244), outline=(200, 196, 188))
        d.line([(PAPER_X - 50, TOP_Y - 18), (PAPER_X + 30, TOP_Y - 18)], fill=(196, 198, 206), width=3)


# ---------- personnages ----------
EXPR_S = {"hook": ("dot", "smile", 0.6), "sarah": ("happy", "smile", 0.0), "mornings": ("happy", "smile", 0.2), "martine": ("happy", "smile", 0.7),
          "free": ("dot", "flat", 0.7), "pay_wish": ("dot", "flat", 0.8), "pleasure": ("happy", "smile", 0.8), "employer": ("happy", "smile", 0.0),
          "contract": ("dot", "smile", -0.8), "request": ("dot", "smile", -0.8), "declare": ("dot", "smile", -0.6), "pajeplus": ("dot", "smile", -0.5),
          "rest": ("happy", "smile", -0.2), "trap": ("wide", "o", 0.3), "pension_q": ("dot", "smile", 0.7), "notcheat": ("happy", "smile", 0.2),
          "value": ("happy", "smile", 0.6), "end": ("happy", "smile", 0.6)}
EXPR_M = {"hook": ("happy", "smile", 0.6), "paid": ("wide", "o", -0.2), "caf_tax": ("happy", "smile", 0.2), "martine": ("happy", "smile", 0.6),
          "free": ("happy", "smile", 0.6), "pay_wish": ("dot", "smile", -0.7), "pleasure": ("happy", "big", -0.6), "employer": ("happy", "smile", -0.5),
          "pajeplus": ("wide", "smile", 0.4), "rest": ("happy", "smile", -0.4), "trap": ("dot", "smile", 0.3), "pension_q": ("wide", "o", -0.3),
          "fullrate": ("happy", "smile", 0.6), "keeps": ("happy", "big", 0.3), "rules2027": ("dot", "smile", 0.5), "check": ("dot", "smile", 0.5),
          "notcheat": ("happy", "smile", -0.3), "value": ("happy", "smile", 0.6), "end": ("happy", "smile", 0.5)}
EXPR_L = {"hook": ("happy", -0.3, 0.0), "free": ("laugh", 0.0, 1.0), "pleasure": ("laugh", -0.5, 0.0), "pension_q": ("o", -0.5, 0.0),
          "value": ("laugh", -0.3, 0.0), "end": ("laugh", -0.2, 1.0), "trap": ("happy", -0.4, 0.0)}


_SH = []
def shadow(im, x, y=1630, w=1.0):
    if not _SH:
        lay = Image.new("RGBA", (300, 80), (40, 24, 16, 0)); ImageDraw.Draw(lay).ellipse([40, 24, 260, 56], fill=(40, 24, 16, 90))
        _SH.append(lay.filter(ImageFilter.GaussianBlur(8)))
    im.paste(_SH[0], (int(x - 150), int(y - 40)), _SH[0])


def seated_martine(im, d, tt, ex, wave=0.0):
    """Martine dans son fauteuil : le haut du corps (coupé à l'assise), puis l'assise, les genoux, les jambes, les accoudoirs."""
    x, feet, h = ARM_X, M_FEET, M_H
    hip = feet - 0.37 * h
    box = (int(x - 210), 950, int(x + 210), int(hip + 14))
    lay = Image.new("RGBA", (box[2] - box[0], box[3] - box[1]), (0, 0, 0, 0)); q = ImageDraw.Draw(lay)
    hd = R.martine(q, x - box[0], feet - box[1], h, ex[0], ex[1], ex[2])
    im.paste(lay, box[:2], lay)
    trous, shoe = (78, 74, 92), (60, 44, 40)
    d.rounded_rectangle([x - 132, hip + 2, x + 132, hip + 92], 26, fill=(134, 166, 150))       # devant de l'assise
    d.rounded_rectangle([x - 78, hip - 8, x + 78, hip + 44], 22, fill=trous)                   # cuisses, vues de face
    for sg in (-1, 1):
        d.ellipse([x + sg * 40 - 34, hip + 16, x + sg * 40 + 34, hip + 70], fill=trous)          # genoux
        d.rounded_rectangle([x + sg * 40 - 26, hip + 44, x + sg * 40 + 26, 1588], 14, fill=trous)  # jambes
        d.rounded_rectangle([x + sg * 46 - 34, 1578, x + sg * 46 + 34, 1604], 10, fill=shoe)
    skin = R.R9.SKINS["martine"]
    for sg in (-1, 1): d.ellipse([x + sg * 84 - 15, hip + 2, x + sg * 84 + 15, hip + 30], fill=skin)   # mains sur les genoux
    col, dark = (120, 150, 134), (98, 126, 112)
    for sg in (-1, 1):   # accoudoirs
        ax = x + sg * 132
        d.rounded_rectangle([ax - 34, 1250, ax + 34, 1470], 26, fill=col); d.rounded_rectangle([ax - 34, 1250, ax + 34, 1290], 20, fill=(144, 174, 156))
        d.rectangle([ax - 26, 1470, ax - 12, 1500], fill=(110, 80, 56)); d.rectangle([ax + 12, 1470, ax + 26, 1500], fill=(110, 80, 56))
    if wave > 0:   # « Laisse, ma chérie » : elle fait non de la main
        sx, sy = x - 70, hd[1] + box[1] + 70
        hx_, hy_ = x - 150 + 22 * math.sin(tt * 18), hd[1] + box[1] - 10
        hx_, hy_ = sx + (hx_ - sx) * wave, sy + (hy_ - sy) * wave
        d.line([(sx, sy), (hx_, hy_)], fill=R.R9.SUITS["martine"], width=26)
        d.ellipse([hx_ - 18, hy_ - 22, hx_ + 18, hy_ + 22], fill=skin)
    R.phone_flat(d, MPHONE[0], MPHONE[1], 0.36, mphone_screen(tt))
    return hd[0] + box[0], hd[1] + box[1], hd[2]


def people(im, d, tt, name, k):
    sp = R.SPK[k]
    em = EXPR_M.get(name, ("dot", "smile", 0.5))
    if sp == "martine": em = (em[0], R.talk(V, tt, k, em[1]), em[2])
    wave = 0.0
    if name == "pleasure":
        a, b = T(3, "Laisse,") - 0.15, T(3, "chérie.") + 0.45
        wave = min(1.0, max(0.0, min((tt - a) / 0.2, (b - tt) / 0.2)))
    hm = seated_martine(im, d, tt, em, wave)
    es = EXPR_S.get(name, ("dot", "smile", 0.4))
    ms = R.talk(V, tt, k, es[1]) if sp == "sarah" else es[1]
    shadow(im, SARAH_X)
    hs = R.sarah(d, SARAH_X, FEET, 440, es[0], ms, es[2])
    el = EXPR_L.get(name, ("happy", -0.2, 0.0))
    arms = el[2]
    if name == "free": arms = pop_k(tt - T(1, "Gratuitement.") + 0.1, 0.3)
    shadow(im, LEO_X, LEO_BASE + 8, 1.0)
    hl = R.toddler(d, LEO_X, LEO_BASE, LEO_S, tt, el[0], el[1], arms)
    return hs, hm, hl


def tag_out(im, txt, cx, cy, a, a_out, *args):
    """Étiquette qui apparaît à a = 0 puis s'efface en 0,25 s à partir de a = a_out."""
    if a < 0: return
    f = 1.0 if a < a_out else 1.0 - (a - a_out) / 0.25
    if f <= 0: return
    if f >= 1: tag(im, txt, cx, cy, a, *args); return
    box = (int(max(0, cx - 450)), int(max(0, cy - 160)), int(min(im.width, cx + 450)), int(min(im.height, cy + 160)))
    before = im.crop(box); tag(im, txt, cx, cy, a, *args)
    im.paste(Image.blend(before, im.crop(box), f), box[:2])


def coin(d, x, y, r, k=1.0):
    r = r * k
    if r < 3: return
    d.ellipse([x - r, y - r, x + r, y + r], fill=GOLD, outline=(160, 120, 40), width=max(2, int(r * 0.1)))
    d.text((x, y + 2), "€", font=font(max(8, int(r * 1.2))), fill=(120, 84, 24), anchor="mm")


def house_icon(d, cx, cy, s=1.0, col=SAC):
    d.polygon([(cx - 80 * s, cy - 10 * s), (cx, cy - 80 * s), (cx + 80 * s, cy - 10 * s)], fill=col)
    d.rectangle([cx - 60 * s, cy - 10 * s, cx + 60 * s, cy + 70 * s], fill=col); d.rectangle([cx - 18 * s, cy + 20 * s, cx + 18 * s, cy + 70 * s], fill=WHITE)


def loupe(im, x, y, r, zoom=1.25):   # loupe : le verre grossit vraiment ce qu'il y a dessous (rien n'est caché)
    r = int(r)
    if r < 8: return
    rs = r / zoom
    reg = im.crop((int(x - rs), int(y - rs), int(x + rs), int(y + rs))).resize((2 * r, 2 * r), Image.BICUBIC)
    reg = Image.blend(reg, Image.new("RGB", reg.size, (214, 236, 248)), 0.15)
    m = Image.new("L", (2 * r, 2 * r), 0); ImageDraw.Draw(m).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255)
    im.paste(reg, (int(x - r), int(y - r)), m)
    d = ImageDraw.Draw(im); s = r / 62
    d.line([(x + 0.68 * r, y + 0.68 * r), (x + 1.5 * r, y + 1.5 * r)], fill=(110, 76, 50), width=max(4, int(20 * s)))
    d.ellipse([x - r, y - r, x + r, y + r], outline=(60, 64, 76), width=max(3, int(11 * s)))
    d.arc([x - 0.7 * r, y - 0.7 * r, x + 0.3 * r, y + 0.3 * r], 190, 260, fill=WHITE, width=max(2, int(7 * s)))


def arc_pts(x0, y0, x1, y1, lift, p, n=40):   # arc de x0,y0 à x1,y1 (bosse « lift » vers le haut), jusqu'à la fraction p
    pts = []
    for i in range(int(n * p) + 1):
        u = i / n; pts.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u - lift * math.sin(math.pi * u)))
    return pts


# ---------- étiquettes et objets de chaque plan (posés dans le décor) ----------
# Hauteurs (monde) : tête de Sarah vers y = 1035 (haut vers 980), de Martine vers 1135 (haut vers 1065), de Léo vers 1436.
# Les cadrages mettent les visages au-dessus des sous-titres ; aucune étiquette ne monte sous les boutons du haut de TikTok.
def overlays(im, name, tt, s0, e, hs, hm, hl):
    d = ImageDraw.Draw(im); lt = tt - s0
    if name == "hook":
        tag(im, "GRATUIT ?", 2730, 1010, tt - T(0, "gratuitement?"), WHITE, INK, 46, -3)
    elif name == "paid":
        a = tt - T(0, "payée.") + 0.1
        coin(d, 2372, 1140, 62, pop_k(a))
        tag(im, "PAYÉE ?", 2560, 985, a - 0.1, GOLD, INK, 50, 3)
    elif name == "caf_tax":
        tag(im, "LA CAF PAIE UNE PARTIE", 2690, 900, tt - T(0, "CAF…"), CAFB, WHITE, 35, -2)
        tag(im, "L'ÉTAT REND 50 % DU RESTE", 2690, 1000, tt - T(0, "moitié"), GOLD, INK, 35, 2)
    elif name == "sarah":
        tag(im, "SARAH", SARAH_X, 905, tt - T(1, "Sarah,"), SAC, WHITE, 46, -3)
        tag(im, "AIDE-SOIGNANTE", SARAH_X, 820, tt - T(1, "aide-soignante."), WHITE, INK, 30, 2)
    elif name == "mornings":
        tag(im, "3 MATINS / SEMAINE", CAL[0], 418, tt - T(1, "matins"), GOLD, INK, 34, -2)
    elif name == "martine":
        tag(im, "SA MÈRE", ARM_X + 30, 915, tt - T(1, "mère"), WHITE, INK, 28, 2)
        tag(im, "MARTINE", ARM_X + 30, 1000, tt - T(1, "Martine"), MAC, WHITE, 42, -3)
        tag(im, "LÉO", LEO_X + 20, 1222, tt - T(1, "Léo,"), LEOC, WHITE, 42, 3)
        tag(im, "2 ANS", LEO_X + 20, 1302, tt - T(1, "deux"), WHITE, INK, 30, -2)
    elif name == "free":
        R.stamp(im, "GRATUIT", 2700, 1010, tt - T(1, "Gratuitement."), RECRED, 64, -10)
    elif name == "pay_wish":
        a = tt - T(2, "peux") + 0.05; k = pop_k(a)
        if k > 0.05: R.wallet(d, 2040, 1250, 0.9 * k, 1.0)
        b = tt - T(2, "payer…") + 0.05
        if b > 0:
            coin(d, SARAH_X + 150, 900, 40, pop_k(b))
            if tt > T(2, "mais"): E.cross(d, SARAH_X + 150, 900, 50, (tt - T(2, "mais")) / 0.15)
    elif name == "pleasure":
        a = tt - T(3, "plaisir.") + 0.1; k = pop_k(a, 0.3)
        if k > 0.05: R.heart(d, ARM_X + 70, 985 + 6 * math.sin(tt * 6), 0.9 * k)
    elif name == "employer":
        tag(im, "EMPLOYEUSE", SARAH_X + 15, 905, tt - T(5, "l'employeuse"), SAC, WHITE, 36, -3)
        tag(im, "SALARIÉE", ARM_X + 10, 1000, tt - T(5, "l'employeuse") - 0.45, MAC, WHITE, 36, 3)   # tôt : la caméra repart vers le contrat juste après « mère »
    elif name == "contract":
        a = tt - T(5, "contrat") + 0.1; k = pop_k(a, 0.3)
        if k > 0.05: R.paper(d, PAPER_X, 990, 0.72 * k, "CONTRAT DE TRAVAIL", SAC, 5, (tt - T(5, "domicile,") + 0.1) / 0.6)
        tag(im, "GARDE D'ENFANT", PAPER_X, 705, tt - T(5, "garde"), WHITE, INK, 30, -2)
        tag(im, "À DOMICILE", PAPER_X, 785, tt - T(5, "domicile,"), GOLD, INK, 34, 2)
    elif name == "request":
        tag(im, "À LA CAF", LAPTOP_X, 852, tt - T(5, "CAF."), CAFB, WHITE, 38, -2)
    elif name == "declare":
        tag(im, "CHAQUE MOIS", PHONE_X - 10, 848, tt - T(5, "Chaque"), GOLD, INK, 34, 2)
        tag(im, "PAJEMPLOI", PHONE_X - 10, 928, tt - T(5, "Pajemploi."), PJC, WHITE, 32, -2)
    elif name == "pajeplus":
        tag(im, "PAJEMPLOI +", PHONE_X - 5, 890, tt - T(6, "plus,"), PJC, WHITE, 32, -2)
        a = tt - T(6, "verse") + 0.1
        if a > 0:
            p = ease(min(1.0, a / 0.7)); x0, y0, x1, y1 = PHONE_X + 75, 1015, MPHONE[0] - 10, MPHONE[1] - 70
            pts = arc_pts(x0, y0, x1, y1, 240, p)
            if len(pts) > 1:
                for i in range(0, len(pts) - 1, 2): d.line([pts[i], pts[i + 1]], fill=GOLD, width=12)
                ex_, ey_ = pts[-1]; px, py = pts[-2] if len(pts) > 1 else (x0, y0); ang = math.atan2(ey_ - py, ex_ - px)
                d.polygon([(ex_ + 26 * math.cos(ang), ey_ + 26 * math.sin(ang)), (ex_ + 18 * math.cos(ang + 2.3), ey_ + 18 * math.sin(ang + 2.3)), (ex_ + 18 * math.cos(ang - 2.3), ey_ + 18 * math.sin(ang - 2.3))], fill=GOLD)
            if p < 1:   # un billet voyage le long de la flèche
                bx, by = pts[-1]
                d.rounded_rectangle([bx - 40, by - 22, bx + 40, by + 22], 6, fill=(120, 190, 130), outline=(70, 130, 80), width=3)
                d.text((bx, by), "€", font=font(28), fill=(40, 90, 50), anchor="mm")
        tag(im, "SALAIRE", (PHONE_X + MPHONE[0]) / 2 + 10, 790, tt - T(6, "salaire"), GOLD, INK, 38, 2)
        tag(im, "REÇU", MPHONE[0] - 10, 1112, tt - T(6, "Martine."), MINT, WHITE, 30, -3)
    elif name == "rest":
        a = tt - T(6, "paie") + 0.1
        x0, x1, y, hb = 1990, 2510, 850, 34; xm = x0 + (x1 - x0) * 0.55
        if a > 0:
            p = ease(min(1.0, a / 0.35))
            d.rounded_rectangle([x0 - 6, y - hb - 6, x0 + (x1 - x0) * p + 6, y + hb + 6], 18, fill=WHITE)
            d.rounded_rectangle([x0, y - hb, min(xm, x0 + (x1 - x0) * p), y + hb], 14, fill=CAFB)
            if p > 0.56: d.rounded_rectangle([xm + 4, y - hb, x0 + (x1 - x0) * p, y + hb], 14, fill=GOLD)
            d.text((x0 + 22, y), "AIDE", font=font(32), fill=WHITE, anchor="lm") if tt > T(6, "l'aide.") - 0.3 else None
            R.txt(d, "(schéma)", x0 + 6, y + 60, 24, (90, 96, 110), "lm")
        tag(im, "SALAIRE DE MARTINE", (x0 + x1) / 2, 760, a - 0.05, WHITE, INK, 28, -2)
        tag(im, "SARAH PAIE LE RESTE", 2385, 950, tt - T(6, "reste"), SAC, WHITE, 30, 3)
    elif name == "trap":
        a = tt - T(7, "Attention") + 0.05; k = pop_k(a)
        if k > 0.05: R.warn_sign(d, 2300, 860, 0.85 * k)
        tag(im, "PIÈGE", 2300, 985, tt - T(7, "piège:"), CORAL, WHITE, 40, -3)
        b = tt - T(7, "chez") + 0.05; kb = pop_k(b)
        if kb > 0.05: house_icon(d, 2650, 870, 0.75 * kb)
        tag(im, "CHEZ SARAH", 2650, 985, tt - T(7, "Sarah."), SAC, WHITE, 36, 3)
        c = tt - T(7, "Sarah.") - 0.15
        if c > 0: R.check_mark(d, 2722, 832, 30, c / 0.3)
    elif name == "howmuch":
        E.slam_text(im, "COMBIEN ?", 930, 800, lt + 0.02, 64, GOLD, -3)
        for j, (wd, lab, x) in enumerate((("heures", "HEURES", 850), ("revenus", "REVENUS", 1012))):
            a = tt - T(8, wd) + 0.08; k = pop_k(a)
            if k > 0.05:
                d.rounded_rectangle([x - 72 * k, 960 - 70 * k, x + 72 * k, 960 + 70 * k], 12, fill=(252, 250, 244), outline=(176, 182, 190), width=3)
                d.ellipse([x - 9, 960 - 80 * k, x + 9, 960 - 62 * k], fill=RECRED)
                if j == 0: R.mini_clock(d, x, 940, 34 * k, 9.0)
                else:
                    for i in range(3): d.line([(x - 40 * k, 922 + i * 16 * k), (x + 40 * k, 922 + i * 16 * k)], fill=(176, 182, 196), width=max(2, int(6 * k)))
                    d.text((x, 958 + 6 * k), "€", font=font(max(8, int(30 * k))), fill=(40, 120, 80), anchor="mm")
                d.text((x, 1004), lab, font=font(max(8, int(24 * k))), fill=INK, anchor="mm")
        tag(im, "ÇA DÉPEND", 930, 1110, tt - T(8, "dépend"), WHITE, INK, 30, 2)
    elif name == "slider":
        y0, y1 = 790, 1075
        for x, lab in ((850, "REVENUS"), (1012, "AIDE CAF")):
            d.rounded_rectangle([x - 46, y0 - 70, x + 46, y1 + 20], 16, fill=(252, 250, 244), outline=(176, 182, 190), width=3)
            d.text((x, y0 - 40), lab, font=font(20), fill=INK, anchor="mm")
            d.rounded_rectangle([x - 10, y0, x + 10, y1], 8, fill=(220, 224, 232))
        u = ease((tt - T(8, "modestes,") + 0.2) / 0.5)   # le curseur des revenus descend
        ky = y0 + 20 + (y1 - y0 - 40) * u
        d.rounded_rectangle([850 - 36, ky - 18, 850 + 36, ky + 18], 10, fill=SAC, outline=WHITE, width=3)
        v = ease((tt - T(8, "CAF") + 0.15) / 0.5)        # l'aide monte
        top = y1 - (y1 - y0) * (0.25 + 0.7 * v)
        d.rounded_rectangle([1012 - 22, top, 1012 + 22, y1], 10, fill=CAFB)
        if u > 0.05: R.arrow(d, 760, 840, 760, 840 + 160 * u, CORAL, 10)
        if v > 0.05: R.arrow(d, 1102, 1060, 1102, 1060 - 160 * v, MINT, 10)
        tag(im, "MODESTES", 850, 1112, tt - T(8, "modestes,"), SAC, WHITE, 28, -2)
        tag(im, "PLUS D'AIDE", 1012, 700, tt - T(8, "paie."), CAFB, WHITE, 30, 2)
    elif name == "tax":
        a = tt - T(8, "encore,") + 0.1
        x0, x1, y, hb = 790, 1070, 960, 40
        xm = (x0 + x1) / 2
        if a > 0:
            p = ease(min(1.0, a / 0.3))
            s = ease((tt - T(8, "moitié")) / 0.45)   # la moitié droite s'en va : elle est rendue
            if s <= 0: d.rounded_rectangle([x0, y - hb, x0 + (x1 - x0) * p, y + hb], 14, fill=GOLD)
            else: d.rounded_rectangle([x0, y - hb, xm, y + hb], 14, fill=GOLD)
            if s > 0:
                col = tuple(int(GOLD[i] + (MINT[i] - GOLD[i]) * s) for i in range(3))
                d.rounded_rectangle([xm + 6 + 90 * s, y - hb - 30 * s, x0 + (x1 - x0) * p + 90 * s, y + hb - 30 * s], 14, fill=col)
            if s > 0.3: d.text((xm + 76 + 90 * s, y - 30 * s), "−50 %", font=font(34), fill=WHITE, anchor="mm")
        tag(im, "CE QU'ELLE PAIE ENCORE", 930, 860, a - 0.05, WHITE, INK, 26, -2)
        tag(im, "CRÉDIT D'IMPÔT", 980, 1070, tt - T(8, "crédit"), MINT, WHITE, 34, 2)
    elif name == "box7db":
        a = tt - T(8, "Case") + 0.1; k = pop_k(a, 0.3)
        if k > 0.05:
            x0, y0, x1, y1 = R.paper(d, 940, 1000, 0.8 * k, "IMPÔTS", (70, 90, 140), 3)
            if k > 0.9:
                for r in range(3):   # cases du formulaire
                    for c in range(3):
                        bx, by = 858 + c * 82, 1048 + r * 46
                        d.rectangle([bx - 32, by - 16, bx + 32, by + 16], outline=(150, 156, 170), width=2)
                bx, by = 940, 1094
                d.rectangle([bx - 32, by - 16, bx + 32, by + 16], fill=(255, 236, 170), outline=INK, width=3)
                d.text((bx, by), "7DB", font=font(24), fill=INK, anchor="mm")
                b = tt - T(8, "7DB.")
                if b > 0: d.arc([bx - 60, by - 40, bx + 60, by + 40], -90, -90 + 360 * ease(b / 0.35), fill=RECRED, width=7)
        tag(im, "CASE 7DB", 940, 760, tt - T(8, "7DB."), GOLD, INK, 40, -2)
        tag(im, "−50 %", 1085, 1150, tt - T(8, "7DB.") - 0.2, MINT, WHITE, 32, 3)
    elif name == "pension_q":
        for j, (qx, qy, rot) in enumerate(((2400, 1020, -10), (2650, 990, 8), (2600, 900, -4))):
            a = tt - T(9, "retraite,") - j * 0.12
            if a > 0: E.slam_text(im, "?", qx, qy, a, 54, GOLD, rot)
    elif name in ("fullrate", "keeps"):
        a = tt - T(10, "retraite") + 0.1 if name == "fullrate" else 9.0
        k = pop_k(a, 0.3); lx, ly = 3215, 905
        if k > 0.05: R.paper(d, lx, ly, 0.7 * k, "RETRAITE", (90, 110, 170), 5)
        R.stamp(im, "TAUX PLEIN", lx, ly - 10, (tt - T(10, "plein")) if name == "fullrate" else 9.0, (40, 140, 90), 40, -8)
        b = (tt - T(10, "avant")) if name == "fullrate" else 9.0
        tag(im, "AVANT 2027", lx + 20, ly + 130, b, MINT, WHITE, 32, 3)
        if b > 0.1: R.check_mark(d, lx - 112, ly + 128, 26, (b - 0.1) / 0.3)
        if name == "keeps":
            tag(im, "ELLE GARDE", lx, 596, tt - T(10, "garde"), WHITE, INK, 30, -2)
            tag(im, "TOUTE SA PENSION", lx, 668, tt - T(10, "toute"), GOLD, INK, 38, 2)
    elif name in ("rules2027", "check"):
        a = tt - T(10, "départ") + 0.1 if name == "rules2027" else 9.0
        k = pop_k(a, 0.3); cx, cy = 3215, 905
        if k > 0.05:   # page de calendrier « 2027 »
            w, h = 150 * k, 170 * k
            d.rounded_rectangle([cx - w + 8, cy - h + 10, cx + w + 8, cy + h + 10], 16, fill=(60, 50, 44))
            d.rounded_rectangle([cx - w, cy - h, cx + w, cy + h], 16, fill=(252, 250, 244))
            d.rounded_rectangle([cx - w, cy - h, cx + w, cy - h + 70 * k], 16, fill=CORAL); d.rectangle([cx - w, cy - h + 40 * k, cx + w, cy - h + 70 * k], fill=CORAL)
            d.text((cx, cy - h + 36 * k), "À PARTIR DE", font=font(max(8, int(26 * k))), fill=WHITE, anchor="mm")
            d.text((cx, cy + 34 * k), "2027", font=font(max(8, int(96 * k))), fill=INK, anchor="mm")
        tag(im, "LES RÈGLES CHANGENT", cx, 1098, (tt - T(10, "règles")) if name == "rules2027" else 9.0, CORAL, WHITE, 32, 2)
        if name == "check":
            b = tt - T(10, "Vérifie") + 0.05; kb = pop_k(b)
            if kb > 0.05: loupe(im, cx + 58, cy + 34, 70 * kb)
            tag(im, "VÉRIFIE AVANT", cx, 700, b, GOLD, INK, 38, -3)
    elif name == "notcheat":
        tag(im, "CE N'EST PAS TRICHER", 2380, 735, tt - T(11, "tricher:"), WHITE, INK, 32, -2)
        for j, (wd, lab) in enumerate((("vraies", "VRAIES HEURES"), ("déclarées", "DÉCLARÉES"), ("payées.", "PAYÉES"))):
            a = tt - T(11, wd)
            tag(im, lab, 2400, 830 + j * 82, a, MINT if j < 2 else GOLD, WHITE if j < 2 else INK, 30, (2, -2, 2)[j])
            if a > 0.1: R.check_mark(d, 2400 - font(30).getlength(lab) / 2 - 52, 830 + j * 82, 24, (a - 0.1) / 0.3)
    elif name in ("value", "end"):
        if name == "value":   # « TA FAMILLE » s'efface quand « SON TEMPS A UNE VALEUR » arrive
            tag_out(im, "TA FAMILLE", ARM_X, 1000, tt - T(11, "famille"), T(11, "valeur.") - T(11, "famille") - 0.2, MAC, WHITE, 34, -3)
        a = tt - T(11, "valeur.") + 0.05 if name == "value" else 9.0
        E.slam_text(im, "SON TEMPS", 2690, 885, a, 64, WHITE, -3)
        E.slam_text(im, "A UNE VALEUR", 2690, 960, a - 0.12, 64, GOLD, -3)
        if name == "end":
            tag(im, "UNE AIDE EXISTE", 2560, 720, tt - T(11, "aide"), CAFB, WHITE, 40, 2)


def register_sounds():   # sons des plans, calés sur les mots (D-020 : sons réalistes)
    s = V.sfx
    V.hook_sounds(); s("whoosh", 0.36, key="whip"); s("pop", T(0, "gratuitement?")); s("plop", 1.3, key="cube0")
    s("coin", T(0, "payée.")); s("pop", T(0, "payée.") + 0.1, key="p_paid"); s("ui_tick", T(0, "CAF…")); s("cash", T(0, "moitié"))
    s("keys", SPAN["sarah"][0] + 0.2); s("pop", T(1, "Sarah,")); s("ui_tick", T(1, "aide-soignante."))
    for j in range(3): s("ui_tick", T(1, "Trois") - 0.05 + 0.12 * j, key=("sun", j))
    s("pop", T(1, "matins")); s("pop", T(1, "Martine")); s("plop", T(1, "Léo,"), key="cube1"); s("pop", T(1, "deux"))
    s("stamp", T(1, "Gratuitement.")); s("laugh", T(1, "Gratuitement.") + 0.25)
    s("slide_down", T(2, "peux")); s("coin", T(2, "payer…"))
    s("sparkle", T(3, "plaisir."))
    s("switch", SPAN["aid"][0] - 0.15, key="tv"); s("pop", T(4, "aide")); s("coin", T(4, "existe"))
    s("slam", T(4, "CMG")); s("ui_tick", T(4, "complément"))
    s("pop", T(4, "six")); s("ding", T(4, "ans,")); s("pop", T(4, "douze")); s("pop", T(4, "toi")); s("ding", T(4, "travailliez."))
    s("pop", T(5, "l'employeuse")); s("pop", T(5, "mère."))
    s("paper", T(5, "contrat")); s("click", T(5, "domicile,")); s("paper", T(5, "domicile,") + 0.1, key="sign")
    s("type", SPAN["request"][0] + 0.1); s("click", T(5, "CAF.")); s("ding", T(5, "CAF.") + 0.05)
    s("ui_tick", T(5, "Chaque")); s("type", T(5, "heures") - 0.1, key="t2"); s("ding", T(5, "Pajemploi."))
    s("pop", T(6, "plus,")); s("whoosh", T(6, "verse")); s("ding", T(6, "Martine.")); s("pop", T(6, "salaire"))
    s("ui_tick", T(6, "paie")); s("coin", T(6, "reste"))
    s("sting", T(7, "Attention")); s("pop", T(7, "piège:")); s("pop", T(7, "chez")); s("ding", T(7, "Sarah.") + 0.15)
    s("steps", T(7, "Si") + 0.1); s("hit", T(7, "d'aide…")); s("stamp", T(7, "d'aide…") + 0.12)
    s("pop", T(7, "assistante")); s("ding", T(7, "agréée."))
    s("slam", SPAN["howmuch"][0]); s("plop", T(8, "heures"), key="mag1"); s("plop", T(8, "revenus"), key="mag2")
    s("slide_down", T(8, "modestes,") - 0.2); s("slide_up", T(8, "CAF") - 0.15)
    s("ui_tick", T(8, "encore,")); s("cash", T(8, "moitié")); s("pop", T(8, "crédit"))
    s("paper", T(8, "Case")); s("pop", T(8, "7DB."))
    s("pop", T(9, "retraite,"))
    s("paper", T(10, "retraite")); s("stamp", T(10, "plein")); s("ding", T(10, "avant")); s("shimmer", T(10, "garde"))
    s("paper", T(10, "départ")); s("hit", T(10, "règles") - 0.05); s("pop", T(10, "Vérifie"))
    s("ui_tick", T(11, "tricher:")); s("ding", T(11, "vraies")); s("ding", T(11, "déclarées"), key="d2"); s("ding", T(11, "payées."), key="d3")
    s("pop", T(11, "famille")); s("tictac", T(11, "temps")); s("sparkle", T(11, "valeur.")); s("shimmer", T(11, "aide"))
    for j, t in enumerate((2.6, 9.6, 16.8, 31.0, 39.5, 56.0, 66.5, 75.0, 81.5)): s("chirp", t, key=("oiseau", j))   # matin : oiseaux dehors


FADE = {}   # durée d'effacement des étiquettes du plan précédent (0,3 s par défaut)
# Plans dont les objets arrivent en fondu : posés d'un coup, ils couperaient les étiquettes du plan précédent qui s'effacent.
# (Pas pour les plans qui reprennent un objet du plan d'avant : il pâlirait pendant le fondu.)
FADE_IN = {"trap": 0.3, "slider": 0.3, "box7db": 0.3}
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
    hs, hm, hl = people(im, d, tt, name, k)
    fd = FADE.get(name, 0.3)
    if j > 0 and fd > 0 and tt < s0 + fd:   # les étiquettes du plan précédent s'effacent
        sp, nprev, _, ep = V.PLANS[j - 1]
        bb = tuple(int(v) for v in view); saved = im.crop(bb)
        overlays(im, nprev, tt, sp, ep, hs, hm, hl)
        im.paste(Image.blend(saved, im.crop(bb), 1.0 - CR.smoother((tt - s0) / fd)), bb[:2])
    fi = FADE_IN.get(name, 0.0)
    if fi > 0 and tt < s0 + fi:   # les objets du plan arrivent en fondu
        bb = tuple(int(v) for v in view); saved = im.crop(bb)
        overlays(im, name, tt, s0, e, hs, hm, hl)
        im.paste(Image.blend(saved, im.crop(bb), CR.smoother((tt - s0) / fi)), bb[:2])
    else:
        overlays(im, name, tt, s0, e, hs, hm, hl)
    return im


# ---------- caméra ----------
# Cadrages : point visé (coordonnées de l'appartement ; pour les plans dans un portail, coordonnées de la scène 720 × 1280),
# zoom, inclinaison.
def FS(t, x, z, r=0.0, k=0.42):   # visage de Sarah à k × la hauteur de l'écran
    return K(t, x, FACE_S + (0.5 - k) * H / z, z, r)


def FM(t, x, z, r=0.0, k=0.40):   # visage de Martine
    return K(t, x, FACE_M + (0.5 - k) * H / z, z, r)


def GRP(t, x, z, r=0.0, k=0.34):  # Martine et Léo : Martine haut dans l'image, Léo au-dessus des sous-titres
    return K(t, x, FACE_M + (0.5 - k) * H / z, z, r)


def TWO(t, x, z, r=0.0, k=0.42):  # Sarah et Martine
    return K(t, x, (FACE_S + FACE_M) / 2 + (0.5 - k) * H / z, z, r)


CAM = {
    "hook": [K(0.0, 3990, 1000, 1.0, 0), GRP("mère", 2700, 1.08, -1), GRP("gratuitement?", 2710, 1.18, 1), GRP(1.0, 2710, 1.19, 1)],
    "paid": [GRP(0.0, 2710, 1.19, 1), FM("payée.", 2540, 1.36, -1), FM(1.0, 2540, 1.37, -1)],
    "caf_tax": [GRP(0.0, 2680, 1.05), GRP("CAF…", 2670, 1.0, -1), GRP("moitié", 2680, 1.04, 1), GRP(1.0, 2680, 1.05, 1)],
    "sarah": [FS(0.0, 2230, 1.2), FS("aide-soignante.", 2210, 1.32, -1), FS(1.0, 2210, 1.33, -1)],
    "mornings": [K(0.0, 1950, 680, 1.3), K("semaine,", 1935, 690, 1.42, 1), K(1.0, 1935, 690, 1.43, 1)],
    "martine": [GRP(0.0, 2690, 1.1), GRP("Martine", 2660, 1.15, -1), GRP("Léo,", 2700, 1.15, 1), GRP(1.0, 2700, 1.16, 1)],
    "free": [GRP(0.0, 2720, 1.2, 1), GRP(1.0, 2720, 1.24, -1)],
    "pay_wish": [TWO(0.0, 2350, 1.1), TWO("payer…", 2330, 1.18, -1), FS("peux", 2200, 1.3, 1), FS(1.0, 2200, 1.31, 1)],
    "pleasure": [FM(0.0, 2560, 1.25), FM("plaisir.", 2570, 1.38, -1), FM(1.0, 2570, 1.39, -1)],
    "aid": [K(0.0, 360, 640, 1.0, 0), K("existe", 360, 560, 1.1, -1), K(1.0, 360, 560, 1.11, -1)],
    "cmg": [K(0.0, 360, 360, 1.2, 0), K("complément", 360, 400, 1.25, 1), K(1.0, 360, 400, 1.26, 1)],
    "age": [K(0.0, 360, 560, 1.15, 0), K("douze", 360, 600, 1.18, -1), K(1.0, 360, 600, 1.19, -1)],
    "work": [K(0.0, 360, 700, 1.12, 0), K("travailliez.", 360, 640, 1.0, 1), K(1.0, 360, 640, 1.0, 1)],
    "employer": [TWO(0.0, 2360, 1.0), TWO("l'employeuse", 2340, 1.08, -1), TWO("mère.", 2360, 1.08, 1), TWO(1.0, 2360, 1.09, 1)],
    "contract": [K(0.0, 1790, 990, 1.2), K("domicile,", 1780, 1000, 1.3, -1), K(1.0, 1780, 1000, 1.31, -1)],
    "request": [K(0.0, 1600, 1040, 1.35), K("CAF.", 1600, 1030, 1.45, 1), K(1.0, 1600, 1030, 1.46, 1)],
    "declare": [K(0.0, 1950, 880, 1.1), K("déclare", 1950, 990, 1.35, -1), K(1.0, 1950, 990, 1.36, -1)],
    "pajeplus": [K(0.0, 2130, 1040, 1.05), K("verse", 2160, 1030, 0.98, -1), K("Martine.", 2150, 1050, 1.0, 1), K(1.0, 2150, 1050, 1.01, 1)],
    "rest": [TWO(0.0, 2260, 1.02), TWO("reste", 2250, 1.08, -1), TWO(1.0, 2250, 1.09, -1)],
    "trap": [K(0.0, 2500, 1130, 0.86), K("chez", 2470, 1110, 0.95, 1), K(1.0, 2470, 1110, 0.96, 1)],
    "her_house": [K(0.0, 360, 640, 1.0, 0), K("grand-mère,", 360, 600, 1.12, -1), K("d'aide…", 360, 560, 1.2, 1), K(1.0, 360, 560, 1.21, 1)],
    "agreed": [K(0.0, 360, 520, 1.15, 0), K("assistante", 360, 400, 1.2, -1), K(1.0, 360, 420, 1.21, -1)],
    "howmuch": [K(0.0, 930, 940, 1.15), K("heures", 930, 980, 1.3, -1), K(1.0, 930, 980, 1.31, -1)],
    "slider": [K(0.0, 930, 960, 1.25), K("CAF", 930, 940, 1.32, 1), K(1.0, 930, 940, 1.33, 1)],
    "tax": [K(0.0, 930, 940, 1.2), K("moitié", 950, 940, 1.3, -1), K(1.0, 950, 940, 1.31, -1)],
    "box7db": [K(0.0, 940, 980, 1.3), K("7DB.", 950, 1000, 1.5, 1), K(1.0, 950, 1000, 1.51, 1)],
    "pension_q": [FM(0.0, 2560, 1.25), FM("retraite,", 2540, 1.36, -1), FM(1.0, 2540, 1.37, -1)],
    "fullrate": [K(0.0, 3150, 960, 1.1), K("plein", 3210, 950, 1.25, 1), K("avant", 3210, 960, 1.25, -1), K(1.0, 3210, 960, 1.26, -1)],
    "keeps": [K(0.0, 3210, 900, 1.2), K("pension.", 3215, 880, 1.27, 1), K(1.0, 3215, 880, 1.28, 1)],
    "rules2027": [K(0.0, 3215, 920, 1.22), K("changent.", 3215, 930, 1.27, -1), K(1.0, 3215, 930, 1.28, -1)],
    "check": [K(0.0, 3215, 930, 1.26), K(1.0, 3220, 920, 1.34, 1)],
    "notcheat": [K(0.0, 2400, 1100, 0.95), K("vraies", 2390, 1080, 1.0, -1), K("payées.", 2400, 1080, 1.02, 1), K(1.0, 2400, 1080, 1.03, 1)],
    "value": [GRP(0.0, 2700, 1.1), GRP("famille", 2680, 1.15, -1), GRP("valeur.", 2690, 1.0, 1), GRP(1.0, 2690, 1.0, 1)],
    "end": [GRP(0.0, 2690, 1.0, 1), K("aide", 2560, 1120, 0.8, 0), K(1.0, 2560, 1120, 0.74, 0)],
}
SPACES = dict({n: "tele" for n in ("aid", "cmg", "age", "work")}, **{n: "fenetre" for n in WIN_PLANS})
MOVES = {"her_house": dict(shift=0.3),   # « chez Sarah ✓ » reste lisible avant de partir vers la fenêtre
         "pension_q": dict(shift=0.25),  # la case 7DB reste lisible avant la traversée
         "notcheat": dict(shift=0.2)}    # « vérifie avant » reste lisible

PORTALS = [WC.Portal("tele", *P_TV, tv_feed), WC.Portal("fenetre", *P_WIN, win_feed)]

V.hook_style = "whip"   # couverture → la caméra file de la porte d'entrée au tapis d'éveil (D-019 : la vidéo 31 avait « iris »)
V.bed = [(a, b, "street" if nm in WIN_PLANS else "home") for a, nm, k, b in V.PLANS]; V.bed_gain = 0.45   # D-020
_c0 = SPAN["notcheat"][0]
_c1 = V.STARTS[11] + V.CLIPS[11]["words"][-1][2]   # la musique redescend après le dernier mot
V.score = [(0.0, _c0, 0.45), (_c0, _c1, 0.85), (_c1, V.TOTAL, 0.25)]; V.score_kind = "bright"; V.score_gain = 0.2
V.clip_fx = {k: "aecho=0.8:0.5:22|40:0.10|0.06" for k in (2, 3, 9)}   # acoustique de la pièce pour Sarah et Martine
register_sounds()
RIG = None
RIG = WC.World(V, (WW, WH), draw_world, PORTALS, CAM, spaces=SPACES, cover=COVER if os.path.exists(COVER) else None,
               moves=MOVES, burst=0.5, roll_scale=0.3)
V = RIG.install()


def monde(out, cadres=False, tt=50.0, sc=0.42):   # l'appartement vu d'un coup (avec le cadrage de repos de chaque plan si demandé)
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
        if RIG.cover is None: print("ATTENTION : pas de couverture (lancer d'abord : python3 covers.py 32)")
        V.render(sys.argv[1])
