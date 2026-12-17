"""EXPLIQUÉ n° 30, version « maison » (3e essai caméra, 17/12/2026) : mêmes voix (0 crédit), même texte, mêmes sous-titres.

Consigne de l'utilisateur : « Dans un endroit où tout se passe quasiment, les caméras tournent, des rotations, des zooms arrière,
avant, monte, descend, transit, et ainsi de suite. » Lieu choisi par l'utilisateur : la maison.

Un seul grand salon (4060 × 2160 points, plus de cinq écrans de large) où tout est installé, de gauche à droite : le tableau
(la colline, puis la pente enneigée), la télé (les calculs et les courbes), le coin de Maxime (tableau de liège, bureau,
ordinateur, étagère et son bocal), le centre (horloge, canapé, tapis : Maxime et Samir ensemble), le coin de Samir (calendrier,
étagère et son bocal), la fenêtre (le stade). La caméra s'y promène sans couper (world_camera) : elle avance, recule, monte,
descend, traverse la pièce et pivote sur les grands trajets ; pour les calculs, la colline, la neige et la course, elle plonge
dans la télé, le tableau ou la fenêtre, puis en ressort. Les personnages vivent dans la pièce : Samir rejoint son coin pendant
qu'on parle de Maxime, Maxime marche jusqu'à son bureau pendant ses « dix ans », et tous deux reviennent au centre pendant la course.
Les étiquettes de chaque plan sont posées dans le décor, près de ce qu'elles désignent, et s'effacent au plan suivant.
Tout est dessiné par code (D-001). La 1re image reste la couverture (videos/X30_couverture.png).

Usage : python3 render_R30_maison.py SORTIE.mp4
        python3 render_R30_maison.py --planche t1,t2,… SORTIE.png   (images choisies, pour vérifier)
        python3 render_R30_maison.py --monde SORTIE.png [--cadres]   (le salon vu d'un coup ; --cadres : cadrage de chaque plan)
        python3 render_R30_maison.py --check                          (cadrages, et quelques images par plan)
"""
import os, sys, math, random
from PIL import Image, ImageDraw, ImageFilter
import render_R30 as R
import rec_base as RB
import camera_rig as CR
import world_camera as WC
from world_camera import K

HERE = os.path.dirname(os.path.abspath(__file__))
E, P, V = R.E, R.P, R.V
W, H = R.W, R.H
tag, font, ease, back = R.tag, R.font, R.ease, R.back
MXC, SMC, CORAL, GOLD, WHITE, INK, CAFB = R.MXC, R.SMC, R.CORAL, R.GOLD, R.WHITE, R.INK, R.CAFB
T = V.T
SPAN = {p[1]: (p[0], p[3]) for p in V.PLANS}

# ---------- le salon (coordonnées du monde) ----------
WW, WH = 4060, 2160
CEIL, BASE = 84, 1362              # bas de la corniche, pied du mur
FEET = 1490                        # « pieds » des personnages : tête vers y = 1035, chaussures vers y = 1631
TOG_M, TOG_S = 2040, 2360          # Maxime et Samir ensemble, au centre, devant le canapé
DESK_M, SPOT_S = 1200, 2820        # Maxime à son bureau ; Samir dans son coin
CLK = (2420, 500, 100)             # horloge
PIN = (1090, 400, 1530, 760)       # tableau de liège (projets de Maxime)
DESK = (1330, 1240, 1860)          # bureau : x0, plateau, x1
LAPTOP_X = 1480
SHELF_M, JAR_M = (1630, 880, 1850), (1740, 750)
BTN = (1740, 1030)                 # bouton « TOUT ARRÊTER », posé sur le bureau pendant la crise
CAL_BOARD, CAL = (2636, 520, 3162, 862), (2652, 542)
SHELF_S, JAR_S, PAD = (3200, 1080, 3420), (3310, 950), (3310, 740)
P_PAINT, P_TV, P_WIN = (130, 600, 250), (650, 460, 340), (3600, 470, 320)   # portails (x0, y0, largeur ; format 9:16)
SOFA = (1930, 1150, 2490)
LAMPS = (1880, 3000)
ICONS = [(kind, x, y) for (kind, _, _), (x, y) in zip(R.PROJ, [(1152, 500), (1257, 500), (1362, 500), (1467, 500), (1205, 650), (1310, 650), (1415, 650)])]
TV_ORDER = ["compound", "calc", "curve_samir", "curve_max", "punch", "pros", "spiva", "caveat", "crash"]


# ---------- décor fixe (dessiné une fois) ----------
def _glow(im, box, col, alpha, blur, shape="rect"):
    x0, y0, x1, y1 = box; m = int(blur * 3)
    lay = Image.new("RGBA", (int(x1 - x0) + 2 * m, int(y1 - y0) + 2 * m), col + (0,))
    q = ImageDraw.Draw(lay); (q.rectangle if shape == "rect" else q.ellipse)([m, m, m + x1 - x0, m + y1 - y0], fill=col + (alpha,))
    lay = lay.filter(ImageFilter.GaussianBlur(blur)); im.paste(lay, (int(x0) - m, int(y0) - m), lay)


def _plant(d, x, base, s=1.0):
    d.rounded_rectangle([x - 40 * s, base - 100 * s, x + 40 * s, base], int(10 * s), fill=(200, 120, 90))
    d.rectangle([x - 46 * s, base - 108 * s, x + 46 * s, base - 92 * s], fill=(184, 106, 80))
    for dx, dy, rx, ry in ((-30, -150, 24, 52), (0, -196, 24, 56), (30, -144, 24, 50), (-12, -116, 20, 44), (18, -236, 18, 42), (-34, -214, 18, 40)):
        d.ellipse([x + (dx - rx) * s, base - 100 * s + (dy - ry) * s, x + (dx + rx) * s, base - 100 * s + (dy + ry) * s],
                  fill=(96, 150, 100) if dx <= 0 else (84, 136, 90))


def _shelf(d, x0, y, x1):
    for bx in (x0 + 24, x1 - 40): d.polygon([(bx, y + 18), (bx + 16, y + 18), (bx + 16, y + 74), (bx, y + 54)], fill=(126, 96, 72))
    d.rounded_rectangle([x0, y, x1, y + 18], 4, fill=(164, 126, 94)); d.line([(x0 + 4, y + 17), (x1 - 4, y + 17)], fill=(136, 102, 76), width=3)


def _sofa(d, x0, top, x1):
    col, dark, light = (126, 140, 164), (106, 118, 142), (146, 160, 184)
    for lx in (x0 + 40, x1 - 60): d.rectangle([lx, top + 236, lx + 20, top + 268], fill=(92, 72, 58))
    d.rounded_rectangle([x0 + 50, top, x1 - 50, top + 180], 46, fill=col)
    cw = (x1 - x0 - 120) / 3
    for j in range(3): d.rounded_rectangle([x0 + 64 + j * cw, top + 16, x0 + 56 + (j + 1) * cw, top + 150], 34, fill=light)
    d.rounded_rectangle([x0 + 150, top + 70, x0 + 250, top + 150], 22, fill=(214, 140, 112))   # coussins
    d.rounded_rectangle([x1 - 250, top + 70, x1 - 150, top + 150], 22, fill=(226, 196, 132))
    d.rounded_rectangle([x0 + 34, top + 132, x1 - 34, top + 236], 28, fill=dark)
    for ax in (x0, x1 - 86): d.rounded_rectangle([ax, top + 64, ax + 86, top + 244], 34, fill=col)


