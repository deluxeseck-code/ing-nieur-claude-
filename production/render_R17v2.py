"""v2 (08/12/2026) : D-019 (lumineux, hook « whip ») + D-020 (ambiances rue / maison / accueil de mairie) + le piège du mauvais mot au guichet.
EXPLIQUÉ n° 17 au format REC : « Pas droit à la prime de Noël ? Demande à ta mairie » (07/12/2026).
Script à haute rétention (D-015), public d'abord (D-018). Voix Kev (audio_X21, 11 clips, 1 637 crédits validés). Histoire inventée (Sonia).
Sources : Caf (prime de Noël 2026, versement à partir du 15/12/2026 sous réserve du décret ; RSA, ASS, AER ; 152,45 € pour une personne seule) ;
La finance pour tous (27/11/2026) ; Mes Allocs (« Aide Noël 2026 », « Colis de Noël ») ; aide-sociale.fr ; guide UNCCAS.
Aucun montant municipal n'est cité : chaque commune fixe ses règles.
Style : D-016, D-017. Aucune mention à l'image (elles vont dans la légende). Tout est dessiné par code (D-001).
Usage : python3 render_R17.py SORTIE.mp4
"""
import math, sys, random
from PIL import Image, ImageDraw
from render_R14 import *          # cuisine, poubelle, produits, liste, flèche + helpers R09/R10/R11
import render_R09 as R9

R9.SUITS["sonia"] = (70, 92, 110); R9.SKINS["sonia"] = (176, 120, 86)
R9.SUITS["kid1"] = (150, 96, 70); R9.SKINS["kid1"] = (176, 120, 86)
R9.SUITS["kid2"] = (86, 120, 96); R9.SKINS["kid2"] = (176, 120, 86)
R9.SUITS["papy"] = (96, 90, 84); R9.SKINS["papy"] = (214, 168, 132)
R9.SUITS["mamie"] = (120, 90, 110); R9.SKINS["mamie"] = (214, 168, 132)
R9.SUITS["agent"] = (60, 70, 96); R9.SKINS["agent"] = (200, 150, 110)

KEYW = {"15", "décembre,", "prime", "noël", "tombe.", "rsa,", "rien.", "autre", "aide.", "mairie.", "sonia.", "seule", "enfants,",
        "salaire.", "compte", "elle.", "réservée", "l'ass", "l'aer.", "152", "automatiquement.", "mairies", "d'année.", "ccas,",
        "bon", "d'achat,", "colis,", "repas,", "argent.", "salariés", "modestes", "demandeurs", "d'emploi.", "règles", "âge,",
        "revenus,", "habites", "exclus.", "piège", "automatique.", "dossier", "limite.", "change", "appelle", "question",
        "quand", "trois", "papiers", "d'identité,", "domicile,", "d'impôt.", "dépose", "parents", "âgés,", "colis", "inscription.",
        "envoie", "fêtes", "commentaire,", "abonne-toi.", "demande", "jamais."}
HOLD = {k: 0.25 for k in range(10)}

PLAN_DEF = [(0, None, 1, "hook"), (0, "Mais", 1, "rsa"), (0, "Sauf", 1, "mairie"),
            (1, None, 1, "sonia"), (1, "15", 1, "zero"), (1, "prime", 1, "notforher"),
            (2, None, 1, "reserved"), (2, "152", 1, "amount"),
            (3, None, 1, "mairies"), (3, "passe", 1, "ccas"),
            (4, None, 1, "forms"), (4, "certaines", 1, "open"),
            (5, None, 1, "rules"), (5, "parfois", 1, "excluded"),
            (6, None, 1, "trap"), (6, "faut", 1, "deadline"), (6, "cette", 1, "varies"),
            (7, None, 1, "call"), (7, "Une", 1, "question"),
            (8, None, 1, "papers"), (8, "dépose", 1, "drop"),
            (9, None, 1, "parents"),
            (10, None, 1, "share"), (10, "toi,", 1, "ask"), (10, "Dis-le", 1, "comment"), (10, "Parce", 1, "loop")]

def sonia(d, x, feet, h=400, eyes="dot", mouth="smile", look=0.0, **kw):
    return person(d, x, feet, h, "sonia", eyes, mouth, look, "bob", (34, 24, 22), **kw)

def kids(d, x, feet, a=1.0):
    if a <= 0: return
    up = 60 * (1 - ease(min(1, a / 0.35)))
    person(d, x, feet + up, 230, "kid1", "dot", "smile", 0.3, "tuft", (34, 24, 22))
    person(d, x + 110, feet + up, 250, "kid2", "dot", "smile", -0.3, "long", (34, 24, 22))

