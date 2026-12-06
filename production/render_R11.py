"""EXPLIQUÉ n° 11 au format REC : « Ton chef te hurle dessus : ça peut être un accident du travail » (06/12/2026).
Script à haute rétention (D-015). Voix Kev (audio_X15, 11 clips, 1 586 crédits validés). Histoire inventée (Lina).
Sources : CSS art. L411-1 ; Cass. 2e civ., 4 mai 2017, n° 15-29.411 ; IJ AT 60 % puis 80 % dès le 29e jour, sans carence
(code.travail.gouv.fr, justice.fr) ; IJ maladie 50 % après 3 jours de carence ; soins à 100 % ; Code du travail L1226-9 ;
prévenir l'employeur sous 24 h, déclaration par le salarié à la CPAM pendant 2 ans (service-public F39640).
Calcul : SMIC 1 867,02 € brut, 30 jours, nets de CSG/CRDS : 773 € (maladie) contre 1 054 € (AT), soit environ 280 €.
Style : D-016 (une action visible par idée, un plan par phrase), D-017 (adultes, palette sobre, étalonnage).
Aucune mention à l'image : elles vont dans la légende. Tout est dessiné par code (D-001).
Usage : python3 render_R11.py SORTIE.mp4
"""
import math, sys
from PIL import Image, ImageDraw
from render_R10 import *          # helpers R09/R10 : personnages adultes, documents, téléphone, étalonnage
import render_R09 as R9

R9.SUITS["doctor"] = (232, 232, 236); R9.SKINS["doctor"] = (226, 180, 140)
R9.SUITS["boss"] = (46, 50, 62); R9.SKINS["boss"] = (222, 176, 140)
R9.SUITS["lina"] = (92, 60, 84); R9.SKINS["lina"] = (170, 118, 88)

KEYW = {"chef", "hurle", "craques,", "arrêt", "maladie.", "accident", "travail.", "change", "lina.", "réunion,", "l'humilie", "tremble,",
        "pleure,", "respirer.", "tête.", "cour", "cassation,", "choc", "psychologique", "soudain,", "important", "trois", "rien,", "moitié",
        "60", "80", "29e", "smic,", "280", "100", "licencier,", "faute", "grave.", "médecin", "même.", "prouver.", "raconte-lui", "jour,",
        "l'heure,", "dit,", "qui.", "stress,", "crises", "d'angoisse.", "certificat", "d'accident", "24", "heures.", "refuse", "cpam,",
        "deux", "ans", "caisse", "décide,", "engueulade", "commentaire,", "abonne-toi.", "loi", "sérieux."}
HOLD = {k: 0.25 for k in range(10)}

PLAN_DEF = [(0, None, 1, "hook"), (0, "Ne", 1, "notsick"), (0, "Ça", 1, "at"),
            (1, None, 1, "lina"), (1, "Elle", 1, "shake"),
            (2, None, 1, "head"), (2, "Mais", 1, "court"),
            (3, None, 1, "why"), (3, "En", 1, "sick"),
            (4, None, 1, "atpay"), (4, "Au", 1, "smic"),
            (5, None, 1, "care"), (5, "pendant", 1, "fire"),
            (6, None, 1, "how"), (6, "Un", 1, "doctor"),
            (7, None, 1, "tell"), (7, "ressens", 1, "feel"),
            (8, None, 1, "cert"), (8, "Quatre", 1, "warn"),
            (9, None, 1, "refuse"), (9, "Tu", 1, "cpam"),
            (10, None, 1, "share"), (10, "toi,", 1, "ask"), (10, "Dis-le", 1, "comment"), (10, "Parce", 1, "loop")]

# ---------- personnages ----------
def lina(d, x, feet, h=400, eyes="dot", mouth="smile", look=0.0, **kw):
    return person(d, x, feet, h, "lina", eyes, mouth, look, "bob", (30, 22, 22), **kw)
def boss(d, x, feet, h=420, eyes="dot", mouth="flat", look=0.0, **kw):
    return person(d, x, feet, h, "boss", eyes, mouth, look, "short", (120, 116, 112), glasses=True, **kw)
def doctor(d, x, feet, h=400, eyes="dot", mouth="smile", look=0.0, **kw):
    return person(d, x, feet, h, "doctor", eyes, mouth, look, "short", (60, 50, 44), **kw)

