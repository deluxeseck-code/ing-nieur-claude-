"""EXPLIQUÉ n° 30, format SÉRIE : « Le doué a mis plus d'argent. Le régulier en a plus. » (16/12/2026).
Histoire inventée (Maxime, le doué ; Samir, le régulier). 13 répliques (audio_X34) :
Maxime = Victor, Samir = Eliott, MR SECK = Kev. Voix générées le 16/12/2026 (flow ElevenLabs 6SfdMO7ZsTUVFRcbTmAV, 861 crédits).
Si une voix change : supprimer audio_X34/_tight/ (cache).
Calcul affiché (simulation, pas une promesse) : versements mensuels, 7 % par an (taux mensuel 7 % / 12), avant impôts et frais.
Samir : 200 $ par mois de 25 à 55 ans = 243 994 $ ; Maxime : 400 $ par mois de 35 à 55 ans = 208 371 $ (vérifié par assert ci-dessous).
Sources (légende seulement) : SPIVA U.S. Year-End 2025 (S&P Dow Jones Indices) ; baisse du S&P 500 en 2008.
La courbe « bourse » des plans 27-28 est une illustration (aucune date, aucun chiffre).
Style : D-016 à D-021 (lumineux, hook « glitch » sans voile rouge, ambiance salon).
Usage : python3 render_R30.py SORTIE.mp4
"""
import sys, json, math, random
from PIL import Image, ImageDraw
from render_R14 import *
import render_R09 as R9
import light_kit as LK

R9.SUITS["maxime"] = (150, 62, 70); R9.SKINS["maxime"] = (232, 194, 160)
R9.SUITS["samir"] = (46, 104, 98); R9.SKINS["samir"] = (186, 134, 98)

SPK = ["vo", "vo", "maxime", "vo", "samir", "vo", "vo", "vo", "maxime", "vo", "vo", "vo", "vo"]
NAME = {"maxime": "MAXIME", "samir": "SAMIR", "vo": "MR SECK"}
NCOL = {"maxime": (236, 164, 146), "samir": (150, 206, 190), "vo": (214, 190, 130)}
MXC, SMC = CORAL, MINT   # couleur de Maxime, couleur de Samir

KEYW = {"doué", "d'argent", "cinquante-cinq", "moins", "maxime", "samir", "âge", "vite", "temps", "investir", "vingt-cinq", "indiciel",
        "touche", "sept", "commencés", "terminé", "dur", "trente-cinq", "double", "talent", "rapporter", "tôt", "grossit", "calcul",
        "supposé", "soixante-douze", "quarante-quatre", "quatre-vingt-seize", "huit", "actions", "rarement", "quinze", "neuf", "l'indice",
        "promesse", "tiers", "arrêter", "régularité", "continuer", "avant", "arriver", "commentaire", "abonne-toi"}
HOLD = {k: 0.12 for k in range(13)}; HOLD.update({0: 0.3, 2: 0.2, 4: 0.25, 7: 0.35, 10: 0.2, 11: 0.35})

PLAN_DEF = [(0, None, 1, "hook"), (0, "cinquante", 1, "flip"),
            (1, None, 1, "intro"), (1, "Même", 1, "same_age"), (1, "Maxime,", 1, "gifted"),
            (2, None, 1, "later"),
            (3, None, 1, "samir_intro"), (3, "vingt-cinq", 1, "samir_25"), (3, "n'y", 1, "hands_off"),
            (4, None, 1, "monthly"),
            (5, None, 1, "ten_years"), (5, "Sept", 1, "projects"), (5, "dès", 1, "stretch"), (5, "trente-cinq", 1, "max35"),
            (6, None, 1, "time"), (6, "Quand", 1, "compound"), (6, "Plus", 1, "snowball"),
            (7, None, 1, "calc"), (7, "Samir", 1, "curve_samir"), (7, "Maxime", 1, "curve_max"), (7, "mis", 1, "punch"),
            (8, None, 1, "stock"),
            (9, None, 1, "pros"), (9, "Sur", 1, "spiva"),
            (10, None, 1, "caveat"), (10, "Certaines", 1, "crash"), (10, "C'est", 1, "quit"), (10, "régularité,", 1, "keep"),
            (11, None, 1, "race_start"), (11, "régularité", 1, "race_end"),
            (12, None, 1, "share"), (12, "toi,", 1, "askyou"), (12, "Dis-le", 1, "comment"), (12, "abonne", 1, "loop")]

# ---------- calcul affiché (aucun chiffre inventé) ----------
I7 = 0.07 / 12
def fv(c, m): return c * ((1 + I7) ** m - 1) / I7   # valeur après m versements mensuels de c
assert round(fv(200, 360)) == 243994 and round(fv(400, 240)) == 208371
CX0, CX1, CY0, CY1 = 130, 640, 590, 270   # graphique : âge 25 → 55, 0 → 250 000 $
def cxy(age, v): return (CX0 + (age - 25) / 30 * (CX1 - CX0), CY0 - v / 250000 * (CY0 - CY1))
PTS_S = [cxy(25 + m / 12, fv(200, m)) for m in range(0, 361, 4)]
PTS_M = [cxy(35 + m / 12, fv(400, m)) for m in range(0, 241, 4)]

def _mkt():   # trajet de bourse illustratif : hausse irrégulière, chute de plus d'un tiers, reprise
    r = random.Random(11); v = 100.0; out = [v]
    for j in range(1, 45):
        if j in (25, 26): v *= 0.79
        elif j == 27: v *= 0.97
        else: v *= 1.0 + 0.016 + r.uniform(-0.035, 0.035)
        out.append(v)
    return out
MKT = _mkt(); _LO, _HI = min(MKT), max(MKT)
assert MKT[27] / max(MKT[:25]) < 2 / 3   # la chute dessinée dépasse bien un tiers
def mxy(j, v): return (100 + j / (len(MKT) - 1) * 520, 750 - (v - _LO) / (_HI - _LO) * 330)

# ---------- personnages ----------
def talk(V, tt, k, rest):
    lt = tt - V.STARTS[k]
    for _, a, b in V.CLIPS[k]["words"]:
        if a - 0.02 <= lt <= b + 0.02: return ("o", "big", "flat", "o")[int(tt * 11) % 4]
    return rest
def maxime(d, x, feet, h=440, eyes="dot", mouth="smile", look=0.0, **kw):
    return person(d, x, feet, h, "maxime", eyes, mouth, look, "tuft", (150, 96, 46), **kw)
def samir(d, x, feet, h=440, eyes="dot", mouth="smile", look=0.0, **kw):
    return person(d, x, feet, h, "samir", eyes, mouth, look, "short", (28, 22, 20), **kw)
def Mx(V, tt, k, d, x=360, h=440, eyes="dot", mouth="smile", look=0.0, **kw):
    return maxime(d, x, FLOOR + 170, h, eyes, talk(V, tt, k, mouth) if SPK[k] == "maxime" else mouth, look, **kw)
def Sm(V, tt, k, d, x=360, h=440, eyes="dot", mouth="smile", look=0.0, **kw):
    return samir(d, x, FLOOR + 170, h, eyes, talk(V, tt, k, mouth) if SPK[k] == "samir" else mouth, look, **kw)

# ---------- décors clairs ----------
def _dimit(im, dim):
    if dim: im.paste(Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), dim * 0.3))
    return ImageDraw.Draw(im)