# ---------- objets ----------
def mairie(d, cx, base, s=1.0, flag=True):
    """Façade de mairie générique : fronton, colonnes, drapeau, inscription MAIRIE."""
    w = 440 * s
    d.rectangle([cx - w / 2, base - 300 * s, cx + w / 2, base], fill=(214, 206, 190))
    d.polygon([(cx - w / 2 - 20 * s, base - 300 * s), (cx, base - 400 * s), (cx + w / 2 + 20 * s, base - 300 * s)], fill=(196, 188, 172))
    d.rectangle([cx - w / 2 - 10 * s, base - 300 * s, cx + w / 2 + 10 * s, base - 250 * s], fill=(180, 172, 156))
    d.text((cx, base - 275 * s), "MAIRIE", font=font(int(38 * s)), fill=INK, anchor="mm")
    for j in range(4):
        x0 = cx - w / 2 + 40 * s + j * (w - 80 * s) / 3 - 18 * s
        d.rectangle([x0, base - 240 * s, x0 + 36 * s, base - 30 * s], fill=(230, 224, 210))
    d.rounded_rectangle([cx - 40 * s, base - 150 * s, cx + 40 * s, base - 30 * s], int(30 * s), fill=(90, 70, 56))
    d.rectangle([cx - w / 2 - 20 * s, base - 30 * s, cx + w / 2 + 20 * s, base], fill=(180, 172, 156))
    if flag:
        d.line([(cx, base - 400 * s), (cx, base - 490 * s)], fill=(80, 80, 90), width=max(2, int(4 * s)))
        wv = 4 * math.sin(E.NOW * 4) * s
        for j, col in enumerate(((40, 60, 140), (240, 240, 240), (200, 50, 60))):
            d.polygon([(cx + 2 + j * 22 * s, base - 490 * s + wv * j / 2), (cx + 2 + (j + 1) * 22 * s, base - 490 * s + wv * (j + 1) / 2),
                       (cx + 2 + (j + 1) * 22 * s, base - 450 * s + wv * (j + 1) / 2), (cx + 2 + j * 22 * s, base - 450 * s + wv * j / 2)], fill=col)

def street(im, tt, dim=0.0):
    """Rue de nuit en décembre : ciel, flocons, trottoir."""
    d = night(im, tt, 21, dim)
    rnd = random.Random(7)
    for j in range(40):
        x = (rnd.random() * W + 20 * math.sin(tt + j)) % W; y = (rnd.random() * H + tt * (40 + 30 * rnd.random())) % (FLOOR + 40)
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(220, 224, 236))
    return d

def guichet(d, cx, base, s=1.0, label="CCAS", up=0):
    """Guichet d'accueil avec panneau."""
    d.rectangle([cx - 220 * s, base - (520 + up) * s, cx + 220 * s, base - (460 + up) * s], fill=(70, 120, 150))
    d.text((cx, base - (490 + up) * s), label, font=font(int(40 * s)), fill=WHITE, anchor="mm")
    d.rectangle([cx - 240 * s, base - 200 * s, cx + 240 * s, base], fill=(150, 120, 96))
    d.rectangle([cx - 250 * s, base - 215 * s, cx + 250 * s, base - 195 * s], fill=(120, 96, 78))

def gift(d, x, y, s=1.0, col=(180, 60, 70), label=None):
    d.rectangle([x - 90 * s, y - 60 * s, x + 90 * s, y + 80 * s], fill=col)
    d.rectangle([x - 100 * s, y - 90 * s, x + 100 * s, y - 50 * s], fill=tuple(int(c * 0.85) for c in col))
    d.rectangle([x - 14 * s, y - 90 * s, x + 14 * s, y + 80 * s], fill=GOLD)
    d.ellipse([x - 50 * s, y - 130 * s, x - 4 * s, y - 88 * s], outline=GOLD, width=max(3, int(8 * s)))
    d.ellipse([x + 4 * s, y - 130 * s, x + 50 * s, y - 88 * s], outline=GOLD, width=max(3, int(8 * s)))
    if label: d.text((x, y + 15 * s), label, font=font(int(26 * s)), fill=WHITE, anchor="mm")

def box(d, x, y, s=1.0):   # colis
    d.polygon([(x - 80 * s, y - 30 * s), (x, y - 70 * s), (x + 80 * s, y - 30 * s), (x, y + 10 * s)], fill=(206, 170, 120))
    d.polygon([(x - 80 * s, y - 30 * s), (x, y + 10 * s), (x, y + 90 * s), (x - 80 * s, y + 50 * s)], fill=(176, 140, 96))
    d.polygon([(x + 80 * s, y - 30 * s), (x, y + 10 * s), (x, y + 90 * s), (x + 80 * s, y + 50 * s)], fill=(156, 122, 82))
    d.line([(x - 40 * s, y - 50 * s), (x + 40 * s, y - 10 * s)], fill=(236, 220, 180), width=max(3, int(10 * s)))

def voucher(d, x, y, s=1.0):   # bon d'achat
    d.rounded_rectangle([x - 100 * s, y - 55 * s, x + 100 * s, y + 55 * s], int(12 * s), fill=GOLD)
    d.line([(x + 40 * s, y - 55 * s), (x + 40 * s, y + 55 * s)], fill=INK, width=max(2, int(3 * s)))
    d.text((x - 30 * s, y), "BON", font=font(int(34 * s)), fill=INK, anchor="mm")
    d.text((x + 70 * s, y), "€", font=font(int(34 * s)), fill=INK, anchor="mm")

def badge(im, txt, x, y, a, col=WHITE, fg=INK, size=40):
    tag(im, txt, x, y, a, col, fg, size, 0)

def notif(d, x, y, w, title, body, col=MINT, k=1.0):
    """Notification de téléphone (bandeau)."""
    if k <= 0.05: return
    h = 110
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], 22, fill=(246, 246, 250))
    d.rounded_rectangle([x - w / 2 + 14, y - 30, x - w / 2 + 74, y + 30], 14, fill=col)
    d.text((x - w / 2 + 44, y), "€", font=font(34), fill=WHITE, anchor="mm")
    d.text((x - w / 2 + 92, y - 22), title, font=font(24), fill=(110, 110, 120), anchor="lm")
    d.text((x - w / 2 + 92, y + 18), body, font=font(32), fill=INK, anchor="lm")

