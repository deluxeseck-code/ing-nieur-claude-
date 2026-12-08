"""EXPLIQUÉ n° 24 au format REC : « Travailler en maternelle sans diplôme : le métier d'ATSEM » (08/12/2026).
Voix Kev (audio_X28, 12 clips, 1 235 crédits validés). Personnage inventé (Awa).
Sources (légende seulement) : décret 92-850 (statut ATSEM) ; décret 81-317 (dispense parents de 3 enfants) ; décret 2025-360 du 18/04/2025
(répartition des postes) ; décret 2026-1082 (SMIC au 01/12/2026 : 1 897,35 € brut).
Style : D-016, D-017, D-019 (lumineux, hook « freeze »), D-020 (ambiance de classe). Tout est dessiné par code (D-001).
Usage : python3 render_R24.py SORTIE.mp4
"""
import math, sys, random
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
from render_R14 import *
import render_R09 as R9

R9.SUITS["awa"] = (214, 112, 86); R9.SKINS["awa"] = (120, 80, 58)
R9.SUITS["prof"] = (70, 110, 170); R9.SKINS["prof"] = (226, 186, 152)
for i, (c, sk) in enumerate((((240, 196, 70), (226, 186, 152)), ((90, 170, 120), (176, 120, 86)), ((90, 140, 210), (120, 80, 58)), ((220, 120, 160), (206, 156, 120)))):
    R9.SUITS["k%d" % i] = c; R9.SKINS["k%d" % i] = sk
R9.SUITS["dad"] = (110, 100, 150); R9.SKINS["dad"] = (176, 120, 86)
R9.SUITS["sport"] = (40, 90, 160); R9.SKINS["sport"] = (206, 156, 120)

KEYW = {"maternelle", "diplôme.", "mairie", "paie.", "atsem", "agent", "territorial", "activités,", "l'hygiène", "matériel.", "l'enseignant",
        "externe,", "cap", "accompagnant", "trois", "enfants,", "sportif", "niveau,", "dispensé", "adulte,", "cpf", "financer.", "portes.",
        "interne,", "public", "troisième", "quatre", "ans", "aucun", "demandé.", "2025,", "cinq", "majorité", "centre", "gestion",
        "département", "attention", "embauché.", "liste,", "démarcher", "communes.", "smic", "brut", "envoie", "enfants", "niveau."}
HOLD = {k: 0.22 for k in range(12)}

PLAN_DEF = [(0, None, 1, "hook"), (0, "Et", 1, "paid"),
            (1, None, 1, "job"), (1, "agent", 1, "acro"),
            (2, None, 1, "act"), (2, "l'hygiène", 1, "hyg"), (2, "entretiens", 1, "mat"), (2, "aides", 1, "teach"),
            (3, None, 1, "cap"),
            (4, None, 1, "three"), (4, "sportif", 1, "sport"),
            (5, None, 1, "cpf"),
            (6, None, 1, "doors"), (6, "interne", 1, "internal"), (6, "troisième", 1, "third"), (6, "Là", 1, "nodip"),
            (7, None, 1, "split"),
            (8, None, 1, "cdg"),
            (9, None, 1, "warn"), (9, "inscrit", 1, "list"), (9, "démarcher", 1, "towns"),
            (10, None, 1, "salary"),
            (11, None, 1, "share"), (11, "pense", 1, "loop")]

def awa(d, x, feet, h=440, eyes="dot", mouth="smile", look=0.0, **kw):
    return person(d, x, feet, h, "awa", eyes, mouth, look, "bob", (26, 18, 16), **kw)
def prof(d, x, feet, h=450, eyes="dot", mouth="smile", look=0.0, **kw):
    return person(d, x, feet, h, "prof", eyes, mouth, look, "short", (120, 84, 56), **kw)
def kid(d, x, feet, i, h=230, mouth="smile", look=0.0):
    return person(d, x, feet, h, "k%d" % (i % 4), "dot", mouth, look, ("tuft", "long", "short", "bob")[i % 4], ((34, 24, 22), (90, 60, 30), (20, 16, 14), (140, 90, 40))[i % 4])

def dim(im, a):
    im.paste(Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), a)); return ImageDraw.Draw(im)