def home(im, tt, dim=0.0, pic=True):   # salon de jour : fenêtre, cadre, plante
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, FLOOR + 40], fill=(236, 228, 214)); d.rectangle([0, FLOOR + 40, W, H], fill=(186, 152, 120))
    for x in range(-40, W + 120, 110): d.line([(x, FLOOR + 40), (x - 60, H)], fill=(172, 140, 110), width=3)
    d.rectangle([0, FLOOR + 30, W, FLOOR + 44], fill=(246, 242, 236))
    d.rectangle([70, 150, 330, 470], fill=(184, 214, 238))
    d.ellipse([110, 200, 200, 250], fill=(246, 248, 252)); d.ellipse([160, 186, 262, 246], fill=(246, 248, 252))
    d.rectangle([62, 142, 338, 478], outline=(250, 250, 246), width=12)
    d.line([(200, 150), (200, 470)], fill=(250, 250, 246), width=8); d.line([(70, 310), (330, 310)], fill=(250, 250, 246), width=8)
    if pic:
        d.rectangle([450, 190, 620, 330], fill=(250, 246, 238), outline=(160, 124, 90), width=8)
        d.polygon([(470, 312), (530, 242), (570, 282), (600, 252), (600, 312)], fill=(140, 170, 150)); d.ellipse([562, 214, 586, 238], fill=(240, 200, 120))
    d.rounded_rectangle([600, FLOOR - 60, 680, FLOOR + 40], 10, fill=(200, 120, 90))
    for dx, dy in ((-30, -150), (0, -190), (30, -140), (-12, -118)): d.ellipse([640 + dx - 22, FLOOR - 60 + dy - 50, 640 + dx + 22, FLOOR - 60 + dy + 50], fill=(96, 150, 100))
    g = E.glow_layer(lambda q: q.rectangle([70, 150, 330, 470], fill=(255, 255, 255, 70)), 40); im.paste(g, (0, 0), g)
    return _dimit(im, dim)
def outdoor(im):   # ciel de jour
    d = ImageDraw.Draw(im)
    for y in range(0, H, 8): d.rectangle([0, y, W, y + 8], fill=(int(176 + 46 * y / H), int(206 + 32 * y / H), int(236 + 10 * y / H)))
    d.ellipse([560, 80, 660, 180], fill=(255, 238, 180))
    return d
def snow_slope(im, tt):   # pente enneigée (boule de neige)
    d = ImageDraw.Draw(im)
    for y in range(0, H, 8): d.rectangle([0, y, W, y + 8], fill=(int(186 + 40 * y / H), int(208 + 30 * y / H), int(234 + 14 * y / H)))
    d.polygon([(0, 330), (W, 760), (W, H), (0, H)], fill=(246, 248, 252)); d.line([(0, 330), (W, 760)], fill=(214, 224, 238), width=6)
    for x, y0 in ((560, 360), (640, 400)):
        d.rectangle([x - 6, y0 + 70, x + 6, y0 + 100], fill=(120, 90, 70))
        d.polygon([(x - 46, y0 + 80), (x, y0 - 40), (x + 46, y0 + 80)], fill=(70, 120, 96))
    P.snow(d, tt, 40)
    return d
def track(im, tt):   # stade : ciel, tribune, piste
    d = ImageDraw.Draw(im)
    for y in range(0, 440, 8): d.rectangle([0, y, W, y + 8], fill=(int(172 + 50 * y / 440), int(206 + 28 * y / 440), int(238 + 8 * y / 440)))
    d.rectangle([0, 430, W, 540], fill=(120, 130, 150))
    r = random.Random(5)
    for j in range(90):
        x, y = r.randint(0, W), r.randint(444, 528); c = r.choice([(236, 200, 120), (200, 110, 100), (120, 170, 210), (240, 240, 240), (110, 170, 140)])
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=c)
    d.rectangle([0, 540, W, H], fill=(204, 112, 90))
    for y in (640, 760, 900): d.line([(0, y), (W, y)], fill=(250, 244, 236), width=6)
    return d
def banner(d, x0, x1, txt, col):
    for x in (x0, x1): d.rectangle([x - 6, 270, x + 6, 900], fill=(90, 96, 110))
    d.rectangle([x0, 280, x1, 350], fill=col); d.text(((x0 + x1) / 2, 315), txt, font=font(34), fill=WHITE, anchor="mm")

# ---------- accessoires ----------
def star(d, x, y, r, col=(240, 200, 90)):
    if r < 2: return
    d.polygon([(x + (r if j % 2 == 0 else r * 0.45) * math.cos(-math.pi / 2 + j * math.pi / 5),
                y + (r if j % 2 == 0 else r * 0.45) * math.sin(-math.pi / 2 + j * math.pi / 5)) for j in range(10)], fill=col, outline=(150, 110, 40), width=3)
def dcoin(d, x, y, r):
    if r < 2: return
    d.ellipse([x - r, y - r * 0.85, x + r, y + r * 1.15], fill=(180, 130, 40))
    d.ellipse([x - r, y - r, x + r, y + r], fill=(240, 200, 90))
    d.ellipse([x - r * 0.72, y - r * 0.72, x + r * 0.72, y + r * 0.72], outline=(190, 140, 40), width=max(2, int(r * 0.1)))
    d.text((x, y + 1), "$", font=font(max(8, int(r * 1.1))), fill=(150, 100, 20), anchor="mm")
def card(im, x, y, head, val, col, a, w=290):   # compteur : bandeau de couleur + montant
    if a < 0: return
    d = ImageDraw.Draw(im); k = back(a / 0.25) if a < 0.25 else 1.0
    if k < 0.05: return
    ww, hh = w * k, 140 * k; x0, y0, x1, y1 = x - ww / 2, y - hh / 2, x + ww / 2, y + hh / 2
    d.rounded_rectangle([x0 + 6, y0 + 8, x1 + 6, y1 + 8], int(20 * k), fill=(30, 36, 50))
    d.rounded_rectangle([x0, y0, x1, y1], int(20 * k), fill=WHITE)
    d.rounded_rectangle([x0, y0, x1, y0 + 46 * k], int(20 * k), fill=col); d.rectangle([x0, y0 + 26 * k, x1, y0 + 46 * k], fill=col)
    d.text((x, y0 + 23 * k), head, font=font(max(8, int(24 * k))), fill=WHITE, anchor="mm")
    sz = max(8, int(48 * k))
    while sz > 10 and d.textlength(val, font=font(sz)) > ww - 26: sz -= 2
    d.text((x, y0 + 94 * k), val, font=font(sz), fill=INK, anchor="mm")
def res_card(im, x, y, name, col, a, sub="", val=""):   # carte résultat sous le graphique
    if a < 0: return
    d = ImageDraw.Draw(im); k = back(a / 0.25) if a < 0.25 else 1.0
    if k < 0.05: return
    ww, hh = 300 * k, 160 * k; x0, y0, x1, y1 = x - ww / 2, y - hh / 2, x + ww / 2, y + hh / 2
    d.rounded_rectangle([x0 + 6, y0 + 8, x1 + 6, y1 + 8], int(20 * k), fill=(30, 36, 50))
    d.rounded_rectangle([x0, y0, x1, y1], int(20 * k), fill=WHITE)
    d.rounded_rectangle([x0, y0, x1, y0 + 44 * k], int(20 * k), fill=col); d.rectangle([x0, y0 + 24 * k, x1, y0 + 44 * k], fill=col)
    d.text((x, y0 + 22 * k), name, font=font(max(8, int(24 * k))), fill=WHITE, anchor="mm")
    if sub: d.text((x, y0 + 70 * k), sub, font=font(max(8, int(22 * k))), fill=(100, 106, 120), anchor="mm")
    if val: d.text((x, y0 + 118 * k), val, font=font(max(8, int(44 * k))), fill=INK, anchor="mm")
