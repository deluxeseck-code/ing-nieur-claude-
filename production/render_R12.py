"""EXPLIQUÉ n° 12 au format REC : « Chèque énergie : rien reçu ≠ pas droit, demande avant le 31 décembre » (06/12/2026).
Script à haute rétention (D-015). Voix Kev (audio_X16, 11 clips, 1 592 crédits validés). Histoire inventée (Nadia).
Sources : economie.gouv.fr (guichet du 1er avril au 31 décembre 2026) ; service-public.gouv.fr A17885 (48 à 277 €/an,
date limite 31/12/2026) ; chequeenergie.gouv.fr, 0 805 204 805 (gratuit) ; service-public F1334 (FSL, demande via CCAS).
Style : D-016 (une action visible par idée, un plan par phrase), D-017 (adultes, palette sobre, étalonnage).
Aucune mention à l'image : elles vont dans la légende. Tout est dessiné par code (D-001). Aucun logo officiel reproduit.
Usage : python3 render_R12.py SORTIE.mp4
"""
import math, sys
from PIL import Image, ImageDraw
from render_R11 import *          # helpers R09/R10/R11 : personnages adultes, bureau, nuage, bouclier, jauge, étalonnage
import render_R09 as R9

R9.SUITS["nadia"] = (70, 84, 104); R9.SKINS["nadia"] = (178, 124, 92)
R9.SUITS["neighbor"] = (104, 86, 70); R9.SKINS["neighbor"] = (226, 182, 146)
R9.SUITS["agent"] = (84, 100, 86); R9.SKINS["agent"] = (150, 104, 76)

KEYW = {"31", "décembre,", "277", "euros", "s'évaporer.", "volée.", "jamais", "réclamée.", "chèque", "énergie.", "48", "revenus",
        "foyer,", "électricité,", "gaz", "fioul.", "nadia.", "avril,", "voisins", "rien.", "droit.", "erreur.", "rien", "seul",
        "repérés", "fichiers.", "autres", "eux-mêmes.", "piège,", "date.", "2026,", "ferme", "décembre.", "fini.", "demande,",
        "d'argent.", "trois", "gestes.", "chequeenergie", "simulateur", "uniquement", "copies.", "deux", "ligne.", "d'impôt,",
        "fiscal,", "facture", "nom.", "d'internet", "zéro,", "gratuit.", "soir-là.", "prochaine", "d'électricité.", "lourde",
        "ccas", "mairie.", "fonds", "solidarité", "logement,", "partie", "d'énergie.", "envoie", "quelqu'un", "année.", "toi,",
        "commentaire,", "abonne-toi.", "réclame", "filer."}
HOLD = {k: 0.25 for k in range(10)}

PLAN_DEF = [(0, None, 1, "hook"), (0, "Pas", 1, "unclaimed"),
            (1, None, 1, "cheque"), (1, "selon", 1, "scale"),
            (2, None, 1, "nadia"), (2, "Elle,", 1, "nothing"),
            (3, None, 1, "error"), (3, "chèque", 1, "files"), (3, "autres", 1, "others"),
            (4, None, 1, "trap"), (4, "Après,", 1, "over"),
            (5, None, 1, "gestures"), (5, "simulateur", 1, "simu"), (5, "Uniquement", 1, "fake"),
            (6, None, 1, "online"), (6, "Garde", 1, "docs"),
            (7, None, 1, "call"),
            (8, None, 1, "done"),
            (9, None, 1, "heavy"), (9, "Va", 1, "ccas"), (9, "Fonds", 1, "fsl"),
            (10, None, 1, "share"), (10, "toi,", 1, "ask"), (10, "Dis-le", 1, "comment"), (10, "Parce", 1, "loop")]

ELEC = (226, 196, 110); GAS = (110, 160, 210); FUEL = (176, 120, 84)

# ---------- personnages ----------
def nadia(d, x, feet, h=400, eyes="dot", mouth="smile", look=0.0, **kw):
    return person(d, x, feet, h, "nadia", eyes, mouth, look, "long", (34, 24, 22), **kw)
def neighbor(d, x, feet, h=360, eyes="happy", mouth="smile", look=0.0, **kw):
    return person(d, x, feet, h, "neighbor", eyes, mouth, look, "short", (110, 96, 84), **kw)
def agent(d, x, feet, h=400, eyes="dot", mouth="smile", look=0.0, **kw):
    return person(d, x, feet, h, "agent", eyes, mouth, look, "short", (30, 24, 22), glasses=True, **kw)

# ---------- décors ----------
def flat(im, tt, dim=0.0, cold=0.0):
    """Séjour de Nadia : mur, fenêtre d'hiver, radiateur, table, lampe."""
    d = ImageDraw.Draw(im)
    wall = tuple(int(v * (1 - 0.25 * cold) + c * 0.25 * cold) for v, c in zip((92, 84, 82), (70, 86, 104)))
    d.rectangle([0, 0, W, FLOOR + 40], fill=wall); d.rectangle([0, FLOOR + 40, W, H], fill=(66, 54, 48))
    for j in range(0, W, 70): d.line([(j, FLOOR + 40), (j - 50, H)], fill=(58, 46, 42), width=3)
    d.rectangle([450, 160, 670, 380], fill=(30, 38, 60), outline=(160, 150, 140), width=10); d.line([(560, 160), (560, 380)], fill=(160, 150, 140), width=6)
    for j in range(12):   # neige
        x = 460 + (j * 47 + tt * 30) % 200; y = 170 + (j * 61 + tt * 60) % 200
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(230, 234, 240))
    d.rounded_rectangle([70, 330, 330, 430], 10, fill=(196, 196, 200))   # radiateur
    for j in range(7): d.line([(96 + j * 34, 340), (96 + j * 34, 420)], fill=(160, 160, 166), width=6)
    d.rounded_rectangle([380, FLOOR - 60, 700, FLOOR - 36], 8, fill=(120, 92, 70)); d.rectangle([400, FLOOR - 36, 416, FLOOR + 40], fill=(96, 72, 56)); d.rectangle([664, FLOOR - 36, 680, FLOOR + 40], fill=(96, 72, 56))
    if dim: im.paste(Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), dim))
    return ImageDraw.Draw(im)

