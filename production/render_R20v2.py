"""EXPLIQUÉ n° 20 au format REC : « Ton pote te doit 300 € depuis huit mois » (07/12/2026).
Script à haute rétention (D-015), public d'abord (D-018). Voix Kev (audio_X24, 11 clips, 1 310 crédits validés). Histoire inventée (Nadia et Théo).
Sources : Code civil art. 1359 (au-delà de 1 500 €, un écrit est en principe exigé pour prouver un acte juridique) ; art. 2224
(prescription de droit commun : cinq ans). « En principe » et « en général » : des exceptions existent (légende).
Style : D-016, D-017. Aucune mention à l'image (elles vont dans la légende). Tout est dessiné par code (D-001).
v2 (08/12/2026) : nouveau style D-019 / D-020 (décors clairs light_kit.py, hook « whip », ambiance par scène). Voix inchangée.
Usage : python3 render_R20v2.py SORTIE.mp4
"""
import math, sys, random
from PIL import Image, ImageDraw, ImageFilter
from render_R14 import *          # helpers R09/R10/R11/R14
import render_R09 as R9
from render_R18 import spot, stage

R9.SUITS["nadia"] = (112, 66, 74); R9.SKINS["nadia"] = (198, 146, 110)
R9.SUITS["theo2"] = (64, 84, 76); R9.SKINS["theo2"] = (226, 186, 154)
R9.SUITS["guest"] = (80, 80, 92); R9.SKINS["guest"] = (190, 150, 120)

KEYW = {"pote", "300", "euros", "huit", "mois", "resto", "téléphone", "rien", "habitude", "nadia", "avril", "prêté", "théo", "finir",
        "mot", "l'argent", "n'ose", "radine", "perdre", "ami", "problème", "silence", "revient", "rancœur", "confronter", "seule",
        "seul", "lendemain", "calmement", "faits", "reproche", "besoin", "rembourser", "date", "précise", "échéancier", "50",
        "message", "1", "500", "écrit", "prêt", "reconnaissance", "dette", "signée", "toujours", "cinq", "ans", "justice", "six",
        "fois", "amis", "d'argent", "argent", "toi", "combien", "commentaire", "abonne-toi", "taire", "personne"}
HOLD = {k: 0.25 for k in range(10)}

PLAN_DEF = [(0, None, 1, "hook"), (0, "soir", 1, "phone"), (0, "Toi", 1, "silent"),
            (1, None, 1, "nadia"), (1, "En", 1, "lend"), (1, "Depuis", 1, "months"),
            (2, None, 1, "dare"), (2, "peur", 1, "fear"),
            (3, None, 1, "cost"), (3, "Et", 1, "grudge"),
            (4, None, 1, "decide"), (4, "Pas", 1, "private"),
            (5, None, 1, "facts"), (5, "avril", 1, "say"), (5, "J'en", 1, "need"), (5, "Tu", 1, "when"),
            (6, None, 1, "plan"), (6, "Puis", 1, "confirm"),
            (7, None, 1, "law"), (7, "Une", 1, "iou"),
            (8, None, 1, "five"),
            (9, None, 1, "repay"), (9, "Et", 1, "friends"), (9, "Souvent", 1, "dare2"),
            (10, None, 1, "share"), (10, "toi,", 1, "askyou"), (10, "Dis-le", 1, "comment"), (10, "Parce", 1, "loop")]

def nadia(d, x, feet, h=400, eyes="dot", mouth="smile", look=0.0, **kw):
    return person(d, x, feet, h, "nadia", eyes, mouth, look, "long", (36, 24, 20), **kw)
def theo2(d, x, feet, h=400, eyes="dot", mouth="smile", look=0.0, **kw):
    return person(d, x, feet, h, "theo2", eyes, mouth, look, "short", (120, 84, 50), **kw)

