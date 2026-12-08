"""EXPLIQUÉ n° 21 au format REC : « Tu ris à une blague qui t'a blessé ? Pose ta limite » (07/12/2026).
Script à haute rétention (D-015), public d'abord (D-018). Voix Kev (audio_X25, 11 clips, 1 413 crédits validés). Histoire inventée (Inès, Julien).
Sources : Code du travail art. L1152-1 (agissements répétés, « pour objet ou pour effet ») et L1152-4 (prévention par l'employeur) ;
Code pénal art. 222-33-2 (légende seulement). « Peuvent être » : une blague isolée ne suffit pas, c'est le juge qui qualifie (légende).
Style : D-016, D-017. Aucune mention à l'image (elles vont dans la légende). Tout est dessiné par code (D-001).
v2 (08/12/2026) : nouveau style D-019 / D-020 (décors clairs light_kit.py, hook « flash », ambiance par scène). Voix inchangée.
Usage : python3 render_R21v2.py SORTIE.mp4
"""
import math, sys, random
from PIL import Image, ImageDraw, ImageFilter
from render_R14 import *          # helpers R09/R10/R11/R14
import render_R09 as R9
from render_R18 import spot, stage

R9.SUITS["ines"] = (96, 78, 110); R9.SKINS["ines"] = (196, 144, 108)
R9.SUITS["julien"] = (70, 82, 96); R9.SKINS["julien"] = (230, 192, 160)
R9.SUITS["chef"] = (56, 56, 64); R9.SKINS["chef"] = (204, 160, 124)
R9.SUITS["coll"] = (110, 96, 70); R9.SKINS["coll"] = (170, 118, 86)

KEYW = {"collègue", "moque", "réunion", "rit", "ris", "mal", "inès", "lundi", "julien", "blague", "lente", "secouer", "autres", "peur",
        "supporte", "problème", "rire", "d'accord", "chef", "image", "lenteur", "projet", "augmentation", "compter", "change", "crie",
        "n'insulte", "calmement", "n'apprécie", "d'arrêter", "dispute", "différence", "calme", "parler", "note", "date", "phrase",
        "témoins", "rh", "représentant", "répétés", "dégradent", "harcèlement", "moral", "rigolant", "arrêté", "suivant", "limite",
        "difficile", "comptes", "blessent", "toi", "remarque", "recadrer", "commentaire", "abonne-toi", "gentil", "accepter"}
HOLD = {k: 0.25 for k in range(10)}

PLAN_DEF = [(0, None, 1, "hook"), (0, "Tout", 1, "laugh"), (0, "Et", 1, "youlaugh"), (0, "Alors", 1, "hurt"),
            (1, None, 1, "ines"), (1, "Chaque", 1, "joke"),
            (2, None, 1, "laughs"), (2, "Elle", 2, "fear"),
            (3, None, 1, "problem"), (3, "Et", 1, "image"),
            (4, None, 1, "stakes"),
            (5, None, 1, "change"), (5, "Elle", 1, "calm"), (5, "dit", 1, "say"), (5, "Merci", 1, "stop"),
            (6, None, 1, "nofight"), (6, "Il", 1, "diff"),
            (7, None, 1, "notes"), (7, "Et", 1, "hr"),
            (8, None, 1, "law"), (8, "Même", 1, "even"),
            (9, None, 1, "stopped"), (9, "Et", 1, "project"), (9, "Poser", 1, "limit"),
            (10, None, 1, "share"), (10, "toi,", 1, "askyou"), (10, "Dis-le", 1, "comment"), (10, "Parce", 1, "loop")]

def ines(d, x, feet, h=400, eyes="dot", mouth="smile", look=0.0, **kw):
    return person(d, x, feet, h, "ines", eyes, mouth, look, "bob", (30, 22, 20), **kw)
def julien(d, x, feet, h=400, eyes="dot", mouth="smirk", look=0.0, **kw):
    return person(d, x, feet, h, "julien", eyes, mouth, look, "short", (150, 110, 70), **kw)
def chef(d, x, feet, h=400, eyes="dot", mouth="flat", look=0.0, **kw):
    return person(d, x, feet, h, "chef", eyes, mouth, look, "short", (120, 120, 126), glasses=True, **kw)
