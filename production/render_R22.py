"""EXPLIQUÉ n° 22, format SÉRIE (scène dialoguée + voix off) : « La blague de trop » (07/12/2026).
Histoire inventée (Sam, Léa, Nora). 14 répliques ElevenLabs (audio_X26, 1 236 crédits validés) :
Sam = Solan, Léa = Lisa, Nora = Paula M, voix off = Kev. Rien de chiffré, aucune source à citer.
Format : un plan par phrase (D-016), le personnage qui parle est mis en avant (les autres sont assombris),
bouche animée sur ses mots, nom de l'interlocuteur au-dessus des sous-titres. Tout est dessiné par code (D-001), D-017.
Usage : python3 render_R22.py SORTIE.mp4
"""
import math, sys, random
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
from render_R14 import *          # helpers R09/R10/R11/R14
import render_R09 as R9
from render_R18 import spot, stage

R9.SUITS["sam"] = (58, 74, 92); R9.SKINS["sam"] = (176, 124, 92)
R9.SUITS["lea"] = (128, 70, 74); R9.SKINS["lea"] = (232, 196, 166)
R9.SUITS["nora"] = (84, 100, 84); R9.SKINS["nora"] = (150, 102, 74)

SPK = ["lea", "sam", "lea", "sam", "lea", "nora", "sam", "nora", "sam", "vo", "vo", "vo", "nora", "vo"]
NAME = {"sam": "SAM", "lea": "LÉA", "nora": "NORA", "vo": "MR SECK"}
NCOL = {"sam": (110, 150, 200), "lea": (214, 120, 120), "nora": (130, 180, 130), "vo": (214, 190, 130)}

KEYW = {"carte", "l'eau", "pardon", "rigole", "drôle", "radin", "susceptible", "plaisantait", "mal", "respect", "problème",
        "taire", "blessait", "conflit", "tout", "blessent", "limite", "difficile", "crier", "d'insulter", "phrase", "n'apprécie",
        "d'arrêter", "argent", "gagne", "calme", "peur", "parler", "exactement", "oui", "trop", "commentaire", "abonne-toi"}
HOLD = {k: 0.08 for k in range(14)}; HOLD.update({5: 0.35, 8: 0.75, 11: 0.3, 12: 0.3})

PLAN_DEF = [(0, None, 1, "hook"), (0, "calcules", 1, "water"),
            (1, None, 1, "pardon"),
            (2, None, 1, "joke"),
            (3, None, 1, "notfunny"), (3, "fais", 1, "radin"),
            (4, None, 1, "susceptible"),
            (5, None, 1, "letgo"),
            (6, None, 1, "home"), (6, "Elle", 1, "hurt"),
            (7, None, 1, "nora1"), (7, "Parfois", 1, "shut"),
            (8, None, 1, "question"),
            (9, None, 1, "vo_fear"), (9, "rient", 1, "vo_laugh"),
            (10, None, 1, "vo_limit"), (10, "besoin", 1, "vo_nocry"), (10, "phrase", 1, "vo_phrase"),
            (11, None, 1, "vo_money"), (11, "savoir", 1, "vo_where"),
            (12, None, 1, "nora2"),
            (13, None, 1, "exact"), (13, "peux", 1, "respect"), (13, "Envoie", 1, "share"), (13, "toi,", 1, "askyou"),
            (13, "Dis-le", 1, "comment"), (13, "abonne", 1, "loop")]

# ---------- personnages ----------
def sam(d, x, feet, h=420, eyes="dot", mouth="flat", look=0.0, **kw):
    return person(d, x, feet, h, "sam", eyes, mouth, look, "short", (24, 18, 16), **kw)
def lea(d, x, feet, h=420, eyes="dot", mouth="smile", look=0.0, **kw):
    return person(d, x, feet, h, "lea", eyes, mouth, look, "long", (150, 96, 50), **kw)
def nora(d, x, feet, h=420, eyes="dot", mouth="smile", look=0.0, **kw):
    return person(d, x, feet, h, "nora", eyes, mouth, look, "bob", (30, 22, 20), **kw)
WHO = {"sam": sam, "lea": lea, "nora": nora}

