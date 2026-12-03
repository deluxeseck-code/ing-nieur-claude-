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
CLIPS = json.load(open(os.path.join(ADIR, "clips_v2.json")))[EP]   # ordre v2 (j01_v2_ajouts.json)
import tighten
CLIPS = tighten.tighten(CLIPS, ADIR)
ORDER = list(range(len(CLIPS)))                  # le plan 0 = accroche parlée par MR SECK
GAP, HEAD, END = 0.06, 0.0, 5.0
HOLD = {}
STARTS, t = [], HEAD
for i in ORDER:
    STARTS.append(t); t += CLIPS[i]["dur"] + GAP
TOTAL = t + END
TITLE = {"e1": "ÉPISODE 1 · LE DÎNER", "e2": "ÉPISODE 2 · LE VIREMENT", "e3": "ÉPISODE 3 · LES FRAIS"}[EP]
NEXT = {"e1": "SUITE À 12 H", "e2": "SUITE À 19 H", "e3": "SUITE DEMAIN"}[EP]

# ---------- effets sonores : enregistrés pendant le rendu, synthétisés ensuite (fx.py) ----------
NOW, SHOT, SHOT_T0 = 0.0, 0, 0.0
EV, _EVK, SEEN = [], set(), {}
def sfx(name, t=None, key=None):
    if key is not None:
        if key in _EVK: return
        _EVK.add(key)
    EV.append((name, NOW if t is None else t))
def age(key):
    if key not in SEEN: SEEN[key] = NOW
    return NOW - SEEN[key]
def mid_shot(): return SHOT == 0 or NOW - SHOT_T0 > 0.15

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
    a = age(("bd", SHOT, txt)); size = int(size * (1 + 0.3 * (1 - ease(a / 0.18))))
    if a == 0 and mid_shot(): sfx("pop", key=("bd", SHOT, txt))
    f = font(size); w = d.textlength(txt, font=f)
    d.rounded_rectangle([x - w / 2 - 16, y - 24, x + w / 2 + 16, y + 24], 24, fill=(20, 20, 28), outline=col, width=3)
    d.text((x, y), txt, font=f, fill=col, anchor="mm")

def banner(d, txt, y=104, bg=RED, size=30):
    a = age(("bn", SHOT, txt)); size = int(size * (1 + 0.25 * (1 - ease(a / 0.18))))
    if a == 0 and mid_shot(): sfx("pop", key=("bn", SHOT, txt))
    while font(size).getlength(txt) > W - 150 and size > 16: size -= 2
    f = font(size); w = d.textlength(txt, font=f)
    d.rectangle([(W - w) / 2 - 14, y, (W + w) / 2 + 14, y + size + 14], fill=bg)
    d.text((W / 2, y + (size + 14) / 2), txt, font=f, fill=WHITE, anchor="mm")

def big(d, txt, y, col=WHITE, size=56):
    a = age(("bg", SHOT, txt)); size = int(size * (1 + 0.4 * (1 - ease(a / 0.2))))
    if a == 0 and mid_shot(): sfx("hit" if col in ((255, 110, 110), RED) else "pop", key=("bg", SHOT, txt))
    while d.textlength(txt, font=font(size)) > W - 130 and size > 20: size -= 2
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
        sfx("ring", key=("ring", SHOT, int(NOW)))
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
    decor.table(d, NOW)

def dim(im, k=0.45): return Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), k)
def gray(im): return Image.merge("RGB", [im.convert("L")] * 3)

# ---------- scènes : (image de base, fonction de dessin) par épisode et par plan ----------
def scene_e1(i, lt, tt):
    im = decor.bg("room", NOW); d = ImageDraw.Draw(im); acc = None
    if i == 0:
        dining(d, tt, ("max", "lea")); badge(d, 220, 600, "10 000 €"); acc = "10 000 €"
    elif i == 1:
        x = 500 + int(260 * (1 - ease(lt / 0.8)))
        R.person(d, 220, 720, "max", False, tt); victor(d, x, 720, False, tt); decor.table(d, NOW)
        badge(d, 220, 600, "10 000 €"); badge(d, x, 600, "??? €", (200, 200, 210)); acc = "10 000 €"
    elif i == 2:
        R.person(d, 220, 720, "max", False, tt); victor(d, 500, 720, talking("victor", tt), tt); decor.table(d, NOW)
        badge(d, 220, 600, "10 000 €"); badge(d, 500, 600, "??? €", (200, 200, 210))
        if lt > 2.3: banner(d, "GARANTI", 300, RED, 40)
        acc = "10 000 €"
    elif i == 3:
        dining(d, tt, ("max", "lea"), pose_lea=None); badge(d, 220, 600, "10 000 €")
        if lt > 1.9: big(d, "≈ 790 % PAR AN", 330, GOLD, 60)
        acc = "10 000 €"
    elif i == 4:
        im = decor.bg("final", NOW); d = ImageDraw.Draw(im)
        banner(d, "LE SAVAIS-TU ?", 200, (36, 52, 92), 40)
        big(d, "Rendement élevé", 380, WHITE, 50); big(d, "= risque élevé", 450, GOLD, 50)
        if lt > 3.0: big(d, "« Garanti » + « énorme »", 580, WHITE, 40); big(d, "= ALERTE", 645, (255, 110, 110), 52)
        acc = "10 000 €"
    elif i == 5:
        R.person(d, 360, 720, "max", False, tt, "phone"); decor.table(d, NOW)
        v = 10000 * (1 - ease((lt - 1.2) / 1.2))
        badge(d, 360, 590, "Affiché : 10 000 €", (180, 200, 255), 26); acc = euro(v)
        if lt > 1.4: big(d, "− 10 000 €", 330, (255, 110, 110), 60)
    elif i == 6:
        im = dim(decor.bg("room", NOW), 0.25); d = ImageDraw.Draw(im)
        banner(d, "UN MOIS PLUS TARD", 150, (36, 52, 92), 34)
        R.person(d, 360, 720, "max", False, tt, "phone"); decor.table(d, NOW)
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
        im = dim(decor.bg("room", NOW)); d = ImageDraw.Draw(im)
        card(d, (110, 250, 610, 800), "RELEVÉ · VIREMENT REÇU", [("MONTANT", "+ 2 000 €", GREEN), ("LIBELLÉ", "« Intérêts du mois »", INK), ("ÉMETTEUR", "", INK)])
        d.rectangle([138, 576, 420, 626], fill=(60, 60, 70))  # nom caché
        d.text((279, 601), "? ? ? ? ?", font=font(30), fill=WHITE, anchor="mm")
        acc = "2 000 €"
    else:
        im = dim(decor.bg("room", NOW), 0.6); d = ImageDraw.Draw(im)
        R.person(d, 360, 700, "lea", False, tt); big(d, "QUI A PAYÉ", 330, WHITE, 60); big(d, "TONTON MAX ?", 400, GOLD, 60)
        acc = "2 000 €"
    return im, d, acc