def coll(d, x, feet, h=400, eyes="happy", mouth="big", look=0.0, **kw):
    return person(d, x, feet, h, "coll", eyes, mouth, look, "short", (26, 20, 18), **kw)

# ---------- décors ----------
def meeting(im, tt, dim=0.0):
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, FLOOR + 40], fill=(60, 66, 78)); d.rectangle([0, FLOOR + 40, W, H], fill=(46, 48, 58))
    d.rectangle([140, 120, 580, 360], fill=(226, 230, 236)); d.rectangle([140, 120, 580, 360], outline=(90, 94, 110), width=10)
    for j, hh in enumerate((90, 140, 60, 170)): d.rectangle([200 + j * 90, 330 - hh, 250 + j * 90, 330], fill=(120, 140, 170))
    if dim: im.paste(Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), dim))
    return ImageDraw.Draw(im)

def mtable(d, y=800):
    d.rounded_rectangle([10, y, 710, y + 34], 10, fill=(150, 116, 86)); d.rectangle([10, y + 30, 710, H], fill=(84, 64, 50))
    for x in (130, 330, 560): d.rounded_rectangle([x - 40, y - 8, x + 40, y + 6], 4, fill=(236, 236, 240))

def room_people(d, imouth="smile", ieyes="dot", jm="big", je="happy", cm="flat", others="big"):
    coll(d, 90, FLOOR + 170, 380, "happy" if others == "big" else "dot", others, 0.3)
    chef(d, 250, FLOOR + 170, 410, "dot", cm, 0.3)
    ines(d, 440, FLOOR + 170, 400, ieyes, imouth, -0.2)
    julien(d, 630, FLOOR + 170, 410, je, jm, -0.6)

def has(im, x, y, a, size=30):
    bubble(im, "HA HA", x, y, a, size, "left" if x > 360 else "right")

LAUGHS = [(150, 330), (560, 300), (330, 230), (90, 470), (620, 470), (450, 400)]

def big_num(im, txt, x, y, a, size=110, col=GOLD):
    if a < 0: return
    d = ImageDraw.Draw(im); k = back(a / 0.25) if a < 0.25 else 1.0
    if k > 0.1: d.text((x + 5, y + 7), txt, font=font(int(size * k)), fill=(0, 0, 0), anchor="mm"); d.text((x, y), txt, font=font(int(size * k)), fill=col, anchor="mm", stroke_width=5, stroke_fill=(12, 10, 16))

def sticky(im, txt, x, y, a, rot=-8, col=(236, 206, 110)):
    if a < 0: return
    k = back(a / 0.25) if a < 0.25 else 1.0
    f = font(30); tw = f.getlength(txt)
    lay = Image.new("RGBA", (int(tw + 50), 80), (0, 0, 0, 0)); q = ImageDraw.Draw(lay)
    q.rectangle([4, 4, lay.width - 4, 76], fill=col + (255,)); q.text((lay.width / 2, 40), txt, font=f, fill=INK + (255,), anchor="mm")
    lay = lay.rotate(rot, expand=True, resample=Image.BICUBIC)
    lay = lay.resize((max(1, int(lay.width * k)), max(1, int(lay.height * k))), Image.BILINEAR)
    im.paste(lay, (int(x - lay.width / 2), int(y - lay.height / 2)), lay)

def doc(d, x, y, s, title, rows=4, col=CAFB, w0=300, h0=380):
    w, h = w0 * s, h0 * s
    d.rounded_rectangle([x - w / 2 + 8, y - h / 2 + 10, x + w / 2 + 8, y + h / 2 + 10], int(12 * s), fill=(0, 0, 0))
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], int(12 * s), fill=PAPER)
    d.rectangle([x - w / 2, y - h / 2, x + w / 2, y - h / 2 + 56 * s], fill=col)
    d.text((x, y - h / 2 + 28 * s), title, font=font(int(24 * s)), fill=WHITE, anchor="mm")
    for j in range(rows): d.line([(x - w / 2 + 24 * s, y - h / 2 + (100 + j * 42) * s), (x + w / 2 - (40 + 30 * (j % 2)) * s, y - h / 2 + (100 + j * 42) * s)], fill=(190, 190, 200), width=max(2, int(6 * s)))
    return x - w / 2, y - h / 2, x + w / 2, y + h / 2