def street(im, tt):
    """Rue d'immeubles, boîtes aux lettres au premier plan."""
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, FLOOR + 40], fill=(64, 72, 92)); d.rectangle([0, FLOOR + 40, W, H], fill=(70, 70, 76))
    for j, (x, h_) in enumerate(((0, 520), (240, 600), (480, 560))):
        d.rectangle([x, 820 - h_, x + 240, 820], fill=(88 + j * 8, 84, 96))
        for i in range(5):
            for k in range(3): d.rectangle([x + 30 + k * 66, 820 - h_ + 40 + i * 90, x + 70 + k * 66, 820 - h_ + 90 + i * 90], fill=(214, 186, 120) if (i + k + j) % 3 == 0 else (52, 58, 78))
    return d

# ---------- objets ----------
def cheque(d, x, y, s=1.0, amount="", rot=0.0, alpha=1.0):
    """Chèque énergie générique dessiné (aucun vrai modèle reproduit)."""
    w, h = 420 * s, 200 * s
    pts = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    c, sn = math.cos(rot), math.sin(rot)
    P_ = [(x + px * c - py * sn, y + px * sn + py * c) for px, py in pts]
    d.polygon([(px + 8, py + 10) for px, py in P_], fill=(0, 0, 0))
    d.polygon(P_, fill=(236, 230, 206))
    top = [P_[0], P_[1], (P_[1][0] - 0 * s + (P_[2][0] - P_[1][0]) * 0.28, P_[1][1] + (P_[2][1] - P_[1][1]) * 0.28), (P_[0][0] + (P_[3][0] - P_[0][0]) * 0.28, P_[0][1] + (P_[3][1] - P_[0][1]) * 0.28)]
    d.polygon(top, fill=(70, 120, 110))
    d.text((x - h * 0.36 * sn, y - h * 0.36 * c), "CHÈQUE ÉNERGIE", font=font(int(30 * s)), fill=WHITE, anchor="mm")
    if amount: d.text((x + h * 0.12 * sn, y + h * 0.12 * c), amount, font=font(int(62 * s)), fill=INK, anchor="mm")

def bulb(d, cx, cy, s=1.0, col=ELEC):
    d.ellipse([cx - 50 * s, cy - 70 * s, cx + 50 * s, cy + 30 * s], fill=col)
    d.rectangle([cx - 24 * s, cy + 24 * s, cx + 24 * s, cy + 60 * s], fill=(150, 150, 160))
    for j in range(3): d.line([(cx - 24 * s, cy + (32 + j * 10) * s), (cx + 24 * s, cy + (32 + j * 10) * s)], fill=(110, 110, 120), width=max(2, int(3 * s)))

def flame(d, cx, cy, s=1.0, col=GAS, tt=0.0):
    f = 1 + 0.06 * math.sin(tt * 14)
    d.polygon([(cx, cy - 90 * s * f), (cx + 50 * s, cy - 10 * s), (cx + 40 * s, cy + 40 * s), (cx, cy + 60 * s), (cx - 40 * s, cy + 40 * s), (cx - 50 * s, cy - 10 * s)], fill=col)
    d.polygon([(cx, cy - 30 * s * f), (cx + 22 * s, cy + 14 * s), (cx, cy + 44 * s), (cx - 22 * s, cy + 14 * s)], fill=(200, 226, 246))

def drop(d, cx, cy, s=1.0, col=FUEL):
    d.polygon([(cx, cy - 80 * s), (cx + 46 * s, cy + 6 * s), (cx - 46 * s, cy + 6 * s)], fill=col)
    d.ellipse([cx - 50 * s, cy - 40 * s, cx + 50 * s, cy + 60 * s], fill=col)

def bill(d, x, y, s=1.0, title="ÉLECTRICITÉ", amount="", col=ELEC):
    x0, y0, x1, y1 = notice(d, x, y, s, "FACTURE", title, col)
    if amount: d.text((x, y1 - 50 * s), amount, font=font(int(40 * s)), fill=RECRED, anchor="mm")
    return x0, y0, x1, y1

def smoke(d, cx, cy, lt, n=6, col=(150, 150, 160)):
    for j in range(n):
        a = (lt * 0.9 + j / n) % 1.0
        r = 20 + 60 * a; x = cx + 40 * math.sin(j * 2.1 + lt * 2) ; y = cy - 260 * a
        d.ellipse([x - r, y - r, x + r, y + r], outline=col, width=max(2, int(8 * (1 - a))))