def scene_e2(i, lt, tt):
    im = decor.bg("room", NOW); d = ImageDraw.Draw(im); acc = "2 000 €"
    if i == 0:
        im = dim(im, 0.3); d = ImageDraw.Draw(im)
        R.person(d, 220, 720, "max", False, tt); victor(d, 500, 720, False, tt); decor.table(d, NOW)
        banner(d, "PRÉCÉDEMMENT", 160, (60, 60, 70), 32)
        badge(d, 220, 600, "Affiché : 12 000 €", (180, 200, 255), 24); badge(d, 500, 600, "??? €", (200, 200, 210))
    elif i == 1:
        im = dim(im); d = ImageDraw.Draw(im)
        card(d, (110, 250, 610, 800), "RELEVÉ · VIREMENT REÇU", [("MONTANT", "+ 2 000 €", GREEN), ("LIBELLÉ", "« Intérêts du mois »", INK), ("ÉMETTEUR", "", INK)])
        kt = okey("old1")["words"][-1][1]
        if lt < kt:
            d.rectangle([138, 576, 420, 626], fill=(60, 60, 70)); d.text((279, 601), "? ? ? ? ?", font=font(30), fill=WHITE, anchor="mm")
        else:
            d.text((138, 576), "KARIM", font=font(40), fill=RED)
            r = ease((lt - kt) / 0.4); d.ellipse([124 - 20 * (1 - r), 570, 300 + 40 * (1 - r), 646], outline=RED, width=6)
    elif i == 2:
        R.person(d, 220, 720, "max", False, tt); karim(d, 500, 720, talking("karim", tt), tt); decor.table(d, NOW)
        badge(d, 500, 600, "5 000 €" if lt < 3.0 else "0 €", GOLD if lt < 3.0 else (255, 110, 110))
        badge(d, 220, 600, "Affiché : 12 000 €", (180, 200, 255), 24)
    elif i == 3:
        base = decor.bg("room", NOW); dd = ImageDraw.Draw(base)
        R.person(dd, 220, 720, "max", False, 0); karim(dd, 500, 720, False, 0); decor.table(dd, NOW)
        im = dim(gray(base), 0.2); d = ImageDraw.Draw(im)
        big(d, "STOP", 300, (255, 110, 110), 110)
    elif i in (4, 5):
        im = decor.bg("final", NOW); d = ImageDraw.Draw(im)
        banner(d, "PYRAMIDE DE PONZI", 170, RED, 38)
        fall = ease((lt - 2.6) / 1.2) if i == 5 else 0
        pts = {"KARIM": (360, 800), "VICTOR": (360, 570), "MAX": (360, 340)}
        if i == 5: pts = {k: (x + (k == "MAX") * -60 * fall + (k == "KARIM") * 60 * fall, y + 50 * fall * (1 if k != "VICTOR" else 0.5)) for k, (x, y) in pts.items()}
        arrow(d, (pts["KARIM"][0], pts["KARIM"][1] - 75), (pts["VICTOR"][0], pts["VICTOR"][1] + 80), GREEN)
        arrow(d, (pts["VICTOR"][0], pts["VICTOR"][1] - 75), (pts["MAX"][0], pts["MAX"][1] + 80), GREEN)
        d.text((420, (pts["KARIM"][1] + pts["VICTOR"][1]) / 2), "5 000 €", font=font(30), fill=GOLD)
        d.text((420, (pts["VICTOR"][1] + pts["MAX"][1]) / 2), "2 000 €", font=font(30), fill=GOLD)
        node(d, *pts["MAX"], "MAX", (224, 123, 57)); node(d, *pts["VICTOR"], "VICTOR", (40, 40, 48)); node(d, *pts["KARIM"], "KARIM", (124, 92, 200))
        if i == 5 and lt > 2.6: big(d, "SANS NOUVEAUX CLIENTS", 900, WHITE, 40); big(d, "= EFFONDREMENT", 952, (255, 110, 110), 44)
        if i == 4 and lt > 3.0: big(d, "Ses « intérêts » =", 900, WHITE, 40); big(d, "l'argent de Karim", 952, GOLD, 44)
    elif i == 6:
        R.person(d, 360 + int(5 * math.sin(tt * 40)), 720, "max", talking("max", tt), tt, "phone"); decor.table(d, NOW)
        badge(d, 360, 590, "Affiché : 12 000 €", (180, 200, 255), 26)
    elif i == 7:
        im = dim(decor.bg("final", NOW), 0.1); d = ImageDraw.Draw(im)
        R.person(d, 360, 760, "max", False, tt, "phone")
        s = ease(lt / 0.3)
        d.rounded_rectangle([110, 300, 610, 300 + int(150 * s)], 18, fill=WHITE, outline=INK, width=4)
        if s > 0.9:
            d.text((360, 340), "RETRAIT BLOQUÉ", font=font(36), fill=RED, anchor="mm")
            d.text((360, 395), "Frais de déblocage : 1 500 €", font=font(26), fill=INK, anchor="mm")
    else:
        im = decor.bg("final", NOW); d = ImageDraw.Draw(im)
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
    im = decor.bg("room", NOW); d = ImageDraw.Draw(im); acc = "2 000 €"
    if i == 0:
        im = dim(decor.bg("final", NOW), 0.2); d = ImageDraw.Draw(im)
        banner(d, "PRÉCÉDEMMENT", 160, (60, 60, 70), 32)
        d.rounded_rectangle([110, 300, 610, 450], 18, fill=WHITE, outline=INK, width=4)
        d.text((360, 340), "RETRAIT BLOQUÉ", font=font(36), fill=RED, anchor="mm")
        d.text((360, 395), "Frais de déblocage : 1 500 €", font=font(26), fill=INK, anchor="mm")
        R.person(d, 360, 760, "max", False, tt, "phone")
    elif i == 1:
        R.person(d, 220, 720, "max", False, tt, "phone"); R.person(d, 500 - int(60 * ease(lt / 0.5)), 730, "lea", talking("lea", tt), tt); decor.table(d, NOW)
        big(d, "NON !", 330, (255, 110, 110), 90)
    elif i == 2:
        im = decor.bg("final", NOW); d = ImageDraw.Draw(im)
        big(d, "STOP", 220, (255, 110, 110), 100)
        big(d, "NE JAMAIS PAYER", 380, WHITE, 52); big(d, "POUR « DÉBLOQUER »", 450, GOLD, 50)
        if lt > 3.6: big(d, "L'argent ne revient pas.", 560, WHITE, 38)
    elif i == 3:
        im = decor.bg("board", NOW); d = ImageDraw.Draw(im); f = font(34)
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
        im = decor.bg("final", NOW); d = ImageDraw.Draw(im)
        banner(d, "QUE FAIRE ?", 170, (36, 52, 92), 40)
        items = [(1.0, "1. Ne plus rien verser"), (2.6, "2. Garder toutes les preuves"), (4.4, "3. Prévenir sa banque"), (5.8, "4. Porter plainte + signaler")]
        y = 320
        for a, txt in items:
            if lt >= a:
                d.rounded_rectangle([70, y, 650, y + 90], 20, fill=(20, 20, 28), outline=GOLD, width=3)
                d.text((100, y + 45), txt, font=font(34), fill=WHITE, anchor="lm")
            y += 120
    elif i == 5:
        im = decor.bg("final", NOW); d = ImageDraw.Draw(im)
        banner(d, "LE SAVAIS-TU ?", 200, (36, 52, 92), 40)
        big(d, "AVANT de verser :", 380, WHITE, 46); big(d, "vérifie que l'intermédiaire", 450, WHITE, 38)
        big(d, "est AUTORISÉ", 515, GOLD, 52); big(d, "dans ton pays", 580, WHITE, 38)
    elif i == 6:
        im = dim(decor.bg("room", NOW), 0.35); d = ImageDraw.Draw(im)
        banner(d, "TROIS JOURS PLUS TARD", 150, (36, 52, 92), 32)
        R.person(d, 220, 740, "max", False, tt)
        phone(d, 500, 640, 0.75, [("Numéro inconnu", INK, 22), ("Appel entrant…", (90, 90, 100), 20)], ring=lt > 2.0, tt=tt)
    elif i == 7:
        im = decor.bg("final", NOW); d = ImageDraw.Draw(im)
        phone(d, 360, 560, 1.0, [("Appel en cours", (90, 90, 100), 22), ("« Cabinet de", INK, 30), ("récupération", INK, 30), ("de fonds »", INK, 30)])
        if lt > 3.0: big(d, "RÉCUPÉRATION DE FONDS ?", 900, GOLD, 40)
        if lt > 4.6: big(d, "« une petite avance »", 960, (255, 110, 110), 36)
    else:
        im = dim(decor.bg("room", NOW), 0.35); d = ImageDraw.Draw(im)
        R.person(d, 360, 720, "max", talking("max", tt), tt, "phone")
        badge(d, 360, 590, "− ??? €", (255, 110, 110), 28)
    return im, d, acc