MONTHS = ("AVR", "MAI", "JUIN", "JUIL", "AOÛT", "SEPT", "OCT", "NOV", "DÉC")
# ---------- décors ----------
def resto(im, tt, dim=0.0):
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, H], fill=(70, 50, 44))
    for j in range(9): d.rectangle([j * 84, 0, j * 84 + 6, FLOOR], fill=(80, 58, 50))
    d.rectangle([0, FLOOR - 20, W, H], fill=(52, 38, 34))
    for x in (180, 540):
        d.line([(x, 0), (x, 150)], fill=(30, 24, 22), width=4); d.chord([x - 70, 120, x + 70, 210], 180, 360, fill=(214, 170, 96))
    d = spot(im, 360, 160, 360, 40)
    if dim: im.paste(Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), dim))
    return ImageDraw.Draw(im)

def table_(d, y=800):
    d.rounded_rectangle([20, y, 700, y + 36], 10, fill=(150, 104, 76)); d.rectangle([20, y + 30, 700, H], fill=(70, 46, 36))
    for x in (200, 520): d.ellipse([x - 70, y + 4, x + 70, y + 28], fill=(250, 250, 250)); d.ellipse([x - 40, y + 8, x + 40, y + 24], fill=(190, 120, 80))
    for x in (300, 420): d.rectangle([x - 10, y - 60, x + 10, y + 10], fill=(200, 210, 220)); d.rectangle([x - 10, y - 30, x + 10, y + 10], fill=(150, 40, 50))

def cafe(im, tt, dim=0.0):
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, H], fill=(64, 72, 70))
    d.rectangle([60, 160, 660, 520], fill=(120, 150, 160)); d.rectangle([60, 160, 660, 520], outline=(40, 46, 46), width=14); d.line([(360, 160), (360, 520)], fill=(40, 46, 46), width=10)
    d.rectangle([0, FLOOR - 20, W, H], fill=(54, 50, 46))
    if dim: im.paste(Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), dim))
    return ImageDraw.Draw(im)

def small_table(d, cx=360, y=760):
    d.rounded_rectangle([cx - 150, y, cx + 150, y + 26], 10, fill=(150, 110, 80)); d.rectangle([cx - 10, y + 26, cx + 10, y + 200], fill=(110, 80, 60))
    for x in (cx - 70, cx + 70): d.rounded_rectangle([x - 20, y - 40, x + 20, y + 2], 6, fill=(240, 236, 228))

def thought(im, txt, x, y, a, size=34):
    if a < 0: return
    d = ImageDraw.Draw(im); k = back(a / 0.25) if a < 0.25 else 1.0
    f = font(int(size * min(1, k))); tw = f.getlength(txt); w, h = (tw + 70), size * 2.4
    w, h = w * k, h * k
    d.ellipse([x - w / 2, y - h / 2, x + w / 2, y + h / 2], fill=WHITE)
    for j, r in enumerate((16, 10)): d.ellipse([x - 20 - j * 26 - r, y + h / 2 + 10 + j * 26 - r, x - 20 - j * 26 + r, y + h / 2 + 10 + j * 26 + r], fill=WHITE)
    if k > 0.6: d.text((x, y), txt, font=f, fill=INK, anchor="mm")

def say(im, txt, x, y, a, size=34, tail="left"):
    bubble(im, txt, x, y, a, size, tail)

def doc(d, x, y, s, title, rows=4, col=CAFB, w0=300, h0=380):
    w, h = w0 * s, h0 * s
    d.rounded_rectangle([x - w / 2 + 8, y - h / 2 + 10, x + w / 2 + 8, y + h / 2 + 10], int(12 * s), fill=(0, 0, 0))
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], int(12 * s), fill=PAPER)
    d.rectangle([x - w / 2, y - h / 2, x + w / 2, y - h / 2 + 56 * s], fill=col)
    d.text((x, y - h / 2 + 28 * s), title, font=font(int(24 * s)), fill=WHITE, anchor="mm")
    for j in range(rows): d.line([(x - w / 2 + 24 * s, y - h / 2 + (100 + j * 42) * s), (x + w / 2 - (40 + 30 * (j % 2)) * s, y - h / 2 + (100 + j * 42) * s)], fill=(190, 190, 200), width=max(2, int(6 * s)))
    return x - w / 2, y - h / 2, x + w / 2, y + h / 2

