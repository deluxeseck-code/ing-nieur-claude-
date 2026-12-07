"""EXPLIQUÉ n° 16 au format REC : « Ton budget a raté ? Ceux qui réussissent ratent aussi » (07/12/2026).
Script à haute rétention (D-015), public d'abord (D-018). Voix Kev (audio_X20, 11 clips, 1 657 crédits validés). Histoire inventée (Yasmine).
Sources : Yin, Wang, Evans & Wang, Nature 575 (2019) « Quantifying the dynamics of failure across science, startups and security » ;
Wang, Jones & Wang, Nature Communications 10 (2019) « Early-career setback and future career impact ». L'application au budget est la
méthode de Yasmine, pas un résultat d'étude.
Style : D-016, D-017. Aucune mention à l'image (elles vont dans la légende). Tout est dessiné par code (D-001).
Usage : python3 render_R16.py SORTIE.mp4
"""
import math, sys, random
from PIL import Image, ImageDraw
from render_R14 import *          # cuisine, poubelle, produits, liste, flèche + helpers R09/R10/R11
import render_R09 as R9

R9.SUITS["yasmine"] = (92, 84, 120); R9.SKINS["yasmine"] = (196, 140, 104)

KEYW = {"budget,", "deux", "semaines,", "lâché", "l'argent,", "moi.", "attends.", "réussissent", "ratent", "aussi.", "yasmine.", "janvier,",
        "quinze,", "resto,", "baskets.", "explosé.", "abandonne.", "mars,", "retente.", "même", "résultat.", "nulle", "nature", "2019",
        "échecs", "chercheurs", "créateurs", "départ,", "ressemblent.", "différence", "ensuite.", "leçon", "meilleur", "précédent.",
        "refont", "lâcher.", "justesse", "continué", "souvent", "marquants", "attention", "d'abandonner", "augmente", "danger,",
        "d'arrêter.", "méthode.", "cause", "restos.", "règle", "enveloppe", "sorties,", "troisième", "mois.", "quatrième,", "l'année.",
        "facile.", "essai.", "nul", "d'essais", "commentaire,", "abonne-toi.", "raté,", "échec.", "brouillon."}
HOLD = {k: 0.25 for k in range(10)}

PLAN_DEF = [(0, None, 1, "hook"), (0, "Et", 2, "notforme"), (0, "Attends", 1, "twist"),
            (1, None, 1, "jan"), (1, "Budget", 2, "explode"),
            (2, None, 1, "march"),
            (3, None, 1, "study"),
            (4, None, 1, "same"),
            (5, None, 1, "learn"), (5, "Les", 1, "repeat"),
            (6, None, 1, "nearmiss"),
            (7, None, 1, "risk"), (7, "vrai", 1, "stop"),
            (8, None, 1, "cause"), (8, "Et", 1, "envelope"),
            (9, None, 1, "progress"), (9, "Ce", 1, "draft"),
            (10, None, 1, "share"), (10, "toi,", 1, "ask"), (10, "Dis-le", 1, "comment"), (10, "Parce", 1, "loop")]

def yasmine(d, x, feet, h=400, eyes="dot", mouth="smile", look=0.0, **kw):
    return person(d, x, feet, h, "yasmine", eyes, mouth, look, "long", (30, 22, 20), **kw)