def talk(V, tt, k, rest):
    """Bouche animée pendant les mots de la réplique k, expression « rest » sinon."""
    lt = tt - V.STARTS[k]
    for _, a, b in V.CLIPS[k]["words"]:
        if a - 0.02 <= lt <= b + 0.02: return ("o", "big", "flat", "o")[int(tt * 11) % 4]
    return rest

def dim(im, a):
    im.paste(Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), a)); return ImageDraw.Draw(im)

def cast(im, V, tt, k, chars, front):
    """chars : liste (qui, x, feet, h, eyes, mouth, look). Les non-locuteurs d'abord, assombris ; le locuteur ensuite."""
    d = ImageDraw.Draw(im); spk = SPK[k]
    for c in chars:
        if c[0] != spk: WHO[c[0]](d, *c[1:])
    d = dim(im, 0.32) if any(c[0] == spk for c in chars) and len(chars) > 1 else d
    for c in chars:
        if c[0] == spk:
            who, x, feet, h, e, m, l = c; WHO[who](d, x, feet, h, e, talk(V, tt, k, m), l)
    if front: front(d)
    return d

# ---------- décors ----------
def stage(im, tt, cx=360, dimv=0.0):   # D-019 : scène voix off plus claire (bleu nuit + projecteur chaud et halo)
    d = ImageDraw.Draw(im)
    for y in range(0, H, 8): d.rectangle([0, y, W, y + 8], fill=(int(44 + 18 * y / H), int(50 + 14 * y / H), int(78 + 6 * y / H)))
    d.line([(0, FLOOR + 140), (W, FLOOR + 140)], fill=(110, 116, 140), width=3)
    d = spot(im, cx, 80, 300, 95)
    band = Image.new("L", (W, H), 0); qb = ImageDraw.Draw(band)
    for y in range(940, 1100): qb.line([(0, y), (W, y)], fill=int(150 * min(1, (y - 940) / 50, (1100 - y) / 50)))
    im.paste(Image.composite(Image.new("RGB", (W, H), (20, 22, 34)), im, band))   # bande plus sombre sous les sous-titres
    d = ImageDraw.Draw(im)
    if dimv: d = dim(im, dimv * 0.6)
    return d

def resto(im, tt, dimv=0.0):
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, H], fill=(112, 80, 62))
    for j in range(9): d.rectangle([j * 84, 0, j * 84 + 6, FLOOR], fill=(126, 92, 70))
    d.rectangle([0, FLOOR - 20, W, H], fill=(78, 56, 46))
    for x in (180, 540):
        d.line([(x, 0), (x, 150)], fill=(30, 24, 22), width=4); d.chord([x - 70, 120, x + 70, 210], 180, 360, fill=(255, 214, 140))
    g = E.glow_layer(lambda q: [q.ellipse([x - 90, 150, x + 90, 260], fill=(255, 200, 120, 150)) for x in (180, 540)], 40); im.paste(g, (0, 0), g)
    d = spot(im, 360, 160, 360, 60)
    if dimv: d = dim(im, dimv)
    return d

def table_(d, y=800, carafe=True):
    d.rounded_rectangle([0, y, W, y + 36], 10, fill=(150, 104, 76)); d.rectangle([0, y + 30, W, H], fill=(70, 46, 36))
    for x in (130, 590): d.ellipse([x - 70, y + 4, x + 70, y + 28], fill=(250, 250, 250))
    for x in (250, 470): d.polygon([(x - 14, y - 50), (x + 14, y - 50), (x + 10, y + 8), (x - 10, y + 8)], fill=(210, 220, 230))
    if carafe:
        d.rounded_rectangle([340, y - 90, 380, y + 10], 12, fill=(170, 200, 220)); d.rectangle([346, y - 50, 374, y + 4], fill=(120, 170, 210))

def bill(d, x, y, k):   # porte-addition
    if k <= 0: return
    w, h = 110 * k, 64 * k
    d.rounded_rectangle([x - w, y - h, x + w, y + h], 10, fill=(30, 26, 26)); d.rounded_rectangle([x - w + 8, y - h + 8, x + w - 8, y + h - 8], 8, outline=(190, 160, 90), width=3)
    if k > 0.4: d.text((x, y), "ADDITION", font=font(int(34 * k)), fill=(220, 190, 120), anchor="mm")

