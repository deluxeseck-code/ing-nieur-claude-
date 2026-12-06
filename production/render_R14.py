"""EXPLIQUÉ n° 14 au format REC : « Tu pars pour trois trucs et tu ressors avec un chariot plein : les courses sans plan » (06/12/2026).
Script à haute rétention (D-015), public d'abord (D-018). Voix Kev (audio_X18, 11 clips, 1 519 crédits validés). Histoire inventée (Sofia et Mehdi).
Sources : Xu, Schwarz & Wyer, PNAS 112 (2015) « Hunger promotes acquisition of nonfood objects » ; ADEME / SDES : environ 19 kg de
nourriture encore mangeable jetés par personne et par an en France ; Cultures & Santé (2012) : premiers prix souvent en haut ou en bas
des rayons. Aucun montant de ticket inventé : on montre un ticket long, puis un ticket court.
Style : D-016 (une action visible par idée, un plan par phrase), D-017 (adultes, palette sobre, étalonnage).
Aucune mention à l'image : elles vont dans la légende. Tout est dessiné par code (D-001).
Usage : python3 render_R14.py SORTIE.mp4
"""
import math, sys, random
from PIL import Image, ImageDraw
from render_R11 import *          # helpers R09/R10/R11 : personnages adultes, documents, téléphone, étalonnage
import render_R09 as R9

R9.SUITS["sofia"] = (110, 74, 80); R9.SKINS["sofia"] = (206, 156, 120)
R9.SUITS["mehdi"] = (66, 88, 86); R9.SKINS["mehdi"] = (168, 116, 84)

KEYW = {"trois", "trucs,", "chariot", "plein", "ticket", "pique", "volonté.", "plan.", "sofia", "mehdi.", "samedi,", "18", "mangé,",
        "liste.", "place.", "mauvaise", "idée.", "2015", "faim,", "plus.", "objets", "promo", "deux.", "trois.", "un.", "économie",
        "façon.", "caisse,", "long", "prévu.", "soir,", "repas.", "livrer.", "jettent", "l'ademe,", "19", "kilos", "mangeable", "choses.",
        "un", "dimanche", "dix", "minutes", "semaine.", "deux", "liste", "partagée", "téléphone,", "mangent", "partir.", "haut", "bas.",
        "premiers", "prix", "yeux.", "règle", "craquer", "plaisir", "chacun,", "hors", "résultat", "léger,", "poubelle.", "envoie",
        "courses.", "toi,", "improvises", "commentaire,", "abonne-toi.", "économies,", "avant", "magasin."}
HOLD = {k: 0.25 for k in range(10)}

PLAN_DEF = [(0, None, 1, "hook"), (0, "Ce", 1, "willpower"),
            (1, None, 1, "couple"), (1, "Ils", 1, "hungry"),
            (2, None, 1, "study"), (2, "Même", 1, "objects"),
            (3, None, 1, "promo"), (3, "Une", 2, "rule"),
            (4, None, 1, "checkout"), (4, "soir", 1, "dinner"), (4, "Alors", 1, "delivery"),
            (5, None, 1, "bin"), (5, "Selon", 1, "ademe"),
            (6, None, 1, "three"), (6, "Un", 1, "menu"),
            (7, None, 1, "list"), (7, "mangent", 1, "eat"),
            (8, None, 1, "shelves"), (8, "premiers", 1, "prices"),
            (9, None, 1, "treat"), (9, "Résultat", 1, "result"),
            (10, None, 1, "share"), (10, "toi,", 1, "ask"), (10, "Dis-le", 1, "comment"), (10, "Parce", 1, "loop")]

# ---------- personnages ----------
def sofia(d, x, feet, h=400, eyes="dot", mouth="smile", look=0.0, **kw):
    return person(d, x, feet, h, "sofia", eyes, mouth, look, "bob", (40, 28, 24), **kw)
def mehdi(d, x, feet, h=400, eyes="dot", mouth="smile", look=0.0, **kw):
    return person(d, x, feet, h, "mehdi", eyes, mouth, look, "short", (22, 18, 16), **kw)

