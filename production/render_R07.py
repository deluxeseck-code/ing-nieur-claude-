"""EXPLIQUÉ PAR SAMI n° 7 au format REC : « Crains le regret, pas l'échec » (05/12/2026).
Voix Kev (audio_X10, 1 204 crédits validés). Histoire inventée (Karim).
Source : Gilovich et Medvec (1995), Psychological Review 102(2) — à court terme on regrette surtout ses actions,
à long terme surtout ce qu'on n'a pas fait. Aucun autre chiffre. Tout est dessiné par code (D-001).
Usage : python3 render_R07.py SORTIE.mp4
"""
import math, random, sys
from PIL import Image, ImageDraw
import rec_base as RB
import rec_props as P
E = RB.E
W, H, FLOOR = E.W, E.H, E.FLOOR
font, ease, back, person, tag, neon_card, bubble, bokeh, bg = E.font, E.ease, E.back, E.person, E.tag, E.neon_card, E.bubble, E.bokeh, E.bg
LIME, INK, WHITE, CORAL, MINT, GOLD, VIOLET, AMBER, RECRED = E.LIME, E.INK, E.WHITE, E.CORAL, E.MINT, E.GOLD, E.VIOLET, E.AMBER, E.RECRED
ICE = (170, 220, 255); GREY = (190, 190, 200)

PLAN_DEF = [(0, None, 1, "hook"), (0, "Mauvaise", 1, "wrong"), (0, "coûte", 1, "pricey"),
            (1, None, 1, "karim"), (1, "idée", 1, "idea"),
            (2, None, 1, "tug"), (2, "L'échec", 1, "tug2"),
            (3, None, 1, "calc"), (3, "rigolent", 1, "laugh"),
            (4, None, 1, "silent"), (4, "paie", 1, "bill"),
            (5, None, 1, "study"), (5, "moment", 1, "short"), (5, "années", 1, "long"),
            (6, None, 1, "lesson"), (6, "regret", 1, "late"),
            (7, None, 1, "exercise"), (7, "soixante", 1, "old"),
            (8, None, 1, "scared"), (8, "attention", 1, "cliff"),
            (9, None, 1, "plan"),
            (10, None, 1, "choose"), (10, "quoi", 1, "final")]
KEYW = {"peur", "d'échouer", "mauvaise", "cher", "karim", "job", "salaire", "idée", "business", "peurs", "l'échec", "reste",
        "regret", "vas-y", "centime", "économies", "fondent", "rigolent", "bruit", "rien", "tard", "cornell", "fait",
        "années", "tenté", "échec", "leçon", "repars", "corriger", "exercice", "soixante", "bureau", "si", "risque",
        "vide", "garde", "teste", "week-end", "perdre", "euro", "jamais", "choisis", "décide", "commentaire", "abonne-toi"}
HOLD = {0: 0.3, 2: 0.2, 4: 0.3, 5: 0.4, 6: 0.3, 7: 0.4, 8: 0.2, 9: 0.3}
KARIM = dict(col="teal", hair="short", hair_col=(30, 24, 22))

def night(im, tt, seed=1, dim=0.0, place="night"):
    im.paste(bg(place))
    if dim: im.paste(Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), dim))
    bokeh(im, tt, [VIOLET, AMBER, ICE], 10, seed, 700)
    return ImageDraw.Draw(im)

def karim(d, x, feet, h=320, eyes="dot", mouth="smile", look=0.0, old=False, **kw):
    if old: return person(d, x, feet, h, KARIM["col"], eyes, mouth, look, "short", GREY, glasses=True, **kw)
    return person(d, x, feet, h, KARIM["col"], eyes, mouth, look, KARIM["hair"], KARIM["hair_col"], **kw)

def desk(d, x, base, glow=0.0):
    d.rectangle([x - 150, base - 150, x + 150, base - 130], fill=(120, 80, 50)); d.rectangle([x - 140, base - 130, x - 124, base], fill=(90, 60, 40)); d.rectangle([x + 124, base - 130, x + 140, base], fill=(90, 60, 40))
    d.rounded_rectangle([x - 70, base - 290, x + 70, base - 180], 10, fill=(30, 30, 40)); d.rounded_rectangle([x - 60, base - 280, x + 60, base - 190], 6, fill=(80, 140, 220) if not glow else (120, 190, 255))
    d.rectangle([x - 10, base - 180, x + 10, base - 150], fill=(30, 30, 40))
    for j in range(3): d.line([(x - 45, base - 262 + j * 22), (x + 30 - j * 15, base - 262 + j * 22)], fill=WHITE, width=4)