def laptop(d, x, y, s=1.0, screen=(238, 238, 244)):
    w, h = 420 * s, 270 * s
    d.rounded_rectangle([x - w / 2, y - h, x + w / 2, y], int(14 * s), fill=(40, 40, 48))
    d.rectangle([x - w / 2 + 14 * s, y - h + 14 * s, x + w / 2 - 14 * s, y - 14 * s], fill=screen)
    d.polygon([(x - w / 2 - 40 * s, y + 30 * s), (x + w / 2 + 40 * s, y + 30 * s), (x + w / 2, y), (x - w / 2, y)], fill=(70, 70, 80))
    return (x - w / 2 + 14 * s, y - h + 14 * s, x + w / 2 - 14 * s, y - 14 * s)

def url_bar(d, x0, y0, x1, txt, ok=True):
    d.rectangle([x0, y0, x1, y0 + 46], fill=(214, 214, 222))
    d.rounded_rectangle([x0 + 12, y0 + 8, x1 - 12, y0 + 38], 14, fill=WHITE)
    d.ellipse([x0 + 22, y0 + 15, x0 + 38, y0 + 31], fill=MINT if ok else RECRED)
    d.text((x0 + 48, y0 + 23), txt, font=font(20), fill=INK, anchor="lm")

def scene_raw(V, name, im, lt, dur, tt, s0):
    s, T = V.sfx, V.T
    d = ImageDraw.Draw(im)
    # ---------- clip 0 ----------
    if name == "hook":   # « Le 31 décembre, une aide qui peut aller jusqu'à 277 euros va s'évaporer. »
        d = night(im, tt, 3, 0.25)
        P.calendar(d, 360, 330, 1.25, "31", "DÉC", ring=(tt - T(0, "décembre")) / 0.6)
        a = tt - T(0, "277"); b = tt - T(0, "s'évaporer")
        for j in range(5):
            up = 0 if b < 0 else 320 * ease((b - j * 0.07) / 0.9)
            k = 1.0 if b < 0 else max(0.0, 1 - (b - j * 0.07) / 1.1)
            if k > 0.05 and a > -0.4: P.banknote(d, 140 + j * 110, 760 - up - 30 * (j % 2), 0.9 * k, "€", (150, 190, 150))
        if b > 0: smoke(d, 360, 760, b); s("wind", T(0, "s'évaporer"))
        E.slam_text(im, "JUSQU'À 277 €", 360, 560, a, 64, GOLD, -4); s("cash", T(0, "277"))
        s("tictac", 0.1)
        im = pulse(im, 0.4 * abs(math.sin(lt * 7)))
        V.hook_sounds(); s("heartbeat", 0.2)
    elif name == "unclaimed":   # « Pas volée. Juste jamais réclamée. » : pas de voleur ; une enveloppe jamais ouverte prend la poussière
        d = night(im, tt, 3, 0.25)
        a = tt - T(0, "volée"); b = tt - T(0, "jamais")
        if b < 0:
            hx, hy, r = person(d, 360, FLOOR + 40, 440, (40, 40, 48), "line", "flat", 0, "short", (20, 20, 24))
            d.rectangle([hx - r * 1.1, hy - r * 0.35, hx + r * 1.1, hy + r * 0.05], fill=(20, 20, 24))   # masque de voleur
            if a > 0.15: E.cross(d, 360, hy + 120, 260, (a - 0.15) / 0.3); s("scratch", T(0, "volée") + 0.15)
            tag(im, "PAS VOLÉE", 360, 190, a, WHITE, INK, 46, -3); s("pop", T(0, "volée"))
        else:
            k = back(b / 0.3)
            if k > 0.1:
                envelope(d, 360, 560, 2.0 * min(1.05, k), "CHÈQUE")
                for j in range(14): d.ellipse([200 + (j * 53) % 320, 430 + (j * 37) % 240 - 2, 204 + (j * 53) % 320, 434 + (j * 37) % 240], fill=(170, 160, 140))
                d.line([(120, 400), (240, 470)], fill=(180, 180, 190), width=2); d.line([(120, 440), (240, 470)], fill=(180, 180, 190), width=2); d.line([(160, 400), (240, 470)], fill=(180, 180, 190), width=2)
            E.slam_text(im, "JAMAIS RÉCLAMÉE", 360, 250, b, 54, CORAL, -3); s("slam", T(0, "jamais"))
    # ---------- clip 1 ----------
    elif name == "cheque":   # « C'est le chèque énergie. Entre 48 et 277 euros par an, »
        d = flat(im, tt)
        k = back(lt / 0.35)
        a = tt - T(1, "48"); b = tt - T(1, "277")
        amt = ""
        if a > 0: amt = "48 €"
        if b > 0: amt = f"{round(48 + (277 - 48) * min(1.0, ease(b / 0.6)))} €"
        if k > 0.1: cheque(d, 360, 560, 1.35 * min(1.05, k), amt, -0.05)
        s("whoosh", s0); s("pop", s0 + 0.2)
        tag(im, "LE CHÈQUE ÉNERGIE", 360, 190, lt - 0.05, GOLD, INK, 46, -3)
        if a > 0: tag(im, "DE 48 À 277 € PAR AN", 360, 820, a, WHITE, INK, 38, 2); s("counter", T(1, "277"))
    elif name == "scale":   # « selon tes revenus et la taille de ton foyer, pour payer ton électricité, ton gaz ou ton fioul. »
        d = flat(im, tt, 0.15)
        a = tt - T(1, "revenus"); b = tt - T(1, "foyer"); c = tt - T(1, "payer")
        if c < 0:
            if a > 0:
                notice(d, 220, 540, 0.95 * min(1.0, back(a / 0.3)), "REVENUS", "AVIS D'IMPÔT", CAFB); s("pop", T(1, "revenus"))
            if b > 0:
                for j in range(3): person(d, 450 + j * 95, FLOOR + 40, 300 - 50 * (j == 2), ("nadia", "blue", "green")[j], "happy", "smile", 0, "short", (40, 30, 26))
                s("pop", T(1, "foyer"))
            tag(im, "SELON TES REVENUS", 360, 190, a, WHITE, INK, 38, -3)
            tag(im, "ET TON FOYER", 360, 270, b, ICE, INK, 38, 2)
        else:
            for j, (w, fn, col, lab) in enumerate((("électricité", bulb, ELEC, "ÉLECTRICITÉ"), ("gaz", flame, GAS, "GAZ"), ("fioul", drop, FUEL, "FIOUL"))):
                e = tt - T(1, w)
                if e < 0: continue
                k = back(e / 0.3); cx = 140 + j * 220
                if k > 0.1:
                    d.rounded_rectangle([cx - 95 * k, 560 - 120 * k, cx + 95 * k, 560 + 130 * k], int(22 * k), fill=(40, 44, 58))
                    if fn is flame: fn(d, cx, 540, 1.1 * k, col, tt)
                    else: fn(d, cx, 540, 1.1 * k, col)
                    d.text((cx, 650), lab if k > 0.8 else "", font=font(24), fill=WHITE, anchor="mm")
                s("pop", T(1, w), key=("en", j))
            tag(im, "POUR PAYER", 360, 250, c, GOLD, INK, 44, -3)
    # ---------- clip 2 ----------
    elif name == "nadia":   # « Voici Nadia. En avril, ses voisins l'ont reçu dans leur boîte aux lettres. »
        d = street(im, tt)
        a = tt - T(2, "avril"); b = tt - T(2, "voisins")
        R9.mailbox(d, 470, FLOOR + 60, "VOISIN", (90, 100, 120)); R9.mailbox(d, 650, FLOOR + 60, "VOISINE", (90, 100, 120))
        if b > 0:
            neighbor(d, 470, FLOOR + 180, 330, "happy", "smile", 0)
            for j, x in enumerate((470, 650)):
                e = b - j * 0.25
                if e > 0: envelope(d, x, FLOOR - 330 - 90 * ease(e / 0.4), 0.7, "CHÈQUE"); s("ding", T(2, "voisins") + j * 0.25, key=("mb", j))
        nadia(d, 170, FLOOR + 160, 470, "dot", "smile", 0.5)
        tag(im, "NADIA", 170, 200, lt - 0.1, GOLD, INK, 46, -3); s("pop", s0 + 0.1)
        if a > 0: P.calendar(d, 560, 230, 0.6, "", "AVRIL"); s("ui_tick", T(2, "avril"))
    elif name == "nothing":   # « Elle, rien. Alors elle se dit : c'est que j'y ai pas droit. »
        d = street(im, tt)
        R9.mailbox(d, 470, FLOOR + 60, "NADIA", (110, 90, 100))
        a = tt - T(2, "rien"); b = tt - T(2, "dit")
        if a > 0:   # la boîte s'ouvre : vide
            d.rounded_rectangle([380, FLOOR - 260, 560, FLOOR - 140], 14, fill=(20, 20, 26))
            for j in range(3): d.line([(400 + j * 60, FLOOR - 160 - 10 * math.sin(lt * 3 + j)), (430 + j * 60, FLOOR - 170)], fill=(70, 70, 80), width=3)
            s("plop", T(2, "rien"))
        hx, hy, r = nadia(d, 200, FLOOR + 160, 470, "line" if b > 0 else "dot", "flat", 0.5)
        tag(im, "RIEN", 470, 200, a, (150, 150, 170), INK, 50, 3)
        if b > 0: bubble(im, "j'y ai pas droit…", 330, 320, b, 34, "left"); s("fly", T(2, "dit"))
    # ---------- clip 3 ----------
    elif name == "error":   # « Erreur. Rien reçu, ça ne veut pas dire pas droit. »
        d = night(im, tt, 5, 0.2)
        E.slam_text(im, "ERREUR", 360, 220, lt - 0.02, 84, RECRED, -4); s("buzzer", s0); s("slam", s0)
        a = tt - T(3, "Rien")
        if a > 0:
            tag(im, "RIEN REÇU", 360, 470, a, WHITE, INK, 48, -3)
            k = back((a - 0.4) / 0.3)
            if k > 0.1:
                for dy in (-22, 22): d.rounded_rectangle([360 - 70 * k, 590 + dy - 10, 360 + 70 * k, 590 + dy + 10], 5, fill=GOLD)
                d.line([(360 + 30 * k, 520), (360 - 30 * k, 660)], fill=GOLD, width=12)
            tag(im, "PAS DROIT", 360, 720, tt - T(3, "droit"), CORAL, WHITE, 48, 3); s("stamp", T(3, "droit"))
    elif name == "files":   # « Le chèque arrive tout seul seulement chez les foyers que l'État a repérés dans ses fichiers. »
        d = night(im, tt, 5, 0.2)
        P.building(d, 200, FLOOR + 40, 320, 340, "ÉTAT", True)
        a = tt - T(3, "repérés"); b = tt - T(3, "fichiers")
        for j in range(3):   # trois maisons : deux repérées, une oubliée
            cx = 470 + (j % 2) * 150; cy = 380 + j * 170
            house_icon(d, cx, cy, 0.8, GOLD if j < 2 else (130, 130, 140))
            if a > 0 and j < 2:
                P.checkbox(d, cx + 80, cy - 50, 22, (a - j * 0.2) / 0.3); s("ding", T(3, "repérés") + j * 0.2, key=("rp", j))
                if a > 0.3 + j * 0.2: envelope(d, cx - 70, cy + 40, 0.4)
        if b > 0:
            for j in range(4): d.rounded_rectangle([90 + j * 30, 300 - j * 20, 250 + j * 30, 400 - j * 20], 8, fill=PAPER, outline=(160, 160, 170), width=2)
            s("type", T(3, "fichiers"))
        tag(im, "TOUT SEUL…", 360, 180, tt - T(3, "seul"), WHITE, INK, 40, -3)
        tag(im, "SI L'ÉTAT T'A REPÉRÉ", 360, 860, a, GOLD, INK, 36, 2)
    elif name == "others":   # « Les autres doivent le demander eux-mêmes. » : la maison oubliée lève la main
        d = night(im, tt, 5, 0.2)
        house_icon(d, 200, 560, 1.0, (130, 130, 140))
        hx, hy, r = nadia(d, 480, FLOOR + 40, 440, "dot", "smile", -0.3)
        a = tt - T(3, "demander")
        if a > 0:
            d.line([(hx + r * 1.2, hy + r * 2.2), (hx + r * 1.6, hy - r * 0.6)], fill=R9.SUITS["nadia"], width=int(r * 0.5))
            hand(d, hx + r * 1.6, hy - r * 0.8, 0.8, R9.SKINS["nadia"]); s("pop", T(3, "demander"))
        tag(im, "LES AUTRES", 360, 180, lt - 0.05, WHITE, INK, 44, -3)
        E.slam_text(im, "DOIVENT LE DEMANDER", 360, 290, a, 44, GOLD, -3); s("slam", T(3, "demander"))
    # ---------- clip 4 ----------
    elif name == "trap":   # « Et le piège, c'est la date. Pour 2026, la demande ferme le 31 décembre. »
        d = night(im, tt, 6, 0.25)
        tag(im, "LE PIÈGE", 360, 180, lt - 0.05, CORAL, WHITE, 50, -3); s("sting", s0 + 0.05)
        a = tt - T(4, "date"); b = tt - T(4, "ferme"); c = tt - T(4, "31")
        if a > 0: P.calendar(d, 360, 520, 1.6 * min(1.05, back(a / 0.3)), "31", "DÉC", ring=c / 0.6 if c > 0 else 0); s("pop", T(4, "date"))
        if b > 0:   # le guichet se ferme : rideau qui descend
            k = ease(b / 1.2)
            d.rectangle([120, 760, 600, 760 + 160 * k], fill=(90, 92, 104))
            for j in range(int(8 * k)): d.line([(120, 770 + j * 20), (600, 770 + j * 20)], fill=(70, 72, 84), width=4)
            s("slide_down", T(4, "ferme"))
        tag(im, "DEMANDES 2026", 360, 300, tt - T(4, "2026"), WHITE, INK, 36, 2)
        if c > 0: s("tictac", T(4, "31"))
    elif name == "over":   # « Après, c'est fini. Pas de demande, pas d'argent. »
        d = night(im, tt, 6, 0.35)
        d.rectangle([120, 380, 600, 760], fill=(90, 92, 104))
        for j in range(18): d.line([(120, 392 + j * 20), (600, 392 + j * 20)], fill=(70, 72, 84), width=4)
        d.rounded_rectangle([200, 520, 520, 600], 10, fill=RECRED); d.text((360, 560), "FERMÉ", font=font(46), fill=WHITE, anchor="mm")
        E.slam_text(im, "FINI", 360, 220, tt - T(4, "fini"), 90, RECRED, -4); s("cine_hit", T(4, "fini"))
        tag(im, "PAS DE DEMANDE", 360, 840, tt - T(4, "demande", 2), WHITE, INK, 36, -2)
        b = tt - T(4, "d'argent")
        if b > 0: tag(im, "PAS D'ARGENT", 360, 910, b, CORAL, WHITE, 36, 2); s("buzzer", T(4, "d'argent"))
    # ---------- clip 5 ----------
    elif name == "gestures":   # « Alors, trois gestes. Un : va sur chequeenergie point gouv point fr. »
        d = flat(im, tt, 0.1)
        a = tt - T(5, "chequeenergie")
        if a < 0:
            for j in range(3):
                k = back((lt - 0.2 - j * 0.15) / 0.3)
                if k > 0.1:
                    cx = 160 + j * 200; d.ellipse([cx - 70 * k, 520 - 70 * k, cx + 70 * k, 520 + 70 * k], fill=GOLD)
                    d.text((cx, 520), str(j + 1), font=font(int(80 * min(1, k))), fill=INK, anchor="mm")
                s("pop", s0 + 0.2 + j * 0.15, key=("g3", j))
            tag(im, "3 GESTES", 360, 190, lt - 0.05, WHITE, INK, 52, -3)
        else:
            x0, y0, x1, y1 = laptop(d, 360, 720, 1.25)
            url_bar(d, x0, y0, x1, "chequeenergie.gouv.fr"[:int(21 * ease(a / 0.8)) + 1]); s("type", T(5, "chequeenergie"))
            d.text(((x0 + x1) / 2, y0 + 120), "CHÈQUE ÉNERGIE", font=font(34), fill=(70, 120, 110), anchor="mm")
            tag(im, "1 · LE SITE OFFICIEL", 360, 190, a, GOLD, INK, 40, -3)
    elif name == "simu":   # « Le simulateur te dit si tu y as droit. »
        d = flat(im, tt, 0.1)
        x0, y0, x1, y1 = laptop(d, 360, 720, 1.25)
        url_bar(d, x0, y0, x1, "chequeenergie.gouv.fr")
        d.text(((x0 + x1) / 2, y0 + 90), "SIMULATEUR", font=font(30), fill=INK, anchor="mm")
        k = ease(lt / 1.0)
        d.rounded_rectangle([x0 + 40, y0 + 130, x1 - 40, y0 + 160], 12, fill=(214, 214, 222))
        d.rounded_rectangle([x0 + 40, y0 + 130, x0 + 40 + (x1 - x0 - 80) * k, y0 + 160], 12, fill=(70, 120, 110))
        a = tt - T(5, "droit")
        if a > 0: d.text(((x0 + x1) / 2, y0 + 220), "TU Y AS DROIT ?", font=font(34), fill=(40, 120, 90), anchor="mm"); s("ding", T(5, "droit"))
        nadia(d, 620, FLOOR + 200, 380, "dot", "smile", -0.5)
        tag(im, "LE SIMULATEUR", 360, 190, lt - 0.05, WHITE, INK, 44, -3); s("ui_tick", s0 + 0.1)
    elif name == "fake":   # « Uniquement sur ce site : méfie-toi des copies. »
        d = night(im, tt, 7, 0.2)
        x0, y0, x1, y1 = phone_screen(d, 200, 600, 0.75, "VRAI SITE", [("gouv.fr", (40, 120, 90))])
        P.checkbox(d, 200, y1 - 80, 34, (lt - 0.2) / 0.3)
        a = tt - T(5, "méfie-toi")
        x0, y0, x1, y1 = P.phone(d, 520, 600, 0.75, (238, 228, 228))
        d.rectangle([x0, y0 + 10, x1, y0 + 62], fill=RECRED); d.text(((x0 + x1) / 2, y0 + 36), "COPIE", font=font(24), fill=WHITE, anchor="mm")
        d.text(((x0 + x1) / 2, y0 + 120), "PAYEZ 9,99 €", font=font(24), fill=RECRED, anchor="mm")
        if a > 0: E.cross(d, 520, 600, 200, a / 0.3); s("scratch", T(5, "méfie-toi"))
        tag(im, "UNIQUEMENT CE SITE", 360, 190, lt - 0.05, GOLD, INK, 40, -3); s("pop", s0 + 0.05)
        tag(im, "MÉFIE-TOI DES COPIES", 360, 870, a, CORAL, WHITE, 34, 2)
    # ---------- clip 6 ----------
    elif name == "online":   # « Deux : fais ta demande en ligne. »
        d = flat(im, tt, 0.1)
        x0, y0, x1, y1 = laptop(d, 360, 720, 1.25)
        url_bar(d, x0, y0, x1, "chequeenergie.gouv.fr")
        d.text(((x0 + x1) / 2, y0 + 90), "FAIRE MA DEMANDE", font=font(30), fill=INK, anchor="mm")
        for j in range(3): d.rounded_rectangle([x0 + 40, y0 + 130 + j * 50, x1 - 40, y0 + 166 + j * 50], 8, fill=WHITE, outline=(190, 190, 200), width=2)
        a = tt - T(6, "ligne")
        if a > 0:
            for j in range(3):
                c = a - j * 0.2
                if c > 0: d.text((x0 + 56, y0 + 148 + j * 50), "•••••••"[:int(7 * min(1, c / 0.3))], font=font(24), fill=INK, anchor="lm"); s("type", T(6, "ligne") + j * 0.2, key=("ol", j))
        tag(im, "2 · DEMANDE EN LIGNE", 360, 190, lt - 0.05, GOLD, INK, 40, -3); s("pop", s0 + 0.05)
    elif name == "docs":   # « Garde sous la main ton avis d'impôt, pour ton numéro fiscal, et une facture d'énergie récente à ton nom. »
        d = flat(im, tt, 0.15)
        a = tt - T(6, "d'impôt"); b = tt - T(6, "fiscal"); c = tt - T(6, "facture"); e = tt - T(6, "nom")
        if a > 0:
            x0, y0, x1, y1 = notice(d, 210, 560, 1.0 * min(1.0, back(a / 0.3)), "IMPÔTS", "AVIS D'IMPÔT", CAFB); s("pop", T(6, "d'impôt"))
            if b > 0:
                d.rounded_rectangle([x0 + 20, y0 + 60, x1 - 20, y0 + 110], 8, outline=GOLD, width=6)
                tag(im, "N° FISCAL", 210, 340, b, GOLD, INK, 30, -3); s("ding", T(6, "fiscal"))
        if c > 0:
            x0, y0, x1, y1 = bill(d, 510, 580, 1.0 * min(1.0, back(c / 0.3)), "ÉNERGIE", "", ELEC); s("pop", T(6, "facture"))
            tag(im, "RÉCENTE", 510, 360, tt - T(6, "récente"), WHITE, INK, 30, 3)
            if e > 0:
                d.rounded_rectangle([x0 + 20, y1 - 80, x1 - 20, y1 - 30], 8, fill=WHITE, outline=MINT, width=5)
                d.text(((x0 + x1) / 2, y1 - 55), "NADIA", font=font(24), fill=INK, anchor="mm"); s("ding", T(6, "nom"))
        tag(im, "GARDE SOUS LA MAIN", 360, 190, lt - 0.05, WHITE, INK, 40, -3)
    # ---------- clip 7 ----------
    elif name == "call":   # « Trois : pas d'internet ? Appelle le 0 805 204 805. C'est gratuit. »
        d = flat(im, tt, 0.15)
        a = tt - T(7, "d'internet"); b = tt - T(7, "zéro"); c = tt - T(7, "gratuit")
        if a > 0 and b < 0:
            laptop(d, 360, 720, 1.0, (30, 30, 36)); E.cross(d, 360, 590, 200, a / 0.3); s("scratch", T(7, "d'internet"))
        if b > 0:
            x0, y0, x1, y1 = P.phone(d, 300, 640, 0.9, (238, 238, 244))
            num = "0 805 204 805"; n = int(len(num) * min(1, b / 2.6)) if c < 0 else len(num)
            d.text(((x0 + x1) / 2, y0 + 120), num[:n], font=font(34), fill=INK, anchor="mm")
            d.ellipse([(x0 + x1) / 2 - 50, y1 - 140, (x0 + x1) / 2 + 50, y1 - 40], fill=MINT)
            d.text(((x0 + x1) / 2, y1 - 90), "APPEL", font=font(24), fill=WHITE, anchor="mm")
            s("click", T(7, "zéro")); s("ring", T(7, "zéro") + 0.4)
            agent(d, 590, FLOOR + 120, 380, "dot", "smile", -0.6)
        tag(im, "3 · PAS D'INTERNET ?", 360, 190, lt - 0.05, GOLD, INK, 40, -3); s("pop", s0 + 0.05)
        if c > 0: E.slam_text(im, "GRATUIT", 360, 300, c, 64, MINT, -3); s("stamp", T(7, "gratuit"))
    # ---------- clip 8 ----------
    elif name == "done":   # « Nadia fait sa demande ce soir-là. Ce chèque, elle va s'en servir pour payer sa prochaine facture d'électricité. »
        d = flat(im, tt, 0.05)
        a = tt - T(8, "chèque"); b = tt - T(8, "facture")
        if a < 0:
            x0, y0, x1, y1 = laptop(d, 470, 720, 0.9)
            url_bar(d, x0, y0, x1, "chequeenergie.gouv.fr")
            k = ease((lt - 0.2) / 0.8)
            d.text(((x0 + x1) / 2, y0 + 120), "DEMANDE ENVOYÉE" if k >= 1 else "ENVOI…", font=font(24), fill=(40, 120, 90), anchor="mm")
            if k >= 1: s("ding", s0 + 1.0)
            nadia(d, 170, FLOOR + 160, 440, "happy" if k >= 1 else "dot", "smile", 0.5)
            tag(im, "CE SOIR-LÀ", 360, 190, lt - 0.05, WHITE, INK, 44, -3); s("click", s0 + 0.2)
        else:
            nadia(d, 170, FLOOR + 160, 440, "happy", "smile", 0.5)
            k = ease(a / 0.5)
            bill(d, 520, 560, 1.0, "ÉLECTRICITÉ", "", ELEC)
            cheque(d, 520 - 200 * (1 - k), 560 + 120 * (1 - k), 0.7, "", -0.2 * (1 - k)); s("whoosh", T(8, "chèque"))
            if b > 0: P.checkbox(d, 610, 420, 34, (b - 0.3) / 0.3); s("ding", T(8, "facture") + 0.3)
            tag(im, "FACTURE PAYÉE AVEC", 360, 190, a, MINT, WHITE, 38, -3)
    # ---------- clip 9 ----------
    elif name == "heavy":   # « Et si ta facture est déjà trop lourde ? » : la facture écrase la table
        d = flat(im, tt, 0.25, cold=1.0)
        k = back(lt / 0.35); sq = 1 + 0.06 * math.sin(lt * 9) * max(0, 1 - lt)
        bill(d, 500, 520, 1.3 * min(1.05, k) * sq, "ÉLECTRICITÉ", "À PAYER", ELEC); s("hit", s0 + 0.2); s("boom", s0 + 0.25)
        nadia(d, 170, FLOOR + 160, 440, "wide", "o", 0.5, sweat=True)
        tag(im, "TROP LOURDE ?", 360, 190, tt - T(9, "lourde"), CORAL, WHITE, 46, -3)
    elif name == "ccas":   # « Va au CCAS de ta mairie. »
        d = night(im, tt, 8, 0.1)
        P.building(d, 470, FLOOR + 30, 400, 360, "MAIRIE · CCAS", True)
        nadia(d, 150, FLOOR + 60, 420, "dot", "smile", 0.6); s("step", s0 + 0.2)
        tag(im, "LE CCAS DE TA MAIRIE", 360, 180, tt - T(9, "CCAS"), GOLD, INK, 40, -3); s("ding", T(9, "CCAS"))
    elif name == "fsl":   # « le Fonds de solidarité logement, qui peut payer une partie de tes factures d'énergie. »
        d = cabinet(im, tt)
        agent(d, 580, FLOOR + 40, 400, "dot", "smile", -0.6)
        nadia(d, 150, FLOOR + 40, 400, "dot", "smile", 0.6)
        notice(d, 360, 470, 0.85, "DOSSIER", "FSL", (70, 120, 110)); s("pop", T(9, "Fonds"))
        tag(im, "FONDS DE SOLIDARITÉ LOGEMENT", 360, 180, lt - 0.05, WHITE, INK, 30, -3)
        a = tt - T(9, "partie")
        if a > 0:
            bx0, by0, bx1, by1 = 220, 720, 500, 800
            d.rounded_rectangle([bx0, by0, bx1, by1], 14, fill=(60, 62, 80))
            d.rounded_rectangle([bx0, by0, bx0 + (bx1 - bx0) * 0.6 * ease(a / 0.6), by1], 14, fill=MINT); s("slide_up", T(9, "partie"))
            tag(im, "UNE PARTIE DE TES FACTURES", 360, 880, a, MINT, WHITE, 30, 2)
    # ---------- clip 10 ----------
    elif name == "share":   # « Envoie ça à quelqu'un qui n'a rien reçu cette année. »
        d = night(im, tt, 12, 0, "bricks")
        x0, y0, x1, y1 = P.phone(d, 200, 600, 0.7, (40, 60, 90))
        d.rounded_rectangle([x0 + 14, y0 + 40, x1 - 14, y0 + 110], 16, fill=GOLD); d.text(((x0 + x1) / 2, y0 + 75), "regarde ça", font=font(26), fill=INK, anchor="mm")
        pressed = lt > 0.35
        d.rounded_rectangle([x0 + 30, y1 - 110, x1 - 30, y1 - 40], 30, fill=(120, 120, 130) if pressed else CAFB)
        d.text(((x0 + x1) / 2, y1 - 75), "ENVOYÉ" if pressed else "ENVOYER", font=font(26), fill=WHITE, anchor="mm")
        if pressed: s("click", s0 + 0.35)
        a = tt - T(10, "quelqu'un")
        if a > 0:
            neighbor(d, 560, FLOOR + 40, 400, "line", "flat", -0.5)
            if a < 0.6:
                px = 300 + 200 * ease(a / 0.6); py = 450 - 120 * math.sin(min(1, a / 0.6) * math.pi)
                d.polygon([(px - 30, py + 10), (px + 30, py - 14), (px - 8, py + 24)], fill=WHITE); s("swoosh", T(10, "quelqu'un"))
            else: s("ding", T(10, "quelqu'un") + 0.6)
        E.slam_text(im, "ENVOIE ÇA", 360, 170, lt - 0.02, 72, GOLD, -4); s("slam", s0)
        tag(im, "RIEN REÇU CETTE ANNÉE ?", 360, 880, tt - T(10, "rien"), WHITE, INK, 30, 2)
    elif name == "ask":   # « Et toi, tu l'as reçu, ton chèque énergie ? »
        d = flat(im, tt, 0.1)
        nadia(d, 360, FLOOR + 40, 480, "dot", "smile", 0)
        E.slam_text(im, "ET TOI ?", 360, 180, lt - 0.02, 84, GOLD, -3); s("slam", s0)
        tag(im, "TU L'AS REÇU ?", 360, 290, tt - T(10, "reçu", 2), WHITE, INK, 36, 3); s("pop", T(10, "reçu", 2))
    elif name == "comment":   # « Dis-le en commentaire, et abonne-toi. »
        d = night(im, tt, 12, 0, "bricks")
        nadia(d, 160, FLOOR + 40, 380, "happy", "smile", 0.6)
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
    else:   # loop : « Parce qu'une aide qu'on ne réclame pas, c'est de l'argent qu'on laisse filer. » : retour aux billets qui s'envolent
        d = night(im, tt, 3, 0.25)
        P.calendar(d, 360, 260, 0.9, "31", "DÉC")
        a = tt - T(10, "filer")
        for j in range(5):
            up = 0 if a < 0 else 300 * ease((a - j * 0.07) / 0.8)
            k = 1.0 if a < 0 else max(0.0, 1 - (a - j * 0.07) / 1.0)
            if k > 0.05: P.banknote(d, 140 + j * 110, 760 - up - 30 * (j % 2), 0.9 * k, "€", (150, 190, 150))
        if a > 0: smoke(d, 360, 820, a); s("wind", T(10, "filer"))
        E.slam_text(im, "UNE AIDE NON RÉCLAMÉE", 360, 440, lt - 0.02, 40, WHITE, -3); s("slam", s0); s("riser", s0)
        E.slam_text(im, "= DE L'ARGENT PERDU", 360, 520, tt - T(10, "l'argent"), 40, GOLD, -2); s("cine_hit", T(10, "l'argent"))
    return im

def scene(V, name, im, lt, dur, tt, s0):
    return grade(scene_raw(V, name, im, lt, dur, tt, s0))

V = RB.Video("audio_X16", PLAN_DEF, KEYW, scene, hold=HOLD, bpm=88)
V.recut = False
if __name__ == "__main__":
    V.render(sys.argv[1])