# ---------- objets ----------
FOOD = ("milk", "apple", "bread", "jar", "chips", "box", "bottle", "tomato", "choc", "box", "apple", "milk", "chips", "jar")
def item(d, kind, x, y, s=1.0):
    """Petit produit dessiné, centré en (x, y)."""
    if kind == "milk":
        d.rectangle([x - 16 * s, y - 30 * s, x + 16 * s, y + 30 * s], fill=(236, 236, 240)); d.polygon([(x - 16 * s, y - 30 * s), (x, y - 44 * s), (x + 16 * s, y - 30 * s)], fill=(96, 130, 170))
    elif kind == "apple":
        d.ellipse([x - 20 * s, y - 20 * s, x + 20 * s, y + 20 * s], fill=(176, 70, 66)); d.line([(x, y - 20 * s), (x + 4 * s, y - 32 * s)], fill=(80, 60, 40), width=max(2, int(4 * s)))
    elif kind == "bread":
        d.rounded_rectangle([x - 46 * s, y - 14 * s, x + 46 * s, y + 14 * s], int(14 * s), fill=(196, 150, 96))
        for j in range(3): d.line([(x - 26 * s + j * 22 * s, y - 8 * s), (x - 16 * s + j * 22 * s, y + 8 * s)], fill=(160, 116, 70), width=max(2, int(3 * s)))
    elif kind == "jar":
        d.rounded_rectangle([x - 20 * s, y - 24 * s, x + 20 * s, y + 28 * s], int(8 * s), fill=(176, 92, 70)); d.rectangle([x - 22 * s, y - 34 * s, x + 22 * s, y - 22 * s], fill=GOLD)
        d.rectangle([x - 20 * s, y - 6 * s, x + 20 * s, y + 10 * s], fill=(236, 230, 214))
    elif kind == "chips":
        d.polygon([(x - 22 * s, y - 34 * s), (x + 22 * s, y - 34 * s), (x + 28 * s, y + 34 * s), (x - 28 * s, y + 34 * s)], fill=(200, 160, 70)); d.ellipse([x - 12 * s, y - 10 * s, x + 12 * s, y + 14 * s], fill=(176, 70, 66))
    elif kind == "box":
        d.rectangle([x - 24 * s, y - 36 * s, x + 24 * s, y + 36 * s], fill=(110, 130, 160)); d.ellipse([x - 14 * s, y - 14 * s, x + 14 * s, y + 14 * s], fill=(226, 200, 120))
    elif kind == "bottle":
        d.rounded_rectangle([x - 14 * s, y - 20 * s, x + 14 * s, y + 40 * s], int(6 * s), fill=(86, 130, 100)); d.rectangle([x - 6 * s, y - 40 * s, x + 6 * s, y - 20 * s], fill=(86, 130, 100))
    elif kind == "tomato":
        d.ellipse([x - 18 * s, y - 16 * s, x + 18 * s, y + 18 * s], fill=(196, 76, 60)); d.polygon([(x - 8 * s, y - 16 * s), (x, y - 24 * s), (x + 8 * s, y - 16 * s)], fill=(90, 130, 80))
    elif kind == "choc":
        d.rounded_rectangle([x - 34 * s, y - 16 * s, x + 34 * s, y + 16 * s], int(4 * s), fill=(110, 70, 50)); d.rectangle([x - 34 * s, y - 16 * s, x - 10 * s, y + 16 * s], fill=(200, 60, 70))
    elif kind == "sock":
        d.rounded_rectangle([x - 12 * s, y - 34 * s, x + 12 * s, y + 14 * s], int(6 * s), fill=(150, 120, 170)); d.rounded_rectangle([x - 12 * s, y, x + 32 * s, y + 22 * s], int(10 * s), fill=(150, 120, 170))
    elif kind == "lamp":
        d.polygon([(x - 18 * s, y - 34 * s), (x + 18 * s, y - 34 * s), (x + 30 * s, y - 6 * s), (x - 30 * s, y - 6 * s)], fill=(226, 200, 140)); d.rectangle([x - 3 * s, y - 6 * s, x + 3 * s, y + 26 * s], fill=(80, 80, 90))
        d.rectangle([x - 18 * s, y + 24 * s, x + 18 * s, y + 32 * s], fill=(80, 80, 90))
    elif kind == "mug":
        d.rounded_rectangle([x - 20 * s, y - 22 * s, x + 16 * s, y + 24 * s], int(6 * s), fill=(110, 150, 170)); d.arc([x + 6 * s, y - 12 * s, x + 32 * s, y + 14 * s], -90, 90, fill=(110, 150, 170), width=max(3, int(6 * s)))
    elif kind == "egg":
        d.ellipse([x - 14 * s, y - 20 * s, x + 14 * s, y + 18 * s], fill=(240, 226, 200))

def cart(d, x, base, s=1.0, fill=0.0, kinds=FOOD, seed=3):
    """Chariot de profil ; fill 0 vide, 1 plein, > 1 déborde."""
    x0, x1, top, bot = x - 150 * s, x + 140 * s, base - 270 * s, base - 110 * s
    rnd = random.Random(seed); n = int(max(0, fill) * 16)
    for j in range(n):   # produits empilés dans et au-dessus du panier
        layer = j // 6; px = x0 + 30 * s + ((j % 6) * 48 + rnd.uniform(-8, 8)) * s
        py = top + 24 * s - layer * 52 * s + rnd.uniform(-6, 6) * s
        item(d, kinds[j % len(kinds)], px, py, 0.95 * s)
    d.polygon([(x0, top), (x1, top), (x1 - 30 * s, bot), (x0 + 24 * s, bot)], outline=(170, 176, 186), width=max(3, int(6 * s)))
    for j in range(1, 7):
        xx = x0 + (x1 - x0) * j / 7; d.line([(xx, top), (xx - 4 * s, bot)], fill=(150, 156, 166), width=max(2, int(3 * s)))
    for j in range(1, 3):
        yy = top + (bot - top) * j / 3; d.line([(x0 + 10 * s * j, yy), (x1 - 12 * s * j, yy)], fill=(150, 156, 166), width=max(2, int(3 * s)))
    d.line([(x0, top), (x0 - 40 * s, top - 40 * s)], fill=(170, 176, 186), width=max(4, int(8 * s)))
    d.rounded_rectangle([x0 - 60 * s, top - 52 * s, x0 - 20 * s, top - 34 * s], int(8 * s), fill=(150, 60, 60))
    d.line([(x0 + 24 * s, bot), (x0 + 30 * s, base - 30 * s), (x1 - 40 * s, base - 30 * s), (x1 - 30 * s, bot)], fill=(150, 156, 166), width=max(3, int(6 * s)))
    for wx in (x0 + 40 * s, x1 - 50 * s): d.ellipse([wx - 18 * s, base - 30 * s, wx + 18 * s, base + 6 * s], fill=(40, 40, 48))
    return x0, top, x1, bot

def basket(d, x, y, s=1.0, n=0, kinds=("bread", "milk", "apple")):
    for j in range(n): item(d, kinds[j % len(kinds)], x - 50 * s + j * 50 * s, y - 20 * s, 1.1 * s)
    d.arc([x - 80 * s, y - 120 * s, x + 80 * s, y + 40 * s], 180, 360, fill=(150, 60, 60), width=max(4, int(10 * s)))
    d.polygon([(x - 110 * s, y - 20 * s), (x + 110 * s, y - 20 * s), (x + 86 * s, y + 90 * s), (x - 86 * s, y + 90 * s)], fill=(160, 66, 64))
    for j in range(5): d.line([(x - 90 * s + j * 45 * s, y), (x - 70 * s + j * 35 * s, y + 80 * s)], fill=(120, 46, 46), width=max(2, int(4 * s)))