def mini_phone(d, x, y, s, amount, lit, col=MINT):
    x0, y0, x1, y1 = P.phone(d, x, y, s, (24, 26, 40))
    if lit > 0:
        k = min(1, lit / 0.2)
        d.rounded_rectangle([x0 + 10, y0 + 60 * s, x1 - 10, y0 + 60 * s + 140 * s * k], int(16 * s), fill=col)
        if k >= 1: d.text(((x0 + x1) / 2, y0 + 130 * s), amount, font=font(int(56 * s)), fill=WHITE if col != PAPER else INK, anchor="mm")

def scene_raw(V, name, im, lt, dur, tt, s0):
    s, T = V.sfx, V.T
    d = ImageDraw.Draw(im)
    # ---------- clip 0 ----------
    if name == "hook":   # « À partir du 15 décembre, la prime de Noël tombe. »
        d = street(im, tt, 0.2)
        k = back((lt - 0.02) / 0.3)
        P.calendar(d, 360, 260, 0.9 * min(1.05, max(0.1, k)), "15", "DÉC", 0.5 + 0.5 * math.sin(lt * 8)); s("recbeep", 0.05)
        cues = (T(0, "prime"), T(0, "Noël"), T(0, "tombe"))
        for j, (x, c) in enumerate(zip((140, 360, 580), cues)):
            mini_phone(d, x, 700, 0.62, "+152 €", tt - c)
            if tt > c: s("ding", c, key=("hk", j)); s("cash", c + 0.05, key=("hc", j))
        V.hook_sounds()
        im = pulse(im, 0.18 * abs(math.sin(lt * 6)), MINT)
    elif name == "rsa":   # « Mais si tu n'es pas au RSA, tu n'auras rien. »
        d = street(im, tt, 0.35)
        for x in (110, 610): mini_phone(d, x, 700, 0.45, "+152 €", 1, (70, 110, 96))
        bank_app(d, 360, 540, 0.8, "0 €", True); s("whoosh", s0)
        tag(im, "PAS AU RSA ?", 360, 190, tt - T(0, "RSA"), WHITE, INK, 42, -3); s("pop", T(0, "RSA"))
        b = tt - T(0, "rien")
        if b > 0: E.slam_text(im, "RIEN", 360, 870, b, 80, RECRED, -3); s("buzzer", T(0, "rien")); im = pulse(im, 0.3 * max(0, 1 - b / 0.5))
    elif name == "mairie":   # « Sauf qu'il existe parfois une autre aide. Et elle se demande à ta mairie. »
        d = street(im, tt, 0.1)
        a = tt - T(0, "autre"); b = tt - T(0, "demande")
        if b > 0:
            rise = ease(min(1, b / 0.5)); mairie(d, 360, FLOOR + 140 + 420 * (1 - rise), 1.2); s("slide_up", T(0, "mairie")); s("ding", T(0, "mairie") + 0.45)
        tag(im, "SAUF QUE…", 360, 190, lt - 0.05, GOLD, INK, 44, -3); s("scratch", s0)
        if a > 0 and tt < T(0, "mairie"): tag(im, "UNE AUTRE AIDE", 360, 300, a, MINT, WHITE, 42, 2); s("shimmer", T(0, "autre"))
        if tt > T(0, "mairie"): E.slam_text(im, "À TA MAIRIE", 360, 300, tt - T(0, "mairie"), 60, GOLD, -2)
    # ---------- clip 1 ----------
    elif name == "sonia":   # « Voici Sonia. Elle élève seule ses deux enfants, avec un petit salaire. »
        d = flat_bg(im, tt)
        sonia(d, 200, FLOOR + 140, 400, "dot", "smile", 0.4)
        tag(im, "SONIA", 200, 300, lt - 0.1, GOLD, INK, 40, -3); s("pop", s0 + 0.1)
        a = tt - T(1, "deux"); c = tt - T(1, "salaire")
        kids(d, 430, FLOOR + 140, a)
        if a > 0: tag(im, "SEULE · 2 ENFANTS", 470, 420, a, WHITE, INK, 32, 2); s("plop", T(1, "deux"))
        if c > 0: tag(im, "PETIT SALAIRE", 360, 880, c, WHITE, INK, 38, -2); s("ui_tick", T(1, "salaire"))
    elif name == "zero":   # « Le 15 décembre, sur son compte : rien. »
        d = flat_bg(im, tt, 0.3)
        sonia(d, 170, FLOOR + 140, 400, "dot", "flat", 0.6)
        P.calendar(d, 560, 240, 0.6, "15", "DÉC"); s("ding", s0 + 0.05)
        b = tt - T(1, "rien")
        bank_app(d, 470, 590, 0.8, "0 €" if b > 0 else "…", True)
        if b > 0: s("buzzer", T(1, "rien")); tag(im, "RIEN", 470, 880, b, RECRED, WHITE, 50, -3)
    elif name == "notforher":   # « La prime de Noël, ce n'est pas pour elle. »
        d = flat_bg(im, tt, 0.35)
        sonia(d, 170, FLOOR + 140, 400, "line", "flat", 0.6)
        a = tt - T(1, "pas")
        gx = 500 + (260 * ease(min(1, (a - 0.2) / 0.6)) if a > 0.2 else 0)
        gift(d, gx, 560, 1.2, label="PRIME"); s("pop", s0 + 0.05)
        tag(im, "PRIME DE NOËL", 470, 330, lt - 0.05, WHITE, INK, 36, -2)
        if a > 0: tag(im, "PAS POUR ELLE", 400, 880, a, CORAL, WHITE, 40, 2); s("swoosh", T(1, "pas") + 0.2)
    # ---------- clip 2 ----------
    elif name == "reserved":   # « Normal : la prime de Noël est réservée au RSA, à l'ASS et à l'AER. »
        d = night(im, tt, 22, 0.2)
        gift(d, 360, 380, 1.0, label="PRIME"); s("pop", s0 + 0.05)
        tag(im, "RÉSERVÉE À", 360, 170, tt - T(2, "réservée"), GOLD, INK, 40, -3)
        for j, (lab, w) in enumerate((("RSA", "RSA"), ("ASS", "l'ASS"), ("AER", "l'AER"))):
            c = tt - T(2, w)
            if c > 0: badge(im, lab, 160 + j * 200, 700, c, (104, 170, 152), WHITE, 56); s("stamp", T(2, w), key=("rs", j))
    elif name == "amount":   # « 152 euros pour une personne seule, versés automatiquement. »
        d = night(im, tt, 22, 0.2)
        E.slam_text(im, "152 €", 360, 330, lt - 0.02, 130, GOLD, -3); s("cash", s0); s("slam", s0 + 0.03)
        tag(im, "PERSONNE SEULE", 360, 520, tt - T(2, "personne"), WHITE, INK, 38, 2)
        c = tt - T(2, "automatiquement")
        if c > 0:
            P.checkbox(d, 170, 720, 34, min(1, c / 0.3)); d.text((230, 720), "AUTOMATIQUE", font=font(46), fill=WHITE, anchor="lm"); s("ui_tick", T(2, "automatiquement"))
    # ---------- clip 3 ----------
    elif name == "mairies":   # « Mais certaines mairies ont aussi leur coup de pouce de fin d'année. »
        d = street(im, tt, 0.1)
        mairie(d, 360, FLOOR + 140, 1.2)
        tag(im, "CERTAINES MAIRIES", 360, 170, tt - T(3, "mairies"), WHITE, INK, 40, -3); s("pop", T(3, "mairies"))
        a = tt - T(3, "coup")
        if a > 0: E.slam_text(im, "COUP DE POUCE DE FIN D'ANNÉE", 360, 280, a, 34, GOLD, -2); s("sparkle", T(3, "coup"))
    elif name == "ccas":   # « Il passe par le CCAS, le centre communal d'action sociale. »
        d = office(im, tt, False, 0.15)
        guichet(d, 360, FLOOR + 140, 1.0, "ACCUEIL", up=130)
        person(d, 360, FLOOR - 40, 330, "agent", "dot", "smile", 0, "short", (40, 30, 26), glasses=True)
        a = tt - T(3, "CCAS"); b = tt - T(3, "centre")
        if a > 0: E.slam_text(im, "CCAS", 360, 190, a, 90, GOLD, -3); s("slam", T(3, "CCAS"))
        if b > 0:
            tag(im, "CENTRE COMMUNAL", 360, 820, b, WHITE, INK, 34, -2); tag(im, "D'ACTION SOCIALE", 360, 885, b - 0.15, WHITE, INK, 34, 2); s("pop", T(3, "centre"))
    # ---------- clip 4 ----------
    elif name == "forms":   # « Selon les villes, c'est un bon d'achat, un colis, un repas, ou une aide en argent. »
        d = night(im, tt, 23, 0.2)
        tag(im, "SELON LES VILLES", 360, 170, lt - 0.05, WHITE, INK, 40, -3); s("pop", s0 + 0.05)
        items = [("d'achat", 190, 400, "BON D'ACHAT"), ("colis", 530, 400, "COLIS"), ("repas", 190, 700, "REPAS"), ("argent", 530, 700, "ARGENT")]
        for j, (w, x, y, lab) in enumerate(items):
            c = tt - T(4, w)
            if c <= 0: continue
            k = min(1.05, back(c / 0.3))
            if k > 0.1:
                if j == 0: voucher(d, x, y, 1.0 * k)
                elif j == 1: box(d, x, y, 1.0 * k)
                elif j == 2: plate_icon(d, x, y, 1.3 * k)
                else: P.banknote(d, x, y, 1.1 * k, "€", (150, 190, 150))
            tag(im, lab, x, y + 120, c, WHITE, INK, 28, 0); s("plop", T(4, w), key=("fm", j))
    elif name == "open":   # « Et certaines l'ouvrent aux salariés modestes et aux demandeurs d'emploi. »
        d = night(im, tt, 23, 0.25)
        tag(im, "PARFOIS OUVERTE AUSSI À", 360, 190, lt - 0.05, GOLD, INK, 34, -3); s("whoosh", s0)
        for j, (w, lab, x) in enumerate((("salariés", "SALARIÉS MODESTES", 195), ("demandeurs", "DEMANDEURS D'EMPLOI", 525))):
            c = tt - T(4, w)
            if c > 0:
                silhouette(d, x, 720, 260, (230, 230, 236), 0.3 * min(1, c / 0.4))
                P.checkbox(d, x, 800, 30, min(1, c / 0.3)); tag(im, lab, x, 880, c, MINT, WHITE, 21, 0); s("ui_tick", T(4, w), key=("op", j))
    # ---------- clip 5 ----------
    elif name == "rules":   # « Chaque commune fixe ses règles : ton âge, tes revenus, depuis combien de temps tu habites là. »
        d = night(im, tt, 24, 0.2)
        x0, y0, x1, y1 = notice(d, 360, 560, 1.6, "COMMUNE", "SES RÈGLES", (90, 96, 130)); s("pop", s0 + 0.05)
        d.rectangle([x0 + 10, y0 + 170, x1 - 10, y1 - 10], fill=PAPER)
        for j, (w, lab) in enumerate((("âge", "ÂGE"), ("revenus", "REVENUS"), ("habites", "DEPUIS QUAND ICI"))):
            c = tt - T(5, w)
            if c > 0:
                yy = y0 + 230 + j * 100
                P.checkbox(d, x0 + 60, yy, 26, min(1, c / 0.3)); d.text((x0 + 100, yy), lab, font=font(27), fill=INK, anchor="lm"); s("type", T(5, w), key=("ru", j))
        tag(im, "CHAQUE COMMUNE", 360, 170, lt - 0.05, WHITE, INK, 40, -3)
    elif name == "excluded":   # « Et parfois, les allocataires du RSA en sont exclus. »
        d = night(im, tt, 24, 0.3)
        a = tt - T(5, "RSA"); b = tt - T(5, "exclus")
        tag(im, "PARFOIS", 360, 190, lt - 0.05, CORAL, WHITE, 44, -3); s("sting", s0)
        if a > 0: badge(im, "RSA", 360, 520, a, (104, 170, 152), WHITE, 90); s("pop", T(5, "RSA"))
        if b > 0: E.cross(d, 360, 520, 150, b / 0.3); tag(im, "EXCLUS", 360, 800, b, RECRED, WHITE, 56, 2); s("buzzer", T(5, "exclus"))
    # ---------- clip 6 ----------
    elif name == "trap":   # « Le piège : souvent, ce n'est pas automatique. »
        d = night(im, tt, 25, 0.25)
        E.slam_text(im, "LE PIÈGE", 360, 220, lt - 0.02, 90, RECRED, -3); s("boom", s0); s("glitch", s0 + 0.05)
        c = tt - T(6, "automatique")
        if c > 0:
            P.checkbox(d, 170, 600, 40, 0); d.text((240, 600), "AUTOMATIQUE", font=font(50), fill=WHITE, anchor="lm")
            E.cross(d, 360, 600, 170, c / 0.3); s("scratch", T(6, "automatique"))
            tag(im, "PAS AUTOMATIQUE", 360, 860, c - 0.2, CORAL, WHITE, 44, 2)
    elif name == "deadline":   # « Il faut déposer un dossier avant une date limite. »
        d = night(im, tt, 25, 0.2)
        a = tt - T(6, "dossier"); b = tt - T(6, "limite")
        if a > 0:
            k = min(1.05, back(a / 0.3))
            if k > 0.1: notice(d, 220, 560, 1.1 * k, "DOSSIER", "DEMANDE D'AIDE", (70, 120, 150)); s("swoosh", T(6, "dossier"))
        if b > 0:
            P.calendar(d, 520, 520, 0.9, "?", "LIMITE", 0.5 + 0.5 * math.sin(tt * 10)); s("tictac", T(6, "limite"))
            tag(im, "AVANT LA DATE LIMITE", 360, 860, b, GOLD, INK, 36, -2)
        tag(im, "IL FAUT DÉPOSER", 360, 190, lt - 0.05, WHITE, INK, 40, -3); s("pop", s0 + 0.05)
    elif name == "varies":   # « Et cette date change d'une ville à l'autre. »
        d = night(im, tt, 26, 0.2)
        tag(im, "LA DATE CHANGE", 360, 190, lt - 0.05, WHITE, INK, 40, -3); s("whoosh", s0)
        for j, lab in enumerate(("VILLE A", "VILLE B", "VILLE C")):
            c = lt - 0.25 - j * 0.3
            if c > 0:
                k = min(1.05, back(c / 0.3))
                if k > 0.1: P.calendar(d, 140 + j * 220, 560, 0.7 * k, "?", "DÉC" if j < 2 else "JANV"); s("plop", s0 + 0.25 + j * 0.3, key=("vr", j))
                tag(im, lab, 140 + j * 220, 720, c, WHITE, INK, 28, 0)
    # ---------- clip 7 ----------
    elif name == "call":   # « Alors Sonia appelle sa mairie. »
        d = flat_bg(im, tt, 0.15)
        hx, hy, r = sonia(d, 200, FLOOR + 140, 400, "dot", "flat", 0.5)
        P.phone(d, hx + r * 1.1, hy + r * 0.3, 0.22, (40, 60, 90))
        mairie(d, 560, 520, 0.55, flag=False)
        for j in range(3):
            q = (lt * 1.5 - j * 0.33) % 1.0
            d.arc([hx + r * 1.3 - 40 - 50 * q, hy - 40 - 50 * q, hx + r * 1.3 + 40 + 50 * q, hy + 40 + 50 * q], -40, 40, fill=(220, 220, 230), width=4)
        s("ring", s0 + 0.1)
        tag(im, "ELLE APPELLE SA MAIRIE", 360, 880, tt - T(7, "appelle"), GOLD, INK, 34, -2)
    elif name == "question":   # « Une seule question : est-ce qu'il existe une aide de fin d'année au CCAS, et jusqu'à quand je peux la demander ? »
        d = flat_bg(im, tt, 0.2)
        hx, hy, r = sonia(d, 160, FLOOR + 140, 400, "dot", "smile", 0.5)
        P.phone(d, hx + r * 1.1, hy + r * 0.3, 0.22, (40, 60, 90))
        tag(im, "UNE SEULE QUESTION", 360, 170, lt - 0.05, WHITE, INK, 38, -3); s("pop", s0 + 0.05)
        a = tt - T(7, "existe"); b = tt - T(7, "quand")
        if a < 0:   # le piège : le mauvais mot (« prime de Noël ») → on te répond non
            bubble(im, "La prime de Noël ?", 450, 380, lt - 0.1, 30, "left")
            if lt > 0.45: E.cross(ImageDraw.Draw(im), 450, 380, 110, (lt - 0.45) / 0.25); s("buzzer", s0 + 0.45)
            tag(im, "PAS CE MOT-LÀ", 450, 500, lt - 0.55, CORAL, WHITE, 32, 3)
        bubble(im, "Une aide de fin d'année", 450, 330, a, 28, "left")
        bubble(im, "au CCAS ?", 450, 410, a - 0.6, 28, "left"); s("plop", T(7, "existe"))
        if b > 0: bubble(im, "Jusqu'à quand ?", 450, 520, b, 34, "left"); s("plop", T(7, "quand"), key="q2")
    # ---------- clip 8 ----------
    elif name == "papers":   # « Elle prépare trois papiers : sa pièce d'identité, un justificatif de domicile, et son dernier avis d'impôt. »
        d = flat_bg(im, tt, 0.25)
        tag(im, "TROIS PAPIERS", 360, 170, tt - T(8, "trois"), GOLD, INK, 42, -3); s("pop", T(8, "trois"))
        docs = [("d'identité", "IDENTITÉ", "PIÈCE", (90, 96, 130)), ("domicile", "DOMICILE", "JUSTIFICATIF", (70, 120, 150)), ("d'impôt", "IMPÔTS", "AVIS D'IMPÔT", (120, 90, 80))]
        for j, (w, t1, t2, col) in enumerate(docs):
            c = tt - T(8, w)
            if c <= 0: continue
            k = min(1.05, back(c / 0.3))
            x = 130 + j * 230
            if k > 0.1: notice(d, x, 540, 0.78 * k, t1, t2, col); s("swoosh", T(8, w), key=("pp", j))
            if c > 0.35: P.checkbox(d, x, 760, 30, min(1, (c - 0.35) / 0.3)); s("ui_tick", T(8, w) + 0.35, key=("pc", j))
    elif name == "drop":   # « Et elle dépose son dossier. »
        d = office(im, tt, False, 0.15)
        guichet(d, 470, FLOOR + 140, 0.9, "CCAS")
        sonia(d, 150, FLOOR + 140, 400, "dot", "smile", 0.6)
        a = lt - 0.1
        k = ease(min(1, max(0, a) / 0.6))
        notice(d, 260 + 210 * k, 620 + (FLOOR - 140 - 620) * k, 0.6, "DOSSIER", "SONIA", (70, 120, 150)); s("swoosh", s0 + 0.1)
        if a > 0.7: E.slam_text(im, "DÉPOSÉ", 470, 300, a - 0.7, 70, MINT, -6); s("stamp", s0 + 0.8)
    # ---------- clip 9 ----------
    elif name == "parents":   # « Et pense aussi à tes parents : pour les plus âgés, la commune propose souvent un colis ou un repas de Noël, sur inscription. »
        d = flat_bg(im, tt, 0.1)
        person(d, 150, FLOOR + 140, 360, "papy", "dot", "smile", 0.4, "short", (200, 200, 204), glasses=True)
        person(d, 300, FLOOR + 140, 340, "mamie", "dot", "smile", 0.3, "bob", (210, 210, 214))
        tag(im, "ET TES PARENTS ?", 360, 170, lt - 0.05, GOLD, INK, 40, -3); s("pop", s0 + 0.05)
        a = tt - T(9, "colis"); b = tt - T(9, "repas"); c = tt - T(9, "inscription")
        if a > 0:
            k = min(1.05, back(a / 0.3))
            if k > 0.1: box(d, 540, 420, 0.9 * k); s("plop", T(9, "colis"))
        if b > 0:
            k = min(1.05, back(b / 0.3))
            if k > 0.1: plate_icon(d, 540, 640, 1.1 * k); s("plop", T(9, "repas"), key="pr")
        if c > 0: tag(im, "SUR INSCRIPTION", 360, 880, c, WHITE, INK, 40, 2); s("type", T(9, "inscription"))
    # ---------- clip 10 ----------
    elif name == "share":   # « Envoie ça à quelqu'un qui n'a pas droit à la prime de Noël. »
        d = night(im, tt, 12, 0, "bricks")
        x0, y0, x1, y1 = P.phone(d, 200, 600, 0.7, (40, 60, 90))
        d.rounded_rectangle([x0 + 14, y0 + 40, x1 - 14, y0 + 110], 16, fill=GOLD); d.text(((x0 + x1) / 2, y0 + 75), "pour toi", font=font(26), fill=INK, anchor="mm")
        pressed = lt > 0.35
        d.rounded_rectangle([x0 + 30, y1 - 110, x1 - 30, y1 - 40], 30, fill=(120, 120, 130) if pressed else CAFB)
        d.text(((x0 + x1) / 2, y1 - 75), "ENVOYÉ" if pressed else "ENVOYER", font=font(26), fill=WHITE, anchor="mm")
        if pressed: s("click", s0 + 0.35)
        a = tt - T(10, "quelqu'un")
        if a > 0:
            sonia(d, 560, FLOOR + 40, 400, "dot", "smile", -0.5)
            if a < 0.6:
                px = 300 + 200 * ease(a / 0.6); py = 450 - 120 * math.sin(min(1, a / 0.6) * math.pi)
                d.polygon([(px - 30, py + 10), (px + 30, py - 14), (px - 8, py + 24)], fill=WHITE); s("swoosh", T(10, "quelqu'un"))
            else: s("ding", T(10, "quelqu'un") + 0.6)
        E.slam_text(im, "ENVOIE ÇA", 360, 170, lt - 0.02, 72, GOLD, -4); s("slam", s0)
        tag(im, "À QUI N'A PAS LA PRIME", 360, 880, tt - T(10, "droit"), WHITE, INK, 30, 2)
    elif name == "ask":   # « Et toi, ta mairie fait quelque chose pour les fêtes ? »
        d = street(im, tt, 0.2)
        mairie(d, 360, FLOOR + 140, 1.0)
        E.slam_text(im, "ET TOI ?", 360, 170, lt - 0.02, 84, GOLD, -3); s("slam", s0)
        tag(im, "TA MAIRIE FAIT QUELQUE CHOSE ?", 360, 290, tt - T(10, "mairie"), WHITE, INK, 28, 2); s("pop", T(10, "mairie"))
    elif name == "comment":   # « Dis-le en commentaire, et abonne-toi. »
        d = night(im, tt, 12, 0, "bricks")
        sonia(d, 160, FLOOR + 40, 380, "happy", "smile", 0.6)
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
    else:   # loop : « Parce qu'une aide qu'on ne demande pas, c'est une aide qui n'arrive jamais. » → la notification de la mairie arrive (renvoie au hook)
        d = flat_bg(im, tt, 0.25)
        a = tt - T(10, "demande"); b = tt - T(10, "jamais")
        sonia(d, 180, FLOOR + 140, 400, "dot" if b < 0 else "happy", "flat" if b < 0 else "smile", 0.5)
        E.slam_text(im, "UNE AIDE QU'ON NE DEMANDE PAS", 360, 170, lt - 0.02, 32, WHITE, -2); s("riser", s0)
        if a > 0 and b < 0: tag(im, "N'ARRIVE JAMAIS", 360, 260, tt - T(10, "n'arrive"), CORAL, WHITE, 40, 2)
        if b > 0:
            k = ease(min(1, b / 0.35))
            notif(d, 420, 380 - 200 * (1 - k), 560, "MAIRIE · CCAS", "Aide de fin d'année", MINT, k); s("ding", T(10, "jamais")); s("cine_hit", T(10, "jamais"))
    return im

