"""EXPLIQUÉ n° 10 au format REC : « Ton enfant majeur vit chez toi : le forfait qui se déduit » (06/12/2026).
Script à haute rétention (D-015). Voix Kev (audio_X14, 11 clips, 1 384 crédits validés). Histoire inventée (Karine et son fils Théo).
Sources : economie.gouv.fr (forfait 4 075 € revenus 2025, plafond 6 855 €), service-public F34931 / F35777, impots.gouv.fr (case 6EL,
enfant non rattaché, l'enfant déclare la somme), Selectra (3 968 € revenus 2023, 4 039 € revenus 2024), LPF art. R*196-1 (réclamation
jusqu'au 31 décembre de la 2e année suivant la mise en recouvrement). 12 082 € x 30 % = 3 624,60 € (exemple, « environ 3 600 € »).
Style : D-016 (une action visible par idée, un plan par phrase, peu de coupes), D-017 (adultes, palette sobre, étalonnage).
Aucune mention à l'image : elles vont dans la légende. Tout est dessiné par code (D-001).
Usage : python3 render_R10.py SORTIE.mp4
"""
import math, sys
from PIL import Image, ImageDraw
from render_R09 import *          # helpers, personnages adultes, palette sobre, étalonnage (D-017)
import render_R09 as R9
grade = R9.grade

KEYW = {"enfant", "dix-huit", "chez", "récupérer", "l'argent", "impôts.", "31", "décembre.", "karine.", "théo", "vingt-trois", "loge,",
        "nourrit.", "rien.", "personne", "déduire.", "pension", "alimentaire", "nature.", "factures.", "forfait", "4", "075", "euros",
        "2025.", "conditions.", "rattaché", "ressources", "seul.", "meilleur", "arrière.", "968", "039", "2023.", "2024.", "attention",
        "limite.", "décembre", "2026.", "perdu.", "messagerie,", "réclamation", "6el,", "même", "somme", "non", "imposable.", "résultat",
        "12", "082", "trois", "30", "600", "moins.", "parent", "toi,", "commentaire,", "abonne-toi.", "compte", "impôts."}
HOLD = {k: 0.25 for k in range(10)}

PLAN_DEF = [(0, None, 1, "hook"), (0, "Tu", 1, "money"), (0, "pour", 1, "deadline"),
            (1, None, 1, "karine"), (1, "Elle", 1, "feeds"), (1, "sur", 1, "nothing"),
            (2, None, 1, "secret"), (2, "C'est", 1, "nature"),
            (3, None, 1, "nofact"), (3, "existe", 1, "forfait"),
            (4, None, 1, "cond1"), (4, "Deux", 2, "cond2"),
            (5, None, 1, "back"), (5, "968", 1, "years"),
            (6, None, 1, "trap"), (6, "Pour", 1, "shred"),
            (7, None, 1, "how"), (7, "réclamation", 1, "form"),
            (8, None, 1, "theo"), (8, "S'il", 1, "zero"),
            (9, None, 1, "result"), (9, "Dans", 1, "tmi"),
            (10, None, 1, "share"), (10, "toi,", 1, "ask"), (10, "Dis-le", 1, "comment"), (10, "Parce", 1, "loop")]

# ---------- personnages ----------
def karine(d, x, feet, h=380, eyes="dot", mouth="smile", look=0.0, **kw):
    return person(d, x, feet, h, "pink", eyes, mouth, look, "long", (70, 44, 34), **kw)
def theo(d, x, feet, h=380, eyes="dot", mouth="smile", look=0.0, **kw):
    return person(d, x, feet, h, "green", eyes, mouth, look, "short", (28, 22, 20), **kw)

# ---------- décors et objets ----------
WALL = (62, 60, 84)
def room(im, tt, lamp=1.0):
    """Chambre de Théo : mur, fenêtre de nuit, posters, lit, bureau (vue de face)."""
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, FLOOR + 40], fill=WALL); d.rectangle([0, FLOOR + 40, W, H], fill=(70, 52, 46))
    for j in range(0, W, 60): d.line([(j, FLOOR + 40), (j - 40, H)], fill=(60, 44, 40), width=3)
    d.rectangle([440, 170, 660, 380], fill=(24, 30, 54), outline=(150, 140, 130), width=10); d.line([(550, 170), (550, 380)], fill=(150, 140, 130), width=6)
    for j in range(7): d.ellipse([460 + (j * 37) % 190, 190 + (j * 53) % 170, 464 + (j * 37) % 190, 194 + (j * 53) % 170], fill=(230, 230, 240))
    for (x, y, w, h, c) in ((70, 190, 120, 160, (150, 90, 80)), (220, 230, 100, 130, (90, 120, 140))):
        d.rectangle([x, y, x + w, y + h], fill=c); d.rectangle([x + 12, y + 12, x + w - 12, y + h - 50], fill=tuple(int(v * 0.7) for v in c))
    d.rounded_rectangle([60, FLOOR - 80, 470, FLOOR + 60], 16, fill=(110, 80, 60))           # lit
    d.rounded_rectangle([70, FLOOR - 130, 470, FLOOR - 40], 20, fill=(70, 96, 130))
    d.rounded_rectangle([80, FLOOR - 170, 200, FLOOR - 110], 20, fill=(225, 220, 210))
    d.rectangle([540, FLOOR - 120, W, FLOOR - 100], fill=(110, 80, 60)); d.rectangle([560, FLOOR - 100, 580, FLOOR + 40], fill=(90, 64, 48))   # bureau
    return d

