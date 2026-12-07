"""EXPLIQUÉ n° 18 au format REC : « Premier de la classe, mais toujours dans le rouge » (07/12/2026).
Script à haute rétention (D-015), public d'abord (D-018). Voix Kev (audio_X22, 11 clips, 1 579 crédits validés). Histoire inventée (Camille).
Sources : Karen Arnold, « Lives of Promise » (1995), 81 premiers de promo suivis 14 ans ; Thomas J. Stanley, « The Millionaire Mind » (2000),
733 millionnaires, moyenne universitaire 2,92 sur 4. Études américaines ; corrélation, pas causalité (légende).
Style : D-016, D-017. Aucune mention à l'image (elles vont dans la légende). Tout est dessiné par code (D-001).
Usage : python3 render_R18.py SORTIE.mp4
"""
import math, sys, random
from PIL import Image, ImageDraw, ImageFilter
from render_R14 import *          # liste, flèche, poubelle + helpers R09/R10/R11
import render_R09 as R9

R9.SUITS["camille"] = (84, 96, 120); R9.SKINS["camille"] = (222, 180, 146)
R9.SUITS["boss2"] = (60, 60, 70); R9.SKINS["boss2"] = (190, 140, 104)

KEYW = {"bonnes", "notes.", "demandait.", "pourtant,", "20", "rouge.", "hasard.", "camille.", "première", "classe,", "mention", "cdi",
        "six", "augmentation.", "personne", "arnold,", "quatre-vingt-un", "premiers", "quatorze", "réussi.", "diplômes,", "postes.",
        "trente-deux", "exceptionnels", "entrepreneurs,", "codes.", "cadres", "pourquoi", "consigne.", "note.", "vie,", "lance",
        "épargner.", "stanley,", "733", "millionnaires", "2,92", "plus.", "prof", "apporté", "rendez-vous", "salaire.", "garantie.",
        "jamais,", "non.", "ancien", "élève.", "t'autorise", "commentaire,", "abonne-toi.", "consignes.", "donne."}
HOLD = {k: 0.25 for k in range(10)}

PLAN_DEF = [(0, None, 1, "hook"), (0, "pourtant", 1, "red"), (0, "Ce", 2, "chance"),
            (1, None, 1, "camille"), (1, "Depuis", 1, "wait"),
            (2, None, 1, "arnold"),
            (3, None, 1, "most"), (3, "Mais", 1, "few"),
            (4, None, 1, "notbreakers"), (4, "Ils", 1, "inside"),
            (5, None, 1, "why"), (5, "Tu", 1, "grade"),
            (6, None, 1, "nobody"), (6, "Personne", 2, "list"),
            (7, None, 1, "stanley"), (7, "Leur", 1, "gpa"),
            (8, None, 1, "act"), (8, "Elle", 1, "note"),
            (9, None, 1, "noguarantee"), (9, "Mais", 1, "ask"),
            (10, None, 1, "share"), (10, "toi,", 1, "askyou"), (10, "Dis-le", 1, "comment"), (10, "Parce", 1, "loop")]

def camille(d, x, feet, h=400, eyes="dot", mouth="smile", look=0.0, **kw):
    return person(d, x, feet, h, "camille", eyes, mouth, look, "long", (110, 70, 44), glasses=True, **kw)

# ---------- décors ----------
def spot(im, cx, w0=70, w1=260, a=70):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); q = ImageDraw.Draw(lay)
    q.polygon([(cx - w0, 0), (cx + w0, 0), (cx + w1, FLOOR + 140), (cx - w1, FLOOR + 140)], fill=(255, 246, 220, a))
    q.ellipse([cx - w1 - 30, FLOOR + 110, cx + w1 + 30, FLOOR + 170], fill=(255, 246, 220, int(a * 1.4)))
    im.paste(Image.alpha_composite(im.convert("RGBA"), lay.filter(ImageFilter.GaussianBlur(18))).convert("RGB"))
    return ImageDraw.Draw(im)

def stage(im, tt, cx=360, dim=0.0):
    """Scène sombre avec un projecteur (études, idées)."""
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, H], fill=(18, 18, 24))
    d.line([(0, FLOOR + 140), (W, FLOOR + 140)], fill=(70, 70, 80), width=3)
    d = spot(im, cx)
    if dim: im.paste(Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), dim)); d = ImageDraw.Draw(im)
    return d