# ---------- décors ----------
def office(im, tt, table=True, dim=0.0):
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, FLOOR + 40], fill=(56, 60, 80)); d.rectangle([0, FLOOR + 40, W, H], fill=(44, 46, 58))
    d.rectangle([60, 150, 660, 470], fill=(24, 30, 52))   # baie vitrée sur la ville de nuit
    for j in range(7):
        x = 70 + j * 86; hh = 120 + (j * 57) % 140
        d.rectangle([x, 470 - hh, x + 70, 470], fill=(38, 44, 70))
        for i in range(int(hh / 34)):
            for k in range(2): d.rectangle([x + 12 + k * 30, 470 - hh + 12 + i * 34, x + 26 + k * 30, 470 - hh + 26 + i * 34], fill=(214, 186, 120) if (i + j + k) % 3 == 0 else (52, 58, 84))
    for x in (60, 260, 460, 660): d.rectangle([x - 5, 150, x + 5, 470], fill=(90, 94, 110))
    d.rectangle([55, 145, 665, 155], fill=(90, 94, 110)); d.rectangle([55, 465, 665, 475], fill=(90, 94, 110))
    if table:
        d.rounded_rectangle([40, FLOOR - 40, 680, FLOOR + 10], 12, fill=(120, 96, 76)); d.rectangle([80, FLOOR + 10, 100, FLOOR + 120], fill=(90, 70, 56)); d.rectangle([620, FLOOR + 10, 640, FLOOR + 120], fill=(90, 70, 56))
    if dim: im.paste(Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), dim))
    return ImageDraw.Draw(im)

def cabinet(im, tt):   # cabinet médical
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, FLOOR + 40], fill=(70, 84, 92)); d.rectangle([0, FLOOR + 40, W, H], fill=(58, 64, 70))
    d.rectangle([80, 200, 280, 420], fill=(236, 236, 230)); d.rectangle([110, 230, 250, 290], fill=(120, 170, 160))
    for j in range(3): d.line([(110, 320 + j * 30), (250, 320 + j * 30)], fill=(190, 190, 200), width=5)
    d.rounded_rectangle([380, FLOOR - 70, 690, FLOOR - 30], 14, fill=(150, 196, 196)); d.rectangle([400, FLOOR - 30, 416, FLOOR + 40], fill=(120, 120, 130)); d.rectangle([650, FLOOR - 30, 666, FLOOR + 40], fill=(120, 120, 130))
    return d

def court_building(d, cx, base, s=1.0):
    w = 440 * s
    d.polygon([(cx - w / 2 - 20, base - 330 * s), (cx, base - 430 * s), (cx + w / 2 + 20, base - 330 * s)], fill=(206, 200, 186))
    d.rectangle([cx - w / 2, base - 330 * s, cx + w / 2, base - 300 * s], fill=(190, 184, 170))
    for j in range(5): d.rectangle([cx - w / 2 + 20 * s + j * (w - 60 * s) / 4, base - 300 * s, cx - w / 2 + 50 * s + j * (w - 60 * s) / 4, base - 30 * s], fill=(222, 216, 202))
    d.rectangle([cx - w / 2 - 20, base - 30 * s, cx + w / 2 + 20, base], fill=(190, 184, 170))

def gavel(d, x, y, s=1.0, ang=0.0):
    c, sn = math.cos(ang), math.sin(ang)
    def rot(px, py): return (x + px * c - py * sn, y + px * sn + py * c)
    d.polygon([rot(-10 * s, 0), rot(10 * s, 0), rot(10 * s, 160 * s), rot(-10 * s, 160 * s)], fill=(110, 70, 40))
    d.polygon([rot(-70 * s, -30 * s), rot(70 * s, -30 * s), rot(70 * s, 30 * s), rot(-70 * s, 30 * s)], fill=(130, 84, 50))

def shock_rings(d, cx, cy, lt, col=(200, 90, 80)):
    for j in range(3):
        r = 40 + ((lt * 260 + j * 90) % 270)
        d.ellipse([cx - r, cy - r * 0.8, cx + r, cy + r * 0.8], outline=col, width=max(2, int(8 - r / 45)))

def cloud(d, cx, cy, s=1.0, col=(90, 92, 104)):
    for (dx, dy, r) in ((-60, 10, 50), (0, -20, 65), (60, 10, 50), (0, 25, 55)): d.ellipse([cx + (dx - r) * s, cy + (dy - r) * s, cx + (dx + r) * s, cy + (dy + r) * s], fill=col)

def tears(d, hx, hy, r, lt):
    for sgn in (-1, 1):
        y = hy + r * 0.2 + ((lt * 120) % 80)
        d.ellipse([hx + sgn * r * 0.36 - 5, y - 5, hx + sgn * r * 0.36 + 5, y + 8], fill=(150, 190, 230))

def gauge(d, cx, cy, rr, frac, col, label):
    d.arc([cx - rr, cy - rr, cx + rr, cy + rr], 0, 360, fill=(60, 62, 80), width=26)
    if frac > 0.005: d.arc([cx - rr, cy - rr, cx + rr, cy + rr], -90, -90 + 360 * frac, fill=col, width=26)
    d.text((cx, cy - 10), label, font=font(int(rr * 0.55)), fill=WHITE, anchor="mm")