def bars(d, x, y, items, p, col):   # jauges d'apprentissage
    for j, (lab, v) in enumerate(items):
        yy = y + j * 100
        d.text((x, yy - 26), lab, font=font(30), fill=WHITE, anchor="lm", stroke_width=4, stroke_fill=(20, 24, 34))
        d.rounded_rectangle([x, yy, x + 320, yy + 40], 20, fill=(226, 230, 238), outline=(170, 176, 188), width=3)
        q = max(0.0, min(1.0, p - j * 0.15))
        if q > 0.02: d.rounded_rectangle([x, yy, x + max(40, 320 * v * ease(q)), yy + 40], 20, fill=col)
MOIS = ("JAN", "FÉV", "MARS", "AVR", "MAI", "JUIN", "JUIL", "AOÛT", "SEPT", "OCT", "NOV", "DÉC")
def cal_grid(d, x0, y0, n, cw=130, ch=104, cols=4, gap=12, bad=()):   # douze mois, « 200 $ » coché chaque mois
    for j, m in enumerate(MOIS):
        x = x0 + (j % cols) * (cw + gap); y = y0 + (j // cols) * (ch + gap)
        d.rounded_rectangle([x, y, x + cw, y + ch], 12, fill=WHITE, outline=(190, 196, 206), width=3)
        d.rounded_rectangle([x, y, x + cw, y + 30], 12, fill=RECRED); d.rectangle([x, y + 18, x + cw, y + 30], fill=RECRED)
        d.text((x + cw / 2, y + 15), m, font=font(18), fill=WHITE, anchor="mm")
        if j in bad: d.polygon([(x + cw - 30, y + 40), (x + cw - 10, y + 40), (x + cw - 20, y + 54)], fill=CORAL)
        if j < n: d.text((x + cw / 2, y + 32 + (ch - 30) / 2), "200 $", font=font(28), fill=(40, 120, 100), anchor="mm")
def jar(d, x, y, fill=0.2):   # bocal « fonds indiciel »
    w, h = 220, 260
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], 40, fill=(226, 238, 246), outline=(150, 170, 190), width=5)
    lvl = y + h / 2 - 18 - (h - 60) * min(1.0, fill)
    d.rounded_rectangle([x - w / 2 + 14, lvl, x + w / 2 - 14, y + h / 2 - 14], 26, fill=(240, 200, 90))
    for j in range(int((y + h / 2 - 14 - lvl) / 22)): d.line([(x - w / 2 + 30, lvl + 12 + j * 22), (x + w / 2 - 30, lvl + 12 + j * 22)], fill=(214, 170, 70), width=3)
    d.rounded_rectangle([x - w / 2 - 10, y - h / 2 - 30, x + w / 2 + 10, y - h / 2 + 8], 10, fill=(120, 130, 150))
    d.rounded_rectangle([x - 90, y - 36, x + 90, y + 34], 10, fill=WHITE, outline=(170, 176, 186), width=3)
    d.text((x, y - 16), "FONDS", font=font(24), fill=INK, anchor="mm"); d.text((x, y + 12), "INDICIEL", font=font(20), fill=INK, anchor="mm")
def padlock(d, x, y, a):
    if a < 0: return
    s = back(a / 0.3) if a < 0.3 else 1.0
    if s < 0.05: return
    d.arc([x - 30 * s, y - 64 * s, x + 30 * s, y - 4 * s], 180, 360, fill=(120, 126, 140), width=max(2, int(12 * s)))
    for sgn in (-1, 1): d.line([(x + sgn * 30 * s, y - 34 * s), (x + sgn * 30 * s, y - 14 * s)], fill=(120, 126, 140), width=max(2, int(12 * s)))
    d.rounded_rectangle([x - 44 * s, y - 20 * s, x + 44 * s, y + 50 * s], int(10 * s), fill=(240, 196, 80), outline=(170, 130, 40), width=3)
    d.ellipse([x - 8 * s, y + 4 * s, x + 8 * s, y + 20 * s], fill=(90, 70, 30)); d.rectangle([x - 3 * s, y + 14 * s, x + 3 * s, y + 34 * s], fill=(90, 70, 30))
def red_button(im, x, y, a):   # gros bouton « TOUT ARRÊTER »
    d = ImageDraw.Draw(im)
    if a > 0:
        pulse = 0.5 + 0.5 * math.sin(a * 9)
        g = E.glow_layer(lambda q: q.ellipse([x - 120, y - 110, x + 120, y + 40], fill=(255, 80, 60, int(60 + 80 * pulse))), 30); im.paste(g, (0, 0), g)
        d = ImageDraw.Draw(im)
    d.rounded_rectangle([x - 90, y, x + 90, y + 210], 14, fill=(70, 76, 92))
    d.text((x, y + 70), "TOUT", font=font(26), fill=WHITE, anchor="mm"); d.text((x, y + 108), "ARRÊTER", font=font(26), fill=WHITE, anchor="mm")
    d.ellipse([x - 74, y - 34, x + 74, y + 26], fill=(140, 30, 30)); d.ellipse([x - 70, y - 70, x + 70, y + 14], fill=(220, 50, 44))
    d.ellipse([x - 40, y - 58, x + 4, y - 36], fill=(250, 130, 120))
def laptop(d, x, base, tt):   # écran « bourse » (actions fictives, sans chiffre)
    d.rounded_rectangle([x - 130, base - 230, x + 130, base - 20], 12, fill=(40, 44, 56))
    d.rounded_rectangle([x - 120, base - 220, x + 120, base - 30], 8, fill=(236, 242, 250))
    d.polygon([(x - 150, base - 20), (x + 150, base - 20), (x + 165, base), (x - 165, base)], fill=(150, 156, 170))
    d.text((x, base - 198), "BOURSE", font=font(20), fill=(110, 116, 130), anchor="mm")
    for j, up in enumerate((True, False, True)):
        y = base - 156 + j * 44
        d.rounded_rectangle([x - 108, y - 17, x + 108, y + 17], 6, fill=WHITE)
        d.text((x - 96, y), "ACTION " + "ABC"[j], font=font(18), fill=INK, anchor="lm")
        c = MINT if up else CORAL
        d.line([(x + 6 + i * 10, y + 7 * math.sin(i * 1.3 + j + tt * 2)) for i in range(6)], fill=c, width=3)
        if up: d.polygon([(x + 74, y + 8), (x + 96, y + 8), (x + 85, y - 9)], fill=c)
        else: d.polygon([(x + 74, y - 8), (x + 96, y - 8), (x + 85, y + 9)], fill=c)
def pro(d, x, y, k=1.0):   # gérant de fonds (petite silhouette en costume)
    r = 17 * k
    d.ellipse([x - r, y - 40 * k - r, x + r, y - 40 * k + r], fill=(214, 170, 136))
    d.rounded_rectangle([x - 24 * k, y - 20 * k, x + 24 * k, y + 34 * k], max(1, int(10 * k)), fill=(54, 64, 84))
    d.polygon([(x - 8 * k, y - 20 * k), (x + 8 * k, y - 20 * k), (x, y - 6 * k)], fill=WHITE)
    d.polygon([(x - 4 * k, y - 8 * k), (x + 4 * k, y - 8 * k), (x + 5 * k, y + 16 * k), (x, y + 22 * k), (x - 5 * k, y + 16 * k)], fill=CORAL)