def ticket(d, x, y0, length, s=1.0, floor_y=None):
    """Ticket de caisse qui se déroule vers le bas puis s'étale au sol."""
    w = 120 * s; floor_y = floor_y or H - 160
    vert = min(length, floor_y - y0); rest = max(0, length - vert)
    d.rectangle([x - w / 2, y0, x + w / 2, y0 + vert], fill=(244, 242, 236))
    for j in range(int(vert // (22 * s))):
        yy = y0 + 18 * s + j * 22 * s; d.line([(x - w / 2 + 12 * s, yy), (x + w / 2 - 12 * s - (j * 37 % 40) * s, yy)], fill=(170, 170, 176), width=max(2, int(3 * s)))
    if rest > 0:
        d.rectangle([x - w / 2, floor_y - w / 2 + 40, x - w / 2 + min(rest, W), floor_y + w / 2 - 20], fill=(244, 242, 236))
        for j in range(int(min(rest, W) // (22 * s))): d.line([(x - w / 2 + 14 * s + j * 22 * s, floor_y - 10), (x - w / 2 + 14 * s + j * 22 * s, floor_y + 30)], fill=(170, 170, 176), width=2)
    else:
        for j in range(int(w // (16 * s))): d.polygon([(x - w / 2 + j * 16 * s, y0 + vert), (x - w / 2 + (j + 0.5) * 16 * s, y0 + vert + 8 * s), (x - w / 2 + (j + 1) * 16 * s, y0 + vert)], fill=(244, 242, 236))

def bin_(d, x, base, s=1.0, fill=0.0, open_=True):
    d.polygon([(x - 80 * s, base - 220 * s), (x + 80 * s, base - 220 * s), (x + 64 * s, base), (x - 64 * s, base)], fill=(96, 100, 108))
    for j in range(4): d.line([(x - 50 * s + j * 33 * s, base - 200 * s), (x - 42 * s + j * 28 * s, base - 16 * s)], fill=(80, 84, 92), width=max(3, int(5 * s)))
    if fill > 0:
        for j in range(int(fill * 7)): item(d, ("bread", "tomato", "jar", "apple", "milk", "egg", "box")[j], x - 50 * s + (j % 4) * 34 * s, base - 226 * s - (j // 4) * 30 * s, 0.8 * s)
    if open_: d.polygon([(x - 86 * s, base - 222 * s), (x - 70 * s, base - 300 * s), (x + 30 * s, base - 320 * s), (x + 86 * s, base - 236 * s)], fill=(110, 114, 122))
    else: d.rounded_rectangle([x - 88 * s, base - 236 * s, x + 88 * s, base - 214 * s], int(8 * s), fill=(110, 114, 122))

def fridge(d, x, base, open_=0.0, n=6):
    d.rounded_rectangle([x - 110, base - 520, x + 110, base], 16, fill=(214, 216, 220))
    d.rectangle([x - 96, base - 504, x + 96, base - 16], fill=(236, 236, 230) if open_ > 0 else (200, 202, 208))
    if open_ > 0:
        for j in range(3): d.line([(x - 96, base - 380 + j * 120), (x + 96, base - 380 + j * 120)], fill=(170, 176, 186), width=4)
        for j in range(n): item(d, ("jar", "milk", "tomato", "box", "egg", "bottle")[j % 6], x - 60 + (j % 3) * 60, base - 410 + (j // 3) * 120, 0.9)
        d.polygon([(x + 110, base - 520), (x + 110 + 120 * open_, base - 490), (x + 110 + 120 * open_, base - 30), (x + 110, base)], fill=(196, 198, 204))
    else: d.rectangle([x + 70, base - 380, x + 80, base - 280], fill=(150, 154, 162))

# ---------- décors ----------
def aisle(im, tt, dim=0.0):
    """Allée de supermarché : rayonnage de fond, éclairage néon, carrelage."""
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, FLOOR + 40], fill=(112, 116, 122)); d.rectangle([0, FLOOR + 40, W, H], fill=(150, 150, 146))
    for j in range(0, W + 120, 120): d.line([(j, FLOOR + 40), (j - 120, H)], fill=(136, 136, 132), width=3)
    for j in range(3): d.rectangle([60 + j * 230, 70, 200 + j * 230, 86], fill=(236, 236, 226))
    d.rectangle([0, 220, W, 800], fill=(82, 86, 94))
    rnd = random.Random(7)
    for lv in range(4):
        y = 300 + lv * 130; d.rectangle([0, y + 60, W, y + 74], fill=(170, 172, 178))
        x = 10
        while x < W:
            w = rnd.randint(36, 70); h = rnd.randint(50, 96)
            col = rnd.choice(((150, 96, 84), (96, 120, 150), (176, 150, 96), (110, 140, 110), (160, 120, 140), (200, 196, 184)))
            d.rectangle([x, y + 60 - h, x + w - 6, y + 60], fill=col); x += w
    if dim: im.paste(Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), dim))
    return ImageDraw.Draw(im)

def kitchen(im, tt, dim=0.0):
    """Cuisine du couple : mur, fenêtre, plan de travail, table."""
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, FLOOR + 40], fill=(96, 90, 84)); d.rectangle([0, FLOOR + 40, W, H], fill=(70, 60, 54))
    for j in range(0, W, 60):
        for q in range(0, 160, 40): d.rectangle([j, 420 + q, j + 58, 458 + q], outline=(110, 104, 98), width=2)
    d.rectangle([60, 140, 300, 360], fill=(40, 48, 70), outline=(160, 150, 140), width=10); d.line([(180, 140), (180, 360)], fill=(160, 150, 140), width=6)
    d.rectangle([0, 580, W, 600], fill=(130, 110, 90)); d.rectangle([0, 600, W, FLOOR + 40], fill=(110, 92, 76))
    if dim: im.paste(Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), dim))
    return ImageDraw.Draw(im)

def table(d, cx=360, y=760, w=520):
    d.rounded_rectangle([cx - w / 2, y, cx + w / 2, y + 24], 8, fill=(124, 94, 72))
    d.rectangle([cx - w / 2 + 20, y + 24, cx - w / 2 + 36, y + 200], fill=(96, 72, 56)); d.rectangle([cx + w / 2 - 36, y + 24, cx + w / 2 - 20, y + 200], fill=(96, 72, 56))

def list_paper(d, x, y, s=1.0, rows=(), blank=False):
    w, h = 260 * s, 340 * s
    d.rounded_rectangle([x - w / 2 + 6, y - h / 2 + 8, x + w / 2 + 6, y + h / 2 + 8], int(10 * s), fill=(0, 0, 0))
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], int(10 * s), fill=PAPER)
    d.text((x, y - h / 2 + 36 * s), "LISTE", font=font(int(34 * s)), fill=INK, anchor="mm")
    for j in range(5):
        yy = y - h / 2 + (90 + j * 50) * s; d.line([(x - w / 2 + 24 * s, yy + 16 * s), (x + w / 2 - 24 * s, yy + 16 * s)], fill=(200, 210, 226), width=2)
        if j < len(rows): d.text((x - w / 2 + 30 * s, yy), rows[j], font=font(int(24 * s)), fill=INK, anchor="lm")
    if blank: d.text((x, y + 30 * s), "?", font=font(int(140 * s)), fill=(170, 170, 180), anchor="mm")
    return x - w / 2, y - h / 2, x + w / 2, y + h / 2

