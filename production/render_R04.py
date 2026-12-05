"""Vidéo n° 4 au format REC : « Pourquoi le petit dernier a le plus d'argent » (05/12/2026).
Voix d'origine (audio_X06, 0 crédit). Histoire inventée. Moteur : rec_base. Tout est dessiné par code (D-001).
Calcul : 100 €/mois à 5 %/an (capitalisation mensuelle) sur 30 ans ≈ 83 200 € pour 36 000 € versés.
Usage : python3 render_R04.py SORTIE.mp4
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
SIBS = [("blue", "short", 360), ("pink", "long", 300), ("orange", "tuft", 230)]   # aîné, cadette, petit dernier

PLAN_DEF = [(0, None, 1, "hook"), (0, "Même", 1, "family"), (0, "Vingt", 1, "later"),
            (1, None, 1, "eldest"), (1, "mission", 1, "mission"),
            (2, None, 1, "safe"),
            (3, None, 1, "youngest"), (3, "liberté", 1, "freedom"),
            (4, None, 1, "sneakers"), (4, "repas", 1, "dinner"),
            (5, None, 1, "nodebt"), (5, "commence", 1, "steps"),
            (6, None, 1, "ridicule"),
            (7, None, 1, "talent"), (7, "C'est", 1, "time"),
            (8, None, 1, "example"), (8, "Après", 1, "result"),
            (9, None, 1, "invented"), (9, "Pour", 1, "fail"),
            (10, None, 1, "final")]
KEYW = {"trois", "frères", "sœurs", "famille", "maison", "vingt", "petit", "dernier", "plus", "d'argent", "pourquoi", "l'aîné",
        "pariait", "premier", "chouchou", "mission", "décevoir", "sûre", "diplôme", "salaire", "zéro", "risque", "personne",
        "liberté", "seize", "baskets", "ligne", "rigole", "s'endette", "commence", "teste", "trompe", "réinvestit", "ridicule",
        "croit", "secret", "talent", "temps", "cent", "mois", "cinq", "trente", "quatre-vingt-trois", "trente-six", "versés",
        "inventée", "réussit", "échouent", "rendement", "garanti", "dette", "travailler", "abonne-toi"}
HOLD = {0: 0.4, 1: 0.2, 3: 0.2, 4: 0.5, 6: 0.4, 7: 0.5, 8: 0.6, 9: 0.3, 10: 0.6}

def home(im, tt, seed=1, dim=0.0, place="night"):
    im.paste(bg(place))
    if dim: im.paste(Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), dim))
    bokeh(im, tt, [AMBER, VIOLET, (255, 120, 170)], 10, seed, 700)
    return ImageDraw.Draw(im)

def sib(d, j, x, feet, eyes="dot", mouth="smile", look=0.0, **kw):
    col, hair, h = SIBS[j]
    return person(d, x, feet, h, col, eyes, mouth, look, hair, (50, 34, 30), **kw)

def coins_pile(d, x, base, n, r=20):
    for q in range(n): E.coin(d, x + (q % 3 - 1) * r * 1.6, base - (q // 3) * r * 1.1 - r, r)

def sneaker(d, x, y, s=1.0, col=WHITE):
    d.rounded_rectangle([x - 50 * s, y - 20 * s, x + 50 * s, y + 14 * s], int(12 * s), fill=col)
    d.polygon([(x - 50 * s, y - 10 * s), (x - 30 * s, y - 44 * s), (x + 4 * s, y - 44 * s), (x + 10 * s, y - 20 * s)], fill=col)
    d.rectangle([x - 52 * s, y + 8 * s, x + 52 * s, y + 18 * s], fill=CORAL); d.line([(x - 20 * s, y - 36 * s), (x, y - 20 * s)], fill=CORAL, width=int(4 * s))

def scene(V, name, im, lt, dur, tt, s0):
    s, T = V.sfx, V.T
    d = ImageDraw.Draw(im)
    if name == "hook":
        d = home(im, tt, 1, 0.3)
        sib(d, 0, 160, FLOOR + 30, "line", "flat", 0.6); sib(d, 1, 320, FLOOR + 30, "wide", "o", 0.6)
        hx, hy, r = sib(d, 2, 540, FLOOR - 120, "happy", "big", -0.4)
        coins_pile(d, 540, FLOOR + 30, 9, 24)
        E.coin_burst(d, lt - 0.32, 540, 480)
        E.slam_text(im, "LE PETIT DERNIER", 360, 240, lt + 0.09, 66, LIME, -4)
        E.slam_text(im, "LE PLUS RICHE ?", 360, 345, lt - 0.32, 56, WHITE, -2)
        V.hook_sounds(); s("cash", 0.6); s("riser", 1.0)
    elif name == "family":
        d = home(im, tt, 2, 0, "cafe")
        for j, x in enumerate((180, 360, 540)): sib(d, j, x, FLOOR + 20, "happy", "smile", 0)
        tag(im, "MÊME FAMILLE", 220, 250, tt - T(0, "Même"), GOLD, INK, 30, -3); s("pop", T(0, "Même"))
        tag(im, "MÊME MAISON", 500, 330, tt - T(0, "maison"), ICE, INK, 30, 3); s("pop", T(0, "maison"))
    elif name == "later":
        d = home(im, tt, 3, 0.15)
        P.calendar(d, 360, 330, 1.0, "+20", "ANS")
        if int(lt * 10) != int((lt - 1 / 30) * 10) and lt < 0.8: s("tick", tt)
        for j, x in enumerate((180, 360, 540)):
            sib(d, j, x, FLOOR + 20, "dot" if j < 2 else "happy", "flat" if j < 2 else "big", 0)
            coins_pile(d, x + 70, FLOOR + 10, [3, 2, 9][j] if lt > 0.5 else 0, 16)
        if tt > T(0, "petit"): tag(im, "LE PETIT DERNIER", 540, 520, tt - T(0, "petit"), LIME, INK, 26, -3); s("ding", T(0, "petit"))
        tag(im, "POURQUOI ?", 360, 190, tt - T(0, "Pourquoi"), CORAL, WHITE, 36, 3); s("pop", T(0, "Pourquoi"))
    elif name in ("eldest", "mission"):
        d = home(im, tt, 4, 0, "stage")
        if E.SPOT is None: E.SPOT = E.spot_layer(360, 60, 230, 120)
        E.curtains(d, 1.0); im.paste(E.SPOT, (0, 0), E.SPOT); d = ImageDraw.Draw(im)
        hx, hy, r = sib(d, 0, 360, FLOOR, "happy" if name == "eldest" else "dot", "smile" if name == "eldest" else "flat", 0, sweat=name == "mission")
        d.ellipse([hx - 30, hy + r + 50, hx + 30, hy + r + 110], fill=GOLD); d.text((hx, hy + r + 80), "1", font=font(34), fill=INK, anchor="mm")
        if name == "eldest":
            tag(im, "L'AÎNÉ", 360, 230, lt - 0.05, GOLD, INK, 40, -3); s("pop", s0 + 0.05)
            tag(im, "PREMIER DE LA CLASSE", 200, 680, tt - T(1, "Premier"), WHITE, INK, 22, -4); s("pop", T(1, "Premier"))
            tag(im, "LE CHOUCHOU", 540, 760, tt - T(1, "chouchou"), (255, 120, 170), WHITE, 26, 4); s("sparkle", T(1, "chouchou"))
            E.hearts(d, 360, 420, lt, 4, 2)
        else:
            neon_card(im, "MISSION", 360, 250, lt - 0.05, "NE JAMAIS DÉCEVOIR", (255, 120, 120), 440, 190); s("sting", s0 + 0.05)
    elif name == "safe":
        d = home(im, tt, 5)
        d.polygon([(300, FLOOR + 40), (420, FLOOR + 40), (380, 300), (340, 300)], fill=(80, 80, 100))
        for j in range(6): d.rectangle([356, 330 + j * 90, 364, 370 + j * 90], fill=WHITE)
        sib(d, 0, 360, FLOOR + 30, "dot", "smile", 0)
        for j, (lab, w, col) in enumerate((("BON DIPLÔME", "diplôme", GOLD), ("BON SALAIRE", "salaire", MINT), ("ZÉRO RISQUE", "zéro", ICE))):
            tag(im, lab, 180 if j % 2 == 0 else 540, 330 + j * 140, tt - T(2, w), col, INK if j != 1 else WHITE, 26, (-1) ** j * 3); s("pop", T(2, w))
        tag(im, "LA VOIE SÛRE", 360, 200, tt - T(2, "voie"), WHITE, INK, 32, -2); s("whoosh", T(2, "voie"))
    elif name in ("youngest", "freedom"):
        d = home(im, tt, 6)
        if name == "youngest":
            for j, x in enumerate((140, 270)): sib(d, j, x, FLOOR + 20, "dot", "smile", -1)
            sib(d, 2, 560, FLOOR + 20, "dot", "smile", 0)
            tag(im, "PERSONNE NE L'ATTEND", 470, 290, tt - T(3, "Personne"), WHITE, INK, 26, -2); s("pop", T(3, "Personne"))
            d.text((560, 480), "?", font=font(80), fill=ICE, anchor="mm")
        else:
            sib(d, 2, 360, FLOOR + 20 - 60 * abs(math.sin(lt * 5)) * max(0, 1 - lt), "happy", "big", 0)
            if lt < 0.3: s("boing", s0)
            for j in range(5):   # oiseaux qui s'envolent
                bx = 360 + (j - 2) * 90 + lt * 60 * (j - 2); by = 420 - lt * 120 - abs(j - 2) * 30
                d.arc([bx - 22, by - 10, bx, by + 10], 200, 340, fill=WHITE, width=5); d.arc([bx, by - 10, bx + 22, by + 10], 200, 340, fill=WHITE, width=5)
            neon_card(im, "SA LIBERTÉ", 360, 240, lt - 0.05, None, (120, 255, 120), 400, 130); s("sparkle", s0 + 0.05)
    elif name == "sneakers":
        d = home(im, tt, 7)
        sib(d, 2, 170, FLOOR + 20, "happy", "smile", 0.6)
        x0, y0, x1, y1 = P.phone(d, 480, 520, 0.8, (240, 240, 248))
        for j in range(2):
            y = y0 + 90 + j * 190; sneaker(d, 480, y + 30, 1.1, [WHITE, (60, 60, 80)][j]); d.text((480, y + 90), "VENDU" if tt > T(4, "revend") + 0.4 * (j + 1) else "EN LIGNE", font=font(20), fill=MINT if tt > T(4, "revend") + 0.4 * (j + 1) else INK, anchor="mm")
            if tt > T(4, "revend") + 0.4 * (j + 1): s("cash", T(4, "revend") + 0.4 * (j + 1))
        tag(im, "16 ANS", 170, 330, tt - T(4, "seize"), GOLD, INK, 34, -3); s("pop", T(4, "seize"))
    elif name == "dinner":
        d = home(im, tt, 8, 0, "cafe")
        d.rounded_rectangle([80, 700, 640, 760], 16, fill=(130, 80, 50))
        for j, (col, hair) in enumerate((("red", "short"), ("yellow", "bob"), ("blue", "short"), ("pink", "long"))):
            x = 130 + j * 150 if j < 2 else 130 + (j + 1) * 150
            hx, hy, r = person(d, x, 720, 260, col, "happy", "big", 0, hair, (60, 40, 30), bob=6 * abs(math.sin(tt * 9 + j)))
        sib(d, 2, 360 + 90, 720, "line", "flat", 0)
        for j in range(3): tag(im, "HA HA", 140 + j * 220, 300 + (j % 2) * 60, lt - 0.2 - j * 0.15, WHITE, INK, 26, (-1) ** j * 6)
        s("laugh", s0 + 0.2)
        tag(im, "TOUT LE MONDE RIGOLE", 360, 200, tt - T(4, "rigole"), CORAL, WHITE, 30, -2)
    elif name in ("nodebt", "steps"):
        d = home(im, tt, 9)
        if name == "nodebt":
            sib(d, 2, 200, FLOOR + 20, "dot", "smirk", 0.6)
            d.rounded_rectangle([380, 420, 620, 580], 12, fill=WHITE); d.text((500, 470), "CRÉDIT", font=font(30), fill=INK, anchor="mm"); d.text((500, 520), "EMPRUNT", font=font(20, 600), fill=(120, 120, 130), anchor="mm")
            E.cross(d, 500, 500, 110, (lt - 0.3) / 0.3); s("buzzer", s0 + 0.3)
            tag(im, "PAS DE DETTE", 360, 250, lt - 0.1, LIME, INK, 34, -3)
        else:
            sib(d, 2, 360, FLOOR + 20, "happy", "smile", 0)
            steps = [("PETIT", "commence"), ("IL TESTE", "teste"), ("IL SE TROMPE", "trompe"), ("IL RÉINVESTIT", "réinvestit")]
            for j, (lab, w) in enumerate(steps):
                a = tt - T(5, w); ang = -math.pi / 2 + j * math.pi / 2
                x, y = 360 + 230 * math.cos(ang), 400 + 160 * math.sin(ang)
                tag(im, lab, x, y, a, [GOLD, ICE, CORAL, MINT][j], WHITE if j >= 2 else INK, 24, 0)
                if a >= 0: s("pop" if j != 2 else "boing", T(5, w))
            d.arc([150, 250, 570, 550], -60, -60 + 300 * ease((lt) / 2.5), fill=LIME, width=6)
    elif name == "ridicule":
        d = home(im, tt, 10, 0.1, "cafe")
        sib(d, 2, 360, FLOOR + 20, "line", "flat", 0, sweat=True)
        for j, x in enumerate((110, 610)):
            hx, hy, r = person(d, x, FLOOR + 40, 280, ["red", "yellow"][j], "happy", "big", (1 if j == 0 else -1), ["short", "bob"][j], (60, 40, 30))
            d.line([(x + (60 if j == 0 else -60), hy + r + 40), (x + (130 if j == 0 else -130), hy + r)], fill=E.BODY[["red", "yellow"][j]], width=18)
        neon_card(im, "LA PHASE RIDICULE", 360, 250, lt - 0.05, "PERSONNE NE TE CROIT", (255, 120, 200), 480, 190); s("laugh", s0 + 0.3); s("sting", s0 + 0.05)
    elif name in ("talent", "time"):
        d = home(im, tt, 11)
        if name == "talent":
            tag(im, "LE VRAI SECRET", 360, 220, lt - 0.05, LIME, INK, 34, -3); s("whoosh", s0 + 0.05)
            tag(im, "LE TALENT", 360, 480, tt - T(7, "talent"), WHITE, INK, 46, 0)
            E.cross(d, 360, 480, 130, (tt - T(7, "talent") - 0.2) / 0.3); s("buzzer", T(7, "talent") + 0.2)
        else:
            P.clock(d, 360, 520, 170, 2 + lt * 6)
            if int(lt * 4) != int((lt - 1 / 30) * 4): s("tick", tt)
            neon_card(im, "LE TEMPS", 360, 230, lt - 0.05, None, (120, 255, 120), 380, 130); s("boom", s0 + 0.05)
    elif name in ("example", "result"):
        d = home(im, tt, 12, 0.2)
        if name == "example":
            for j, (lab, w, col) in enumerate((("100 € / MOIS", "cent", GOLD), ("5 % PAR AN", "cinq", MINT), ("30 ANS", "trente", ICE))):
                tag(im, lab, 360, 300 + j * 160, tt - T(8, w), col, INK if j != 1 else WHITE, 40, (-1) ** j * 3); s("pop", T(8, w))
            tag(im, "EXEMPLE", 360, 170, lt - 0.05, WHITE, INK, 28)
        else:
            base, x0 = 820, 120
            vals = []; v = 0; dep = 0
            for m in range(361):
                if m % 12 == 0: vals.append((v, dep))
                v = v * (1 + 0.05 / 12) + 100; dep += 100
            p = ease(lt / 2.2); n = max(1, int(len(vals) * p))
            for j in range(n):
                vv, dd = vals[j]; x = x0 + j * 16
                d.rectangle([x, base - dd / 84000 * 520, x + 11, base], fill=(150, 150, 170))
                d.rectangle([x, base - vv / 84000 * 520, x + 11, base - dd / 84000 * 520], fill=LIME)
            if int(lt * 12) != int((lt - 1 / 30) * 12) and p < 1: s("tick", tt)
            tag(im, "ENVIRON 83 000 €", 420, 220, tt - T(8, "quatre-vingt-trois"), LIME, INK, 38, -3); s("cash", T(8, "quatre-vingt-trois"))
            tag(im, "36 000 € VERSÉS", 360, 880, tt - T(8, "trente-six"), (150, 150, 170), WHITE, 28, 2); s("pop", T(8, "trente-six"))
    elif name in ("invented", "fail"):
        d = home(im, tt, 13)
        if name == "invented":
            neon_card(im, "HISTOIRE INVENTÉE", 360, 440, lt - 0.05, "ATTENTION", (255, 120, 120), 500, 230); s("buzzer", s0 + 0.05)
        else:
            sib(d, 2, 140, FLOOR + 20, "happy", "smile", 0.6)
            r = random.Random(3)
            for j in range(5):
                x = 270 + j * 95; feet = FLOOR + 20
                fell = tt > T(9, "échouent") + j * 0.08
                person(d, x, feet, 180, ["red", "yellow", "teal", "violet", "pink"][j], "line" if fell else "dot", "flat", 0, None, tilt=40 if fell else 0)
                if fell: s("fall", T(9, "échouent") + j * 0.08, key=("f", j))
            tag(im, "1 RÉUSSIT", 170, 400, tt - T(9, "réussit"), MINT, WHITE, 28, -3); s("ding", T(9, "réussit"))
            tag(im, "BEAUCOUP ÉCHOUENT", 470, 330, tt - T(9, "échouent"), CORAL, WHITE, 28, 3)
            tag(im, "AUCUN RENDEMENT GARANTI", 360, 200, tt - T(9, "aucun"), WHITE, INK, 26, -2); s("stamp", T(9, "aucun"))
    elif name == "final":
        d = home(im, tt, 14)
        sib(d, 2, 170, FLOOR, "happy", "smile", 0.6)
        for j, (lab, w, col) in enumerate((("COMMENCE PETIT", "commence", GOLD), ("SANS DETTE", "dette", ICE), ("LAISSE LE TEMPS", "temps", LIME))):
            tag(im, lab, 460, 260 + j * 110, tt - T(10, w), col, INK, 28, (-1) ** j * 3); s("pop", T(10, w))
        t_ab = T(10, "Abonne"); tag(im, "ABONNE-TOI", 470, 690, tt - t_ab, CORAL, WHITE, 42, -4)
        if tt >= t_ab: s("pop", t_ab); s("sparkle", t_ab + 0.05)
        d = ImageDraw.Draw(im)
        d.text((360, 1172), "Histoire inventée. 5 %/an supposé, avant impôts et frais.", font=font(19, 600), fill=(220, 220, 235), anchor="mm")
        d.text((360, 1202), "Contenu éducatif, pas un conseil en investissement.", font=font(19, 600), fill=(220, 220, 235), anchor="mm")
    return im

V = RB.Video("audio_X06", PLAN_DEF, KEYW, scene, hold=HOLD, bpm=88)
if __name__ == "__main__":
    V.render(sys.argv[1])
