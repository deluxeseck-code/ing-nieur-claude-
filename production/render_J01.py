"""MR SECK — LE COMPTEUR · Jour 1 « Le placement miracle de Tonton Max ».

Rend un épisode (e1, e2 ou e3) en vidéo verticale 720×1280 avec les voix
ElevenLabs de production/audio_J01 et leurs minutages mot par mot (clips.json).
Visuels : formes simples dessinées par code, aucun générateur d'images (D-001).

Usage : python3 render_J01.py e1|e2|e3 SORTIE.mp4
"""
import json, math, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_S01E01 as R
from PIL import Image, ImageDraw

W, H, FPS, INK, font = R.W, R.H, R.FPS, R.INK, R.font
GOLD, RED, GREEN, WHITE = (255, 209, 102), (214, 40, 40), (40, 150, 80), (255, 255, 255)
HERE = os.path.dirname(os.path.abspath(__file__))
ADIR = os.path.join(HERE, "audio_J01")
ROLE = {"Hugo": "seck", "Solan": "victor", "Agathe": "lea", "Julien": "max", "Mr": "karim", "Antoine": "phone"}

EP = sys.argv[1]
CLIPS = json.load(open(os.path.join(ADIR, "clips.json")))[EP]
import tighten
CLIPS = tighten.tighten(CLIPS, ADIR)
COLD = {"e1": 2, "e2": 1, "e3": 1}[EP]          # plan rejoué en ouverture (hook)
ORDER = [COLD] + list(range(len(CLIPS)))
GAP, HEAD, END = 0.06, 0.0, 2.6
HOLD = {}
STARTS, t = [], HEAD
for i in ORDER:
    STARTS.append(t); t += CLIPS[i]["dur"] + GAP
TOTAL = t + END
TITLE = {"e1": "ÉPISODE 1 · LE DÎNER", "e2": "ÉPISODE 2 · LE VIREMENT", "e3": "ÉPISODE 3 · LES FRAIS"}[EP]
NEXT = {"e1": "SUITE À 12 H", "e2": "SUITE À 19 H", "e3": "SUITE DEMAIN"}[EP]

def pos(tt):
    for k in range(len(ORDER) - 1, -1, -1):
        if tt >= STARTS[k]: return k
    return 0

def shot(tt):
    k = pos(tt); return ORDER[k], tt - STARTS[k]

def talking(role, tt):
    i, lt = shot(tt)
    if ROLE[CLIPS[i]["voice"]] != role: return False
    return any(a - 0.02 <= lt <= b + 0.02 for _, a, b in CLIPS[i]["words"])

# ---------- éléments graphiques ----------
def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def euro(v):
    s = f"{abs(int(round(v))):,}".replace(",", " ")
    return ("− " if v < 0 else "") + s + " €"

def header(d, amount_txt, col=GOLD):
    f = font(26); a = "COMPTE DE TONTON MAX "; w1 = d.textlength(a, font=f); w2 = d.textlength(amount_txt, font=f)
    x0 = (W - w1 - w2) / 2 - 18
    d.rounded_rectangle([x0, 40, x0 + w1 + w2 + 36, 86], 22, fill=(20, 20, 28), outline=GOLD, width=3)
    d.text((x0 + 18, 48), a, font=f, fill=WHITE); d.text((x0 + 18 + w1, 48), amount_txt, font=f, fill=col)

def badge(d, x, y, txt, col=GOLD, size=28):
    f = font(size); w = d.textlength(txt, font=f)
    d.rounded_rectangle([x - w / 2 - 16, y - 24, x + w / 2 + 16, y + 24], 24, fill=(20, 20, 28), outline=col, width=3)
    d.text((x, y), txt, font=f, fill=col, anchor="mm")

def banner(d, txt, y=104, bg=RED, size=30):
    f = font(size); w = d.textlength(txt, font=f)
    d.rectangle([(W - w) / 2 - 14, y, (W + w) / 2 + 14, y + size + 14], fill=bg)
    d.text((W / 2, y + (size + 14) / 2), txt, font=f, fill=WHITE, anchor="mm")