def scene(V, name, im, lt, dur, tt, s0):
    return grade(scene_raw(V, name, im, lt, dur, tt, s0))

# helpers séjour (R16) recopiés pour ne pas recharger R16
def flat_bg(im, tt, dim=0.0):
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, FLOOR + 40], fill=(86, 84, 96)); d.rectangle([0, FLOOR + 40, W, H], fill=(64, 56, 54))
    for j in range(0, W, 70): d.line([(j, FLOOR + 40), (j - 50, H)], fill=(56, 48, 46), width=3)
    d.rectangle([460, 150, 670, 360], fill=(34, 40, 64), outline=(160, 150, 140), width=10); d.line([(565, 150), (565, 360)], fill=(160, 150, 140), width=6)
    if dim: im.paste(Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), dim))
    return ImageDraw.Draw(im)

def silhouette(d, x, base, h=200, col=(220, 220, 230), glow=0.0):
    r = h * 0.14
    if glow > 0: d.ellipse([x - h * 0.6, base - h * 1.2, x + h * 0.6, base + h * 0.1], fill=(int(250 - 20 * glow), int(226 - 20 * glow), int(190 - 20 * glow)))
    d.ellipse([x - r, base - h, x + r, base - h + 2 * r], fill=col)
    d.rounded_rectangle([x - h * 0.22, base - h + 2.2 * r, x + h * 0.22, base], int(h * 0.1), fill=col)