def big_num(im, txt, x, y, a, size=110, col=GOLD):
    if a < 0: return
    d = ImageDraw.Draw(im); k = back(a / 0.25) if a < 0.25 else 1.0
    if k > 0.1: d.text((x + 5, y + 7), txt, font=font(int(size * k)), fill=(0, 0, 0), anchor="mm"); d.text((x, y), txt, font=font(int(size * k)), fill=col, anchor="mm", stroke_width=5, stroke_fill=(12, 10, 16))

# ---------- décors (clairs, D-019) ----------
FLAGS = ((214, 112, 86), (240, 196, 70), (90, 170, 120), (90, 140, 210), (220, 120, 160))
def classe(im, tt, dimv=0.0, board=True):
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, H], fill=(246, 234, 214))
    d.rectangle([0, FLOOR - 20, W, H], fill=(214, 180, 140))
    for j in range(0, W, 90): d.line([(j, FLOOR - 20), (j - 60, H)], fill=(200, 166, 126), width=3)
    if board:
        d.rectangle([60, 150, 420, 400], fill=(52, 96, 78)); d.rectangle([60, 150, 420, 400], outline=(170, 130, 90), width=12)
        d.line([(100, 230), (220, 230)], fill=(220, 230, 220), width=5); d.ellipse([280, 210, 330, 260], outline=(220, 230, 220), width=5)
    d.rectangle([500, 140, 680, 400], fill=(232, 244, 252)); d.rectangle([500, 140, 680, 400], outline=(170, 130, 90), width=10); d.line([(590, 140), (590, 400)], fill=(170, 130, 90), width=6)
    for j in range(9):   # guirlande de fanions
        x = 20 + j * 80; y = 70 + 14 * math.sin(j * 0.9)
        d.polygon([(x, y), (x + 60, y + 4), (x + 30, y + 54)], fill=FLAGS[j % 5])
    d.line([(0, 70), (W, 80)], fill=(150, 120, 90), width=3)
    g = E.glow_layer(lambda q: q.rectangle([500, 140, 680, 400], fill=(255, 250, 230, 110)), 50); im.paste(g, (0, 0), g)
    if dimv: d = dim(im, dimv)
    return ImageDraw.Draw(im)

def outside(im, tt, dimv=0.0):
    d = ImageDraw.Draw(im)
    for y in range(0, FLOOR):
        k = y / FLOOR; d.line([(0, y), (W, y)], fill=(int(176 + 60 * k), int(214 + 26 * k), int(240 + 8 * k)))
    d.rectangle([0, FLOOR - 20, W, H], fill=(196, 200, 204))
    d.ellipse([520, 60, 640, 180], fill=(255, 240, 180))
    if dimv: d = dim(im, dimv)
    return ImageDraw.Draw(im)

_BAND = Image.new("L", (W, H), 0); _qb = ImageDraw.Draw(_BAND)
for _y in range(930, 1100): _qb.line([(0, _y), (W, _y)], fill=int(175 * min(1, (_y - 930) / 45, (1100 - _y) / 45)))
def subband(im):
    im.paste(Image.composite(Image.new("RGB", (W, H), (30, 38, 50)), im, _BAND)); return ImageDraw.Draw(im)

def low_table(d, cx, y, w=300, pots=True, t=0.0):
    d.rounded_rectangle([cx - w / 2, y, cx + w / 2, y + 22], 8, fill=(250, 250, 246), outline=(190, 186, 176), width=3)
    for x in (cx - w / 2 + 20, cx + w / 2 - 30): d.rectangle([x, y + 22, x + 10, y + 120], fill=(180, 176, 168))
    if pots:
        for j in range(4):
            x = cx - w / 2 + 50 + j * (w - 100) / 3
            d.rounded_rectangle([x - 18, y - 34, x + 18, y], 6, fill=FLAGS[j])
            d.line([(x + 2, y - 30), (x + 10 + 4 * math.sin(t * 3 + j), y - 76)], fill=(150, 110, 70), width=5)

def sink(d, x, y):
    d.rounded_rectangle([x - 110, y, x + 110, y + 60], 20, fill=WHITE, outline=(170, 176, 186), width=4)
    d.rectangle([x - 10, y - 70, x + 10, y], fill=(170, 176, 186)); d.line([(x, y - 70), (x + 40, y - 70), (x + 40, y - 40)], fill=(170, 176, 186), width=10)
    d.rectangle([x - 8, y + 60, x + 8, FLOOR + 140], fill=(190, 194, 200))
    d.rounded_rectangle([x + 140, y - 20, x + 190, y + 60], 10, fill=(120, 200, 220))   # savon