def notice(d, x, y, s=1.0, title="IMPÔTS", body="AVIS D'IMPÔT", col=CAFB):
    """Document fiscal générique dessiné (aucun vrai formulaire reproduit)."""
    w, h = 250 * s, 330 * s
    d.rounded_rectangle([x - w / 2 + 8, y - h / 2 + 10, x + w / 2 + 8, y + h / 2 + 10], int(12 * s), fill=(0, 0, 0))
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], int(12 * s), fill=PAPER)
    d.rectangle([x - w / 2, y - h / 2, x + w / 2, y - h / 2 + 50 * s], fill=col)
    d.text((x, y - h / 2 + 25 * s), title, font=font(int(26 * s)), fill=WHITE, anchor="mm")
    d.text((x, y - h / 2 + 84 * s), body, font=font(int(22 * s)), fill=INK, anchor="mm")
    for j in range(5): d.line([(x - w / 2 + 22 * s, y - h / 2 + (126 + j * 28) * s), (x + w / 2 - (40 + 25 * (j % 2)) * s, y - h / 2 + (126 + j * 28) * s)], fill=(190, 190, 200), width=max(2, int(5 * s)))
    return (x - w / 2, y - h / 2, x + w / 2, y + h / 2)

def decl(d, x, y, s, owner, case_txt="6EL", value="", col=CAFB, label=None):
    """Déclaration de revenus dessinée, avec une case mise en avant."""
    x0, y0, x1, y1 = notice(d, x, y, s, "DÉCLARATION", owner, col)
    bx0, by0, bx1, by1 = x0 + 24 * s, y1 - 100 * s, x1 - 24 * s, y1 - 30 * s
    d.rounded_rectangle([bx0, by0, bx1, by1], int(8 * s), fill=WHITE, outline=INK, width=max(2, int(3 * s)))
    d.text((bx0 + 14 * s, (by0 + by1) / 2), label or ("CASE " + case_txt), font=font(int(20 * s)), fill=INK, anchor="lm")
    if value: d.text((bx1 - 14 * s, (by0 + by1) / 2), value, font=font(int(24 * s)), fill=(40, 120, 90), anchor="rm")
    return (bx0, by0, bx1, by1)

def house_icon(d, cx, cy, s=1.0, col=GOLD):
    d.polygon([(cx - 80 * s, cy - 10 * s), (cx, cy - 80 * s), (cx + 80 * s, cy - 10 * s)], fill=col)
    d.rectangle([cx - 60 * s, cy - 10 * s, cx + 60 * s, cy + 70 * s], fill=col); d.rectangle([cx - 18 * s, cy + 20 * s, cx + 18 * s, cy + 70 * s], fill=INK)

def plate_icon(d, cx, cy, s=1.0):
    d.ellipse([cx - 90 * s, cy - 40 * s, cx + 90 * s, cy + 40 * s], fill=(236, 232, 224), outline=(180, 176, 168), width=4)
    d.ellipse([cx - 50 * s, cy - 22 * s, cx + 50 * s, cy + 22 * s], fill=(214, 150, 90))
    d.ellipse([cx - 20 * s, cy - 30 * s, cx + 30 * s, cy - 2 * s], fill=(120, 160, 90))
    d.rectangle([cx - 130 * s, cy - 50 * s, cx - 118 * s, cy + 40 * s], fill=GREY); d.rectangle([cx + 118 * s, cy - 50 * s, cx + 130 * s, cy + 40 * s], fill=GREY)

def receipt(d, x, y, s=1.0, rot=0):
    w, h = 110 * s, 170 * s; x += rot
    d.polygon([(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2)] + [(x + w / 2 - j * w / 6, y + h / 2 - (8 * s if j % 2 else 0)) for j in range(7)] + [(x - w / 2, y + h / 2)], fill=PAPER)
    for j in range(5): d.line([(x - w / 2 + 12 * s, y - h / 2 + (24 + j * 24) * s), (x + w / 2 - 14 * s, y - h / 2 + (24 + j * 24) * s)], fill=(190, 190, 200), width=max(2, int(4 * s)))

