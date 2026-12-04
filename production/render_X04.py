"""EXPLIQUÉ PAR SAMI n° 2 — « Pas au RSA ? Ta mairie a peut-être quelque chose pour toi » (04/12/2026).

Brief : episodes/EXPLIQUE02_aide_fin_annee_BRIEF.md. Sujet repris d'une vidéo de référence ; texte, personnage,
visuels et sons originaux. Style « rue qui défile » (moteur de render_X03).
Tout est dessiné par code (aucune IA, D-001). Voix ElevenLabs Kev (D-002, D-011), dossier audio_X04.
Usage : python3 render_X04.py SORTIE.mp4
"""
import json, math, os, random, subprocess, sys, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import render_X03 as B          # décor de rue, étiquettes, SAMI
import render_X02 as X          # petits accessoires (billet, jetons, note, confettis)
import sami as S_
import tighten, fx

W, H, FPS, font = B.W, B.H, B.FPS, B.font
INK, GOLD, RED, GREEN, WHITE, DGOLD = B.INK, B.GOLD, B.RED, B.GREEN, B.WHITE, B.DGOLD
NAVY, BLUE = (36, 52, 92), (40, 100, 200)
GROUND, SAMI_X, PX, SCROLL = B.GROUND, B.SAMI_X, B.PX, B.SCROLL
HERE = os.path.dirname(os.path.abspath(__file__)); ADIR = os.path.join(HERE, "audio_X04")

tighten.MAXP, tighten.TEMPO = 0.08, 1.09
CLIPS = tighten.tighten(json.load(open(os.path.join(ADIR, "clips.json"))), ADIR)
GAP, END = 0.12, 5.5
HOLD = {0: 0.3, 2: 0.3, 5: 0.3, 6: 0.4, 10: 0.6}
STARTS, t = [], 0.0
for c in CLIPS: STARTS.append(t); t += c["dur"] + GAP + HOLD.get(len(STARTS) - 1, 0)
TOTAL = t + END; NS = len(CLIPS)

def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def dur(k): return CLIPS[k]["dur"] + GAP + HOLD.get(k, 0)
def pos(tt):
    for k in range(NS - 1, -1, -1):
        if tt >= STARTS[k]: return k
    return 0
def at(i, frag, default=0.0):
    for w, a, b in CLIPS[i]["words"]:
        if frag.lower() in w.lower(): return a
    return default
def speaking(tt):
    k = pos(tt); lt = tt - STARTS[k]
    return any(a - 0.02 <= lt <= b + 0.02 for _, a, b in CLIPS[k]["words"])

# ---------------- son ----------------
NOW = 0.0; EV, _K = [], set()
def sfx(name, t=None, key=None):
    if key is not None:
        if key in _K: return
        _K.add(key)
    EV.append((name, NOW if t is None else t))

# ---------------- défilement ----------------
def woff(tt):
    tot = 0.0
    for j in range(1, NS):
        if tt < STARTS[j]: break
        tot += 720 * ease((tt - STARTS[j]) / SCROLL)
    if tt >= TOTAL - END: tot += 720 * ease((tt - TOTAL + END) / SCROLL)
    return tot
WEND = [woff(STARTS[k] + SCROLL - 1e-4) if k else 0.0 for k in range(NS)]
def walking(tt):
    if tt >= TOTAL - END: return tt - (TOTAL - END) < SCROLL
    k = pos(tt); return k > 0 and tt - STARTS[k] < SCROLL

# ---------------- mots-clés : expression de SAMI, bulle, son ----------------
KEYS = {
    0: [("prime", "joie", "★", "sparkle"), ("peut-être", "choc", "!", "hit")],
    1: [("RSA", "reflexion", "?", "pop"), ("cinquante", "joie", "€", "coin"), ("automatique", "malice", "✓", "ding")],
    2: [("cases", "triste", "?", "pop"), ("rien", "triste", "…", "fall"), ("Attends", "choc", "!", "hit")],
    3: [("mairies", "joie", "★", "sparkle"), ("CCAS", "malice", "!", "pop")],
    4: [("l'argent", "joie", "€", "coin"), ("bon", "joie", "✓", "pop"), ("colis", "rire", "♥", "sparkle")],
    5: [("piège", "peur", "!", "hit"), ("règles", "reflexion", "?", "pop"), ("limite", "choc", "!", "tick")],
    6: [("Personne", "triste", "…", "pop"), ("rien", "colere", "!", "hit")],
    7: [("gestes", "malice", "★", "sparkle"), ("appelle", "joie", "✓", "ding")],
    8: [("question", "reflexion", "?", "pop"), ("m'inscris", "malice", "✓", "ding")],
    9: [("limite", "reflexion", "!", "tick"), ("dossier", "joie", "✓", "stamp")],
    10: [("rien", "malice", "♥", "pop"), ("abonne", "rire", "★", "sparkle")],
}
EXPR = {0: "joie", 1: "joie", 2: "triste", 3: "joie", 4: "joie", 5: "reflexion", 6: "triste", 7: "malice", 8: "joie", 9: "joie", 10: "rire"}
POSE = {1: "explique", 3: "explique", 5: "explique", 7: "carnet", 8: "explique", 9: "carnet", 10: "salut"}
KEYT = {k: [(at(k, f, -99), e, ic, sn) for f, e, ic, sn in v if at(k, f, -99) >= 0] for k, v in KEYS.items()}
def key_state(k, lt):
    best = (None, None)
    for t0, e, ic, sn in KEYT.get(k, []):
        if lt >= t0: best = (e, lt - t0)
    return best