# ---------- scènes ajoutées en version 2 (nouvelles répliques) ----------
def okey(key): return next(c for c in CLIPS if c.get("key") == key)

def at(ws, frag, default=0.0):
    """Début du premier mot qui contient frag (minutage resserré)."""
    frag = frag.lower()
    for w, a, b in ws:
        if frag in w.lower(): return a
    return default

def pop_in(lt, a, dur=0.25): return ease((lt - a) / dur)

def tick(d, x, y, s=1.0, col=RED):
    d.line([(x - 18 * s, y), (x - 4 * s, y + 16 * s), (x + 22 * s, y - 18 * s)], fill=col, width=int(9 * s))

def car(d, x, y):
    d.rounded_rectangle([x - 110, y - 20, x + 110, y + 40], 24, fill=RED, outline=INK, width=4)
    d.polygon([(x - 60, y - 20), (x - 30, y - 60), (x + 40, y - 60), (x + 70, y - 20)], fill=RED, outline=INK)
    d.polygon([(x - 46, y - 24), (x - 24, y - 52), (x + 34, y - 52), (x + 56, y - 24)], fill=(180, 220, 250))
    for wx in (x - 62, x + 62): d.ellipse([wx - 26, y + 14, wx + 26, y + 66], fill=INK); d.ellipse([wx - 10, y + 30, wx + 10, y + 50], fill=(200, 200, 200))

def watch(d, x, y, r=46):
    d.rectangle([x - 18, y - r - 34, x + 18, y + r + 34], fill=(120, 90, 30))
    d.ellipse([x - r, y - r, x + r, y + r], fill=GOLD, outline=INK, width=4)
    d.ellipse([x - r + 12, y - r + 12, x + r - 12, y + r - 12], fill=WHITE, outline=INK, width=2)
    d.line([(x, y), (x, y - r + 20)], fill=INK, width=4); d.line([(x, y), (x + 18, y)], fill=INK, width=4)

def bank(d, x, y, col=(90, 120, 170)):
    d.polygon([(x - 90, y - 40), (x, y - 100), (x + 90, y - 40)], fill=col, outline=INK)
    for cx in (x - 60, x - 20, x + 20, x + 60): d.rectangle([cx - 10, y - 36, cx + 10, y + 40], fill=WHITE, outline=INK, width=3)
    d.rectangle([x - 96, y + 40, x + 96, y + 58], fill=col, outline=INK, width=3)

def screen(d, box, title, amount, col, chart=False, lt=0):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, 18, fill=(24, 28, 40), outline=INK, width=4)
    d.text(((x0 + x1) / 2, y0 + 34), title, font=font(24), fill=(200, 200, 215), anchor="mm")
    d.text(((x0 + x1) / 2, y0 + 96), amount, font=font(44), fill=col, anchor="mm", stroke_width=3, stroke_fill=INK)
    if chart:
        pts = [(x0 + 24 + k * (x1 - x0 - 48) / 7, y1 - 30 - (k ** 1.6) * 9 * min(1, lt / 1.5)) for k in range(8)]
        d.line(pts, fill=GREEN, width=6)

def pyramid(d, rows, lt, t0, step, y0=330, red_last=False, karim_at=None):
    shown = 0
    for r in range(rows):
        if lt < t0 + r * step: break
        n = 2 ** r; y = y0 + r * 130; sz = max(20, 60 - 9 * r); gap = min(150, 640 / n)
        for j in range(n):
            x = W / 2 + (j - (n - 1) / 2) * gap
            s = pop_in(lt, t0 + r * step + j * 0.03, 0.2)
            col = (224, 123, 57) if r == 0 else ((214, 40, 40) if red_last and r == rows - 1 else (90, 120, 170))
            rr = sz * s
            d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=col, outline=INK, width=3)
        shown = r + 1
        d.text((40, y), f"{n}", font=font(30), fill=GOLD, anchor="lm")
    if karim_at is not None and lt >= karim_at:
        y = y0 + (rows - 1) * 130; n = 2 ** (rows - 1); gap = min(150, 640 / n); x = W / 2 + ((n - 1) - (n - 1) / 2) * gap
        k = ease((lt - karim_at) / 0.3)
        d.ellipse([x - 40 - 10 * k, y - 40 - 10 * k, x + 40 + 10 * k, y + 40 + 10 * k], outline=GOLD, width=7)
        badge(d, x - 80, y + 90, "KARIM", GOLD, 26)
    return shown