def drawer_cab(d, x, y, n=3, s=1.0):
    w, dh = 300 * s, 120 * s
    d.rounded_rectangle([x - w / 2, y, x + w / 2, y + n * dh + 20 * s], int(12 * s), fill=(84, 96, 106))
    return [(x - w / 2 + 14 * s, y + 10 * s + j * dh, x + w / 2 - 14 * s, y + (j + 1) * dh) for j in range(n)]

def shredder(d, x, base, s=1.0):
    d.rounded_rectangle([x - 110 * s, base - 200 * s, x + 110 * s, base], int(14 * s), fill=(60, 60, 68))
    d.rectangle([x - 120 * s, base - 230 * s, x + 120 * s, base - 196 * s], fill=(40, 40, 46)); d.rectangle([x - 90 * s, base - 218 * s, x + 90 * s, base - 208 * s], fill=(10, 10, 12))

def phone_screen(d, x, y, s, header, rows, hl=None):
    x0, y0, x1, y1 = P.phone(d, x, y, s, (238, 238, 244))
    d.rectangle([x0, y0 + 10, x1, y0 + 70 * s], fill=CAFB); d.text(((x0 + x1) / 2, y0 + 10 + 30 * s), header, font=font(int(30 * s)), fill=WHITE, anchor="mm")
    for j, (txt, col) in enumerate(rows):
        yy = y0 + (120 + j * 78) * s
        d.rounded_rectangle([x0 + 18, yy - 30 * s, x1 - 18, yy + 30 * s], int(12 * s), fill=(255, 236, 170) if hl == j else WHITE, outline=(200, 200, 210), width=2)
        d.text(((x0 + x1) / 2, yy), txt, font=font(int(28 * s)), fill=col, anchor="mm")
    return x0, y0, x1, y1