def card(d, x, y, s=1.0, col=(40, 90, 160), rot=0):
    w, h = 90 * s, 56 * s
    d.rounded_rectangle([x - w, y - h, x + w, y + h], int(10 * s), fill=col)
    d.rectangle([x - w + 18 * s, y - h * 0.35, x - w + 58 * s, y + h * 0.05], fill=(220, 190, 110))
    d.line([(x - w + 18 * s, y + h * 0.5), (x + w - 30 * s, y + h * 0.5)], fill=(200, 210, 230), width=max(2, int(5 * s)))

def home(im, tt, dimv=0.0, lamp=0.0):
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, H], fill=(66, 72, 98))
    d.rectangle([420, 130, 660, 420], fill=(16, 22, 44)); d.rectangle([420, 130, 660, 420], outline=(70, 70, 86), width=12); d.line([(540, 130), (540, 420)], fill=(70, 70, 86), width=8)
    d.ellipse([590, 170, 630, 210], fill=(230, 226, 200))
    for j in range(14):
        r_ = random.Random(j); sx, sy = 432 + r_.randint(0, 216), 142 + r_.randint(0, 266)
        if abs(sx - 540) > 8: d.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=(200, 200, 220))
    d.rectangle([0, FLOOR - 20, W, H], fill=(70, 60, 58))
    d.rounded_rectangle([20, FLOOR - 170, 380, FLOOR + 20], 30, fill=(90, 70, 70)); d.rounded_rectangle([20, FLOOR - 250, 380, FLOOR - 140], 30, fill=(104, 80, 80))
    d.line([(110, 150), (110, 300)], fill=(30, 28, 30), width=4); d.polygon([(70, 300), (150, 300), (130, 250), (90, 250)], fill=(230, 200, 140) if lamp > 0.5 else (120, 110, 90))
    if lamp > 0: d = spot(im, 110, 60, 300, int(50 * lamp))
    if dimv: d = dim(im, dimv)
    return d

def crack(d, hx, hy, r, k):
    if k <= 0: return
    pts = [(hx - r * 0.1, hy - r), (hx + r * 0.08, hy - r * 0.6), (hx - r * 0.12, hy - r * 0.2), (hx + r * 0.1, hy + r * 0.2), (hx - r * 0.05, hy + r * 0.6)]
    n = max(2, int(len(pts) * min(1, k))); d.line(pts[:n], fill=(40, 30, 30), width=max(3, int(r * 0.06)))

def has(im, x, y, a, size=28):
    bubble(im, "HA HA", x, y, a, size, "left" if x > 360 else "right")

def tbl(y=800, carafe=True):
    return lambda d: table_(d, y, carafe)

WIDE = lambda le, lm, ne, nm, se, sm, ll=0.4, nl=0.4, sl=-0.4: [("lea", 135, FLOOR + 235, 500, le, lm, ll), ("nora", 360, FLOOR + 235, 490, ne, nm, nl), ("sam", 585, FLOOR + 235, 510, se, sm, sl)]