def classroom(im, tt, dim=0.0):
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, FLOOR + 40], fill=(74, 80, 76)); d.rectangle([0, FLOOR + 40, W, H], fill=(70, 58, 50))
    d.rectangle([90, 140, 630, 420], fill=(40, 70, 56), outline=(150, 120, 90), width=12)
    d.text((140, 190), "2 + 2 = 4", font=font(34), fill=(220, 226, 220), anchor="lm")
    d.line([(140, 250), (380, 250)], fill=(200, 206, 200), width=3)
    if dim: im.paste(Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), dim))
    return ImageDraw.Draw(im)

def desk(d, cx, y, w=260):
    d.rectangle([cx - w / 2, y, cx + w / 2, y + 22], fill=(150, 110, 80))
    d.rectangle([cx - w / 2 + 14, y + 22, cx - w / 2 + 30, y + 160], fill=(110, 80, 60)); d.rectangle([cx + w / 2 - 30, y + 22, cx + w / 2 - 14, y + 160], fill=(110, 80, 60))

def bulletin(d, x, y, s=1.0, n=0, title="BULLETIN"):
    """Bulletin scolaire : n notes 18/20 tamponnées."""
    w, h = 340 * s, 440 * s
    d.rounded_rectangle([x - w / 2 + 8, y - h / 2 + 10, x + w / 2 + 8, y + h / 2 + 10], int(12 * s), fill=(0, 0, 0))
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], int(12 * s), fill=PAPER)
    d.text((x, y - h / 2 + 40 * s), title, font=font(int(34 * s)), fill=INK, anchor="mm")
    for j, lab in enumerate(("MATHS", "FRANÇAIS", "HISTOIRE", "ANGLAIS", "SCIENCES")):
        yy = y - h / 2 + (100 + j * 64) * s
        d.text((x - w / 2 + 26 * s, yy), lab, font=font(int(24 * s)), fill=INK, anchor="lm")
        if j < n:
            d.rounded_rectangle([x + 30 * s, yy - 22 * s, x + w / 2 - 22 * s, yy + 22 * s], int(8 * s), outline=(176, 50, 50), width=max(2, int(4 * s)))
            d.text((x + 30 * s + (w / 2 - 52 * s) / 2, yy), "18/20", font=font(int(26 * s)), fill=(176, 50, 50), anchor="mm")

def dots_grid(d, cx, cy, n=81, cols=9, step=50, colf=None):
    x0 = cx - (cols - 1) * step / 2; rows = (n + cols - 1) // cols; y0 = cy - (rows - 1) * step / 2
    for i in range(n):
        x = x0 + (i % cols) * step; y = y0 + (i // cols) * step
        col = colf(i) if colf else (200, 200, 210)
        d.ellipse([x - 9, y - 22, x + 9, y - 4], fill=col)
        d.rounded_rectangle([x - 13, y - 4, x + 13, y + 18], 6, fill=col)

def cap(d, x, y, s=1.0, col=INK):
    d.polygon([(x - 60 * s, y), (x, y - 26 * s), (x + 60 * s, y), (x, y + 26 * s)], fill=col)
    d.rectangle([x - 32 * s, y + 6 * s, x + 32 * s, y + 34 * s], fill=col)
    d.line([(x + 40 * s, y + 2 * s), (x + 46 * s, y + 46 * s)], fill=GOLD, width=max(2, int(4 * s)))

def blank_sheet(d, x, y, s=1.0, title="CONSIGNE :", lt=0.0, ghost=()):
    w, h = 360 * s, 460 * s
    d.rounded_rectangle([x - w / 2 + 8, y - h / 2 + 10, x + w / 2 + 8, y + h / 2 + 10], int(12 * s), fill=(0, 0, 0))
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], int(12 * s), fill=PAPER)
    d.text((x - w / 2 + 28 * s, y - h / 2 + 50 * s), title, font=font(int(34 * s)), fill=INK, anchor="lm")
    for j in range(6): d.line([(x - w / 2 + 28 * s, y - h / 2 + (120 + j * 52) * s), (x + w / 2 - 28 * s, y - h / 2 + (120 + j * 52) * s)], fill=(200, 210, 226), width=2)
    if not ghost and int(lt * 2.5) % 2 == 0: d.rectangle([x - w / 2 + 28 * s, y - h / 2 + 90 * s, x - w / 2 + 32 * s, y - h / 2 + 116 * s], fill=INK)
    for j, (txt, a) in enumerate(ghost):
        if a > 0:
            c = int(200 - 60 * min(1, a / 0.4))
            d.text((x - w / 2 + 28 * s, y - h / 2 + (104 + j * 104) * s), txt, font=font(int(20 * s)), fill=(c, c, c + 8), anchor="lm")