def scale_(d, x, base, s=1.0, txt=""):
    d.rounded_rectangle([x - 170 * s, base - 40 * s, x + 170 * s, base], int(12 * s), fill=(186, 188, 194))
    d.rounded_rectangle([x - 90 * s, base - 30 * s, x + 90 * s, base + 50 * s], int(10 * s), fill=(40, 44, 52))
    d.text((x, base + 10 * s), txt, font=font(int(40 * s)), fill=(150, 220, 170), anchor="mm")

def arrow(d, x0, y0, x1, y1, col=WHITE, w=10):
    d.line([(x0, y0), (x1, y1)], fill=col, width=w)
    ang = math.atan2(y1 - y0, x1 - x0); L = w * 2.6
    d.polygon([(x1 + math.cos(ang) * L * 0.6, y1 + math.sin(ang) * L * 0.6), (x1 + math.cos(ang + 2.3) * L, y1 + math.sin(ang + 2.3) * L), (x1 + math.cos(ang - 2.3) * L, y1 + math.sin(ang - 2.3) * L)], fill=col)

MENU = ("LUN · PÂTES TOMATE", "MAR · OMELETTE", "MER · RIZ POULET", "JEU · SOUPE", "VEN · RESTES")
LIST = ("PÂTES", "TOMATES", "OEUFS", "RIZ", "POULET")