def diploma(d, x, y, k, title="CAP AEPE"):
    if k <= 0: return
    w, h = 220 * k, 140 * k
    d.rounded_rectangle([x - w, y - h, x + w, y + h], 10, fill=(250, 244, 226), outline=(200, 180, 130), width=5)
    if k > 0.5:
        d.text((x, y - 50 * k), title, font=font(int(40 * k)), fill=INK, anchor="mm")
        d.line([(x - 120 * k, y + 10 * k), (x + 120 * k, y + 10 * k)], fill=(190, 170, 130), width=5); d.line([(x - 90 * k, y + 44 * k), (x + 90 * k, y + 44 * k)], fill=(190, 170, 130), width=5)
        d.ellipse([x + 110 * k, y + 60 * k, x + 160 * k, y + 110 * k], fill=(200, 60, 60))

def barrier(d, x, y, up=0.0, col=(220, 70, 60)):
    d.rectangle([x - 14, y - 150, x + 14, y + 110], fill=(236, 236, 240), outline=(150, 150, 160), width=3)
    ang = -math.pi / 2 * ease(up); L = 420
    for j in range(7):
        a0, a1 = j / 7, (j + 1) / 7
        p0 = (x + L * a0 * math.cos(ang), y - 100 + L * a0 * math.sin(ang)); p1 = (x + L * a1 * math.cos(ang), y - 100 + L * a1 * math.sin(ang))
        d.line([p0, p1], fill=col if j % 2 == 0 else WHITE, width=22)

def door(d, x, y, label, col, open_=0.0, s=1.0, hi=False):
    w, h = 90 * s, 190 * s
    if hi: d.rounded_rectangle([x - w - 16, y - h - 16, x + w + 16, y + h + 16], 18, fill=(255, 236, 150))
    d.rectangle([x - w, y - h, x + w, y + h], fill=(70, 60, 56))
    ww = 2 * w * (1 - 0.75 * ease(open_))
    d.rectangle([x - w, y - h, x - w + ww, y + h], fill=col, outline=(60, 50, 46), width=4)
    d.ellipse([x - w + ww - 26, y - 6, x - w + ww - 12, y + 8], fill=(240, 210, 120))
    d.text((x, y - h - 40 * s), label, font=font(int(30 * s)), fill=INK, anchor="mm")

def building(d, cx, base, label, col=(90, 150, 160), s=1.0):
    w = 420 * s
    d.rectangle([cx - w / 2, base - 360 * s, cx + w / 2, base], fill=(232, 230, 224))
    d.rectangle([cx - w / 2 - 14, base - 380 * s, cx + w / 2 + 14, base - 330 * s], fill=col)
    d.text((cx, base - 355 * s), label, font=font(int(30 * s)), fill=WHITE, anchor="mm")
    for r in range(2):
        for c in range(3): d.rectangle([cx - w / 2 + 40 * s + c * 130 * s, base - 300 * s + r * 110 * s, cx - w / 2 + 120 * s + c * 130 * s, base - 220 * s + r * 110 * s], fill=(176, 214, 236))
    d.rectangle([cx - 40 * s, base - 110 * s, cx + 40 * s, base], fill=(60, 80, 110))