def bubbles(d, k, lt, sx, sy):
    zoom, shake = 0.0, (0, 0)
    for j, (t0, e, ic, sn) in enumerate(KEYT.get(k, [])):
        a = lt - t0
        if a < 0: continue
        sfx(sn, STARTS[k] + t0, key=("kw", k, j))
        if a < 0.25: zoom = max(zoom, 0.045 * (1 - a / 0.25))
        if sn == "hit" and a < 0.3:
            r = random.Random(int((STARTS[k] + lt) * 100)); shake = (r.randint(-8, 8), r.randint(-8, 8))
        if a < 1.0:
            bx, by = sx - 120, sy - 40 - int(50 * a)
            pop = (1 + 0.6 * math.sin(math.pi * min(1, a / 0.2))) if a < 0.2 else 1.0
            r_ = int(34 * pop); col = RED if ic == "!" else (GREEN if ic in ("✓", "€") else DGOLD)
            d.ellipse([bx - r_, by - r_, bx + r_, by + r_], fill=WHITE, outline=col, width=5)
            d.polygon([(bx + r_ * 0.5, by + r_ * 0.75), (bx + r_ * 1.0, by + r_ * 1.4), (bx + r_ * 0.05, by + r_ * 0.95)], fill=WHITE, outline=col)
            d.text((bx, by), ic, font=font(int(r_ * 1.15)), fill=col, anchor="mm")
    return zoom, shake

def sami(d, tt, k, lt, talk, pose):
    e, a = key_state(k, lt) if k >= 0 else (None, None)
    wk = walking(tt); s = 0.5
    y = GROUND - 400 * s
    if wk: y -= abs(int(6 * math.sin(tt * 2 * math.pi * 1.6)))
    elif a is not None and a < 0.35: y -= int(36 * s * math.sin(math.pi * a / 0.35))
    else: y += int(3 * math.sin(tt * (7 if talk else 3)))
    jump = 0
    if k == 0:   # gag : il saute pour attraper le cadeau… raté
        aj = lt - (at(0, "mais") - 0.1)
        if 0 <= aj < 0.6: jump = int(120 * math.sin(math.pi * aj / 0.6)); sfx("boing", STARTS[0] + at(0, "mais") - 0.1, key="jump")
    d.ellipse([SAMI_X - 60, GROUND - 8, SAMI_X + 60, GROUND + 8], fill=(160, 160, 156))
    S_.draw(d, SAMI_X, int(y) - jump, s, e or EXPR.get(k, "joie"), "neutre" if wk else ("panique" if jump else pose), tt,
            talk=talk and (a is None or a > 0.35), walk=(tt * 1.6) if wk else None)
    return SAMI_X, int(y) - jump

# ---------------- étiquettes ----------------
sticker = B.sticker
def stk(im, k, lt, frag, txt, cx, cy, style="white", size=34, rot=-3, snd="pop", delay=0.0):
    a0 = at(k, frag, -99) if isinstance(frag, str) else frag
    if a0 < -50: return
    a0 += delay
    if lt >= a0:
        sfx(snd, STARTS[k] + a0, key=("stk", k, txt))
        sticker(im, txt, cx, cy, lt - a0, style, size, rot)