def big_num(im, txt, x, y, a, size=110, col=GOLD):
    if a < 0: return
    d = ImageDraw.Draw(im); k = back(a / 0.25) if a < 0.25 else 1.0
    if k > 0.1: d.text((x + 5, y + 7), txt, font=font(int(size * k)), fill=(0, 0, 0), anchor="mm"); d.text((x, y), txt, font=font(int(size * k)), fill=col, anchor="mm", stroke_width=5, stroke_fill=(12, 10, 16))

def msg(d, x0, x1, y, txt, mine, a, size=24):
    if a < 0: return
    f = font(size); tw = f.getlength(txt); w = tw + 40; k = ease(a / 0.2)
    if mine: bx1 = x1 - 14; bx0 = bx1 - w; col = (60, 120, 200); fg = WHITE
    else: bx0 = x0 + 14; bx1 = bx0 + w; col = (230, 230, 236); fg = INK
    yy = y + 20 * (1 - k)
    d.rounded_rectangle([bx0, yy - 28, bx1, yy + 28], 22, fill=col); d.text(((bx0 + bx1) / 2, yy), txt, font=f, fill=fg, anchor="mm")

def couple_resto(d, nm="flat", tm="smile", n_eyes="dot", t_eyes="dot", tlook=0.0):
    nadia(d, 200, FLOOR + 170, 440, n_eyes, nm, 0.5)
    theo2(d, 520, FLOOR + 170, 440, t_eyes, tm, tlook)