def icon(d, kind, x, y, s=1.0):   # projets de Maxime
    c = (60, 70, 96); lw = max(2, int(4 * s))
    if kind == "fusee":
        d.ellipse([x - 16 * s, y - 40 * s, x + 16 * s, y + 30 * s], fill=(236, 236, 242), outline=c, width=3)
        for sgn in (-1, 1): d.polygon([(x + sgn * 16 * s, y + 8 * s), (x + sgn * 32 * s, y + 36 * s), (x + sgn * 10 * s, y + 28 * s)], fill=CORAL)
        d.ellipse([x - 8 * s, y - 20 * s, x + 8 * s, y - 4 * s], fill=(110, 160, 220))
        d.polygon([(x - 8 * s, y + 30 * s), (x + 8 * s, y + 30 * s), (x, y + 46 * s)], fill=(240, 170, 60))
    elif kind == "boutique":
        d.rectangle([x - 34 * s, y - 6 * s, x + 34 * s, y + 36 * s], fill=(236, 230, 220), outline=c, width=3)
        for j in range(4): d.rectangle([x - 38 * s + j * 19 * s, y - 30 * s, x - 38 * s + (j + 1) * 19 * s, y - 6 * s], fill=CORAL if j % 2 == 0 else WHITE)
        d.rectangle([x - 10 * s, y + 10 * s, x + 10 * s, y + 36 * s], fill=(120, 90, 70))
    elif kind == "appli":
        d.rounded_rectangle([x - 22 * s, y - 40 * s, x + 22 * s, y + 40 * s], max(1, int(8 * s)), fill=(40, 40, 50))
        d.rounded_rectangle([x - 17 * s, y - 32 * s, x + 17 * s, y + 30 * s], max(1, int(5 * s)), fill=(120, 180, 230))
        for j in range(3): d.rounded_rectangle([x - 12 * s, y - 24 * s + j * 18 * s, x + 12 * s, y - 12 * s + j * 18 * s], 3, fill=WHITE)
    elif kind == "photo":
        d.rounded_rectangle([x - 38 * s, y - 22 * s, x + 38 * s, y + 30 * s], max(1, int(8 * s)), fill=(60, 66, 80))
        d.rectangle([x - 14 * s, y - 32 * s, x + 14 * s, y - 20 * s], fill=(60, 66, 80))
        d.ellipse([x - 18 * s, y - 14 * s, x + 18 * s, y + 22 * s], fill=(200, 214, 230), outline=WHITE, width=lw)
    elif kind == "graphique":
        for j, hh in enumerate((20, 34, 52)): d.rectangle([x - 30 * s + j * 22 * s, y + 34 * s - hh * s, x - 14 * s + j * 22 * s, y + 34 * s], fill=MINT)
        d.line([(x - 34 * s, y + 4 * s), (x - 6 * s, y - 16 * s), (x + 8 * s, y - 4 * s), (x + 34 * s, y - 32 * s)], fill=CORAL, width=lw)
    elif kind == "tshirt":
        d.polygon([(x - 18 * s, y - 34 * s), (x - 40 * s, y - 20 * s), (x - 30 * s, y - 4 * s), (x - 22 * s, y - 10 * s), (x - 22 * s, y + 36 * s),
                   (x + 22 * s, y + 36 * s), (x + 22 * s, y - 10 * s), (x + 30 * s, y - 4 * s), (x + 40 * s, y - 20 * s), (x + 18 * s, y - 34 * s),
                   (x + 8 * s, y - 26 * s), (x - 8 * s, y - 26 * s)], fill=(110, 150, 220))
    else:   # micro (podcast)
        d.rounded_rectangle([x - 14 * s, y - 40 * s, x + 14 * s, y + 4 * s], max(1, int(14 * s)), fill=(80, 86, 100))
        d.arc([x - 24 * s, y - 20 * s, x + 24 * s, y + 18 * s], 0, 180, fill=c, width=lw)
        d.line([(x, y + 18 * s), (x, y + 34 * s)], fill=c, width=lw); d.line([(x - 16 * s, y + 36 * s), (x + 16 * s, y + 36 * s)], fill=c, width=lw)
PROJ = [("fusee", 150, 300), ("boutique", 290, 300), ("appli", 430, 300), ("photo", 570, 300), ("graphique", 220, 450), ("tshirt", 360, 450), ("micro", 500, 450)]