def big(d, txt, y, col=WHITE, size=56):
    d.text((W / 2, y), txt, font=font(size), fill=col, anchor="mm", stroke_width=7, stroke_fill=INK)

def card(d, box, title, rows, head=(36, 52, 92)):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(246, 243, 234), outline=INK, width=4)
    d.rectangle([x0, y0, x1, y0 + 58], fill=head)
    d.text(((x0 + x1) / 2, y0 + 29), title, font=font(26), fill=WHITE, anchor="mm")
    y = y0 + 84
    for k, v, c in rows:
        d.text((x0 + 28, y), k, font=font(20), fill=(110, 110, 120)); d.text((x0 + 28, y + 26), v, font=font(36), fill=c); y += 108

def victor(d, x, y, talk, tt):
    d.rounded_rectangle([x - 58, y + 60, x + 58, y + 240], 30, fill=(40, 40, 48), outline=INK, width=4)
    d.polygon([(x - 20, y + 64), (x + 20, y + 64), (x, y + 130)], fill=(240, 240, 240))
    d.ellipse([x - 68, y - 70, x + 68, y + 70], fill=(242, 242, 242), outline=INK, width=4)
    d.rectangle([x - 50, y - 18, x - 4, y + 2], fill=INK); d.rectangle([x + 4, y - 18, x + 50, y + 2], fill=INK)
    d.line([(x - 4, y - 10), (x + 4, y - 10)], fill=INK, width=4)
    if talk and int(tt * 12) % 2 == 0: d.ellipse([x - 12, y + 26, x + 12, y + 48], fill=(120, 30, 40), outline=INK, width=3)
    else: d.arc([x - 22, y + 22, x + 26, y + 46], 10, 170, fill=INK, width=4)
    d.ellipse([x + 46, y + 200, x + 74, y + 228], fill=GOLD, outline=INK, width=3)

def karim(d, x, y, talk, tt):
    d.rounded_rectangle([x - 52, y + 60, x + 52, y + 240], 30, fill=(124, 92, 200), outline=INK, width=4)
    d.ellipse([x - 68, y - 70, x + 68, y + 70], fill=(150, 104, 72), outline=INK, width=4)
    d.chord([x - 68, y - 76, x + 68, y + 10], 180, 360, fill=(30, 24, 22), outline=INK, width=4)
    for ex in (x - 24, x + 24): d.ellipse([ex - 7, y - 4, ex + 7, y + 12], fill=INK)
    if talk and int(tt * 12) % 2 == 0: d.ellipse([x - 13, y + 30, x + 13, y + 52], fill=(120, 30, 40), outline=INK, width=3)
    else: d.arc([x - 16, y + 36, x + 16, y + 50], 200, 340, fill=INK, width=4)  # air gêné

def phone(d, x, y, s=1.0, lines=(), ring=False, tt=0):
    S = lambda v: int(v * s)
    d.rounded_rectangle([x - S(130), y - S(230), x + S(130), y + S(230)], S(30), fill=(30, 30, 40), outline=INK, width=4)
    d.rectangle([x - S(114), y - S(200), x + S(114), y + S(200)], fill=(235, 240, 250))
    yy = y - S(170)
    for txt, col, sz in lines:
        d.text((x, yy), txt, font=font(S(sz)), fill=col, anchor="mm"); yy += S(sz) + S(22)
    if ring:
        k = int(tt * 6) % 2
        for r in (150, 185):
            d.arc([x - S(r), y - S(r) - S(40), x + S(r), y + S(r) - S(40)], 300 + k * 10, 360, fill=GOLD, width=5)
            d.arc([x - S(r), y - S(r) - S(40), x + S(r), y + S(r) - S(40)], 180, 240 - k * 10, fill=GOLD, width=5)

def arrow(d, a, b, col=GOLD, w=10):
    d.line([a, b], fill=col, width=w)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    for s in (-0.5, 0.5):
        d.line([b, (b[0] - 30 * math.cos(ang + s), b[1] - 30 * math.sin(ang + s))], fill=col, width=w)