def _portal_box(p):
    x0, y0, w = p; return x0, y0, x0 + w, y0 + H * w / W


def _background():
    im = Image.new("RGB", (WW, WH), (236, 228, 214)); d = ImageDraw.Draw(im)
    top, bot = (222, 212, 196), (238, 230, 216)
    for y in range(CEIL, BASE, 6):
        k = min(1.0, (y - CEIL) / 700); d.rectangle([0, y, WW, y + 6], fill=tuple(int(top[i] + (bot[i] - top[i]) * k) for i in range(3)))
    d.rectangle([0, 0, WW, CEIL], fill=(244, 240, 232))
    d.rectangle([0, CEIL - 14, WW, CEIL + 6], fill=(250, 248, 242)); d.line([(0, CEIL + 7), (WW, CEIL + 7)], fill=(206, 196, 182), width=3)
    # sol : parquet en perspective (les lames s'écartent vers l'avant), ombre douce au pied du mur
    d.rectangle([0, BASE, WW, WH], fill=(186, 152, 120))
    for x in range(-1700, WW + 1700, 116): d.line([(x, BASE), (x + (x - 2200) * 0.6, WH)], fill=(171, 139, 109), width=3)
    for j in range(10): d.line([(0, BASE + 2 + j * 4), (WW, BASE + 2 + j * 4)], fill=tuple(int(c * (0.86 + 0.014 * j)) for c in (186, 152, 120)), width=4)
    d.ellipse([1760, 1600, 2640, 1840], fill=(170, 106, 90)); d.ellipse([1790, 1612, 2610, 1828], fill=(214, 178, 140))   # tapis
    d.ellipse([1812, 1622, 2588, 1818], fill=(184, 118, 98))
    d.rectangle([0, BASE - 18, WW, BASE + 2], fill=(248, 244, 238)); d.line([(0, BASE - 18), (WW, BASE - 18)], fill=(220, 210, 196), width=2)
    # ombres portées des meubles et des cadres (une couche floutée)
    sh = Image.new("L", (WW, WH), 0); q = ImageDraw.Draw(sh)
    boxes = [(_portal_box(P_PAINT), 30), (_portal_box(P_TV), 18), (_portal_box(P_WIN), 22), (PIN, 14), (CAL_BOARD, 0)]
    for (x0, y0, x1, y1), m in boxes: q.rectangle([x0 - m + 10, y0 - m + 14, x1 + m + 10, y1 + m + 14], fill=255)
    for x0, y, x1 in (SHELF_M, SHELF_S): q.rectangle([x0 + 8, y + 12, x1 + 8, y + 34], fill=255)
    q.rectangle([560 + 10, 1150 + 14, 1080 + 10, 1398], fill=255); q.rectangle([SOFA[0] + 20, SOFA[1] + 20, SOFA[2] + 6, BASE], fill=200)
    q.rectangle([DESK[0] + 10, DESK[1] + 14, DESK[2] + 10, DESK[1] + 40], fill=200)
    im.paste(Image.new("RGB", (WW, WH), (120, 96, 74)), (0, 0), sh.filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * 0.22)))
    d = ImageDraw.Draw(im)
    # lumière : fenêtre, lampes suspendues, lampe du tableau
    x0, y0, x1, y1 = _portal_box(P_WIN); _glow(im, (x0 - 90, y0 - 60, x1 + 90, y1 + 240), (255, 252, 240), 120, 70)
    for x in LAMPS: _glow(im, (x - 170, 390, x + 170, 660), (255, 234, 186), 70, 50, "ellipse")
    x0, y0, x1, y1 = _portal_box(P_PAINT); _glow(im, (x0 - 10, y0 - 50, x1 + 10, y0 + 170), (255, 236, 196), 80, 40, "ellipse")
    d = ImageDraw.Draw(im)
    # le tableau (cadre en bois, passe-partout clair, petite lampe)
    d.rectangle([x0 - 30, y0 - 30, x1 + 30, y1 + 30], fill=(160, 124, 90)); d.rectangle([x0 - 22, y0 - 22, x1 + 22, y1 + 22], fill=(134, 100, 70))
    d.rectangle([x0 - 14, y0 - 14, x1 + 14, y1 + 14], fill=(250, 246, 238)); d.rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], fill=(206, 196, 182))
    cx = (x0 + x1) / 2; d.rounded_rectangle([cx - 70, y0 - 76, cx + 70, y0 - 62], 6, fill=(196, 166, 104)); d.rectangle([cx - 6, y0 - 62, cx + 6, y0 - 40], fill=(150, 124, 80))
    _plant(d, 515, BASE + 50, 1.3)
    # la télé, sur son meuble
    x0, y0, x1, y1 = _portal_box(P_TV); cx = (x0 + x1) / 2
    d.rounded_rectangle([560, 1150, 1080, 1176], 6, fill=(150, 112, 82)); d.rectangle([574, 1176, 1066, 1398], fill=(180, 142, 108))
    for xx in (738, 902): d.line([(xx, 1184), (xx, 1390)], fill=(152, 116, 86), width=3)
    for xx in (718, 758, 882, 922): d.ellipse([xx - 5, 1280, xx + 5, 1290], fill=(120, 92, 70))
    for lx in (590, 1034): d.rectangle([lx, 1398, lx + 16, 1416], fill=(110, 84, 62))
    d.rectangle([cx - 20, y1 + 16, cx + 20, 1146], fill=(58, 60, 70)); d.rounded_rectangle([cx - 86, 1138, cx + 86, 1150], 5, fill=(58, 60, 70))
    d.rounded_rectangle([x0 - 18, y0 - 18, x1 + 18, y1 + 18], 14, fill=(26, 28, 36)); d.rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], fill=(12, 12, 16))
    d.ellipse([cx - 4, y1 + 7, cx + 4, y1 + 15], fill=(200, 60, 50))
    d.rounded_rectangle([580, 1084, 616, 1150], 14, fill=(110, 150, 170))   # vase
    for dx, dy in ((-10, -60), (4, -74), (14, -54)): d.line([(598, 1086), (598 + dx, 1086 + dy)], fill=(120, 100, 80), width=3)
    for j, c in enumerate(((150, 80, 70), (90, 120, 150), (200, 170, 110))): d.rectangle([1022 + j * 3, 1150 - 18 * (j + 1), 1074 - j * 4, 1148 - 18 * j], fill=c)
    # coin de Maxime : tableau de liège, bureau, étagère
    x0, y0, x1, y1 = PIN
    d.rounded_rectangle([x0 - 14, y0 - 14, x1 + 14, y1 + 14], 8, fill=(150, 112, 80)); d.rectangle([x0, y0, x1, y1], fill=(204, 164, 116))
    r = random.Random(5)
    for _ in range(500):
        px, py = r.uniform(x0 + 4, x1 - 4), r.uniform(y0 + 4, y1 - 4); d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(188, 148, 102))
    x0, top, x1 = DESK
    for lx in (x0 + 26, x1 - 46): d.rectangle([lx, top + 26, lx + 20, 1640], fill=(130, 100, 80))
    d.rectangle([x0 + 46, 1520, x1 - 46, 1532], fill=(130, 100, 80))
    d.rounded_rectangle([x1 - 250, top + 26, x1 - 46, top + 190], 6, fill=(164, 128, 98)); d.line([(x1 - 250, top + 108), (x1 - 46, top + 108)], fill=(140, 108, 80), width=3)
    for yy in (top + 67, top + 149): d.rounded_rectangle([x1 - 168, yy - 5, x1 - 128, yy + 5], 4, fill=(120, 92, 70))
    d.rounded_rectangle([x0, top, x1, top + 28], 8, fill=(176, 140, 108)); d.rectangle([x0 + 4, top + 22, x1 - 4, top + 28], fill=(150, 116, 88))
    _shelf(d, *SHELF_M)
    # centre : canapé, lampes
    _sofa(d, *SOFA)
    for x in LAMPS:
        d.line([(x, CEIL + 6), (x, 330)], fill=(96, 88, 82), width=3)
        d.polygon([(x - 26, 330), (x + 26, 330), (x + 72, 396), (x - 72, 396)], fill=(232, 196, 120)); d.chord([x - 36, 380, x + 36, 412], 0, 180, fill=(255, 244, 214))
    # coin de Samir : calendrier, étagère
    x0, y0, x1, y1 = CAL_BOARD
    d.line([((x0 + x1) / 2, y0 - 44), (x0 + 60, y0)], fill=(150, 140, 130), width=3); d.line([((x0 + x1) / 2, y0 - 44), (x1 - 60, y0)], fill=(150, 140, 130), width=3)
    d.ellipse([(x0 + x1) / 2 - 7, y0 - 52, (x0 + x1) / 2 + 7, y0 - 38], fill=(120, 110, 100))
    d.rounded_rectangle([x0, y0, x1, y1], 12, fill=(252, 250, 246), outline=(196, 190, 182), width=4)
    d.rectangle([x0 + 40, y0 - 6, x1 - 40, y0 + 6], fill=(160, 166, 180))
    _shelf(d, *SHELF_S)
    # la fenêtre (le stade), rideaux
    x0, y0, x1, y1 = _portal_box(P_WIN)
    d.rectangle([x0 - 22, y0 - 22, x1 + 22, y1 + 22], fill=(250, 250, 246)); d.rectangle([x0 - 4, y0 - 4, x1 + 4, y1 + 4], fill=(214, 214, 208))
    d.rounded_rectangle([x0 - 46, y1 + 18, x1 + 46, y1 + 40], 4, fill=(246, 242, 236)); d.line([(x0 - 46, y1 + 40), (x1 + 46, y1 + 40)], fill=(206, 198, 186), width=3)
    for cx0 in (x0 - 122, x1 + 30):
        d.rounded_rectangle([cx0, 404, cx0 + 92, 1342], 26, fill=(216, 188, 162))
        for k in range(1, 4): d.line([(cx0 + k * 23, 420), (cx0 + k * 23 + (6 if k % 2 else -6), 1330)], fill=(196, 166, 140), width=4)
    d.rounded_rectangle([x0 - 146, 390, x1 + 146, 402], 5, fill=(120, 100, 80))
    for ex in (x0 - 152, x1 + 138): d.ellipse([ex, 386, ex + 14, 406], fill=(120, 100, 80))
    return im


