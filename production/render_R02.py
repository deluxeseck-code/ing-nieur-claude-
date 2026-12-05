"""Vidéo n° 2 au format REC : « La prime de Noël… et l'aide de ta mairie » (05/12/2026).
Voix d'origine (audio_X04, 0 crédit). Moteur : rec_base. Tout est dessiné par code (D-001).
Usage : python3 render_R02.py SORTIE.mp4
"""
import math, random, sys
from PIL import Image, ImageDraw
import rec_base as RB
import rec_props as P
E = RB.E
W, H, FLOOR = E.W, E.H, E.FLOOR
font, ease, back, person, tag, neon_card, bubble, bokeh, bg = E.font, E.ease, E.back, E.person, E.tag, E.neon_card, E.bubble, E.bokeh, E.bg
LIME, INK, WHITE, CORAL, MINT, GOLD, VIOLET, AMBER, RECRED = E.LIME, E.INK, E.WHITE, E.CORAL, E.MINT, E.GOLD, E.VIOLET, E.AMBER, E.RECRED
ICE = (170, 220, 255)

PLAN_DEF = [(0, None, 1, "hook"), (0, "verse", 1, "state"), (0, "peut-être", 1, "nottoyou"),
            (1, None, 1, "cases"), (1, "Cent", 1, "amount"), (1, "automatique", 1, "auto"),
            (2, None, 1, "outside"), (2, "Attends", 1, "wait"),
            (3, None, 1, "mairie"), (3, "CCAS", 1, "ccas"),
            (4, None, 1, "forms"),
            (5, None, 1, "trap"), (5, "L'âge", 1, "rules"), (5, "souvent", 1, "deadline"),
            (6, None, 1, "door"), (6, "demandes", 1, "nothing"),
            (7, None, 1, "gestes"), (7, "appelle", 1, "call"),
            (8, None, 1, "question"),
            (9, None, 1, "note"),
            (10, None, 1, "final")]
KEYW = {"quinze", "décembre", "prime", "noël", "toi", "rsa", "l'ass", "l'aer", "cent", "cinquante-deux", "euros", "seule",
        "automatique", "cases", "rien", "attends", "mairies", "propre", "aide", "ccas", "argent", "bon", "colis", "piège",
        "règles", "l'âge", "revenus", "l'adresse", "s'inscrire", "date", "limite", "porte", "demandes", "touches", "trois",
        "gestes", "appelle", "semaine", "question", "existe", "m'inscris", "note", "dossier", "temps", "envoie", "abonne-toi"}
HOLD = {0: 0.3, 2: 0.3, 5: 0.3, 6: 0.4, 10: 0.6}

def winter(im, tt, seed=1, dim=0.0):
    im.paste(bg("night"))
    if dim: im.paste(Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), dim))
    bokeh(im, tt, [ICE, AMBER, VIOLET], 10, seed, 700)
    d = ImageDraw.Draw(im); P.snow(d, tt, 46, seed)
    return d