def NEW_e1(n, lt, tt, ws):
    im = decor.bg("room", NOW); d = ImageDraw.Draw(im); acc = "10 000 €"
    if n == 1:      # accroche : un voleur sans arme
        im = dim(decor.bg("room", NOW), 0.25); d = ImageDraw.Draw(im)
        R.person(d, 220, 760, "max", False, tt)
        sil = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sil)
        _victor(sd, 510, 760, False, tt)
        a = int(255 * min(1, 0.25 + lt / 4))
        sil = Image.merge("RGBA", (*[Image.new("L", (W, H), 15)] * 3, sil.split()[3].point(lambda v: min(v, a))))
        im.paste(sil, (0, 0), sil); d = ImageDraw.Draw(im); decor.table(d, NOW)
        badge(d, 220, 640, "10 000 €")
        if lt > at(ws, "phrase") - 0.1: big(d, "« ... »", 560, (255, 110, 110), 70)
        if at(ws, "arme") <= lt < at(ws, "effraction"): badge(d, 360, 470, "SANS ARME", (255, 110, 110), 32)
        elif at(ws, "effraction") <= lt < at(ws, "phrase") - 0.1: badge(d, 360, 470, "SANS EFFRACTION", (255, 110, 110), 32)
    elif n == 2:    # Victor a l'air riche
        im = decor.bg("final", NOW); d = ImageDraw.Draw(im)
        victor(d, 360, 640, False, tt)
        items = [("or", lambda: watch(d, 140, 380)), ("voiture", lambda: car(d, 560, 400)), ("photos", lambda: phone(d, 150, 830, 0.42, [("VACANCES", INK, 40), ("☀ ☀ ☀", (230, 150, 0), 60)]))]
        for frag, fn in items:
            if lt >= at(ws, frag): fn()
        if lt >= at(ws, "riche"): banner(d, "IL A L'AIR RICHE", 190, (36, 52, 92), 34)
        if lt >= at(ws, "exactement"): big(d, "= UNE MISE EN SCÈNE", 960, GOLD, 46)
        badge(d, 360, 520, "??? €", (200, 200, 210))
    elif n == 3:    # l'argent qui dort
        R.person(d, 220, 720, "max", False, tt); victor(d, 500, 720, talking("victor", tt), tt); decor.table(d, NOW)
        bank(d, 220, 400)
        if lt >= at(ws, "dort"):
            for k in range(3):
                zz = (lt * 1.2 + k * 0.33) % 1
                d.text((300 + 40 * zz + 20 * k, 330 - 120 * zz), "Z", font=font(int(30 + 20 * zz)), fill=WHITE, stroke_width=3, stroke_fill=INK)
        if lt >= at(ws, "meurt"): big(d, "FAIRE PEUR = TECHNIQUE", 230, (255, 110, 110), 40)
        badge(d, 500, 600, "??? €", (200, 200, 210)); badge(d, 220, 600, "10 000 €")
    elif n == 4:    # Max s'emballe
        R.person(d, 220, 720 - int(18 * abs(math.sin(tt * 9))), "max", talking("max", tt), tt); victor(d, 500, 720, False, tt); decor.table(d, NOW)
        for k in range(8):
            ang = tt * 2 + k * 0.785; r = 150 + 20 * math.sin(tt * 5 + k)
            d.text((220 + r * math.cos(ang), 560 + r * 0.5 * math.sin(ang)), "€", font=font(40), fill=GOLD, anchor="mm", stroke_width=3, stroke_fill=INK)
        if lt >= at(ws, "mois"): big(d, "20 % / MOIS !", 300, GOLD, 70)
        badge(d, 220, 600, "10 000 €")
    elif n == 5:    # Léa : autorisé par qui ?
        R.person(d, 220, 720, "max", False, tt); R.person(d, 500, 730, "lea", talking("lea", tt), tt); decor.table(d, NOW)
        s = 1 + 0.08 * math.sin(tt * 8)
        if lt >= at(ws, "autoris"): big(d, "AUTORISÉ PAR QUI ?", 320, GOLD, int(52 * s))
        d.text((560, 520), "?", font=font(90), fill=WHITE, stroke_width=6, stroke_fill=INK)
        badge(d, 220, 600, "10 000 €")
    elif n == 6:    # Victor esquive + urgence
        R.person(d, 220, 720, "max", False, tt); victor(d, 500, 720, talking("victor", tt), tt); decor.table(d, NOW)
        badge(d, 220, 600, "10 000 €")
        a = at(ws, "trois")
        if lt < a: big(d, "PAS D'AUTORISATION…", 320, (255, 110, 110), 44)
        else:
            pul = 1 + 0.1 * abs(math.sin(tt * 10))
            big(d, "PLUS QUE 3 PLACES", 300, WHITE, int(52 * pul))
            if lt >= at(ws, "soir"):
                d.rounded_rectangle([170, 360, 550, 430], 20, fill=RED, outline=INK, width=4)
                left = max(0, 59 - int((lt - at(ws, "soir")) * 9))
                sfx("tick", key=("tick", left))
                d.text((360, 395), f"CE SOIR · 00:{left:02d}", font=font(34), fill=WHITE, anchor="mm")
    elif n == 7:    # les 3 signaux
        im = decor.bg("final", NOW); d = ImageDraw.Draw(im)
        banner(d, "LES 3 SIGNAUX D'ALARME", 180, RED, 36)
        rows = [("gain", "GAIN ÉNORME"), ("garantie", "« GARANTI »"), ("urgence", "URGENCE")]
        y = 320
        for frag, txt in rows:
            a = at(ws, frag); s = pop_in(lt, a)
            if s > 0:
                d.rounded_rectangle([90, y, 630, y + 100], 22, fill=(20, 20, 28), outline=GOLD, width=3)
                d.text((140, y + 50), txt, font=font(int(38 * (0.7 + 0.3 * s))), fill=WHITE, anchor="lm")
                d.rectangle([540, y + 22, 596, y + 78], outline=WHITE, width=4)
                if lt > a + 0.25: tick(d, 568, y + 50, 1.1)
            y += 130
        if lt >= at(ws, "ensemble"): big(d, "LES 3 = ARNAQUE", 760, (255, 110, 110), 60)
    elif n == 8:    # solde affiché vs vrai compte
        im = decor.bg("final", NOW); d = ImageDraw.Draw(im); acc = "0 €"
        screen(d, (40, 260, 340, 560), "PLATEFORME", "10 000 €", (120, 230, 140), True, lt)
        if lt >= at(ws, "vrai"):
            s = pop_in(lt, at(ws, "vrai"))
            screen(d, (380, 260, 680, 560), "VRAI COMPTE", "0 €" if lt >= at(ws, "zéro") else "…", (255, 110, 110))
        if lt >= at(ws, "zéro"):
            big(d, "AFFICHÉ ≠ RÉEL", 700, GOLD, 64)
            d.line([(60, 300), (320, 540)], fill=RED, width=8)
    elif n == 9:    # il l'a dit à toute la famille
        acc = "2 000 €"
        R.person(d, 220, 720, "max", talking("max", tt), tt, "phone"); decor.table(d, NOW)
        for k, (nm, x, y) in enumerate((("COUSINE", 470, 300), ("VOISIN", 560, 430), ("KARIM", 470, 560))):
            a = at(ws, "famille") + k * 0.25 if nm != "KARIM" else at(ws, "Karim")
            if lt >= a:
                s = pop_in(lt, a)
                d.rounded_rectangle([x - 90, y - 34, x + 90, y + 34], 30, fill=WHITE if nm != "KARIM" else GOLD, outline=INK, width=4)
                d.text((x, y), nm, font=font(int(28 * (0.6 + 0.4 * s))), fill=INK, anchor="mm")
        badge(d, 220, 600, "Affiché : 12 000 €", (180, 200, 255), 24)
    return im, d, acc