# ---------- contenus des portails (télé, tableau, fenêtre) ----------
def scene_at(name, tt):   # le plan « name » dessiné comme dans la version REC, à l'instant tt
    s0, e = SPAN[name]
    E.NOW, E.LT, E.POP = tt, tt - s0, False
    return R.scene_raw(V, name, Image.new("RGB", (W, H), (0, 0, 0)), tt - s0, e - s0, tt, s0)


_CACHE = {}
def cached(key, fn):
    if key not in _CACHE: _CACHE[key] = fn()
    return _CACHE[key]


def tv_off():   # télé éteinte : écran sombre et reflet
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for y in range(0, H, 8): k = y / H; d.rectangle([0, y, W, y + 8], fill=(int(22 + 10 * k), int(24 + 12 * k), int(32 + 16 * k)))
    d.polygon([(0, 380), (W, -60), (W, 180), (0, 620)], fill=(40, 44, 58))
    return im


def tv_standby(tt):   # avant le premier calcul : éteinte ; ensuite, la dernière image montrée reste à l'écran
    last = None
    for n in TV_ORDER:
        if SPAN[n][1] <= tt: last = n
    return cached(("tv", last), (lambda: scene_at(last, SPAN[last][1] - 0.02)) if last else tv_off)


def paint_hill():   # le tableau au repos : la colline, sans personne
    im = Image.new("RGB", (W, H)); d = R.outdoor(im)
    d.polygon([(0, R.FLOOR + 40), (330, R.FLOOR + 40), (430, 780), (470, 720), (500, 400), (720, 360), (720, H), (0, H)], fill=(150, 176, 120))
    d.line([(470, 720), (500, 400)], fill=CORAL, width=10)
    d.line([(660, 368), (660, 250)], fill=(90, 80, 70), width=6); d.polygon([(660, 250), (716, 272), (660, 294)], fill=GOLD)
    d.rounded_rectangle([46, 560, 166, R.FLOOR + 40], 10, fill=(160, 110, 80), outline=(110, 74, 50), width=5); R.star(d, 106, 700, 26)
    return im


def paint_standby(tt):   # après la boule de neige, le tableau garde la pente enneigée (le temps a passé)
    if tt < SPAN["snowball"][1]: return cached("colline", paint_hill)
    im = Image.new("RGB", (W, H)); d = R.snow_slope(im, tt)
    x, r = 590, 152; y = 330 + x / W * 430 - r * 1.17
    d.ellipse([x - r, y - r, x + r, y + r], fill=(250, 252, 255), outline=(200, 212, 230), width=5)
    return im


def win_standby(tt):   # le stade vide ; après la course, la ligne d'arrivée reste
    def draw(end):
        im = Image.new("RGB", (W, H)); d = R.track(im, 0.0)
        if end:
            R.banner(d, 480, 690, "ARRIVÉE", (40, 120, 100))
            for j in range(12):
                for i in range(2): d.rectangle([578 + i * 14, 540 + j * 30, 592 + i * 14, 555 + j * 30], fill=INK if (i + j) % 2 else WHITE)
        return im
    end = tt >= SPAN["race_end"][1]
    return cached(("stade", end), lambda: draw(end))


def make_feed(names, standby):
    """Contenu d'un portail : la scène du plan en cours (0,6 s avant et après, pour l'arrivée et le départ de la caméra),
    sinon l'image de repos ; fondu de 0,3 s entre les deux."""
    spans = [(SPAN[n][0], SPAN[n][1], n) for n in names]
    def feed(tt):
        live = None
        for a, b, n in spans:
            if a - 0.6 <= tt < b + 0.6 and (live is None or a <= tt < b): live = (a, b, n)
        if live is None: im = standby(tt)
        else:
            a, b, n = live; im = scene_at(n, tt)
            k = min(1.0, (tt - (a - 0.6)) / 0.3, (b + 0.6 - tt) / 0.3)
            if k < 1.0: im = Image.blend(standby(tt), im, max(0.0, k))
        E.NOW = tt
        return im
    return feed