# ---------------- dessins ----------------
def gift(d, x, y, s=1.0, col=RED):
    S = lambda v: int(v * s)
    d.rectangle([x - S(46), y - S(30), x + S(46), y + S(46)], fill=col, outline=INK, width=4)
    d.rectangle([x - S(54), y - S(52), x + S(54), y - S(28)], fill=col, outline=INK, width=4)
    d.rectangle([x - S(9), y - S(52), x + S(9), y + S(46)], fill=GOLD, outline=INK, width=2)
    d.ellipse([x - S(40), y - S(80), x - S(4), y - S(50)], outline=GOLD, width=max(3, S(8)))
    d.ellipse([x + S(4), y - S(80), x + S(40), y - S(50)], outline=GOLD, width=max(3, S(8)))

def calendar(d, x, y, day="15", month="DÉCEMBRE", s=1.0, circle=0.0):
    S = lambda v: int(v * s)
    d.rounded_rectangle([x - S(80), y - S(80), x + S(80), y + S(90)], S(12), fill=WHITE, outline=INK, width=4)
    d.rounded_rectangle([x - S(80), y - S(80), x + S(80), y - S(34)], S(12), fill=RED, outline=INK, width=4)
    d.text((x, y - S(57)), month, font=font(S(22)), fill=WHITE, anchor="mm")
    d.text((x, y + S(28)), day, font=font(S(78)), fill=INK, anchor="mm")
    for j in (-1, 1): d.ellipse([x + j * S(44) - S(8), y - S(92), x + j * S(44) + S(8), y - S(72)], fill=(150, 150, 160), outline=INK, width=2)
    if circle > 0:
        d.arc([x - S(70), y - S(30), x + S(70), y + S(86)], -90, -90 + 360 * min(1, circle), fill=RED, width=max(4, S(8)))

def flag(d, x, y):
    d.line([(x, y), (x, y - 90)], fill=INK, width=4)
    for j, c in enumerate(((40, 70, 170), WHITE, (220, 40, 50))):
        d.rectangle([x + 2 + j * 20, y - 90, x + 22 + j * 20, y - 50], fill=c, outline=INK, width=1)

def mairie(d, x, tt):
    x0, x1, top = x - 190, x + 190, GROUND - 290
    d.rectangle([x0, top, x1, GROUND], fill=(238, 232, 214), outline=INK, width=4)
    d.polygon([(x0 - 20, top + 4), (x, top - 90), (x1 + 20, top + 4)], fill=(150, 160, 180), outline=INK)
    d.ellipse([x - 26, top - 66, x + 26, top - 14], fill=WHITE, outline=INK, width=3)   # horloge de fronton
    d.line([(x, top - 40), (x, top - 58)], fill=INK, width=3); d.line([(x, top - 40), (x + 12, top - 40)], fill=INK, width=3)
    d.rectangle([x - 150, top + 10, x + 150, top + 50], fill=NAVY, outline=INK, width=3)
    d.text((x, top + 30), "MAIRIE", font=font(30), fill=WHITE, anchor="mm")
    for c in (x - 150, x - 90, x + 60, x + 120):
        d.rectangle([c, top + 80, c + 32, top + 150], fill=(170, 215, 245), outline=INK, width=2)
    d.rounded_rectangle([x - 40, GROUND - 130, x + 40, GROUND], 30, fill=(150, 98, 64), outline=INK, width=3)
    d.rectangle([x0 + 20, GROUND - 120, x0 + 110, GROUND - 92], fill=WHITE, outline=INK, width=2)
    d.text((x0 + 65, GROUND - 106), "CCAS", font=font(18), fill=NAVY, anchor="mm")
    flag(d, x1 - 40, top - 2)

def atm(d, x, tt, lt, k):
    d.rectangle([x - 90, GROUND - 270, x + 90, GROUND], fill=(150, 170, 190), outline=INK, width=4)
    d.rectangle([x - 90, GROUND - 270, x + 90, GROUND - 230], fill=BLUE, outline=INK, width=4)
    d.text((x, GROUND - 250), "BANQUE", font=font(24), fill=WHITE, anchor="mm")
    d.rectangle([x - 60, GROUND - 210, x + 60, GROUND - 130], fill=(30, 50, 70), outline=INK, width=3)
    d.text((x, GROUND - 170), "15/12", font=font(26), fill=(120, 230, 140), anchor="mm")
    d.rectangle([x - 50, GROUND - 110, x + 50, GROUND - 96], fill=INK)
    a = lt - at(k, "cinquante")
    if 0 <= a:
        out = int(min(1, a / 0.4) * 50)
        d.rectangle([x - 40, GROUND - 104, x + 40, GROUND - 104 + out], fill=(120, 190, 120), outline=INK, width=2)