def NEW_e2(n, lt, tt, ws):
    im = decor.bg("room", NOW); d = ImageDraw.Draw(im); acc = "2 000 €"
    if n == 1:      # accroche : le virement cache un secret
        im = dim(decor.bg("room", NOW), 0.4); d = ImageDraw.Draw(im)
        card(d, (110, 460, 610, 1010), "RELEVÉ · VIREMENT REÇU", [("MONTANT", "+ 2 000 €", GREEN), ("LIBELLÉ", "« Intérêts du mois »", INK), ("ÉMETTEUR", "", INK)])
        d.rectangle([138, 786, 420, 836], fill=(60, 60, 70)); d.text((279, 811), "? ? ? ? ?", font=font(30), fill=WHITE, anchor="mm")
        if lt >= at(ws, "prénom"):
            k = ease((lt - at(ws, "prénom")) / 0.3)
            d.ellipse([124 - 30 * (1 - k), 776, 436 + 30 * (1 - k), 846], outline=RED, width=6)
    elif n == 2:    # Max ne comprend pas
        R.person(d, 220, 720, "max", talking("max", tt), tt); karim(d, 500, 720, False, tt); decor.table(d, NOW)
        for k in range(3):
            y = 470 - 30 * abs(math.sin(tt * 4 + k))
            d.text((140 + 60 * k, y), "?", font=font(70), fill=WHITE, stroke_width=5, stroke_fill=INK)
        badge(d, 500, 600, "0 €", (255, 110, 110)); badge(d, 220, 600, "Affiché : 12 000 €", (180, 200, 255), 24)
    elif n == 3:    # Léa comprend le circuit
        im = decor.bg("final", NOW); d = ImageDraw.Draw(im)
        R.person(d, 360, 820, "lea", talking("lea", tt), tt)
        pts = [("KARIM", 130, 360, (124, 92, 200)), ("VICTOR", 360, 360, (40, 40, 48)), ("MAX", 590, 360, (224, 123, 57))]
        a1, a2 = at(ws, "Victor"), at(ws, "payer")
        for nm, x, y, c in pts: node(d, x, y, nm, c)
        if lt >= a1:
            p = ease((lt - a1) / 0.5); arrow(d, (200, 360), (200 + (290 - 200) * p, 360), GREEN, 8)
        if lt >= a2:
            p = ease((lt - a2) / 0.5); arrow(d, (430, 360), (430 + (520 - 430) * p, 360), GREEN, 8)
            d.text((360, 470), "5 000 € → 2 000 €", font=font(36), fill=GOLD, anchor="mm", stroke_width=4, stroke_fill=INK)
    elif n == 4:    # il faut toujours plus de clients
        im = decor.bg("final", NOW); d = ImageDraw.Draw(im)
        banner(d, "CLIENTS NÉCESSAIRES", 180, RED, 34)
        t0 = at(ws, "besoin"); step = max(0.6, (at(ws, "Puis") + 0.4 - t0) / 4)
        pyramid(d, 5, lt, t0, step)
        if lt >= at(ws, "Puis"): big(d, "TOUJOURS PLUS…", 1000, GOLD, 50)
    elif n == 5:    # les derniers arrivés perdent tout
        im = decor.bg("final", NOW); d = ImageDraw.Draw(im)
        pyramid(d, 5, lt + 99, 0, 0.1, red_last=lt >= at(ws, "derniers"), karim_at=at(ws, "Karim"))
        if lt >= at(ws, "écroule"):
            sh = int(8 * math.sin(tt * 50)) if lt < at(ws, "écroule") + 0.6 else 0
            banner(d, "LES DERNIERS PERDENT TOUT", 180 + sh, RED, 32)
    elif n == 6:    # Karim effondré
        base = decor.bg("room", NOW); bd = ImageDraw.Draw(base)
        karim(bd, 360, 720, talking("karim", tt), tt); decor.table(bd, NOW)
        im = gray(base) if lt > 0.6 else base; d = ImageDraw.Draw(im)
        badge(d, 360, 590, "− 5 000 €", (255, 110, 110), 32)
        if lt >= at(ws, "économies"): big(d, "TOUTES SES ÉCONOMIES", 330, WHITE, 48)
        ty = 700 + (lt * 120) % 60
        d.ellipse([380, ty, 394, ty + 20], fill=(90, 160, 240))
    elif n == 7:    # Max s'indigne
        R.person(d, 360 + int(6 * math.sin(tt * 45)), 720, "max", talking("max", tt), tt, "phone"); decor.table(d, NOW)
        big(d, "1 500 € ?!", 320, (255, 110, 110), int(84 * (1 + 0.1 * abs(math.sin(tt * 9)))))
        if lt >= at(ws, "propre"): big(d, "SON PROPRE ARGENT", 420, WHITE, 44)
        badge(d, 360, 590, "Affiché : 12 000 €", (180, 200, 255), 26)
    elif n == 8:    # Victor : payer des frais
        im = dim(decor.bg("room", NOW), 0.3); d = ImageDraw.Draw(im)
        victor(d, 360, 720, talking("victor", tt), tt)
        banner(d, "2e PIÈGE : LA PEUR", 170, RED, 34)
        if lt >= at(ws, "frais"):
            s = pop_in(lt, at(ws, "frais"))
            d.rounded_rectangle([120, 300, 600, 300 + int(130 * s)], 18, fill=WHITE, outline=INK, width=4)
            if s > 0.9: d.text((360, 335), "FRAIS DE DÉBLOCAGE", font=font(32), fill=INK, anchor="mm"); d.text((360, 390), "1 500 €", font=font(40), fill=RED, anchor="mm")
        if lt >= at(ws, "Sinon"): big(d, "SINON TOUT EST PERDU", 500, (255, 110, 110), 44)
    return im, d, acc