# ---------- objets ----------
def sheet(d, x, y, s=1.0, title="BUDGET", essai=None, spent=0.0, crumple=0.0):
    """Feuille de budget : lignes + jauge des dépenses ; crumple 0 → 1 la froisse en boule."""
    if crumple > 0.02:
        r = (150 - 100 * min(1, crumple)) * s; rnd = random.Random(int(x))
        pts = [(x + r * (0.75 + 0.3 * rnd.random()) * math.cos(a), y + r * (0.75 + 0.3 * rnd.random()) * math.sin(a)) for a in [i * math.pi / 7 for i in range(14)]]
        d.polygon(pts, fill=PAPER)
        for j in range(5): d.line([pts[j * 2], pts[(j * 2 + 5) % 14]], fill=(200, 200, 206), width=max(2, int(3 * s)))
        return
    w, h = 300 * s, 380 * s
    d.rounded_rectangle([x - w / 2 + 8, y - h / 2 + 10, x + w / 2 + 8, y + h / 2 + 10], int(12 * s), fill=(0, 0, 0))
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], int(12 * s), fill=PAPER)
    d.text((x, y - h / 2 + 40 * s), title, font=font(int(36 * s)), fill=INK, anchor="mm")
    if essai: d.text((x, y - h / 2 + 80 * s), essai, font=font(int(22 * s)), fill=(120, 120, 130), anchor="mm")
    for j, lab in enumerate(("LOYER", "COURSES", "SORTIES", "ÉPARGNE")):
        yy = y - h / 2 + (130 + j * 46) * s
        d.text((x - w / 2 + 24 * s, yy), lab, font=font(int(22 * s)), fill=INK, anchor="lm"); d.line([(x, yy + 10 * s), (x + w / 2 - 24 * s, yy + 10 * s)], fill=(200, 210, 226), width=2)
    bx0, by, bx1 = x - w / 2 + 24 * s, y + h / 2 - 50 * s, x + w / 2 - 24 * s
    d.rounded_rectangle([bx0, by, bx1, by + 26 * s], int(10 * s), fill=(220, 220, 226))
    f = min(1.3, spent); col = MINT if f < 0.8 else (GOLD if f <= 1.0 else RECRED)
    if f > 0: d.rounded_rectangle([bx0, by, bx0 + (bx1 - bx0) * min(1, f), by + 26 * s], int(10 * s), fill=col)
    if f > 1: d.rounded_rectangle([bx1 - 4, by - 8 * s, bx1 + (f - 1) * 200 * s, by + 34 * s], int(10 * s), fill=RECRED)

def sneaker(d, x, y, s=1.0):
    d.polygon([(x - 60 * s, y + 20 * s), (x - 50 * s, y - 20 * s), (x - 5 * s, y - 25 * s), (x + 20 * s, y - 5 * s), (x + 60 * s, y + 2 * s), (x + 62 * s, y + 20 * s)], fill=(236, 236, 240))
    d.rectangle([x - 62 * s, y + 20 * s, x + 64 * s, y + 30 * s], fill=(176, 70, 66))

def flask(d, x, y, s=1.0):
    d.rectangle([x - 14 * s, y - 60 * s, x + 14 * s, y - 20 * s], fill=(200, 210, 220))
    d.polygon([(x - 14 * s, y - 20 * s), (x + 14 * s, y - 20 * s), (x + 50 * s, y + 50 * s), (x - 50 * s, y + 50 * s)], fill=(200, 210, 220))
    d.polygon([(x - 30 * s, y + 12 * s), (x + 30 * s, y + 12 * s), (x + 50 * s, y + 50 * s), (x - 50 * s, y + 50 * s)], fill=(104, 170, 152))

def briefcase(d, x, y, s=1.0):
    d.rounded_rectangle([x - 26 * s, y - 56 * s, x + 26 * s, y - 30 * s], int(8 * s), outline=(150, 110, 80), width=max(3, int(6 * s)))
    d.rounded_rectangle([x - 60 * s, y - 34 * s, x + 60 * s, y + 46 * s], int(10 * s), fill=(150, 110, 80))
    d.rectangle([x - 60 * s, y - 2 * s, x + 60 * s, y + 4 * s], fill=(110, 80, 60))

def silhouette(d, x, base, h=200, col=(220, 220, 230), glow=0.0):
    r = h * 0.14
    if glow > 0: d.ellipse([x - h * 0.6, base - h * 1.2, x + h * 0.6, base + h * 0.1], fill=tuple(int(40 + 40 * glow) for _ in range(3)))
    d.ellipse([x - r, base - h, x + r, base - h + 2 * r], fill=col)
    d.rounded_rectangle([x - h * 0.22, base - h + 2.2 * r, x + h * 0.22, base], int(h * 0.1), fill=col)

def flat_bg(im, tt, dim=0.0):
    """Séjour de Yasmine : mur, fenêtre, table."""
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, FLOOR + 40], fill=(86, 84, 96)); d.rectangle([0, FLOOR + 40, W, H], fill=(64, 56, 54))
    for j in range(0, W, 70): d.line([(j, FLOOR + 40), (j - 50, H)], fill=(56, 48, 46), width=3)
    d.rectangle([460, 150, 670, 360], fill=(34, 40, 64), outline=(160, 150, 140), width=10); d.line([(565, 150), (565, 360)], fill=(160, 150, 140), width=6)
    if dim: im.paste(Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), dim))
    return ImageDraw.Draw(im)