def bench(d, x):
    d.rectangle([x - 110, GROUND - 70, x + 110, GROUND - 56], fill=(150, 98, 64), outline=INK, width=3)
    d.rectangle([x - 110, GROUND - 110, x + 110, GROUND - 96], fill=(150, 98, 64), outline=INK, width=3)
    for j in (-90, 80): d.rectangle([x + j, GROUND - 56, x + j + 10, GROUND], fill=INK)
    d.line([(x + 150, GROUND), (x + 150, GROUND - 180)], fill=(60, 64, 74), width=8)   # réverbère
    d.ellipse([x + 130, GROUND - 200, x + 170, GROUND - 170], fill=(255, 230, 140), outline=INK, width=3)

def market_stall(d, x, tt):
    d.rectangle([x - 150, GROUND - 120, x + 150, GROUND], fill=(150, 98, 64), outline=INK, width=4)
    for j in range(6):
        c = RED if j % 2 == 0 else WHITE
        d.polygon([(x - 170 + j * 57, GROUND - 230), (x - 113 + j * 57, GROUND - 230), (x - 113 + j * 57, GROUND - 190), (x - 170 + j * 57, GROUND - 190)], fill=c, outline=INK)
    d.line([(x - 150, GROUND - 190), (x - 150, GROUND - 120)], fill=INK, width=5); d.line([(x + 150, GROUND - 190), (x + 150, GROUND - 120)], fill=INK, width=5)
    gift(d, x - 80, GROUND - 168, 0.55, GREEN); gift(d, x + 10, GROUND - 168, 0.55, RED); gift(d, x + 95, GROUND - 168, 0.55, BLUE)

def rules_board(d, x, tt):
    d.rectangle([x - 8, GROUND - 120, x + 8, GROUND], fill=(80, 84, 94))
    d.rounded_rectangle([x - 130, GROUND - 250, x + 130, GROUND - 120], 14, fill=(250, 246, 235), outline=INK, width=4)
    d.text((x, GROUND - 228), "RÈGLEMENT", font=font(26), fill=NAVY, anchor="mm")
    for j in range(4): d.line([(x - 100, GROUND - 195 + 20 * j), (x + 100 - 30 * (j % 2), GROUND - 195 + 20 * j)], fill=(150, 150, 160), width=4)

def door_mailbox(d, x, tt, lt):
    d.rectangle([x - 160, GROUND - 260, x + 120, GROUND], fill=(245, 214, 165), outline=INK, width=4)
    d.polygon([(x - 180, GROUND - 258), (x - 20, GROUND - 360), (x + 140, GROUND - 258)], fill=(214, 90, 70), outline=INK)
    d.rectangle([x - 50, GROUND - 170, x + 20, GROUND], fill=(120, 74, 44), outline=INK, width=3)
    d.ellipse([x + 4, GROUND - 90, x + 14, GROUND - 80], fill=GOLD)
    d.rectangle([x + 150, GROUND - 120, x + 158, GROUND], fill=INK)                 # boîte aux lettres vide
    d.rounded_rectangle([x + 128, GROUND - 170, x + 196, GROUND - 120], 14, fill=BLUE, outline=INK, width=3)
    d.line([(x + 140, GROUND - 150), (x + 184, GROUND - 150)], fill=INK, width=3)
    if int(tt * 2) % 2: d.text((x + 162, GROUND - 196), "0", font=font(26), fill=RED, anchor="mm")

def phone_booth(d, x, tt):
    d.rectangle([x - 70, GROUND - 300, x + 70, GROUND], fill=(40, 120, 200), outline=INK, width=4)
    d.rectangle([x - 50, GROUND - 260, x + 50, GROUND - 40], fill=(190, 225, 245), outline=INK, width=3)
    d.rectangle([x - 70, GROUND - 300, x + 70, GROUND - 270], fill=NAVY, outline=INK, width=3)
    d.text((x, GROUND - 285), "TÉLÉPHONE", font=font(18), fill=WHITE, anchor="mm")
    d.rectangle([x - 20, GROUND - 200, x + 20, GROUND - 140], fill=(60, 64, 74), outline=INK, width=2)
    ring = int(tt * 8) % 2
    if ring: d.arc([x - 40, GROUND - 230, x + 40, GROUND - 110], 200, 340, fill=GOLD, width=4)