def node(d, x, y, name, col):
    d.ellipse([x - 70, y - 70, x + 70, y + 70], fill=col, outline=INK, width=5)
    d.text((x, y), name, font=font(28), fill=WHITE, anchor="mm", stroke_width=3, stroke_fill=INK)

def dining(d, tt, who=("max", "lea"), pose_max=None, pose_lea=None, shake=0):
    xs = {2: (220, 500)}[len(who)]
    for k, x in zip(who, xs):
        y = 720
        if k == "max": R.person(d, x + shake, y, "max", talking("max", tt), tt, pose_max)
        elif k == "lea": R.person(d, x, y + 10, "lea", talking("lea", tt), tt, pose_lea)
        elif k == "victor": victor(d, x, y, talking("victor", tt), tt)
        elif k == "karim": karim(d, x, y, talking("karim", tt), tt)
    R.table(d)

def dim(im, k=0.45): return Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), k)
def gray(im): return Image.merge("RGB", [im.convert("L")] * 3)

# ---------- scènes : (image de base, fonction de dessin) par épisode et par plan ----------
def scene_e1(i, lt, tt):
    im = R.ROOM.copy(); d = ImageDraw.Draw(im); acc = None
    if i == 0:
        dining(d, tt, ("max", "lea")); badge(d, 220, 600, "10 000 €"); acc = "10 000 €"
    elif i == 1:
        x = 500 + int(260 * (1 - ease(lt / 0.8)))
        R.person(d, 220, 720, "max", False, tt); victor(d, x, 720, False, tt); R.table(d)
        badge(d, 220, 600, "10 000 €"); badge(d, x, 600, "??? €", (200, 200, 210)); acc = "10 000 €"
    elif i == 2:
        R.person(d, 220, 720, "max", False, tt); victor(d, 500, 720, talking("victor", tt), tt); R.table(d)
        badge(d, 220, 600, "10 000 €"); badge(d, 500, 600, "??? €", (200, 200, 210))
        if lt > 2.3: banner(d, "GARANTI", 300, RED, 40)
        acc = "10 000 €"
    elif i == 3:
        dining(d, tt, ("max", "lea"), pose_lea=None); badge(d, 220, 600, "10 000 €")
        if lt > 1.9: big(d, "≈ 790 % PAR AN", 330, GOLD, 60)
        acc = "10 000 €"
    elif i == 4:
        im = R.FINAL.copy(); d = ImageDraw.Draw(im)
        banner(d, "LE SAVAIS-TU ?", 200, (36, 52, 92), 40)
        big(d, "Rendement élevé", 380, WHITE, 50); big(d, "= risque élevé", 450, GOLD, 50)
        if lt > 3.0: big(d, "« Garanti » + « énorme »", 580, WHITE, 40); big(d, "= ALERTE", 645, (255, 110, 110), 52)
        acc = "10 000 €"
    elif i == 5:
        R.person(d, 360, 720, "max", False, tt, "phone"); R.table(d)
        v = 10000 * (1 - ease((lt - 1.2) / 1.2))
        badge(d, 360, 590, "Affiché : 10 000 €", (180, 200, 255), 26); acc = euro(v)
        if lt > 1.4: big(d, "− 10 000 €", 330, (255, 110, 110), 60)
    elif i == 6:
        im = dim(R.ROOM.copy(), 0.25); d = ImageDraw.Draw(im)
        banner(d, "UN MOIS PLUS TARD", 150, (36, 52, 92), 34)
        R.person(d, 360, 720, "max", False, tt, "phone"); R.table(d)
        v = 2000 * ease((lt - 1.6) / 0.8); acc = euro(v)
        badge(d, 360, 590, "Affiché : 12 000 €", (180, 200, 255), 26)
        if lt > 1.6:
            d.rounded_rectangle([140, 260, 580, 360], 18, fill=WHITE, outline=INK, width=4)
            d.text((360, 290), "VIREMENT REÇU", font=font(26), fill=INK, anchor="mm")
            d.text((360, 332), "+ 2 000 €", font=font(34), fill=GREEN, anchor="mm")
    elif i == 7:
        dining(d, tt, ("max", "lea"), pose_max="fork", shake=int(4 * math.sin(tt * 30)) if lt < 1.0 else 0)
        badge(d, 220, 600, "Affiché : 12 000 €", (180, 200, 255), 24); acc = "2 000 €"
    elif i == 8:
        im = dim(R.ROOM.copy()); d = ImageDraw.Draw(im)
        card(d, (110, 250, 610, 800), "RELEVÉ · VIREMENT REÇU", [("MONTANT", "+ 2 000 €", GREEN), ("LIBELLÉ", "« Intérêts du mois »", INK), ("ÉMETTEUR", "", INK)])
        d.rectangle([138, 576, 420, 626], fill=(60, 60, 70))  # nom caché
        d.text((279, 601), "? ? ? ? ?", font=font(30), fill=WHITE, anchor="mm")
        acc = "2 000 €"
    else:
        im = dim(R.ROOM.copy(), 0.6); d = ImageDraw.Draw(im)
        R.person(d, 360, 700, "lea", False, tt); big(d, "QUI A PAYÉ", 330, WHITE, 60); big(d, "TONTON MAX ?", 400, GOLD, 60)
        acc = "2 000 €"
    return im, d, acc