def scene_raw(V, name, im, lt, dur, tt, s0):
    s, T = V.sfx, V.T
    d = ImageDraw.Draw(im)
    # ---------- clip 0 ----------
    if name == "hook":   # « Ton pote te doit 300 euros depuis huit mois. »
        d = resto(im, tt, 0.1); couple_resto(d, "flat", "big", "dot", "happy", -0.4); table_(d)
        V.hook_sounds(); s("heartbeat", 0.4)
        a = tt - T(0, "300")
        if a > 0:
            k = 0.7 + 0.3 * min(1, (tt - T(0, "300")) / 1.4)
            thought(im, "300 € · 8 MOIS" if tt > T(0, "huit") else "300 €", 300, 250, a, int(50 * k)); s("ding", T(0, "300"))
        im = pulse(im, 0.12 * abs(math.sin(lt * 5)), RECRED)
    elif name == "phone":   # « Et ce soir, au resto, il montre son nouveau téléphone à tout le monde. »
        d = resto(im, tt, 0.1); couple_resto(d, "flat", "big", "dot", "happy", -0.4)
        a = tt - T(0, "montre")
        py = 700 - 280 * ease(a / 0.4) if a > 0 else 700
        x0, y0, x1, y1 = P.phone(d, 600, py, 0.42, (70, 110, 170))
        table_(d)
        if a > 0: rays(im, 600, py, a - 0.2, (255, 230, 150), 12, 90, 170); s("swoosh", T(0, "montre")); s("sparkle", T(0, "téléphone"))
        tag(im, "NOUVEAU TÉLÉPHONE", 400, 200, tt - T(0, "téléphone"), GOLD, INK, 34, -3)
        tag(im, "CE SOIR, AU RESTO", 220, 120 + 0, lt - 0.05, WHITE, INK, 28, -2); s("pop", s0)
    elif name == "silent":   # « Toi, tu ne dis rien. Comme d'habitude. »
        d = resto(im, tt, 0.45)
        nadia(d, 360, FLOOR + 220, 560, "dot", "flat", 0.0)
        s("heartbeat", s0); s("heartbeat", s0 + 0.9, key="hb2")
        tag(im, "TU NE DIS RIEN", 360, 170, tt - T(0, "rien"), WHITE, INK, 40, -3); s("hit", T(0, "rien"))
        tag(im, "COMME D'HABITUDE", 360, 880, tt - T(0, "habitude"), CORAL, WHITE, 38, 2)
    # ---------- clip 1 ----------
    elif name == "nadia":   # « Voici Nadia. »
        d = night(im, tt, 14, 0.1, "bricks")
        nadia(d, 360, FLOOR + 140, 420, "dot", "smile", 0.0)
        tag(im, "NADIA · 29 ANS", 360, 230, lt - 0.1, GOLD, INK, 40, -3); s("pop", s0 + 0.1)
    elif name == "lend":   # « En avril, elle a prêté 300 euros à Théo, juste pour finir le mois. »
        d = night(im, tt, 15, 0.2, "bricks")
        nadia(d, 170, FLOOR + 140, 380, "dot", "smile", 0.6)
        theo2(d, 560, FLOOR + 140, 380, "dot", "smile", -0.6)
        P.calendar(d, 360, 210, 0.7, "", "AVRIL"); s("whoosh", s0)
        a = tt - T(1, "prêté")
        if a > 0:
            p = ease(a / 0.7)
            for j in range(3): P.banknote(d, 250 + 220 * p + j * 12, 640 - 80 * math.sin(p * math.pi) + j * 10, 0.6, "100 €", (120, 170, 150))
            s("swoosh", T(1, "prêté"), key="sw2"); s("cash", T(1, "prêté") + 0.7)
        tag(im, "300 €", 360, 420, tt - T(1, "300"), GOLD, INK, 44, 3)
        tag(im, "POUR FINIR LE MOIS", 360, 900, tt - T(1, "finir"), WHITE, INK, 32, -2)
    elif name == "months":   # « Depuis, plus un mot sur l'argent. »
        d = night(im, tt, 16, 0.3, "bricks")
        j = min(len(MONTHS) - 1, int(max(0, lt - 0.05) / 0.22))
        P.calendar(d, 360, 400, 1.3, "", MONTHS[j])
        for i in range(j + 1): s("tick", s0 + 0.05 + i * 0.22, key=("m", i))
        x0, y0, x1, y1 = P.phone(d, 360, 760, 0.42, (30, 34, 50))
        d.text(((x0 + x1) / 2, (y0 + y1) / 2), "0 MESSAGE", font=font(22), fill=(160, 160, 170), anchor="mm")
        tag(im, "PLUS UN MOT", 360, 170, tt - T(1, "mot"), CORAL, WHITE, 40, -3)
    # ---------- clip 2 ----------
    elif name == "dare":   # « Elle n'ose pas en parler. »
        d = night(im, tt, 17, 0.25, "bricks")
        nadia(d, 200, FLOOR + 140, 400, "line", "flat", 0.6)
        x0, y0, x1, y1 = P.phone(d, 500, 520, 0.8, (34, 40, 60))
        full = "Au fait, les 300 €…"
        n = int(max(0, lt - 0.1) / 0.07); n = n if n <= len(full) else max(0, 2 * len(full) - n)
        d.rounded_rectangle([x0 + 12, y1 - 120, x1 - 12, y1 - 50], 18, fill=(230, 230, 236))
        d.text((x0 + 26, y1 - 85), full[:n] + ("|" if int(lt * 3) % 2 == 0 else ""), font=font(22), fill=INK, anchor="lm")
        if n: s("type", s0 + 0.1)
        tag(im, "ELLE N'OSE PAS", 360, 170, tt - T(2, "n'ose"), WHITE, INK, 40, -3)
    elif name == "fear":   # « Elle a peur de passer pour la radine, ou de perdre un ami. »
        d = night(im, tt, 18, 0.3, "bricks")
        nadia(d, 360, FLOOR + 160, 420, "wide", "o", 0.0, sweat=True)
        thought(im, "RADINE ?", 180, 260, tt - T(2, "radine"), 38); s("plop", T(2, "radine"))
        thought(im, "AMI PERDU ?", 520, 420, tt - T(2, "perdre"), 34); s("plop", T(2, "perdre"))
        tag(im, "PEUR", 360, 900, lt - 0.05, CORAL, WHITE, 40, 2); s("heartbeat", s0)
    # ---------- clip 3 ----------
    elif name == "cost":   # « Le problème : chaque mois de silence, c'est de l'argent qui ne revient pas. »
        d = night(im, tt, 21, 0.35, "bricks")
        tag(im, "LE PROBLÈME", 360, 170, lt - 0.05, RECRED, WHITE, 40, -3); s("sting", s0)
        a = tt - T(3, "chaque")
        for j in range(4):
            e = a - j * 0.3
            if e > 0: P.calendar(d, 150 + j * 140, 420, 0.55, "", MONTHS[4 + j]); s("tick", T(3, "chaque") + j * 0.3, key=("c", j))
        b = tt - T(3, "l'argent")
        bx = 360 + (500 * ease((b - 0.3) / 1.2) if b > 0.3 else 0)
        P.banknote(d, bx, 720, 1.1, "300 €", (120, 170, 150))
        if b > 0.3: s("whoosh", T(3, "l'argent") + 0.3)
        tag(im, "NE REVIENT PAS", 360, 880, tt - T(3, "revient"), WHITE, INK, 36, 2)
    elif name == "grudge":   # « Et de la rancœur qui s'installe. »
        d = night(im, tt, 22, 0.35, "bricks")
        nadia(d, 170, FLOOR + 140, 380, "line", "flat", 0.6)
        theo2(d, 560, FLOOR + 140, 380, "dot", "smile", -0.6)
        k = ease((tt - T(3, "rancœur")) / 0.8)
        if k > 0:
            pts = [(360 + (18 if j % 2 else -18), 120 + j * 100) for j in range(int(1 + 8 * k))]
            if len(pts) > 1: d.line(pts, fill=RECRED, width=10)
            s("scratch", T(3, "rancœur"))
        tag(im, "RANCŒUR", 360, 900, tt - T(3, "rancœur"), RECRED, WHITE, 44, -2)
    # ---------- clip 4 ----------
    elif name == "decide":   # « Alors Nadia décide de confronter Théo. »
        d = night(im, tt, 24, 0.1, "bricks")
        a = tt - T(4, "décide")
        nadia(d, 300, FLOOR + 140 - (30 * ease(a / 0.3) if a > 0 else 0), 420, "dot", "flat" if a < 0 else "smile", 0.4)
        if a > 0: s("riser", T(4, "décide"))
        tag(im, "ELLE SE DÉCIDE", 360, 200, a, GOLD, INK, 40, -3)
        tag(im, "PARLER À THÉO", 470, 880, tt - T(4, "confronter"), WHITE, INK, 34, 2); s("pop", T(4, "confronter"))
    elif name == "private":   # « Pas devant tout le monde : seule à seul, le lendemain, calmement. »
        b = tt - T(4, "seule")
        if b < 0:
            d = resto(im, tt, 0.2)
            for j, x in enumerate((110, 290, 470, 640)): person(d, x, FLOOR + 170, 360, "guest" if j % 3 else ("nadia" if j == 0 else "theo2"), "dot", "smile", 0)
            table_(d)
            E.cross(d, 360, 480, 220, (tt - T(4, "devant")) / 0.3); s("buzzer", T(4, "devant"))
            tag(im, "PAS DEVANT TOUT LE MONDE", 360, 170, tt - T(4, "devant"), WHITE, INK, 30, -3)
        else:
            d = cafe(im, tt, 0.1)
            nadia(d, 200, FLOOR + 140, 360, "dot", "smile", 0.6); theo2(d, 520, FLOOR + 140, 360, "dot", "smile", -0.6); small_table(d)
            tag(im, "SEULE À SEUL", 360, 120, b, GOLD, INK, 38, -3); s("whoosh", T(4, "seule"))
            tag(im, "LE LENDEMAIN", 200, 600, tt - T(4, "lendemain"), WHITE, INK, 30, 3); s("pop", T(4, "lendemain"))
            tag(im, "CALMEMENT", 520, 600, tt - T(4, "calmement"), MINT, WHITE, 30, -3); s("pop", T(4, "calmement"))
    # ---------- clip 5 ----------
    elif name in ("facts", "say", "need", "when"):
        d = cafe(im, tt, 0.15)
        nadia(d, 200, FLOOR + 140, 380, "dot", "flat" if name == "facts" else "o" if int(lt * 6) % 2 else "flat", 0.6)
        theo2(d, 520, FLOOR + 140, 380, "dot", "flat", -0.6); small_table(d)
        if name == "facts":   # « Elle dit les faits, sans reproche : »
            tag(im, "LES FAITS", 360, 200, tt - T(5, "faits"), WHITE, INK, 40, -3); s("pop", T(5, "faits"))
            tag(im, "SANS REPROCHE", 360, 320, tt - T(5, "reproche"), MINT, WHITE, 38, 3); s("pop", T(5, "reproche"))
        elif name == "say":   # « en avril, je t'ai prêté 300 euros. »
            say(im, "EN AVRIL : 300 €", 330, 280, lt - 0.05, 36); s("plop", s0 + 0.05)
        elif name == "need":   # « J'en ai besoin. »
            say(im, "J'EN AI BESOIN.", 330, 280, lt - 0.05, 38); s("plop", s0 + 0.05)
        else:   # « Tu peux me rembourser quand ? »
            say(im, "TU ME REMBOURSES QUAND ?", 360, 280, lt - 0.05, 30); s("plop", s0 + 0.05)
            thought(im, "…", 560, 470, lt - 0.6, 40)
    # ---------- clip 6 ----------
    elif name == "plan":   # « Et elle demande une date précise, ou un échéancier : 50 euros par mois, par exemple. »
        d = night(im, tt, 26, 0.3, "bricks")
        a = tt - T(6, "date")
        P.calendar(d, 360, 330, 1.0, "5", "JANV", max(0, a / 0.5)); s("whoosh", s0)
        if a > 0: s("ding", T(6, "date"))
        b = tt - T(6, "50")
        for j in range(6):
            e = b - j * 0.15
            if e > 0: P.banknote(d, 140 + (j % 3) * 220, 640 + (j // 3) * 140, 0.8, "50 €", (214, 150, 110)); s("pop", T(6, "50") + j * 0.15, key=("n", j))
        tag(im, "ÉCHÉANCIER", 360, 160, tt - T(6, "échéancier"), GOLD, INK, 40, -3)
    elif name == "confirm":   # « Puis elle le confirme par message. »
        d = night(im, tt, 28, 0.3, "bricks")
        x0, y0, x1, y1 = P.phone(d, 360, 540, 1.05, (30, 34, 50))
        d.text(((x0 + x1) / 2, y0 + 40), "Théo", font=font(26), fill=WHITE, anchor="mm")
        msg(d, x0, x1, y0 + 140, "50 € par mois, dès janvier ?", True, tt - T(6, "confirme")); s("type", T(6, "confirme")); s("ding", T(6, "confirme") + 0.3)
        msg(d, x0, x1, y0 + 230, "Ok, ça marche.", False, tt - T(6, "message") - 0.2); s("ding", T(6, "message") + 0.2, key="d2")
        tag(im, "PAR MESSAGE", 360, 170, tt - T(6, "message"), GOLD, INK, 38, -3)
    # ---------- clip 7 ----------
    elif name == "law":   # « Bon à savoir : au-delà de 1 500 euros, la loi exige en principe un écrit pour prouver un prêt. »
        d = office(im, tt, True, 0.3)
        tag(im, "BON À SAVOIR", 360, 170, lt - 0.05, GOLD, INK, 38, -3); s("ding", s0)
        a = tt - T(7, "500")
        k = ease(a / 0.6) if a > 0 else 0
        d.rounded_rectangle([90, 420, 630, 470], 14, fill=(70, 74, 92))
        if k > 0:
            d.rounded_rectangle([90, 420, 90 + 540 * k, 470], 14, fill=(214, 170, 100))
            d.line([(360, 390), (360, 500)], fill=INK, width=6); d.text((360, 360), "1 500 €", font=font(40), fill=INK, anchor="mm")
            s("swoosh", T(7, "500"))
        b = tt - T(7, "écrit")
        if b > 0:
            kk = back(b / 0.25) if b < 0.25 else 1.0; doc(d, 500, 680, 0.55 * kk + 0.01, "ÉCRIT", 4); s("stamp", T(7, "écrit"))
        tag(im, "EN PRINCIPE", 190, 680, tt - T(7, "principe"), WHITE, INK, 32, -3)
    elif name == "iou":   # « Une reconnaissance de dette, signée. »
        d = office(im, tt, True, 0.3)
        x0, y0, x1, y1 = doc(d, 360, 520, 1.4, "RECONNAISSANCE DE DETTE", 5, CAFB)
        s("slide_up", s0)
        a = tt - T(7, "signée")
        if a > 0:
            p = min(1, a / 0.6); pts = [(x0 + 120 + i * 6, y1 - 90 + 22 * math.sin(i * 0.5)) for i in range(int(40 * p) + 1)]
            if len(pts) > 1: d.line(pts, fill=(30, 50, 120), width=6)
            s("scratch", T(7, "signée"))
        d.text((x0 + 40, y1 - 50), "SIGNATURE :", font=font(24), fill=INK, anchor="lm")
    # ---------- clip 8 ----------
    elif name == "five":   # « Et un prêt n'est pas réclamable pour toujours : en général, tu as cinq ans pour agir en justice. »
        d = night(im, tt, 30, 0.3, "bricks")
        a = tt - T(8, "cinq")
        for j in range(5):
            x = 110 + j * 125; on = a > j * 0.12
            d.rounded_rectangle([x - 52, 420, x + 52, 520], 14, fill=GOLD if on else (70, 74, 92))
            d.text((x, 470), str(j + 1), font=font(44), fill=INK if on else (140, 140, 150), anchor="mm")
            if on: s("tick", T(8, "cinq") + j * 0.12, key=("y", j))
        tag(im, "PAS POUR TOUJOURS", 360, 200, tt - T(8, "toujours"), CORAL, WHITE, 36, -3)
        tag(im, "5 ANS", 360, 600, a, GOLD, INK, 48, 2)
        tag(im, "EN GÉNÉRAL", 180, 320, tt - T(8, "général"), WHITE, INK, 30, -4)
        j_ = tt - T(8, "justice")
        if j_ > 0:
            ang = -0.6 + 0.6 * min(1, j_ / 0.2); gavel(d, 470, 760, 0.9, ang); s("slam", T(8, "justice") + 0.2)
    # ---------- clip 9 ----------
    elif name == "repay":   # « Théo rembourse en six fois. »
        d = night(im, tt, 32, 0.25, "bricks")
        theo2(d, 140, FLOOR + 140, 360, "dot", "smile", 0.6)
        for j in range(6):
            e = lt - 0.2 - j * 0.22
            if e > 0: P.banknote(d, 380 + (j % 2) * 220, 330 + (j // 2) * 160, 0.95, "50 €", (214, 150, 110)); s("cash", s0 + 0.2 + j * 0.22, key=("r", j))
        tag(im, "EN SIX FOIS", 360, 150, tt - T(9, "six"), GOLD, INK, 40, -3)
    elif name == "friends":   # « Et ils sont toujours amis. »
        d = cafe(im, tt, 0.05)
        nadia(d, 200, FLOOR + 140, 380, "happy", "big", 0.6); theo2(d, 520, FLOOR + 140, 380, "happy", "big", -0.6); small_table(d)
        tag(im, "TOUJOURS AMIS", 360, 180, tt - T(9, "amis"), MINT, WHITE, 44, -3); s("sparkle", T(9, "amis"))
    elif name == "dare2":   # « Souvent, une amitié tient mieux quand on ose parler d'argent. »
        d = stage(im, tt, 360, 0.1)
        tag(im, "SOUVENT", 360, 200, lt - 0.05, WHITE, INK, 34, -3)
        E.slam_text(im, "OSER EN PARLER", 360, 480, tt - T(9, "ose"), 64, GOLD, -3); s("slam", T(9, "ose")); s("cine_hit", T(9, "ose") + 0.02)
    # ---------- clip 10 ----------
    elif name == "share":   # « Envoie ça à quelqu'un qui n'ose pas réclamer son argent. »
        d = night(im, tt, 12, 0, "bricks")
        x0, y0, x1, y1 = P.phone(d, 200, 600, 0.7, (40, 60, 90))
        d.rounded_rectangle([x0 + 14, y0 + 40, x1 - 14, y0 + 110], 16, fill=GOLD); d.text(((x0 + x1) / 2, y0 + 75), "pour toi", font=font(26), fill=INK, anchor="mm")
        pressed = lt > 0.35
        d.rounded_rectangle([x0 + 30, y1 - 110, x1 - 30, y1 - 40], 30, fill=(120, 120, 130) if pressed else CAFB)
        d.text(((x0 + x1) / 2, y1 - 75), "ENVOYÉ" if pressed else "ENVOYER", font=font(26), fill=WHITE, anchor="mm")
        if pressed: s("click", s0 + 0.35)
        a = tt - T(10, "n'ose")
        if a > 0: person(d, 540, FLOOR + 40, 400, "guest", "dot", "flat", -0.5, "short", (40, 30, 26)); s("ding", T(10, "n'ose"))
        E.slam_text(im, "ENVOIE ÇA", 360, 170, lt - 0.02, 72, GOLD, -4); s("slam", s0)
        tag(im, "À QUI N'OSE PAS RÉCLAMER", 360, 900, tt - T(10, "argent"), WHITE, INK, 30, 2)
    elif name == "askyou":   # « Et toi, on te doit combien ? »
        d = stage(im, tt, 360, 0.1)
        P.banknote(d, 360, 560, 1.4, "? €", (214, 150, 110))
        E.slam_text(im, "ET TOI ?", 360, 200, lt - 0.02, 84, GOLD, -3); s("slam", s0)
        tag(im, "ON TE DOIT COMBIEN ?", 360, 820, tt - T(10, "combien"), WHITE, INK, 36, 3); s("pop", T(10, "combien"))
    elif name == "comment":   # « Dis-le en commentaire, et abonne-toi. »
        d = night(im, tt, 12, 0, "bricks")
        nadia(d, 160, FLOOR + 40, 380, "happy", "smile", 0.6)
        k = back((lt - 0.05) / 0.3)
        if k > 0.1:
            cx, cy = 490, 440
            d.rounded_rectangle([cx - 140 * k, cy - 100 * k, cx + 140 * k, cy + 80 * k], int(40 * k), fill=WHITE)
            d.polygon([(cx - 60 * k, cy + 78 * k), (cx - 100 * k, cy + 140 * k), (cx - 10 * k, cy + 78 * k)], fill=WHITE)
            d.text((cx, cy - 10), "… €", font=font(int(58 * min(1, k))), fill=INK, anchor="mm")
            s("plop", s0 + 0.05)
        tag(im, "DIS-LE EN COMMENTAIRE", 360, 200, lt - 0.05, GOLD, INK, 32, -2)
        a = tt - T(10, "abonne")
        if a > 0:
            kb = back(a / 0.2); pressed = a > 0.28; cx, cy = 490, 700
            if kb > 0.1:
                d.rounded_rectangle([cx - 160 * kb, cy - 55 * kb, cx + 160 * kb, cy + 55 * kb], int(28 * kb), fill=(120, 120, 130) if pressed else RECRED)
                d.text((cx, cy), "ABONNÉ" if pressed else "S'ABONNER", font=font(int(38 * min(1, kb))), fill=WHITE, anchor="mm")
            if pressed: s("click", T(10, "abonne") + 0.28); s("sparkle", T(10, "abonne") + 0.3)
    else:   # loop : « Parce que se taire, ça ne rembourse personne. » → retour au resto du hook ; Théo pose 50 € sur la table
        d = resto(im, tt, 0.1); couple_resto(d, "flat", "smile", "dot", "dot", -0.4); table_(d)
        tag(im, "SE TAIRE", 360, 200, tt - T(10, "taire"), WHITE, INK, 38, -3); s("riser", s0)
        b = tt - T(10, "rembourse")
        if b > 0:
            p = ease(b / 0.5); P.banknote(d, 520 - 160 * p, 840, 0.8, "50 €", (214, 150, 110)); s("swoosh", T(10, "rembourse"))
        if tt > T(10, "personne"): s("cine_hit", T(10, "personne"))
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

V = RB.Video("audio_X24", PLAN_DEF, KEYW, scene, hold=HOLD, bpm=88)
V.recut = False
V.light = True; V.hook_style = "whip"
_KIND = {'resto': 'resto', 'night': 'home', 'office': 'home', 'cafe': 'resto', 'stage': 'none'}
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