def guichet(d, x, tt):
    d.rectangle([x - 170, GROUND - 280, x + 170, GROUND], fill=(238, 232, 214), outline=INK, width=4)
    d.rectangle([x - 170, GROUND - 280, x + 170, GROUND - 236], fill=NAVY, outline=INK, width=4)
    d.text((x, GROUND - 258), "CCAS · ACCUEIL", font=font(26), fill=WHITE, anchor="mm")
    d.rectangle([x - 120, GROUND - 210, x + 120, GROUND - 110], fill=(190, 225, 245), outline=INK, width=3)
    d.rectangle([x - 150, GROUND - 110, x + 150, GROUND - 90], fill=(150, 98, 64), outline=INK, width=3)
    d.ellipse([x - 26, GROUND - 200, x + 26, GROUND - 150], fill=(200, 200, 215), outline=INK, width=2)   # silhouette derrière la vitre
    d.chord([x - 50, GROUND - 160, x + 50, GROUND - 80], 180, 360, fill=(200, 200, 215), outline=INK, width=2)

def depot_box(d, x, tt, lt, k):
    d.rectangle([x - 90, GROUND - 220, x + 90, GROUND], fill=(240, 200, 60), outline=INK, width=4)
    d.rectangle([x - 60, GROUND - 180, x + 60, GROUND - 166], fill=INK)
    d.text((x, GROUND - 120), "DÉPÔT DES\nDOSSIERS", font=font(24), fill=INK, anchor="mm", align="center")
    a = lt - at(k, "dossier")
    if 0 <= a < 0.6:   # le dossier entre dans la fente
        yy = GROUND - 260 + int(80 * min(1, a / 0.5))
        d.rectangle([x - 45, yy - 50, x + 45, yy], fill=WHITE, outline=INK, width=3)

def gift_tree(d, x, tt):
    d.polygon([(x, GROUND - 330), (x - 110, GROUND - 90), (x + 110, GROUND - 90)], fill=(40, 140, 80), outline=INK)
    d.rectangle([x - 16, GROUND - 90, x + 16, GROUND - 40], fill=(120, 74, 44), outline=INK, width=2)
    for j in range(7):
        bx = x - 70 + (j * 37) % 140; by = GROUND - 120 - (j * 53) % 180; on = (j + int(tt * 6)) % 2
        d.ellipse([bx - 8, by - 8, bx + 8, by + 8], fill=GOLD if on else RED, outline=INK)
    gift(d, x + 90, GROUND - 46, 0.5, BLUE)

def prop(k, d, x, lt, tt):
    if x < -500 or x > W + 500: return
    x = int(x)
    if k == 0: return
    elif k == 1: atm(d, x, tt, lt, 1)
    elif k == 2: bench(d, x)
    elif k == 3: mairie(d, x, tt)
    elif k == 4: market_stall(d, x, tt)
    elif k == 5: rules_board(d, x, tt)
    elif k == 6: door_mailbox(d, x, tt, lt)
    elif k == 7: phone_booth(d, x, tt)
    elif k == 8: guichet(d, x, tt)
    elif k == 9: depot_box(d, x, tt, lt, 9)
    elif k == 10: gift_tree(d, x, tt)

