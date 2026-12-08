"""EXPLIQUÉ n° 23 au format REC : « Pas le bac ? Le métier où on te paie pendant que tu apprends » (assistant dentaire, 08/12/2026).
Voix Kev (audio_X27, 11 clips, 1 189 crédits validés). Personnage inventé (Lina, apprentie).
Sources (légende seulement) : RNCP 38144 ; arrêté du 8 juin 2018 ; Code du travail L6211-1 ; SMIC au 01/12/2026 (bulletin à 815 €, maj du 08/12) ; CCN cabinets dentaires (IDCC 1619), accord du 12/02/2026.
Style : D-016, D-017, D-019 (lumineux, hook « iris »), D-020 (ambiance de cabinet). Tout est dessiné par code (D-001).
Usage : python3 render_R23.py SORTIE.mp4
"""
import math, sys, random
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
from render_R14 import *          # helpers R09/R10/R11/R14
import render_R09 as R9
from render_R18 import spot

R9.SUITS["lina"] = (62, 150, 160); R9.SKINS["lina"] = (186, 132, 98)
R9.SUITS["dent"] = (226, 230, 236); R9.SKINS["dent"] = (232, 196, 166)
R9.SUITS["pat"] = (214, 170, 70); R9.SKINS["pat"] = (204, 160, 124)

KEYW = {"bac", "d'argent", "école", "paie", "apprends", "assistant", "dentaire", "cabinet", "dentiste", "dix-huit", "mois", "alternance",
        "cours", "gratuite", "payé", "802", "euros", "brut", "l'âge", "vingt-six", "smic", "instruments", "stériliser", "aspirer",
        "accueillir", "rendez-vous", "attention", "soins", "soignes", "titre", "niveau", "d'urgence", "obligatoire", "112",
        "convention", "france", "travail", "appelle", "voie", "métier", "commentaire", "abonne-toi"}
HOLD = {k: 0.22 for k in range(11)}

PLAN_DEF = [(0, None, 1, "hook"), (0, "existe", 1, "paid"),
            (1, None, 1, "job"), (1, "travailles", 1, "cabinet"),
            (2, None, 1, "months"), (2, "plupart", 1, "split"),
            (3, None, 1, "free"),
            (4, None, 1, "paid2"), (4, "dix-huit", 1, "slip"), (4, "monte", 1, "age"),
            (5, None, 1, "tools"), (5, "aspirer", 1, "suction"), (5, "accueillir", 1, "desk"),
            (6, None, 1, "careful"), (6, "Toi,", 1, "assist"),
            (7, None, 1, "title"), (7, "obligatoire", 1, "mandatory"),
            (8, None, 1, "salary"),
            (9, None, 1, "search"), (9, "appelle", 1, "call"),
            (10, None, 1, "share"), (10, "toi,", 1, "askyou"), (10, "Dis-le", 1, "comment"), (10, "abonne", 1, "loop")]

def lina(d, x, feet, h=440, eyes="dot", mouth="smile", look=0.0, **kw):
    return person(d, x, feet, h, "lina", eyes, mouth, look, "bob", (36, 24, 20), **kw)
def dent(d, x, feet, h=450, eyes="dot", mouth="smile", look=0.0, **kw):
    return person(d, x, feet, h, "dent", eyes, mouth, look, "short", (110, 110, 116), glasses=True, **kw)

def dim(im, a):
    im.paste(Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), a)); return ImageDraw.Draw(im)

def big_num(im, txt, x, y, a, size=110, col=GOLD):
    if a < 0: return
    d = ImageDraw.Draw(im); k = back(a / 0.25) if a < 0.25 else 1.0
    if k > 0.1: d.text((x + 5, y + 7), txt, font=font(int(size * k)), fill=(0, 0, 0), anchor="mm"); d.text((x, y), txt, font=font(int(size * k)), fill=col, anchor="mm", stroke_width=5, stroke_fill=(12, 10, 16))