def scene_raw(V, name, im, lt, dur, tt, s0):
    s, T = V.sfx, V.T
    d = ImageDraw.Draw(im)
    # ---------- clip 0 ----------
    if name == "hook":   # « Tu pars faire les courses pour trois trucs, et tu ressors avec un chariot plein et un ticket qui pique ? »
        d = aisle(im, tt, 0.2)
        a = tt - T(0, "chariot"); b = tt - T(0, "ticket"); c = tt - T(0, "pique")
        for j in range(6): s("recbeep", 0.05 + j * 0.13, key=("hb", j))   # rafale de bips de caisse dès la première image
        V.hook_sounds()
        if a < 0:
            n = min(3, int(lt / 0.25) + 1)
            basket(d, 360, 600, 1.5 * min(1.05, back(lt / 0.25)), n)
            tag(im, "3 TRUCS", 360, 250, lt - 0.05, WHITE, INK, 52, -3)
        else:
            f = min(1.7, 0.2 + 1.5 * ease(a / 0.9)); sh = 6 * math.sin(lt * 40) * max(0, 1 - a)
            cart(d, 300 + sh, FLOOR + 120, 1.45, f)
            for j in range(10): s("recbeep", T(0, "chariot") + j * 0.09, key=("cb", j))
            s("cine_hit", T(0, "chariot"))
            tag(im, "CHARIOT PLEIN", 330, 200, a, CORAL, WHITE, 46, -3)
            if b > 0:
                ticket(d, 600, 120, 1400 * ease(min(1, b / 0.9)), 1.0, FLOOR + 160); s("counter", T(0, "ticket")); s("slide_down", T(0, "ticket") + 0.1)
            if c > 0: E.slam_text(im, "AÏE", 470, 420, c, 96, RECRED, -6); s("hit", T(0, "pique"))
        im = pulse(im, 0.25 * abs(math.sin(lt * 6)))
    elif name == "willpower":   # « Ce n'est pas que tu manques de volonté. C'est que tu y vas sans plan. »
        d = night(im, tt, 3, 0.2)
        a = tt - T(0, "volonté"); b = tt - T(0, "plan")
        tag(im, "MANQUE DE VOLONTÉ ?", 360, 260, lt - 0.05, WHITE, INK, 44, -3); s("pop", s0 + 0.05)
        if a > 0: E.cross(d, 360, 260, 150, a / 0.3); s("scratch", T(0, "volonté") + 0.1)
        list_paper(d, 360, 600, 1.2, (), blank=True)
        if b > 0: E.slam_text(im, "TU Y VAS SANS PLAN", 360, 860, b, 50, GOLD, -3); s("slam", T(0, "plan"))
    # ---------- clip 1 ----------
    elif name == "couple":   # « Voici Sofia et Mehdi. Samedi, 18 heures. »
        d = kitchen(im, tt)
        sofia(d, 220, FLOOR + 140, 400, "dot", "smile", 0.4); mehdi(d, 500, FLOOR + 140, 420, "dot", "smile", -0.4)
        tag(im, "SOFIA", 220, 180, tt - T(1, "Sofia"), GOLD, INK, 40, -3); s("pop", T(1, "Sofia"))
        tag(im, "MEHDI", 500, 180, tt - T(1, "Mehdi"), GOLD, INK, 40, 3); s("pop", T(1, "Mehdi"))
        a = tt - T(1, "Samedi")
        if a > 0:
            k = back(a / 0.3)
            if k > 0.1: P.calendar(d, 600, 340, 0.7 * min(1.05, k), "SAM", "18 H"); s("ding", T(1, "Samedi"))
    elif name == "hungry":   # « Ils n'ont pas mangé, ils n'ont pas de liste. On verra sur place. »
        d = kitchen(im, tt, 0.1)
        a = tt - T(1, "liste"); b = tt - T(1, "verra")
        sofia(d, 200, FLOOR + 140, 400, "wide", "o", 0.4); mehdi(d, 520, FLOOR + 140, 420, "line", "flat", -0.4)
        tag(im, "PAS MANGÉ", 360, 200, lt - 0.05, CORAL, WHITE, 40, -3); s("boing", s0 + 0.1)
        for j in range(3):   # ventre qui gargouille
            r = 20 + ((lt * 60 + j * 20) % 60)
            d.arc([200 - r, 790 - r, 200 + r, 790 + r], 200, 340, fill=(220, 220, 230), width=3)
        if a > 0: tag(im, "PAS DE LISTE", 360, 290, a, WHITE, INK, 36, 3); s("buzzer", T(1, "liste"))
        if b > 0: bubble(im, "on verra sur place !", 470, 420, b, 32, "right"); s("plop", T(1, "verra"))
    # ---------- clip 2 ----------
    elif name == "study":   # « Mauvaise idée. Une étude publiée en 2015 a montré que quand on a faim, on achète plus. »
        a = tt - T(2, "2015"); b = tt - T(2, "faim"); c = tt - T(2, "plus")
        if b < 0:
            d = night(im, tt, 4, 0.2)
            E.slam_text(im, "MAUVAISE IDÉE", 360, 220, lt - 0.02, 60, CORAL, -3); s("buzzer", s0)
            if a > 0:
                k = back(a / 0.3)
                if k > 0.1: notice(d, 360, 600, 1.0 * min(1.05, k), "ÉTUDE 2015", "PNAS", (90, 96, 130)); s("pop", T(2, "2015"))
        else:
            d = aisle(im, tt, 0.15)
            f = 0.3 + (1.0 * ease(c / 1.0) if c > 0 else 0)
            cart(d, 460, FLOOR + 120, 1.15, f, seed=5)
            mehdi(d, 170, FLOOR + 140, 400, "wide", "o", 0.5)
            tag(im, "QUAND ON A FAIM", 360, 200, b, WHITE, INK, 40, -3); s("boing", T(2, "faim"))
            if c > 0:
                tag(im, "ON ACHÈTE PLUS", 360, 290, c, GOLD, INK, 44, 3)
                for j in range(5): s("recbeep", T(2, "plus") + j * 0.16, key=("sp", j))
    elif name == "objects":   # « Même des objets qui ne se mangent pas. »
        d = aisle(im, tt, 0.15)
        cart(d, 460, FLOOR + 120, 1.15, 1.3, seed=5)
        mehdi(d, 170, FLOOR + 140, 400, "wide", "o", 0.5)
        for j, kind in enumerate(("sock", "lamp", "mug")):
            c = lt - 0.2 - j * 0.35
            if c > 0:
                y = 120 + (330 - 120) * ease(min(1, c / 0.4))
                item(d, kind, 380 + j * 90, y, 1.8); s("plop", s0 + 0.2 + j * 0.35 + 0.4, key=("ob", j))
        E.slam_text(im, "ÇA NE SE MANGE PAS", 360, 860, tt - T(2, "mangent"), 46, CORAL, -3); s("hit", T(2, "mangent"))
    # ---------- clip 3 ----------
    elif name == "promo":   # « Au rayon, une promo : trois pots pour le prix de deux. Ils en prennent trois. Ils en voulaient un. »
        d = aisle(im, tt, 0.2)
        a = tt - T(3, "prennent"); b = tt - T(3, "voulaient")
        d.rectangle([60, 500, 460, 520], fill=(170, 172, 178))
        for j in range(3):
            if a > 0 and a > j * 0.15:   # les trois pots partent dans le chariot
                e = min(1, (a - j * 0.15) / 0.4); x = 140 + j * 120 + (520 - 140 - j * 120) * ease(e); y = 440 + 200 * ease(e) - 160 * math.sin(e * math.pi)
                s("pop", T(3, "prennent") + j * 0.15, key=("pp", j))
            else: x, y = 140 + j * 120, 440
            item(d, "jar", x, y, 2.0)
            if b > 0 and j > 0 and a > 0.6: E.cross(d, x, y, 90, (b - (j - 1) * 0.15) / 0.25)
        k = back((lt - 0.1) / 0.3)
        if k > 0.1:
            d.rounded_rectangle([160 - 110 * k, 280 - 50 * k, 160 + 110 * k, 280 + 50 * k], int(14 * k), fill=GOLD)
            d.text((160, 280), "3 POUR 2", font=font(int(40 * min(1, k))), fill=INK, anchor="mm")
        s("ding", s0 + 0.1)
        cart(d, 560, FLOOR + 160, 0.9, 0.2, seed=8)
        sofia(d, 230, FLOOR + 200, 330, "dot" if b < 0 else "line", "smile" if b < 0 else "flat", 0.6)
        if b > 0: tag(im, "ILS EN VOULAIENT 1", 360, 160, b, CORAL, WHITE, 40, -3); s("buzzer", T(3, "voulaient") + 0.3)
        else: tag(im, "PROMO", 470, 160, tt - T(3, "promo"), WHITE, INK, 44, -3)
    elif name == "rule":   # « Une promo n'est une économie que si tu l'aurais acheté de toute façon. »
        d = night(im, tt, 5, 0.2)
        tag(im, "UNE PROMO EST UNE ÉCONOMIE", 360, 200, lt - 0.05, WHITE, INK, 34, -3); s("pop", s0 + 0.05)
        a = tt - T(3, "si"); b = tt - T(3, "façon")
        if a > 0: tag(im, "SI TU L'AURAIS ACHETÉ QUAND MÊME", 360, 290, a, GOLD, INK, 30, 2); s("ding", T(3, "si"))
        item(d, "jar", 360, 520, 3.0)
        if b > 0:
            for j, (txt, col) in enumerate((("OUI = ÉCONOMIE", MINT), ("NON = DÉPENSE", CORAL))):
                c = b - j * 0.25
                if c > 0:
                    k = back(c / 0.3); yy = 720 + j * 100
                    if k > 0.1:
                        d.rounded_rectangle([360 - 230 * k, yy - 40 * k, 360 + 230 * k, yy + 40 * k], int(18 * k), fill=col)
                        d.text((360, yy), txt, font=font(int(40 * min(1, k))), fill=WHITE, anchor="mm")
                    s("stamp", T(3, "façon") + j * 0.25, key=("rl", j))
    # ---------- clip 4 ----------
    elif name == "checkout":   # « À la caisse, le ticket est bien plus long que prévu. »
        d = aisle(im, tt, 0.3)
        d.rectangle([0, 640, W, 700], fill=(60, 62, 70))   # tapis de caisse
        for j in range(12): xx = (j * 80 - lt * 160) % (W + 80) - 40; d.line([(xx, 644), (xx, 696)], fill=(80, 82, 92), width=4)
        for j in range(5):
            xx = (520 - j * 110 - lt * 160) % (W + 160) - 80; item(d, FOOD[j], xx, 610, 1.4)
        d.rounded_rectangle([560, 420, 700, 640], 14, fill=(150, 150, 160)); d.rectangle([576, 440, 684, 500], fill=(40, 60, 70))
        for j in range(int(dur / 0.35) + 1): s("recbeep", s0 + 0.1 + j * 0.35, key=("ck", j))
        a = tt - T(4, "long")
        L = 120 + 260 * lt + (900 * ease(min(1, a / 0.8)) if a > 0 else 0)
        ticket(d, 630, 500, L, 0.9, FLOOR + 170)
        sofia(d, 160, FLOOR + 200, 330, "wide" if a > 0 else "dot", "o" if a > 0 else "flat", 0.5)
        tag(im, "À LA CAISSE", 300, 200, lt - 0.05, WHITE, INK, 42, -3)
        if a > 0: E.slam_text(im, "PLUS LONG QUE PRÉVU", 290, 300, a, 34, CORAL, -3); s("counter", T(4, "long"))
    elif name == "dinner":   # « Et le soir, rien ne va ensemble pour faire un repas. »
        d = kitchen(im, tt, 0.45)
        table(d)
        for j, kind in enumerate(("jar", "chips", "lamp", "choc", "sock", "jar")):
            c = lt - 0.1 - j * 0.12
            if c > 0: item(d, kind, 160 + j * 80, 730 - 8 * (j % 2), 1.4); s("plop", s0 + 0.1 + j * 0.12, key=("dn", j))
        a = tt - T(4, "rien")
        mehdi(d, 540, FLOOR + 40, 360, "line", "flat", -0.5)
        tag(im, "LE SOIR", 360, 200, lt - 0.05, WHITE, INK, 42, -3)
        if a > 0:
            for j in range(3): d.text((200 + j * 140, 560 - 20 * math.sin(lt * 4 + j)), "?", font=font(80), fill=(220, 220, 230), anchor="mm")
            tag(im, "RIEN NE VA ENSEMBLE", 360, 300, a, CORAL, WHITE, 40, 2); s("buzzer", T(4, "rien"))
    elif name == "delivery":   # « Alors ils se font livrer. »
        d = kitchen(im, tt, 0.5)
        pressed = lt > 0.5
        phone_screen(d, 360, 560, 0.9, "LIVRAISON", (("PIZZA", INK), ("BURGER", INK), ("COMMANDER", INK)), hl=2)
        if pressed: s("click", s0 + 0.5); s("ring", s0 + 0.9)
        tag(im, "ALORS ON SE FAIT LIVRER", 360, 180, lt - 0.05, GOLD, INK, 38, -3)
    # ---------- clip 5 ----------
    elif name == "bin":   # « À la fin du mois, ils jettent ce qu'ils n'ont pas mangé. »
        d = kitchen(im, tt, 0.2)
        a = tt - T(5, "jettent")
        fridge(d, 180, FLOOR + 40, 1.0 if a > 0 else 0.0, 6 - int(min(4, max(0, a) / 0.35)))
        n = int(min(4, max(0, a) / 0.35))
        bin_(d, 600, FLOOR + 100, 1.0, n / 6)
        if a > 0:
            e = (a % 0.35) / 0.35
            if n < 4: item(d, ("jar", "tomato", "bread", "milk")[n], 220 + 380 * e, 420 - 140 * math.sin(e * math.pi) + 120 * e, 1.5)
            for j in range(4): s("fall", T(5, "jettent") + j * 0.35, key=("bn", j))
        P.calendar(d, 470, 300, 0.6, "30", "FIN DU MOIS")
        tag(im, "À LA FIN DU MOIS", 360, 160, lt - 0.05, WHITE, INK, 40, -3)
    elif name == "ademe":   # « Selon l'ADEME, chaque Français jette environ 19 kilos de nourriture encore mangeable par an. »
        d = night(im, tt, 6, 0.15)
        a = tt - T(5, "19"); b = tt - T(5, "mangeable")
        tag(im, "SELON L'ADEME", 360, 190, lt - 0.05, WHITE, INK, 40, -3); s("pop", s0 + 0.05)
        n = int(min(12, max(0, a) * 8)) if a > 0 else 2
        for j in range(n): item(d, ("bread", "tomato", "apple", "jar", "milk", "egg")[j % 6], 240 + (j % 5) * 60, 640 - (j // 5) * 50, 1.3)
        kg = int(19 * ease(min(1, a / 1.0))) if a > 0 else 0
        scale_(d, 360, 690, 1.3, "%d KG" % kg)
        if a > 0: s("counter", T(5, "19")); E.slam_text(im, "19 KG PAR PERSONNE ET PAR AN", 360, 300, a, 36, GOLD, -3)
        if b > 0: tag(im, "ENCORE MANGEABLE", 360, 870, b, CORAL, WHITE, 40, 2); s("stamp", T(5, "mangeable"))
    # ---------- clip 6 ----------
    elif name == "three":   # « Le samedi suivant, ils changent trois choses. »
        d = kitchen(im, tt, 0.15)
        tag(im, "LE SAMEDI SUIVANT", 360, 200, lt - 0.05, WHITE, INK, 42, -3); s("swoosh", s0)
        a = tt - T(6, "trois")
        if a < 0: P.calendar(d, 360, 560, 0.9 * min(1.05, back((lt - 0.1) / 0.3)), "SAM", "SUIVANT")
        for j in range(3):
            k = back((a - j * 0.15) / 0.3) if a > 0 else 0
            if k > 0.1:
                cx = 160 + j * 200; d.ellipse([cx - 70 * k, 560 - 70 * k, cx + 70 * k, 560 + 70 * k], fill=GOLD)
                d.text((cx, 560), str(j + 1), font=font(int(80 * min(1, k))), fill=INK, anchor="mm")
            if a > 0: s("pop", T(6, "trois") + j * 0.15, key=("t3", j))
        if a > 0: tag(im, "3 CHANGEMENTS", 360, 780, a, MINT, WHITE, 40, 2)
    elif name == "menu":   # « Un : le dimanche soir, dix minutes pour écrire les repas de la semaine. »
        d = kitchen(im, tt, 0.4)
        tag(im, "1 · LES REPAS DE LA SEMAINE", 360, 170, lt - 0.05, GOLD, INK, 34, -3); s("pop", s0 + 0.05)
        P.calendar(d, 130, 330, 0.55, "DIM", "SOIR")
        a = tt - T(6, "dix"); b = tt - T(6, "écrire")
        if a > 0: P.clock(d, 590, 330, 70, 0.17 * ease(min(1, a / 0.5)) + 9, WHITE); tag(im, "10 MIN", 590, 430, a, WHITE, INK, 30, 2); s("tictac", T(6, "dix"))
        x0, y0, x1, y1 = list_paper(d, 360, 690, 1.4)
        for j, txt in enumerate(MENU):
            c = b - j * 0.2
            if c > 0: d.text((x0 + 30, y0 + 126 + j * 70 - 8), txt[:int(len(txt) * min(1, c / 0.3))], font=font(26), fill=INK, anchor="lm"); s("type", T(6, "écrire") + j * 0.2, key=("mn", j))
    # ---------- clip 7 ----------
    elif name == "list":   # « Deux : une liste partagée sur le téléphone, faite à partir de ces repas. »
        d = night(im, tt, 7, 0.15)
        tag(im, "2 · UNE LISTE PARTAGÉE", 360, 170, lt - 0.05, GOLD, INK, 38, -3); s("pop", s0 + 0.05)
        a = tt - T(7, "partagée")
        for side, (px, who) in enumerate(((190, "SOFIA"), (530, "MEHDI"))):
            x0, y0, x1, y1 = P.phone(d, px, 640, 0.8, (238, 238, 244))
            d.rectangle([x0, y0 + 10, x1, y0 + 60], fill=(90, 120, 110)); d.text(((x0 + x1) / 2, y0 + 35), who, font=font(24), fill=WHITE, anchor="mm")
            for j, txt in enumerate(LIST):
                c = a - j * 0.25
                if c > 0: d.text(((x0 + x1) / 2, y0 + 100 + j * 60), txt, font=font(28), fill=INK, anchor="mm")
        for j in range(5):
            if a > j * 0.25: s("ui_tick", T(7, "partagée") + j * 0.25, key=("ls", j))
        b = tt - T(7, "repas")
        if b > 0: tag(im, "FAITE À PARTIR DES REPAS", 360, 290, b, WHITE, INK, 32, 2)
        arrow(d, 300, 640, 420, 640, (200, 200, 210), 8)
    elif name == "eat":   # « Et ils mangent avant de partir. »
        d = kitchen(im, tt, 0.1)
        table(d, 360, 700)
        for cx in (230, 490):
            d.ellipse([cx - 60, 680, cx + 60, 712], fill=(236, 236, 236)); f = max(0, 1 - lt / 1.2)
            if f > 0: d.ellipse([cx - 40 * f, 682, cx + 40 * f, 700], fill=(196, 120, 80))
        sofia(d, 200, FLOOR + 40, 360, "happy", "smile", 0.4); mehdi(d, 520, FLOOR + 40, 380, "happy", "smile", -0.4)
        tag(im, "ON MANGE AVANT DE PARTIR", 360, 180, lt - 0.05, MINT, WHITE, 36, -3); s("pop", s0 + 0.05); s("chirp", s0 + 0.6)
    # ---------- clip 8 ----------
    elif name == "shelves":   # « Trois : au rayon, ils regardent en haut et en bas. »
        d = aisle(im, tt, 0.35)
        tag(im, "3 · REGARDE EN HAUT ET EN BAS", 360, 160, lt - 0.05, GOLD, INK, 32, -3); s("pop", s0 + 0.05)
        a = tt - T(8, "haut"); b = tt - T(8, "bas")
        sofia(d, 520, FLOOR + 160, 400, "dot", "smile", -0.4)
        if a > 0: arrow(d, 300, 520, 300, 300, GOLD, 14); s("slide_up", T(8, "haut"))
        if b > 0: arrow(d, 300, 600, 300, 800, GOLD, 14); s("slide_down", T(8, "bas"))
    elif name == "prices":   # « Les premiers prix sont souvent loin de la hauteur des yeux. »
        d = aisle(im, tt, 0.35)
        sofia(d, 560, FLOOR + 160, 360, "happy", "smile", -0.5)
        d.rectangle([0, 420, W, 560], outline=(200, 200, 210), width=6)   # hauteur des yeux
        d.ellipse([20, 466, 80, 506], fill=WHITE); d.ellipse([40, 476, 60, 496], fill=INK)
        tag(im, "HAUTEUR DES YEUX", 230, 490, lt - 0.05, WHITE, INK, 30, -2)
        for j, y in enumerate((330, 720)):
            c = lt - 0.3 - j * 0.25
            if c > 0: tag(im, "PREMIERS PRIX", 230, y, c, GOLD, INK, 34, 2 - 4 * j); s("ding", s0 + 0.3 + j * 0.25, key=("pr", j))
        tag(im, "SOUVENT LOIN DES YEUX", 360, 160, tt - T(8, "loin"), CORAL, WHITE, 36, -3)
    # ---------- clip 9 ----------
    elif name == "treat":   # « Et une règle pour ne pas craquer : un plaisir chacun, hors liste. »
        d = aisle(im, tt, 0.2)
        tag(im, "UNE RÈGLE POUR NE PAS CRAQUER", 360, 160, lt - 0.05, WHITE, INK, 32, -3); s("pop", s0 + 0.05)
        a = tt - T(9, "plaisir"); b = tt - T(9, "hors")
        sofia(d, 200, FLOOR + 140, 400, "happy" if a > 0 else "dot", "smile", 0.4); mehdi(d, 520, FLOOR + 140, 420, "happy" if a > 0 else "dot", "smile", -0.4)
        if a > 0:
            k = back(a / 0.3)
            if k > 0.1: item(d, "choc", 300, 470, 1.8 * min(1.05, k)); item(d, "chips", 420, 460, 1.8 * min(1.05, k))
            s("sparkle", T(9, "plaisir")); tag(im, "1 PLAISIR CHACUN", 360, 260, a, GOLD, INK, 42, 3)
        if b > 0: tag(im, "HORS LISTE", 360, 870, b, MINT, WHITE, 40, -2); s("stamp", T(9, "hors"))
    elif name == "result":   # « Résultat : un chariot plus léger, et presque rien à la poubelle. »
        d = aisle(im, tt, 0.2) if tt < T(9, "presque") else kitchen(im, tt, 0.2)
        E.slam_text(im, "RÉSULTAT", 360, 170, lt - 0.02, 60, GOLD, -3); s("slam", s0)
        a = tt - T(9, "léger"); b = tt - T(9, "presque")
        if b < 0:
            f = 1.6 - 1.0 * ease(min(1, a / 0.6)) if a > 0 else 1.6
            cart(d, 360, FLOOR + 120, 1.3, f, seed=11)
            if a > 0: tag(im, "PLUS LÉGER", 360, 280, a, MINT, WHITE, 42, 3); s("slide_down", T(9, "léger"))
        else:
            bin_(d, 360, FLOOR + 100, 1.4, 0.15, open_=False)
            tag(im, "PRESQUE RIEN À LA POUBELLE", 360, 280, b, MINT, WHITE, 34, 3); s("shimmer", T(9, "presque"))
    # ---------- clip 10 ----------
    elif name == "share":   # « Envoie ça à la personne avec qui tu fais les courses. »
        d = night(im, tt, 12, 0, "bricks")
        x0, y0, x1, y1 = P.phone(d, 200, 600, 0.7, (40, 60, 90))
        d.rounded_rectangle([x0 + 14, y0 + 40, x1 - 14, y0 + 110], 16, fill=GOLD); d.text(((x0 + x1) / 2, y0 + 75), "on fait ça ?", font=font(26), fill=INK, anchor="mm")
        pressed = lt > 0.35
        d.rounded_rectangle([x0 + 30, y1 - 110, x1 - 30, y1 - 40], 30, fill=(120, 120, 130) if pressed else CAFB)
        d.text(((x0 + x1) / 2, y1 - 75), "ENVOYÉ" if pressed else "ENVOYER", font=font(26), fill=WHITE, anchor="mm")
        if pressed: s("click", s0 + 0.35)
        a = tt - T(10, "personne")
        if a > 0:
            mehdi(d, 560, FLOOR + 40, 400, "dot", "smile", -0.5)
            if a < 0.6:
                px = 300 + 200 * ease(a / 0.6); py = 450 - 120 * math.sin(min(1, a / 0.6) * math.pi)
                d.polygon([(px - 30, py + 10), (px + 30, py - 14), (px - 8, py + 24)], fill=WHITE); s("swoosh", T(10, "personne"))
            else: s("ding", T(10, "personne") + 0.6)
        E.slam_text(im, "ENVOIE ÇA", 360, 170, lt - 0.02, 72, GOLD, -4); s("slam", s0)
        tag(im, "À QUI FAIT LES COURSES AVEC TOI", 360, 880, tt - T(10, "courses"), WHITE, INK, 28, 2)
    elif name == "ask":   # « Et toi, tu fais une liste ou tu improvises ? »
        d = kitchen(im, tt, 0.3)
        sofia(d, 360, FLOOR + 40, 460, "dot", "smile", 0)
        E.slam_text(im, "ET TOI ?", 360, 170, lt - 0.02, 84, GOLD, -3); s("slam", s0)
        a = tt - T(10, "liste"); b = tt - T(10, "improvises")
        if a > 0: tag(im, "UNE LISTE", 190, 300, a, MINT, WHITE, 38, -3); s("pop", T(10, "liste"))
        if b > 0: tag(im, "OU TU IMPROVISES ?", 500, 380, b, CORAL, WHITE, 34, 3); s("pop", T(10, "improvises"))
    elif name == "comment":   # « Dis-le en commentaire, et abonne-toi. »
        d = night(im, tt, 12, 0, "bricks")
        sofia(d, 160, FLOOR + 40, 380, "happy", "smile", 0.6)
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
    else:   # loop : « Parce que les économies, ça commence avant d'entrer dans le magasin. » : la liste en main devant la porte, puis le panier du début
        d = aisle(im, tt, 0.25)
        a = tt - T(10, "avant"); b = tt - T(10, "magasin")
        if b < 0:
            x0, y0, x1, y1 = list_paper(d, 360, 560, 1.3, LIST)
            for j in range(int(min(5, max(0, lt - 0.3) / 0.25))): P.checkbox(d, x1 - 40, y0 + 102 + j * 65, 0.5, 1.0)
        else:
            basket(d, 360, 600, 1.5 * min(1.05, back(b / 0.25)), 3); s("recbeep", T(10, "magasin")); s("cine_hit", T(10, "magasin"))
            tag(im, "3 TRUCS", 360, 380, b, WHITE, INK, 52, -3)
        E.slam_text(im, "LES ÉCONOMIES", 360, 160, lt - 0.02, 54, WHITE, -3); s("slam", s0); s("riser", s0)
        E.slam_text(im, "COMMENCENT AVANT D'ENTRER", 360, 240, a, 38, GOLD, -2)
    return im

def scene(V, name, im, lt, dur, tt, s0):
    return grade(scene_raw(V, name, im, lt, dur, tt, s0))

V = RB.Video("audio_X18", PLAN_DEF, KEYW, scene, hold=HOLD, bpm=88)
V.recut = False
if __name__ == "__main__":
    V.render(sys.argv[1])