# ================= v2 : décors lumineux (D-019) =================
from PIL import ImageEnhance, ImageFilter
def _sky(im, top, bot):
    d = ImageDraw.Draw(im)
    for y in range(0, H, 8):
        k = y / H; d.rectangle([0, y, W, y + 8], fill=tuple(int(top[i] + (bot[i] - top[i]) * k) for i in range(3)))
    return d

def night(im, tt, seed=1, dim=0.0, place="night"):   # remplace le fond de nuit : fond clair et chaleureux, lumières de fête douces
    d = _sky(im, (232, 222, 206), (204, 190, 172)) if place != "bricks" else _sky(im, (214, 196, 184), (186, 166, 154))
    rnd = random.Random(seed)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); q = ImageDraw.Draw(lay)
    for j in range(14):
        x, y, r = rnd.randint(0, W), rnd.randint(0, 800), rnd.randint(30, 80)
        a = int(40 + 30 * math.sin(tt * 1.3 + j))
        q.ellipse([x - r, y - r, x + r, y + r], fill=rnd.choice([(255, 210, 140), (255, 240, 220), (240, 190, 170)]) + (a,))
    im.paste(Image.alpha_composite(im.convert("RGBA"), lay.filter(ImageFilter.GaussianBlur(14))).convert("RGB"))
    d = ImageDraw.Draw(im)
    if dim: im.paste(Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), dim * 0.3)); d = ImageDraw.Draw(im)
    return d