def scene_raw(V, name, im, lt, dur, tt, s0):
    s, T = V.sfx, V.T
    d = ImageDraw.Draw(im)
    # ---------- scène 1 : le resto ----------
    if name == "hook":   # Léa : « Franchement Sam, t'es toujours le dernier à sortir ta carte. »
        d = resto(im, tt, 0.05); V.hook_sounds()
        d = cast(im, V, tt, 0, WIDE("happy", "big", "happy", "smile", "dot", "flat", 0.6, 0.6, -0.6), tbl())
        bill(d, 360, 856, 0.65 * back((lt - 0.05) / 0.25)); s("bill_drop", s0 + 0.12, key="bill")
        if tt > T(0, "carte"):
            card(d, 170, 852, 0.6, (150, 60, 70)); card(d, 290, 866, 0.6, (60, 120, 90)); s("card_tap", T(0, "carte"), key="c1"); s("card_tap", T(0, "carte") + 0.18, key="c2"); s("laugh", T(0, "carte") + 0.3)
            tag(im, "ET SAM ?", 560, 300, tt - T(0, "carte"), CORAL, WHITE, 36, 3)
        tag(im, "L'ADDITION", 360, 150, lt - 0.1, GOLD, INK, 40, -3)
    elif name == "water":   # « Tu calcules même le prix de l'eau ! »
        d = resto(im, tt, 0.05)
        d = cast(im, V, tt, 0, WIDE("happy", "big", "happy", "big", "line", "flat", 0.6, 0.6, -0.2), tbl())
        card(d, 170, 852, 0.6, (150, 60, 70)); card(d, 290, 866, 0.6, (60, 120, 90)); bill(d, 455, 856, 0.6)
        tag(im, "MÊME L'EAU", 360, 560, tt - T(0, "l'eau"), WHITE, INK, 36, -4); s("clink", T(0, "l'eau"))
        has(im, 230, 300, tt - T(0, "l'eau") - 0.1); has(im, 480, 250, tt - T(0, "l'eau") - 0.25); s("laugh", T(0, "l'eau") + 0.1)
    elif name == "pardon":   # Sam : « Pardon ? Ça veut dire quoi, ça ? »
        d = resto(im, tt, 0.3)
        sam(d, 380, FLOOR + 300, 620, "wide", talk(V, tt, 1, "flat"), -0.5); table_(d, 960, False)
        s("clink", s0 - 0.05); s("sting", s0 + 0.02)
    elif name == "joke":   # Léa : « Oh, ça va, je rigole ! »
        d = resto(im, tt, 0.3)
        lea(d, 340, FLOOR + 300, 610, "happy", talk(V, tt, 2, "smile"), 0.5); table_(d, 960, False)
        s("laugh", s0 + 0.1)
    elif name == "notfunny":   # Sam : « Moi, je ne trouve pas ça drôle. »
        d = resto(im, tt, 0.35)
        sam(d, 380, FLOOR + 300, 620, "dot", talk(V, tt, 3, "flat"), -0.3); table_(d, 960, False)
        s("sting", s0)
    elif name == "radin":   # « Tu me fais passer pour un radin devant tout le monde. »
        d = resto(im, tt, 0.1)
        for j, x in enumerate((60, 660)):   # tables voisines qui se retournent
            r = 50; d.ellipse([x - r, 470 - r, x + r, 470 + r], fill=(40, 30, 28)); d.rounded_rectangle([x - 70, 520, x + 70, 720], 30, fill=(40, 30, 28))
        d = cast(im, V, tt, 3, WIDE("dot", "o", "wide", "flat", "dot", "flat", 0.6, 0.6, -0.6), tbl())
        tag(im, "RADIN ?", 580, 320, tt - T(3, "radin"), CORAL, WHITE, 44, 3); s("ui_tick", T(3, "radin"))
        tag(im, "DEVANT TOUT LE MONDE", 360, 160, tt - T(3, "devant"), WHITE, INK, 32, -2); s("clink", T(3, "devant") + 0.2)
    elif name == "susceptible":   # Léa : « Ouh là, t'es susceptible ! »
        d = resto(im, tt, 0.3)
        lea(d, 340, FLOOR + 300, 610, "line", talk(V, tt, 4, "smirk"), 0.5); table_(d, 960, False)
        tag(im, "SUSCEPTIBLE", 360, 200, tt - T(4, "susceptible"), WHITE, INK, 38, 3); s("laugh", T(4, "susceptible") + 0.6)
    elif name == "letgo":   # Nora : « Sam, laisse tomber. Elle plaisantait. »
        d = resto(im, tt, 0.05)
        d = cast(im, V, tt, 5, WIDE("happy", "smirk", "dot", "smile", "line", "flat", 0.6, 0.8, -0.2), tbl())
        card(d, 170, 852, 0.6, (150, 60, 70)); card(d, 290, 866, 0.6, (60, 120, 90)); bill(d, 455, 856, 0.6)
        a = tt - T(5, "plaisantait")
        if a > 0: card(d, 590, 858 + 30 * (1 - ease(a / 0.3)), 0.6, (40, 90, 160)); s("card_tap", T(5, "plaisantait") + 0.3)
    # ---------- scène 2 : le soir, à la maison ----------
    elif name == "home":   # Sam : « Nora, ça m'a fait mal que tu prennes son parti. »
        d = home(im, tt, 0.1)
        d = cast(im, V, tt, 6, [("nora", 480, FLOOR + 170, 420, "dot", "flat", -0.5), ("sam", 220, FLOOR + 170, 430, "dot", "flat", 0.5)], None)
        tag(im, "LE SOIR", 360, 120, lt - 0.05, WHITE, INK, 34, -3); s("keys", s0 - 0.5); s("door", s0 - 0.25); s("steps", s0 + 0.1)
    elif name == "hurt":   # « Elle m'a manqué de respect, et c'est moi qui passe pour le problème. »
        d = home(im, tt, 0.35)
        sam(d, 360, FLOOR + 300, 620, "dot", talk(V, tt, 6, "flat"), 0.3)
        tag(im, "LE PROBLÈME, C'EST MOI ?", 360, 170, tt - T(6, "problème"), CORAL, WHITE, 32, -3); s("sting", T(6, "problème"))
    elif name == "nora1":   # Nora : « Pas besoin de recadrer tout le monde, Sam. »
        d = home(im, tt, 0.35)
        nora(d, 360, FLOOR + 300, 610, "dot", talk(V, tt, 7, "flat"), -0.3)
    elif name == "shut":   # « Parfois, il faut juste se taire. »
        d = home(im, tt, 0.1)
        d = cast(im, V, tt, 7, [("sam", 220, FLOOR + 170, 430, "line", "flat", 0.5), ("nora", 480, FLOOR + 170, 420, "dot", "flat", -0.5)], None)
        tag(im, "SE TAIRE", 480, 230, tt - T(7, "taire"), WHITE, INK, 36, 3); s("ui_tick", T(7, "taire"))
    elif name == "question":   # Sam : « Et toi, combien de fois tu t'es tue alors que ça te blessait ? »
        d = home(im, tt, 0.15)
        b = tt - T(8, "blessait")
        d = cast(im, V, tt, 8, [("nora", 480, FLOOR + 170, 420, "wide" if b > 0 else "dot", "flat", -0.5), ("sam", 220, FLOOR + 170, 430, "dot", "flat", 0.5)], None)
        s("heartbeat", s0 + 0.2)
        if b > 0.1: s("cine_hit", T(8, "blessait") + 0.15)
    # ---------- voix off ----------
    elif name == "vo_fear":   # « Certaines personnes ont tellement peur du conflit qu'elles acceptent presque tout. »
        d = stage(im, tt, 360, 0.05)
        nora(d, 360, FLOOR + 170, 500, "dot", "smile", 0)
        tag(im, "PEUR DU CONFLIT", 360, 170, tt - T(9, "conflit"), WHITE, INK, 38, -3); s("pop", T(9, "conflit"))
        tag(im, "ELLES ACCEPTENT TOUT", 360, 270, tt - T(9, "presque"), GOLD, INK, 32, 3); s("plop", T(9, "presque"))
        s("riser", s0)
    elif name == "vo_laugh":   # « Elles rient à des blagues qui les blessent, juste pour ne pas faire d'histoire. »
        d = stage(im, tt, 360, 0.15)
        hx, hy, r = nora(d, 360, FLOOR + 220, 560, "line", "big", 0)
        for j, (x, y) in enumerate(((140, 260), (580, 240), (120, 520), (600, 500))):
            has(im, x, y, lt - 0.05 - j * 0.15, 26); s("pop", s0 + 0.05 + j * 0.15, key=("ha", j))
        crack(ImageDraw.Draw(im), hx, hy, r, (tt - T(9, "blessent")) / 0.3); s("glitch", T(9, "blessent"))
    elif name == "vo_limit":   # « Mais poser une limite, ce n'est pas être difficile. »
        d = stage(im, tt, 360, 0.1)
        a = ease((lt - 0.05) / 0.5)
        d.line([(120, 700), (120 + 480 * a, 700)], fill=GOLD, width=12)
        sam(d, 360, FLOOR + 170, 500, "dot", "smile", 0)
        E.slam_text(im, "UNE LIMITE", 360, 190, tt - T(10, "limite"), 70, GOLD, -3); s("slam", T(10, "limite"))
        tag(im, "PAS DIFFICILE", 360, 300, tt - T(10, "difficile"), MINT, WHITE, 36, 2); s("sparkle", T(10, "difficile"))
    elif name == "vo_nocry":   # « Pas besoin de crier, ni d'insulter. »
        d = stage(im, tt, 360, 0.1)
        sam(d, 360, FLOOR + 170, 500, "dot", "flat", 0)
        for j, (w, lab, x) in enumerate((("crier", "CRIER", 200), ("d'insulter", "INSULTER", 520))):
            e = tt - T(10, w)
            if e > 0: tag(im, lab, x, 260, e, (120, 124, 140), WHITE, 36, (-3, 3)[j]); E.cross(d, x, 260, 70, (e - 0.2) / 0.3); s("buzzer", T(10, w) + 0.2, key=("x", j))
    elif name == "vo_phrase":   # « Une phrase suffit : je n'apprécie pas, merci d'arrêter. »
        d = resto(im, tt, 0.25)
        sam(d, 380, FLOOR + 300, 620, "dot", "flat", -0.3); table_(d, 960, False)
        tag(im, "UNE PHRASE SUFFIT", 360, 130, lt - 0.05, GOLD, INK, 34, -2); s("pop", s0 + 0.05)
        bubble(im, "JE N'APPRÉCIE PAS.", 300, 290, tt - T(10, "n'apprécie"), 34, "right"); s("plop", T(10, "n'apprécie"))
        bubble(im, "MERCI D'ARRÊTER.", 330, 420, tt - T(10, "merci"), 34, "right"); s("plop", T(10, "merci"))
    elif name == "vo_money":   # « Et faire attention à son argent, ce n'est pas être radin. »
        d = stage(im, tt, 360, 0.1)
        sam(d, 200, FLOOR + 170, 480, "dot", "smile", 0.5)
        a = back((lt - 0.05) / 0.3)
        if a > 0.1: card(d, 500, 520, 1.3 * a, (40, 90, 160)); s("swoosh", s0 + 0.05)
        e = tt - T(10 + 1, "radin")
        if e > 0: tag(im, "RADIN", 470, 250, e, (120, 124, 140), WHITE, 44, -3); E.cross(d, 470, 250, 80, (e - 0.2) / 0.3); s("buzzer", T(11, "radin") + 0.2)
    elif name == "vo_where":   # « C'est savoir où part ce qu'on gagne. »
        d = stage(im, tt, 360, 0.1)
        x0, y0, x1, y1 = P.phone(d, 360, 560, 0.8, (40, 60, 90))
        rows = (("LOYER", 0.8, CAFB), ("COURSES", 0.5, MINT), ("SORTIES", 0.35, CORAL), ("ÉPARGNE", 0.3, GOLD))
        for j, (lab, v, col) in enumerate(rows):
            e = ease((lt - 0.1 - j * 0.15) / 0.3); y = y0 + 80 + j * 80
            d.text((x0 + 24, y), lab, font=font(22), fill=WHITE, anchor="lm")
            d.rounded_rectangle([x0 + 24, y + 18, x0 + 24 + (x1 - x0 - 48) * v * e, y + 38], 8, fill=col)
            if e > 0: s("ui_tick", s0 + 0.1 + j * 0.15, key=("row", j))
        tag(im, "OÙ PART TON ARGENT", 360, 150, tt - T(11, "part"), GOLD, INK, 36, -3); s("cash", T(11, "gagne"))
    elif name == "nora2":   # Nora : « Donc, il y a une différence entre rester calme et avoir peur de parler. »
        d = home(im, tt, 0.05, lamp=min(1.0, lt / 0.6))
        d = cast(im, V, tt, 12, [("sam", 220, FLOOR + 170, 430, "dot", "smile", 0.5), ("nora", 480, FLOOR + 170, 420, "dot", "smile", -0.5)], None)
        s("switch", s0 + 0.3, key="lamp")
        tag(im, "CALME", 220, 200, tt - T(12, "calme"), MINT, WHITE, 36, -3); s("ui_tick", T(12, "calme"))
        tag(im, "PEUR DE PARLER", 500, 300, tt - T(12, "peur"), CORAL, WHITE, 32, 3); s("ui_tick", T(12, "peur"))
    # ---------- voix off finale ----------
    elif name == "exact":   # « Exactement. »
        d = home(im, tt, 0.05, lamp=1.0)
        sam(d, 220, FLOOR + 170, 430, "happy", "smile", 0.5); nora(d, 480, FLOOR + 170, 420, "happy", "smile", -0.5)
        E.slam_text(im, "EXACTEMENT", 360, 200, lt - 0.02, 64, GOLD, -3); s("slam", s0)
    elif name == "respect":   # « Tu peux respecter les gens, sans les laisser te manquer de respect. »
        d = stage(im, tt, 360, 0.1)
        sam(d, 360, FLOOR + 170, 500, "dot", "smile", 0)
        tag(im, "RESPECTER LES GENS", 360, 170, tt - T(13, "respecter"), MINT, WHITE, 34, -2); s("pop", T(13, "respecter"))
        tag(im, "SANS TOUT LAISSER PASSER", 360, 270, tt - T(13, "sans"), GOLD, INK, 32, 2); s("pop", T(13, "sans"))
    elif name == "share":   # « Envoie ça à quelqu'un qui dit toujours oui. »
        d = night(im, tt, 12, 0, "bricks")
        x0, y0, x1, y1 = P.phone(d, 200, 600, 0.7, (40, 60, 90))
        d.rounded_rectangle([x0 + 14, y0 + 40, x1 - 14, y0 + 110], 16, fill=GOLD); d.text(((x0 + x1) / 2, y0 + 75), "pour toi", font=font(26), fill=INK, anchor="mm")
        pressed = lt > 0.35
        d.rounded_rectangle([x0 + 30, y1 - 110, x1 - 30, y1 - 40], 30, fill=(120, 120, 130) if pressed else CAFB)
        d.text(((x0 + x1) / 2, y1 - 75), "ENVOYÉ" if pressed else "ENVOYER", font=font(26), fill=WHITE, anchor="mm")
        if pressed: s("click", s0 + 0.35)
        nora(d, 540, FLOOR + 40, 400, "dot", "smile", -0.5)
        E.slam_text(im, "ENVOIE ÇA", 360, 170, lt - 0.02, 72, GOLD, -4); s("slam", s0)
        bubble(im, "OUI", 560, 330, tt - T(13, "oui"), 34, "left"); s("plop", T(13, "oui"))
    elif name == "askyou":   # « Et toi, tu as déjà laissé passer une blague de trop ? »
        d = stage(im, tt, 360, 0.1)
        R9.adult(d, 360, FLOOR + 40, 420, (90, 96, 110), "dot", "flat", 0, "short", (40, 30, 26))
        E.slam_text(im, "ET TOI ?", 360, 170, lt - 0.02, 84, GOLD, -3); s("slam", s0)
        tag(im, "UNE BLAGUE DE TROP ?", 360, 290, tt - T(13, "blague"), WHITE, INK, 34, 3); s("pop", T(13, "blague"))
    elif name == "comment":   # « Dis-le en commentaire, »
        d = night(im, tt, 12, 0, "bricks")
        sam(d, 160, FLOOR + 40, 380, "happy", "smile", 0.6)
        k = back((lt - 0.05) / 0.3)
        if k > 0.1:
            cx, cy = 490, 440
            d.rounded_rectangle([cx - 140 * k, cy - 100 * k, cx + 140 * k, cy + 80 * k], int(40 * k), fill=WHITE)
            d.polygon([(cx - 60 * k, cy + 78 * k), (cx - 100 * k, cy + 140 * k), (cx - 10 * k, cy + 78 * k)], fill=WHITE)
            for j in range(3): d.ellipse([cx - 70 + j * 70 - 15 * k, cy - 10 - 15 * k, cx - 70 + j * 70 + 15 * k, cy - 10 + 15 * k], fill=INK)
            s("plop", s0 + 0.05)
        tag(im, "DIS-LE EN COMMENTAIRE", 360, 200, lt - 0.05, GOLD, INK, 32, -2)
    else:   # loop : « et abonne-toi. » → retour au resto, Sam sort sa carte et sourit ; bouton S'ABONNER
        d = resto(im, tt, 0.05)
        d = cast(im, V, tt, 13, WIDE("dot", "smile", "happy", "smile", "happy", "smile", 0.6, 0.6, -0.6), tbl())
        card(d, 170, 852, 0.6, (150, 60, 70)); card(d, 290, 866, 0.6, (60, 120, 90)); bill(d, 455, 856, 0.6)
        a = lt - 0.1
        if a > 0: card(d, 590, 858 + 40 * (1 - ease(a / 0.3)), 0.6, (40, 90, 160)); s("card_tap", s0 + 0.35)
        b = lt - 0.05
        if b > 0:
            kb = back(b / 0.2); pressed = b > 0.35; cx, cy = 360, 200
            if kb > 0.1:
                d.rounded_rectangle([cx - 160 * kb, cy - 55 * kb, cx + 160 * kb, cy + 55 * kb], int(28 * kb), fill=(120, 120, 130) if pressed else RECRED)
                d.text((cx, cy), "ABONNÉ" if pressed else "S'ABONNER", font=font(int(38 * min(1, kb))), fill=WHITE, anchor="mm")
            if pressed: s("click", s0 + 0.4); s("sparkle", s0 + 0.42)
    return im