# ---------- décors (clairs, D-019) ----------
def cabinet(im, tt, dimv=0.0):
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, H], fill=(206, 222, 230))
    d.rectangle([0, FLOOR - 20, W, H], fill=(170, 182, 190))
    d.rectangle([450, 120, 680, 400], fill=(236, 246, 252)); d.rectangle([450, 120, 680, 400], outline=(150, 166, 176), width=10); d.line([(565, 120), (565, 400)], fill=(150, 166, 176), width=6)
    for j in range(3): d.rounded_rectangle([30 + j * 120, 480, 140 + j * 120, 640], 8, fill=(236, 240, 244), outline=(176, 186, 194), width=3)
    d.rectangle([20, 640, 400, 660], fill=(150, 160, 168))
    g = E.glow_layer(lambda q: q.rectangle([450, 120, 680, 400], fill=(255, 255, 255, 90)), 40); im.paste(g, (0, 0), g)
    if dimv: d = dim(im, dimv)
    return ImageDraw.Draw(im)

_BAND = Image.new("L", (W, H), 0); _qb = ImageDraw.Draw(_BAND)
for _y in range(930, 1100): _qb.line([(0, _y), (W, _y)], fill=int(175 * min(1, (_y - 930) / 45, (1100 - _y) / 45)))
def subband(im):   # bande sombre douce sous les sous-titres (lisibilité sur fond clair)
    im.paste(Image.composite(Image.new("RGB", (W, H), (30, 38, 50)), im, _BAND))
    return ImageDraw.Draw(im)

def lamp(im, d, x, y, on=1.0):
    d.line([(x + 140, 0), (x + 140, y - 120), (x + 40, y - 40)], fill=(150, 156, 164), width=12)
    d.rounded_rectangle([x - 70, y - 40, x + 70, y + 20], 20, fill=(236, 238, 242), outline=(140, 146, 156), width=4)
    if on > 0:
        d.rounded_rectangle([x - 54, y + 2, x + 54, y + 16], 6, fill=(255, 250, 220))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); q = ImageDraw.Draw(lay)
        q.polygon([(x - 54, y + 16), (x + 54, y + 16), (x + 190, y + 520), (x - 190, y + 520)], fill=(255, 246, 210, int(70 * on)))
        im.paste(Image.alpha_composite(im.convert("RGBA"), lay.filter(ImageFilter.GaussianBlur(20))).convert("RGB"))
    return ImageDraw.Draw(im)

def chair(d, x=330, y=760, patient=True, mouth="o"):
    d.rectangle([x - 20, y + 40, x + 20, FLOOR + 120], fill=(150, 156, 164)); d.ellipse([x - 120, FLOOR + 100, x + 120, FLOOR + 140], fill=(140, 146, 154))
    d.polygon([(x - 230, y - 150), (x - 170, y - 180), (x + 60, y - 20), (x + 260, y - 10), (x + 260, y + 50), (x + 40, y + 50)], fill=(46, 150, 140))
    if patient:
        d.rounded_rectangle([x + 40, y - 60, x + 270, y - 6], 26, fill=(50, 60, 96))   # jambes
        d.polygon([(x - 160, y - 210), (x - 100, y - 236), (x + 70, y - 70), (x + 10, y - 30)], fill=R9.SUITS["pat"])   # buste
        hx, hy, r = x - 170, y - 250, 46
        d.ellipse([hx - r, hy - r, hx + r, hy + r], fill=R9.SKINS["pat"]); d.chord([hx - r, hy - r - 6, hx + r, hy + 10], 180, 360, fill=(60, 40, 30))
        d.ellipse([hx - 20, hy - 6, hx - 8, hy + 6], fill=INK); d.ellipse([hx + 10, hy - 6, hx + 22, hy + 6], fill=INK)
        if mouth == "o": d.ellipse([hx - 12, hy + 16, hx + 14, hy + 36], fill=(110, 30, 34))
        else: d.arc([hx - 16, hy + 12, hx + 16, hy + 30], 20, 160, fill=(120, 60, 56), width=4)
        return hx, hy

def tray(d, x, y, s=1.0):
    d.rectangle([x - 6, y, x + 6, y + 240 * s], fill=(150, 156, 164))
    d.rounded_rectangle([x - 110 * s, y - 16 * s, x + 110 * s, y + 6 * s], 6, fill=(220, 224, 230), outline=(150, 156, 164), width=3)
    for j in range(5): d.line([(x - 80 * s + j * 40 * s, y - 10 * s), (x - 70 * s + j * 40 * s, y - 50 * s)], fill=(120, 126, 136), width=max(3, int(5 * s)))