def sky_items(k, im, d, dx, lt, tt):
    c = lambda x: x + dx
    if k == 0:
        calendar(d, c(500), 260, s=1.25 + 0.1 * (1 - ease(lt / 0.3)))
        stk(im, 0, lt, "prime", "PRIME DE NOËL", c(250), 420, "red", 40, -4, "sparkle")
        # le cadeau passe au-dessus de SAMI et s'envole
        a = lt - at(0, "prime")
        if a >= 0:
            gx = 640 - 200 * min(1, a / 0.8) if lt < at(0, "mais") else 440 - 50 + 600 * (lt - at(0, "mais"))
            gy = 560 + 20 * math.sin(tt * 6) - (0 if lt < at(0, "mais") else 500 * (lt - at(0, "mais")))
            if gx < W + 100 and gy > -100: gift(d, c(gx), gy, 0.6)
        stk(im, 0, lt, "peut-être", "… MAIS PAS POUR TOI ?", c(380), 520, "ink", 36, 3, "hit")
    elif k == 1:
        stk(im, 1, lt, "RSA", "RSA", c(150), 200, "navy", 40, -6, "pop")
        stk(im, 1, lt, "l'ASS", "ASS", c(320), 180, "navy", 40, 4, "pop")
        stk(im, 1, lt, "l'AER", "AER", c(490), 200, "navy", 40, -3, "pop")
        stk(im, 1, lt, "cinquante", "152,45 €", c(300), 340, "green", 62, -4, "cash")
        stk(im, 1, lt, "seule", "personne seule, sans enfant", c(330), 430, "white", 24, 2, "pop")
        stk(im, 1, lt, "enfants", "+ AVEC DES ENFANTS", c(470), 500, "gold", 28, -3, "pop")
        stk(im, 1, lt, "automatique", "✓ AUTOMATIQUE", c(250), 570, "ink", 34, 3, "ding")
    elif k == 2:
        stk(im, 2, lt, "cases", "☐ RSA   ☐ ASS   ☐ AER", c(360), 220, "white", 36, -2, "pop")
        stk(im, 2, lt, "rien", "POUR MOI : 0 €", c(420), 350, "red", 44, 4, "fall")
        stk(im, 2, lt, "Attends", "ATTENDS !", c(330), 480, "gold", 60, -5, "hit")
    elif k == 3:
        stk(im, 3, lt, "mairies", "TA MAIRIE", c(220), 200, "navy", 38, -4, "pop")
        stk(im, 3, lt, "aide", "AIDE DE FIN D'ANNÉE", c(420), 290, "gold", 38, 3, "sparkle")
        stk(im, 3, lt, "CCAS", "CCAS", c(200), 380, "red", 56, -5, "hit")
        stk(im, 3, lt, "centre", "Centre Communal\nd'Action Sociale", c(480), 365, "white", 28, 3, "pop")
    elif k == 4:
        stk(im, 4, lt, "l'argent", "€ DE L'ARGENT", c(220), 220, "green", 36, -5, "coin")
        stk(im, 4, lt, "bon", "BON D'ACHAT", c(480), 300, "white", 36, 4, "pop")
        a = lt - at(4, "colis")
        if a >= 0: gift(d, c(180), 440 - int(20 * abs(math.sin(tt * 5))), 0.9 * min(1, 0.3 + a / 0.2))
        stk(im, 4, lt, "colis", "COLIS DE NOËL", c(470), 470, "red", 34, -3, "sparkle")
    elif k == 5:
        stk(im, 5, lt, "piège", "LE PIÈGE", c(250), 190, "red", 48, -5, "hit")
        stk(im, 5, lt, "règles", "CHAQUE COMMUNE\nA SES RÈGLES", c(470), 270, "ink", 30, 3, "pop")
        stk(im, 5, lt, "L'âge", "ÂGE", c(150), 370, "white", 34, -6, "pop")
        stk(im, 5, lt, "revenus", "REVENUS", c(320), 390, "white", 34, 4, "pop")
        stk(im, 5, lt, "l'adresse", "ADRESSE", c(510), 370, "white", 34, -3, "pop")
        a = lt - at(5, "date")
        if a >= 0:   # sablier
            hx, hy = c(560), 450; q = min(1, a / 2.0)
            d.polygon([(hx - 30, hy - 40), (hx + 30, hy - 40), (hx, hy)], fill=(250, 240, 200), outline=INK)
            d.polygon([(hx - 30, hy + 40), (hx + 30, hy + 40), (hx, hy)], fill=(250, 240, 200), outline=INK)
            d.polygon([(hx - 30 * (1 - q), hy - 40 * (1 - q)), (hx + 30 * (1 - q), hy - 40 * (1 - q)), (hx, hy)], fill=GOLD)
            d.polygon([(hx - 30 * q, hy + 40 - 40 * q), (hx + 30 * q, hy + 40 - 40 * q), (hx + 30, hy + 40), (hx - 30, hy + 40)], fill=GOLD)
        stk(im, 5, lt, "date", "DATE LIMITE !", c(300), 470, "red", 40, -3, "tick")
    elif k == 6:
        stk(im, 6, lt, "frapper", "PERSONNE NE VIENDRA\nTE CHERCHER", c(360), 230, "ink", 32, -3, "pop")
        stk(im, 6, lt, "demandes", "PAS DEMANDÉ", c(200), 380, "white", 38, 4, "pop")
        stk(im, 6, lt, "rien", "= 0 €", c(500), 400, "red", 58, -5, "hit")
    elif k == 7:
        stk(im, 7, lt, "gestes", "MES 3 GESTES", c(360), 180, "navy", 42, -3, "sparkle")
        stk(im, 7, lt, "appelle", "① APPELLE TA MAIRIE\nOU TON CCAS", c(380), 310, "white", 32, 3, "ding")
        stk(im, 7, lt, "semaine", "CETTE SEMAINE", c(250), 440, "gold", 32, -4, "pop")
    elif k == 8:
        stk(im, 8, lt, "question", "② UNE SEULE QUESTION", c(360), 190, "navy", 34, -3, "pop")
        stk(im, 8, lt, "Est-ce", "« Il existe une aide\nde fin d'année ? »", c(400), 320, "white", 32, 3, "pop")
        stk(im, 8, lt, "comment", "« Comment je m'inscris ? »", c(360), 450, "gold", 30, -3, "ding")
    elif k == 9:
        stk(im, 9, lt, "Trois", "③ LA DATE LIMITE", c(330), 180, "navy", 36, -3, "pop")
        a = lt - at(9, "limite")
        if a >= 0: calendar(d, c(220), 360, "??", "DATE LIMITE", 0.8, circle=ease(a / 0.6))
        stk(im, 9, lt, "dépose", "DOSSIER DÉPOSÉ À TEMPS", c(450), 480, "green", 30, 3, "stamp", 0.6)
    elif k == 10:
        stk(im, 10, lt, "quelqu'un", "ENVOIE-LA À QUELQU'UN", c(360), 200, "white", 34, -3, "pop")
        stk(im, 10, lt, "rien", "QUI CROIT N'AVOIR DROIT À RIEN", c(380), 290, "ink", 26, 3, "pop")
        a = lt - at(10, "abonne")
        if a >= 0:
            sfx("click", STARTS[10] + at(10, "abonne") + 0.4, key="sub")
            sticker(im, "ABONNE-TOI", c(400), 430, a, "red", int(46 * (1 + 0.07 * math.sin(tt * 6))), -2)