def scene_e2(i, lt, tt):
    im = R.ROOM.copy(); d = ImageDraw.Draw(im); acc = "2 000 €"
    if i == 0:
        im = dim(im, 0.3); d = ImageDraw.Draw(im)
        R.person(d, 220, 720, "max", False, tt); victor(d, 500, 720, False, tt); R.table(d)
        banner(d, "PRÉCÉDEMMENT", 160, (60, 60, 70), 32)
        badge(d, 220, 600, "Affiché : 12 000 €", (180, 200, 255), 24); badge(d, 500, 600, "??? €", (200, 200, 210))
    elif i == 1:
        im = dim(im); d = ImageDraw.Draw(im)
        card(d, (110, 250, 610, 800), "RELEVÉ · VIREMENT REÇU", [("MONTANT", "+ 2 000 €", GREEN), ("LIBELLÉ", "« Intérêts du mois »", INK), ("ÉMETTEUR", "", INK)])
        kt = CLIPS[1]["words"][-1][1]
        if lt < kt:
            d.rectangle([138, 576, 420, 626], fill=(60, 60, 70)); d.text((279, 601), "? ? ? ? ?", font=font(30), fill=WHITE, anchor="mm")
        else:
            d.text((138, 576), "KARIM", font=font(40), fill=RED)
            r = ease((lt - kt) / 0.4); d.ellipse([124 - 20 * (1 - r), 570, 300 + 40 * (1 - r), 646], outline=RED, width=6)
    elif i == 2:
        R.person(d, 220, 720, "max", False, tt); karim(d, 500, 720, talking("karim", tt), tt); R.table(d)
        badge(d, 500, 600, "5 000 €" if lt < 3.0 else "0 €", GOLD if lt < 3.0 else (255, 110, 110))
        badge(d, 220, 600, "Affiché : 12 000 €", (180, 200, 255), 24)
    elif i == 3:
        base = R.ROOM.copy(); dd = ImageDraw.Draw(base)
        R.person(dd, 220, 720, "max", False, 0); karim(dd, 500, 720, False, 0); R.table(dd)
        im = dim(gray(base), 0.2); d = ImageDraw.Draw(im)
        big(d, "STOP", 300, (255, 110, 110), 110)
    elif i in (4, 5):
        im = R.FINAL.copy(); d = ImageDraw.Draw(im)
        banner(d, "PYRAMIDE DE PONZI", 170, RED, 38)
        fall = ease((lt - 2.6) / 1.2) if i == 5 else 0
        pts = {"KARIM": (360, 800), "VICTOR": (360, 570), "MAX": (360, 340)}
        if i == 5: pts = {k: (x + (k == "MAX") * -60 * fall + (k == "KARIM") * 60 * fall, y + 120 * fall * (1 if k != "VICTOR" else 0.5)) for k, (x, y) in pts.items()}
        arrow(d, (pts["KARIM"][0], pts["KARIM"][1] - 75), (pts["VICTOR"][0], pts["VICTOR"][1] + 80), GREEN)
        arrow(d, (pts["VICTOR"][0], pts["VICTOR"][1] - 75), (pts["MAX"][0], pts["MAX"][1] + 80), GREEN)
        d.text((420, (pts["KARIM"][1] + pts["VICTOR"][1]) / 2), "5 000 €", font=font(30), fill=GOLD)
        d.text((420, (pts["VICTOR"][1] + pts["MAX"][1]) / 2), "2 000 €", font=font(30), fill=GOLD)
        node(d, *pts["MAX"], "MAX", (224, 123, 57)); node(d, *pts["VICTOR"], "VICTOR", (40, 40, 48)); node(d, *pts["KARIM"], "KARIM", (124, 92, 200))
        if i == 5 and lt > 2.6: big(d, "SANS NOUVEAUX CLIENTS", 930, WHITE, 40); big(d, "= EFFONDREMENT", 985, (255, 110, 110), 44)
        if i == 4 and lt > 3.0: big(d, "Ses « intérêts » =", 930, WHITE, 40); big(d, "l'argent de Karim", 985, GOLD, 44)
    elif i == 6:
        R.person(d, 360 + int(5 * math.sin(tt * 40)), 720, "max", talking("max", tt), tt, "phone"); R.table(d)
        badge(d, 360, 590, "Affiché : 12 000 €", (180, 200, 255), 26)
    elif i == 7:
        im = dim(R.FINAL.copy(), 0.1); d = ImageDraw.Draw(im)
        R.person(d, 360, 760, "max", False, tt, "phone")
        s = ease(lt / 0.3)
        d.rounded_rectangle([110, 300, 610, 300 + int(150 * s)], 18, fill=WHITE, outline=INK, width=4)
        if s > 0.9:
            d.text((360, 340), "RETRAIT BLOQUÉ", font=font(36), fill=RED, anchor="mm")
            d.text((360, 395), "Frais de déblocage : 1 500 €", font=font(26), fill=INK, anchor="mm")
    else:
        im = R.FINAL.copy(); d = ImageDraw.Draw(im)
        d.rounded_rectangle([110, 300, 610, 450], 18, fill=WHITE, outline=INK, width=4)
        d.text((360, 340), "RETRAIT BLOQUÉ", font=font(36), fill=RED, anchor="mm")
        d.text((360, 395), "Payez 1 500 € sous 48 h", font=font(26), fill=INK, anchor="mm")
        R.person(d, 220, 760, "max", False, tt)
        # carte bancaire qui avance vers le bouton PAYER
        p = ease(lt / 4.5); cx, cy = 300 + int(160 * p), 760 - int(120 * p)
        d.rounded_rectangle([440, 560, 640, 640], 20, fill=GREEN, outline=INK, width=4); d.text((540, 600), "PAYER", font=font(34), fill=WHITE, anchor="mm")
        d.rounded_rectangle([cx - 60, cy - 38, cx + 60, cy + 38], 8, fill=(60, 110, 200), outline=INK, width=3)
        d.rectangle([cx - 40, cy - 14, cx - 10, cy + 6], fill=GOLD)
        badge(d, 220, 630, "− 1 500 € ?", (255, 110, 110), 26)
    return im, d, acc