# ---------- accessoires animés ----------
def _ov(t, a, b): return max(0.0, min(t, b) - a)


def clock_hours(t):   # l'horloge avance doucement, s'emballe pendant « dix ans » et sur « le temps »
    return (10.0 + 0.05 * t + 0.6 * _ov(t, *SPAN["later"]) + 8.0 * _ov(t, *SPAN["ten_years"])
            + 6.0 * _ov(t, T(6, "temps."), SPAN["time"][1] + 0.4))


def cal_state(t):   # calendrier de Samir : se remplit mois après mois ; pendant la crise, page neuve, mois difficiles marqués
    m0, k0 = SPAN["monthly"][0], SPAN["keep"][0]
    if t < m0: return 0, ()
    if t < k0: return min(12, int(max(0.0, t - m0 - 0.05) / 0.2) + 1), ()
    return min(12, 4 + int(max(0.0, t - k0) / 0.18)), (4, 5, 6, 7)


def fill_S(t): return 0.12 + (0.08 if t >= T(3, "dollars") + 0.6 else 0.0) + 0.6 * min(1.0, max(0.0, (t - 21.3) / 62.7)) ** 1.3
def fill_M(t): return 0.1 + (0.1 if t >= T(5, "double") + 0.85 else 0.0) + 0.35 * min(1.0, max(0.0, (t - 35.77) / 48.0))


def jar_pop(im, pos, fill, k):   # bocal (R.jar) posé sur une étagère, à l'échelle k (le bas reste sur l'étagère)
    x, y = pos
    lay = Image.new("RGBA", (260, 330), (0, 0, 0, 0)); R.jar(ImageDraw.Draw(lay), 130, 180, fill)
    if k < 0.999: lay = lay.resize((max(1, round(260 * k)), max(1, round(330 * k))), Image.BILINEAR)
    im.paste(lay, (round(x - 130 * k), round(y + 130 - 310 * k)), lay)


def red_button_w(im, x, y, a, k):   # gros bouton « TOUT ARRÊTER » (comme R.red_button, halo local), à l'échelle k
    lay = Image.new("RGBA", (300, 360), (0, 0, 0, 0)); cx, cy = 150, 130
    if a > 0:
        pulse = 0.5 + 0.5 * math.sin(a * 9)
        g = Image.new("RGBA", lay.size, (255, 80, 60, 0)); ImageDraw.Draw(g).ellipse([cx - 120, cy - 110, cx + 120, cy + 40], fill=(255, 80, 60, int(60 + 80 * pulse)))
        lay = Image.alpha_composite(lay, g.filter(ImageFilter.GaussianBlur(30)))
    q = ImageDraw.Draw(lay)
    q.rounded_rectangle([cx - 90, cy, cx + 90, cy + 210], 14, fill=(70, 76, 92))
    q.text((cx, cy + 70), "TOUT", font=font(26), fill=WHITE, anchor="mm"); q.text((cx, cy + 108), "ARRÊTER", font=font(26), fill=WHITE, anchor="mm")
    q.ellipse([cx - 74, cy - 34, cx + 74, cy + 26], fill=(140, 30, 30)); q.ellipse([cx - 70, cy - 70, cx + 70, cy + 14], fill=(220, 50, 44))
    q.ellipse([cx - 40, cy - 58, cx + 4, cy - 36], fill=(250, 130, 120))
    if k < 0.999: lay = lay.resize((max(1, round(300 * k)), max(1, round(360 * k))), Image.BILINEAR)
    im.paste(lay, (round(x - 150 * k), round(y + 210 - 340 * k)), lay)


def props(im, d, tt, view):
    vis = lambda box, m=80: WC.World.visible(box, view, m)
    x, y, r = CLK
    if vis((x - r - 10, y - r - 10, x + r + 10, y + r + 10)): P.clock(d, x, y, r, clock_hours(tt))
    if vis(PIN):   # les sept projets de Maxime, épinglés, puis barrés
        a0, a1 = tt - T(5, "Sept"), tt - T(5, "aucun")
        for j, (kind, x, y) in enumerate(ICONS):
            b = a0 - j * 0.08; k = (min(1.0, back(b / 0.25)) if b < 0.25 else 1.0) if b > 0 else 0.0
            if k > 0.05:
                d.ellipse([x - 46 * k, y - 46 * k, x + 46 * k, y + 46 * k], fill=WHITE, outline=(190, 196, 206), width=3)
                R.icon(d, kind, x, y, 0.72 * k); d.ellipse([x - 6, y - 50 * k - 6, x + 6, y - 50 * k + 6], fill=CORAL)
            E.cross(d, x, y, 30, (a1 - j * 0.05) / 0.18)
    if vis(CAL_BOARD):
        n, bad = cal_state(tt); R.cal_grid(d, CAL[0], CAL[1], n, cw=116, ch=94, cols=4, gap=10, bad=bad)
    if vis((SHELF_S[0], 640, SHELF_S[2], SHELF_S[1] + 20)):
        R.jar(d, *JAR_S, fill_S(tt)); R.padlock(d, *PAD, tt - T(3, "touche"))
    if vis((LAPTOP_X - 170, DESK[1] - 240, LAPTOP_X + 170, DESK[1])): R.laptop(d, LAPTOP_X, DESK[1], tt)
    a = tt - T(5, "lance")
    if a > 0 and vis((SHELF_M[0], 560, SHELF_M[2], SHELF_M[1])): jar_pop(im, JAR_M, fill_M(tt), min(1.0, back(a / 0.3)) if a < 0.3 else 1.0)
    q0, k0 = SPAN["quit"][0], SPAN["keep"][0]
    if q0 <= tt < k0 + 0.35 and vis((BTN[0] - 130, BTN[1] - 120, BTN[0] + 130, BTN[1] + 220)):
        k = min(1.0, back((tt - q0) / 0.25)) if tt < q0 + 0.25 else 1.0
        if tt > k0 + 0.1: k *= 1 - ease((tt - k0 - 0.1) / 0.25)
        if k > 0.03: red_button_w(im, *BTN, tt - T(10, "arrêter."), k)


# ---------- personnages ----------
LEGS_M = [(26.1, 27.5, DESK_M), (79.8, 82.4, TOG_M)]   # Maxime marche vers son bureau, puis revient au centre
LEGS_S = [(8.85, 9.75, SPOT_S), (79.8, 81.4, TOG_S)]   # Samir rejoint son coin, puis revient au centre
EXPR_M = {"hook": ("happy", "smile", 0.2), "flip": ("wide", "o", 0.2), "intro": ("happy", "smile", 0.3), "same_age": ("dot", "smile", 0.3),
          "gifted": ("happy", "smile", 0.4), "later": ("happy", "smile", 0.3), "projects": ("dot", "flat", 0.3), "max35": ("happy", "smile", 0.4),
          "stock": ("happy", "smile", 0.4), "quit": ("wide", "o", 0.4), "share": ("happy", "smile", -0.5), "askyou": ("happy", "smile", 0.3),
          "comment": ("dot", "smile", 0.4), "loop": ("happy", "smile", 0.2)}