def mairie(d, cx, base, s=1.0, flag=True):
    w = 440 * s
    d.rectangle([cx - w / 2, base - 300 * s, cx + w / 2, base], fill=(226, 218, 200))
    d.polygon([(cx - w / 2 - 20 * s, base - 300 * s), (cx, base - 400 * s), (cx + w / 2 + 20 * s, base - 300 * s)], fill=(206, 198, 182))
    d.rectangle([cx - w / 2 - 10 * s, base - 300 * s, cx + w / 2 + 10 * s, base - 250 * s], fill=(190, 182, 166))
    d.text((cx, base - 275 * s), "MAIRIE", font=font(int(38 * s)), fill=INK, anchor="mm")
    for j in range(4):
        x0 = cx - w / 2 + 40 * s + j * (w - 80 * s) / 3 - 18 * s
        d.rectangle([x0, base - 240 * s, x0 + 36 * s, base - 30 * s], fill=(240, 234, 220))
    d.rounded_rectangle([cx - 40 * s, base - 150 * s, cx + 40 * s, base - 30 * s], int(30 * s), fill=(90, 70, 56))
    d.rectangle([cx - w / 2 - 20 * s, base - 30 * s, cx + w / 2 + 20 * s, base], fill=(190, 182, 166))
    if flag:
        d.line([(cx, base - 400 * s), (cx, base - 490 * s)], fill=(80, 80, 90), width=max(2, int(4 * s)))
        wv = 4 * math.sin(E.NOW * 4) * s
        for j, col in enumerate(((40, 60, 140), (240, 240, 240), (200, 50, 60))):
            d.polygon([(cx + 2 + j * 22 * s, base - 490 * s + wv * j / 2), (cx + 2 + (j + 1) * 22 * s, base - 490 * s + wv * (j + 1) / 2),
                       (cx + 2 + (j + 1) * 22 * s, base - 450 * s + wv * (j + 1) / 2), (cx + 2 + j * 22 * s, base - 450 * s + wv * j / 2)], fill=col)

def slip(d, x, y, k, amount, label):
    if k <= 0: return
    w, h = 230 * k, 300 * k
    d.rounded_rectangle([x - w + 8, y - h + 10, x + w + 8, y + h + 10], 14, fill=(170, 160, 150))
    d.rounded_rectangle([x - w, y - h, x + w, y + h], 14, fill=PAPER)
    d.rectangle([x - w, y - h, x + w, y - h + 64 * k], fill=CAFB)
    if k > 0.5:
        d.text((x, y - h + 32 * k), "BULLETIN DE PAIE", font=font(int(26 * k)), fill=WHITE, anchor="mm")
        for j in range(3): d.line([(x - w + 30, y - h + (110 + j * 44) * k), (x + w - 60 - 30 * (j % 2), y - h + (110 + j * 44) * k)], fill=(196, 200, 210), width=6)
        d.text((x, y + 80 * k), label, font=font(int(22 * k)), fill=(110, 116, 130), anchor="mm")
        d.text((x, y + 160 * k), amount, font=font(int(60 * k)), fill=(40, 130, 90), anchor="mm")

def coin(d, x, y, r=26):
    d.ellipse([x - r, y - r, x + r, y + r], fill=(240, 196, 70), outline=(190, 140, 40), width=4); d.text((x, y), "€", font=font(int(r * 1.1)), fill=(150, 100, 30), anchor="mm")