class SerieVideo(RB.Video):
    def subtitle(self, d, tt, y=1010):
        for k in range(self.NS):   # étiquette de l'interlocuteur, façon série
            lt = tt - self.STARTS[k]; ws = self.CLIPS[k]["words"]
            if ws[0][1] - 0.02 <= lt <= ws[-1][2] + 0.35:
                who = SPK[k]; txt = NAME[who]; f = font(26); tw = d.textlength(txt, font=f)
                d.rounded_rectangle([W / 2 - tw / 2 - 18, y - 92, W / 2 + tw / 2 + 18, y - 52], 14, fill=NCOL[who])
                d.text((W / 2, y - 72), txt, font=f, fill=(16, 14, 18), anchor="mm")
                break
        super().subtitle(d, tt, y)

def grade_light(im):   # D-019 : plus lumineux, couleurs un peu plus franches, pas de vignettage lourd
    im = ImageEnhance.Brightness(im).enhance(1.16)
    im = ImageEnhance.Color(im).enhance(0.95)
    return ImageEnhance.Contrast(im).enhance(1.05)

def scene(V, name, im, lt, dur, tt, s0):
    return grade_light(scene_raw(V, name, im, lt, dur, tt, s0))

V = SerieVideo("audio_X26", PLAN_DEF, KEYW, scene, hold=HOLD, end=1.3, bpm=88)
V.recut = False
V.light = True; V.hook_style = "flash"
# D-020 : ambiance réaliste. Lit sonore par scène, acoustique par réplique, musique seulement sous l'émotion.
_P = {p[1]: (p[0], p[3]) for p in V.PLANS}
V.bed = [(0.0, _P["letgo"][1], "resto"), (_P["home"][0], _P["question"][1], "home"),
         (_P["vo_phrase"][0], _P["vo_phrase"][1], "resto"), (_P["nora2"][0], _P["exact"][1], "home"), (_P["loop"][0], V.TOTAL, "resto")]
V.bed_gain = 0.55
V.score = [(_P["question"][0], _P["vo_where"][1], 0.9), (_P["nora2"][0], _P["comment"][1], 0.6)]
V.score_gain = 0.3
V.clip_fx = {k: "aecho=0.8:0.6:35|60:0.14|0.09" for k in range(6)}
V.clip_fx.update({k: "aecho=0.8:0.5:18|32:0.09|0.05" for k in (6, 7, 8, 12)})
if __name__ == "__main__":
    V.render(sys.argv[1])