EXPR_S = {"hook": ("dot", "smile", -0.2), "flip": ("happy", "smile", -0.2), "intro": ("dot", "smile", -0.3), "same_age": ("dot", "smile", -0.3),
          "samir_intro": ("dot", "smile", 0.0), "samir_25": ("dot", "smile", 0.4), "hands_off": ("happy", "smile", -0.3), "monthly": ("happy", "smile", 0.0),
          "keep": ("happy", "smile", 0.4), "askyou": ("happy", "smile", -0.3), "comment": ("happy", "smile", 0.6), "loop": ("dot", "smile", -0.2)}
LOOK_LEFT = set(TV_ORDER) | {"stretch", "snowball"}   # pendant les calculs et le tableau, Maxime regarde vers la gauche


def pos(t, x0, legs):
    x = x0
    for a, b, x1 in legs:
        if t >= b: x = x1; continue
        if t > a: return x + (x1 - x) * CR.smoother((t - a) / (b - a)), (1 if x1 > x else -1)
        break
    return x, 0


_SH = []
def shadow(im, x):
    if not _SH:
        lay = Image.new("RGBA", (300, 80), (40, 24, 16, 0)); ImageDraw.Draw(lay).ellipse([40, 24, 260, 56], fill=(40, 24, 16, 80))
        _SH.append(lay.filter(ImageFilter.GaussianBlur(8)))
    im.paste(_SH[0], (int(x - 150), 1631 - 40), _SH[0])


def people(im, d, tt, name, k):
    xm, dm = pos(tt, TOG_M, LEGS_M); xs, ds = pos(tt, TOG_S, LEGS_S)
    em = EXPR_M.get(name, ("dot", "smile", -0.5 if name in LOOK_LEFT else 0.3)); es = EXPR_S.get(name, ("dot", "smile", -0.2))
    if dm: em = ("dot", "smile", 0.6 * dm)
    if ds: es = ("dot", "smile", 0.6 * ds)
    mm = R.talk(V, tt, k, em[1]) if R.SPK[k] == "maxime" else em[1]
    ms = R.talk(V, tt, k, es[1]) if R.SPK[k] == "samir" else es[1]
    shadow(im, xm); shadow(im, xs)
    hm = R.maxime(d, xm, FEET, 440, em[0], mm, em[2], bob=7 * abs(math.sin(tt * 10)) if dm else 0.0, sweat=(name == "quit"))
    hs = R.samir(d, xs, FEET, 440, es[0], ms, es[2], bob=7 * abs(math.sin(tt * 10)) if ds else 0.0)
    return hm, hs


def tag_out(im, txt, cx, cy, a, a_out, *args):
    """Étiquette qui apparaît à a = 0 puis s'efface en 0,25 s à partir de a = a_out (quand la caméra la quitte)."""
    if a < 0: return
    f = 1.0 if a < a_out else 1.0 - (a - a_out) / 0.25
    if f <= 0: return
    if f >= 1: tag(im, txt, cx, cy, a, *args); return
    box = (int(max(0, cx - 450)), int(max(0, cy - 160)), int(min(im.width, cx + 450)), int(min(im.height, cy + 160)))
    before = im.crop(box); tag(im, txt, cx, cy, a, *args)
    im.paste(Image.blend(before, im.crop(box), f), box[:2])