# ---------------- sous-titres sur la route ----------------
KEYW = {"prime", "noël", "rsa", "l'ass", "l'aer", "cent", "cinquante-deux", "euros", "automatique", "rien", "attends", "mairies",
        "aide", "d'année", "ccas", "l'argent", "bon", "d'achat", "colis", "piège", "règles", "l'âge", "revenus", "l'adresse",
        "s'inscrire", "date", "limite", "personne", "demandes", "touches", "gestes", "appelle", "mairie", "question", "m'inscris",
        "dossier", "temps", "abonne-toi", "toi"}
def groups(ws):
    out, cur = [], []
    for k, (w, a, b) in enumerate(ws):
        cur.append(k)
        if len(cur) == 3 or w[-1] in ".,:;?!…": out.append(cur); cur = []
    if cur: out.append(cur)
    return out
def caption(d, k, lt):
    ws = CLIPS[k]["words"]; cur = None
    for j, (w, a, b) in enumerate(ws):
        if lt >= a - 0.02: cur = j
    if cur is None or lt > ws[-1][2] + 0.4: return
    g = next(g for g in groups(ws) if cur in g); words = [ws[j][0].rstrip(".,:;…!?").upper() for j in g]
    size = 56
    while d.textlength("   ".join(words), font=font(size)) > W - 60: size -= 2
    fn = font(size); sp = d.textlength(" ", font=fn) * 1.7
    tw = sum(d.textlength(w, font=fn) for w in words) + sp * (len(words) - 1); x = (W - tw) / 2
    pop = 1 + 0.07 * (1 - ease((lt - ws[cur][1]) / 0.12))
    for j, w in zip(g, words):
        col = (255, 80, 70) if w.lower().strip("«» ") in KEYW else WHITE
        f = font(int(size * pop)) if j == cur else fn
        d.text((x + d.textlength(w, font=fn) / 2, 905), w, font=f, fill=col, anchor="mm", stroke_width=3, stroke_fill=(20, 20, 26))
        x += d.textlength(w, font=fn) + sp

GAGS = {2: ("Spoiler : l'histoire ne s'arrête pas là.", 0.2), 6: ("Le facteur n'apporte pas les aides.", 0.55)}
CONFETTI = {3: "CCAS", 10: "abonne"}

def end_card(im, d, tt):
    k = tt - (TOTAL - END); dx = 720 * (1 - ease(k / SCROLL))
    sticker(im, "CE QU'IL FAUT RETENIR", 360 + dx, 170, k - 0.6, "navy", 34, -2)
    items = (("Prime de Noël (dès le 15/12) :\nautomatique pour RSA, ASS, AER.", "white"),
             ("Aide de la mairie : à demander,\nrègles différentes selon la commune.", "gold"),
             ("Renseigne-toi auprès de\nta mairie ou de ton CCAS.", "green"))
    for j, (txt, st) in enumerate(items):
        if k > 0.9 + j * 0.4: sfx("pop", TOTAL - END + 0.9 + j * 0.4, key=("end", j))
        sticker(im, txt, 360 + dx, 300 + j * 125, k - 0.9 - j * 0.4, st, 26, (-1) ** j * 2)
    sticker(im, "SAMI · MR SECK", 470, 690, k - 2.2, "red", 40, -3)
    d.text((360, 1120), "Contenu éducatif. Vérifie tes droits auprès de", font=font(22), fill=(230, 230, 236), anchor="mm")
    d.text((360, 1154), "ta CAF / MSA et de ta mairie.", font=font(22), fill=(230, 230, 236), anchor="mm")