def street(im, tt, dim=0.0):   # rue de décembre en journée : ciel d'hiver, immeubles, neige
    d = _sky(im, (196, 216, 234), (232, 236, 240))
    for j, (x, w_, h_) in enumerate(((0, 170, 420), (180, 150, 330), (520, 200, 460))):
        d.rectangle([x, FLOOR - h_, x + w_, FLOOR], fill=(214, 200, 186) if j % 2 else (196, 184, 172))
        for i in range(int(h_ / 90)):
            for k in range(2): d.rectangle([x + 24 + k * (w_ / 2), FLOOR - h_ + 30 + i * 90, x + 24 + k * (w_ / 2) + 40, FLOOR - h_ + 80 + i * 90], fill=(240, 220, 170) if (i + k + j) % 3 == 0 else (150, 170, 190))
    d.rectangle([0, FLOOR, W, H], fill=(196, 200, 206)); d.rectangle([0, FLOOR, W, FLOOR + 14], fill=(236, 240, 244))
    rnd = random.Random(7)
    for j in range(40):
        x = (rnd.random() * W + 20 * math.sin(tt + j)) % W; y = (rnd.random() * H + tt * (40 + 30 * rnd.random())) % (FLOOR + 40)
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(255, 255, 255), outline=(200, 206, 214))
    if dim: im.paste(Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), dim * 0.3)); d = ImageDraw.Draw(im)
    return d