# ---------- étiquettes et objets de chaque plan (posés dans le décor) ----------
def overlays(im, name, tt, s0, e, hm, hs):
    d = ImageDraw.Draw(im); lt = tt - s0
    if name in ("hook", "flip", "loop"):
        R.star(d, hm[0] + hm[2] * 1.25, hm[1] - hm[2] * 1.1, 26)
        if name == "flip":
            R.card(im, TOG_M, 750, "À 55 ANS", "208 371 $", MXC, 1.0); R.card(im, TOG_S, 750, "À 55 ANS", "243 994 $", SMC, 1.0)
            tag(im, "LE MOINS", TOG_M, 600, tt - T(0, "moins."), CORAL, WHITE, 36, -3)
            tag(im, "-35 623 $", TOG_M, 895, tt - T(0, "moins.") - 0.15, WHITE, CORAL, 30, 2)
        else:
            ah = lt + 0.25 if name == "hook" else lt - 0.02
            R.card(im, TOG_M, 750, "VERSÉ", "96 000 $", MXC, ah); R.card(im, TOG_S, 750, "VERSÉ", "72 000 $", SMC, ah if name == "hook" else lt - 0.12)
            if name == "hook":
                tag(im, "LE PLUS DOUÉ", TOG_M, 600, tt - T(0, "doué"), GOLD, INK, 30, -3)
                tag(im, "+24 000 $", TOG_M, 895, tt - T(0, "plus", 2), WHITE, INK, 30, 2)
            else:   # « et abonne-toi » : bouton entre les compteurs et les têtes
                b = lt - 0.05
                if b > 0:
                    kb = back(b / 0.2) if b < 0.2 else 1.0; pressed = b > 0.35; cx, cy = (TOG_M + TOG_S) / 2, 915
                    if kb > 0.1:
                        d.rounded_rectangle([cx - 160 * kb, cy - 50 * kb, cx + 160 * kb, cy + 50 * kb], int(26 * kb), fill=(120, 120, 130) if pressed else R.RECRED)
                        d.text((cx, cy), "ABONNÉ" if pressed else "S'ABONNER", font=font(int(36 * min(1, kb))), fill=WHITE, anchor="mm")
    elif name == "intro":
        tag(im, "MAXIME", hm[0], 880, tt - T(1, "Maxime"), MXC, WHITE, 44, -3)
        tag(im, "SAMIR", hs[0], 880, tt - T(1, "Samir."), SMC, WHITE, 44, 3)
    elif name == "same_age":
        tag(im, "MÊME ÂGE", (TOG_M + TOG_S) / 2, 870, tt - T(1, "âge."), WHITE, INK, 44, -2)
    elif name == "gifted":
        R.star(d, hm[0] + hm[2] * 1.3, hm[1] - hm[2] * 1.2, 30)
        tag(im, "LE DOUÉ", hm[0], 880, tt - T(1, "doué"), GOLD, INK, 36, -3)
        a = tt - T(1, "apprend")
        R.bars(d, 2160, 780, (("MATHS", 0.95), ("GUITARE", 0.9), ("CODE", 0.92)), a / 0.7 if a > 0 else 0, MXC)
        tag(im, "PLUS VITE", 2330, 1090, tt - T(1, "vite."), MXC, WHITE, 30, 2)
    elif name == "later":
        tag(im, "PLUS TARD", CLK[0], 690, tt - T(2, "commencerai"), CORAL, WHITE, 32, -2)
        tag(im, "QUAND JE SAURAI", CLK[0], 780, tt - T(2, "saurai"), WHITE, INK, 28, 2)
    elif name == "samir_intro":
        tag(im, "PAS LE PLUS DOUÉ", hs[0], 900, tt - T(3, "doué."), WHITE, INK, 34, -2)
    elif name == "samir_25":
        tag_out(im, "25 ANS", hs[0], 900, tt - T(3, "vingt-cinq"), T(3, "dollars") - T(3, "vingt-cinq") + 0.2, GOLD, INK, 36, -3)
        a = tt - T(3, "dollars")
        if 0 < a < 0.65:
            u = ease(min(1.0, a / 0.6)); P.banknote(d, SPOT_S + 80 + (JAR_S[0] - SPOT_S - 80) * u, 1210 - 450 * u, 0.55, "200 $", (170, 214, 170))
        tag(im, "200 $ / MOIS", JAR_S[0], 650, tt - T(3, "mois"), SMC, WHITE, 32, 2)
    elif name == "hands_off":
        tag(im, "IL N'Y TOUCHE PLUS", 3300, 590, tt - T(3, "touche"), WHITE, INK, 32, -2)
    elif name == "monthly":
        tag(im, "TOUS LES MOIS", (CAL_BOARD[0] + CAL_BOARD[2]) / 2, 470, tt - T(4, "Tous"), SMC, WHITE, 32, -2)
    elif name == "ten_years":
        tag(im, "10 ANS", CLK[0], 340, tt - T(5, "dix"), GOLD, INK, 36, -3)
        tag(im, "IL ESSAIE TOUT", hm[0], 880, tt - T(5, "essaie"), WHITE, INK, 30, 2)
    elif name == "projects":
        tag(im, "COMMENCÉS : 7", (PIN[0] + PIN[2]) / 2, 250, tt - T(5, "commencés,"), WHITE, INK, 34, -2)
        tag(im, "TERMINÉS : 0", (PIN[0] + PIN[2]) / 2, 330, tt - T(5, "terminé"), CORAL, WHITE, 34, 2)
    elif name == "max35":
        a = tt - T(5, "double")
        for j in range(2):
            b = a - j * 0.25
            if 0 < b < 0.65: u = ease(min(1.0, b / 0.6)); P.banknote(d, 1300 + 440 * u, 1200 - 600 * u, 0.55, "200 $", (170, 214, 170))
        tag(im, "35 ANS", hm[0], 800, tt - T(5, "trente-cinq"), GOLD, INK, 36, -3)
        tag(im, "IL SE LANCE", hm[0], 885, tt - T(5, "lance"), WHITE, INK, 28, 2)
        tag(im, "LE DOUBLE", JAR_M[0], 450, tt - T(5, "double"), CORAL, WHITE, 32, 2)
        tag(im, "400 $ / MOIS", JAR_M[0], 530, tt - T(5, "quatre"), WHITE, INK, 32, -2)
    elif name == "time":
        a = tt - T(6, "talent")
        if a > 0: R.star(d, CLK[0] - 150, 690, 30 * min(1.0, back(a / 0.25) if a < 0.25 else 1.0))
        tag(im, "LE TALENT", CLK[0] + 20, 690, a, GOLD, INK, 34, -2)
        tag(im, "NE RATTRAPE PAS", CLK[0], 775, tt - T(6, "rattrape"), WHITE, INK, 30, 2)
        E.slam_text(im, "LE TEMPS", CLK[0], 880, tt - T(6, "temps."), 76, GOLD, -3)
    elif name == "stock":
        tag(im, "CHOISIR SES ACTIONS", 1430, 880, tt - T(8, "actions"), GOLD, INK, 32, -2)
        tag(im, "PLUS VITE ?", 1540, 962, tt - T(8, "vite."), CORAL, WHITE, 30, 2)
    elif name == "quit":
        tag(im, "ENVIE DE TOUT ARRÊTER", 1450, 860, tt - T(10, "envie"), CORAL, WHITE, 32, -2)
    elif name == "keep":
        tag(im, "LA RÉGULARITÉ", (CAL_BOARD[0] + CAL_BOARD[2]) / 2, 470, tt - T(10, "régularité,"), GOLD, INK, 32, -2)
        tag(im, "CONTINUER", 3060, 930, tt - T(10, "continuer"), SMC, WHITE, 34, 2)
    elif name == "share":   # le téléphone du spectateur, à côté du « doué »
        k = min(1.0, back(lt / 0.25)) if lt < 0.25 else 1.0
        if k > 0.05:
            x0, y0, x1, y1 = P.phone(d, 1730, 900, 0.7 * k, (40, 60, 90))
            d.rounded_rectangle([x0 + 14 * k, y0 + 40 * k, x1 - 14 * k, y0 + 110 * k], int(16 * k), fill=GOLD)
            d.text(((x0 + x1) / 2, y0 + 75 * k), "pour toi", font=font(max(8, int(24 * k))), fill=INK, anchor="mm")
            pressed = lt > 0.35
            d.rounded_rectangle([x0 + 30 * k, y1 - 110 * k, x1 - 30 * k, y1 - 40 * k], int(30 * k), fill=(120, 120, 130) if pressed else CAFB)
            d.text(((x0 + x1) / 2, y1 - 75 * k), "ENVOYÉ" if pressed else "ENVOYER", font=font(max(8, int(26 * k))), fill=WHITE, anchor="mm")
        R.star(d, hm[0] + hm[2] * 1.3, hm[1] - hm[2] * 1.2, 26)
        E.slam_text(im, "ENVOIE ÇA", 2010, 620, lt - 0.02, 72, GOLD, -4)
        tag(im, "À L'AMI LE PLUS DOUÉ", 2060, 745, tt - T(12, "doué"), WHITE, INK, 28, 2)
    elif name == "askyou":
        E.slam_text(im, "ET TOI ?", (TOG_M + TOG_S) / 2, 700, lt - 0.02, 84, GOLD, -3)
        tag(im, "TU AS COMMENCÉ À QUEL ÂGE ?", (TOG_M + TOG_S) / 2, 835, tt - T(12, "commencé"), WHITE, INK, 28, 2)
    elif name == "comment":
        k = back((lt - 0.05) / 0.3) if lt < 0.35 else 1.0
        if k > 0.1:
            cx, cy, kk = 2640, 860, min(1.0, k)
            d.rounded_rectangle([cx - 200 * k, cy - 110 * k, cx + 200 * k, cy + 90 * k], int(40 * k), fill=WHITE, outline=(150, 156, 164), width=3)
            d.polygon([(cx - 80 * k, cy + 88 * k), (cx - 130 * k, cy + 150 * k), (cx - 20 * k, cy + 88 * k)], fill=WHITE)
            d.text((cx, cy - 42 * k), "J'AI COMMENCÉ", font=font(max(8, int(32 * kk))), fill=INK, anchor="mm")
            d.text((cx, cy + 22 * k), "À ___ ANS", font=font(max(8, int(42 * kk))), fill=CAFB, anchor="mm")
        tag(im, "DIS-LE EN COMMENTAIRE", 2600, 660, lt - 0.05, GOLD, INK, 32, -2)