def chart(d, title=True):   # graphique de la simulation
    d.rounded_rectangle([46, 158, 686, 648], 22, fill=(30, 36, 50)); d.rounded_rectangle([40, 150, 680, 640], 22, fill=WHITE)
    if title: d.text((360, 192), "SIMULATION · 7 % PAR AN (SUPPOSÉ)", font=font(22), fill=(110, 116, 130), anchor="mm")
    for v in (100000, 200000):
        y = cxy(25, v)[1]; d.line([(CX0, y), (CX1, y)], fill=(226, 230, 238), width=2)
        d.text((CX0 - 10, y), "%d 000" % (v // 1000), font=font(17), fill=(120, 126, 140), anchor="rm")
    d.line([(CX0, CY0), (CX1, CY0)], fill=(150, 156, 170), width=3); d.line([(CX0, CY0), (CX0, CY1 - 14)], fill=(150, 156, 170), width=3)
    for age in (25, 35, 45, 55): d.text((cxy(age, 0)[0], CY0 + 24), "%d ANS" % age, font=font(20), fill=(90, 96, 110), anchor="mm")
def mkt_card(d, upto, trend=True):   # « 7 % supposé » contre un trajet irrégulier (illustration)
    d.rounded_rectangle([66, 338, 666, 798], 22, fill=(30, 36, 50)); d.rounded_rectangle([60, 330, 660, 790], 22, fill=WHITE)
    n = len(MKT) - 1
    if trend:
        tr = lambda j: MKT[0] * (MKT[-1] / MKT[0]) ** (j / n)
        for j in range(0, n, 2): d.line([mxy(j, tr(j)), mxy(j + 1, tr(j + 1))], fill=GOLD, width=5)
        d.line([(90, 366), (130, 366)], fill=GOLD, width=5); d.text((142, 366), "7 % SUPPOSÉ", font=font(20), fill=(110, 116, 130), anchor="lm")
    if upto > 0:
        m = min(float(n), upto); i = int(m); pts = [mxy(j, MKT[j]) for j in range(i + 1)]
        if m > i and i < n:
            a, b = mxy(i, MKT[i]), mxy(i + 1, MKT[i + 1]); f = m - i; pts.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
        for j in range(len(pts) - 1): d.line([pts[j], pts[j + 1]], fill=RECRED if 24 <= j <= 26 else (52, 82, 140), width=7)
        x, y = pts[-1]; d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(52, 82, 140))

def _cl(x): return max(0.0, min(1.0, x))

def scene_raw(V, name, im, lt, dur, tt, s0):
    s, T = V.sfx, V.T
    d = ImageDraw.Draw(im)
    if name in ("hook", "flip", "loop"):   # deux compteurs « VERSÉ », qui basculent sur « À 55 ANS »
        d = LK.stage(im, tt, 360)
        if name == "hook": V.hook_sounds()
        fl = name == "flip"; k = 12 if name == "loop" else 0
        hm = Mx(V, tt, k, d, 190, 420, "wide" if fl else "happy", "o" if fl else "smile", 0.2)
        Sm(V, tt, k, d, 530, 420, "happy" if fl else "dot", "smile", -0.2)
        star(d, hm[0] + hm[2] * 1.25, hm[1] - hm[2] * 1.1, 26)
        if fl:
            card(im, 190, 300, "À 55 ANS", "208 371 $", MXC, 1.0); card(im, 530, 300, "À 55 ANS", "243 994 $", SMC, 1.0)
            if lt < 0.3: im = E.glitch(im, 12 * (1 - lt / 0.3) + 2, int(tt * 30))
            s("glitch", s0); s("counter", s0 + 0.04)
            tag(im, "LE MOINS", 190, 130, tt - T(0, "moins."), CORAL, WHITE, 36, -3); s("sting", T(0, "moins."))
            tag(im, "-35 623 $", 190, 445, tt - T(0, "moins.") - 0.15, WHITE, CORAL, 30, 2)
        else:
            ah = lt + 0.25 if name == "hook" else lt - 0.02   # hook : compteurs visibles dès la 1re image
            card(im, 190, 300, "VERSÉ", "96 000 $", MXC, ah); card(im, 530, 300, "VERSÉ", "72 000 $", SMC, ah if name == "hook" else lt - 0.12)
            if name == "hook":
                tag(im, "LE PLUS DOUÉ", 190, 130, tt - T(0, "doué"), GOLD, INK, 30, -3); s("pop", T(0, "doué"))
                tag(im, "+24 000 $", 190, 445, tt - T(0, "plus", 2), WHITE, INK, 30, 2); s("cash", T(0, "plus", 2))
            else:   # loop : « et abonne-toi. » → retour aux compteurs du hook
                b = lt - 0.05
                if b > 0:
                    kb = back(b / 0.2) if b < 0.2 else 1.0; pressed = b > 0.35; cx, cy = 360, 470
                    if kb > 0.1:
                        d = ImageDraw.Draw(im)
                        d.rounded_rectangle([cx - 160 * kb, cy - 50 * kb, cx + 160 * kb, cy + 50 * kb], int(26 * kb), fill=(120, 120, 130) if pressed else RECRED)
                        d.text((cx, cy), "ABONNÉ" if pressed else "S'ABONNER", font=font(int(36 * min(1, kb))), fill=WHITE, anchor="mm")
                    if pressed: s("click", s0 + 0.4); s("sparkle", s0 + 0.42)
    elif name == "intro":   # « Voici Maxime et Samir. »
        d = home(im, tt); Mx(V, tt, 1, d, 200, 440, "happy", "smile", 0.3); Sm(V, tt, 1, d, 520, 440, "dot", "smile", -0.3)
        tag(im, "MAXIME", 200, 170, tt - T(1, "Maxime"), MXC, WHITE, 36, -3); s("ui_tick", T(1, "Maxime"))
        tag(im, "SAMIR", 520, 170, tt - T(1, "Samir."), SMC, WHITE, 36, 3); s("ui_tick", T(1, "Samir."), key="s")
    elif name == "same_age":   # « Même âge. »
        d = home(im, tt); Mx(V, tt, 1, d, 200, 440, "dot", "smile", 0.3); Sm(V, tt, 1, d, 520, 440, "dot", "smile", -0.3)
        tag(im, "MÊME ÂGE", 360, 200, tt - T(1, "âge."), WHITE, INK, 40, -2); s("pop", T(1, "âge."))
    elif name == "gifted":   # « Maxime, c'est le doué : il apprend tout plus vite. »
        d = home(im, tt, pic=False); hm = Mx(V, tt, 1, d, 190, 440, "happy", "smile", 0.4)
        star(d, hm[0] + hm[2] * 1.3, hm[1] - hm[2] * 1.2, 30)
        tag(im, "LE DOUÉ", 190, 170, tt - T(1, "doué"), GOLD, INK, 36, -3); s("shimmer", T(1, "doué"))
        a = tt - T(1, "apprend")
        bars(d, 370, 290, (("MATHS", 0.95), ("GUITARE", 0.9), ("CODE", 0.92)), a / 0.7 if a > 0 else 0, MXC)
        if a > 0: s("ui_tick", T(1, "apprend"))
        tag(im, "PLUS VITE", 530, 600, tt - T(1, "vite."), MXC, WHITE, 30, 2)
    elif name == "later":   # Maxime : « J'ai le temps. Je commencerai à investir quand je saurai exactement quoi faire. »
        d = home(im, tt); Mx(V, tt, 2, d, 230, 450, "happy", "smile", 0.3)
        P.clock(d, 530, 300, 100, 10.0 + lt * 0.6)
        tag(im, "PLUS TARD", 530, 470, tt - T(2, "commencerai"), CORAL, WHITE, 32, -2); s("swoosh", T(2, "commencerai"))
        tag(im, "QUAND JE SAURAI", 530, 560, tt - T(2, "saurai"), WHITE, INK, 28, 2)
    elif name == "samir_intro":   # « Samir, lui, n'est pas le plus doué. »
        d = home(im, tt); Sm(V, tt, 3, d, 360, 450, "dot", "smile", 0.0)
        tag(im, "PAS LE PLUS DOUÉ", 360, 200, tt - T(3, "doué."), WHITE, INK, 34, -2); s("pop", T(3, "doué."))
    elif name in ("samir_25", "hands_off"):   # « À vingt-cinq ans, il met deux cents dollars par mois dans un fonds indiciel. Et il n'y touche plus. »
        d = home(im, tt); off = name == "hands_off"
        Sm(V, tt, 3, d, 200, 440, "happy" if off else "dot", "smile", -0.3 if off else 0.4)
        a = tt - T(3, "dollars")
        jar(d, 520, 620, 0.12 + (0.08 if a > 0.6 else 0.0) + (0.06 * lt if off else 0.0))
        if not off:
            if 0 < a < 0.65:
                u = ease(min(1.0, a / 0.6)); P.banknote(d, 280 + 240 * u, 760 - 330 * u, 0.55, "200 $", (170, 214, 170))
            s("cash", T(3, "dollars") + 0.55)
            tag(im, "25 ANS", 200, 200, tt - T(3, "vingt-cinq"), GOLD, INK, 36, -3); s("pop", T(3, "vingt-cinq"))
            tag(im, "200 $ / MOIS", 520, 330, tt - T(3, "mois"), SMC, WHITE, 32, 2); s("ui_tick", T(3, "mois"))
        else:
            padlock(d, 520, 410, tt - T(3, "touche")); s("keys", T(3, "touche"))
            tag(im, "IL N'Y TOUCHE PLUS", 360, 200, tt - T(3, "touche"), WHITE, INK, 32, -2)
    elif name == "monthly":   # Samir : « Deux cents par mois. Tous les mois. C'est tout. »
        d = home(im, tt); n = min(12, int(max(0.0, lt - 0.05) / 0.2) + 1)
        cal_grid(d, 82, 170, n)
        for j in range(0, n, 3): s("ui_tick", s0 + 0.05 + j * 0.2, key=("m", j))
        Sm(V, tt, 4, d, 360, 430, "happy", "smile", 0.0)
        tag(im, "TOUS LES MOIS", 360, 112, tt - T(4, "Tous"), SMC, WHITE, 32, -2)
    elif name == "ten_years":   # « Maxime, pendant dix ans, essaie tout. »
        d = home(im, tt, 0.05); Mx(V, tt, 5, d, 230, 440, "happy", "smile", 0.3)
        P.clock(d, 530, 330, 110, 10.0 + lt * 8)
        if lt > 0.1: s("tictac", s0 + 0.1)
        tag(im, "10 ANS", 530, 170, tt - T(5, "dix"), GOLD, INK, 36, -3); s("pop", T(5, "dix"))
        tag(im, "IL ESSAIE TOUT", 530, 500, tt - T(5, "essaie"), WHITE, INK, 30, 2)
    elif name == "projects":   # « Sept projets commencés, aucun terminé »
        d = LK.stage(im, tt, 360)
        a0, a1 = tt - T(5, "Sept"), tt - T(5, "aucun")
        for j, (kind, x, y) in enumerate(PROJ):
            b = a0 - j * 0.08; k = min(1.0, back(b / 0.25)) if 0 < b < 0.25 else (1.0 if b >= 0.25 else 0.0)
            if k > 0.05:
                d.ellipse([x - 60 * k, y - 60 * k, x + 60 * k, y + 60 * k], fill=WHITE, outline=(190, 196, 206), width=4)
                icon(d, kind, x, y, 0.95 * k)
            E.cross(d, x, y, 40, (a1 - j * 0.05) / 0.18)
        s("pop", T(5, "Sept")); s("stamp", T(5, "aucun")); s("buzzer", T(5, "terminé"))
        tag(im, "COMMENCÉS : 7", 360, 640, tt - T(5, "commencés,"), WHITE, INK, 34, -2)
        tag(im, "TERMINÉS : 0", 360, 740, tt - T(5, "terminé"), CORAL, WHITE, 34, 2)
    elif name == "stretch":   # « dès que ça devient dur, il passe à autre chose. »
        d = outdoor(im)
        d.polygon([(0, FLOOR + 40), (330, FLOOR + 40), (430, 780), (470, 720), (500, 400), (720, 360), (720, H), (0, H)], fill=(150, 176, 120))
        d.line([(470, 720), (500, 400)], fill=CORAL, width=10)
        d.line([(660, 368), (660, 250)], fill=(90, 80, 70), width=6); d.polygon([(660, 250), (716, 272), (660, 294)], fill=GOLD)
        d.rounded_rectangle([46, 560, 166, FLOOR + 40], 10, fill=(160, 110, 80), outline=(110, 74, 50), width=5); star(d, 106, 700, 26)
        a2 = tt - T(5, "passe")
        Mx(V, tt, 5, d, 300, 420, "wide" if a2 < 0 else "happy", "o" if a2 < 0 else "smile", 0.4 if a2 < 0 else -0.5)
        if a2 > 0:
            q = _cl(a2 / 0.35); pts = [(255 - 85 * u, 505 - 45 * math.sin(math.pi * u)) for u in [q * i / 12 for i in range(13)]]
            d.line(pts, fill=GOLD, width=9)
            if q >= 1: ex, ey = pts[-1]; d.polygon([(ex - 22, ey + 6), (ex + 4, ey - 14), (ex + 6, ey + 16)], fill=GOLD)
            s("swoosh", T(5, "passe"))
        tag(im, "DÈS QUE ÇA DEVIENT DUR", 360, 150, tt - T(5, "devient"), WHITE, INK, 30, -2)
        tag(im, "DUR", 570, 570, tt - T(5, "dur,"), CORAL, WHITE, 38, 3); s("sting", T(5, "dur,"))
        tag(im, "AUTRE CHOSE", 140, 610, tt - T(5, "autre"), GOLD, INK, 26, -3)
    elif name == "max35":   # « À trente-cinq ans, il se lance enfin et met le double : quatre cents dollars par mois. »
        d = home(im, tt); Mx(V, tt, 5, d, 210, 440, "happy", "smile", 0.4)
        a = tt - T(5, "double")
        jar(d, 520, 640, 0.1 + (0.1 if a > 0.85 else 0.0))
        for j in range(2):
            b = a - j * 0.25
            if 0 < b < 0.65: u = ease(min(1.0, b / 0.6)); P.banknote(d, 300 + 220 * u, 760 - 310 * u, 0.55, "200 $", (170, 214, 170))
        s("cash", T(5, "double") + 0.6)
        tag(im, "35 ANS", 200, 170, tt - T(5, "trente-cinq"), GOLD, INK, 36, -3); s("pop", T(5, "trente-cinq"))
        tag(im, "IL SE LANCE", 200, 260, tt - T(5, "lance"), WHITE, INK, 28, 2)
        tag(im, "LE DOUBLE", 520, 250, tt - T(5, "double"), CORAL, WHITE, 32, 2)
        tag(im, "400 $ / MOIS", 520, 340, tt - T(5, "quatre"), WHITE, INK, 32, -2); s("ui_tick", T(5, "quatre"))
    elif name == "time":   # « Mais le talent ne rattrape pas une chose : le temps. »
        d = LK.stage(im, tt, 360)
        a = tt - T(6, "talent")
        if a > 0: star(d, 110, 180, 34 * min(1.0, back(a / 0.25) if a < 0.25 else 1.0))
        tag(im, "LE TALENT", 290, 180, a, GOLD, INK, 34, -2); s("shimmer", T(6, "talent"))
        tag(im, "NE RATTRAPE PAS", 360, 280, tt - T(6, "rattrape"), WHITE, INK, 30, 2)
        b = tt - T(6, "temps.")
        if b > 0:
            P.clock(d, 360, 640, 150 * min(1.0, back(b / 0.3) if b < 0.3 else 1.0), 10.0 + b * 6)
            E.slam_text(im, "LE TEMPS", 360, 410, b, 76, GOLD, -3); s("slam", T(6, "temps.")); s("tictac", T(6, "temps.") + 0.25)
    elif name == "compound":   # « Quand ton argent rapporte, ce qu'il rapporte se met à rapporter aussi. »
        d = LK.stage(im, tt, 360)
        root, kids, gk = (360, 330), [(230, 500), (490, 500)], [(170, 660), (290, 660), (430, 660), (550, 660)]
        a1, a2 = tt - T(6, "rapporte"), tt - T(6, "rapporter")
        def sc(a): return 0.0 if a <= 0 else (min(1.0, back(a / 0.25)) if a < 0.25 else 1.0)
        for j, (x, y) in enumerate(gk):
            if a2 > 0: px, py = kids[j // 2]; d.line([(px, py), (x, y)], fill=WHITE, width=5)
        for x, y in kids:
            if a1 > 0: d.line([root, (x, y)], fill=WHITE, width=6)
        dcoin(d, root[0], root[1], 52 * sc(lt + 0.25))
        for x, y in kids: dcoin(d, x, y, 40 * sc(a1))
        for j, (x, y) in enumerate(gk): dcoin(d, x, y, 30 * sc(a2 - j * 0.06))
        s("coin", T(6, "rapporte")); s("coin", T(6, "rapporter")); s("sparkle", T(6, "aussi."))
        tag(im, "TON ARGENT", 360, 200, tt - T(6, "argent"), GOLD, INK, 32, -2)
        tag(im, "+ GAINS", 360, 418, a1, SMC, WHITE, 28, 2)
        tag(im, "LES GAINS RAPPORTENT AUSSI", 360, 780, tt - T(6, "aussi."), WHITE, INK, 28, -2)
    elif name == "snowball":   # « Plus tu commences tôt, plus cet effet grossit. »
        d = snow_slope(im, tt)
        u = _cl(lt / max(0.5, dur - 0.2)); x = 70 + 520 * ease(u); r = 22 + 130 * u ** 1.6
        y = 330 + x / W * 430 - r * 1.17
        d.ellipse([x - r, y - r, x + r, y + r], fill=(250, 252, 255), outline=(200, 212, 230), width=5)
        for j in range(3):
            a = lt * 6 + j * 2.1; d.arc([x - r * 0.7, y - r * 0.7, x + r * 0.7, y + r * 0.7], math.degrees(a), math.degrees(a) + 40, fill=(206, 216, 232), width=4)
        tag(im, "PLUS TU COMMENCES TÔT", 360, 170, tt - T(6, "tôt,"), GOLD, INK, 30, -2); s("whoosh", T(6, "tôt,"))
        tag(im, "PLUS ÇA GROSSIT", 360, 262, tt - T(6, "grossit."), WHITE, INK, 34, 2); s("boom", T(6, "grossit."))
    elif name in ("calc", "curve_samir", "curve_max", "punch"):   # le calcul, courbes calculées
        d = LK.stage(im, tt, 360)
        chart(d, tt >= T(7, "supposé"))
        if name == "calc":
            s("swoosh", s0 + 0.02)
            tag(im, "LE CALCUL", 360, 100, lt - 0.05, WHITE, INK, 30, -2)
            tag(im, "HYPOTHÈSE : 7 % PAR AN", 385, 420, tt - T(7, "supposé"), GOLD, INK, 30, 2); s("ui_tick", T(7, "supposé"))
        else:
            ps = _cl((tt - T(7, "Samir")) / (T(7, "quarante-quatre") + 0.4 - T(7, "Samir")))
            if ps > 0: P.line_chart(d, PTS_S, ps, SMC, 8)
            if ps >= 0.45: tag(im, "SAMIR", 380, 470, (ps - 0.45) * 3, SMC, WHITE, 20, -2)
            res_card(im, 200, 770, "SAMIR", SMC, tt - T(7, "Samir"), "VERSÉ : 72 000 $" if tt >= T(7, "soixante-douze") else "",
                     "243 994 $" if tt >= T(7, "quarante-quatre") else "")
            s("ui_tick", T(7, "soixante-douze")); s("cash", T(7, "quarante-quatre"))
            if name != "curve_samir":
                pm = _cl((tt - T(7, "Maxime")) / (T(7, "huit") + 0.3 - T(7, "Maxime")))
                if pm > 0: P.line_chart(d, PTS_M, pm, MXC, 8)
                if pm >= 0.75: tag(im, "MAXIME", 546, 470, (pm - 0.75) * 3, MXC, WHITE, 20, 2)
                res_card(im, 520, 770, "MAXIME", MXC, tt - T(7, "Maxime"), "VERSÉ : 96 000 $" if tt >= T(7, "quatre-vingt-seize") else "",
                         "208 371 $" if tt >= T(7, "huit") else "")
                s("ui_tick", T(7, "quatre-vingt-seize")); s("cash", T(7, "huit"))
            if name == "punch":
                E.slam_text(im, "IL A MIS PLUS", 360, 320, tt - T(7, "mis"), 62, CORAL, -3); s("slam", T(7, "mis"))
                E.slam_text(im, "IL A MOINS", 360, 460, tt - T(7, "moins."), 70, GOLD, 2); s("sting", T(7, "moins."))
    elif name == "stock":   # Maxime : « Alors je vais choisir mes actions moi-même. Pour aller plus vite. »
        d = LK.office(im, tt, table=False)
        Mx(V, tt, 8, d, 210, 440, "happy", "smile", 0.4)
        d.rounded_rectangle([20, FLOOR - 40, 700, FLOOR + 10], 12, fill=(176, 140, 108)); d.rectangle([60, FLOOR + 10, 80, H], fill=(130, 100, 80)); d.rectangle([640, FLOOR + 10, 660, H], fill=(130, 100, 80))
        laptop(d, 490, FLOOR - 40, tt)
        tag(im, "CHOISIR SES ACTIONS", 360, 150, tt - T(8, "actions"), GOLD, INK, 32, -2); s("type", T(8, "actions"))
        tag(im, "PLUS VITE ?", 490, 420, tt - T(8, "vite."), CORAL, WHITE, 30, 2)
    elif name in ("pros", "spiva"):   # « Même les professionnels y arrivent rarement. Sur quinze ans, environ neuf fonds de pros sur dix… »
        d = LK.stage(im, tt, 360)
        a0 = lt if name == "pros" else 9.0
        tops = (520, 480, 560, 500, 540, 470, 380, 530, 490, 550)
        if name == "spiva":
            a = tt - T(9, "quinze")
            if a > 0:
                w = 40 + 640 * _cl(a / 0.4)
                for x in range(40, int(w), 34): d.line([(x, 430), (min(w, x + 20), 430)], fill=GOLD, width=6)
                d.text((676, 404), "INDICE", font=font(24), fill=GOLD, anchor="rm", stroke_width=3, stroke_fill=(20, 24, 34))
            b, c = tt - T(9, "neuf"), tt - T(9, "l'indice.")
            for j, top in enumerate(tops):
                q = _cl((b - j * 0.05) / 0.35)
                if q > 0:
                    x = 81 + j * 62; y = 690 - (690 - top) * ease(q)
                    d.rounded_rectangle([x - 18, y, x + 18, 690], 6, fill=(CORAL if j != 6 else MINT) if c > 0 else (200, 206, 216))
            s("swoosh", T(9, "neuf")); s("sting", T(9, "l'indice."))
            tag(im, "SUR 15 ANS", 360, 245, a, GOLD, INK, 30, 2); s("ui_tick", T(9, "quinze"))
            tag(im, "9 SUR 10 SOUS L'INDICE", 360, 330, c, CORAL, WHITE, 30, -2)
        for j in range(10):
            b = a0 - 0.05 - j * 0.05; k = (min(1.0, back(b / 0.25)) if b < 0.25 else 1.0) if b > 0 else 0.0
            if k > 0.05: pro(d, 81 + j * 62, 760, k)
        tag(im, "LES PROS", 360, 155, tt - T(9, "professionnels"), WHITE, INK, 34, -2)
        if name == "pros": s("pop", T(9, "professionnels")); tag(im, "RAREMENT", 360, 400, tt - T(9, "rarement."), CORAL, WHITE, 34, 2)
    elif name in ("caveat", "crash"):   # « Attention : sept pour cent, ce n'est pas une promesse. Certaines années, la bourse perd plus d'un tiers. »
        d = LK.stage(im, tt, 360)
        tag(im, "ATTENTION", 360, 160, tt - T(10, "Attention"), CORAL, WHITE, 38, -3)
        if name == "caveat": s("sting", s0)
        tag(im, "7 % : PAS UNE PROMESSE", 360, 255, tt - T(10, "promesse."), WHITE, INK, 30, 2)
        if name == "caveat":
            p0 = T(10, "promesse."); up = 23 * _cl((tt - p0) / max(0.3, s0 + dur - p0))
        else:
            c0, c1 = T(10, "Certaines"), T(10, "tiers.") + 0.3
            up = 23 + 7 * _cl((tt - c0) / (c1 - c0)) + 4 * _cl((tt - c1) / 0.8)
            s("fall", T(10, "perd")); s("sting", T(10, "tiers."))
        mkt_card(d, up)
        if name == "crash": tag(im, "PLUS D'UN TIERS", 530, 610, tt - T(10, "tiers."), CORAL, WHITE, 28, -2)
    elif name == "quit":   # « C'est là que Maxime a envie de tout arrêter. »
        d = home(im, tt, 0.15)
        Mx(V, tt, 10, d, 220, 450, "wide", "o", 0.4, sweat=True)
        red_button(im, 520, 690, tt - T(10, "arrêter."))
        s("heartbeat", s0 + 0.05)
        tag(im, "ENVIE DE TOUT ARRÊTER", 360, 170, tt - T(10, "envie"), CORAL, WHITE, 32, -2)
    elif name == "keep":   # « La régularité, c'est continuer pendant ces années-là. »
        d = home(im, tt)
        cal_grid(d, 340, 170, min(12, 4 + int(max(0.0, lt) / 0.18)), cw=110, ch=90, cols=3, gap=10, bad=(4, 5, 6, 7))
        Sm(V, tt, 10, d, 180, 440, "happy", "smile", 0.4)
        tag(im, "LA RÉGULARITÉ", 360, 110, tt - T(10, "régularité,"), GOLD, INK, 32, -2); s("ding", T(10, "régularité,"))
        tag(im, "CONTINUER", 515, 640, tt - T(10, "continuer"), SMC, WHITE, 34, 2); s("ui_tick", T(10, "continuer"))
    elif name == "race_start":   # « En argent, le talent te fait partir avant. »
        d = track(im, tt); banner(d, 30, 250, "DÉPART", (52, 92, 150))
        u = _cl(lt / max(0.5, dur)); run = 7 * abs(math.sin(tt * 11))
        sx, mx = 140 + 150 * u, 170 + 400 * ease(u)
        Sm(V, tt, 11, d, sx, 400, "dot", "smile", 0.4, bob=run)
        Mx(V, tt, 11, d, mx, 430, "happy", "big", 0.5, bob=run)
        tag(im, "TALENT", mx, 220, tt - T(11, "talent"), GOLD, INK, 28, -2); s("whoosh", T(11, "talent"))
        tag(im, "PARTIR AVANT", 360, 120, tt - T(11, "partir"), WHITE, INK, 32, 2)
    elif name == "race_end":   # « La régularité te fait arriver. »
        d = track(im, tt); banner(d, 480, 690, "ARRIVÉE", (40, 120, 100))
        for j in range(12):
            for i in range(2): d.rectangle([578 + i * 14, 540 + j * 30, 592 + i * 14, 555 + j * 30], fill=INK if (i + j) % 2 else WHITE)
        a = tt - T(11, "arriver."); u = _cl((tt - s0) / max(0.4, T(11, "arriver.") + 0.15 - s0))
        Mx(V, tt, 11, d, 330, 420, "line", "o", 0.2, sweat=True)
        Sm(V, tt, 11, d, 240 + 380 * ease(u), 430, "happy" if a > 0 else "dot", "big" if a > 0 else "smile", 0.4, bob=0 if a > 0 else 7 * abs(math.sin(tt * 10)))
        if a > 0: E.confetti(d, a, 4, 600, 140); s("sparkle", T(11, "arriver."))
        tag(im, "RÉGULARITÉ", min(560, 240 + 380 * ease(u)), 220, tt - T(11, "régularité"), SMC, WHITE, 26, -2)
        tag(im, "ARRIVER", 360, 120, a, GOLD, INK, 38, 2); s("ding", T(11, "arriver."))
    elif name == "share":   # « Envoie ça à l'ami le plus doué que tu connais. »
        d = home(im, tt, 0.1)
        x0, y0, x1, y1 = P.phone(d, 220, 600, 0.7, (40, 60, 90))
        d.rounded_rectangle([x0 + 14, y0 + 40, x1 - 14, y0 + 110], 16, fill=GOLD); d.text(((x0 + x1) / 2, y0 + 75), "pour toi", font=font(24), fill=INK, anchor="mm")
        pressed = lt > 0.35
        d.rounded_rectangle([x0 + 30, y1 - 110, x1 - 30, y1 - 40], 30, fill=(120, 120, 130) if pressed else CAFB)
        d.text(((x0 + x1) / 2, y1 - 75), "ENVOYÉ" if pressed else "ENVOYER", font=font(26), fill=WHITE, anchor="mm")
        if pressed: s("click", s0 + 0.35)
        hm = Mx(V, tt, 12, d, 540, 430, "happy", "smile", -0.5); star(d, hm[0] + hm[2] * 1.3, hm[1] - hm[2] * 1.2, 26)
        E.slam_text(im, "ENVOIE ÇA", 360, 170, lt - 0.02, 72, GOLD, -4); s("slam", s0)
        tag(im, "À L'AMI LE PLUS DOUÉ", 360, 292, tt - T(12, "doué"), WHITE, INK, 28, 2)
    elif name == "askyou":   # « Et toi, tu as commencé à quel âge ? »
        d = home(im, tt); Mx(V, tt, 12, d, 200, 440, "happy", "smile", 0.3); Sm(V, tt, 12, d, 520, 440, "happy", "smile", -0.3)
        E.slam_text(im, "ET TOI ?", 360, 160, lt - 0.02, 84, GOLD, -3); s("slam", s0)
        tag(im, "TU AS COMMENCÉ À QUEL ÂGE ?", 360, 300, tt - T(12, "commencé"), WHITE, INK, 28, 2); s("ui_tick", T(12, "commencé"))
    elif name == "comment":   # « Dis-le en commentaire, »
        d = home(im, tt, 0.05); Sm(V, tt, 12, d, 150, 420, "happy", "smile", 0.6)
        k = back((lt - 0.05) / 0.3) if lt < 0.35 else 1.0
        if k > 0.1:
            cx, cy, kk = 470, 460, min(1.0, k)
            d.rounded_rectangle([cx - 200 * k, cy - 110 * k, cx + 200 * k, cy + 90 * k], int(40 * k), fill=WHITE, outline=(150, 156, 164), width=3)
            d.polygon([(cx - 80 * k, cy + 88 * k), (cx - 130 * k, cy + 150 * k), (cx - 20 * k, cy + 88 * k)], fill=WHITE)
            d.text((cx, cy - 42 * k), "J'AI COMMENCÉ", font=font(max(8, int(32 * kk))), fill=INK, anchor="mm")
            d.text((cx, cy + 22 * k), "À ___ ANS", font=font(max(8, int(42 * kk))), fill=CAFB, anchor="mm")
            s("plop", s0 + 0.05)
        tag(im, "DIS-LE EN COMMENTAIRE", 360, 190, lt - 0.05, GOLD, INK, 32, -2)
    return im

class SerieVideo(RB.Video):
    def subtitle(self, d, tt, y=1010):
        for k in range(self.NS):
            lt = tt - self.STARTS[k]; ws = self.CLIPS[k]["words"]
            if ws[0][1] - 0.02 <= lt <= ws[-1][2] + 0.35:
                who = SPK[k]; txt = NAME[who]; f = font(26); tw = d.textlength(txt, font=f)
                d.rounded_rectangle([W / 2 - tw / 2 - 18, y - 92, W / 2 + tw / 2 + 18, y - 52], 14, fill=NCOL[who])
                d.text((W / 2, y - 72), txt, font=f, fill=(16, 14, 18), anchor="mm")
                break
        super().subtitle(d, tt, y)
    def hook_fx(self, im, lt, tt):   # « glitch » clair : décalage des couleurs et des tranches, sans voile rouge (D-019)
        if lt < 0.2: return E.glitch(im, 7 * (1 - lt / 0.2) + 2, int(tt * 30))
        if 0.32 < lt < 0.46: return E.glitch(im, 10, int(tt * 30) + 7)
        return im

def scene(V, name, im, lt, dur, tt, s0):
    return LK.grade_light(scene_raw(V, name, im, lt, dur, tt, s0))

V = SerieVideo("audio_X34", PLAN_DEF, KEYW, scene, hold=HOLD, end=1.3, bpm=86)
V.recut = False
V.light = True; V.hook_style = "glitch"
_HOME = {"intro", "same_age", "gifted", "later", "samir_intro", "samir_25", "hands_off", "monthly", "ten_years", "max35", "quit", "keep", "share", "askyou", "comment"}
V.bed = [(a, b, "home" if nm in _HOME else ("bureau" if nm == "stock" else "none")) for a, nm, k, b in V.PLANS]; V.bed_gain = 0.45   # D-020
V.score = [(0.0, V.TOTAL, 0.8)]; V.score_kind = "bright"; V.score_gain = 0.2
V.clip_fx = {k: "aecho=0.8:0.5:22|40:0.10|0.06" for k in (2, 4, 8)}   # salon / bureau
PROVISOIRE = [c["file"] for c in json.load(open("audio_X34/clips.json")) if c.get("provisoire")]
if __name__ == "__main__":
    if PROVISOIRE: print("ATTENTION : voix provisoires (silence) :", ", ".join(PROVISOIRE))
    V.render(sys.argv[1])