def scene_raw(V, name, im, lt, dur, tt, s0):
    s, T = V.sfx, V.T
    d = ImageDraw.Draw(im)
    # ---------- clip 0 : hook ----------
    if name == "hook":   # « Ton enfant de plus de 18 ans vit encore chez toi ? » : Théo adulte assis sur son lit d'ado
        d = room(im, tt)
        theo(d, 300, FLOOR + 10, 420, "dot", "smile", 0.4)
        x0, y0, x1, y1 = P.phone(d, 400, 600, 0.16, (60, 80, 120))
        E.slam_text(im, "TON ENFANT DE +18 ANS", 360, 150, lt + 0.09, 42, WHITE, -3)
        E.slam_text(im, "VIT ENCORE CHEZ TOI ?", 360, 240, tt - T(0, "vit"), 44, GOLD, -3); s("slam", T(0, "vit"))
        im = pulse(im, 0.4 * abs(math.sin(lt * 6)), (200, 160, 80))
        V.hook_sounds(); s("riser", 0.3)
    elif name == "money":   # « récupérer de l'argent sur tes impôts » : des billets sortent de l'avis d'impôt vers la main
        d = night(im, tt, 2, 0.2)
        notice(d, 250, 520, 1.3, "IMPÔTS", "TON IMPÔT")
        a = tt - T(0, "récupérer")
        hand(d, 560, 820, 1.3)
        if a > 0:
            for j in range(4):
                b = a - j * 0.18
                if b < 0: continue
                k = ease(min(1, b / 0.5)); P.banknote(d, 250 + 300 * k, 520 + 220 * k - 140 * math.sin(k * math.pi), 1.1, "€", (120, 190, 140), -10 + 20 * k)
                s("cash" if j == 0 else "swoosh", T(0, "récupérer") + j * 0.18, key=("mb", j))
        tag(im, "RÉCUPÈRE DE L'ARGENT", 360, 200, a, MINT, WHITE, 40, -3)
    elif name == "deadline":   # « pour une des années, ça se joue avant le 31 décembre » : calendrier géant, chrono
        d = night(im, tt, 3, 0.2)
        k = back(lt / 0.3)
        if k > 0.1: P.calendar(d, 340, 540, 1.8 * min(1.05, k), "31", "DÉCEMBRE")
        P.clock(d, 590, 360, 70, 9 + lt * 10)
        if int(lt * 3) != int((lt - 1 / 30) * 3): s("tictac", tt)
        tag(im, "POUR UNE DES ANNÉES", 360, 200, lt - 0.05, WHITE, INK, 38, -3); s("pop", s0 + 0.05)
        tag(im, "AVANT LE 31 DÉCEMBRE", 360, 870, tt - T(0, "avant"), RECRED, WHITE, 40, 2); s("hit", T(0, "avant")); s("heartbeat", T(0, "avant"))
    # ---------- clip 1 : l'histoire ----------
    elif name == "karine":   # « Voici Karine. Son fils Théo a 23 ans. »
        d = night(im, tt, 4, 0, "bricks")
        g = E.spot_layer(220, 120, 420, 0.45 * ease(lt / 0.3)); im.paste(g, (0, 0), g); d = ImageDraw.Draw(im)
        karine(d, 220, FLOOR + 20, 420, "happy", "smile", 0.4)
        tag(im, "KARINE", 220, 200, lt - 0.1, GOLD, INK, 46, -3); s("pop", s0 + 0.1)
        a = tt - T(1, "fils")
        if a > 0:
            k = ease(a / 0.35); theo(d, 520 + 200 * (1 - k), FLOOR + 20, 430, "dot", "smile", -0.4); s("whoosh", T(1, "fils"))
            tag(im, "THÉO, 23 ANS", 520, 290, tt - T(1, "Théo"), MINT, WHITE, 40, 3); s("pop", T(1, "Théo"))
    elif name == "feeds":   # « Elle le loge, elle le nourrit. » : toit au-dessus de Théo, puis assiette posée devant lui
        d = night(im, tt, 5, 0.1, "cafe")
        karine(d, 170, FLOOR + 20, 400, "happy", "smile", 0.5)
        hx, hy, r = theo(d, 480, FLOOR + 20, 400, "happy", "smile", -0.4)
        a = tt - T(1, "loge")
        if a > 0:
            k = back(a / 0.3); house_icon(d, 480, 300, 1.2 * min(1.05, k)) if k > 0.1 else None
            tag(im, "ELLE LE LOGE", 480, 160, a, GOLD, INK, 38, -3); s("pop", T(1, "loge"))
        b = tt - T(1, "nourrit")
        if b > 0:
            k = ease(b / 0.35); plate_icon(d, 480, 760 - 30 * (1 - k), 1.0)
            tag(im, "ET LE NOURRIT", 300, 870, b, MINT, WHITE, 38, 2); s("plop", T(1, "nourrit"))
    elif name == "nothing":   # « Et sur sa déclaration d'impôts, elle ne met rien. » : case vide, tampon RIEN
        d = night(im, tt, 6, 0.2)
        decl(d, 400, 600, 1.7, "KARINE")
        karine(d, 110, FLOOR + 60, 320, "dot", "flat", 0.6)
        a = tt - T(1, "rien")
        if a > 0: E.slam_text(im, "RIEN", 400, 790, a, 70, RECRED, -8); s("stamp", T(1, "rien")); s("buzzer", T(1, "rien") + 0.05)
        tag(im, "SUR SA DÉCLARATION", 360, 200, lt - 0.05, WHITE, INK, 38, -3)
    # ---------- clip 2 ----------
    elif name == "secret":   # « personne ne lui a dit : loger et nourrir… ça peut se déduire »
        d = night(im, tt, 7, 0.1)
        a = tt - T(2, "loger"); b = tt - T(2, "déduire")
        if a < 0:
            karine(d, 360, FLOOR + 20, 460, "dot", "o", 0)
            tag(im, "PERSONNE NE LUI A DIT", 360, 200, lt - 0.05, WHITE, INK, 38, -3); s("shimmer", s0 + 0.1)
        else:
            k = back(a / 0.3)
            if k > 0.1: house_icon(d, 200, 470, 1.1 * min(1.05, k)); plate_icon(d, 200, 700, 0.9 * min(1.05, k))
            s("pop", T(2, "loger")); s("plop", T(2, "nourrir"))
            notice(d, 520, 600, 1.1, "IMPÔTS", "TON REVENU")
            if b > 0:
                k2 = ease(b / 0.4)
                d.line([(300, 580), (300 + 80 * k2, 580)], fill=WHITE, width=12)
                E.slam_text(im, "DÉDUCTIBLE", 500, 600, b, 40, MINT, -8); s("stamp", T(2, "déduire")); s("ding", T(2, "déduire") + 0.1)
            tag(im, "LOGER + NOURRIR", 360, 200, a, GOLD, INK, 42, -3)
    elif name == "nature":   # « C'est une pension alimentaire en nature. » : étiquette posée sur le toit et l'assiette
        d = night(im, tt, 7, 0.1, "gallery")
        k = back(lt / 0.35)
        if k > 0.1:
            d.rounded_rectangle([110, 380, 610, 860], 30, outline=GOLD, width=10)
            house_icon(d, 250, 590, 1.0); plate_icon(d, 470, 620, 0.9)
        tag(im, "PENSION ALIMENTAIRE", 360, 250, lt - 0.05, WHITE, INK, 40, -2); s("sting", s0 + 0.05)
        tag(im, "EN NATURE", 360, 790, tt - T(2, "nature"), GOLD, INK, 50, 3); s("hit", T(2, "nature"))
    # ---------- clip 3 ----------
    elif name == "nofact":   # « Et pas besoin de factures. » : pile de tickets qui s'envole, barrée
        d = night(im, tt, 8, 0.2)
        for j in range(5): receipt(d, 220 + j * 70, 600 - j * 30 - 60 * ease((lt - 0.4) / 0.6) * j, 1.5, 8 * math.sin(j))
        E.cross(d, 360, 580, 220, (lt - 0.3) / 0.3); s("scratch", s0 + 0.3)
        tag(im, "PAS BESOIN DE FACTURES", 360, 200, lt - 0.05, WHITE, INK, 38, -3)
    elif name == "forfait":   # « Il existe un forfait : 4 075 euros par an, pour les revenus 2025. » : grande étiquette prix
        d = night(im, tt, 8, 0.1, "gallery")
        a = tt - T(3, "4")
        tag(im, "UN FORFAIT", 360, 200, lt - 0.05, GOLD, INK, 46, -3); s("pop", s0 + 0.05)
        if a > 0:
            k = back(a / 0.35)
            if k > 0.1:
                d.polygon([(110, 420), (560, 420), (640, 560), (560, 700), (110, 700)], fill=(236, 226, 196)); d.ellipse([560, 540, 600, 580], fill=WALL)
                d.text((335, 540), "4 075 €", font=font(int(100 * min(1, k))), fill=INK, anchor="mm")
                d.text((335, 640), "PAR AN", font=font(int(40 * min(1, k))), fill=(90, 90, 100), anchor="mm")
            s("cash", T(3, "4")); s("hit", T(3, "4"))
        tag(im, "REVENUS 2025", 360, 820, tt - T(3, "revenus"), MINT, WHITE, 42, 3); s("ding", T(3, "revenus"))
    # ---------- clip 4 ----------
    elif name == "cond1":   # « Deux conditions. Un : Théo n'est pas rattaché à son foyer fiscal. » : deux déclarations séparées
        d = night(im, tt, 9, 0.1)
        tag(im, "2 CONDITIONS", 360, 180, lt - 0.05, GOLD, INK, 46, -3); s("pop", s0 + 0.05)
        a = tt - T(4, "Un")
        if a > 0:
            k = ease(a / 0.5)
            decl(d, 360 - 170 * k, 600, 1.0, "KARINE"); decl(d, 360 + 170 * k, 600, 1.0, "THÉO", col=(80, 120, 100), label="SA PROPRE")
            s("whoosh", T(4, "Un"))
            P.checkbox(d, 360, 830, 34, (tt - T(4, "fiscal")) / 0.3)
            tag(im, "1 · PAS RATTACHÉ", 360, 300, a, WHITE, INK, 38, 2); s("ding", T(4, "fiscal"))
    elif name == "cond2":   # « Deux : il n'a pas assez de ressources pour vivre seul. » : porte « studio » trop chère, portefeuille vide
        d = night(im, tt, 9, 0.15, "bricks")
        d.text((600, 300), "2", font=font(90), fill=GOLD, anchor="mm", stroke_width=5, stroke_fill=INK)
        d.rounded_rectangle([420, 400, 640, FLOOR + 30], 10, fill=(90, 64, 50)); d.ellipse([600, 640, 620, 660], fill=GOLD)
        d.rounded_rectangle([440, 360, 620, 410], 8, fill=PAPER); d.text((530, 385), "VIVRE SEUL", font=font(24), fill=INK, anchor="mm")
        hx, hy, r = theo(d, 200, FLOOR + 30, 420, "line", "flat", 0.6)
        a = tt - T(4, "ressources")
        if a > 0:
            k = back(a / 0.3); wallet(d, 300, 640, 1.6 * min(1.05, k), True) if k > 0.1 else None
            s("fly", T(4, "ressources"))
        P.checkbox(d, 530, 860, 34, (tt - T(4, "seul")) / 0.3); s("ding", T(4, "seul"))
        tag(im, "PAS ASSEZ POUR VIVRE SEUL", 360, 190, lt - 0.05, WHITE, INK, 34, -3)
    # ---------- clip 5 ----------
    elif name == "back":   # « Le meilleur : elle peut revenir en arrière. » : pages de calendrier qui défilent à l'envers
        d = night(im, tt, 10, 0.1)
        years = ["2026", "2025", "2024", "2023"]
        a = tt - T(5, "revenir")
        idx = min(3, int(max(0, a) / 0.22)) if a > 0 else 0
        P.calendar(d, 360, 580, 1.8, years[idx], "ANNÉE")
        if a > 0 and int(a / 0.22) != int((a - 1 / 30) / 0.22) and a < 0.9: s("swoosh", tt)
        E.slam_text(im, "LE MEILLEUR", 360, 190, lt - 0.02, 72, GOLD, -4); s("slam", s0)
        tag(im, "ELLE REVIENT EN ARRIÈRE", 360, 860, a, WHITE, INK, 34, 2)
    elif name == "years":   # 3 968 € pour 2023, 4 039 € pour 2024, 4 075 € pour 2025 : un tiroir s'ouvre par année
        d = night(im, tt, 10, 0.15, "gallery")
        rows = drawer_cab(d, 360, 380, 3, 1.5)
        for j, (yr, val, w) in enumerate((("2023", "3 968 €", "968"), ("2024", "4 039 €", "039"), ("2025", "4 075 €", "075"))):
            x0, y0, x1, y1 = rows[j]
            a = tt - T(5, w)
            op = 40 * ease(a / 0.25) if a > 0 else 0
            d.rounded_rectangle([x0 - op, y0 + op * 0.3, x1 + op, y1 + op * 0.3], 10, fill=(120, 134, 144) if a > 0 else (104, 116, 126))
            d.text((x0 + 30, (y0 + y1) / 2 + op * 0.3), yr, font=font(44), fill=WHITE, anchor="lm")
            if a > 0: d.text((x1 - 20, (y0 + y1) / 2 + op * 0.3), val, font=font(48), fill=(214, 240, 200), anchor="rm"); s("slide_up", T(5, w), key=("dr", j)); s("cash", T(5, w) + 0.1, key=("dc", j))
        tag(im, "3 ANS EN ARRIÈRE", 360, 220, lt - 0.05, GOLD, INK, 42, -3)
    # ---------- clip 6 ----------
    elif name == "trap":   # « Mais attention : chaque année a sa date limite. » : trois échéances
        d = night(im, tt, 11, 0.2)
        E.slam_text(im, "ATTENTION", 360, 180, lt - 0.02, 76, RECRED, -3); s("slam", s0); s("buzzer", s0 + 0.05)
        a = tt - T(6, "date")
        for j, (yr, dl) in enumerate((("2023", "31 DÉC. 2026"), ("2024", "31 DÉC. 2027"), ("2025", "31 DÉC. 2028"))):
            b = a - j * 0.15
            if b < 0: continue
            k = back(b / 0.25); y = 420 + j * 150
            d.rounded_rectangle([110, y - 55 * k, 610, y + 55 * k], 14, fill=PAPER)
            if k > 0.6:
                d.rounded_rectangle([110, y - 55, 270, y + 55], 14, fill=CAFB); d.text((190, y), yr, font=font(44), fill=WHITE, anchor="mm")
                d.text((440, y), dl, font=font(40), fill=RECRED, anchor="mm")
            s("ui_tick", T(6, "date") + j * 0.15, key=("tl", j))
    elif name == "shred":   # « Pour 2023, c'est le 31 décembre 2026. Après, c'est perdu. » : le dossier 2023 part au broyeur
        d = night(im, tt, 11, 0.25)
        P.calendar(d, 200, 470, 1.3, "31", "DÉC. 2026")
        a = tt - T(6, "perdu")
        shredder(d, 500, FLOOR + 40, 1.3)
        fy = 380 + 260 * ease(a / 0.5) if a > 0 else 380
        if fy < FLOOR - 220:
            d.rounded_rectangle([420, fy - 70, 580, fy + 70], 10, fill=(232, 196, 120)); d.text((500, fy), "2023", font=font(40), fill=INK, anchor="mm")
        if a > 0.4:
            for j in range(8): d.rectangle([380 + j * 30, FLOOR - 20, 392 + j * 30, FLOOR - 20 + 50 * min(1, (a - 0.4) / 0.4)], fill=(232, 196, 120))
            s("shatter", T(6, "perdu") + 0.4)
        tag(im, "POUR 2023", 360, 200, lt - 0.05, WHITE, INK, 40, -3)
        tag(im, "APRÈS : PERDU", 360, 290, a, RECRED, WHITE, 40, 3); s("fall", T(6, "perdu"))
    # ---------- clip 7 ----------
    elif name == "how":   # « Comment faire ? Sur impots.gouv, dans sa messagerie, » : le téléphone en grand
        d = night(im, tt, 12, 0.1)
        a = tt - T(7, "messagerie")
        rows = [("Mon espace", INK), ("Messagerie", INK), ("Mes avis", INK)]
        phone_screen(d, 360, 620, 1.05, "impots.gouv", rows, 1 if a > 0 else None)
        if a > 0: s("click", T(7, "messagerie"))
        s("ui_tick", T(7, "impots"))
        tag(im, "COMMENT FAIRE ?", 360, 180, lt - 0.05, GOLD, INK, 46, -3); s("pop", s0 + 0.05)
    elif name == "form":   # « une réclamation par année. Revenus 2023, case 6EL, 3 968 euros. » : le message se remplit ligne par ligne
        d = night(im, tt, 12, 0.1)
        rows = [("Réclamation", RECRED)]
        steps = (("Revenus", "Revenus 2023", INK), ("6EL", "Case 6EL", RECRED), ("968", "3 968 €", (40, 120, 90)))
        hl = 0
        for j, (w, txt, col) in enumerate(steps):
            if tt > T(7, w): rows.append((txt, col)); hl = j + 1; s("type", T(7, w), key=("fm", j))
        phone_screen(d, 360, 620, 1.05, "Nouveau message", rows, hl)
        tag(im, "1 RÉCLAMATION PAR ANNÉE", 360, 180, lt - 0.05, WHITE, INK, 36, -3); s("pop", s0 + 0.05)
        if tt > T(7, "968") + 0.4: s("ding", T(7, "968") + 0.4)
    # ---------- clip 8 ----------
    elif name == "theo":   # « En face, Théo déclare la même somme sur sa propre déclaration. » : deux déclarations, même montant
        d = night(im, tt, 13, 0.1)
        decl(d, 190, 560, 0.95, "KARINE", "6EL", "3 968 €")
        a = tt - T(8, "même")
        decl(d, 530, 560, 0.95, "THÉO", "", "3 968 €" if a > 0 else "", (80, 120, 100), label="REÇU")
        if a > 0: d.text((360, 560), "=", font=font(90), fill=GOLD, anchor="mm", stroke_width=4, stroke_fill=INK); s("ding", T(8, "même"))
        theo(d, 530, FLOOR + 200, 300, "happy", "smile", -0.3)
        tag(im, "THÉO DÉCLARE LA MÊME SOMME", 360, 190, lt - 0.05, WHITE, INK, 32, -3); s("pop", s0 + 0.05)
    elif name == "zero":   # « S'il gagne peu, il peut rester non imposable. » : son impôt affiche 0 €
        d = night(im, tt, 13, 0.1)
        hx, hy, r = theo(d, 170, FLOOR + 40, 420, "happy", "smile", 0.6)
        notice(d, 480, 580, 1.3, "IMPÔTS", "THÉO", (80, 120, 100))
        a = tt - T(8, "non")
        d.text((480, 660), "0 €" if a > 0 else "…", font=font(110), fill=(40, 120, 90) if a > 0 else GREY, anchor="mm")
        tag(im, "S'IL GAGNE PEU", 360, 190, lt - 0.05, WHITE, INK, 40, -3)
        if a > 0: E.slam_text(im, "NON IMPOSABLE", 480, 470, a, 46, MINT, -6); s("stamp", T(8, "non"))
    # ---------- clip 9 ----------
    elif name == "result":   # « Résultat : 12 082 euros déduits sur trois ans. » : trois blocs s'empilent
        d = night(im, tt, 14, 0.1)
        E.slam_text(im, "RÉSULTAT", 360, 170, lt - 0.02, 80, GOLD, -4); s("slam", s0)
        vals = ("3 968 €", "4 039 €", "4 075 €")
        a = tt - T(9, "12")
        for j, v in enumerate(vals):
            b = lt - 0.2 - j * 0.15
            if b < 0: continue
            k = ease(b / 0.3); y = 780 - j * 110 - 300 * (1 - k)
            d.rounded_rectangle([200, y - 48, 520, y + 48], 14, fill=(84, 110, 96)); d.text((360, y), v, font=font(46), fill=WHITE, anchor="mm")
            s("plop", s0 + 0.2 + j * 0.15, key=("rb", j))
        if a > 0:
            d.rounded_rectangle([140, 330, 580, 440], 18, fill=GOLD); d.text((360, 385), "12 082 €", font=font(72), fill=INK, anchor="mm"); s("cash", T(9, "12"))
        tag(im, "SUR 3 ANS", 360, 900, tt - T(9, "trois"), WHITE, INK, 40, 2); s("pop", T(9, "trois"))
    elif name == "tmi":   # « Dans la tranche à 30 %, c'est environ 3 600 euros d'impôt en moins. » : l'impôt baisse, Karine sourit
        d = night(im, tt, 14, 0.1)
        a = tt - T(9, "environ")
        f = 1 - 0.45 * ease(a / 0.6) if a > 0 else 1
        big_debt(d, 470, 860, f, 200, 440, label="IMPÔT")
        karine(d, 170, FLOOR + 40, 400, "happy" if a > 0 else "dot", "big" if a > 0 else "smile", 0.6)
        tag(im, "TRANCHE À 30 %", 360, 190, lt - 0.05, WHITE, INK, 42, -3)
        if a > 0: tag(im, "ENVIRON 3 600 € EN MOINS", 380, 290, a, MINT, WHITE, 36, 3); s("slide_down", T(9, "environ")); s("cash", T(9, "600"))
    # ---------- clip 10 ----------
    elif name == "share":   # « Envoie ça à un parent dont l'enfant vit encore à la maison. »
        d = night(im, tt, 15, 0, "bricks")
        x0, y0, x1, y1 = P.phone(d, 200, 600, 0.7, (40, 60, 90))
        d.rounded_rectangle([x0 + 14, y0 + 40, x1 - 14, y0 + 110], 16, fill=GOLD); d.text(((x0 + x1) / 2, y0 + 75), "regarde ça", font=font(26), fill=INK, anchor="mm")
        pressed = lt > 0.35
        d.rounded_rectangle([x0 + 30, y1 - 110, x1 - 30, y1 - 40], 30, fill=(120, 120, 130) if pressed else CAFB)
        d.text(((x0 + x1) / 2, y1 - 75), "ENVOYÉ" if pressed else "ENVOYER", font=font(26), fill=WHITE, anchor="mm")
        if pressed: s("click", s0 + 0.35)
        a = tt - T(10, "parent")
        if a > 0:
            person(d, 520, FLOOR + 40, 380, "blue", "dot", "smile", -0.5, "short", (60, 50, 44))
            person(d, 640, FLOOR + 60, 300, "orange", "line", "flat", -0.3, "short", (30, 22, 20))
            if a < 0.6:
                px = 300 + 200 * ease(a / 0.6); py = 450 - 120 * math.sin(min(1, a / 0.6) * math.pi)
                d.polygon([(px - 30, py + 10), (px + 30, py - 14), (px - 8, py + 24)], fill=WHITE); s("swoosh", T(10, "parent"))
            else: s("ding", T(10, "parent") + 0.6)
        E.slam_text(im, "ENVOIE ÇA", 360, 170, lt - 0.02, 72, GOLD, -4); s("slam", s0)
    elif name == "ask":   # « Et toi, tu connaissais ce forfait ? »
        d = night(im, tt, 15, 0, "gallery")
        karine(d, 360, FLOOR + 20, 480, "dot", "smile", 0)
        E.slam_text(im, "ET TOI ?", 360, 180, lt - 0.02, 84, GOLD, -3); s("slam", s0)
        tag(im, "TU CONNAISSAIS CE FORFAIT ?", 360, 290, tt - T(10, "connaissais"), WHITE, INK, 34, 3); s("pop", T(10, "connaissais"))
    elif name == "comment":   # « Dis-le en commentaire, et abonne-toi. »
        d = night(im, tt, 15, 0, "bricks")
        theo(d, 160, FLOOR + 40, 380, "happy", "smile", 0.6)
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
    else:   # loop : « Parce que loger ton enfant, ça compte aussi pour tes impôts. » : retour sur la chambre du hook
        d = room(im, tt)
        theo(d, 300, FLOOR + 10, 420, "happy", "smile", 0.4)
        a = tt - T(10, "compte")
        if a > 0:
            k = back(a / 0.3)
            if k > 0.1: house_icon(d, 540, 560, 0.9 * min(1.05, k)); d.text((530, 690), "MOINS D'IMPÔT", font=font(int(30 * min(1, k))), fill=MINT, anchor="mm")
            s("ding", T(10, "compte"))
        E.slam_text(im, "LOGER TON ENFANT", 360, 160, lt - 0.02, 54, WHITE, -3); s("slam", s0); s("riser", s0)
        E.slam_text(im, "ÇA COMPTE POUR TES IMPÔTS", 360, 250, a, 34, GOLD, -2); s("cine_hit", T(10, "compte"))
    return im

def scene(V, name, im, lt, dur, tt, s0):
    return grade(scene_raw(V, name, im, lt, dur, tt, s0))

V = RB.Video("audio_X14", PLAN_DEF, KEYW, scene, hold=HOLD, bpm=88)
V.recut = False
if __name__ == "__main__":
    V.render(sys.argv[1])