def register_sounds():   # les sons des plans dessinés dans le salon (ceux de render_R30.scene_raw, aux mêmes instants)
    s = V.sfx
    V.hook_sounds(); s("pop", T(0, "doué")); s("cash", T(0, "plus", 2))
    f0 = SPAN["flip"][0]; s("glitch", f0); s("counter", f0 + 0.04); s("sting", T(0, "moins."))
    s("ui_tick", T(1, "Maxime")); s("ui_tick", T(1, "Samir."), key="s"); s("pop", T(1, "âge."))
    s("shimmer", T(1, "doué")); s("ui_tick", T(1, "apprend")); s("swoosh", T(2, "commencerai"))
    s("pop", T(3, "doué.")); s("cash", T(3, "dollars") + 0.55); s("pop", T(3, "vingt-cinq")); s("ui_tick", T(3, "mois")); s("keys", T(3, "touche"))
    m0 = SPAN["monthly"][0]
    for j in range(0, 12, 3): s("ui_tick", m0 + 0.05 + j * 0.2, key=("m", j))
    s("tictac", SPAN["ten_years"][0] + 0.1); s("pop", T(5, "dix"))
    s("pop", T(5, "Sept")); s("stamp", T(5, "aucun")); s("buzzer", T(5, "terminé"))
    s("cash", T(5, "double") + 0.6); s("pop", T(5, "trente-cinq")); s("ui_tick", T(5, "quatre"))
    s("shimmer", T(6, "talent")); s("slam", T(6, "temps.")); s("tictac", T(6, "temps.") + 0.25)
    s("type", T(8, "actions")); s("heartbeat", SPAN["quit"][0] + 0.05)
    s("ding", T(10, "régularité,")); s("ui_tick", T(10, "continuer"))
    sh = SPAN["share"][0]; s("click", sh + 0.35); s("slam", sh)
    s("slam", SPAN["askyou"][0]); s("ui_tick", T(12, "commencé")); s("plop", SPAN["comment"][0] + 0.05)
    lp = SPAN["loop"][0]; s("click", lp + 0.4); s("sparkle", lp + 0.42)


FADE = {"flip": 0.0}   # durée d'effacement des étiquettes du plan précédent (0,3 s par défaut ; au « flip », échange sec sous le glitch)
_BG = []


def draw_world(tt, view):
    if not _BG: _BG.append(_background())
    E.NOW, E.POP = tt, False
    im = _BG[0].copy(); d = ImageDraw.Draw(im)
    for p in PORTALS:
        if WC.World.visible(p.rect(), view, 10):
            pim = RIG.portal_image(p.name, tt)
            im.paste(pim.resize((round(p.w), round(p.h)), Image.BILINEAR, reducing_gap=2.0), (round(p.x0), round(p.y0)))
    props(im, d, tt, view)
    j = V.plan_at(tt); s0, name, k, e = V.PLANS[j]
    hm, hs = people(im, d, tt, name, k)
    fd = FADE.get(name, 0.3)
    if j > 0 and fd > 0 and tt < s0 + fd:   # les étiquettes du plan précédent s'effacent
        sp, nprev, _, ep = V.PLANS[j - 1]
        bb = tuple(int(v) for v in view); saved = im.crop(bb)
        overlays(im, nprev, tt, sp, ep, hm, hs)
        im.paste(Image.blend(saved, im.crop(bb), 1.0 - CR.smoother((tt - s0) / fd)), bb[:2])
    overlays(im, name, tt, s0, e, hm, hs)
    return im


def post(im, tt):   # « flip » : le glitch du retournement, sur l'image
    f0 = SPAN["flip"][0]
    if f0 <= tt < f0 + 0.3: im = E.glitch(im, 12 * (1 - (tt - f0) / 0.3) + 2, int(tt * 30))
    return im


# ---------- caméra ----------
def _cl(x): return max(0.0, min(1.0, x))


def cam_snowball(t, s0, dur):   # dans le tableau : la caméra suit la boule, puis s'écarte quand elle grossit
    u = _cl((t - s0) / max(0.5, dur - 0.2)); x = 70 + 520 * E.ease(u); r = 22 + 130 * u ** 1.6
    y = 330 + x / W * 430 - r * 1.17
    return x, y + 30, 1.34 - 0.3 * u, -2 + 4 * u


def cam_race_start(t, s0, dur):   # par la fenêtre : on court à côté de Maxime
    u = _cl((t - s0) / max(0.5, dur)); mx = 170 + 400 * E.ease(u)
    return mx + 30, 610, 1.24, -2


def cam_race_end(t, s0, dur):   # on suit Samir jusqu'à l'arrivée, puis on recule
    ta = T(11, "arriver."); u = _cl((t - s0) / max(0.4, ta + 0.15 - s0)); sx = 240 + 380 * E.ease(u)
    a = CR.smoother((t - ta) / 0.7)
    return sx * (1 - a) + 470 * a, 600 * (1 - a) + 520 * a, 1.24 * (1 - a) + 1.06 * a, -2 * (1 - a) + 3 * a