def scene_e3(i, lt, tt):
    im = R.ROOM.copy(); d = ImageDraw.Draw(im); acc = "2 000 €"
    if i == 0:
        im = dim(R.FINAL.copy(), 0.2); d = ImageDraw.Draw(im)
        banner(d, "PRÉCÉDEMMENT", 160, (60, 60, 70), 32)
        d.rounded_rectangle([110, 300, 610, 450], 18, fill=WHITE, outline=INK, width=4)
        d.text((360, 340), "RETRAIT BLOQUÉ", font=font(36), fill=RED, anchor="mm")
        d.text((360, 395), "Frais de déblocage : 1 500 €", font=font(26), fill=INK, anchor="mm")
        R.person(d, 360, 760, "max", False, tt, "phone")
    elif i == 1:
        R.person(d, 220, 720, "max", False, tt, "phone"); R.person(d, 500 - int(60 * ease(lt / 0.5)), 730, "lea", talking("lea", tt), tt); R.table(d)
        big(d, "NON !", 330, (255, 110, 110), 90)
    elif i == 2:
        im = R.FINAL.copy(); d = ImageDraw.Draw(im)
        big(d, "STOP", 220, (255, 110, 110), 100)
        big(d, "NE JAMAIS PAYER", 380, WHITE, 52); big(d, "POUR « DÉBLOQUER »", 450, GOLD, 50)
        if lt > 3.6: big(d, "L'argent ne revient pas.", 560, WHITE, 38)
    elif i == 3:
        im = R.BOARDBG.copy(); d = ImageDraw.Draw(im); f = font(34)
        lines = [(0.0, "LE BILAN", GOLD), (0.9, "Max a versé : 10 000 €", WHITE), (3.0, "Max a récupéré : 2 000 €", WHITE),
                 (5.0, "Perte : − 8 000 € (− 80 %)", (255, 140, 140)), (7.0, "Karim : − 5 000 €", (255, 140, 140))]
        y = 210
        for a, txt, c in lines:
            if lt >= a: d.text((80, y), txt, font=f, fill=c)
            y += 70
        if lt > 3.0:
            d.rectangle([80, 600, 640, 650], outline=WHITE, width=3)
            d.rectangle([83, 603, 83 + int(554 * 0.2), 647], fill=(120, 200, 140))
            d.text((80, 662), "Il reste 20 % des 10 000 €", font=font(26), fill=WHITE)
    elif i == 4:
        im = R.FINAL.copy(); d = ImageDraw.Draw(im)
        banner(d, "QUE FAIRE ?", 170, (36, 52, 92), 40)
        items = [(1.0, "1. Ne plus rien verser"), (2.6, "2. Garder toutes les preuves"), (4.4, "3. Prévenir sa banque"), (5.8, "4. Porter plainte + signaler")]
        y = 320
        for a, txt in items:
            if lt >= a:
                d.rounded_rectangle([70, y, 650, y + 90], 20, fill=(20, 20, 28), outline=GOLD, width=3)
                d.text((100, y + 45), txt, font=font(34), fill=WHITE, anchor="lm")
            y += 120
    elif i == 5:
        im = R.FINAL.copy(); d = ImageDraw.Draw(im)
        banner(d, "LE SAVAIS-TU ?", 200, (36, 52, 92), 40)
        big(d, "AVANT de verser :", 380, WHITE, 46); big(d, "vérifie que l'intermédiaire", 450, WHITE, 38)
        big(d, "est AUTORISÉ", 515, GOLD, 52); big(d, "dans ton pays", 580, WHITE, 38)
    elif i == 6:
        im = dim(R.ROOM.copy(), 0.35); d = ImageDraw.Draw(im)
        banner(d, "TROIS JOURS PLUS TARD", 150, (36, 52, 92), 32)
        R.person(d, 220, 740, "max", False, tt)
        phone(d, 500, 640, 0.75, [("Numéro inconnu", INK, 22), ("Appel entrant…", (90, 90, 100), 20)], ring=lt > 2.0, tt=tt)
    elif i == 7:
        im = R.FINAL.copy(); d = ImageDraw.Draw(im)
        phone(d, 360, 560, 1.0, [("Appel en cours", (90, 90, 100), 22), ("« Cabinet de", INK, 30), ("récupération", INK, 30), ("de fonds »", INK, 30)])
        if lt > 3.0: big(d, "RÉCUPÉRATION DE FONDS ?", 900, GOLD, 40)
        if lt > 4.6: big(d, "« une petite avance »", 960, (255, 110, 110), 36)
    else:
        im = dim(R.ROOM.copy(), 0.35); d = ImageDraw.Draw(im)
        R.person(d, 360, 720, "max", talking("max", tt), tt, "phone")
        badge(d, 360, 590, "− ??? €", (255, 110, 110), 28)
    return im, d, acc