def hourglass(d, x, y, s, p, flip=False):
    w, h = 110 * s, 170 * s
    d.rectangle([x - w, y - h - 14 * s, x + w, y - h], fill=(150, 110, 60)); d.rectangle([x - w, y + h, x + w, y + h + 14 * s], fill=(150, 110, 60))
    d.polygon([(x - w * 0.85, y - h), (x + w * 0.85, y - h), (x + 8 * s, y), (x - 8 * s, y)], outline=ICE, width=4)
    d.polygon([(x - 8 * s, y), (x + 8 * s, y), (x + w * 0.85, y + h), (x - w * 0.85, y + h)], outline=ICE, width=4)
    top = 1 - p
    if top > 0.02: d.polygon([(x - w * 0.85 * top, y - h * top), (x + w * 0.85 * top, y - h * top), (x + 6 * s, y - 4), (x - 6 * s, y - 4)], fill=GOLD)
    if p > 0.02: d.polygon([(x - w * 0.85, y + h), (x + w * 0.85, y + h), (x + w * 0.85 * (1 - p * 0.6), y + h - h * p * 0.7), (x - w * 0.85 * (1 - p * 0.6), y + h - h * p * 0.7)], fill=GOLD)
    if 0.02 < p < 0.98: d.line([(x, y), (x, y + h - h * p * 0.7)], fill=GOLD, width=3)