def flat_bg(im, tt, dim=0.0):   # séjour clair, fenêtre de jour
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, FLOOR + 40], fill=(222, 210, 196)); d.rectangle([0, FLOOR + 40, W, H], fill=(176, 150, 128))
    for j in range(0, W, 70): d.line([(j, FLOOR + 40), (j - 50, H)], fill=(160, 136, 116), width=3)
    d.rectangle([460, 150, 670, 360], fill=(206, 226, 240), outline=(240, 236, 228), width=10); d.line([(565, 150), (565, 360)], fill=(240, 236, 228), width=6)
    g = E.glow_layer(lambda q: q.rectangle([460, 150, 670, 360], fill=(255, 255, 255, 90)), 40); im.paste(g, (0, 0), g)
    d = ImageDraw.Draw(im)
    if dim: im.paste(Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), dim * 0.3)); d = ImageDraw.Draw(im)
    return d

def office(im, tt, table=True, dim=0.0):   # hall d'accueil de mairie, clair
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, FLOOR + 40], fill=(226, 228, 222)); d.rectangle([0, FLOOR + 40, W, H], fill=(186, 176, 160))
    for x in (90, 630): d.rectangle([x - 26, 0, x + 26, FLOOR + 40], fill=(240, 240, 236))
    for j in range(4): d.rectangle([160 + j * 110, 300, 230 + j * 110, 420], fill=(206, 222, 234), outline=(176, 180, 176), width=3)
    if dim: im.paste(Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), dim * 0.3)); d = ImageDraw.Draw(im)
    return d