def crack(d, hx, hy, r, k):
    if k <= 0: return
    pts = [(hx - r * 0.1, hy - r), (hx + r * 0.08, hy - r * 0.6), (hx - r * 0.12, hy - r * 0.2), (hx + r * 0.1, hy + r * 0.2), (hx - r * 0.05, hy + r * 0.6)]
    n = max(2, int(len(pts) * min(1, k))); d.line(pts[:n], fill=(40, 30, 30), width=max(3, int(r * 0.06)))

def scene_raw(V, name, im, lt, dur, tt, s0):
    s, T = V.sfx, V.T
    d = ImageDraw.Draw(im)
    # ---------- clip 0 ----------
    if name == "hook":   # « Un collègue se moque de toi en réunion. »
        d = meeting(im, tt, 0.1); room_people(d, "smile", "dot", "big", "happy", "flat", "smile"); mtable(d)
        V.hook_sounds()
        a = tt - T(0, "moque")
        if a > 0:
            bubble(im, "T'ES TROP LENTE !", 470, 230, a, 34, "right"); s("pop", T(0, "moque"))
        tag(im, "EN RÉUNION", 200, 120, tt - T(0, "réunion"), WHITE, INK, 30, -3)
    elif name == "laugh":   # « Tout le monde rit. »
        d = meeting(im, tt, 0.1); room_people(d, "smile", "dot", "big", "happy", "big", "big"); mtable(d)
        for j, (x, y) in enumerate(LAUGHS):
            e = lt - 0.05 - j * 0.12
            has(im, x, y, e, 28); s("pop", s0 + 0.05 + j * 0.12, key=("ha", j))
    elif name == "youlaugh":   # « Et toi aussi, tu ris. »
        d = meeting(im, tt, 0.15); room_people(d, "big", "happy", "big", "happy", "big", "big"); mtable(d)
        for j, (x, y) in enumerate(LAUGHS[:4]): has(im, x, y, 1.0, 26)
        tag(im, "ET TOI AUSSI", 440, 380, tt - T(0, "ris") + 0.2, GOLD, INK, 36, -3); s("plop", T(0, "ris"))
    elif name == "hurt":   # « Alors que ça t'a fait mal. »
        d = meeting(im, tt, 0.55)
        hx, hy, r = ines(d, 360, FLOOR + 260, 600, "line", "smile", 0)
        crack(d, hx, hy, r, (tt - T(0, "mal")) / 0.3)
        s("hit", s0); s("heartbeat", s0 + 0.1); s("glitch", T(0, "mal"))
        tag(im, "ÇA T'A FAIT MAL", 360, 150, tt - T(0, "mal"), CORAL, WHITE, 42, -3)
    # ---------- clip 1 ----------
    elif name == "ines":   # « Voici Inès. »
        d = office(im, tt, False, 0.1)
        ines(d, 360, FLOOR + 140, 420, "dot", "smile", 0)
        tag(im, "INÈS · 31 ANS", 360, 240, lt - 0.1, GOLD, INK, 40, -3); s("pop", s0 + 0.1)
    elif name == "joke":   # « Chaque lundi, en réunion, Julien lance la même blague : elle est trop lente, il faudrait la secouer. »
        d = meeting(im, tt, 0.2); room_people(d, "smile", "dot", "smirk", "dot", "flat", "smile"); mtable(d)
        P.calendar(d, 110, 170, 0.55, "", "LUNDI"); s("whoosh", s0)
        tag(im, "JULIEN", 630, 330, tt - T(1, "Julien"), WHITE, INK, 30, 3); s("pop", T(1, "Julien"))
        bubble(im, "TROP LENTE !", 470, 200, tt - T(1, "lente"), 36, "right"); s("plop", T(1, "lente"))
        bubble(im, "FAUT LA SECOUER !", 420, 110 + 0, tt - T(1, "secouer"), 30, "right"); s("plop", T(1, "secouer"))
    # ---------- clip 2 ----------
    elif name == "laughs":   # « Elle rit avec les autres. »
        d = meeting(im, tt, 0.15); room_people(d, "big", "happy", "big", "happy", "big", "big"); mtable(d)
        for j, (x, y) in enumerate(LAUGHS[:5]): has(im, x, y, lt - j * 0.1, 26)
        s("pop", s0 + 0.1)
        tag(im, "ELLE RIT", 440, 900, lt - 0.1, GOLD, INK, 36, 2)
    elif name == "fear":   # « Elle a peur de passer pour celle qui ne supporte rien. »
        d = meeting(im, tt, 0.5)
        ines(d, 360, FLOOR + 200, 480, "wide", "smile", 0, sweat=True)
        tag(im, "PEUR", 360, 150, lt - 0.05, CORAL, WHITE, 40, -3); s("heartbeat", s0)
        sticky(im, "SUSCEPTIBLE ?", 360, 380, tt - T(2, "supporte"), -6); s("stamp", T(2, "supporte"))
    # ---------- clip 3 ----------
    elif name == "problem":   # « Le problème : à force de rire, elle lui fait croire que c'est d'accord. »
        d = meeting(im, tt, 0.25)
        ines(d, 220, FLOOR + 160, 400, "happy", "big", 0.4); julien(d, 520, FLOOR + 160, 420, "happy", "big", -0.4)
        tag(im, "LE PROBLÈME", 360, 150, lt - 0.05, RECRED, WHITE, 40, -3); s("sting", s0)
        a = tt - T(3, "d'accord")
        if a > 0: thought_ok = True; bubble(im, "ELLE EST D'ACCORD", 520, 300, a, 30, "right"); P.checkbox(d, 520, 400, 30, a / 0.3); s("ui_tick", T(3, "d'accord"))
    elif name == "image":   # « Et devant le chef, cette image de lenteur lui colle à la peau. »
        d = meeting(im, tt, 0.25)
        chef(d, 180, FLOOR + 160, 430, "dot", "flat", 0.5); ines(d, 500, FLOOR + 160, 410, "dot", "flat", -0.3)
        a = tt - T(3, "lenteur")
        if a > 0:
            p = ease(a / 0.4); sticky(im, "LENTE", 650 - 150 * p, 200 + 230 * p, 1.0, -10); s("swoosh", T(3, "lenteur"))
            if p >= 1: s("stamp", T(3, "lenteur") + 0.4)
        tag(im, "DEVANT LE CHEF", 200, 160, tt - T(3, "chef"), WHITE, INK, 32, -3)
    # ---------- clip 4 ----------
    elif name == "stakes":   # « Quand on choisit qui aura le prochain projet, ou la prochaine augmentation, cette image peut compter. »
        d = office(im, tt, True, 0.3)
        ines(d, 180, FLOOR + 140, 380, "dot", "flat", 0.4); sticky(im, "LENTE", 180, 470, 1.0, -10)
        coll(d, 540, FLOOR + 140, 380, "dot", "smile", -0.4)
        a = tt - T(4, "projet")
        if a > 0:
            k = back(a / 0.3) if a < 0.3 else 1.0; doc(d, 360, 230, 0.45 * k + 0.01, "PROJET", 3, CAFB); s("pop", T(4, "projet"))
        b = tt - T(4, "augmentation")
        if b > 0: tag(im, "+ AUGMENTATION", 360, 420, b, MINT, WHITE, 32, 3); s("cash", T(4, "augmentation"))
        c = tt - T(4, "compter")
        if c > 0:
            p = ease(c / 0.5); doc(d, 360 + 180 * p, 230 + 80 * p, 0.45, "PROJET", 3, CAFB); s("whoosh", T(4, "compter"))
            tag(im, "ÇA PEUT COMPTER", 360, 900, c, GOLD, INK, 38, -2)
    # ---------- clip 5 ----------
    elif name == "change":   # « Alors Inès change une chose. »
        d = office(im, tt, False, 0.15)
        a = tt - T(5, "change")
        ines(d, 360, FLOOR + 140 - (20 * ease(a / 0.3) if a > 0 else 0), 430, "dot", "flat", 0)
        tag(im, "UNE SEULE CHOSE", 360, 220, a, GOLD, INK, 40, -3)
        if a > 0: s("riser", T(5, "change"))
    elif name == "calm":   # « Elle ne crie pas, elle n'insulte personne. »
        d = office(im, tt, False, 0.25)
        ines(d, 360, FLOOR + 140, 420, "dot", "flat", 0)
        for j, (w, lab, x) in enumerate((("crie", "CRIER", 190), ("n'insulte", "INSULTER", 530))):
            e = tt - T(5, w)
            if e > 0: tag(im, lab, x, 260, e, (120, 124, 140), WHITE, 34, (-3, 3)[j]); E.cross(d, x, 260, 60, (e - 0.2) / 0.3); s("buzzer", T(5, w) + 0.2, key=("x", j))
    elif name == "say":   # « Elle dit juste, calmement : je n'apprécie pas cette blague. »
        d = meeting(im, tt, 0.2); room_people(d, "flat", "dot", "smirk", "dot", "flat", "smile"); mtable(d)
        tag(im, "CALMEMENT", 200, 140, tt - T(5, "calmement"), MINT, WHITE, 32, -3)
        bubble(im, "JE N'APPRÉCIE PAS CETTE BLAGUE.", 360, 250, tt - T(5, "n'apprécie"), 26, "right"); s("plop", T(5, "n'apprécie"))
    elif name == "stop":   # « Merci d'arrêter. »
        d = meeting(im, tt, 0.2); room_people(d, "flat", "dot", "o", "wide", "flat", "flat"); mtable(d)
        bubble(im, "MERCI D'ARRÊTER.", 400, 250, lt - 0.02, 36, "right"); s("plop", s0)
        s("cine_hit", s0 + 0.3)
        tag(im, "SILENCE", 360, 900, lt - 0.5, WHITE, INK, 34, 2)
    # ---------- clip 6 ----------
    elif name == "nofight":   # « Pas besoin de transformer chaque remarque en dispute. »
        d = stage(im, tt, 360, 0.1)
        E.slam_text(im, "DISPUTE", 360, 420, tt - T(6, "dispute"), 80, CORAL, -3); s("slam", T(6, "dispute"))
        E.cross(d, 360, 420, 170, (tt - T(6, "dispute") - 0.3) / 0.3) if tt > T(6, "dispute") + 0.3 else None
        if tt > T(6, "dispute") + 0.3: s("buzzer", T(6, "dispute") + 0.3)
        tag(im, "PAS BESOIN", 360, 200, lt - 0.05, WHITE, INK, 38, -3); s("whoosh", s0)
    elif name == "diff":   # « Il y a une différence entre rester calme et avoir peur de parler. »
        d = night(im, tt, 21, 0.3, "bricks")
        d.line([(360, 140), (360, 880)], fill=(200, 200, 210), width=4)
        a = tt - T(6, "calme"); b = tt - T(6, "peur")
        if a > 0: ines(d, 190, FLOOR + 120, 340, "dot", "smile", 0); tag(im, "CALME", 190, 220, a, MINT, WHITE, 38, -3); s("ding", T(6, "calme"))
        if b > 0: ines(d, 530, FLOOR + 120, 340, "wide", "flat", 0, sweat=True); tag(im, "PEUR", 530, 220, b, CORAL, WHITE, 38, 3); s("buzzer", T(6, "peur"))
        tag(im, "PAS PAREIL", 360, 480, b - 0.3, GOLD, INK, 34, 0)
    # ---------- clip 7 ----------
    elif name == "notes":   # « Si ça continue, elle note tout : la date, la phrase, les témoins. »
        d = office(im, tt, True, 0.3)
        x0, y0, x1, y1 = list_paper(d, 360, 480, 1.5, ())
        d.rectangle([x0 + 10, y0 + 10, x1 - 10, y0 + 90], fill=PAPER); d.text((360, y0 + 54), "NOTES", font=font(48), fill=INK, anchor="mm")
        for j, (w, lab) in enumerate((("date", "LUNDI 14 H"), ("phrase", "« TROP LENTE »"), ("témoins", "TÉMOINS : 3"))):
            e = tt - T(7, w)
            if e > 0:
                txt = lab[:max(1, int(len(lab) * min(1, e / 0.4)))]
                d.text((x0 + 40, y0 + 160 + j * 75), txt, font=font(34), fill=(30, 50, 120), anchor="lm"); s("type", T(7, w), key=("t", j))
        tag(im, "ELLE NOTE TOUT", 360, 150, tt - T(7, "note"), GOLD, INK, 36, -3)
    elif name == "hr":   # « Et elle en parle aux RH, ou à un représentant du personnel. »
        d = office(im, tt, False, 0.25)
        d.rounded_rectangle([440, 300, 660, FLOOR + 40], 8, fill=(120, 90, 70)); d.ellipse([620, 560, 640, 580], fill=GOLD)
        d.rounded_rectangle([480, 340, 620, 400], 8, fill=WHITE); d.text((550, 370), "RH", font=font(36), fill=INK, anchor="mm")
        ines(d, 260, FLOOR + 140, 400, "dot", "flat", 0.6)
        s("step", s0 + 0.1); s("ring", T(7, "RH"))
        tag(im, "OU UN REPRÉSENTANT DU PERSONNEL", 360, 180, tt - T(7, "représentant"), WHITE, INK, 26, -2)
    # ---------- clip 8 ----------
    elif name == "law":   # « Bon à savoir : au travail, des propos répétés qui dégradent tes conditions de travail peuvent être du harcèlement moral. »
        d = office(im, tt, True, 0.35)
        tag(im, "BON À SAVOIR", 360, 150, lt - 0.05, GOLD, INK, 38, -3); s("ding", s0)
        a = tt - T(8, "répétés")
        for j in range(4):
            e = a - j * 0.18
            if e > 0: has(im, 140 + j * 150, 300 + (j % 2) * 60, e, 24); s("pop", T(8, "répétés") + j * 0.18, key=("r", j))
        tag(im, "RÉPÉTÉS", 360, 450, a, WHITE, INK, 34, 2)
        b = tt - T(8, "harcèlement")
        if b > 0:
            k = back(b / 0.3) if b < 0.3 else 1.0
            doc(d, 360, 690, 0.8 * k + 0.01, "CODE DU TRAVAIL", 4, CAFB); s("stamp", T(8, "harcèlement"))
            tag(im, "HARCÈLEMENT MORAL ?", 360, 900, b - 0.2, RECRED, WHITE, 36, -2)
    elif name == "even":   # « Même s'ils sont dits en rigolant. »
        d = stage(im, tt, 360, 0.1)
        has(im, 360, 380, lt - 0.02, 60); s("pop", s0)
        E.slam_text(im, "MÊME EN RIGOLANT", 360, 620, tt - T(8, "rigolant"), 58, GOLD, -3); s("slam", T(8, "rigolant"))
    # ---------- clip 9 ----------
    elif name == "stopped":   # « Julien a arrêté. »
        d = meeting(im, tt, 0.15); room_people(d, "smile", "dot", "flat", "dot", "flat", "smile"); mtable(d)
        tag(im, "PLUS DE BLAGUE", 470, 200, tt - T(9, "arrêté"), MINT, WHITE, 36, -3); s("ding", T(9, "arrêté"))
    elif name == "project":   # « Et Inès a eu le projet suivant. »
        d = office(im, tt, True, 0.15)
        ines(d, 220, FLOOR + 140, 400, "happy", "smile", 0.5)
        a = tt - T(9, "projet")
        p = ease(a / 0.5) if a > 0 else 0
        doc(d, 620 - 300 * p, 260 + 120 * p, 0.5, "PROJET", 3, CAFB)
        if a > 0: s("swoosh", T(9, "projet")); s("sparkle", T(9, "projet") + 0.5)
        tag(im, "LE PROJET SUIVANT", 360, 160, tt - T(9, "suivant"), GOLD, INK, 36, -3)
    elif name == "limit":   # « Poser une limite, ce n'est pas être difficile. C'est montrer que tu comptes aussi. »
        d = stage(im, tt, 360, 0.1)
        a = ease((lt - 0.05) / 0.5)
        d.line([(120, 640), (120 + 480 * a, 640)], fill=GOLD, width=12)
        ines(d, 360, FLOOR + 100, 380, "dot", "smile", 0)
        E.slam_text(im, "UNE LIMITE", 360, 200, tt - T(9, "limite"), 70, GOLD, -3); s("slam", T(9, "limite"))
        tag(im, "TU COMPTES AUSSI", 360, 880, tt - T(9, "comptes"), MINT, WHITE, 38, 2); s("sparkle", T(9, "comptes"))
    # ---------- clip 10 ----------
    elif name == "share":   # « Envoie ça à quelqu'un qui rit à des blagues qui le blessent. »
        d = night(im, tt, 12, 0, "bricks")
        x0, y0, x1, y1 = P.phone(d, 200, 600, 0.7, (40, 60, 90))
        d.rounded_rectangle([x0 + 14, y0 + 40, x1 - 14, y0 + 110], 16, fill=GOLD); d.text(((x0 + x1) / 2, y0 + 75), "pour toi", font=font(26), fill=INK, anchor="mm")
        pressed = lt > 0.35
        d.rounded_rectangle([x0 + 30, y1 - 110, x1 - 30, y1 - 40], 30, fill=(120, 120, 130) if pressed else CAFB)
        d.text(((x0 + x1) / 2, y1 - 75), "ENVOYÉ" if pressed else "ENVOYER", font=font(26), fill=WHITE, anchor="mm")
        if pressed: s("click", s0 + 0.35)
        a = tt - T(10, "rit")
        if a > 0: coll(d, 540, FLOOR + 40, 400, "line", "big", -0.5); s("ding", T(10, "rit"))
        E.slam_text(im, "ENVOIE ÇA", 360, 170, lt - 0.02, 72, GOLD, -4); s("slam", s0)
        tag(im, "À QUI RIT POUR NE PAS GÊNER", 360, 900, tt - T(10, "blessent"), WHITE, INK, 28, 2)
    elif name == "askyou":   # « Et toi, quelle remarque tu n'as jamais osé recadrer ? »
        d = stage(im, tt, 360, 0.1)
        R9.adult(d, 360, FLOOR + 40, 420, (90, 96, 110), "dot", "flat", 0, "short", (40, 30, 26))
        E.slam_text(im, "ET TOI ?", 360, 170, lt - 0.02, 84, GOLD, -3); s("slam", s0)
        tag(im, "QUELLE REMARQUE ?", 360, 290, tt - T(10, "remarque"), WHITE, INK, 34, 3); s("pop", T(10, "remarque"))
    elif name == "comment":   # « Dis-le en commentaire, et abonne-toi. »
        d = night(im, tt, 12, 0, "bricks")
        ines(d, 160, FLOOR + 40, 380, "happy", "smile", 0.6)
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
    else:   # loop : « Parce qu'être gentil, ce n'est pas tout accepter. » → retour en réunion ; Julien ouvre la bouche, Inès le regarde, il se tait
        d = meeting(im, tt, 0.1)
        b = tt - T(10, "accepter")
        room_people(d, "smile" if b < 0 else "flat", "dot", "big" if b < 0 else "flat", "happy" if b < 0 else "dot", "flat", "smile"); mtable(d)
        tag(im, "GENTIL, PAS TOUT ACCEPTER", 360, 150, tt - T(10, "gentil"), GOLD, INK, 34, -3); s("riser", s0)
        if b < 0: bubble(im, "T'ES TROP…", 470, 300, lt - 0.3, 34, "right")
        else: s("cine_hit", T(10, "accepter"))
    return im