def shield(d, cx, cy, s=1.0, col=(104, 170, 152)):
    d.polygon([(cx - 110 * s, cy - 120 * s), (cx + 110 * s, cy - 120 * s), (cx + 110 * s, cy + 10 * s), (cx, cy + 140 * s), (cx - 110 * s, cy + 10 * s)], fill=col)
    d.line([(cx - 50 * s, cy), (cx - 10 * s, cy + 40 * s), (cx + 60 * s, cy - 50 * s)], fill=WHITE, width=int(18 * s))

def cert(d, x, y, s, title, col, mark=None, k=1.0):
    x0, y0, x1, y1 = notice(d, x, y, s * k, "CERTIFICAT", "", col)
    lines = title.replace("ACCIDENT DU TRAVAIL", "ACCIDENT|DU TRAVAIL").split("|")
    for j, ln in enumerate(lines): d.text((x, y0 + (84 + j * 26) * s * k), ln, font=font(int(22 * s * k)), fill=INK, anchor="mm")
    if mark == "x": E.cross(d, x, y, 140 * s * k, 1)
    elif mark == "ok": P.checkbox(d, x1 - 30 * s, y0 - 10 * s, 34 * s, 1)

def scene_raw(V, name, im, lt, dur, tt, s0):
    s, T = V.sfx, V.T
    d = ImageDraw.Draw(im)
    # ---------- clip 0 ----------
    if name == "hook":   # « Ton chef te hurle dessus et tu craques, au travail ? »
        d = office(im, tt, True, 0.15)
        sh = 6 * math.sin(tt * 40)
        hx, hy, r = boss(d, 200 + sh, FLOOR + 40, 440, "wide", "big", 0.8)
        shock_rings(d, hx + r * 2, hy, lt)
        a = tt - T(0, "craques")
        lhx, lhy, lr = lina(d, 530, FLOOR + 40, 400, "wide" if a > 0 else "dot", "o", -0.6, sweat=a > 0)
        if a > 0: tears(d, lhx, lhy, lr, a); cloud(d, 530, 260, 0.8)
        E.slam_text(im, "TON CHEF TE HURLE DESSUS", 360, 150, lt + 0.09, 40, WHITE, -3)
        E.slam_text(im, "ET TU CRAQUES ?", 360, 230, a, 50, CORAL, -3); s("slam", T(0, "craques"))
        im = pulse(im, 0.5 * abs(math.sin(lt * 8)))
        V.hook_sounds(); s("glitch", 0.1); s("heartbeat", 0.2)
    elif name == "notsick":   # « Ne demande pas tout de suite un arrêt maladie. » : le formulaire « arrêt maladie » est barré
        d = cabinet(im, tt)
        cert(d, 360, 600, 1.6, "ARRÊT MALADIE", (120, 120, 140))
        a = tt - T(0, "maladie")
        if a > -0.3: E.cross(d, 360, 600, 260, (a + 0.3) / 0.3); s("scratch", T(0, "maladie") - 0.3)
        tag(im, "PAS TOUT DE SUITE", 360, 200, lt - 0.05, WHITE, INK, 42, -3); s("pop", s0 + 0.05)
    elif name == "at":   # « Ça peut être un accident du travail. Et ça change tout. »
        d = cabinet(im, tt)
        k = back(lt / 0.3)
        if k > 0.1: cert(d, 360, 600, 1.6, "ACCIDENT DU TRAVAIL", CAFB, k=min(1.05, k))
        E.slam_text(im, "ACCIDENT DU TRAVAIL", 360, 600, tt - T(0, "accident") - 0.1, 44, MINT, -8); s("stamp", T(0, "accident") + 0.1)
        E.slam_text(im, "ÇA CHANGE TOUT", 360, 190, tt - T(0, "change"), 64, GOLD, -3); s("cine_hit", T(0, "change"))
    # ---------- clip 1 ----------
    elif name == "lina":   # « Voici Lina. En pleine réunion, son chef l'humilie devant tout le monde. »
        d = office(im, tt, False)
        a = tt - T(1, "réunion"); b = tt - T(1, "humilie")
        if a > 0:
            d.rounded_rectangle([40, FLOOR - 40, 680, FLOOR + 10], 12, fill=(120, 96, 76))
            for j, col in enumerate(("blue", "green", "orange")): person(d, 330 + j * 120, FLOOR + 80, 300, col, "wide" if b > 0 else "dot", "o" if b > 0 else "flat", -0.5, "short", (40, 30, 26))
            s("whoosh", T(1, "réunion"))
        if b > 0:
            hx, hy, r = boss(d, 130, FLOOR + 40, 440, "wide", "big", 0.6)
            bubble(im, "C'EST NUL !", 250, 300, b, 40, "left"); s("buzzer", T(1, "humilie")); s("hit", T(1, "humilie"))
        hx, hy, r = lina(d, 600 if a > 0 else 360, FLOOR + 40, 420, "dot" if b < 0 else "wide", "smile" if b < 0 else "o", -0.4 if a > 0 else 0)
        tag(im, "LINA", 600 if a > 0 else 360, 200, lt - 0.1 if b < 0 else -1, GOLD, INK, 46, -3); s("pop", s0 + 0.1)
        if b > 0: tag(im, "DEVANT TOUT LE MONDE", 360, 470, tt - T(1, "devant"), CORAL, WHITE, 34, 2)
    elif name == "shake":   # « Elle tremble, elle pleure, elle n'arrive plus à respirer. » : gros plan, tremblement, larmes, souffle coupé
        d = office(im, tt, False, 0.35)
        sh = 7 * math.sin(tt * 55)
        hx, hy, r = lina(d, 360 + sh, FLOOR + 160, 560, "wide", "o", 0, sweat=True)
        if tt > T(1, "pleure"): tears(d, hx, hy, r, tt - T(1, "pleure")); s("plop", T(1, "pleure"))
        a = tt - T(1, "respirer")
        if a > 0:
            for j in range(3):
                rr = r * 1.4 + j * 30 - 20 * math.sin(a * 6)
                d.arc([hx - rr, hy - rr, hx + rr, hy + rr], 200, 340, fill=(200, 90, 80), width=5)
            s("heartbeat", T(1, "respirer"))
            im = pulse(im, 0.5 * abs(math.sin(a * 5))); d = ImageDraw.Draw(im)
        tag(im, "ELLE TREMBLE", 360, 180, lt - 0.05, WHITE, INK, 40, -3)
        tag(im, "ELLE PLEURE", 360, 260, tt - T(1, "pleure"), ICE, INK, 36, 3)
        tag(im, "PLUS DE SOUFFLE", 360, 340, a, CORAL, WHITE, 36, -2)
    # ---------- clip 2 ----------
    elif name == "head":   # « Elle croit que c'est dans sa tête. » : nuage d'orage au-dessus de sa tête
        d = office(im, tt, False, 0.3)
        hx, hy, r = lina(d, 360, FLOOR + 40, 460, "line", "flat", 0)
        cloud(d, 360, hy - r - 110, 1.1)
        if (lt * 3) % 1 < 0.15: d.polygon([(350, hy - r - 60), (330, hy - r + 10), (360, hy - r + 5), (345, hy - r + 60), (385, hy - r - 10), (355, hy - r - 10)], fill=GOLD)
        tag(im, "« C'EST DANS MA TÊTE »", 360, 200, lt - 0.05, WHITE, INK, 38, -3); s("fly", s0 + 0.05)
    elif name == "court":   # « Mais pour la Cour de cassation, un choc psychologique soudain, au temps et au lieu de travail, peut être un accident du travail. »
        d = night(im, tt, 6, 0.15, "gallery")
        court_building(d, 360, 560, 0.9)
        d.text((360, 205), "COUR DE CASSATION", font=font(34), fill=WHITE, anchor="mm")
        swing = -0.6 + 0.6 * ease(((tt - T(2, "Cour")) % 1.2) / 0.25) if tt > T(2, "Cour") else -0.6
        gavel(d, 600, 600, 0.9, swing)
        if tt > T(2, "Cour") + 0.25: s("stamp", T(2, "Cour") + 0.25)
        for j, (txt, w, col) in enumerate((("CHOC PSYCHOLOGIQUE", "choc", WHITE), ("SOUDAIN", "soudain", ICE), ("TEMPS + LIEU DE TRAVAIL", "temps", GOLD))):
            tag(im, txt, 330, 640 + j * 80, tt - T(2, w), col, INK, 32, (-2, 2, -1)[j]); s("pop", T(2, w), key=("ct", j))
        E.slam_text(im, "= ACCIDENT DU TRAVAIL", 360, 300, tt - T(2, "accident"), 40, MINT, -4); s("slam", T(2, "accident"))
    # ---------- clip 3 ----------
    elif name == "why":   # « Pourquoi c'est important ? »
        d = night(im, tt, 7, 0.2)
        k = back(lt / 0.3)
        if k > 0.1: d.text((360, 560), "?", font=font(int(420 * min(1.05, k))), fill=GOLD, anchor="mm", stroke_width=10, stroke_fill=INK)
        tag(im, "POURQUOI C'EST IMPORTANT", 360, 200, lt - 0.05, WHITE, INK, 38, -3); s("whoosh", s0); s("hit", s0 + 0.1)
    elif name == "sick":   # « En arrêt maladie, trois jours sans rien, puis environ la moitié de ton salaire. »
        d = night(im, tt, 7, 0.2)
        tag(im, "ARRÊT MALADIE", 360, 180, lt - 0.05, (150, 150, 170), INK, 44, -3)
        a = tt - T(3, "trois"); b = tt - T(3, "moitié")
        for j in range(3):
            c = a - j * 0.18
            if c < 0: continue
            k = back(c / 0.25); x = 170 + j * 190
            if k > 0.1:
                d.rounded_rectangle([x - 75 * k, 420 - 90 * k, x + 75 * k, 420 + 90 * k], 14, fill=WHITE); d.rectangle([x - 75 * k, 420 - 90 * k, x + 75 * k, 420 - 50 * k], fill=(150, 150, 170))
                if k > 0.6: d.text((x, 440), "0 €", font=font(46), fill=RECRED, anchor="mm")
            s("ui_tick", T(3, "trois") + j * 0.18, key=("sd", j))
        if a > 0: tag(im, "3 JOURS SANS RIEN", 360, 600, tt - T(3, "rien"), RECRED, WHITE, 36, 2)
        if b > 0: gauge(d, 360, 790, 110, 0.5 * ease(b / 0.5), (150, 150, 170), "50 %"); s("slide_up", T(3, "moitié"))
    # ---------- clip 4 ----------
    elif name == "atpay":   # « En accident du travail : 60 % dès le lendemain, 80 % à partir du 29e jour. »
        d = night(im, tt, 8, 0.15)
        tag(im, "ACCIDENT DU TRAVAIL", 360, 180, lt - 0.05, MINT, WHITE, 42, -3)
        a = tt - T(4, "60"); b = tt - T(4, "80")
        f = (0.6 * ease(a / 0.5) if a > 0 else 0)
        if b > 0: f = 0.6 + 0.2 * ease(b / 0.5)
        gauge(d, 360, 560, 190, f, MINT, f"{int(round(f * 100))} %")
        if a > 0: tag(im, "DÈS LE LENDEMAIN", 360, 830, a, WHITE, INK, 34, 2); s("slide_up", T(4, "60"))
        if b > 0: tag(im, "À PARTIR DU 29e JOUR", 360, 830, b, GOLD, INK, 34, -2); s("slide_up", T(4, "80")); s("ding", T(4, "29e"))
    elif name == "smic":   # « Au SMIC, sur un mois d'arrêt, c'est environ 280 euros de plus. » : deux barres 773 € / 1 054 €
        d = night(im, tt, 8, 0.15)
        tag(im, "AU SMIC · 1 MOIS D'ARRÊT", 360, 180, lt - 0.05, WHITE, INK, 34, -3)
        k = ease(lt / 0.6)
        for j, (val, hmax, col, lab) in enumerate(((773, 330, (150, 150, 170), "MALADIE"), (1054, 450, MINT, "ACCIDENT DU TRAVAIL"))):
            x = 220 + j * 280; h = hmax * k
            d.rounded_rectangle([x - 80, 860 - h, x + 80, 860], 16, fill=col)
            d.text((x, 860 - h - 40), f"{val} €" if k > 0.9 else "", font=font(44), fill=WHITE, anchor="mm")
            d.text((x, 900), lab, font=font(24 if j else 30), fill=WHITE, anchor="mm")
        s("slide_up", s0 + 0.05)
        a = tt - T(4, "280")
        if a > 0: E.slam_text(im, "+ 280 €", 500, 300, a, 70, GOLD, -6); s("cash", T(4, "280"))
    # ---------- clip 5 ----------
    elif name == "care":   # « Et ce n'est pas tout : tes soins sont pris en charge à 100 %. »
        d = cabinet(im, tt)
        tag(im, "ET CE N'EST PAS TOUT", 360, 180, lt - 0.05, WHITE, INK, 38, -3); s("pop", s0 + 0.05)
        a = tt - T(5, "soins")
        if a > 0:
            k = back(a / 0.3)
            if k > 0.1:
                d.rounded_rectangle([170, 430 - 120 * k, 550, 430 + 120 * k], 24, fill=WHITE)
                d.rectangle([340, 430 - 80 * k, 380, 430 + 80 * k], fill=RECRED); d.rectangle([280, 410, 440, 450], fill=RECRED)
            s("pop", T(5, "soins"))
        b = tt - T(5, "100")
        if b > 0: E.slam_text(im, "SOINS À 100 %", 360, 700, b, 60, MINT, -4); s("stamp", T(5, "100"))
    elif name == "fire":   # « Et pendant l'arrêt, ton employeur ne peut pas te licencier, sauf cas très limités, comme une faute grave. »
        d = office(im, tt, False, 0.2)
        hx, hy, r = boss(d, 150, FLOOR + 40, 420, "dot", "flat", 0.6)
        a = tt - T(5, "licencier")
        ex = 280 + 90 * ease(a / 0.4) if a > 0 else 280
        notice(d, ex, 560, 0.75, "LETTRE", "LICENCIEMENT", RECRED)
        k = back((a - 0.2) / 0.3) if a > 0.2 else 0
        if k > 0.1: shield(d, 540, 560, 1.1 * min(1.05, k)); s("shimmer", T(5, "licencier") + 0.2)
        if a > 0.3: E.cross(d, ex, 560, 120, (a - 0.3) / 0.3)
        tag(im, "PENDANT L'ARRÊT", 360, 180, lt - 0.05, WHITE, INK, 40, -3)
        tag(im, "PAS DE LICENCIEMENT", 360, 270, a, MINT, WHITE, 38, 2); s("buzzer", T(5, "licencier") + 0.3)
        tag(im, "SAUF FAUTE GRAVE…", 420, 840, tt - T(5, "faute"), (150, 150, 170), INK, 32, -2)
    # ---------- clip 6 ----------
    elif name == "how":   # « Comment le faire reconnaître ? »
        d = night(im, tt, 9, 0.15)
        cert(d, 360, 600, 1.4, "ACCIDENT DU TRAVAIL", CAFB)
        k = back((lt - 0.2) / 0.3)
        if k > 0.1: d.text((560, 420), "?", font=font(int(200 * min(1.05, k))), fill=GOLD, anchor="mm", stroke_width=8, stroke_fill=INK)
        tag(im, "COMMENT LE FAIRE RECONNAÎTRE", 360, 190, lt - 0.05, WHITE, INK, 32, -3); s("whoosh", s0 + 0.2)
    elif name == "doctor":   # « Un : va voir un médecin le jour même. Plus tu attends, plus c'est dur à prouver. »
        d = cabinet(im, tt)
        doctor(d, 540, FLOOR + 40, 420, "dot", "smile", -0.6)
        lina(d, 200, FLOOR + 40, 400, "dot", "flat", 0.6)
        tag(im, "1 · MÉDECIN LE JOUR MÊME", 360, 180, lt - 0.05, GOLD, INK, 36, -3); s("pop", s0 + 0.05)
        a = tt - T(6, "attends")
        if a > 0:
            k = ease(a / 1.2); cx, cy = 360, 360
            d.polygon([(cx - 60, cy - 90), (cx + 60, cy - 90), (cx, cy), (cx + 60, cy + 90), (cx - 60, cy + 90), (cx, cy)], fill=(236, 226, 196))
            d.polygon([(cx - 60 * (1 - k), cy - 90 * (1 - k)), (cx + 60 * (1 - k), cy - 90 * (1 - k)), (cx, cy)], fill=GOLD)
            d.polygon([(cx, cy), (cx + 60 * k, cy + 90), (cx - 60 * k, cy + 90)], fill=GOLD)
            tag(im, "PLUS DUR À PROUVER", 360, 520, tt - T(6, "dur"), CORAL, WHITE, 34, 2); s("tictac", T(6, "attends"))
    # ---------- clip 7 ----------
    elif name == "tell":   # « Deux : raconte-lui tout. Le jour, l'heure, ce qui a été dit, devant qui. »
        d = cabinet(im, tt)
        doctor(d, 600, FLOOR + 40, 380, "dot", "smile", -0.6)
        lina(d, 120, FLOOR + 40, 360, "dot", "smile", 0.6)
        tag(im, "2 · RACONTE-LUI TOUT", 360, 180, lt - 0.05, GOLD, INK, 38, -3); s("pop", s0 + 0.05)
        d.rounded_rectangle([170, 280, 610, 640], 16, fill=PAPER)
        for j, (txt, w) in enumerate((("LE JOUR", "jour,"), ("L'HEURE", "l'heure"), ("CE QUI A ÉTÉ DIT", "dit,"), ("DEVANT QUI", "devant"))):
            c = tt - T(7, w)
            P.checkbox(d, 210, 330 + j * 80, 22, c / 0.25)
            if c > 0: d.text((250, 330 + j * 80), txt, font=font(28), fill=INK, anchor="lm"); s("type", T(7, w), key=("tl", j))
    elif name == "feel":   # « Et ce que tu ressens : stress, crises d'angoisse. »
        d = cabinet(im, tt)
        doctor(d, 600, FLOOR + 40, 380, "dot", "flat", -0.6)
        hx, hy, r = lina(d, 200, FLOOR + 40, 420, "line", "flat", 0.6)
        tag(im, "CE QUE TU RESSENS", 360, 180, lt - 0.05, WHITE, INK, 38, -3)
        tag(im, "STRESS", 420, 380, tt - T(7, "stress"), ICE, INK, 44, -3); s("pop", T(7, "stress"))
        tag(im, "CRISES D'ANGOISSE", 420, 480, tt - T(7, "crises"), CORAL, WHITE, 38, 3); s("heartbeat", T(7, "crises"))
    # ---------- clip 8 ----------
    elif name == "cert":   # « Trois : demande un certificat d'accident du travail, pas un arrêt maladie. »
        d = cabinet(im, tt)
        tag(im, "3 · LE BON CERTIFICAT", 360, 180, lt - 0.05, GOLD, INK, 38, -3)
        a = tt - T(8, "certificat"); b = tt - T(8, "arrêt")
        if a > 0: cert(d, 240, 580, 0.95, "ACCIDENT DU TRAVAIL", CAFB, "ok"); s("ding", T(8, "certificat"))
        if b > 0: cert(d, 510, 600, 0.85, "ARRÊT MALADIE", (120, 120, 140), "x"); s("scratch", T(8, "arrêt"))
    elif name == "warn":   # « Quatre : préviens ton employeur dans les 24 heures. »
        d = night(im, tt, 10, 0.15)
        tag(im, "4 · PRÉVIENS TON EMPLOYEUR", 360, 180, lt - 0.05, GOLD, INK, 34, -3); s("pop", s0 + 0.05)
        x0, y0, x1, y1 = P.phone(d, 300, 620, 0.9, (238, 238, 244))
        d.rectangle([x0, y0 + 10, x1, y0 + 70], fill=CAFB); d.text(((x0 + x1) / 2, y0 + 40), "Employeur", font=font(28), fill=WHITE, anchor="mm")
        a = tt - T(8, "préviens")
        if a > 0:
            k = ease(a / 0.3)
            d.rounded_rectangle([x0 + 30, y0 + 120, x1 - 14, y0 + 250], 18, fill=CAFB)
            for j, ln in enumerate(("J'ai eu un accident", "du travail ce matin.")): d.text((x0 + 44, y0 + 160 + j * 44), ln[:int(len(ln) * k)], font=font(24), fill=WHITE, anchor="lm")
            s("click", T(8, "préviens"))
        P.clock(d, 590, 420, 80, 9 + lt * 4)
        tag(im, "SOUS 24 H", 560, 560, tt - T(8, "24"), CORAL, WHITE, 34, 3); s("tictac", T(8, "24"))
    # ---------- clip 9 ----------
    elif name == "refuse":   # « Et s'il refuse de le déclarer ? »
        d = office(im, tt, False, 0.2)
        hx, hy, r = boss(d, 360, FLOOR + 40, 460, "dot", "flat", 0)
        bubble(im, "je ne déclare rien.", 360, 290, tt - T(9, "refuse"), 36, "left"); s("plop", T(9, "refuse"))
        tag(im, "ET S'IL REFUSE ?", 360, 180, lt - 0.05, CORAL, WHITE, 42, -3)
    elif name == "cpam":   # « Tu peux le faire toi-même auprès de ta CPAM, jusqu'à deux ans après. C'est la caisse qui décide, pas ton patron. »
        d = night(im, tt, 11, 0.1)
        P.building(d, 500, FLOOR + 30, 380, 360, "CPAM", True)
        hx, hy, r = lina(d, 150, FLOOR + 40, 400, "happy", "smile", 0.6)
        a = lt - 0.2
        if 0 < a < 0.8: envelope(d, 220 + 260 * ease(a / 0.7), 640 - 80 * math.sin(min(1, a / 0.7) * math.pi), 0.9 * (1 - 0.6 * ease(a / 0.7))); s("whoosh", s0 + 0.2)
        tag(im, "DÉCLARE TOI-MÊME", 360, 180, lt - 0.05, WHITE, INK, 40, -3)
        tag(im, "JUSQU'À 2 ANS", 500, 300, tt - T(9, "deux"), GOLD, INK, 40, 3); s("ding", T(9, "deux"))
        c = tt - T(9, "caisse")
        if c > 0: E.slam_text(im, "LA CAISSE DÉCIDE", 400, 830, c, 48, MINT, -3); s("stamp", T(9, "caisse"))
    # ---------- clip 10 ----------
    elif name == "share":   # « Envoie ça à quelqu'un qui en bave au travail. »
        d = night(im, tt, 12, 0, "bricks")
        x0, y0, x1, y1 = P.phone(d, 200, 600, 0.7, (40, 60, 90))
        d.rounded_rectangle([x0 + 14, y0 + 40, x1 - 14, y0 + 110], 16, fill=GOLD); d.text(((x0 + x1) / 2, y0 + 75), "regarde ça", font=font(26), fill=INK, anchor="mm")
        pressed = lt > 0.35
        d.rounded_rectangle([x0 + 30, y1 - 110, x1 - 30, y1 - 40], 30, fill=(120, 120, 130) if pressed else CAFB)
        d.text(((x0 + x1) / 2, y1 - 75), "ENVOYÉ" if pressed else "ENVOYER", font=font(26), fill=WHITE, anchor="mm")
        if pressed: s("click", s0 + 0.35)
        a = tt - T(10, "quelqu'un")
        if a > 0:
            hx, hy, r = person(d, 560, FLOOR + 40, 400, "blue", "line", "flat", -0.5, "short", (50, 40, 34))
            cloud(d, 560, hy - r - 90, 0.6)
            if a < 0.6:
                px = 300 + 200 * ease(a / 0.6); py = 450 - 120 * math.sin(min(1, a / 0.6) * math.pi)
                d.polygon([(px - 30, py + 10), (px + 30, py - 14), (px - 8, py + 24)], fill=WHITE); s("swoosh", T(10, "quelqu'un"))
            else: s("ding", T(10, "quelqu'un") + 0.6)
        E.slam_text(im, "ENVOIE ÇA", 360, 170, lt - 0.02, 72, GOLD, -4); s("slam", s0)
    elif name == "ask":   # « Et toi, tu savais qu'une engueulade pouvait devenir un accident du travail ? »
        d = office(im, tt, False, 0.2)
        lina(d, 360, FLOOR + 40, 480, "dot", "smile", 0)
        E.slam_text(im, "ET TOI ?", 360, 180, lt - 0.02, 84, GOLD, -3); s("slam", s0)
        tag(im, "ENGUEULADE = ACCIDENT DU TRAVAIL ?", 360, 290, tt - T(10, "engueulade"), WHITE, INK, 28, 3); s("pop", T(10, "engueulade"))
    elif name == "comment":   # « Dis-le en commentaire, et abonne-toi. »
        d = night(im, tt, 12, 0, "bricks")
        lina(d, 160, FLOOR + 40, 380, "happy", "smile", 0.6)
        k = back((lt - 0.05) / 0.3)
        if k > 0.1:
            cx, cy = 490, 440
            d.rounded_rectangle([cx - 140 * k, cy - 100 * k, cx + 140 * k, cy + 80 * k], int(40 * k), fill=WHITE)
            d.polygon([(cx - 60 * k, cy + 78 * k), (cx - 100 * k, cy + 140 * k), (cx - 10 * k, cy + 78 * k)], fill=WHITE)
            for j in range(3): d.ellipse([cx - 70 + j * 70 - 15 * k, cy - 10 - 15 * k, cx - 70 + j * 70 + 15 * k, cy - 10 + 15 * k], fill=INK)
            s("plop", s0 + 0.05)
        tag(im, "DIS-LE EN COMMENTAIRE", 360, 200, lt - 0.05, GOLD, INK, 32, -2)
        a = tt - T(10, "abonne")
        if a > 0:
            kb = back(a / 0.2); pressed = a > 0.28; cx, cy = 490, 700
            if kb > 0.1:
                d.rounded_rectangle([cx - 160 * kb, cy - 55 * kb, cx + 160 * kb, cy + 55 * kb], int(28 * kb), fill=(120, 120, 130) if pressed else RECRED)
                d.text((cx, cy), "ABONNÉ" if pressed else "S'ABONNER", font=font(int(38 * min(1, kb))), fill=WHITE, anchor="mm")
            if pressed: s("click", T(10, "abonne") + 0.28); s("sparkle", T(10, "abonne") + 0.3)
    else:   # loop : « Parce que ce qui t'arrive au travail, la loi le prend au sérieux. » : retour dans la salle de réunion, Lina debout, protégée
        d = office(im, tt, True, 0.1)
        boss(d, 160, FLOOR + 40, 420, "dot", "flat", 0.6)
        lina(d, 530, FLOOR + 40, 420, "dot", "smile", -0.4)
        a = tt - T(10, "loi")
        if a > 0:
            k = back(a / 0.3)
            if k > 0.1: shield(d, 530, 330, 0.7 * min(1.05, k))
            s("shimmer", T(10, "loi"))
        E.slam_text(im, "CE QUI T'ARRIVE AU TRAVAIL", 360, 160, lt - 0.02, 38, WHITE, -3); s("slam", s0); s("riser", s0)
        E.slam_text(im, "LA LOI LE PREND AU SÉRIEUX", 360, 240, a, 38, GOLD, -2); s("cine_hit", T(10, "loi"))
    return im

def scene(V, name, im, lt, dur, tt, s0):
    return grade(scene_raw(V, name, im, lt, dur, tt, s0))

V = RB.Video("audio_X15", PLAN_DEF, KEYW, scene, hold=HOLD, bpm=88)
V.recut = False
if __name__ == "__main__":
    V.render(sys.argv[1])