def scene(V, name, im, lt, dur, tt, s0):
    s, T = V.sfx, V.T
    d = ImageDraw.Draw(im)
    if name == "hook":
        d = night(im, tt, 1, 0.3)
        desk(d, 470, FLOOR + 30); karim(d, 230, FLOOR + 30, 330, "wide", "o", 0.6, sweat=True)
        E.slam_text(im, "PEUR D'ÉCHOUER ?", 360, 250, lt + 0.09, 54, WHITE, -4)
        a = lt - 0.32
        if a >= 0:
            E.slam_text(im, "ÉCHEC", 360, 380, 1.0, 70, (150, 150, 165), 0)
            d = ImageDraw.Draw(im); d.line([(220, 380), (500, 380)], fill=RECRED, width=12)
            E.slam_text(im, "REGRET", 380, 470, a - 0.05, 96, LIME, -6)
        V.hook_sounds(); s("stamp", 0.4); s("riser", 1.0)
    elif name == "wrong":
        d = night(im, tt, 2)
        karim(d, 360, FLOOR + 30, 360, "wide", "o", 0)
        tag(im, "MAUVAISE PEUR", 360, 280, lt - 0.05, CORAL, WHITE, 40, -4); s("buzzer", s0 + 0.05)
        E.cross(d, 360, 560, 90, (lt - 0.3) / 0.3)
    elif name == "pricey":
        d = night(im, tt, 3)
        karim(d, 200, FLOOR + 30, 320, "dot", "flat", 0.6)
        E.ticket(d, 500, 520, 1.6, "FACTURE", "???")
        tag(im, "BIEN PLUS CHÈRE", 470, 280, tt - T(0, "cher") + 0.2, GOLD, INK, 34, 3); s("cash", T(0, "cher"))
    elif name == "karim":
        d = night(im, tt, 4, 0, "cafe")
        desk(d, 470, FLOOR + 20); karim(d, 220, FLOOR + 20, 340, "happy", "smile", 0.6)
        tag(im, "KARIM", 220, 330, lt - 0.05, LIME, INK, 34, -3); s("pop", s0 + 0.05)
        tag(im, "BON JOB", 470, 230, tt - T(1, "job"), WHITE, INK, 28, 3); s("pop", T(1, "job"))
        tag(im, "BON SALAIRE", 470, 310, tt - T(1, "salaire"), MINT, WHITE, 28, -3); s("cash", T(1, "salaire"))
    elif name == "idea":
        d = night(im, tt, 5, 0, "cafe")
        desk(d, 470, FLOOR + 20, 1); hx, hy, r = karim(d, 220, FLOOR + 20, 340, "wide", "big", 0.4)
        on = lt > 0.15
        if on:
            g = E.glow_layer(lambda q: q.ellipse([10, 10, 70, 70], fill=(255, 230, 120, 200)), 10, (80, 80)); im.paste(g, (int(hx - 40), int(hy - r - 110)), g); d = ImageDraw.Draw(im)
            s("ding", s0 + 0.15)
        d.ellipse([hx - 18, hy - r - 88, hx + 18, hy - r - 52], fill=(255, 230, 120) if on else (90, 90, 110)); d.rectangle([hx - 9, hy - r - 54, hx + 9, hy - r - 42], fill=(160, 160, 170))
        bubble(im, "mon propre business…", 430, 300, tt - T(1, "lancer"), 30, "left"); s("plop", T(1, "lancer"))
    elif name in ("tug", "tug2"):
        d = night(im, tt, 6)
        pull = 22 * math.sin(tt * 3.2)
        hx, hy, r = karim(d, 360 + pull, FLOOR + 20, 320, "wide", "o", 0, sweat=True)
        d.line([(40, 770), (360 + pull - 50, 770)], fill=(200, 170, 110), width=10); d.line([(360 + pull + 50, 770), (680, 770)], fill=(200, 170, 110), width=10)
        if int(lt * 3) != int((lt - 1 / 30) * 3): s("swoosh", tt)
        if name == "tug":
            tag(im, "2 PEURS", 360, 250, lt - 0.1, WHITE, INK, 36, -2); s("pop", s0 + 0.1)
        else:
            tag(im, "ÉCHEC : RESTE", 170, 420, tt - T(2, "reste"), (150, 150, 165), WHITE, 26, -4); s("hit", T(2, "reste"))
            tag(im, "REGRET : VAS-Y", 550, 420, tt - T(2, "vas-y"), LIME, INK, 26, 4); s("hit", T(2, "vas-y"))
            d = ImageDraw.Draw(im)
            if tt > T(2, "reste"): d.polygon([(50, 560), (120, 520), (120, 600)], fill=(150, 150, 165))
            if tt > T(2, "vas-y"): d.polygon([(670, 560), (600, 520), (600, 600)], fill=LIME)
    elif name in ("calc", "laugh"):
        d = night(im, tt, 7)
        if name == "calc":
            karim(d, 170, FLOOR + 20, 320, "dot", "flat", 0.6)
            for j, (lab, w, col) in enumerate((("PLUS DE SALAIRE", "salaire", CORAL), ("ÉCONOMIES QUI FONDENT", "économies", GOLD))):
                a = tt - T(3, w)
                tag(im, lab, 470, 300 + j * 130, a, col, WHITE if j == 0 else INK, 26, (-1) ** j * 3)
                if a >= 0: s("hit", T(3, w))
            a = tt - T(3, "fondent")
            E.piggy(d, 480, 680 + 30 * ease(a / 1.0) if a > 0 else 680, 1.0 - 0.4 * ease(a / 1.0) if a > 0 else 1.0, "ÉPARGNE")
            if a > 0: s("slide_down", T(3, "fondent"))
            tag(im, "AU CENTIME", 170, 330, tt - T(3, "centime"), WHITE, INK, 26, -4); s("tick", T(3, "centime"))
        else:
            karim(d, 360, FLOOR + 20, 320, "line", "flat", 0, sweat=True)
            for j, (col, hair, x) in enumerate((("red", "bob", 110), ("yellow", "short", 600))):
                person(d, x, FLOOR + 40, 280, col, "happy", "big", 1 if j == 0 else -1, hair, (60, 40, 30), bob=6 * abs(math.sin(tt * 9 + j)))
            for j in range(3): tag(im, "HA HA", 140 + j * 220, 330 + (j % 2) * 70, lt - 0.1 - j * 0.12, WHITE, INK, 26, (-1) ** j * 6)
            s("laugh", s0 + 0.1)
            tag(im, "LES GENS QUI RIGOLENT", 360, 220, lt - 0.05, CORAL, WHITE, 28, -2)
    elif name in ("silent", "bill"):
        d = night(im, tt, 8, 0.15)
        if name == "silent":
            hourglass(d, 360, 520, 1.1, min(1, lt / max(1.0, dur)))
            tag(im, "LE REGRET", 360, 220, lt - 0.05, LIME, INK, 38, -3); s("whoosh", s0 + 0.05)
            tag(im, "AUCUN BRUIT", 360, 820, tt - T(4, "bruit"), WHITE, INK, 30, 2)
            tag(im, "0 € AUJOURD'HUI", 560, 330, tt - T(4, "rien"), MINT, WHITE, 24, 4); s("pop", T(4, "rien"))
        else:
            karim(d, 180, FLOOR + 20, 320, "wide", "o", 0.6)
            y = 300 + 220 * ease((lt - 0.1) / 0.5)
            E.ticket(d, 500, y, 1.5, "À PAYER", "PLUS TARD"); s("slide_down", s0 + 0.1); s("stamp", s0 + 0.6)
    elif name in ("study", "short", "long"):
        d = night(im, tt, 9, 0, "gallery")
        if name == "study":
            neon_card(im, "UNIVERSITÉ CORNELL", 360, 380, lt - 0.05, "DES CHERCHEURS L'ONT OBSERVÉ", ICE, 520, 220); s("sting", s0 + 0.05)
            d.text((360, 640), "Gilovich & Medvec, Psychological Review, 1995", font=font(18, 600), fill=(220, 220, 235), anchor="mm")
        elif name == "short":
            tag(im, "SUR LE MOMENT", 360, 220, lt - 0.05, WHITE, INK, 32, -2); s("pop", s0 + 0.05)
            for j, (lab, v, col) in enumerate((("CE QU'ON A FAIT", 1.0, CORAL), ("PAS TENTÉ", 0.45, (150, 150, 170)))):
                x = 250 + j * 220; hgt = 380 * v * ease((lt - 0.2 - j * 0.15) / 0.5)
                d.rounded_rectangle([x - 60, FLOOR - 20 - hgt, x + 60, FLOOR - 20], 12, fill=col)
                d.text((x, FLOOR + 14), lab, font=font(20), fill=WHITE, anchor="mm")
            d.text((360, 330), "regret ressenti (schéma)", font=font(18, 600), fill=(220, 220, 235), anchor="mm")
        else:
            tag(im, "AVEC LES ANNÉES", 360, 220, lt - 0.05, WHITE, INK, 32, -2); s("pop", s0 + 0.05)
            x0, x1, base = 100, 640, 760
            d.line([(x0, 320), (x0, base), (x1, base)], fill=(200, 200, 220), width=4)
            p = ease(lt / 2.0); n = max(2, int(40 * p))
            fait = [(x0 + j * (x1 - x0) / 39, base - 260 + j * 4) for j in range(40)]
            pas = [(x0 + j * (x1 - x0) / 39, base - 120 - j * 7) for j in range(40)]
            d.line(fait[:n], fill=CORAL, width=7); d.line(pas[:n], fill=LIME, width=8)
            if int(lt * 10) != int((lt - 1 / 30) * 10) and p < 1: s("tick", tt)
            tag(im, "JAMAIS TENTÉ", 520, 390, tt - T(5, "tenté"), LIME, INK, 28, -3); s("ding", T(5, "tenté"))
            d.text((x1, base + 26), "le temps", font=font(18, 600), fill=(220, 220, 235), anchor="rm")
    elif name in ("lesson", "late"):
        d = night(im, tt, 10)
        if name == "lesson":
            fall = lt < 0.6; x = 200 + 300 * ease((lt - 0.6) / 1.2)
            karim(d, x, FLOOR + 20, 300, "line" if fall else "happy", "flat" if fall else "smile", 0.6, tilt=35 if fall else 0)
            if lt < 0.1: s("fall", s0)
            if lt > 0.6: s("slide_up", s0 + 0.6)
            tag(im, "UN ÉCHEC", 360, 220, lt - 0.05, (150, 150, 165), WHITE, 34, -3)
            tag(im, "= UNE LEÇON", 360, 300, tt - T(6, "leçon"), MINT, WHITE, 32, 3); s("ding", T(6, "leçon"))
        else:
            P.clock(d, 360, 520, 170, 11.9)
            E.slam_text(im, "TROP TARD", 360, 780, tt - T(6, "tard"), 76, RECRED, -4); s("slam", T(6, "tard"))
            tag(im, "UN REGRET", 360, 220, lt - 0.05, LIME, INK, 34, -3); s("pop", s0 + 0.05)
    elif name in ("exercise", "old"):
        d = night(im, tt, 11, 0, "cafe")
        desk(d, 470, FLOOR + 20)
        if name == "exercise":
            karim(d, 220, FLOOR + 20, 340, "line", "flat", 0.6)
            tag(im, "UN EXERCICE", 360, 230, tt - T(7, "exercice"), WHITE, INK, 34, -3); s("whoosh", T(7, "exercice"))
            d.text((220, 450), "?", font=font(70), fill=ICE, anchor="mm")
        else:
            karim(d, 220, FLOOR + 20, 330, None, "flat", 0.6, old=True)
            tag(im, "60 ANS", 220, 330, lt - 0.05, GREY, INK, 34, -3); s("pop", s0 + 0.05)
            tag(im, "MÊME BUREAU", 470, 300, tt - T(7, "bureau"), WHITE, INK, 26, 3); s("pop", T(7, "bureau"))
            bubble(im, "et si… ?", 420, 420, tt - T(7, "si"), 40, "left"); s("plop", T(7, "si"))
    elif name in ("scared", "cliff"):
        d = night(im, tt, 12)
        if name == "scared":
            karim(d, 360, FLOOR + 20, 360, "wide", "o", 0, sweat=True)
            neon_card(im, "PLUS PEUR", 360, 280, lt - 0.05, "QUE LE RISQUE", (255, 120, 120), 420, 190); s("sting", s0 + 0.05)
        else:
            d.polygon([(0, FLOOR - 40), (420, FLOOR - 40), (440, H), (0, H)], fill=(60, 50, 80))
            d.rectangle([0, FLOOR - 48, 420, FLOOR - 36], fill=(110, 90, 130))
            x = 360 - 110 * ease((lt - 0.4) / 0.4)
            karim(d, x, FLOOR - 40, 300, "wide" if lt < 0.6 else "dot", "o" if lt < 0.6 else "smile", 0.6)
            if lt > 0.4: s("slide_down", s0 + 0.4)
            tag(im, "PAS DANS LE VIDE", 470, 260, tt - T(8, "vide"), LIME, INK, 32, -3); s("stamp", T(8, "vide"))
            d.text((580, 640), "VIDE", font=font(30), fill=(120, 110, 150), anchor="mm")
    elif name == "plan":
        d = night(im, tt, 13)
        tag(im, "SON PLAN PRUDENT", 360, 200, lt - 0.05, LIME, INK, 34, -3); s("whoosh", s0 + 0.05)
        for j, (lab, w) in enumerate((("IL GARDE SON SALAIRE", "garde"), ("IL TESTE LE SOIR ET LE WEEK-END", "teste"), ("UNE PERTE MAXIMUM FIXÉE", "fixe"))):
            a = tt - T(9, w); y = 380 + j * 150
            if a < 0: continue
            P.checkbox(d, 90, y, 34, (a - 0.1) / 0.3); s("ding", T(9, w) + 0.1)
            tag(im, lab, 390, y, a, WHITE, INK, 24, 0)
        tag(im, "PAS UN EURO DE PLUS", 400, 840, tt - T(9, "euro"), CORAL, WHITE, 26, 2); s("stamp", T(9, "euro"))
    elif name in ("choose", "final"):
        d = night(im, tt, 14, 0, "bricks")
        if name == "choose":
            karim(d, 200, FLOOR + 20, 340, "happy", "smile", 0.6)
            tag(im, "LA PEUR RESTE", 470, 300, lt - 0.05, (150, 150, 165), WHITE, 28, -3); s("pop", s0 + 0.05)
            neon_card(im, "TU CHOISIS", 470, 520, tt - T(10, "choisis"), "LAQUELLE DÉCIDE", VIOLET, 400, 200); s("sting", T(10, "choisis"))
        else:
            karim(d, 190, FLOOR, 340, "happy", "smile", 0.5)
            bubble(im, "ton « et si » ?", 450, 330, lt - 0.05, 36, "left"); s("plop", s0 + 0.05)
            tag(im, "DIS-LE EN COMMENTAIRE", 460, 470, tt - T(10, "commentaire"), GOLD, INK, 24, 2); s("pop", T(10, "commentaire"))
            t_ab = T(10, "abonne"); tag(im, "ABONNE-TOI", 470, 660, tt - t_ab, CORAL, WHITE, 42, -4)
            if tt >= t_ab: s("pop", t_ab); s("sparkle", t_ab + 0.05)
            s("riser", s0)
            d = ImageDraw.Draw(im)
            d.text((360, 1160), "Histoire inventée. Contenu éducatif, pas un conseil financier.", font=font(18, 600), fill=(220, 220, 235), anchor="mm")
            d.text((360, 1188), "Étude : Gilovich & Medvec, Psychological Review, 1995.", font=font(18, 600), fill=(220, 220, 235), anchor="mm")
    return im

V = RB.Video("audio_X10", PLAN_DEF, KEYW, scene, hold=HOLD, bpm=86)
if __name__ == "__main__":
    V.render(sys.argv[1])