def scene_raw(V, name, im, lt, dur, tt, s0):
    s, T = V.sfx, V.T
    d = ImageDraw.Draw(im)
    # ---------- clip 0 ----------
    if name == "hook":   # « Tu peux travailler dans une école maternelle sans aucun diplôme. »
        d = classe(im, tt, 0.0); V.hook_sounds()
        low_table(d, 250, 780, 320, True, tt)
        kid(d, 160, FLOOR + 190, 0, 220, look=0.3); kid(d, 320, FLOOR + 200, 1, 210, look=-0.2)
        awa(d, 560, FLOOR + 170, 470, "dot", "smile", -0.4)
        a = tt - T(0, "diplôme.")
        if a > 0:
            tag(im, "DIPLÔME", 360, 470, a, WHITE, INK, 44, -4); E.cross(ImageDraw.Draw(im), 360, 470, 90, (a - 0.15) / 0.3); s("buzzer", T(0, "diplôme.") + 0.15)
        tag(im, "MATERNELLE", 240, 150, tt - T(0, "maternelle"), GOLD, INK, 36, -3); s("pop", T(0, "maternelle"))
    elif name == "paid":   # « Et c'est la mairie qui te paie. »
        d = outside(im, tt); mairie(d, 300, FLOOR + 60, 1.0)
        awa(d, 600, FLOOR + 170, 430, "happy", "smile", -0.5)
        a = tt - T(0, "paie.")
        for j in range(4):
            e = a - j * 0.12
            if e > 0:
                k = ease(min(1, e / 0.45)); coin(d, 380 + 200 * k, 560 - 160 * math.sin(math.pi * k) + j * 10); s("coin", T(0, "paie.") + j * 0.12, key=("c", j))
        tag(im, "PAYÉE PAR LA MAIRIE", 360, 150, tt - T(0, "mairie"), MINT, WHITE, 34, -2)
    # ---------- clip 1 ----------
    elif name == "job":   # « Le métier, c'est Atsem : »
        d = classe(im, tt, 0.05); low_table(d, 220, 800, 300, True, tt); kid(d, 220, FLOOR + 200, 2, 220)
        awa(d, 520, FLOOR + 170, 460, "happy", "smile", -0.3)
        E.slam_text(im, "ATSEM", 360, 470, tt - T(1, "atsem"), 110, GOLD, -3); s("slam", T(1, "atsem"))
    elif name == "acro":   # « agent territorial spécialisé des écoles maternelles. »
        d = classe(im, tt, 0.15); awa(d, 560, FLOOR + 170, 440, "dot", "smile", -0.4)
        for j, (w, kw) in enumerate((("AGENT", "agent"), ("TERRITORIAL", "territorial"), ("SPÉCIALISÉ DES", "spécialisé"), ("ÉCOLES MATERNELLES", "maternelles."))):
            tag(im, w, 300, 250 + j * 110, tt - T(1, kw), FLAGS[j], WHITE if j != 1 else INK, 36, (-2, 2, -2, 2)[j]); s("ui_tick", T(1, kw), key=("a", j))
    # ---------- clip 2 ----------
    elif name == "act":   # « Tu prépares les activités, »
        d = classe(im, tt, 0.0); low_table(d, 300, 760, 440, True, tt)
        awa(d, 560, FLOOR + 170, 460, "dot", "smile", -0.5)
        tag(im, "PRÉPARER LES ACTIVITÉS", 360, 520, tt - T(2, "activités,"), GOLD, INK, 32, -2); s("clink", T(2, "activités,"))
    elif name == "hyg":   # « tu veilles à l'hygiène des petits, »
        d = classe(im, tt, 0.0, board=False); sink(d, 260, 640)
        kid(d, 260, FLOOR + 200, 3, 220, look=0.2); awa(d, 520, FLOOR + 170, 450, "dot", "smile", -0.5)
        for j in range(5):
            e = (lt * 1.4 + j * 0.2) % 1.0; d.ellipse([230 + j * 18, 600 - 120 * e, 248 + j * 18, 618 - 120 * e], outline=(150, 200, 230), width=3)
        tag(im, "HYGIÈNE DES ENFANTS", 360, 170, tt - T(2, "l'hygiène"), MINT, WHITE, 34, -3); s("water", T(2, "l'hygiène"))
    elif name == "mat":   # « tu entretiens le matériel. »
        d = classe(im, tt, 0.0); low_table(d, 280, 760, 420, True, tt)
        awa(d, 560, FLOOR + 170, 450, "dot", "flat", -0.5)
        x = 200 + 160 * (0.5 + 0.5 * math.sin(lt * 7)); d.rounded_rectangle([x - 40, 730, x + 40, 756], 8, fill=(120, 200, 220))
        tag(im, "ENTRETIEN DU MATÉRIEL", 360, 520, tt - T(2, "matériel."), CAFB, WHITE, 32, 2); s("swoosh", T(2, "matériel."))
    elif name == "teach":   # « Tu aides l'enseignant toute la journée. »
        d = classe(im, tt, 0.0)
        prof(d, 140, FLOOR + 170, 470, "dot", "smile", 0.5); awa(d, 600, FLOOR + 170, 450, "happy", "smile", -0.5)
        kid(d, 300, FLOOR + 200, 0, 210, look=-0.3); kid(d, 430, FLOOR + 200, 2, 220, look=0.3)
        tag(im, "AVEC L'ENSEIGNANT", 360, 470, tt - T(2, "l'enseignant"), WHITE, INK, 34, -2); s("pop", T(2, "l'enseignant"))
    # ---------- clip 3 ----------
    elif name == "cap":   # « Pour le concours externe, il faut normalement le CAP Accompagnant éducatif petite enfance. »
        d = outside(im, tt)
        barrier(d, 470, 780, 0.0)
        diploma(d, 250, 640, 0.75 * back((tt - T(3, "cap")) / 0.3)); s("swoosh", T(3, "cap"))
        tag(im, "CONCOURS EXTERNE", 360, 180, tt - T(3, "externe,"), CAFB, WHITE, 36, -3); s("ui_tick", T(3, "externe,"))
        tag(im, "ACCOMPAGNANT ÉDUCATIF PETITE ENFANCE", 360, 300, tt - T(3, "accompagnant"), WHITE, INK, 22, 2)
    # ---------- clip 4 ----------
    elif name == "three":   # « Mais si tu as au moins trois enfants, »
        d = outside(im, tt)
        up = ease((tt - T(4, "enfants,")) / 0.6) if tt > T(4, "enfants,") else 0
        barrier(d, 560, 780, up)
        person(d, 200, FLOOR + 170, 440, "dad", "happy", "smile", 0.5, "short", (30, 22, 18))
        for j in range(3):
            a = tt - T(4, "trois") - j * 0.12
            if a > 0: kid(d, 290 + j * 80, FLOOR + 190 + 40 * (1 - ease(min(1, a / 0.3))), j, 200 - j * 10); s("pop", T(4, "trois") + j * 0.12, key=("k", j))
        tag(im, "3 ENFANTS", 360, 200, tt - T(4, "trois"), MINT, WHITE, 40, -3)
        if up > 0: s("creak", T(4, "enfants,"))
    elif name == "sport":   # « ou si tu es sportif de haut niveau, tu es dispensé du diplôme. »
        d = outside(im, tt); barrier(d, 560, 780, 1.0)
        person(d, 330, FLOOR + 170, 460, "sport", "happy", "smile", 0.3, "short", (40, 28, 22))
        d.line([(305, 640), (330, 720), (355, 640)], fill=(200, 60, 60), width=8); d.ellipse([308, 710, 352, 754], fill=(240, 196, 70), outline=(190, 140, 40), width=4)
        tag(im, "SPORTIF DE HAUT NIVEAU", 360, 180, tt - T(4, "sportif"), CAFB, WHITE, 32, -2); s("sparkle", T(4, "sportif"))
        E.slam_text(im, "DISPENSÉ", 360, 330, tt - T(4, "dispensé"), 72, GOLD, 3); s("stamp", T(4, "dispensé"))
    # ---------- clip 5 ----------
    elif name == "cpf":   # « Sinon, le CAP peut se préparer adulte, et ton CPF peut aider à le financer. »
        d = classe(im, tt, 0.1, board=False)
        diploma(d, 250, 600, 0.65 * back((tt - T(5, "cap")) / 0.3)); s("swoosh", T(5, "cap"))
        tag(im, "EN ADULTE", 250, 420, tt - T(5, "adulte,"), WHITE, INK, 32, -3)
        a = tt - T(5, "cpf")
        if a > 0:
            k = back(min(1, a / 0.3)); cx, cy = 520, 330
            d.rounded_rectangle([cx - 130 * k, cy - 80 * k, cx + 130 * k, cy + 80 * k], int(16 * k), fill=CAFB)
            d.rectangle([cx - 100 * k, cy - 40 * k, cx - 50 * k, cy], fill=(240, 196, 70))
            if k > 0.6: d.text((cx + 40 * k, cy + 40 * k), "CPF", font=font(int(44 * k)), fill=WHITE, anchor="mm")
            s("card_tap", T(5, "cpf"))
        tag(im, "PEUT AIDER À FINANCER", 520, 470, tt - T(5, "financer."), MINT, WHITE, 28, 2)
    # ---------- clip 6 ----------
    elif name in ("doors", "internal", "third", "nodip"):
        d = classe(im, tt, 0.1, board=False)
        hi = {"internal": 1, "third": 2}.get(name, -1)
        for j, (lab, col) in enumerate((("EXTERNE", (150, 150, 160)), ("INTERNE", (90, 150, 210)), ("3E CONCOURS", (90, 170, 120)))):
            a = tt - T(6, "portes.") if name == "doors" else 9
            k = 1.0 if (name != "doors" or j == 0) else ease(min(1, max(0, (a - (j - 1) * 0.15) / 0.3)))
            if k > 0: door(d, 130 + j * 230, 560, lab, col, (lt / 0.5 if j == hi else 0), 0.85 * k, j == hi)
        if name == "doors": s("door", T(6, "portes."))
        if name == "internal":
            s("door", s0 + 0.05); tag(im, "DÉJÀ AGENT PUBLIC", 360, 860, tt - T(6, "public"), CAFB, WHITE, 30, -2)
        if name == "third":
            s("door", s0 + 0.05); tag(im, "4 ANS D'EXPÉRIENCE", 460, 860, tt - T(6, "quatre"), MINT, WHITE, 30, 2)
        if name == "nodip":
            E.slam_text(im, "SANS DIPLÔME", 360, 200, tt - T(6, "aucun"), 66, GOLD, -3); s("slam", T(6, "aucun"))
    # ---------- clip 7 ----------
    elif name == "split":   # « Et depuis 2025, pour cinq ans, la majorité des places va au concours interne. »
        d = classe(im, tt, 0.15, board=False)
        tag(im, "DEPUIS 2025", 360, 150, tt - T(7, "2025,"), WHITE, INK, 38, -3); s("ui_tick", T(7, "2025,"))
        tag(im, "POUR 5 ANS", 360, 240, tt - T(7, "cinq"), CORAL, WHITE, 30, 2)
        a = tt - T(7, "majorité")
        for j, (lab, v, col) in enumerate((("INTERNE", 0.60, (90, 150, 210)), ("EXTERNE", 0.30, (150, 150, 160)), ("3E", 0.10, (90, 170, 120)))):
            e = ease(max(0, min(1, (a - j * 0.2) / 0.5))); x = 170 + j * 190; top = 800 - 460 * v * e
            d.rounded_rectangle([x - 70, top, x + 70, 800], 12, fill=col)
            d.text((x, 840), lab, font=font(30), fill=INK, anchor="mm")
            if e > 0.6: d.text((x, top - 34), ("60 %+", "30 % MAX", "5-10 %")[j], font=font(32), fill=INK, anchor="mm")
            if e > 0: s("ui_tick", T(7, "majorité") + j * 0.2, key=("b", j))
    # ---------- clip 8 ----------
    elif name == "cdg":   # « C'est le centre de gestion de ton département qui organise le concours. »
        d = outside(im, tt)
        building(d, 330, FLOOR + 60, "CENTRE DE GESTION", (90, 150, 160), 1.1 * min(1, back((lt - 0.02) / 0.3)) if lt < 0.4 else 1.1); s("swoosh", s0)
        tag(im, "TON DÉPARTEMENT", 360, 150, tt - T(8, "département"), GOLD, INK, 34, -3); s("ui_tick", T(8, "département"))
    # ---------- clip 9 ----------
    elif name == "warn":   # « Attention : réussir, ce n'est pas être embauché. »
        d = outside(im, tt, 0.05)
        awa(d, 360, FLOOR + 170, 470, "happy", "big", 0)
        tag(im, "ATTENTION", 360, 140, lt - 0.05, CORAL, WHITE, 40, -3); s("sting", s0 + 0.05)
        tag(im, "ADMIS", 200, 300, tt - T(9, "réussir,"), MINT, WHITE, 36, -3)
        e = tt - T(9, "embauché.")
        if e > 0: tag(im, "EMBAUCHÉ", 520, 300, e, (120, 124, 140), WHITE, 34, 3); E.cross(ImageDraw.Draw(im), 520, 300, 80, (e - 0.2) / 0.3); s("buzzer", T(9, "embauché.") + 0.2)
    elif name == "list":   # « Tu es inscrit sur une liste, »
        d = outside(im, tt, 0.05)
        k = back(min(1, (lt - 0.02) / 0.3))
        if k > 0.1:
            d.rounded_rectangle([150 - 10, 250, 470, 820], 14, fill=WHITE, outline=(150, 156, 164), width=4)
            d.rectangle([140, 250, 470, 310], fill=(90, 150, 160)); d.text((305, 280), "LISTE D'APTITUDE", font=font(26), fill=WHITE, anchor="mm")
            for j in range(9):
                y = 350 + j * 50; d.rounded_rectangle([180, y, 430 - (j % 3) * 40, y + 20], 6, fill=(240, 196, 70) if j == 5 else (210, 214, 222))
        awa(d, 590, FLOOR + 170, 430, "dot", "smile", -0.5); s("paper", s0 + 0.05)
    elif name == "towns":   # « et c'est à toi de démarcher les communes. »
        d = outside(im, tt)
        mairie(d, 160, FLOOR - 40, 0.55); mairie(d, 560, FLOOR - 40, 0.55)
        x = 200 + 300 * ease(min(1, lt / max(0.6, dur)))
        awa(d, x, FLOOR + 170, 420, "dot", "smile", 0.6); s("steps", s0 + 0.1)
        E.slam_text(im, "À TOI DE CHERCHER", 360, 160, tt - T(9, "démarcher"), 56, GOLD, -3); s("slam", T(9, "démarcher"))
    # ---------- clip 10 ----------
    elif name == "salary":   # « Au début, tu es payé au niveau du SMIC : environ 1 897 euros brut par mois. »
        d = classe(im, tt, 0.05, board=False)
        awa(d, 170, FLOOR + 170, 440, "happy", "smile", 0.5)
        slip(d, 470, 520, 0.85 * back((lt - 0.05) / 0.3), "1 897 € BRUT", "ENVIRON · PAR MOIS"); s("swoosh", s0 + 0.05)
        tag(im, "AU NIVEAU DU SMIC", 470, 150, tt - T(10, "smic"), GOLD, INK, 32, -3); s("sparkle", T(10, "smic"))
        if tt > T(10, "brut"): s("cash", T(10, "brut"))
    # ---------- clip 11 ----------
    elif name == "share":   # « Envoie ça à quelqu'un qui adore les enfants »
        d = classe(im, tt, 0.1)
        x0, y0, x1, y1 = P.phone(d, 220, 580, 0.7, (40, 60, 90))
        d.rounded_rectangle([x0 + 14, y0 + 40, x1 - 14, y0 + 110], 16, fill=GOLD); d.text(((x0 + x1) / 2, y0 + 75), "pour toi", font=font(26), fill=INK, anchor="mm")
        pressed = lt > 0.35
        d.rounded_rectangle([x0 + 30, y1 - 110, x1 - 30, y1 - 40], 30, fill=(120, 120, 130) if pressed else CAFB)
        d.text(((x0 + x1) / 2, y1 - 75), "ENVOYÉ" if pressed else "ENVOYER", font=font(26), fill=WHITE, anchor="mm")
        if pressed: s("click", s0 + 0.35)
        awa(d, 560, FLOOR + 170, 420, "happy", "smile", -0.5)
        E.slam_text(im, "ENVOIE ÇA", 360, 180, lt - 0.02, 72, GOLD, -4); s("slam", s0)
        tag(im, "À QUI ADORE LES ENFANTS", 360, 290, tt - T(11, "enfants"), WHITE, INK, 28, 2)
    else:   # loop : « mais pense qu'il n'a pas le niveau. » → retour dans la classe du hook, le mot « NIVEAU » est barré
        d = classe(im, tt, 0.0)
        low_table(d, 250, 780, 320, True, tt)
        kid(d, 160, FLOOR + 190, 0, 220, look=0.3); kid(d, 320, FLOOR + 200, 1, 210, look=-0.2)
        awa(d, 560, FLOOR + 170, 470, "happy", "smile", -0.4)
        e = tt - T(11, "niveau.")
        tag(im, "PAS LE NIVEAU ?", 360, 470, lt - 0.05, WHITE, INK, 40, -3)
        if e > 0: E.cross(ImageDraw.Draw(im), 360, 470, 120, (e - 0.1) / 0.3); s("buzzer", T(11, "niveau.") + 0.1)
    return im

def grade_light(im):   # D-019
    im = ImageEnhance.Brightness(im).enhance(1.06)
    im = ImageEnhance.Color(im).enhance(0.97)
    return ImageEnhance.Contrast(im).enhance(1.05)

def scene(V, name, im, lt, dur, tt, s0):
    im = scene_raw(V, name, im, lt, dur, tt, s0); subband(im)
    return grade_light(im)

V = RB.Video("audio_X28", PLAN_DEF, KEYW, scene, hold=HOLD, end=1.3, bpm=88)
V.recut = False
V.light = True; V.hook_style = "freeze"
_K = {"paid": "street", "cap": "street", "three": "street", "sport": "street", "cdg": "street", "warn": "street", "list": "street", "towns": "street"}
V.bed = [(p[0], p[3], _K.get(p[1], "ecole")) for p in V.PLANS]; V.bed_gain = 0.42          # D-020 : classe / dehors
V.score = [(0.0, V.TOTAL, 0.8)]; V.score_kind = "bright"; V.score_gain = 0.22
if __name__ == "__main__":
    V.render(sys.argv[1])