def counter(im, n, x=600, y=190, a=1.0, col=WHITE):
    tag(im, "ESSAI %d" % n, x, y, a, col, INK if col != RECRED else WHITE, 34, 3)

def scene_raw(V, name, im, lt, dur, tt, s0):
    s, T = V.sfx, V.T
    d = ImageDraw.Draw(im)
    # ---------- clip 0 ----------
    if name == "hook":   # « Tu as déjà commencé un budget, tenu deux semaines, puis tout lâché ? »
        d = flat_bg(im, tt, 0.25)
        a = tt - T(0, "semaines"); b = tt - T(0, "lâché")
        cr = ease(min(1, b / 0.35)) if b > 0 else 0
        fall = ease(min(1, (b - 0.35) / 0.4)) if b > 0.35 else 0
        y = 520 + 330 * fall; x = 360 + 160 * fall
        bin_(d, 540, FLOOR + 140, 1.3, 0.0)
        sheet(d, x, y, 1.3, "BUDGET", None, 0.25 + (0.7 * ease(min(1, a / 0.8)) if a > 0 else 0), cr)
        counter(im, 1, 200, 190, lt - 0.02, RECRED); s("recbeep", 0.05); s("tick", 0.3)
        if a > 0: tag(im, "2 SEMAINES", 300, 850, a, WHITE, INK, 38, -3); s("tictac", T(0, "semaines"))
        if b > 0: s("scratch", T(0, "lâché")); s("fall", T(0, "lâché") + 0.4); s("buzzer", T(0, "lâché") + 0.75)
        V.hook_sounds()
        im = pulse(im, 0.25 * abs(math.sin(lt * 6)))
    elif name == "notforme":   # « Et tu t'es dit : l'argent, ce n'est pas pour moi. »
        d = flat_bg(im, tt, 0.35)
        yasmine(d, 220, FLOOR + 140, 400, "line", "flat", 0.4)
        bubble(im, "l'argent, ce n'est pas pour moi", 420, 360, tt - T(0, "l'argent"), 25, "left"); s("plop", T(0, "l'argent"))
        bin_(d, 580, FLOOR + 140, 1.0, 0.0, open_=False)
    elif name == "twist":   # « Attends. Ceux qui réussissent ratent aussi. »
        d = night(im, tt, 3, 0.2)
        E.slam_text(im, "ATTENDS", 360, 220, lt - 0.02, 84, GOLD, -3); s("scratch", s0); s("slam", s0 + 0.05)
        a = tt - T(0, "réussissent"); b = tt - T(0, "ratent")
        if a > 0:
            silhouette(d, 360, 760, 260, (236, 236, 240), 1.0); s("shimmer", T(0, "réussissent"))
            tag(im, "CEUX QUI RÉUSSISSENT", 360, 400, a, WHITE, INK, 34, -2)
        if b > 0:
            for j in range(3):
                c = b - j * 0.12
                if c > 0: E.cross(d, (130, 590, 360)[j], (650, 650, 520)[j], 60, c / 0.2); s("buzzer", T(0, "ratent") + j * 0.12, key=("rt", j))
            tag(im, "RATENT AUSSI", 360, 880, b, CORAL, WHITE, 40, 2)
    # ---------- clip 1 ----------
    elif name == "jan":   # « Voici Yasmine. En janvier, elle fait un budget. Le quinze, un resto, une paire de baskets. »
        d = flat_bg(im, tt)
        yasmine(d, 180, FLOOR + 140, 400, "dot", "smile", 0.4)
        tag(im, "YASMINE", 180, 300, lt - 0.1, GOLD, INK, 40, -3); s("pop", s0 + 0.1)
        a = tt - T(1, "janvier"); b = tt - T(1, "quinze"); c = tt - T(1, "resto"); e = tt - T(1, "baskets")
        if a > 0:
            P.calendar(d, 560, 300, 0.6, "15" if b > 0 else "1", "JANV"); s("ding", T(1, "janvier"))
            sp = 0.3 + (0.35 if c > 0 else 0) + (0.3 if e > 0 else 0)
            sheet(d, 470, 620, 0.9, "BUDGET", "ESSAI 1", sp)
        if c > 0: d.ellipse([310, 836, 450, 884], fill=(236, 236, 236)); d.ellipse([340, 846, 420, 872], fill=(196, 120, 80)); s("plop", T(1, "resto"))
        if e > 0: sneaker(d, 560, 860, 1.2); s("plop", T(1, "baskets"))
    elif name == "explode":   # « Budget explosé. Elle abandonne. »
        d = flat_bg(im, tt, 0.2)
        b = tt - T(1, "abandonne")
        yasmine(d, 180, FLOOR + 140, 400, "wide" if b < 0 else "line", "o" if b < 0 else "flat", 0.4)
        cr = ease(min(1, b / 0.3)) if b > 0 else 0; fall = ease(min(1, (b - 0.3) / 0.4)) if b > 0.3 else 0
        bin_(d, 580, FLOOR + 140, 1.0, 0.2)
        sheet(d, 470 + 110 * fall, 600 + 250 * fall, 0.9, "BUDGET", "ESSAI 1", 1.3, cr)
        E.slam_text(im, "BUDGET EXPLOSÉ", 400, 260, lt - 0.02, 50, RECRED, -3); s("boom", s0); s("glitch", s0 + 0.05)
        if b > 0: tag(im, "ELLE ABANDONNE", 400, 360, b, WHITE, INK, 34, 2); s("fall", T(1, "abandonne") + 0.4)
    # ---------- clip 2 ----------
    elif name == "march":   # « En mars, elle retente. Même tableau, mêmes règles. Même résultat. Elle se dit qu'elle est nulle avec l'argent. »
        d = flat_bg(im, tt, 0.25)
        a = tt - T(2, "résultat"); b = tt - T(2, "nulle")
        P.calendar(d, 560, 300, 0.6, "1", "MARS"); s("ding", s0 + 0.2)
        cr = ease(min(1, a / 0.3)) if a > 0 else 0; fall = ease(min(1, (a - 0.3) / 0.4)) if a > 0.3 else 0
        bin_(d, 580, FLOOR + 140, 1.0, 0.4)
        sheet(d, 470 + 110 * fall, 600 + 250 * fall, 0.9, "BUDGET", "ESSAI 2", 0.3 + 1.0 * ease(min(1, max(0, tt - T(2, "Même")) / 2.0)), cr)
        yasmine(d, 180, FLOOR + 140, 400, "line" if b > 0 else "dot", "flat", 0.4)
        counter(im, 2, 180, 190, lt - 0.05)
        tag(im, "MÊME TABLEAU, MÊMES RÈGLES", 400, 410, tt - T(2, "Même"), WHITE, INK, 28, -2)
        if a > 0: s("scratch", T(2, "résultat")); s("fall", T(2, "résultat") + 0.4)
        if b > 0: tag(im, "NULLE AVEC L'ARGENT ?", 360, 870, b, CORAL, WHITE, 36, 2); s("buzzer", T(2, "nulle"))
    # ---------- clip 3 ----------
    elif name == "study":   # « Pourtant, une étude publiée dans Nature en 2019 a analysé des échecs en série, chez des chercheurs et chez des créateurs d'entreprise. »
        d = night(im, tt, 4, 0.2)
        a = tt - T(3, "Nature"); b = tt - T(3, "échecs"); c = tt - T(3, "chercheurs"); e = tt - T(3, "créateurs")
        tag(im, "POURTANT", 360, 170, lt - 0.05, GOLD, INK, 44, -3); s("sting", s0)
        if a > 0:
            k = back(a / 0.3)
            if k > 0.1: notice(d, 360, 450, 0.85 * min(1.05, k), "ÉTUDE", "NATURE · 2019", (90, 96, 130)); s("pop", T(3, "Nature"))
        if b > 0:
            for j in range(5):
                if b > j * 0.1: E.cross(d, 120 + j * 120, 680, 60, (b - j * 0.1) / 0.2); s("tick", T(3, "échecs") + j * 0.1, key=("ec", j))
        if c > 0: flask(d, 200, 780, 1.2); tag(im, "CHERCHEURS", 200, 885, c, WHITE, INK, 28, -2); s("pop", T(3, "chercheurs"))
        if e > 0: briefcase(d, 520, 780, 1.2); tag(im, "ENTREPRENEURS", 520, 885, e, WHITE, INK, 28, 2); s("pop", T(3, "créateurs"))
    # ---------- clip 4 ----------
    elif name == "same":   # « Au départ, ceux qui finiront par réussir et ceux qui échoueront se ressemblent. La différence apparaît ensuite. »
        d = night(im, tt, 5, 0.25)
        b = tt - T(4, "différence")
        split = ease(min(1, b / 1.0)) if b > 0 else 0
        d.line([(60, 760), (660, 760)], fill=(120, 124, 140), width=4)
        silhouette(d, 300 - 120 * split, 760 - 220 * split, 180, (236, 236, 240), split)
        silhouette(d, 420 + 120 * split, 760, 180, (150, 150, 160) if split > 0.3 else (236, 236, 240))
        tag(im, "AU DÉPART", 360, 180, lt - 0.05, WHITE, INK, 40, -3); s("pop", s0 + 0.05)
        tag(im, "ILS SE RESSEMBLENT", 360, 290, tt - T(4, "ressemblent"), WHITE, INK, 34, 2); s("ding", T(4, "ressemblent"))
        if b > 0: E.slam_text(im, "LA DIFFÉRENCE : ENSUITE", 360, 880, b, 42, GOLD, -3); s("whoosh", T(4, "différence"))
    # ---------- clip 5 ----------
    elif name == "learn":   # « Ceux qui réussissent tirent une leçon de chaque échec, et chaque essai est meilleur que le précédent. »
        d = night(im, tt, 6, 0.2)
        a = tt - T(5, "leçon"); b = tt - T(5, "essai")
        n = 1 + (int(min(4, max(0, b) / 0.35)) if b > 0 else 0)
        for j in range(5):
            x0 = 80 + j * 120; y0 = 860 - j * 110
            d.rectangle([x0, y0, x0 + 120, 900], fill=(70, 74, 92) if j >= n else (104, 170, 152))
            if j < n and j > 0: s("slide_up", T(5, "essai") + (j - 1) * 0.35, key=("st", j))
        silhouette(d, 140 + (n - 1) * 120, 860 - (n - 1) * 110, 160, (236, 236, 240), 0.6)
        tag(im, "UNE LEÇON PAR ÉCHEC", 360, 180, a, GOLD, INK, 38, -3); s("ding", T(5, "leçon"))
        if b > 0: tag(im, "CHAQUE ESSAI MEILLEUR", 360, 290, b, MINT, WHITE, 34, 2)
    elif name == "repeat":   # « Les autres refont la même chose, et finissent par lâcher. »
        d = night(im, tt, 7, 0.3)
        b = tt - T(5, "lâcher")
        ang = lt * 3.0
        d.ellipse([200, 380, 520, 700], outline=(120, 124, 140), width=6)
        if b < 0: silhouette(d, 360 + 160 * math.cos(ang), 540 + 160 * math.sin(ang) + 60, 120, (170, 170, 180)); s("swoosh", s0 + 0.1)
        else: silhouette(d, 360 + 260 * ease(min(1, b / 0.8)), 830, 120, (110, 110, 120)); s("slide_down", T(5, "lâcher"))
        tag(im, "LA MÊME CHOSE", 360, 180, lt - 0.05, WHITE, INK, 40, -3)
        if b > 0: tag(im, "ILS LÂCHENT", 360, 880, b, CORAL, WHITE, 40, 2)
    # ---------- clip 6 ----------
    elif name == "nearmiss":   # « Une autre étude, sur des chercheurs : ceux qui avaient raté un financement de justesse et ont continué ont ensuite publié plus souvent des travaux marquants que ceux qui l'avaient obtenu de justesse. »
        d = night(im, tt, 8, 0.2)
        a = tt - T(6, "raté"); b = tt - T(6, "continué"); c = tt - T(6, "souvent")
        tag(im, "UNE AUTRE ÉTUDE", 360, 170, lt - 0.05, WHITE, INK, 40, -3); s("pop", s0 + 0.05)
        d.line([(80, 420), (640, 420)], fill=GOLD, width=5); d.text((640, 400), "SEUIL", font=font(22), fill=GOLD, anchor="rb")
        hw, hm = 290, 240   # barres des deux chercheurs : juste au-dessus / juste en dessous du seuil
        d.rounded_rectangle([140, 680 - hw, 260, 680], 12, fill=(150, 150, 170)); d.rounded_rectangle([460, 680 - hm, 580, 680], 12, fill=CORAL if a > 0 else (150, 150, 170))
        d.text((200, 715), "OBTENU", font=font(22), fill=WHITE, anchor="mm"); d.text((520, 715), "RATÉ DE PEU", font=font(22), fill=WHITE, anchor="mm")
        if a > 0: s("buzzer", T(6, "raté"))
        if b > 0: tag(im, "ET A CONTINUÉ", 520, 790, b, MINT, WHITE, 28, 2); s("step", T(6, "continué"))
        if c > 0:
            for j in range(4):   # travaux marquants : étoiles, plus nombreuses côté « raté de peu »
                if c > j * 0.15: d.regular_polygon((520 + (j % 2) * 50 - 25, 360 - j * 50, 22), 5, fill=GOLD); s("sparkle", T(6, "souvent") + j * 0.15, key=("sx", j))
            for j in range(2):
                if c > 0.3 + j * 0.2: d.regular_polygon((200 + (j % 2) * 50 - 25, 360 - j * 50, 22), 5, fill=(200, 190, 140))
            tag(im, "PLUS DE TRAVAUX MARQUANTS", 360, 880, c, GOLD, INK, 30, -2)
    # ---------- clip 7 ----------
    elif name == "risk":   # « Mais attention : après un échec, le risque d'abandonner pour de bon augmente aussi. »
        d = night(im, tt, 9, 0.25)
        a = tt - T(7, "d'abandonner"); b = tt - T(7, "augmente")
        tag(im, "MAIS ATTENTION", 360, 170, lt - 0.05, CORAL, WHITE, 42, -3); s("sting", s0)
        d.rounded_rectangle([480, 380, 640, 760], 10, fill=(40, 120, 90)); d.text((560, 420), "SORTIE", font=font(26), fill=WHITE, anchor="mm")
        x = 200 + (260 * ease(min(1, a / 1.2)) if a > 0 else 0)
        silhouette(d, x, 760, 200, (200, 200, 210))
        if a > 0: s("step", T(7, "d'abandonner")); s("step", T(7, "d'abandonner") + 0.4, key="st2")
        if b > 0: arrow(d, 140, 640, 140, 440, CORAL, 14); tag(im, "LE RISQUE D'ARRÊTER AUGMENTE", 360, 880, b, CORAL, WHITE, 28, 2); s("slide_up", T(7, "augmente"))
    elif name == "stop":   # « Le vrai danger, ce n'est pas l'échec. C'est d'arrêter. »
        d = night(im, tt, 9, 0.3)
        a = tt - T(7, "l'échec"); b = tt - T(7, "d'arrêter")
        tag(im, "LE VRAI DANGER", 360, 190, lt - 0.05, WHITE, INK, 44, -3); s("heartbeat", s0)
        if a > 0: tag(im, "L'ÉCHEC", 360, 420, a, WHITE, INK, 50, -2); E.cross(d, 360, 420, 110, (a - 0.3) / 0.3); s("scratch", T(7, "l'échec") + 0.3)
        if b > 0:
            k = back(b / 0.3)
            if k > 0.1: d.regular_polygon((360, 660, 130 * min(1.05, k)), 8, rotation=22.5, fill=RECRED); d.text((360, 660), "ARRÊTER", font=font(int(40 * min(1, k))), fill=WHITE, anchor="mm")
            s("slam", T(7, "d'arrêter"))
    # ---------- clip 8 ----------
    elif name == "cause":   # « Alors Yasmine change de méthode. Après chaque mois raté, elle note une seule cause : les restos. »
        d = flat_bg(im, tt, 0.2)
        yasmine(d, 170, FLOOR + 140, 400, "dot", "smile", 0.5)
        tag(im, "NOUVELLE MÉTHODE", 400, 180, lt - 0.05, GOLD, INK, 38, -3); s("pop", s0 + 0.05)
        a = tt - T(8, "note"); b = tt - T(8, "restos")
        x0, y0, x1, y1 = list_paper(d, 470, 560, 1.2)
        d.rectangle([x0 + 2, y0 + 2, x1 - 2, y0 + 62], fill=PAPER); d.text(((x0 + x1) / 2, y0 + 36), "MOIS RATÉ", font=font(32), fill=INK, anchor="mm")
        if a > 0: d.text((x0 + 30, y0 + 120), "UNE SEULE CAUSE :", font=font(24), fill=INK, anchor="lm"); s("type", T(8, "note"))
        if b > 0:
            txt = "LES RESTOS"; d.text((x0 + 30, y0 + 190), txt[:int(len(txt) * min(1, b / 0.4))], font=font(34), fill=RECRED, anchor="lm"); s("type", T(8, "restos"), key="rs")
    elif name == "envelope":   # « Et elle change une seule règle : une enveloppe sorties, fixée à l'avance. »
        d = flat_bg(im, tt, 0.2)
        yasmine(d, 170, FLOOR + 140, 400, "happy", "smile", 0.5)
        a = tt - T(8, "enveloppe"); b = tt - T(8, "fixée")
        tag(im, "UNE SEULE RÈGLE", 400, 180, lt - 0.05, MINT, WHITE, 38, -3); s("pop", s0 + 0.05)
        if a > 0:
            k = back(a / 0.3)
            if k > 0.1: envelope(d, 470, 540, 1.3 * min(1.05, k), "SORTIES"); s("swoosh", T(8, "enveloppe"))
        if b > 0:
            for j in range(3): P.banknote(d, 430 + j * 40, 470 - 60 * ease(min(1, (b - j * 0.12) / 0.3)) if b > j * 0.12 else 520, 0.5, "€", (150, 190, 150))
            tag(im, "FIXÉE À L'AVANCE", 470, 760, b, GOLD, INK, 34, 2); s("cash", T(8, "fixée"))
    # ---------- clip 9 ----------
    elif name == "progress":   # « Au troisième essai, son budget tient deux mois. Au quatrième, toute l'année. »
        d = night(im, tt, 10, 0.2)
        a = tt - T(9, "troisième"); b = tt - T(9, "quatrième")
        rows = [("ESSAI 1", 0.04, RECRED, "2 SEM."), ("ESSAI 2", 0.04, RECRED, "2 SEM."), ("ESSAI 3", 2 / 12, GOLD, "2 MOIS"), ("ESSAI 4", 1.0, MINT, "1 AN")]
        for j, (lab, f, col, txt) in enumerate(rows):
            e = 1 if j < 2 else (a if j == 2 else b)
            if j >= 2 and e < 0: continue
            yy = 380 + j * 130
            d.text((60, yy), lab, font=font(26), fill=WHITE, anchor="lm")
            k = ease(min(1, e / 0.6)) if j >= 2 else 1
            d.rounded_rectangle([200, yy - 26, 200 + 440 * max(0.03, f * k), yy + 26], 12, fill=col)
            if k > 0.6: d.text((200 + 440 * max(0.03, f * k) + (12 if f < 0.5 else -12), yy), txt, font=font(24), fill=WHITE if f < 0.5 else INK, anchor="lm" if f < 0.5 else "rm")
            if j >= 2: s("slide_up", T(9, ("troisième", "quatrième")[j - 2]), key=("pg", j))
        tag(im, "BUDGET TENU", 360, 200, lt - 0.05, WHITE, INK, 40, -3)
        if b > 0: s("sparkle", T(9, "l'année"))
    elif name == "draft":   # « Ce n'est pas devenu facile. Elle a juste arrêté de refaire le même essai. »
        d = flat_bg(im, tt, 0.1)
        yasmine(d, 220, FLOOR + 140, 400, "happy", "smile", 0.4)
        sheet(d, 500, 560, 0.9, "BUDGET", "ESSAI 4", 0.75)
        tag(im, "PAS FACILE", 360, 180, lt - 0.05, WHITE, INK, 40, -3); s("pop", s0 + 0.05)
        a = tt - T(9, "refaire")
        if a > 0: E.slam_text(im, "ELLE NE REFAIT PLUS LE MÊME ESSAI", 360, 880, a, 26, GOLD, -2); s("stamp", T(9, "refaire"))
    # ---------- clip 10 ----------
    elif name == "share":   # « Envoie ça à quelqu'un qui dit qu'il est nul avec l'argent. »
        d = night(im, tt, 12, 0, "bricks")
        x0, y0, x1, y1 = P.phone(d, 200, 600, 0.7, (40, 60, 90))
        d.rounded_rectangle([x0 + 14, y0 + 40, x1 - 14, y0 + 110], 16, fill=GOLD); d.text(((x0 + x1) / 2, y0 + 75), "pour toi", font=font(26), fill=INK, anchor="mm")
        pressed = lt > 0.35
        d.rounded_rectangle([x0 + 30, y1 - 110, x1 - 30, y1 - 40], 30, fill=(120, 120, 130) if pressed else CAFB)
        d.text(((x0 + x1) / 2, y1 - 75), "ENVOYÉ" if pressed else "ENVOYER", font=font(26), fill=WHITE, anchor="mm")
        if pressed: s("click", s0 + 0.35)
        a = tt - T(10, "quelqu'un")
        if a > 0:
            yasmine(d, 560, FLOOR + 40, 400, "dot", "smile", -0.5)
            if a < 0.6:
                px = 300 + 200 * ease(a / 0.6); py = 450 - 120 * math.sin(min(1, a / 0.6) * math.pi)
                d.polygon([(px - 30, py + 10), (px + 30, py - 14), (px - 8, py + 24)], fill=WHITE); s("swoosh", T(10, "quelqu'un"))
            else: s("ding", T(10, "quelqu'un") + 0.6)
        E.slam_text(im, "ENVOIE ÇA", 360, 170, lt - 0.02, 72, GOLD, -4); s("slam", s0)
        tag(im, "À QUI SE DIT NUL AVEC L'ARGENT", 360, 880, tt - T(10, "nul"), WHITE, INK, 28, 2)
    elif name == "ask":   # « Et toi, tu en es à combien d'essais ? »
        d = flat_bg(im, tt, 0.3)
        yasmine(d, 360, FLOOR + 40, 460, "dot", "smile", 0)
        E.slam_text(im, "ET TOI ?", 360, 170, lt - 0.02, 84, GOLD, -3); s("slam", s0)
        tag(im, "TU EN ES À COMBIEN D'ESSAIS ?", 360, 290, tt - T(10, "combien"), WHITE, INK, 30, 3); s("pop", T(10, "combien"))
    elif name == "comment":   # « Dis-le en commentaire, et abonne-toi. »
        d = night(im, tt, 12, 0, "bricks")
        yasmine(d, 160, FLOOR + 40, 380, "happy", "smile", 0.6)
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
    else:   # loop : « Parce qu'un budget raté, ce n'est pas un échec. C'est un brouillon. » : nouvelle feuille « ESSAI 5 » posée sur la table
        d = flat_bg(im, tt, 0.25)
        a = tt - T(10, "échec"); b = tt - T(10, "brouillon")
        bin_(d, 580, FLOOR + 140, 1.0, 0.4)
        k = back((b) / 0.3) if b > 0 else 0
        if b > 0 and k > 0.1: sheet(d, 330, 560, 1.3 * min(1.05, k), "BUDGET", "ESSAI 5", 0.2); s("swoosh", T(10, "brouillon")); s("cine_hit", T(10, "brouillon"))
        elif b < 0: sheet(d, 330, 560, 1.3, "BUDGET", "ESSAI 4", 1.3, ease(min(1, max(0, a) / 0.4)))
        E.slam_text(im, "UN BUDGET RATÉ", 360, 160, lt - 0.02, 54, WHITE, -3); s("slam", s0); s("riser", s0)
        if a > 0 and b < 0: tag(im, "PAS UN ÉCHEC", 360, 250, a, CORAL, WHITE, 40, 2)
        E.slam_text(im, "C'EST UN BROUILLON", 360, 250, b, 44, GOLD, -2)
    return im

def scene(V, name, im, lt, dur, tt, s0):
    return grade(scene_raw(V, name, im, lt, dur, tt, s0))

V = RB.Video("audio_X20", PLAN_DEF, KEYW, scene, hold=HOLD, bpm=88)
V.recut = False
if __name__ == "__main__":
    V.render(sys.argv[1])