def frame(tt):
    global NOW
    NOW = tt; wo = woff(tt)
    im = B.street(tt, wo); d = ImageDraw.Draw(im)
    endc = tt >= TOTAL - END
    k = NS - 1 if endc else pos(tt); lt = tt - STARTS[k]
    if endc: sfx("sting", TOTAL - END, key="sting")
    elif k == 0: sfx("boom", 0.0, key="hook")
    else: sfx("swoosh", STARTS[k], key=("wh", k))
    if walking(tt):
        step = int(tt * 3.2); sfx("click", step / 3.2, key=("pas", step))
    for j in (k - 1, k):
        if 0 <= j < NS: prop(j, d, PX + WEND[j] - wo, tt - STARTS[j], tt)
    talk = (not endc) and speaking(tt)
    sx, sy = sami(d, tt, -1 if endc else k, lt, talk, "salut" if endc else POSE.get(k, "neutre"))
    if not endc:
        for j in (k - 1, k):
            if 0 <= j < NS: sky_items(j, im, d, WEND[j] - wo, tt - STARTS[j], tt)
    else: end_card(im, d, tt)
    kz, (shx, shy) = bubbles(d, k, lt, sx, sy) if not endc else (0.0, (0, 0))
    if not endc:
        if k in CONFETTI:
            a0 = at(k, CONFETTI[k]); X.confetti(d, lt - a0)
            if lt >= a0: sfx("sparkle", STARTS[k] + a0 + 0.05, key=("conf", k))
        if k in GAGS:
            txt, frac = GAGS[k]; a = lt - frac * dur(k)
            if a >= 0: sfx("boing", STARTS[k] + frac * dur(k), key=("gag", k)); X.note(im, txt, a, y=1160)
        caption(d, k, lt)
    z = 1.0 + kz + 0.006 * max(0.0, 1 - ((tt * 100 / 60) % 1) * 4)
    if z > 1.001 or shx or shy:
        cw, ch = W / z, H / z
        cx = min(max(W / 2 + shx, cw / 2), W - cw / 2); cy = min(max(H / 2 + shy, ch / 2), H - ch / 2)
        im = im.resize((W, H), Image.BILINEAR, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
    return im

def main():
    out = sys.argv[1]; tmp = out + ".video.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-t", f"{TOTAL:.2f}", tmp], stdin=subprocess.PIPE)
    for f in range(int(TOTAL * FPS)): p.stdin.write(frame(f / FPS).tobytes())
    p.stdin.close(); p.wait()
    trk = fx.build_track(EV, TOTAL, music_gain=0.13, bpm=100, ambience_gain=0.0, melody_gain=0.6); sfxwav = out + ".sfx.wav"
    with wave.open(sfxwav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(fx.SR); w.writeframes((np.clip(trk, -1, 1) * 32767).astype("<i2").tobytes())
    files = [os.path.join(ADIR, c["file"]) for c in CLIPS]
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", tmp] + sum((["-i", f] for f in files), []) + ["-i", sfxwav]
    n = len(files)
    parts = [f"[{k + 1}:a]aresample=44100,pan=stereo|c0=c0|c1=c0,adelay={int(STARTS[k] * 1000)}|{int(STARTS[k] * 1000)}[a{k}]" for k in range(n)]
    fc = ";".join(parts) + ";" + "".join(f"[a{k}]" for k in range(n)) + f"amix=inputs={n}:normalize=0,highpass=f=80,acompressor=threshold=-24dB:ratio=3.5:attack=4:release=80:makeup=5,equalizer=f=3000:t=q:w=1.2:g=4,equalizer=f=200:t=q:w=1:g=2,equalizer=f=7500:t=q:w=1.5:g=-2,apad[vo];"
    fc += f"[{n + 1}:a]volume=0.45[fx];[vo][fx]amix=inputs=2:normalize=0,loudnorm=I=-13:TP=-1.2:LRA=9,aresample=44100[a]"
    subprocess.run(cmd + ["-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                          "-movflags", "+faststart", "-t", f"{TOTAL:.2f}", out], check=True)
    os.remove(tmp); os.remove(sfxwav)
    print(f"{out} — {TOTAL:.1f} s — {len(EV)} effets sonores")

if __name__ == "__main__":
    main()