_person = R.person
def _bob(talk, tt, x): return int((7 if talk else 4) * math.sin(tt * (10 if talk else 3) + x * 0.01))
R.person = lambda d, x, y, kind, talk, tt, pose=None: _person(d, x, y + _bob(talk, tt, x), kind, talk, tt, pose)
_victor, _karim = victor, karim
victor = lambda d, x, y, talk, tt: _victor(d, x, y + _bob(talk, tt, x), talk, tt)
karim = lambda d, x, y, talk, tt: _karim(d, x, y + _bob(talk, tt, x), talk, tt)

SCENE = {"e1": scene_e1, "e2": scene_e2, "e3": scene_e3}[EP]

def groups(ws):
    out, cur = [], []
    for k, (w, a, b) in enumerate(ws):
        cur.append(k)
        if len(cur) == 3 or w[-1] in ".,:;?!…": out.append(cur); cur = []
    if cur: out.append(cur)
    return out

def caption(d, tt):
    i, lt = shot(tt)
    ws = CLIPS[i]["words"]
    cur = None
    for k, (w, a, b) in enumerate(ws):
        if lt >= a - 0.02: cur = k
    if cur is None or lt > ws[-1][2] + 0.4: return
    group = next(g for g in groups(ws) if cur in g)
    words = [ws[k][0].rstrip(".,:;") for k in group]
    size = 52
    while d.textlength(" ".join(words), font=font(size)) > W - 60: size -= 2
    a0 = next(a for w, a, b in [ws[cur]])
    pop = 1 + 0.18 * (1 - ease((lt - a0) / 0.15))
    fonts = [font(int(size * (1.12 * pop if k == cur else 1))) for k in group]
    sp = d.textlength(" ", font=font(size))
    tw = sum(d.textlength(wd, font=f) for wd, f in zip(words, fonts)) + sp * (len(words) - 1); x = (W - tw) / 2
    for k, wd, f in zip(group, words, fonts):
        d.text((x, 1080), wd, font=f, fill=GOLD if k == cur else WHITE, stroke_width=7, stroke_fill=INK, anchor="ls")
        x += d.textlength(wd, font=f) + sp