def autoclave(d, x, y, s=1.0, on=False):
    w, h = 150 * s, 110 * s
    d.rounded_rectangle([x - w, y - h, x + w, y + h], int(16 * s), fill=(236, 238, 242), outline=(150, 156, 164), width=4)
    d.ellipse([x - w + 24 * s, y - 80 * s, x - w + 184 * s, y + 80 * s], fill=(60, 66, 76))
    d.rectangle([x + 60 * s, y - 50 * s, x + 120 * s, y - 20 * s], fill=(80, 200, 140) if on else (90, 96, 106))
    for j in range(3): d.ellipse([x + 80 * s, y + j * 26 * s, x + 96 * s, y + 16 * s + j * 26 * s], fill=(150, 156, 164))

def slip(d, x, y, k, amount, label="SALAIRE APPRENTI"):
    if k <= 0: return
    w, h = 230 * k, 300 * k
    d.rounded_rectangle([x - w + 8, y - h + 10, x + w + 8, y + h + 10], 14, fill=(150, 160, 170))
    d.rounded_rectangle([x - w, y - h, x + w, y + h], 14, fill=PAPER)
    d.rectangle([x - w, y - h, x + w, y - h + 64 * k], fill=CAFB)
    if k > 0.5:
        d.text((x, y - h + 32 * k), "BULLETIN DE PAIE", font=font(int(26 * k)), fill=WHITE, anchor="mm")
        for j in range(3): d.line([(x - w + 30, y - h + (110 + j * 44) * k), (x + w - 60 - 30 * (j % 2), y - h + (110 + j * 44) * k)], fill=(196, 200, 210), width=6)
        d.text((x, y + 80 * k), label, font=font(int(22 * k)), fill=(110, 116, 130), anchor="mm")
        d.text((x, y + 160 * k), amount, font=font(int(64 * k)), fill=(40, 130, 90), anchor="mm")

def school(d, x, y, s=1.0):
    d.rectangle([x - 130 * s, y - 80 * s, x + 130 * s, y + 90 * s], fill=(236, 226, 206)); d.polygon([(x - 150 * s, y - 80 * s), (x + 150 * s, y - 80 * s), (x, y - 170 * s)], fill=(200, 80, 70))
    for j in range(3): d.rectangle([x - 100 * s + j * 75 * s, y - 40 * s, x - 60 * s + j * 75 * s, y], fill=(110, 150, 190))
    d.rectangle([x - 22 * s, y + 20 * s, x + 22 * s, y + 90 * s], fill=(120, 84, 60))

def scroll(d, x, y, k, title="TITRE"):
    if k <= 0: return
    w, h = 220 * k, 140 * k
    d.rounded_rectangle([x - w, y - h, x + w, y + h], 10, fill=(240, 228, 196)); d.ellipse([x - w - 24 * k, y - h, x - w + 24 * k, y + h], fill=(220, 204, 166)); d.ellipse([x + w - 24 * k, y - h, x + w + 24 * k, y + h], fill=(220, 204, 166))
    if k > 0.5:
        d.text((x, y - 50 * k), title, font=font(int(34 * k)), fill=INK, anchor="mm")
        d.line([(x - 120 * k, y + 10 * k), (x + 120 * k, y + 10 * k)], fill=(170, 150, 120), width=5); d.line([(x - 90 * k, y + 44 * k), (x + 90 * k, y + 44 * k)], fill=(170, 150, 120), width=5)
        d.ellipse([x + 100 * k, y + 60 * k, x + 150 * k, y + 110 * k], fill=(200, 60, 60))

def firstaid(d, x, y, s=1.0):
    d.rounded_rectangle([x - 50 * s, y - 120 * s, x + 50 * s, y - 90 * s], 10, outline=(40, 40, 46), width=int(10 * s))
    d.rounded_rectangle([x - 150 * s, y - 100 * s, x + 150 * s, y + 100 * s], int(18 * s), fill=(200, 60, 60))
    d.rectangle([x - 22 * s, y - 70 * s, x + 22 * s, y + 70 * s], fill=WHITE); d.rectangle([x - 70 * s, y - 22 * s, x + 70 * s, y + 22 * s], fill=WHITE)