def scene_raw(V, name, im, lt, dur, tt, s0):
    s, T = V.sfx, V.T
    d = ImageDraw.Draw(im)
    # ---------- clip 0 ----------
    if name == "hook":   # « Tu avais de bonnes notes. Tu as toujours fait ce qu'on te demandait. »
        d = classroom(im, tt, 0.3)
        n = min(5, int(max(0, lt - 0.05) / 0.3) + 1)
        bulletin(d, 360, 530, 1.15, n)
        for j in range(n): s("stamp", 0.05 + j * 0.3, key=("st", j))
        V.hook_sounds()
        a = tt - T(0, "demandait")
        if a > 0:
            for j in range(3):
                c = a - j * 0.15
                if c > 0: P.checkbox(d, 160 + j * 200, 860, 30, min(1, c / 0.25)); s("ui_tick", T(0, "demandait") + j * 0.15, key=("ck", j))
        tag(im, "TOUJOURS SÉRIEUX", 360, 190, a, WHITE, INK, 38, -3)
        im = pulse(im, 0.15 * abs(math.sin(lt * 7)), GOLD)
    elif name == "red":   # « Et pourtant, le 20 du mois, ton compte est déjà dans le rouge. »
        d = night(im, tt, 31, 0.3, "bricks")
        a = tt - T(0, "20"); b = tt - T(0, "rouge")
        if a > 0: P.calendar(d, 560, 250, 0.6, "20", "MOIS"); s("ding", T(0, "20"))
        bank_app(d, 330, 600, 0.85, "< 0 €" if b > 0 else "…", b > 0); s("whoosh", s0)
        tag(im, "ET POURTANT", 200, 190, lt - 0.05, GOLD, INK, 40, -3)
        if b > 0: s("buzzer", T(0, "rouge")); im = pulse(im, 0.35 * max(0, 1 - b / 0.5)); tag(im, "DANS LE ROUGE", 360, 900, b, RECRED, WHITE, 46, 2)
    elif name == "chance":   # « Ce n'est pas un hasard. »
        d = stage(im, tt)
        E.slam_text(im, "PAS UN HASARD", 360, 450, lt - 0.02, 66, GOLD, -3); s("slam", s0); s("heartbeat", s0 + 0.1)
    # ---------- clip 1 ----------
    elif name == "camille":   # « Voici Camille. Première de la classe, mention très bien, un CDI sérieux. »
        d = office(im, tt, False, 0.1)
        camille(d, 200, FLOOR + 140, 400, "dot", "smile", 0.4)
        tag(im, "CAMILLE", 200, 290, lt - 0.1, GOLD, INK, 40, -3); s("pop", s0 + 0.1)
        for j, (w, lab, col) in enumerate((("classe", "1RE DE LA CLASSE", GOLD), ("mention", "MENTION TRÈS BIEN", WHITE), ("CDI", "CDI", MINT))):
            c = tt - T(1, w)
            if c > 0: tag(im, lab, 500, 470 + j * 120, c, col, INK if col != MINT else WHITE, 34, (-2, 2, -2)[j]); s("stamp", T(1, w), key=("cm", j))
        if tt > T(1, "classe"): cap(d, 500, 380, 0.9)
    elif name == "wait":   # « Depuis six ans, elle attend qu'on lui propose une augmentation. Personne ne l'a fait. »
        d = office(im, tt, True, 0.2)
        camille(d, 200, FLOOR + 140, 400, "line" if tt > T(1, "Personne") else "dot", "flat", 0.4)
        yr = 1 + min(5, int(max(0, tt - T(1, "six")) / 0.35))
        P.calendar(d, 520, 330, 0.7, str(yr), "ANS"); P.clock(d, 520, 600, 70, lt * 3)
        if tt > T(1, "six") and yr < 6: s("tick", T(1, "six") + (yr - 1) * 0.35, key=("yr", yr))
        tag(im, "ELLE ATTEND UNE AUGMENTATION", 360, 190, tt - T(1, "augmentation"), WHITE, INK, 30, -2)
        b = tt - T(1, "Personne")
        if b > 0: E.slam_text(im, "PERSONNE", 360, 880, b, 70, RECRED, -3); s("buzzer", T(1, "Personne"))
    # ---------- clip 2 ----------
    elif name == "arnold":   # « Une chercheuse américaine, Karen Arnold, a suivi quatre-vingt-un premiers de promo pendant quatorze ans après le lycée. »
        d = stage(im, tt, 360, 0.1)
        a = tt - T(2, "Arnold"); b = tt - T(2, "quatre-vingt"); c = tt - T(2, "quatorze")
        if a > 0:
            k = back(a / 0.3)
            if k > 0.1 and b < 0: notice(d, 360, 500, 1.1 * min(1.05, k), "ÉTUDE", "KAREN ARNOLD", (90, 96, 130)); s("pop", T(2, "Arnold"))
        if b > 0:
            m = min(81, int(b / 0.6 * 81) + 1)
            dots_grid(d, 360, 520, m, 9, 52, lambda i: (226, 226, 232)); s("counter", T(2, "quatre-vingt"))
            tag(im, "81 PREMIERS DE PROMO", 360, 210, b, GOLD, INK, 36, -3)
        if c > 0:
            k = ease(min(1, c / 0.8)); d.line([(80, 860), (80 + 560 * k, 860)], fill=WHITE, width=6)
            tag(im, "14 ANS", min(590, 80 + 560 * k), 860, c, WHITE, INK, 32, 0); s("slide_up", T(2, "quatorze"))
    # ---------- clip 3 ----------
    elif name == "most":   # « Résultat : la plupart ont bien réussi. Bons diplômes, bons postes. »
        d = stage(im, tt, 360, 0.1)
        a = tt - T(3, "plupart")
        rnd = random.Random(5); ok = [rnd.random() < 0.85 for _ in range(81)]
        dots_grid(d, 360, 520, 81, 9, 52, lambda i: (104, 170, 152) if a > i * 0.008 and ok[i] else (190, 190, 200))
        tag(im, "RÉSULTAT", 360, 190, lt - 0.05, WHITE, INK, 40, -3); s("sting", s0)
        if a > 0: s("shimmer", T(3, "plupart"))
        for j, w in enumerate(("diplômes", "postes")):
            c = tt - T(3, w)
            if c > 0: tag(im, ("BONS DIPLÔMES", "BONS POSTES")[j], 200 + j * 320, 880, c, MINT, WHITE, 30, (-2, 2)[j]); s("pop", T(3, w), key=("bp", j))
    elif name == "few":   # « Mais à trente-deux ans, très peu étaient devenus exceptionnels dans leur domaine. »
        d = stage(im, tt, 360, 0.25)
        b = tt - T(3, "exceptionnels")
        stars = {16, 58}
        dots_grid(d, 360, 520, 81, 9, 52, lambda i: GOLD if b > 0 and i in stars else (110, 110, 120))
        tag(im, "À 32 ANS", 360, 190, tt - T(3, "trente"), WHITE, INK, 40, -3); s("pop", T(3, "trente"))
        if b > 0: tag(im, "EXCEPTIONNELS : TRÈS PEU", 360, 880, b, GOLD, INK, 32, 2); s("sparkle", T(3, "exceptionnels"))
    # ---------- clip 4 ----------
    elif name == "notbreakers":   # « Sa conclusion : ce ne sont ni des entrepreneurs, ni des gens qui cassent les codes. »
        d = stage(im, tt, 360, 0.15)
        tag(im, "SA CONCLUSION", 360, 190, lt - 0.05, WHITE, INK, 40, -3); s("pop", s0 + 0.05)
        for j, (w, lab) in enumerate((("entrepreneurs", "ENTREPRENEURS"), ("cassent", "CASSE-CODES"))):
            c = tt - T(4, w)
            if c > 0:
                y = 470 + j * 230
                tag(im, lab, 360, y, c, WHITE, INK, 44, 0); E.cross(d, 360, y, 90, (c - 0.3) / 0.25); s("scratch", T(4, w) + 0.3, key=("nb", j))
    elif name == "inside":   # « Ils réussissent dans les cadres qui existent déjà. »
        d = stage(im, tt, 360, 0.1)
        k = ease(min(1, lt / 0.5))
        d.rectangle([150, 360, 570, 800], outline=GOLD, width=int(4 + 6 * k))
        for j in range(3): R9.adult(d, 250 + j * 110, 640, 180, (100 + j * 20, 110, 130), "dot", "smile", 0)
        tag(im, "DANS LE CADRE", 360, 880, tt - T(4, "cadres"), GOLD, INK, 40, -2); s("stamp", T(4, "cadres"))
        tag(im, "ILS RÉUSSISSENT", 360, 190, lt - 0.05, MINT, WHITE, 40, -3)
    # ---------- clip 5 ----------
    elif name == "why":   # « Pourquoi ? Parce que l'école récompense surtout une chose : suivre la consigne. »
        d = classroom(im, tt, 0.25)
        E.slam_text(im, "POURQUOI ?", 360, 220, lt - 0.02, 80, GOLD, -3); s("scratch", s0); s("slam", s0 + 0.05)
        c = tt - T(5, "consigne")
        if c > 0:
            k = min(1.05, back(c / 0.3))
            if k > 0.1: blank_sheet(d, 360, 620, 0.9 * k, "CONSIGNE :", lt, (("FAIS L'EXERCICE 3", 1),)); s("swoosh", T(5, "consigne"))
            tag(im, "SUIVRE LA CONSIGNE", 360, 900, c, WHITE, INK, 38, 2)
    elif name == "grade":   # « Tu fais ce qu'on te demande, tu as la bonne note. »
        d = classroom(im, tt, 0.2)
        desk(d, 360, 700, 300)
        camille(d, 360, FLOOR + 140, 300, "dot", "smile", 0)
        b = tt - T(5, "note")
        bulletin(d, 560, 500, 0.6, 5 if b > 0 else 0, "COPIE")
        if b > 0: E.slam_text(im, "18/20", 560, 300, b, 64, RECRED, -6); s("stamp", T(5, "note")); s("ding", T(5, "note") + 0.1)
        tag(im, "TU FAIS CE QU'ON TE DEMANDE", 360, 190, lt - 0.05, WHITE, INK, 30, -2)
    # ---------- clip 6 ----------
    elif name == "nobody":   # « Mais dans la vie, personne ne te donne la consigne. »
        d = stage(im, tt, 360, 0.15)
        tag(im, "DANS LA VIE", 360, 190, tt - T(6, "vie"), WHITE, INK, 40, -3); s("whoosh", T(6, "vie"))
        blank_sheet(d, 360, 560, 1.0, "CONSIGNE :", lt)
        c = tt - T(6, "consigne")
        if c > 0: E.slam_text(im, "PERSONNE NE TE LA DONNE", 360, 900, c, 36, CORAL, -2); s("buzzer", T(6, "consigne"))
    elif name == "list":   # « Personne ne t'écrit : demande une augmentation, lance ton projet, commence à épargner. »
        d = stage(im, tt, 360, 0.15)
        g = [("DEMANDE UNE AUGMENTATION", tt - T(6, "augmentation")), ("LANCE TON PROJET", tt - T(6, "lance")), ("COMMENCE À ÉPARGNER", tt - T(6, "épargner"))]
        blank_sheet(d, 360, 560, 1.0, "CONSIGNE :", lt, g)
        for j, (_, a) in enumerate(g):
            if a > 0: s("type", tt - a, key=("ls", j))
        tag(im, "PERSONNE NE T'ÉCRIT", 360, 190, lt - 0.05, WHITE, INK, 38, -3)
    # ---------- clip 7 ----------
    elif name == "stanley":   # « Un autre chercheur, Thomas Stanley, a interrogé 733 millionnaires américains. »
        d = stage(im, tt, 360, 0.1)
        a = tt - T(7, "Stanley"); b = tt - T(7, "733")
        if a > 0:
            k = back(a / 0.3)
            if k > 0.1: notice(d, 360, 480, 1.0 * min(1.05, k), "ENQUÊTE", "THOMAS STANLEY", (120, 100, 70)); s("pop", T(7, "Stanley"))
        tag(im, "UN AUTRE CHERCHEUR", 360, 190, lt - 0.05, WHITE, INK, 38, -3)
        if b > 0: E.slam_text(im, "733 MILLIONNAIRES", 360, 860, b, 50, GOLD, -2); s("cash", T(7, "733"))
    elif name == "gpa":   # « Leur moyenne à l'université : 2,92 sur 4. Bien, sans plus. »
        d = stage(im, tt, 360, 0.15)
        tag(im, "LEUR MOYENNE À L'UNIVERSITÉ", 360, 190, lt - 0.05, WHITE, INK, 32, -3); s("pop", s0 + 0.05)
        a = tt - T(7, "2,92"); b = tt - T(7, "Bien")
        d.rounded_rectangle([110, 520, 610, 580], 26, fill=(60, 60, 72))
        if a > 0:
            k = ease(min(1, a / 0.8)); d.rounded_rectangle([110, 520, 110 + 500 * 0.73 * k, 580], 26, fill=GOLD); s("slide_up", T(7, "2,92"))
            E.slam_text(im, "2,92 / 4", 360, 420, a, 80, WHITE, -2)
        d.text((610, 610), "4", font=font(30), fill=WHITE, anchor="mm"); d.text((110, 610), "0", font=font(30), fill=WHITE, anchor="mm")
        if b > 0: tag(im, "BIEN, SANS PLUS", 360, 760, b, WHITE, INK, 42, 2); s("ding", T(7, "Bien"))
    # ---------- clip 8 ----------
    elif name == "act":   # « Alors Camille fait une chose qu'aucun prof ne lui a demandée. »
        d = office(im, tt, True, 0.15)
        camille(d, 190, FLOOR + 140, 400, "dot", "smile", 0.5)
        tag(im, "ALORS CAMILLE…", 360, 190, lt - 0.05, GOLD, INK, 40, -3); s("whoosh", s0)
        a = tt - T(8, "prof")
        if a > 0: tag(im, "SANS QU'ON LE LUI DEMANDE", 450, 880, a, WHITE, INK, 30, 2); s("pop", T(8, "prof"))
    elif name == "note":   # « Elle note tout ce qu'elle a apporté cette année, et elle demande un rendez-vous pour son salaire. »
        d = office(im, tt, True, 0.15)
        camille(d, 160, FLOOR + 140, 400, "dot", "smile", 0.6)
        a = tt - T(8, "apporté"); b = tt - T(8, "rendez")
        x0, y0, x1, y1 = list_paper(d, 470, 540, 1.1)
        d.rectangle([x0 + 2, y0 + 2, x1 - 2, y0 + 62], fill=PAPER); d.text(((x0 + x1) / 2, y0 + 36), "CETTE ANNÉE", font=font(30), fill=INK, anchor="mm")
        for j in range(4):
            c = tt - T(8, "note") - j * 0.35
            if c > 0:
                yy = y0 + 120 + j * 70
                P.checkbox(d, x0 + 40, yy, 20, min(1, c / 0.25)); d.line([(x0 + 75, yy), (x0 + 75 + (x1 - x0 - 110) * min(1, c / 0.4), yy)], fill=INK, width=5)
                s("type", T(8, "note") + j * 0.35, key=("nt", j))
        if b > 0:
            k = min(1.05, back(b / 0.3))
            if k > 0.1: P.calendar(d, 580, 200, 0.5 * k, "RDV", "SALAIRE"); s("ding", T(8, "rendez"))
            tag(im, "RENDEZ-VOUS SALAIRE", 400, 880, b, GOLD, INK, 34, -2)
    # ---------- clip 9 ----------
    elif name == "noguarantee":   # « Ce n'est pas une garantie. »
        d = office(im, tt, False, 0.25)
        camille(d, 200, FLOOR + 140, 400, "dot", "flat", 0.4)
        tag(im, "PAS UNE GARANTIE", 470, 450, tt - T(9, "garantie"), WHITE, INK, 38, -2); s("pop", T(9, "garantie"))
    elif name == "ask":   # « Mais si tu ne demandes jamais, la réponse est toujours non. »
        d = stage(im, tt, 360, 0.2)
        a = tt - T(9, "jamais"); b = tt - T(9, "non")
        tag(im, "SI TU NE DEMANDES JAMAIS", 360, 220, a, WHITE, INK, 36, -3); s("whoosh", T(9, "jamais"))
        if b > 0:
            k = back(b / 0.3)
            if k > 0.1: d.regular_polygon((360, 560, 170 * min(1.05, k)), 8, rotation=22.5, fill=RECRED); d.text((360, 560), "NON", font=font(int(90 * min(1, k))), fill=WHITE, anchor="mm")
            s("slam", T(9, "non")); s("buzzer", T(9, "non") + 0.05)
            tag(im, "TOUJOURS", 360, 820, b - 0.2, CORAL, WHITE, 40, 2)
    # ---------- clip 10 ----------
    elif name == "share":   # « Envoie ça à un ancien bon élève. »
        d = night(im, tt, 12, 0, "bricks")
        x0, y0, x1, y1 = P.phone(d, 200, 600, 0.7, (40, 60, 90))
        d.rounded_rectangle([x0 + 14, y0 + 40, x1 - 14, y0 + 110], 16, fill=GOLD); d.text(((x0 + x1) / 2, y0 + 75), "pour toi", font=font(26), fill=INK, anchor="mm")
        pressed = lt > 0.35
        d.rounded_rectangle([x0 + 30, y1 - 110, x1 - 30, y1 - 40], 30, fill=(120, 120, 130) if pressed else CAFB)
        d.text(((x0 + x1) / 2, y1 - 75), "ENVOYÉ" if pressed else "ENVOYER", font=font(26), fill=WHITE, anchor="mm")
        if pressed: s("click", s0 + 0.35)
        a = tt - T(10, "ancien")
        if a > 0:
            camille(d, 560, FLOOR + 40, 400, "dot", "smile", -0.5); cap(d, 560, 330, 0.6)
            if a < 0.6:
                px = 300 + 200 * ease(a / 0.6); py = 450 - 120 * math.sin(min(1, a / 0.6) * math.pi)
                d.polygon([(px - 30, py + 10), (px + 30, py - 14), (px - 8, py + 24)], fill=WHITE); s("swoosh", T(10, "ancien"))
            else: s("ding", T(10, "ancien") + 0.6)
        E.slam_text(im, "ENVOIE ÇA", 360, 170, lt - 0.02, 72, GOLD, -4); s("slam", s0)
        tag(im, "À UN ANCIEN BON ÉLÈVE", 360, 880, tt - T(10, "élève"), WHITE, INK, 30, 2)
    elif name == "askyou":   # « Et toi, qu'est-ce que tu attends qu'on t'autorise à faire ? »
        d = stage(im, tt, 360, 0.1)
        R9.adult(d, 360, FLOOR + 40, 420, (90, 96, 110), "dot", "smile", 0, "short", (40, 30, 26))
        E.slam_text(im, "ET TOI ?", 360, 170, lt - 0.02, 84, GOLD, -3); s("slam", s0)
        tag(im, "TU ATTENDS QU'ON T'AUTORISE ?", 360, 290, tt - T(10, "t'autorise"), WHITE, INK, 30, 3); s("pop", T(10, "t'autorise"))
    elif name == "comment":   # « Dis-le en commentaire, et abonne-toi. »
        d = night(im, tt, 12, 0, "bricks")
        camille(d, 160, FLOOR + 40, 380, "happy", "smile", 0.6)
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
    else:   # loop : « Parce qu'à l'école, on te note sur les consignes. Dans la vie, personne ne t'en donne. » → bulletin, puis feuille CONSIGNE vide (renvoie au hook)
        b = tt - T(10, "Dans")
        if b < 0:
            d = classroom(im, tt, 0.3)
            bulletin(d, 360, 600, 1.1, 5); s("stamp", T(10, "note"))
            tag(im, "À L'ÉCOLE : DES CONSIGNES", 360, 190, lt - 0.05, WHITE, INK, 34, -3); s("riser", s0)
        else:
            d = stage(im, tt, 360, 0.1)
            blank_sheet(d, 360, 560, 1.1, "CONSIGNE :", lt); s("whoosh", T(10, "Dans")); s("cine_hit", T(10, "personne"))
            tag(im, "DANS LA VIE : AUCUNE", 360, 190, b, GOLD, INK, 38, -3)
    return im

def scene(V, name, im, lt, dur, tt, s0):
    return grade(scene_raw(V, name, im, lt, dur, tt, s0))

V = RB.Video("audio_X22", PLAN_DEF, KEYW, scene, hold=HOLD, bpm=88)
V.recut = False
if __name__ == "__main__":
    V.render(sys.argv[1])
