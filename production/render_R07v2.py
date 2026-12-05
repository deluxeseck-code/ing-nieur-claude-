"""EXPLIQUÉ PAR SAMI n° 7, v2 (script à haute rétention, D-015) au format REC : « Crains le regret, pas l'échec » (05/12/2026).
Voix Kev (audio_X11 : 9 clips neufs, 1 138 crédits validés + clips 9 et 10 repris d'audio_X10).
Hook mystère (ÉCHEC barré, « ??? »), boucle ouverte (« à la fin, l'exercice »), relances, fin qui reboucle sur le hook. Histoire inventée (Karim).
Source : Gilovich et Medvec (1995), Psychological Review 102(2) — à court terme on regrette surtout ses actions,
à long terme surtout ce qu'on n'a pas fait. Aucun autre chiffre. Tout est dessiné par code (D-001).
Usage : python3 render_R07v2.py SORTIE.mp4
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

PLAN_DEF = [(0, None, 1, "hook"), (0, "n'est", 1, "notfail"), (0, "C'est", 1, "mystery"), (0, "fin", 1, "promise"),
            (1, None, 1, "karim"), (1, "idée", 1, "idea"), (1, "Mais", 1, "never"),
            (2, None, 1, "tug"), (2, "L'échec", 1, "tug2"),
            (3, None, 1, "calc"), (3, "Plus", 1, "melt"), (3, "rigolent", 1, "laugh"),
            (4, None, 1, "silent"), (4, "Aujourd'hui", 1, "silent2"), (4, "facture", 1, "bill"),
            (5, None, 1, "study"), (5, "moment", 1, "short"), (5, "années", 1, "long"),
            (6, None, 1, "lesson"), (6, "regret", 1, "late"),
            (7, None, 1, "exercise"), (7, "soixante", 1, "old"),
            (8, None, 1, "scared"), (8, "attention", 1, "cliff"),
            (9, None, 1, "plan"), (9, "fixe", 1, "plan2"),
            (10, None, 1, "share"), (10, "toi", 1, "final"), (10, "Parce", 1, "loop")]
KEYW = {"cher", "vie", "échec", "autre", "fin", "l'exercice", "karim", "job", "salaire", "idée", "business", "jamais", "pourquoi",
        "peurs", "l'échec", "reste", "regret", "vas-y", "gros", "plan", "économies", "fondent", "rigolent", "invisible", "rien",
        "facture", "tard", "cornell", "fait", "années", "mal", "tenté", "leçon", "corriger", "soixante", "bureau", "chaise", "si",
        "risque", "attention", "vide", "garde", "teste", "week-end", "perdre", "euro", "envoie", "projet", "toi", "commentaire", "abonne-toi"}
HOLD = {0: 0.2, 1: 0.2, 2: 0.2, 4: 0.3, 5: 0.3, 6: 0.3, 7: 0.3, 8: 0.2, 9: 0.3}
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

def rays(im, cx, cy, a, col=(255, 230, 120), n=12, r0=60, r1=170):
    """Rayons qui tournent autour d'un point (ampoule, révélation)."""
    if a < 0: return
    k = ease(a / 0.3)
    def f(q):
        for j in range(n):
            ang = j * 2 * math.pi / n + a * 0.8
            q.line([(100 + math.cos(ang) * r0 * k / 2, 100 + math.sin(ang) * r0 * k / 2),
                    (100 + math.cos(ang) * r1 * k / 2, 100 + math.sin(ang) * r1 * k / 2)], fill=col + (220,), width=6)
    g = E.glow_layer(f, 6, (200, 200)); im.paste(g, (int(cx - 100), int(cy - 100)), g)

def pulse(im, k, col=RECRED):
    """Voile coloré sur les bords (battement de tension)."""
    if k <= 0: return im
    return Image.composite(Image.new("RGB", (W, H), col), im, VIG_MASK.point(lambda v: int(v * min(1.0, k))))

_m = Image.new("L", (W, H), 0); _q = ImageDraw.Draw(_m)
for _j in range(30): _q.rectangle([_j * 6, _j * 6, W - _j * 6, H - _j * 6], outline=int(150 * (1 - _j / 30)), width=6)
VIG_MASK = _m