import light_kit as LK
from light_kit import grade_light
_SEEN = []
def _rec(fn):
    def w(*a, **k): _SEEN.append(fn.__name__); return fn(*a, **k)
    w.__name__ = fn.__name__; return w
night, stage, road_bg, map_bg, resto, cafe, meeting, office = (_rec(f) for f in (LK.night, LK.stage, LK.road_bg, LK.map_bg, LK.resto, LK.cafe, LK.meeting, LK.office))   # D-019 : décors clairs

def scene(V, name, im, lt, dur, tt, s0):
    return grade_light(scene_raw(V, name, im, lt, dur, tt, s0))

V = RB.Video("audio_X25", PLAN_DEF, KEYW, scene, hold=HOLD, bpm=88)
V.recut = False
V.light = True; V.hook_style = "flash"
_KIND = {'meeting': 'bureau', 'office': 'bureau', 'night': 'home', 'stage': 'none'}
class _Stub: sfx = staticmethod(lambda *a, **k: None); hook_sounds = staticmethod(lambda *a, **k: None); T = V.T
def _deco(a, nm, b):   # décor réellement utilisé par le plan (passe à blanc à mi-plan)
    _SEEN.clear(); t = (a + b) / 2
    try: scene_raw(_Stub, nm, Image.new("RGB", (W, H)), t - a, b - a, t, a)
    except Exception: pass
    return _SEEN[0] if _SEEN else ""
V.bed = [(a, b, _KIND.get(_deco(a, nm, b), "none")) for a, nm, k, b in V.PLANS]; V.bed_gain = 0.45   # D-020
V.score = [(0.0, V.TOTAL, 0.8)]; V.score_kind = "bright"; V.score_gain = 0.22
if __name__ == "__main__":
    V.render(sys.argv[1])