def desk(d, y=760):
    d.rounded_rectangle([60, y, 660, y + 40], 10, fill=(236, 232, 224)); d.rectangle([80, y + 36, 640, H], fill=(196, 190, 180))
    d.rounded_rectangle([420, y - 190, 620, y - 50], 10, fill=(40, 44, 56)); d.rectangle([505, y - 50, 535, y], fill=(120, 126, 136))
    d.rounded_rectangle([432, y - 178, 608, y - 62], 6, fill=(220, 236, 248))

def scene_raw(V, name, im, lt, dur, tt, s0):
    s, T = V.sfx, V.T
    d = ImageDraw.Draw(im)
    # ---------- clip 0 ----------
    if name == "hook":   # « Pas le bac, pas d'argent pour une école ? »
        d = cabinet(im, tt, 0.15); V.hook_sounds()
        lina(d, 360, FLOOR + 170, 470, "dot", "flat", 0)
        d = lamp(im, d, 360, 230, min(1.0, lt / 0.3))
        a = tt - T(0, "bac")
        if a > 0:
            tag(im, "BAC", 200, 420, a, WHITE, INK, 44, -4); E.cross(ImageDraw.Draw(im), 200, 420, 70, (a - 0.15) / 0.3); s("buzzer", T(0, "bac") + 0.15)
        b = tt - T(0, "d'argent")
        if b > 0:
            tag(im, "PAS D'ARGENT", 520, 520, b, CORAL, WHITE, 36, 3); s("ui_tick", T(0, "d'argent"))
    elif name == "paid":   # « Il existe un métier où on te paie pendant que tu apprends. »
        d = cabinet(im, tt, 0.0)
        lina(d, 200, FLOOR + 170, 440, "happy", "smile", 0.5)
        slip(d, 480, 520, 0.85 * back((tt - T(0, "paie")) / 0.3), "PAYÉ"); s("swoosh", T(0, "paie"))
        tag(im, "TU APPRENDS", 500, 150, tt - T(0, "apprends"), MINT, WHITE, 38, -3); s("sparkle", T(0, "apprends"))
    # ---------- clip 1 ----------
    elif name == "job":   # « Assistant dentaire. »
        d = cabinet(im, tt, 0.0); chair(d, 380, 760); d = lamp(im, d, 260, 330)
        lina(d, 600, FLOOR + 170, 440, "dot", "smile", -0.5)
        E.slam_text(im, "ASSISTANT DENTAIRE", 360, 170, lt - 0.05, 54, GOLD, -3); s("slam", s0 + 0.05)
    elif name == "cabinet":   # « Tu travailles au cabinet, juste à côté du dentiste. »
        d = cabinet(im, tt, 0.0); chair(d, 360, 780); d = lamp(im, d, 220, 330)
        dent(d, 120, FLOOR + 170, 460, "dot", "smile", 0.5); lina(d, 610, FLOOR + 170, 440, "happy", "smile", -0.5)
        tag(im, "À CÔTÉ DU DENTISTE", 360, 150, tt - T(1, "dentiste"), WHITE, INK, 34, -2); s("ui_tick", T(1, "dentiste"))
    # ---------- clip 2 ----------
    elif name == "months":   # « La formation dure dix-huit mois, en alternance »
        d = cabinet(im, tt, 0.05)
        big_num(im, "18", 360, 330, tt - T(2, "dix-huit"), 190, GOLD); s("stamp", T(2, "dix-huit"))
        tag(im, "MOIS", 360, 470, tt - T(2, "mois"), WHITE, INK, 44, -3)
        tag(im, "EN ALTERNANCE", 360, 580, tt - T(2, "alternance"), CAFB, WHITE, 38, 3); s("pop", T(2, "alternance"))
        lina(ImageDraw.Draw(im), 600, FLOOR + 200, 380, "dot", "smile", -0.4)
    elif name == "split":   # « la plupart du temps au cabinet, le reste en cours. »
        d = cabinet(im, tt, 0.05)
        a = ease((lt - 0.05) / 0.5)
        d.rounded_rectangle([60, 240, 660, 330], 20, fill=(236, 240, 244), outline=(150, 156, 164), width=4)
        d.rounded_rectangle([66, 246, 66 + 460 * a, 324], 16, fill=(46, 150, 140))
        if tt > T(2, "reste"): d.rounded_rectangle([526, 246, 654, 324], 16, fill=GOLD)
        tag(im, "CABINET", 260, 190, tt - T(2, "cabinet"), (46, 150, 140), WHITE, 34, -2); s("pop", T(2, "cabinet"))
        tag(im, "COURS", 590, 190, tt - T(2, "cours"), GOLD, INK, 34, 2); s("pop", T(2, "cours"))
        chair(d, 250, 800, False); school(d, 560, 640, 0.8)
    # ---------- clip 3 ----------
    elif name == "free":   # « Et tu ne paies pas l'école : en apprentissage, la formation est gratuite pour toi. »
        d = cabinet(im, tt, 0.05)
        school(d, 360, 420, 1.2)
        e = tt - T(3, "l'école")
        if e > 0: tag(im, "FRAIS D'ÉCOLE", 360, 200, e, (120, 124, 140), WHITE, 36, -3); E.cross(ImageDraw.Draw(im), 360, 200, 90, (e - 0.2) / 0.3); s("buzzer", T(3, "l'école") + 0.2)
        E.slam_text(im, "GRATUIT", 360, 640, tt - T(3, "gratuite"), 80, MINT, -3); s("slam", T(3, "gratuite"))
        lina(ImageDraw.Draw(im), 600, FLOOR + 200, 360, "happy", "big", -0.4)
    # ---------- clip 4 ----------
    elif name == "paid2":   # « Mieux : tu es payé. »
        d = cabinet(im, tt, 0.0)
        lina(d, 360, FLOOR + 170, 460, "happy", "big", 0)
        for j in range(5):
            e = lt - 0.3 - j * 0.1
            if e > 0: P.banknote(d, 120 + j * 120, 200 + 40 * (1 - ease(e / 0.3)) + (j % 2) * 30, 0.5, "", (120, 190, 140), 0); s("cash", s0 + 0.3, key="cash")
        tag(im, "TU ES PAYÉ", 360, 120, tt - T(4, "payé"), GOLD, INK, 40, -3)
    elif name == "slip":   # « À dix-huit ans, en première année, c'est au moins 802 euros brut par mois. »
        d = cabinet(im, tt, 0.1)
        slip(d, 360, 500, back((lt - 0.05) / 0.3), "815 € BRUT", "18-20 ANS · 1RE ANNÉE"); s("swoosh", s0 + 0.05)
        tag(im, "AU MOINS", 360, 150, tt - T(4, "moins"), WHITE, INK, 36, -3); s("ui_tick", T(4, "moins"))
        if tt > T(4, "802"): s("coin", T(4, "802"))
    elif name == "age":   # « Et ça monte avec l'âge : à partir de vingt-six ans, c'est au moins le SMIC. »
        d = cabinet(im, tt, 0.05)
        bars = (("18-20", 0.43), ("21-25", 0.53), ("26+", 1.0))
        for j, (lab, v) in enumerate(bars):
            e = ease((lt - 0.1 - j * 0.25) / 0.4); x = 170 + j * 190; top = 720 - 440 * v * e
            d.rounded_rectangle([x - 60, top, x + 60, 720], 12, fill=(GOLD if j == 2 else (46, 150, 140)))
            d.text((x, 760), lab, font=font(30), fill=INK, anchor="mm")
            if e > 0: s("ui_tick", s0 + 0.1 + j * 0.25, key=("bar", j))
        tag(im, "LE SMIC", 550, 230, tt - T(4, "smic"), GOLD, INK, 40, 3); s("sparkle", T(4, "smic"))
        tag(im, "ÇA MONTE AVEC L'ÂGE", 330, 140, tt - T(4, "monte"), WHITE, INK, 32, -2)
    # ---------- clip 5 ----------
    elif name == "tools":   # « Ton travail : préparer les instruments, les stériliser »
        d = cabinet(im, tt, 0.0)
        tray(d, 200, 600, 1.2); lina(d, 380, FLOOR + 170, 440, "dot", "smile", 0.5)
        tag(im, "INSTRUMENTS", 200, 450, tt - T(5, "instruments"), WHITE, INK, 30, -3); s("clink", T(5, "instruments"))
        a = tt - T(5, "stériliser")
        if a > 0: autoclave(d, 560, 560, 0.8, a > 0.4); tag(im, "STÉRILISATION", 560, 410, a, MINT, WHITE, 30, 3); s("autoclave", T(5, "stériliser") + 0.3)
    elif name == "suction":   # « aspirer pendant les soins »
        d = cabinet(im, tt, 0.0); hx, hy = chair(d, 360, 800, True, "o"); d = lamp(im, d, 240, 330)
        lina(d, 600, FLOOR + 170, 440, "dot", "flat", -0.5)
        d.line([(560, 620), (420, 560), (hx + 30, hy + 24)], fill=(170, 176, 186), width=12)
        tag(im, "ASPIRATION", 360, 160, lt - 0.05, WHITE, INK, 36, -3); s("suction", s0 + 0.1)
    elif name == "desk":   # « accueillir les patients, gérer les rendez-vous. »
        d = cabinet(im, tt, 0.0)
        lina(d, 240, FLOOR + 120, 440, "happy", "smile", 0.5); desk(d)
        a = tt - T(5, "rendez-vous")
        if a > 0:
            for j in range(4):
                e = ease((a - j * 0.08) / 0.2); y = 600 + j * 26
                d.rounded_rectangle([440, y - 8, 440 + 150 * e, y + 10], 4, fill=(46, 150, 140) if j % 2 else GOLD)
            s("type", T(5, "rendez-vous"))
        tag(im, "ACCUEIL", 240, 200, tt - T(5, "accueillir"), WHITE, INK, 34, -3); s("ding", T(5, "accueillir"))
        tag(im, "RENDEZ-VOUS", 520, 470, a, CAFB, WHITE, 30, 3)
    # ---------- clip 6 ----------
    elif name == "careful":   # « Attention : les soins, c'est le dentiste. »
        d = cabinet(im, tt, 0.0); chair(d, 420, 800, True, "o"); d = lamp(im, d, 300, 330)
        dent(d, 140, FLOOR + 170, 470, "dot", "flat", 0.5)
        tag(im, "ATTENTION", 360, 140, lt - 0.05, CORAL, WHITE, 40, -3); s("sting", s0 + 0.05)
        tag(im, "LES SOINS : LE DENTISTE", 360, 240, tt - T(6, "dentiste"), WHITE, INK, 32, 2)
    elif name == "assist":   # « Toi, tu l'assistes, tu ne soignes pas. »
        d = cabinet(im, tt, 0.0); chair(d, 380, 800, True, "o"); d = lamp(im, d, 260, 330)
        dent(d, 120, FLOOR + 170, 460, "dot", "smile", 0.5); lina(d, 620, FLOOR + 170, 440, "dot", "smile", -0.5)
        tag(im, "TU ASSISTES", 530, 330, tt - T(6, "l'assistes"), MINT, WHITE, 34, 3); s("pop", T(6, "l'assistes"))
        e = tt - T(6, "soignes")
        if e > 0: tag(im, "SOIGNER", 360, 160, e, (120, 124, 140), WHITE, 38, -3); E.cross(ImageDraw.Draw(im), 360, 160, 80, (e - 0.2) / 0.3); s("buzzer", T(6, "soignes") + 0.2)
    # ---------- clip 7 ----------
    elif name == "title":   # « À la fin, tu obtiens un titre de niveau bac, avec la formation aux gestes d'urgence. »
        d = cabinet(im, tt, 0.05)
        scroll(d, 360, 330, back((tt - T(7, "titre")) / 0.3), "NIVEAU BAC"); s("sparkle", T(7, "titre"))
        a = tt - T(7, "gestes")
        if a > 0: firstaid(d, 360, 640, 0.9 * min(1, back(a / 0.3))); s("pop", T(7, "gestes")); tag(im, "GESTES D'URGENCE", 360, 500, a, CORAL, WHITE, 30, -2)
    elif name == "mandatory":   # « Et ce titre est obligatoire pour exercer. »
        d = cabinet(im, tt, 0.05)
        scroll(d, 360, 380, 1.0, "NIVEAU BAC")
        E.slam_text(im, "OBLIGATOIRE", 360, 640, tt - T(7, "obligatoire"), 72, GOLD, -3); s("stamp", T(7, "obligatoire"))
    # ---------- clip 8 ----------
    elif name == "salary":   # « Ensuite, la convention collective prévoit au moins 2 112 euros brut par mois pour un assistant dentaire. »
        d = cabinet(im, tt, 0.0)
        lina(d, 190, FLOOR + 170, 450, "happy", "smile", 0.5)
        slip(d, 470, 500, 0.85 * back((tt - T(8, "convention")) / 0.3), "2 112 € BRUT", "ASSISTANT DENTAIRE · MINIMUM"); s("swoosh", T(8, "convention"))
        if tt > T(8, "112"): s("cash", T(8, "112"))
        tag(im, "AU MOINS", 470, 140, tt - T(8, "moins"), WHITE, INK, 34, -3)
    # ---------- clip 9 ----------
    elif name == "search":   # « Pour trouver, tape « assistant dentaire en alternance » sur France Travail »
        d = cabinet(im, tt, 0.1)
        x0, y0, x1, y1 = P.phone(d, 360, 560, 0.85, (236, 240, 246))
        d.rounded_rectangle([x0 + 20, y0 + 70, x1 - 20, y0 + 130], 28, fill=WHITE, outline=(150, 160, 176), width=3)
        txt = "assistant dentaire alternance"; n = int(len(txt) * min(1, max(0, (tt - T(9, "tape")) / 1.4)))
        d.text((x0 + 40, y0 + 100), txt[:n], font=font(17), fill=INK, anchor="lm")
        if n: s("type", T(9, "tape"), key="t1"); s("type", T(9, "tape") + 0.5, key="t2"); s("type", T(9, "tape") + 1.0, key="t3")
        a = tt - T(9, "France")
        for j in range(3):
            e = ease((a - j * 0.15) / 0.25)
            if e > 0: d.rounded_rectangle([x0 + 20, y0 + 160 + j * 100, x0 + 20 + (x1 - x0 - 40) * e, y0 + 240 + j * 100], 14, fill=(220, 232, 244))
        tag(im, "SITE DE FRANCE TRAVAIL", 360, 130, a, CAFB, WHITE, 30, -2); s("ding", T(9, "France"))
    elif name == "call":   # « ou appelle les cabinets près de chez toi. »
        d = cabinet(im, tt, 0.0)
        lina(d, 360, FLOOR + 170, 450, "dot", "smile", 0)
        x0, y0, x1, y1 = P.phone(d, 520, 460, 0.3, (60, 160, 110))
        bubble(im, "BONJOUR, VOUS PRENEZ DES APPRENTIS ?", 360, 220, lt - 0.3, 26, "right"); s("ring", s0 + 0.05)
    # ---------- clip 10 ----------
    elif name == "share":   # « Envoie ça à quelqu'un qui cherche sa voie. »
        d = cabinet(im, tt, 0.1)
        x0, y0, x1, y1 = P.phone(d, 220, 560, 0.7, (40, 60, 90))
        d.rounded_rectangle([x0 + 14, y0 + 40, x1 - 14, y0 + 110], 16, fill=GOLD); d.text(((x0 + x1) / 2, y0 + 75), "pour toi", font=font(26), fill=INK, anchor="mm")
        pressed = lt > 0.35
        d.rounded_rectangle([x0 + 30, y1 - 110, x1 - 30, y1 - 40], 30, fill=(120, 120, 130) if pressed else CAFB)
        d.text(((x0 + x1) / 2, y1 - 75), "ENVOYÉ" if pressed else "ENVOYER", font=font(26), fill=WHITE, anchor="mm")
        if pressed: s("click", s0 + 0.35)
        R9.adult(d, 550, FLOOR + 120, 400, (100, 110, 140), "dot", "smile", -0.5, "short", (40, 30, 26))
        E.slam_text(im, "ENVOIE ÇA", 360, 170, lt - 0.02, 72, GOLD, -4); s("slam", s0)
        tag(im, "À QUI CHERCHE SA VOIE", 360, 280, tt - T(10, "voie"), WHITE, INK, 30, 2)
    elif name == "askyou":   # « Et toi, tu ferais ce métier ? »
        d = cabinet(im, tt, 0.05); d = lamp(im, d, 360, 260)
        lina(d, 360, FLOOR + 170, 460, "dot", "smile", 0)
        E.slam_text(im, "ET TOI ?", 360, 150, lt - 0.02, 84, GOLD, -3); s("slam", s0)
        tag(im, "TU FERAIS CE MÉTIER ?", 360, 260, tt - T(10, "métier"), WHITE, INK, 32, 3); s("pop", T(10, "métier"))
    elif name == "comment":   # « Dis-le en commentaire, »
        d = cabinet(im, tt, 0.05)
        lina(d, 160, FLOOR + 170, 420, "happy", "smile", 0.6)
        k = back((lt - 0.05) / 0.3)
        if k > 0.1:
            cx, cy = 490, 440
            d.rounded_rectangle([cx - 140 * k, cy - 100 * k, cx + 140 * k, cy + 80 * k], int(40 * k), fill=WHITE, outline=(150, 156, 164), width=3)
            d.polygon([(cx - 60 * k, cy + 78 * k), (cx - 100 * k, cy + 140 * k), (cx - 10 * k, cy + 78 * k)], fill=WHITE)
            for j in range(3): d.ellipse([cx - 70 + j * 70 - 15 * k, cy - 10 - 15 * k, cx - 70 + j * 70 + 15 * k, cy - 10 + 15 * k], fill=INK)
            s("plop", s0 + 0.05)
        tag(im, "DIS-LE EN COMMENTAIRE", 360, 200, lt - 0.05, GOLD, INK, 32, -2)
    else:   # loop : « et abonne-toi. » → retour au cabinet, la lampe s'éteint puis se rallume sur Lina (comme le hook)
        d = cabinet(im, tt, 0.15)
        lina(d, 360, FLOOR + 170, 470, "happy", "smile", 0)
        on = 1.0 if lt < 0.25 else (0.0 if lt < 0.5 else min(1.0, (lt - 0.5) / 0.3))
        d = lamp(im, d, 360, 230, on); s("switch", s0 + 0.25, key="off"); s("switch", s0 + 0.5, key="on")
        b = lt - 0.05
        if b > 0:
            kb = back(b / 0.2); pressed = b > 0.35; cx, cy = 360, 130
            if kb > 0.1:
                d = ImageDraw.Draw(im)
                d.rounded_rectangle([cx - 160 * kb, cy - 55 * kb, cx + 160 * kb, cy + 55 * kb], int(28 * kb), fill=(120, 120, 130) if pressed else RECRED)
                d.text((cx, cy), "ABONNÉ" if pressed else "S'ABONNER", font=font(int(38 * min(1, kb))), fill=WHITE, anchor="mm")
            if pressed: s("click", s0 + 0.4); s("sparkle", s0 + 0.42)
    return im

def grade_light(im):   # D-019
    im = ImageEnhance.Brightness(im).enhance(1.06)
    im = ImageEnhance.Color(im).enhance(0.95)
    return ImageEnhance.Contrast(im).enhance(1.05)

def scene(V, name, im, lt, dur, tt, s0):
    im = scene_raw(V, name, im, lt, dur, tt, s0); subband(im)
    return grade_light(im)

V = RB.Video("audio_X27", PLAN_DEF, KEYW, scene, hold=HOLD, end=1.3, bpm=84)
V.recut = False
V.light = True; V.hook_style = "iris"
V.bed = [(0.0, V.TOTAL, "cabinet")]; V.bed_gain = 0.45          # D-020 : ambiance de cabinet
V.score = [(0.0, V.TOTAL, 0.8)]; V.score_kind = "bright"; V.score_gain = 0.22
if __name__ == "__main__":
    V.render(sys.argv[1])