def coins_fall(d, lt, x, y, n=8, seed=3):
    r = random.Random(seed)
    for j in range(n):
        a = lt - j * 0.09
        if a < 0: continue
        E.coin(d, x + r.uniform(-60, 60), y + 600 * a * a + 80 * a, 14)

def scene(V, name, im, lt, dur, tt, s0):
    s, T = V.sfx, V.T
    d = ImageDraw.Draw(im)
    if name in ("hook", "notfail"):   # HOOK : plein dès la 1re image, question + ÉCHEC barré + mystère (la réponse arrive plus tard)
        d = night(im, tt, 1, 0.35)
        desk(d, 500, FLOOR + 30, 0.5 + 0.5 * math.sin(tt * 20))
        hx, hy, r = karim(d, 230, FLOOR + 30, 340, "wide", "o", 0.6, sweat=True, bob=5 * abs(math.sin(tt * 14)))
        for j in range(5 if name == "hook" else 0):   # billets qui s'envolent (à droite, loin du visage)
            a = lt + j * 0.17; x = 580 + 90 * math.sin(j * 1.7 + a * 1.4); y = 840 - 520 * ((a * 0.7 + j * 0.2) % 1)
            P.banknote(d, x, y, 0.5, "", (120, 200, 140), (-1) ** j * 12)
        hk = name == "hook"
        E.slam_text(im, "LE PLUS CHER", 360, 200, lt + 0.09 if hk else 1, 76, GOLD, -4)
        E.slam_text(im, "DE TA VIE ?", 360, 290, lt - 0.12 if hk else 1, 58, WHITE, -2)
        a = tt - T(0, "échec") if not hk else -1
        E.slam_text(im, "L'ÉCHEC", 360, 420, a, 92, (170, 170, 185), 0); s("stamp", T(0, "échec"))
        p = (a - 0.25) / 0.18
        if p > 0:
            d = ImageDraw.Draw(im); d.line([(170, 440), (170 + 380 * min(1, p), 400)], fill=RECRED, width=16)
            d.text((560, 470), "NON", font=font(40), fill=RECRED, anchor="mm", stroke_width=4, stroke_fill=(10, 8, 16))
            s("scratch", T(0, "échec") + 0.25); s("buzzer", T(0, "échec") + 0.3)
        if hk:
            d = ImageDraw.Draw(im); E.coin_burst(d, lt - 0.3, 360, 300, 22, 5)
            V.hook_sounds(); s("heartbeat", 0.05); s("cash", 0.34); s("riser", 0.3)
        else:
            im = pulse(im, 0.7 * max(0.0, 1 - abs(a - 0.3) / 0.3))
    elif name == "mystery":   # « C'est autre chose » : la réponse reste cachée (boucle ouverte)
        d = night(im, tt, 2, 0.2)
        karim(d, 200, FLOOR + 30, 330, "wide", "o", 0.6)
        k = back((lt - 0.05) / 0.35)
        if k > 0:   # carte retournée face cachée qui tremble
            sh = 4 * math.sin(tt * 30) if lt > 0.4 else 0
            g = E.glow_layer(lambda q: q.rounded_rectangle([20, 20, 300, 400], 24, fill=VIOLET + (200,)), 18, (320, 420)); im.paste(g, (int(500 - 160 + sh), int(520 - 210)), g)
            d = ImageDraw.Draw(im)
            d.rounded_rectangle([500 - 130 * k + sh, 520 - 180 * k, 500 + 130 * k + sh, 520 + 180 * k], 20, fill=(30, 24, 50), outline=VIOLET, width=6)
            if k > 0.6: d.text((500 + sh, 520), "?", font=font(int(170 * min(1, k))), fill=LIME, anchor="mm")
            s("whoosh", s0 + 0.05); s("shimmer", s0 + 0.15)
        tag(im, "AUTRE CHOSE…", 360, 230, lt - 0.1, WHITE, INK, 38, -3); s("pop", s0 + 0.1)
    elif name == "promise":   # « À la fin, je te donne l'exercice » : promesse tenue au plan « exercise »
        d = night(im, tt, 3, 0.1)
        hx, hy, r = karim(d, 200, FLOOR + 30, 320, "dot", "smile", 0.6)
        y = 560 - 10 * abs(math.sin(tt * 6))
        P.gift(d, 500, y, 1.5 * back((lt - 0.05) / 0.35)); s("pop", s0 + 0.05); s("ui_tick", s0 + 0.2)
        tag(im, "À LA FIN", 500, 300, lt - 0.1, LIME, INK, 38, -3); s("hit", s0 + 0.1)
        a = tt - T(0, "l'exercice")
        tag(im, "L'EXERCICE QUI L'A FAIT BOUGER", 360, 820, a, GOLD, INK, 24, 2); s("ding", T(0, "l'exercice"))
        rays(im, 500, y, lt - 0.2, GOLD, 12, 90, 260)
    elif name == "karim":
        d = night(im, tt, 4, 0, "cafe")
        desk(d, 470, FLOOR + 20); karim(d, 220, FLOOR + 20, 340, "happy", "smile", 0.6, bob=3 * math.sin(tt * 5))
        tag(im, "KARIM", 220, 330, lt - 0.05, LIME, INK, 36, -3); s("pop", s0 + 0.05); s("whoosh", s0)
        tag(im, "BON JOB", 470, 220, tt - T(1, "job"), WHITE, INK, 30, 3); s("ui_tick", T(1, "job"))
        a = tt - T(1, "salaire")
        tag(im, "BON SALAIRE", 470, 310, a, MINT, WHITE, 30, -3)
        if a > 0:
            s("cash", T(1, "salaire"))
            for j in range(3):
                if a > 0.1 + j * 0.1: E.coin(d, 560 + j * 34, 380 - 8 * back((a - 0.1 - j * 0.1) / 0.3), 16)
    elif name == "idea":
        d = night(im, tt, 5, 0, "cafe")
        desk(d, 470, FLOOR + 20, 1); hx, hy, r = karim(d, 220, FLOOR + 20, 340, "wide", "big", 0.4)
        on = lt > 0.15
        if on:
            rays(im, hx, hy - r - 70, lt - 0.15)
            g = E.glow_layer(lambda q: q.ellipse([10, 10, 70, 70], fill=(255, 230, 120, 200)), 10, (80, 80)); im.paste(g, (int(hx - 40), int(hy - r - 110)), g)
            s("ding", s0 + 0.15); s("shimmer", s0 + 0.15)
        d = ImageDraw.Draw(im)
        d.ellipse([hx - 18, hy - r - 88, hx + 18, hy - r - 52], fill=(255, 230, 120) if on else (90, 90, 110)); d.rectangle([hx - 9, hy - r - 54, hx + 9, hy - r - 42], fill=(160, 160, 170))
        a = tt - T(1, "années")
        tag(im, "DEPUIS DES ANNÉES", 470, 220, a, GOLD, INK, 26, 3); s("pop", T(1, "années"))
        bubble(im, "mon propre business…", 470, 380, tt - T(1, "lancer"), 30, "left"); s("plop", T(1, "lancer"))
    elif name == "never":   # relance : « Mais il ne le fait jamais. »
        d = night(im, tt, 5, 0.25, "cafe")
        desk(d, 470, FLOOR + 20); karim(d, 220, FLOOR + 20, 340, "line", "flat", 0.6)
        bubble(im, "mon propre business…", 470, 380, 1, 30, "left")
        a = tt - T(1, "jamais")
        if a > 0:
            d = ImageDraw.Draw(im); E.cross(d, 470, 380, 120, a / 0.3)
        E.slam_text(im, "JAMAIS", 360, 230, a, 96, RECRED, -5); s("slam", T(1, "jamais")); s("buzzer", T(1, "jamais") + 0.05)
    elif name in ("tug", "tug2"):
        d = night(im, tt, 6, 0.1)
        pull = 26 * math.sin(tt * 3.2)
        hx, hy, r = karim(d, 360 + pull, FLOOR + 20, 320, "wide", "o", 0, sweat=True)
        d.line([(40, 770), (360 + pull - 50, 770)], fill=(200, 170, 110), width=10); d.line([(360 + pull + 50, 770), (680, 770)], fill=(200, 170, 110), width=10)
        if int(lt * 3) != int((lt - 1 / 30) * 3): s("swoosh", tt)
        if name == "tug":
            E.slam_text(im, "POURQUOI ?", 360, 220, lt - 0.02, 80, LIME, -4); s("slam", s0)
            tag(im, "2 PEURS", 360, 340, tt - T(2, "peurs"), WHITE, INK, 36, -2); s("pop", T(2, "peurs")); s("heartbeat", T(2, "peurs") + 0.2)
            neon_card(im, "ÉCHEC", 160, 640, lt - 0.6, None, (150, 150, 170), 200, 100); s("ui_tick", s0 + 0.6)
            neon_card(im, "REGRET", 560, 640, lt - 0.85, None, LIME, 220, 100); s("ui_tick", s0 + 0.85, key="t2")
        else:
            neon_card(im, "ÉCHEC", 160 - 10 * max(0, -math.sin(tt * 3.2)), 640, 1, None, (150, 150, 170), 200, 100)
            neon_card(im, "REGRET", 560 + 10 * max(0, math.sin(tt * 3.2)), 640, 1, None, LIME, 220, 100)
            tag(im, "RESTE !", 160, 420, tt - T(2, "reste"), (150, 150, 165), WHITE, 34, -4); s("hit", T(2, "reste"))
            tag(im, "VAS-Y !", 560, 420, tt - T(2, "vas-y"), LIME, INK, 34, 4); s("hit", T(2, "vas-y"))
            d = ImageDraw.Draw(im)
            if tt > T(2, "reste"): d.polygon([(40, 520), (110, 480), (110, 560)], fill=(150, 150, 165))
            if tt > T(2, "vas-y"): d.polygon([(680, 520), (610, 480), (610, 560)], fill=LIME)
    elif name in ("calc", "melt", "laugh"):
        d = night(im, tt, 7)
        if name == "calc":
            karim(d, 170, FLOOR + 20, 320, "dot", "flat", 0.6)
            a = tt - T(3, "gros")
            k = back((lt - 0.05) / 0.4)
            if k > 0:   # loupe géante
                rr = 130 * k
                d.ellipse([470 - rr, 520 - rr, 470 + rr, 520 + rr], fill=(40, 50, 70), outline=ICE, width=10)
                d.line([(470 + rr * 0.7, 520 + rr * 0.7), (470 + rr * 1.3, 520 + rr * 1.3)], fill=(150, 110, 60), width=24)
                if a > 0:
                    zz = 1 + 0.6 * ease(a / 0.4)
                    d.text((470, 520), "ÉCHEC", font=font(int(30 * zz)), fill=CORAL, anchor="mm")
                s("whoosh", s0 + 0.05)
            tag(im, "EN GROS PLAN", 470, 250, a, WHITE, INK, 32, -3); s("hit", T(3, "gros"))
        elif name == "melt":
            karim(d, 170, FLOOR + 20, 320, "wide", "o", 0.6, sweat=True)
            tag(im, "PLUS DE SALAIRE", 470, 220, lt - 0.05, CORAL, WHITE, 26, 3); s("hit", s0 + 0.05); s("fall", s0 + 0.15)
            tag(im, "ÉCONOMIES QUI FONDENT", 470, 320, tt - T(3, "économies"), GOLD, INK, 26, -3); s("hit", T(3, "économies"))
            a = tt - T(3, "fondent")
            k = ease(a / 1.2) if a > 0 else 0
            E.piggy(d, 480, 640 + 40 * k, 1.0 - 0.45 * k, "ÉPARGNE")
            if a > 0:
                s("slide_down", T(3, "fondent"))
                for j in range(6):   # gouttes qui coulent
                    b = (a * 1.4 + j * 0.17) % 1
                    d.ellipse([440 + j * 16 - 6, 700 + b * 120, 440 + j * 16 + 6, 716 + b * 120], fill=GOLD)
        else:
            karim(d, 360, FLOOR + 20, 300, "line", "flat", 0, sweat=True)
            for j, (col, hair, x) in enumerate((("red", "bob", 110), ("yellow", "short", 600))):
                person(d, x, FLOOR + 40, 280, col, "happy", "big", 1 if j == 0 else -1, hair, (60, 40, 30), bob=6 * abs(math.sin(tt * 9 + j)))
            for j in range(3):
                tag(im, "HA HA", 140 + j * 220, 330 + (j % 2) * 70 + 6 * math.sin(tt * 18 + j), lt - 0.05 - j * 0.1, WHITE, INK, 28, (-1) ** j * 6)
                s("pop", s0 + 0.05 + j * 0.1, key=("ha", j))
            s("laugh", s0 + 0.05)
            tag(im, "LES GENS QUI RIGOLENT", 360, 220, lt - 0.02, CORAL, WHITE, 28, -2)
    elif name in ("silent", "silent2", "bill"):
        d = night(im, tt, 8, 0.2)
        if name == "silent":
            hourglass(d, 360, 560, 1.1, min(1, lt / 6))
            tag(im, "LE REGRET", 360, 220, lt - 0.05, LIME, INK, 40, -3); s("whoosh", s0 + 0.05); s("tictac", s0 + 0.3)
            a = tt - T(4, "invisible")
            tag(im, "INVISIBLE", 360, 860, a, WHITE, INK, 32, 2); s("shimmer", T(4, "invisible"))
            if a > 0: d = ImageDraw.Draw(im); d.text((560, 380), "chut…", font=font(34), fill=ICE, anchor="mm")
        elif name == "silent2":
            hourglass(d, 360, 560, 1.1, min(1, (lt + 2) / 6))
            tag(im, "0 € AUJOURD'HUI", 360, 220, lt - 0.05, MINT, WHITE, 34, -3); s("ding", s0 + 0.05)
            tag(im, "RIEN… POUR L'INSTANT", 360, 860, tt - T(4, "rien"), WHITE, INK, 30, 3); s("tictac", T(4, "rien"))
        else:
            karim(d, 180, FLOOR + 20, 320, "wide", "o", 0.6, sweat=True)
            y = 300 + 220 * back((lt - 0.05) / 0.4)
            E.ticket(d, 500, y, 1.5, "À PAYER", "PLUS TARD"); s("slide_down", s0 + 0.05)
            E.slam_text(im, "LA FACTURE", 470, 240, lt - 0.02, 54, RECRED, -4); s("stamp", s0)
            tag(im, "PLUS TARD", 470, 820, tt - T(4, "tard"), CORAL, WHITE, 32, 3); s("tictac", T(4, "tard"))
    elif name in ("study", "short", "long"):
        d = night(im, tt, 9, 0, "gallery")
        if name == "study":
            neon_card(im, "UNIVERSITÉ CORNELL", 360, 330, lt - 0.05, "DES CHERCHEURS L'ONT OBSERVÉ", ICE, 520, 220); s("sting", s0 + 0.05); s("shimmer", s0 + 0.1)
            for j, (col, hair, x) in enumerate((("blue", "bob", 200), ("violet", "short", 360), ("orange", "long", 520))):
                if lt > 0.4 + j * 0.15:
                    person(d, x, FLOOR + 40, 230, col, "dot", "smile", 0, hair, (50, 34, 30), glasses=True); s("pop", s0 + 0.4 + j * 0.15, key=("res", j))
            d = ImageDraw.Draw(im)
            d.text((360, 520), "Gilovich & Medvec, Psychological Review, 1995", font=font(18, 600), fill=(220, 220, 235), anchor="mm")
        elif name == "short":
            tag(im, "SUR LE MOMENT", 360, 220, lt - 0.05, WHITE, INK, 34, -2); s("pop", s0 + 0.05)
            for j, (lab, v, col) in enumerate((("CE QU'ON A FAIT", 1.0, CORAL), ("PAS TENTÉ", 0.45, (150, 150, 170)))):
                x = 250 + j * 220; hgt = 380 * v * back((lt - 0.2 - j * 0.2) / 0.5)
                if hgt > 0: d.rounded_rectangle([x - 60, FLOOR - 20 - hgt, x + 60, FLOOR - 20], 12, fill=col)
                if lt > 0.2 + j * 0.2: s("slide_up", s0 + 0.2 + j * 0.2, key=("bar", j))
                d.text((x, FLOOR + 14), lab, font=font(20), fill=WHITE, anchor="mm")
            d.text((360, 330), "regret ressenti (schéma)", font=font(18, 600), fill=(220, 220, 235), anchor="mm")
            a = tt - T(5, "fait")
            if a > 0: tag(im, "AÏE", 250, 420 + 0 * a, a, CORAL, WHITE, 26, -5); s("hit", T(5, "fait"))
        else:
            tag(im, "AVEC LES ANNÉES", 360, 220, lt - 0.05, WHITE, INK, 34, -2); s("pop", s0 + 0.05)
            x0, x1, base = 100, 640, 760
            d.line([(x0, 320), (x0, base), (x1, base)], fill=(200, 200, 220), width=4)
            p = ease(lt / 2.0); n = max(2, int(40 * p))
            fait = [(x0 + j * (x1 - x0) / 39, base - 260 + j * 4) for j in range(40)]
            pas = [(x0 + j * (x1 - x0) / 39, base - 120 - j * 7) for j in range(40)]
            d.line(fait[:n], fill=CORAL, width=7); d.line(pas[:n], fill=LIME, width=8)
            ex, ey = pas[n - 1]
            g = E.glow_layer(lambda q: q.ellipse([10, 10, 50, 50], fill=LIME + (230,)), 8, (60, 60)); im.paste(g, (int(ex - 30), int(ey - 30)), g); d = ImageDraw.Draw(im)
            if int(lt * 10) != int((lt - 1 / 30) * 10) and p < 1: s("tick", tt)
            a = tt - T(5, "tenté")
            tag(im, "JAMAIS TENTÉ", 500, 380, a, LIME, INK, 30, -3)
            tag(im, "LE PLUS MAL", 260, 300, tt - T(5, "mal"), CORAL, WHITE, 24, 3); s("hit", T(5, "mal")); s("ding", T(5, "tenté")); s("cine_hit", T(5, "tenté"))
            d.text((x1, base + 26), "le temps", font=font(18, 600), fill=(220, 220, 235), anchor="rm")
    elif name in ("lesson", "late"):
        d = night(im, tt, 10)
        if name == "lesson":
            fall = lt < 0.6; x = 200 + 300 * ease((lt - 0.6) / 1.2)
            karim(d, x, FLOOR + 20 - (40 * math.sin(min(1, (lt - 0.6) / 0.4) * math.pi) if 0.6 < lt < 1.0 else 0), 300,
                  "line" if fall else "happy", "flat" if fall else "smile", 0.6, tilt=35 if fall else 0)
            if lt < 0.1: s("fall", s0)
            if lt > 0.6: s("boing", s0 + 0.6)
            tag(im, "UN ÉCHEC", 360, 220, lt - 0.05, (150, 150, 165), WHITE, 36, -3)
            a = tt - T(6, "leçon")
            tag(im, "= UNE LEÇON", 360, 300, a, MINT, WHITE, 34, 3); s("ding", T(6, "leçon"))
            if a > 0: d = ImageDraw.Draw(im); E.confetti(d, a * 0.6, 9, 360, 420) if a < 2 else None
            a = tt - T(6, "leçon") - 0.4
            if a > 0:
                d = ImageDraw.Draw(im); L_ = 140 + 240 * ease(a / 0.4)
                d.line([(140, 820), (L_, 820)], fill=MINT, width=10); d.polygon([(L_, 795), (L_ + 40, 820), (L_, 845)], fill=MINT); s("swoosh", T(6, "leçon") + 0.4)
        else:
            P.clock(d, 360, 520, 170, 11.9)
            a = tt - T(6, "corriger")
            if a > 0:   # verre fêlé
                r_ = random.Random(3)
                for j in range(7):
                    ang = r_.uniform(0, 2 * math.pi); L_ = 170 * ease(a / 0.2)
                    d.line([(360, 520), (360 + math.cos(ang) * L_, 520 + math.sin(ang) * L_)], fill=WHITE, width=3)
                s("shatter", T(6, "corriger"))
                im = pulse(im, 1 - a / 0.5)
            E.slam_text(im, "TROP TARD", 360, 790, a, 80, RECRED, -4); s("slam", T(6, "corriger"))
            tag(im, "UN REGRET", 360, 220, lt - 0.05, LIME, INK, 36, -3); s("pop", s0 + 0.05); s("tictac", s0 + 0.2)
    elif name in ("exercise", "old"):
        d = night(im, tt, 11, 0, "cafe")
        desk(d, 470, FLOOR + 20)
        if name == "exercise":
            hx, hy, r = karim(d, 220, FLOOR + 20, 340, "line", "flat", 0.6)
            E.slam_text(im, "L'EXERCICE", 360, 220, lt - 0.02, 72, GOLD, -4); s("slam", s0); s("sparkle", s0 + 0.1)
            if lt < 0.9:   # le cadeau promis s'ouvre
                k = ease(lt / 0.5); P.gift(d, 520, 420 - 60 * k, 1.2)
                rays(im, 520, 400, lt, GOLD, 12, 80, 240); d = ImageDraw.Draw(im)
            a = tt - T(7, "imagine")
            for j in range(3):   # bulles de pensée qui montent
                if a > j * 0.15:
                    rr = 12 + j * 10; d.ellipse([hx + 40 + j * 50 - rr, hy - r - 20 - j * 60 - rr, hx + 40 + j * 50 + rr, hy - r - 20 - j * 60 + rr], fill=(230, 230, 245))
                    s("plop", T(7, "imagine") + j * 0.15, key=("th", j))
            if a > 0.5:
                bubble(im, "moi, plus tard…", 480, 360, a - 0.5, 28, "left"); s("shimmer", T(7, "imagine") + 0.5)
        else:
            karim(d, 220, FLOOR + 20, 330, None, "flat", 0.6, old=True)
            tag(im, "60 ANS", 220, 330, lt - 0.05, GREY, INK, 36, -3); s("pop", s0 + 0.05); s("piano", s0 + 0.1)
            tag(im, "MÊME BUREAU", 470, 220, tt - T(7, "bureau"), WHITE, INK, 28, 3); s("ui_tick", T(7, "bureau"))
            tag(im, "MÊME CHAISE", 500, 280, tt - T(7, "chaise"), WHITE, INK, 24, -3); s("ui_tick", T(7, "chaise"), key="ch")
            bubble(im, "et si… ?", 470, 380, tt - T(7, "si"), 44, "left"); s("plop", T(7, "si")); s("piano", T(7, "si") + 0.1, key="p2")
    elif name in ("scared", "cliff"):
        d = night(im, tt, 12)
        if name == "scared":
            sh = 4 * math.sin(tt * 40)
            karim(d, 360 + sh, FLOOR + 20, 360, "wide", "o", 0, sweat=True)
            neon_card(im, "PLUS PEUR", 360, 280, lt - 0.05, "QUE LE RISQUE", (255, 120, 120), 420, 190); s("sting", s0 + 0.05)
            s("heartbeat", s0 + 0.2); s("heartbeat", s0 + 1.1, key="hb2")
            im = pulse(im, 0.6 * abs(math.sin(lt * 3.4)))
        else:
            d.polygon([(0, FLOOR - 40), (420, FLOOR - 40), (440, H), (0, H)], fill=(60, 50, 80))
            d.rectangle([0, FLOOR - 48, 420, FLOOR - 36], fill=(110, 90, 130))
            x = 360 - 110 * ease((lt - 0.4) / 0.4)
            karim(d, x, FLOOR - 40, 300, "wide" if lt < 0.6 else "dot", "o" if lt < 0.6 else "smile", 0.6)
            if lt > 0.4: s("slide_down", s0 + 0.4)
            tag(im, "ATTENTION", 360, 220, lt - 0.05, AMBER, INK, 34, 3); s("buzzer", s0 + 0.05)
            tag(im, "PAS DANS LE VIDE", 470, 320, tt - T(8, "vide"), LIME, INK, 32, -3); s("stamp", T(8, "vide"))
            d = ImageDraw.Draw(im); d.text((580, 640), "VIDE", font=font(30), fill=(120, 110, 150), anchor="mm")
    elif name in ("plan", "plan2"):
        d = night(im, tt, 13)
        tag(im, "SON PLAN PRUDENT", 360, 200, lt - 0.05 if name == "plan" else 1, LIME, INK, 36, -3)
        if name == "plan": s("whoosh", s0 + 0.05)
        for j, (lab, w) in enumerate((("IL GARDE SON SALAIRE", "garde"), ("IL TESTE LE SOIR ET LE WEEK-END", "teste"), ("UNE PERTE MAXIMUM FIXÉE", "fixe"))):
            a = tt - T(9, w); y = 360 + j * 150
            if a < 0: continue
            P.checkbox(d, 90, y, 34, (a - 0.1) / 0.3); s("ding", T(9, w) + 0.1); s("pop", T(9, w))
            tag(im, lab, 390, y, a, WHITE, INK, 24, 0)
        if name == "plan":
            pass
        else:
            a = tt - T(9, "euro")
            if a > 0:
                E.slam_text(im, "PAS UN EURO DE PLUS", 360, 830, a, 40, CORAL, 2); s("stamp", T(9, "euro")); s("hit", T(9, "euro"))
    elif name in ("share", "final", "loop"):
        d = night(im, tt, 14, 0, "bricks")
        if name == "share":   # déclencheur de partage
            karim(d, 190, FLOOR + 20, 330, "happy", "smile", 0.6, bob=3 * abs(math.sin(tt * 6)))
            sx, sy = 510, 600
            k = back((lt - 0.05) / 0.35)
            if k > 0:
                x0, y0, x1, y1 = P.phone(d, sx, sy, 0.6 * k, (40, 60, 90)); s("whoosh", s0 + 0.05)
                if k > 0.8:   # écran : bulle de message + bouton envoyer
                    d.rounded_rectangle([x0 + 14, y0 + 40, x1 - 14, y0 + 100], 14, fill=LIME)
                    d.text(((x0 + x1) / 2, y0 + 70), "regarde ça", font=font(18), fill=INK, anchor="mm")
                    d.ellipse([(x0 + x1) / 2 - 30, y1 - 80, (x0 + x1) / 2 + 30, y1 - 20], fill=MINT)
                    d.polygon([((x0 + x1) / 2 - 12, y1 - 64), ((x0 + x1) / 2 + 16, y1 - 50), ((x0 + x1) / 2 - 12, y1 - 36)], fill=WHITE)
            E.slam_text(im, "ENVOIE ÇA", 360, 220, lt - 0.02, 72, LIME, -4); s("slam", s0)
            a = tt - T(10, "repousse")
            tag(im, "À CELUI QUI REPOUSSE", 470, 330, a, WHITE, INK, 26, 3); s("pop", T(10, "repousse"))
            a2 = tt - T(10, "projet")
            if a2 > 0:   # avion en papier qui part
                px, py = sx + 40 + 200 * ease(a2 / 0.6), sy - 120 - 300 * ease(a2 / 0.6)
                d = ImageDraw.Draw(im); d.polygon([(px - 34, py + 10), (px + 34, py - 14), (px - 10, py + 26)], fill=WHITE); s("swoosh", T(10, "projet"))
        elif name == "final":
            t_ab = T(10, "abonne")
            if tt >= t_ab: E.confetti(d, tt - t_ab, 11, 360, 120)
            karim(d, 190, FLOOR, 340, "happy", "smile", 0.5, bob=3 * abs(math.sin(tt * 6)))
            bubble(im, "ton « et si » ?", 450, 300, lt - 0.05, 36, "left"); s("plop", s0 + 0.05)
            tag(im, "DIS-LE EN COMMENTAIRE", 460, 450, tt - T(10, "commentaire"), GOLD, INK, 26, 2); s("pop", T(10, "commentaire"))
            tag(im, "ABONNE-TOI", 470, 640, tt - t_ab, CORAL, WHITE, 46, -4)
            if tt >= t_ab:
                s("pop", t_ab); s("sparkle", t_ab + 0.05)
                d = ImageDraw.Draw(im); E.hearts(d, 620, 580, tt - t_ab, 4, 2)
        else:   # boucle : on retombe sur le hook (« le plus cher… »), la vidéo se relance
            d = night(im, tt, 1, 0.35)
            desk(d, 500, FLOOR + 30); karim(d, 230, FLOOR + 30, 340, "dot", "smile", 0.6)
            E.slam_text(im, "LE PLUS CHER", 360, 200, lt - 0.02, 76, GOLD, -4); s("slam", s0)
            a = tt - T(10, "jamais", 1)
            E.slam_text(im, "JAMAIS L'ÉCHEC", 360, 330, a, 66, WHITE, -2); s("stamp", T(10, "jamais", 1)); s("cine_hit", T(10, "jamais", 1))
            s("riser", s0)
        if name in ("final", "loop"):
            d = ImageDraw.Draw(im)
            d.text((360, 1160), "Histoire inventée. Contenu éducatif, pas un conseil financier.", font=font(18, 600), fill=(220, 220, 235), anchor="mm")
            d.text((360, 1188), "Étude : Gilovich & Medvec, Psychological Review, 1995.", font=font(18, 600), fill=(220, 220, 235), anchor="mm")
    return im

V = RB.Video("audio_X11", PLAN_DEF, KEYW, scene, hold=HOLD, bpm=86)
if __name__ == "__main__":
    V.render(sys.argv[1])