def scene(V, name, im, lt, dur, tt, s0):
    s, T = V.sfx, V.T
    d = ImageDraw.Draw(im)
    if name == "hook":
        d = winter(im, tt, 1, 0.25)
        P.calendar(d, 360, 560, 1.5, "15", "DÉC", (lt - 0.32) / 0.4)
        for j, x in enumerate((140, 580)): P.gift(d, x, 780, 1.0, (230, 60, 80) if j else (60, 160, 120))
        E.coin_burst(d, lt - 0.32, 360, 560)
        E.slam_text(im, "PRIME DE NOËL", 360, 240, lt + 0.09, 72, LIME, -4)
        E.slam_text(im, "PAS POUR TOI ?", 360, 340, lt - 0.32, 66, WHITE, -2)
        V.hook_sounds(); s("jingle", 0.05); s("stamp", 0.7); s("riser", 1.0)
    elif name == "state":
        d = winter(im, tt, 9)
        r = random.Random(5)
        for j in range(22):
            a = lt - j * 0.06
            if a < 0: continue
            E.coin(d, r.uniform(80, 640), -40 + 900 * min(1, a / 0.9) ** 2 if a < 0.9 else 860 - (j % 5) * 14, 22)
        if int(lt * 8) != int((lt - 1 / 30) * 8): s("coin", tt)
        P.gift(d, 360, 640, 1.6)
        tag(im, "L'ÉTAT VERSE", 360, 260, lt - 0.05, GOLD, INK, 38, -3); s("pop", s0 + 0.05)
    elif name == "nottoyou":
        d = winter(im, tt, 2)
        person(d, 360, FLOOR + 30, 360, "blue", "wide", "o", 0, "short", (40, 30, 30))
        P.gift(d, 360 + 500 * ease((lt - 0.2) / 0.6), 560, 1.1)
        if lt > 0.2: s("whoosh", s0 + 0.2)
        tag(im, "PAS À TOI ?", 360, 300, lt - 0.3, CORAL, WHITE, 38, -3); s("buzzer", s0 + 0.3)
    elif name == "cases":
        d = winter(im, tt, 3)
        for j, (lab, w, col) in enumerate((("RSA", "RSA", "orange"), ("ASS", "l'ASS", "teal"), ("AER", "l'AER", "pink"))):
            a = tt - T(1, w); x = 160 + j * 200
            if a < 0: continue
            d.rounded_rectangle([x - 82, 380, x + 82, 830], 20, outline=LIME, width=5)
            person(d, x, FLOOR - 50, 280, col, "happy", "smile", 0, ["short", "bob", "tuft"][j], (40, 30, 30))
            tag(im, lab, x, 330, a, GOLD, INK, 34, (-1) ** j * 3); s("pop", T(1, w))
    elif name == "amount":
        d = winter(im, tt, 4)
        neon_card(im, "152 €", 360, 420, lt - 0.05, "PERSONNE SEULE SANS ENFANT", (120, 255, 120), 480, 240); s("cash", s0 + 0.1)
        tag(im, "UN PEU PLUS AVEC ENFANTS", 360, 680, tt - T(1, "plus"), WHITE, INK, 26, 2); s("pop", T(1, "plus"))
        E.confetti(d, lt, 3, 360, 160)
    elif name == "auto":
        d = winter(im, tt, 5)
        P.calendar(d, 360, 520, 1.3, "15", "DÉC")
        sc = back((lt - 0.15) / 0.3) if lt < 0.45 else 1.0
        if lt > 0.15: tag(im, "AUTOMATIQUE", 360, 760, 1.0, MINT, WHITE, int(46 * max(0.2, sc)), -8); s("stamp", s0 + 0.15)
    elif name == "outside":
        d = winter(im, tt, 6)
        for j in range(3):
            x = 120 + j * 160; d.rounded_rectangle([x - 70, 400, x + 70, 760], 18, outline=(120, 120, 150), width=4)
            d.text((x, 430), ["RSA", "ASS", "AER"][j], font=font(24), fill=(160, 160, 190), anchor="mm")
        hx, hy, r = person(d, 600, FLOOR + 30, 320, "green", "line", "flat", -0.6, "short", (40, 30, 30))
        bubble(im, "pour moi, rien…", 520, 300, tt - T(2, "pour"), 30, "right"); s("plop", T(2, "pour"))
    elif name == "wait":
        d = winter(im, tt, 7, 0.2)
        person(d, 360, FLOOR + 30, 380, "green", "wide", "o", 0, "short", (40, 30, 30))
        E.slam_text(im, "ATTENDS.", 360, 330, lt - 0.05, 110, LIME, -5); s("slam", s0 + 0.05); s("scratch", s0)
    elif name in ("mairie", "ccas"):
        d = winter(im, tt, 8)
        rise = ease(lt / 0.5) if name == "mairie" else 1
        P.building(d, 360, FLOOR + int(400 * (1 - rise)), 460, 380, "MAIRIE", True)
        if name == "mairie":
            if lt < 0.5: s("slide_up", s0)
            tag(im, "SA PROPRE AIDE", 360, 230, tt - T(3, "propre"), LIME, INK, 34, -3); s("ding", T(3, "propre"))
        else:
            person(d, 130, FLOOR + 60, 280, "green", "happy", "smile", 0.6, "short", (40, 30, 30))
            tag(im, "CCAS", 360, 220, lt - 0.05, GOLD, INK, 44, -3); s("pop", s0 + 0.05)
            tag(im, "CENTRE COMMUNAL D'ACTION SOCIALE", 360, 880, tt - T(3, "centre"), WHITE, INK, 22, 0); s("pop", T(3, "centre"))
    elif name == "forms":
        d = winter(im, tt, 9)
        items = [("DE L'ARGENT", "l'argent"), ("UN BON D'ACHAT", "bon"), ("UN COLIS DE NOËL", "colis")]
        for j, (lab, w) in enumerate(items):
            a = tt - T(4, w); x = 140 + j * 220
            if a < 0: continue
            sc = back(a / 0.3) if a < 0.3 else 1.0; s("pop", T(4, w))
            if j == 0:
                for q in range(3): E.coin(d, x - 30 + q * 30, 560 - q * 18, int(34 * sc))
            elif j == 1: E.ticket(d, x, 540, 1.0 * sc, "BON", "D'ACHAT")
            else: P.gift(d, x, 560, 1.0 * sc)
            tag(im, lab, x, 720 + (j % 2) * 60, a - 0.1, WHITE, INK, 20, (-1) ** j * 3)
    elif name == "trap":
        d = winter(im, tt, 10)
        neon_card(im, "LE PIÈGE", 360, 440, lt - 0.05, "CHAQUE COMMUNE A SES RÈGLES", (255, 120, 120), 480, 230); s("buzzer", s0 + 0.05)
    elif name == "rules":
        d = winter(im, tt, 11)
        person(d, 160, FLOOR + 40, 320, "green", "dot", "flat", 0.6, "short", (40, 30, 30))
        for j, (lab, w, col) in enumerate((("L'ÂGE", "L'âge", GOLD), ("LES REVENUS", "revenus", ICE), ("L'ADRESSE", "l'adresse", CORAL))):
            tag(im, lab, 470, 330 + j * 140, tt - T(5, w), col, INK if j < 2 else WHITE, 34, (-1) ** j * 3); s("pop", T(5, w))
    elif name == "deadline":
        d = winter(im, tt, 12)
        P.calendar(d, 360, 500, 1.5, "??", "DATE", (tt - T(5, "date")) / 0.5)
        if tt > T(5, "date"): s("tictac", T(5, "date"))
        tag(im, "INSCRIPTION AVANT…", 360, 230, tt - T(5, "s'inscrire"), GOLD, INK, 32, -3); s("pop", T(5, "s'inscrire"))
        tag(im, "DATE LIMITE", 360, 790, tt - T(5, "limite"), RECRED, WHITE, 38, 3); s("stamp", T(5, "limite"))
    elif name in ("door", "nothing"):
        d = winter(im, tt, 13)
        d.rectangle([220, 260, 500, FLOOR], fill=(70, 46, 50)); d.rectangle([240, 280, 480, FLOOR], fill=(110, 70, 60))
        d.ellipse([440, 560, 464, 584], fill=GOLD)
        if name == "door":
            person(d, 610, FLOOR + 40, 260, "blue", "line", "flat", -0.8, "short", (40, 30, 30))
            tag(im, "PERSONNE NE FRAPPERA", 360, 200, lt - 0.2, WHITE, INK, 28, -2); s("pop", s0 + 0.2)
            d.text((360, 470), "?", font=font(140), fill=(255, 255, 255), anchor="mm")
        else:
            for q in range(4): E.coin(d, 300 + q * 40, 700, 30)
            E.cross(d, 360, 690, 130, (tt - T(6, "touches")) / 0.3); s("buzzer", T(6, "touches"))
            tag(im, "PAS DEMANDÉ = RIEN TOUCHÉ", 360, 200, lt - 0.1, CORAL, WHITE, 28, -2); s("pop", s0 + 0.1)
    elif name == "gestes":
        d = winter(im, tt, 14)
        neon_card(im, "MES 3 GESTES", 360, 440, lt - 0.05, "CETTE SEMAINE", (120, 255, 120), 480, 230); s("sting", s0 + 0.05)
    elif name == "call":
        d = winter(im, tt, 15)
        person(d, 200, FLOOR + 40, 340, "green", "happy", "big", 0.5, "short", (40, 30, 30))
        x0, y0, x1, y1 = P.phone(d, 500, 560, 0.75 + 0.03 * math.sin(tt * 30) * (lt < 1.2), (40, 120, 90))
        d.text((500, 470), "MAIRIE", font=font(30), fill=WHITE, anchor="mm"); d.text((500, 520), "CCAS", font=font(24, 600), fill=WHITE, anchor="mm")
        d.ellipse([465, 640, 535, 710], fill=MINT); d.text((500, 675), "APPEL", font=font(16), fill=WHITE, anchor="mm")
        s("ring", s0 + 0.1)
        tag(im, "1. APPELLE", 360, 200, lt - 0.05, LIME, INK, 38, -3)
    elif name == "question":
        d = winter(im, tt, 16)
        person(d, 170, FLOOR + 40, 330, "green", "dot", "o", 0.6, "short", (40, 30, 30))
        P.building(d, 560, FLOOR, 260, 260, "CCAS")
        tag(im, "2. UNE SEULE QUESTION", 360, 200, lt - 0.05, LIME, INK, 32, -3); s("whoosh", s0 + 0.05)
        bubble(im, "Une aide de fin d'année ?", 360, 330, tt - T(8, "existe"), 26, "left"); s("plop", T(8, "existe"))
        bubble(im, "Comment je m'inscris ?", 380, 440, tt - T(8, "comment"), 26, "left"); s("plop", T(8, "comment"))
    elif name == "note":
        d = winter(im, tt, 17)
        P.calendar(d, 220, 520, 1.0, "??", "LIMITE", (tt - T(9, "date")) / 0.4)
        a = tt - T(9, "dépose")
        P.box(d, 520, 780, 1.6, (200, 150, 90), "DOSSIER")
        if a >= 0:
            y = 420 + 260 * ease(a / 0.5)
            if a < 0.55: d.rounded_rectangle([470, y - 60, 570, y + 60], 8, fill=WHITE); [d.line([(485, y - 30 + q * 20), (555, y - 30 + q * 20)], fill=(180, 180, 190), width=4) for q in range(4)]
            if a > 0.5: P.checkbox(d, 520, 600, 40, (a - 0.5) / 0.4); s("ding", T(9, "dépose") + 0.5)
            s("swoosh", T(9, "dépose"))
        tag(im, "3. NOTE LA DATE", 360, 200, lt - 0.05, LIME, INK, 36, -3); s("pop", s0 + 0.05)
    elif name == "final":
        d = winter(im, tt, 18)
        person(d, 170, FLOOR, 340, "green", "happy", "smile", 0.6, "short", (40, 30, 30))
        x0, y0, x1, y1 = P.phone(d, 480, 470, 0.55)
        a = tt - T(10, "Envoie")
        if a >= 0:
            p = ease(a / 0.6); d.polygon([(480 + 140 * p, 330 - 60 * p), (420 + 140 * p, 350 - 60 * p), (450 + 140 * p, 380 - 60 * p)], fill=LIME)
            s("whoosh", T(10, "Envoie"))
        tag(im, "ENVOIE-LA", 480, 260, a, GOLD, INK, 32, -3)
        t_ab = T(10, "abonne"); tag(im, "ABONNE-TOI", 470, 720, tt - t_ab, CORAL, WHITE, 42, -4)
        if tt >= t_ab: s("pop", t_ab); s("sparkle", t_ab + 0.05)
        d = ImageDraw.Draw(im)
        d.text((360, 1172), "Contenu éducatif. Vérifie tes droits auprès de", font=font(19, 600), fill=(220, 220, 235), anchor="mm")
        d.text((360, 1202), "ta CAF / MSA et de ta mairie.", font=font(19, 600), fill=(220, 220, 235), anchor="mm")
    return im

V = RB.Video("audio_X04", PLAN_DEF, KEYW, scene, hold=HOLD, bpm=90)
if __name__ == "__main__":
    V.render(sys.argv[1])