def end_card(tt):
    k = tt - (TOTAL - END)
    im = R.FINAL.copy(); d = ImageDraw.Draw(im)
    header(d, "2 000 €")
    q = {"e1": ("QUI A PAYÉ", "TONTON MAX ?"), "e2": ("VA-T-IL", "PAYER ?"), "e3": ("VA-T-IL SE FAIRE AVOIR", "UNE 2e FOIS ?")}[EP]
    big(d, q[0], 470, WHITE, 52); big(d, q[1], 545, GOLD, 60)
    s = 1 + 0.06 * math.sin(k * 6)
    f = font(int(40 * s)); w = d.textlength(NEXT, font=f)
    d.rounded_rectangle([(W - w) / 2 - 30, 680, (W + w) / 2 + 30, 750], 34, fill=RED); d.text((W / 2, 715), NEXT, font=f, fill=WHITE, anchor="mm")
    d.text((W / 2, 860), "MR SECK", font=font(46), fill=GOLD, anchor="mm")
    d.text((W / 2, 910), "Abonne-toi pour la suite", font=font(26), fill=WHITE, anchor="mm")
    d.text((W / 2, 1220), "Histoire fictive · Contenu éducatif, pas un conseil en investissement", font=font(17), fill=(200, 200, 210), anchor="mm")
    return im

SHAKE = {"e1": {5, 6}, "e2": {1, 3, 7}, "e3": {1, 2}}[EP]
HOOK = {"e1": ("10 000 € DE PRIME…", "ET UN INCONNU QUI PROMET 20 % PAR MOIS"),
        "e2": ("CE VIREMENT", "CACHE UN SECRET DE FAMILLE"),
        "e3": ("UN SEUL CLIC", "PEUT LUI COÛTER ENCORE PLUS")}[EP]