def NEW_e3(n, lt, tt, ws):
    im = decor.bg("room", NOW); d = ImageDraw.Draw(im); acc = "2 000 €"
    if n == 1:      # accroche : un seul clic
        im = dim(decor.bg("final", NOW), 0.2); d = ImageDraw.Draw(im)
        p = ease(lt / max(1.0, ws[-1][2])); cx, cy = 210 + int(170 * p), 860 - int(110 * p)
        d.rounded_rectangle([420, 700, 640, 790], 22, fill=GREEN, outline=INK, width=4); d.text((530, 745), "PAYER", font=font(38), fill=WHITE, anchor="mm")
        d.rounded_rectangle([cx - 70, cy - 44, cx + 70, cy + 44], 10, fill=(60, 110, 200), outline=INK, width=3); d.rectangle([cx - 46, cy - 16, cx - 12, cy + 8], fill=GOLD)
        if lt >= at(ws, "Mille"): badge(d, 530, 640, "− 1 500 €", (255, 110, 110), 30)
    elif n == 2:    # Max panique
        R.person(d, 220 + int(5 * math.sin(tt * 50)), 720, "max", talking("max", tt), tt, "phone"); R.person(d, 470, 730, "lea", False, tt); decor.table(d, NOW)
        if lt >= at(ws, "perds"): big(d, "JE PERDS TOUT !", 320, (255, 110, 110), 58)
        badge(d, 220, 600, "− 1 500 € ?", (255, 110, 110), 26)
    elif n == 3:    # Léa : l'équation
        im = decor.bg("final", NOW); d = ImageDraw.Draw(im)
        R.person(d, 360, 860, "lea", talking("lea", tt), tt)
        d.rounded_rectangle([60, 240, 660, 360], 20, fill=(20, 20, 28), outline=(255, 110, 110), width=4)
        d.text((360, 275), "S'IL PAIE", font=font(28), fill=(255, 110, 110), anchor="mm")
        d.text((360, 325), "− 8 000 €" + ("  − 1 500 €" if lt >= at(ws, "Plus") else ""), font=font(38), fill=WHITE, anchor="mm")
        if lt >= at(ws, "Plus") + 0.5:
            d.rounded_rectangle([60, 400, 660, 520], 20, fill=(20, 20, 28), outline=(120, 230, 140), width=4)
            d.text((360, 435), "S'IL NE PAIE PAS", font=font(28), fill=(120, 230, 140), anchor="mm")
            d.text((360, 485), "− 8 000 € (et c'est tout)", font=font(34), fill=WHITE, anchor="mm")
    elif n == 4:    # Karim : deux ans d'économies
        base = decor.bg("room", NOW); bd = ImageDraw.Draw(base); karim(bd, 360, 720, talking("karim", tt), tt); decor.table(bd, NOW)
        im = gray(base); d = ImageDraw.Draw(im)
        badge(d, 360, 590, "− 5 000 €", (255, 110, 110), 32)
        if lt >= at(ws, "Deux"):
            for k in range(24):
                if lt >= at(ws, "Deux") + k * 0.04:
                    x = 120 + (k % 8) * 62; y = 260 + (k // 8) * 62
                    d.rectangle([x, y, x + 50, y + 50], fill=WHITE, outline=INK, width=3); tick(d, x + 25, y + 25, 0.6, RED)
            big(d, "24 MOIS D'ÉCONOMIES", 480, WHITE, 44)
    elif n == 5:    # ce n'est pas une question d'intelligence
        im = decor.bg("final", NOW); d = ImageDraw.Draw(im)
        banner(d, "PAS UNE QUESTION D'INTELLIGENCE", 180, (36, 52, 92), 28)
        a1, a2 = at(ws, "envie"), at(ws, "peur")
        if lt >= a1:
            s = pop_in(lt, a1); d.rounded_rectangle([60, 300, 340, 620], 26, fill=(30, 90, 50), outline=INK, width=4)
            arrow(d, (200, 560), (200, 560 - int(170 * s)), GOLD, 14); d.text((200, 590), "ENVIE", font=font(32), fill=WHITE, anchor="mm")
        if lt >= a2:
            s = pop_in(lt, a2); d.rounded_rectangle([380, 300, 660, 620], 26, fill=(110, 30, 30), outline=INK, width=4)
            arrow(d, (520, 360), (520, 360 + int(170 * s)), WHITE, 14); d.text((520, 590), "PEUR", font=font(32), fill=WHITE, anchor="mm")
        if lt >= a1: big(d, "gagner vite", 690, (120, 230, 140), 40)
        if lt >= a2: big(d, "tout perdre", 750, (255, 110, 110), 40)
    elif n == 6:    # regret de Max
        im = dim(decor.bg("room", NOW), 0.45); d = ImageDraw.Draw(im)
        R.person(d, 360, 740, "max", talking("max", tt), tt)
        if lt >= at(ws, "vérifié"): big(d, "VÉRIFIER AVANT", 330, GOLD, int(60 * (0.8 + 0.2 * pop_in(lt, at(ws, "vérifié")))))
    elif n == 7:    # les victimes sont recontactées
        im = decor.bg("final", NOW); d = ImageDraw.Draw(im)
        banner(d, "ATTENTION", 170, RED, 40)
        for k, x in enumerate((150, 360, 570)):
            if lt >= 0.4 + k * 0.5:
                phone(d, x, 520, 0.45, [("INCONNU", INK, 40)], ring=True, tt=tt + k * 0.3)
        if lt >= at(ws, "savent"): big(d, "ILS VISENT LES VICTIMES", 830, GOLD, 42)
    elif n == 8:    # Léa : raccroche !
        R.person(d, 220, 720, "max", False, tt, "phone"); R.person(d, 520 - int(80 * ease(lt / 0.4)), 730, "lea", talking("lea", tt), tt); decor.table(d, NOW)
        big(d, "RACCROCHE !", 330, (255, 110, 110), int(70 * (1 + 0.1 * abs(math.sin(tt * 12)))))
    return im, d, acc

OLD = {"e1": scene_e1, "e2": scene_e2, "e3": scene_e3}[EP]
NEW = {"e1": NEW_e1, "e2": NEW_e2, "e3": NEW_e3}[EP]
def SCENE(i, lt, tt):
    key = CLIPS[i]["key"]
    if key.startswith("old"): return OLD(int(key[3:]), lt, tt)
    return NEW(int(key[3:]), lt, tt, CLIPS[i]["words"])

# ---------- personnages v2 (cast.py) : silhouettes distinctes, expressions, gestes ----------
import cast, decor
CURKEY = [None]
EMO = {
    "e1": {"new1": {"max": "neutral"}, "old2": {"max": "greedy"}, "new3": {"max": "neutral"}, "new4": {"max": "greedy"},
           "old3": {"lea": "suspicious"}, "new5": {"lea": "suspicious", "max": "greedy"}, "new6": {"max": "greedy"},
           "old5": {"max": "greedy"}, "old6": {"max": "greedy"}, "old7": {"max": "happy", "lea": "suspicious"},
           "old8": {"lea": "shocked"}, "old9": {"lea": "shocked"}, "new9": {"max": "happy"}},
    "e2": {"old0": {"max": "happy"}, "old3": {"max": "shocked", "karim": "shocked"}, "old2": {"karim": "neutral", "max": "shocked"}, "new2": {"max": "shocked", "karim": "sad"},
           "new3": {"lea": "shocked"}, "new6": {"karim": "sad"}, "old6": {"max": "scared"}, "old7": {"max": "scared"},
           "new7": {"max": "angry"}, "new8": {"victor": "smug"}, "old8": {"max": "scared"}},
    "e3": {"old0": {"max": "scared"}, "old1": {"lea": "angry", "max": "scared"}, "new2": {"max": "scared", "lea": "suspicious"},
           "new3": {"lea": "angry"}, "new4": {"karim": "sad"}, "new6": {"max": "sad"}, "old6": {"max": "sad"},
           "new8": {"lea": "shocked", "max": "scared"}, "old8": {"max": "neutral"}},
}[EP]
def emo(kind): return EMO.get(CURKEY[0], {}).get(kind)
def _bob(talk, tt, x): return int((7 if talk else 4) * math.sin(tt * (10 if talk else 3) + x * 0.01))
R.person = lambda d, x, y, kind, talk, tt, pose=None: cast.draw(d, kind, x, y + _bob(talk, tt, x), talk, tt, pose, emo(kind))
_victor = lambda d, x, y, talk, tt: cast.draw(d, "victor", x, y, talk, tt, None, emo("victor"))
_karim = lambda d, x, y, talk, tt: cast.draw(d, "karim", x, y, talk, tt, None, emo("karim"))
victor = lambda d, x, y, talk, tt: _victor(d, x, y + _bob(talk, tt, x), talk, tt)
karim = lambda d, x, y, talk, tt: _karim(d, x, y + _bob(talk, tt, x), talk, tt)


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

RECAP = {"e1": ["Gain énorme + garantie + urgence", "= ARNAQUE", "Solde affiché ≠ argent réel"],
         "e2": ["Ponzi : les « intérêts »", "= l'argent des nouveaux clients", "Les derniers arrivés perdent tout"],
         "e3": ["Ne jamais payer pour « débloquer »", "Vérifier l'autorisation", "AVANT de verser"]}[EP]

def end_card(tt):
    k = tt - (TOTAL - END)
    im = decor.bg("final", NOW); d = ImageDraw.Draw(im)
    header(d, "2 000 €")
    # 1) ce qu'il faut retenir (le sujet enseigné), 2) la question de suspense
    s = ease(k / 0.4)
    d.rounded_rectangle([50, 140, 670, 520], 26, fill=(20, 20, 28), outline=GOLD, width=4)
    banner(d, "CE QU'IL FAUT RETENIR", 120, (36, 52, 92), 30)
    for j, line in enumerate(RECAP):
        if k >= 0.3 + j * 0.5:
            sz = 34
            while d.textlength(line, font=font(sz)) > 580: sz -= 2
            d.text((W / 2, 250 + j * 85), line, font=font(int(sz * (0.8 + 0.2 * pop_in(k, 0.3 + j * 0.5)))), fill=GOLD if j == 1 else WHITE, anchor="mm")
    q = {"e1": ("QUI A PAYÉ", "TONTON MAX ?"), "e2": ("VA-T-IL", "PAYER ?"), "e3": ("VA-T-IL SE FAIRE AVOIR", "UNE 2e FOIS ?")}[EP]
    if k >= 2.0:
        p = 1 + 0.2 * (1 - ease((k - 2.0) / 0.25))
        big(d, q[0], 610, WHITE, int(48 * p)); big(d, q[1], 680, GOLD, int(56 * p))
    sc = 1 + 0.06 * math.sin(k * 6)
    f = font(int(40 * sc)); w = d.textlength(NEXT, font=f)
    d.rounded_rectangle([(W - w) / 2 - 30, 790, (W + w) / 2 + 30, 860], 34, fill=RED); d.text((W / 2, 825), NEXT, font=f, fill=WHITE, anchor="mm")
    d.text((W / 2, 950), "MR SECK", font=font(46), fill=GOLD, anchor="mm")
    d.text((W / 2, 1000), "Abonne-toi pour la suite", font=font(26), fill=WHITE, anchor="mm")
    d.text((W / 2, 1220), "Histoire fictive · Contenu éducatif, pas un conseil en investissement", font=font(17), fill=(200, 200, 210), anchor="mm")
    return im

SHAKE = {"e1": {"old5", "old6", "new6", "new8"}, "e2": {"old1", "old3", "old7", "new5", "new7"}, "e3": {"old1", "old2", "new2", "new8"}}[EP]
HOOK = {"e1": ("CE SOIR, ON VA LE VOLER", "SANS ARME. AVEC UNE PHRASE."),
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

GAGS = {
    "e1": {"old0": ("Tonton Max a déjà choisi sa Ferrari.", 0.35),
           "new2": ("Montre en or… louée à la journée ?", 0.55),
           "new4": ("Dans sa tête, Max a déjà démissionné.", 0.35),
           "new5": ("Léa 1 – Victor 0", 0.6),
           "new6": ("« 3 places »… comme hier. Et avant-hier.", 0.5),
           "old7": ("Spoiler : non.", 0.35),
           "new9": ("Le groupe de la famille ne s'en remettra pas.", 0.4)},
    "e2": {"new2": ("Karim, mécène de Tonton ? Pas vraiment.", 0.5),
           "new4": ("Au 31e niveau : plus d'un milliard de clients.", 0.6),
           "old6": ("Enfin une bonne idée, Tonton !", 0.4),
           "new7": ("Payer pour récupérer son argent. Génial.", 0.5),
           "new8": ("Victor : 0 diplôme, 100 % baratin.", 0.35)},
    "e3": {"new2": ("Logique de Tonton : perdre plus pour perdre moins.", 0.35),
           "new3": ("Léa, ministre des Finances de la famille.", 0.6),
           "new6": ("Mieux vaut tard que… encore plus tard.", 0.4),
           "old8": ("Tonton… NON !", 0.3)},
}[EP]
EMPH = {"euros", "mille", "cent", "cents", "zéro", "garanti", "garantie", "arnaque", "ponzi", "stop", "jamais",
        "karim", "urgence", "tout", "victor", "frais", "bloqué", "perdu", "raccroche"}

def note(im, txt, a):
    """Petit papier jaune penché qui rebondit (le gag)."""
    f = font(26); w = int(ImageDraw.Draw(im).textlength(txt, font=f)) + 44
    n = Image.new("RGBA", (w, 64), (255, 236, 140, 255)); nd = ImageDraw.Draw(n)
    nd.rectangle([0, 0, w - 1, 63], outline=INK, width=3); nd.text((w / 2, 32), txt, font=f, fill=INK, anchor="mm")
    sc = 0.5 + 0.62 * ease(a / 0.18) - 0.12 * ease((a - 0.18) / 0.15)
    n = n.resize((max(1, int(w * sc)), max(1, int(64 * sc)))).rotate(-3 + 2 * math.sin(a * 3), expand=True, resample=Image.BICUBIC)
    im.paste(n, (int(W / 2 - n.width / 2), int(1150 - n.height / 2)), n)

def focus_lines(im, tt, strength=1.0):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    for j in range(36):
        ang = j * math.tau / 36 + 0.05 * math.sin(tt * 20 + j)
        r0 = 470 + 60 * abs(math.sin(j * 1.7 + tt * 13))
        cx, cy = W / 2, H / 2 - 60
        od.line([(cx + r0 * math.cos(ang), cy + r0 * math.sin(ang) * 1.5), (cx + 900 * math.cos(ang), cy + 900 * math.sin(ang) * 1.5)],
                fill=(255, 255, 255, int(110 * strength)), width=4)
    im.paste(ov, (0, 0), ov)

def particles(d, tt):
    for j in range(16):
        x = (j * 97 + 40 * math.sin(tt * 0.8 + j)) % W
        y = H - ((tt * (30 + j * 3) + j * 151) % H)
        r = 2 + j % 3
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 220, 130) if j % 2 else (200, 200, 230))