# Cadrages : point visé (coordonnées du salon ; pour les plans dans un portail, coordonnées de la scène 720 × 1280), zoom, inclinaison.
CAM = {
    "hook": [K(0.0, 2200, 1070, 1.0, 0), K("doué", 1950, 1010, 1.38, -2), K("plus#2", 1950, 990, 1.45, -2), K("ami.", 2200, 1010, 1.12, 1), K(1.0, 2200, 1020, 1.1, 0)],
    "flip": [K(0.0, 2200, 1020, 1.1, 2), K("lui", 1950, 990, 1.4, -1), K("moins.", 1950, 960, 1.45, -3), K(1.0, 1950, 960, 1.46, -3)],
    "intro": [K(0.0, 2200, 1020, 1.0, 0), K("Maxime", 2170, 1000, 0.8, -1), K("Samir.", 2250, 1000, 0.76, 1), K(1.0, 2240, 1000, 0.76, 0)],
    "same_age": [K(0.0, 2230, 1000, 0.8, 0), K(1.0, 2200, 980, 0.92, 0)],
    "gifted": [K(0.0, 2140, 1000, 1.1, -1), K("doué", 2100, 990, 1.25, -2), K("apprend", 2230, 960, 1.15, 1), K("vite.", 2250, 990, 1.12, 0), K(1.0, 2220, 990, 1.1, 0)],
    "later": [K(0.0, 2120, 1000, 1.2, 0), K("temps.", 2140, 980, 1.15, -1), K("commencerai", 2400, 640, 1.3, 2), K("saurai", 2260, 820, 1.0, -1), K(1.0, 2250, 840, 0.98, 0)],
    "samir_intro": [K(0.0, 2820, 1000, 1.15, 0), K("doué.", 2830, 990, 1.3, -1), K(1.0, 2840, 990, 1.28, 0)],
    "samir_25": [K(0.0, 2870, 990, 1.2, 1), K("vingt-cinq", 2850, 980, 1.25, 0), K("dollars", 3000, 950, 1.1, 0),
                 K("mois", 3180, 870, 1.18, -2), K("indiciel.", 3260, 880, 1.3, 0), K(1.0, 3270, 880, 1.3, 0)],
    "hands_off": [K(0.0, 3290, 860, 1.35, 0), K("touche", 3300, 800, 1.5, -2), K(1.0, 3290, 810, 1.48, -2)],
    "monthly": [K(0.0, 2930, 820, 1.1, 0), K("mois.", 2900, 800, 1.12, 1), K("Tous", 2900, 820, 1.05, -1), K(1.0, 2890, 850, 1.02, 0)],
    "ten_years": [K(0.0, 2200, 900, 1.05, 0), K("dix", 2400, 650, 1.3, 2), K("ans,", 2330, 720, 1.2, 1), K("tout.", 1500, 880, 1.0, -1), K(1.0, 1300, 900, 1.12, 0)],
    "projects": [K(0.0, 1310, 600, 1.15, 0), K("Sept", 1310, 540, 1.25, -1), K("aucun", 1310, 550, 1.22, 1), K("terminé", 1310, 560, 1.2, 0), K(1.0, 1310, 560, 1.2, 0)],
    "stretch": [K(0.0, 420, 560, 1.15, 0), K("dur,", 470, 520, 1.25, 3), K("autre", 250, 600, 1.2, -3), K(1.0, 300, 620, 1.12, -2)],
    "max35": [K(0.0, 1300, 960, 1.15, 0), K("trente-cinq", 1260, 930, 1.22, -1), K("lance", 1420, 860, 1.05, 1), K("double", 1500, 820, 1.0, 1),
              K("quatre", 1680, 720, 1.25, 2), K(1.0, 1620, 780, 1.1, 0)],
    "time": [K(0.0, 2420, 720, 1.15, 0), K("talent", 2400, 700, 1.25, -1), K("rattrape", 2420, 720, 1.3, 1), K("temps.", 2420, 740, 1.4, 2), K(1.0, 2420, 730, 1.45, 3)],
    "compound": [K(0.0, 360, 330, 1.4, -3), K("rapporte,", 360, 420, 1.25, -1), K("rapporter", 360, 540, 1.08, 1), K("aussi.", 360, 560, 1.02, 0), K(1.0, 360, 560, 1.04, 0)],
    "snowball": cam_snowball,
    "calc": [K(0.0, 360, 430, 1.04, 0), K("supposé", 360, 440, 1.09, -2), K(1.0, 360, 450, 1.1, -1)],
    "curve_samir": [K(0.0, 250, 650, 1.25, -2), K("soixante-douze", 250, 660, 1.27, -1), K("cinquante-cinq", 440, 470, 1.32, 1), K("quarante-quatre", 360, 600, 1.08, 0), K(1.0, 360, 600, 1.1, 0)],
    "curve_max": [K(0.0, 360, 640, 1.05, 1), K("quatre-vingt-seize", 360, 660, 1.1, 2), K("deux#2", 360, 560, 1.11, -1), K("huit", 360, 600, 1.06, 0), K(1.0, 360, 600, 1.08, 0)],
    "punch": [K(0.0, 360, 560, 1.0, 0), K("moins.", 360, 500, 1.09, -3), K(1.0, 360, 500, 1.11, -3)],
    "stock": [K(0.0, 1340, 1000, 1.15, 0), K("actions", 1420, 990, 1.3, -1), K("vite.", 1470, 1000, 1.4, -2), K(1.0, 1470, 1000, 1.42, -2)],
    "pros": [K(0.0, 360, 600, 1.02, 0), K("rarement.", 360, 560, 1.15, 2), K(1.0, 360, 560, 1.18, 2)],
    "spiva": [K(0.0, 220, 500, 1.3, -2), K("ans,", 500, 470, 1.3, 2), K("neuf", 300, 600, 1.2, -1), K("dix", 450, 600, 1.2, 1), K("l'indice.", 360, 520, 1.05, 0), K(1.0, 360, 520, 1.08, 0)],
    "caveat": [K(0.0, 360, 330, 1.35, -2), K("promesse.", 360, 420, 1.2, 0), K(1.0, 330, 560, 1.12, 1)],
    "crash": [K(0.0, 300, 560, 1.25, 1), K("perd", 400, 560, 1.3, -1), K("tiers.", 450, 600, 1.25, -5), K(1.0, 450, 620, 1.3, -6)],
    "quit": [K(0.0, 1380, 980, 1.12, 0), K("envie", 1420, 960, 1.18, 2), K("arrêter.", 1470, 990, 1.02, 3), K(1.0, 1480, 990, 1.05, 4)],
    "keep": [K(0.0, 2880, 830, 1.05, 0), K("régularité,", 2900, 800, 1.1, -1), K("continuer", 2950, 840, 1.15, 1), K(1.0, 2960, 850, 1.18, 0)],
    "race_start": cam_race_start, "race_end": cam_race_end,
    "share": [K(0.0, 1920, 960, 1.1, 0), K("doué", 1930, 930, 1.18, -1), K(1.0, 1940, 930, 1.2, -1)],
    "askyou": [K(0.0, 2200, 980, 1.0, 0), K("commencé", 2200, 950, 1.1, -1), K(1.0, 2200, 950, 1.12, -1)],
    "comment": [K(0.0, 2540, 880, 1.12, 1), K(1.0, 2560, 870, 1.18, 1)],
    "loop": [K(0.0, 2200, 1000, 1.05, 0), K(0.45, 2200, 980, 1.1, -1), K(1.0, 2220, 1000, 0.74, 0)],
}
SPACES = dict({n: "tele" for n in TV_ORDER}, stretch="tableau", snowball="tableau", race_start="fenetre", race_end="fenetre")
MOVES = {"snowball": dict(hop=0.9), "calc": dict(hop=0.9),   # télé ↔ tableau : on recule franchement en chemin (on voit le salon)
         "stretch": dict(D=0.66, shift=0.16),                  # on quitte le liège juste après « aucun terminé »
         "compound": dict(D=0.9, shift=0.35),                  # « … le temps » : la phrase clé reste lisible avant d'entrer dans la télé
         "caveat": dict(D=0.85, hop=0.6)}                      # la télé change d'image (barres → « ATTENTION ») pendant qu'on recule : pas de coupe

PORTALS = [WC.Portal("tableau", *P_PAINT, make_feed(("stretch", "snowball"), paint_standby)),
           WC.Portal("tele", *P_TV, make_feed(TV_ORDER, tv_standby)),
           WC.Portal("fenetre", *P_WIN, make_feed(("race_start", "race_end"), win_standby))]

V.hook_style = "camera"   # couverture → la caméra plonge dans le salon : impact, bip REC, coup à l'arrivée
V.HOOK_SOUNDS = dict(RB.Video.HOOK_SOUNDS, camera=[("bassdrop", 0.0), ("recbeep", 0.02), ("slam", 0.28)])
_OUT = {"stretch", "snowball", "race_start", "race_end"}
V.bed = [(a, b, "none" if nm in _OUT else "home") for a, nm, k, b in V.PLANS]   # D-020 : on est au salon (sauf dans le tableau et au stade)
register_sounds()
RIG = WC.World(V, (WW, WH), draw_world, PORTALS, CAM, spaces=SPACES, cover=os.path.join(HERE, "..", "videos", "X30_couverture.png"),
               moves=MOVES, post=post, burst=0.5, roll_scale=0.3)
V = RIG.install()


def monde(out, cadres=False, tt=50.0, sc=0.42):   # le salon vu d'un coup (avec le cadrage de repos de chaque plan si demandé)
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
        V.render(sys.argv[1])