_BAND = Image.new("L", (W, H), 0); _qb = ImageDraw.Draw(_BAND)
for _y in range(930, 1100): _qb.line([(0, _y), (W, _y)], fill=int(175 * min(1, (_y - 930) / 45, (1100 - _y) / 45)))
def grade_light(im):
    im.paste(Image.composite(Image.new("RGB", (W, H), (30, 38, 50)), im, _BAND))
    im = ImageEnhance.Brightness(im).enhance(1.06); im = ImageEnhance.Color(im).enhance(0.95)
    return ImageEnhance.Contrast(im).enhance(1.05)
def scene(V, name, im, lt, dur, tt, s0):
    return grade_light(scene_raw(V, name, im, lt, dur, tt, s0))

V = RB.Video("audio_X21", PLAN_DEF, KEYW, scene, hold=HOLD, end=1.0, bpm=84)
V.recut = False
V.light = True; V.hook_style = "whip"
# D-020 : lit sonore par scène
_P = {p[1]: (p[0], p[3]) for p in V.PLANS}
_KIND = {"hook": "street", "rsa": "street", "mairie": "street", "mairies": "street", "ask": "street",
         "sonia": "home", "zero": "home", "notforher": "home", "call": "home", "question": "home", "papers": "home", "parents": "home", "loop": "home",
         "ccas": "accueil", "drop": "accueil"}
V.bed = [(a, b, _KIND.get(nm, "none")) for a, nm, k, b in V.PLANS]
V.bed_gain = 0.5
V.score = [(0.0, V.TOTAL, 0.8)]; V.score_kind = "bright"; V.score_gain = 0.22
if __name__ == "__main__":
    V.render(sys.argv[1])