LAST = {"acc": None, "k": -1}
def money(txt):
    try: return int("".join(ch for ch in txt if ch.isdigit()) or 0) * (-1 if "−" in txt else 1)
    except Exception: return None

def frame(tt):
    global NOW, SHOT, SHOT_T0
    NOW = tt
    if tt >= TOTAL - END:
        SHOT, SHOT_T0 = -1, TOTAL - END
        sfx("sting", TOTAL - END, key="sting")
        im = end_card(tt); particles(ImageDraw.Draw(im), tt); return im
    k = pos(tt); i, lt = ORDER[k], tt - STARTS[k]; dur = max(CLIPS[i]["dur"], 0.1); key = CLIPS[i]["key"]
    SHOT, SHOT_T0 = k, STARTS[k]
    if k == 0: sfx("boom", 0.0, key="hook")
    else: sfx("whoosh", max(0, STARTS[k] - 0.12), key=("wh", k))
    if key in SHAKE and k > 0: sfx("boom", STARTS[k] + 0.02, key=("shake", k))
    CURKEY[0] = key
    im, d, acc = SCENE(i, lt, tt)
    # compteur : « ka-ching » quand il monte, sifflet quand il descend
    if acc and LAST["acc"] and acc != LAST["acc"] and LAST["k"] == k:
        a0, a1 = money(LAST["acc"]), money(acc)
        if a0 is not None and a1 is not None:
            sfx("cash" if a1 > a0 else "fall", key=("acc", k))
    LAST["acc"], LAST["k"] = acc, k
    if k == 0: im = dim(im, 0.15)
    # caméra : zoom lent + coup de zoom au changement de plan + « punch » sur les mots forts
    z = 1.0 + 0.10 * min(1.0, lt / dur) + 0.09 * (1 - ease(lt / 0.3))
    for w, a, b in CLIPS[i]["words"]:
        if w.lower().strip(".,:;?!…«» ") in EMPH and a <= lt < a + 0.3: z += 0.05 * (1 - ease((lt - a) / 0.3))
    if k == 0: z = 1.2 - 0.12 * ease(lt / dur)
    ox = oy = 0
    if key in SHAKE and k > 0 and lt < 0.6:
        amp = 18 * (1 - lt / 0.6); ox, oy = int(amp * math.sin(lt * 90)), int(amp * math.cos(lt * 70))
    z = max(z, 1.04)
    cw, ch = W / z, H / z
    sway = 10 * math.sin(tt * 0.9)
    cx = min(max(W / 2 + ox + sway, cw / 2), W - cw / 2); cy = min(max(H / 2 - 40 + oy, ch / 2), H - ch / 2)
    im = im.resize((W, H), Image.BILINEAR, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
    if k > 0 and lt < 0.16:  # transition : glissé rapide avec traits de vitesse
        p = ease(lt / 0.16); off = int((1 - p) * W * 0.45)
        base = Image.new("RGB", (W, H), (20, 20, 28)); base.paste(im, (off, 0)); im = base
        bd = ImageDraw.Draw(im)
        for j in range(10):
            y = 80 + j * 120 + (j * 37) % 50
            bd.line([(0, y), (off + 60, y)], fill=(255, 255, 255), width=3)
    if (key in SHAKE and k > 0 and lt < 0.9) or k == 0:
        focus_lines(im, tt, 1.0 if k == 0 else 1 - lt / 0.9)
    d = ImageDraw.Draw(im)
    particles(d, tt)
    if k == 0:  # ouverture choc
        pop_ = 1 + 0.25 * (1 - ease(lt / 0.25))
        s0 = 54
        while d.textlength(HOOK[0], font=font(s0)) > W - 50: s0 -= 2
        big(d, HOOK[0], 300, WHITE, int(s0 * pop_))
        size = 40
        while d.textlength(HOOK[1], font=font(size)) > W - 50: size -= 2
        big(d, HOOK[1], 370, GOLD, int(size * pop_))
        if int(tt * 4) % 2 == 0: d.rectangle([6, 6, W - 7, H - 7], outline=RED, width=10)
    header(d, acc or "2 000 €", (255, 110, 110) if acc and acc.startswith("0") else GOLD)
    if k == 1 and lt < 2.5: banner(d, TITLE, 160, RED, 28)
    if k <= 1 and EP == "e1": d.text((W / 2, 1230), "Histoire fictive", font=font(20), fill=(220, 220, 230), anchor="mm")
    if talking("seck", tt): voice_tag(d, tt)
    caption(d, tt)
    if key in GAGS:
        txt, frac = GAGS[key]; a = lt - frac * dur
        if a >= 0:
            sfx("boing", key=("gag", k)); note(im, txt, a)
    return im

def main():
    out = sys.argv[2]
    tmp = out + ".video.mp4"
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-t", f"{TOTAL:.2f}", tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for k in range(int(TOTAL * FPS)): p.stdin.write(frame(k / FPS).tobytes())
    p.stdin.close(); p.wait()
    # piste d'effets sonores + musique
    import fx, wave
    import numpy as np
    trk = fx.build_track(EV, TOTAL)
    sfxwav = out + ".sfx.wav"
    with wave.open(sfxwav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(fx.SR)
        w.writeframes((np.clip(trk, -1, 1) * 32767).astype("<i2").tobytes())
    files = [os.path.join(ADIR, CLIPS[i]["file"]) for i in ORDER]
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", tmp]
    for f in files: cmd += ["-i", f]
    cmd += ["-i", sfxwav]
    n = len(files)
    parts = [f"[{k + 1}:a]aresample=44100,pan=stereo|c0=c0|c1=c0,adelay={int(STARTS[k] * 1000)}|{int(STARTS[k] * 1000)}[a{k}]" for k in range(n)]
    fc = ";".join(parts) + ";" + "".join(f"[a{k}]" for k in range(n)) + f"amix=inputs={n}:normalize=0,apad[vo];"
    fc += f"[{n + 1}:a]volume=0.8[fx];[vo][fx]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]"
    cmd += ["-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
            "-movflags", "+faststart", "-t", f"{TOTAL:.2f}", out]
    subprocess.run(cmd, check=True)
    os.remove(tmp); os.remove(sfxwav)
    print(f"{out} — {TOTAL:.1f} s — {len(EV)} effets sonores")

if __name__ == "__main__":
    main()