def voice_tag(d, tt):
    """MR SECK n'apparaît plus : un badge sonore indique que c'est sa voix."""
    x0, y0 = 470, 100
    d.rounded_rectangle([x0, y0, x0 + 220, y0 + 44], 22, fill=(20, 20, 28), outline=GOLD, width=2)
    d.text((x0 + 18, y0 + 22), "MR SECK", font=font(22), fill=GOLD, anchor="lm")
    for j in range(5):
        h = 6 + 14 * abs(math.sin(tt * 11 + j * 1.3))
        x = x0 + 140 + j * 13
        d.rectangle([x, y0 + 22 - h, x + 7, y0 + 22 + h], fill=GOLD)

def frame(tt):
    if tt >= TOTAL - END: return end_card(tt)
    k = pos(tt); i, lt = ORDER[k], tt - STARTS[k]; dur = max(CLIPS[i]["dur"], 0.1)
    im, d, acc = SCENE(i, lt, tt)
    if k == 0: im = dim(im, 0.35)
    # caméra : zoom lent + petit coup de zoom au changement de plan
    z = 1.0 + 0.08 * min(1.0, lt / dur) + 0.07 * (1 - ease(lt / 0.3))
    if k == 0: z = 1.18 - 0.1 * ease(lt / dur)
    ox = oy = 0
    if i in SHAKE and k > 0 and lt < 0.5:
        amp = 14 * (1 - lt / 0.5); ox, oy = int(amp * math.sin(lt * 90)), int(amp * math.cos(lt * 70))
    cw, ch = W / z, H / z
    z = max(z, 1.04)
    cw, ch = W / z, H / z
    cx = min(max(W / 2 + ox, cw / 2), W - cw / 2); cy = min(max(H / 2 - 40 + oy, ch / 2), H - ch / 2)
    im = im.resize((W, H), Image.BILINEAR, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
    if k > 0 and lt < 0.12:  # flash de transition
        im = Image.blend(im, Image.new("RGB", (W, H), WHITE), 0.45 * (1 - lt / 0.12))
    d = ImageDraw.Draw(im)
    if k == 0:  # ouverture choc
        pop = 1 + 0.25 * (1 - ease(lt / 0.25))
        s0 = 54
        while d.textlength(HOOK[0], font=font(s0)) > W - 50: s0 -= 2
        big(d, HOOK[0], 300, WHITE, int(s0 * pop))
        size = 40
        while d.textlength(HOOK[1], font=font(size)) > W - 50: size -= 2
        big(d, HOOK[1], 370, GOLD, int(size * pop))
        if int(tt * 4) % 2 == 0: d.rectangle([6, 6, W - 7, H - 7], outline=RED, width=10)
    header(d, acc or "2 000 €", (255, 110, 110) if acc and acc.startswith("0") else GOLD)
    if k == 1 and lt < 2.5: banner(d, TITLE, 160, RED, 28)
    if k <= 1 and EP == "e1": d.text((W / 2, 1230), "Histoire fictive", font=font(20), fill=(220, 220, 230), anchor="mm")
    if talking("seck", tt): voice_tag(d, tt)
    caption(d, tt)
    return im

def main():
    out = sys.argv[2]
    files = [os.path.join(ADIR, CLIPS[i]["file"]) for i in ORDER]
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    for f in files: cmd += ["-i", f]
    n = len(files)
    parts = [f"[{k + 1}:a]adelay={int(STARTS[k] * 1000)}|{int(STARTS[k] * 1000)}[a{k}]" for k in range(n)]
    cmd += ["-filter_complex", ";".join(parts) + ";" + "".join(f"[a{k}]" for k in range(n)) + f"amix=inputs={n}:normalize=0,apad[a]",
            "-map", "0:v", "-map", "[a]", "-c:a", "aac", "-b:a", "160k", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
            "-movflags", "+faststart", "-t", f"{TOTAL:.2f}", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for k in range(int(TOTAL * FPS)): p.stdin.write(frame(k / FPS).tobytes())
    p.stdin.close(); p.wait()
    print(f"{out} — {TOTAL:.1f} s")

if __name__ == "__main__":
    main()
