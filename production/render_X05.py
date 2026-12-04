"""EXPLIQUÉ PAR SAMI n° 3 — « Les business ennuyeux qui rapportent… vraiment ? » (04/12/2026).

Brief : episodes/EXPLIQUE03_business_ennuyeux_BRIEF.md. Sujet repris d'une vidéo de référence ; texte, personnage,
visuels et sons originaux. Style « rue qui défile » animé (moteur de render_X04).
Tout est dessiné par code (aucune IA, D-001). Voix ElevenLabs Kev (D-002, D-011), dossier audio_X05.
Usage : python3 render_X05.py SORTIE.mp4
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
HERE = os.path.dirname(os.path.abspath(__file__)); ADIR = os.path.join(HERE, "audio_X05")

tighten.MAXP, tighten.TEMPO = 0.08, 1.09
CLIPS = tighten.tighten(json.load(open(os.path.join(ADIR, "clips.json"))), ADIR)
GAP, END = 0.12, 1.4   # pas de carte résumé (D-012)
HOLD = {0: 0.4, 1: 0.2, 5: 0.2, 6: 0.5, 7: 0.4, 8: 0.3, 10: 0.6}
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
    return tot
WEND = [woff(STARTS[k] + SCROLL - 1e-4) if k else 0.0 for k in range(NS)]
def walking(tt):
    k = pos(tt); return k > 0 and tt - STARTS[k] < SCROLL

# ---------------- mots-clés : expression de SAMI, bulle, son ----------------
KEYS = {
    0: [("rentable", "joie", "€", "coin"), ("ennuyeux", "malice", "?", "boing")],
    1: [("resto", "joie", "★", "pop"), ("vêtements", "joie", "★", "pop"), ("concurrence", "choc", "!", "hit")],
    2: [("problèmes", "reflexion", "?", "pop"), ("Trois", "malice", "★", "sparkle")],
    3: [("toilettes", "peur", "!", "boing"), ("partout", "choc", "!", "pop"), ("nettoyer", "peur", "…", "pop")],
    4: [("gouttières", "reflexion", "?", "pop"), ("automne", "joie", "★", "pop"), ("dix", "joie", "€", "cash")],
    5: [("débarras", "joie", "!", "pop"), ("paient", "malice", "€", "coin"), ("ferraille", "rire", "€", "cash")],
    6: [("attention", "choc", "!", "hit")],
    7: [("factures", "malice", "€", "pop"), ("gagnes", "choc", "!", "hit")],
    8: [("règles", "reflexion", "!", "pop"), ("demi-tonne", "choc", "!", "tick"), ("préfecture", "reflexion", "✓", "stamp"), ("toit", "peur", "!", "hit")],
    9: [("problème", "joie", "✓", "pop"), ("concurrence", "joie", "✓", "pop"), ("honnête", "malice", "★", "sparkle")],
    10: [("commentaire", "joie", "?", "pop"), ("abonne", "rire", "★", "sparkle")],
}
EXPR = {0: "neutre", 1: "joie", 2: "reflexion", 3: "peur", 4: "joie", 5: "joie", 6: "choc", 7: "malice", 8: "reflexion", 9: "joie", 10: "rire"}
POSE = {1: "explique", 2: "idee", 3: "explique", 4: "explique", 5: "explique", 7: "explique", 8: "explique", 9: "carnet", 10: "salut"}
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

def sami(im, d, tt, k, lt, talk, pose):
    """SAMI vivant : gestes quand il parle, sauts, écrasement/étirement, gags."""
    e, a = key_state(k, lt) if k >= 0 else (None, None)
    wk = walking(tt); s = 0.5
    y = GROUND - 400 * s
    sqx, sqy = 1.0, 1.0 + 0.012 * math.sin(tt * 3)          # respiration
    if wk:
        ph = (tt * 1.6 * 2) % 1; y -= int(8 * math.sin(math.pi * ph)); sqy += 0.03 * math.sin(math.pi * ph)
    elif a is not None and a < 0.5:
        if a < 0.35: y -= int(40 * math.sin(math.pi * a / 0.35)); sqy += 0.10 * math.sin(math.pi * a / 0.35)
        else: q = math.sin(math.pi * (a - 0.35) / 0.15); sqy -= 0.12 * q; sqx += 0.10 * q     # atterrissage écrasé
    else: y += int(3 * math.sin(tt * (7 if talk else 3)))
    jump = 0
    if k == 10:  # petite danse de fin
        ad = lt - at(10, "abonne")
        if ad >= 0: jump = int(30 * abs(math.sin(ad * 7))); sqy += 0.05 * math.sin(ad * 14)
    if k == 0 and lt < at(0, "rentable"): sqy += 0.04 * math.sin(lt * 2.5)    # bâillement (il s'étire)
    # gestes : il change de pose quand il parle (pas pendant la marche)
    if wk: pz = "neutre"
    elif jump: pz = ["salut", "idee", "hanches"][int(tt * 4) % 3]
    elif talk and pose in ("neutre", "explique"): pz = [pose, "explique", "hanches", "explique"][int(lt / 1.1) % 4]
    else: pz = pose
    d.ellipse([SAMI_X - int(60 * sqx * (1 - jump / 300)), GROUND - 8, SAMI_X + int(60 * sqx * (1 - jump / 300)), GROUND + 8], fill=(160, 160, 156))
    LW, LH = 420, 560; lay = Image.new("RGBA", (LW, LH), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    S_.draw(ld, LW // 2, LH - 30 - int(400 * s), s, e or EXPR.get(k, "joie"), pz, tt,
            talk=talk and (a is None or a > 0.35), walk=(tt * 1.6) if wk else None)
    if abs(sqx - 1) > 0.004 or abs(sqy - 1) > 0.004:
        lay = lay.resize((int(LW * sqx), int(LH * sqy)), Image.BILINEAR)
    feet_y = int(y + 400 * s) - jump
    im.paste(lay, (SAMI_X - lay.width // 2, feet_y - lay.height + int(30 * sqy)), lay)
    hy = int(feet_y - 235 * sqy)
    emote(d, k, lt, tt, e or EXPR.get(k, "joie"), SAMI_X, hy, a)
    return SAMI_X, int(y) - jump

def emote(d, k, lt, tt, e, x, hy, a):
    """Petits effets autour de la tête selon l'émotion."""
    if e in ("joie", "rire", "malice") and a is not None and a < 1.2:
        for j in range(4):
            ang = tt * 3 + j * math.tau / 4; px, py = x + 70 * math.cos(ang), hy - 20 + 22 * math.sin(ang)
            q = 7 + 3 * math.sin(tt * 9 + j)
            d.line([(px - q, py), (px + q, py)], fill=GOLD, width=3); d.line([(px, py - q), (px, py + q)], fill=GOLD, width=3)
    if e == "rire" and a is not None and a < 1.5:
        for j in range(2):
            py = hy - 60 - ((tt * 60 + j * 40) % 80); px = x + 60 + 10 * math.sin(tt * 5 + j)
            d.text((px, py), "♪", font=font(30), fill=(120, 60, 200), anchor="mm", stroke_width=2, stroke_fill=WHITE)
    if e == "choc" and a is not None and a < 0.6:
        for j in range(8):
            ang = j * math.tau / 8; r0 = 60 + 30 * a; r1 = r0 + 18
            d.line([(x + r0 * math.cos(ang), hy + r0 * math.sin(ang)), (x + r1 * math.cos(ang), hy + r1 * math.sin(ang))], fill=INK, width=4)
    if e in ("peur", "triste"):
        py = hy - 10 + (tt * 90) % 50
        d.polygon([(x + 50, py - 14), (x + 42, py + 2), (x + 58, py + 2)], fill=(120, 190, 250), outline=INK)
        d.ellipse([x + 42, py - 4, x + 58, py + 10], fill=(120, 190, 250), outline=INK, width=2)
    if e == "colere":
        for j in range(2):
            q = (tt * 2 + j * 0.5) % 1; px = x + (-40 if j else 40); py = hy - 50 - 50 * q; r = 10 + 14 * q
            d.ellipse([px - r, py - r, px + r, py + r], fill=(235, 235, 240), outline=(150, 150, 160), width=2)
    if e == "reflexion":
        for j in range(3):
            d.ellipse([x + 50 + j * 16 - 4, hy - 60 - j * 14 - 4, x + 50 + j * 16 + 4, hy - 60 - j * 14 + 4], fill=WHITE, outline=INK)
    if k == 0 and lt < at(0, "rentable") + 0.2:   # gag : il s'ennuie, des « Z » s'envolent
        sfx("yawn", 0.25, key="yawn")
        for j in range(3):
            q = (lt * 0.8 + j * 0.33) % 1
            d.text((x + 50 + 40 * q, hy - 40 - 90 * q), "Z", font=font(int(20 + 18 * q)), fill=(70, 80, 120), anchor="mm", stroke_width=2, stroke_fill=WHITE)
    if k == 8 and lt >= at(8, "toit") - 0.2:   # casque de chantier
        d.chord([x - 52, hy - 78, x + 52, hy + 10], 180, 360, fill=(250, 200, 40), outline=INK, width=3)
        d.rectangle([x - 62, hy - 36, x + 62, hy - 26], fill=(250, 200, 40), outline=INK, width=2)
        if lt < at(8, "toit") + 0.1: sfx("pop", STARTS[8] + at(8, "toit") - 0.2, key="casque")

# ---------------- animations de rue ----------------
CARS = [(t0, (t0 * 7.3) % 1) for t0 in [2.0 + 5.3 * i + (i % 3) * 0.9 for i in range(12)]]
CAR_COLS = [(230, 70, 60), (60, 140, 220), (250, 200, 50), (90, 190, 110), (240, 140, 60), (170, 90, 200)]
def car(d, x, y, col, kind):
    if kind == 1:   # petit bus
        d.rounded_rectangle([x - 110, y - 80, x + 110, y], 14, fill=col, outline=INK, width=4)
        for j in range(4): d.rectangle([x - 95 + j * 48, y - 66, x - 60 + j * 48, y - 40], fill=(190, 225, 245), outline=INK, width=2)
        wh = (x - 70, x + 70)
    else:
        d.rounded_rectangle([x - 80, y - 40, x + 80, y], 12, fill=col, outline=INK, width=4)
        d.polygon([(x - 50, y - 40), (x - 30, y - 74), (x + 34, y - 74), (x + 56, y - 40)], fill=col, outline=INK)
        d.polygon([(x - 38, y - 42), (x - 24, y - 66), (x + 2, y - 66), (x + 2, y - 42)], fill=(190, 225, 245), outline=INK)
        d.polygon([(x + 8, y - 42), (x + 8, y - 66), (x + 28, y - 66), (x + 44, y - 42)], fill=(190, 225, 245), outline=INK)
        d.ellipse([x - 86, y - 30, x - 72, y - 18], fill=(255, 240, 160), outline=INK, width=2)
        wh = (x - 48, x + 48)
    for wx in wh:
        d.ellipse([wx - 18, y - 16, wx + 18, y + 20], fill=INK); d.ellipse([wx - 7, y - 5, wx + 7, y + 9], fill=(200, 200, 205))

def street_life(d, tt):
    for i, (t0, r) in enumerate(CARS):
        a = tt - t0
        if 0 <= a < 2.2:
            x = W + 140 - 650 * a; kind = 1 if i % 4 == 2 else 0
            sfx("carpass", t0 + 0.3, key=("car", i))
            if i % 3 == 1: sfx("honk", t0 + 0.9, key=("honk", i))
            car(d, x, 1110, CAR_COLS[i % len(CAR_COLS)], kind)
            for j in range(3): d.line([(x + 95 + j * 6, 1080 + j * 10), (x + 140 + j * 12, 1080 + j * 10)], fill=(200, 200, 205), width=3)
    for i in range(7):   # oiseaux
        t0 = 4 + 8.5 * i; a = tt - t0
        if 0 <= a < 4:
            sfx("chirp", t0 + 0.5, key=("bird", i))
            for j in range(2):
                bx = -40 + 220 * a + j * 50; by = 130 + 40 * (i % 3) + 15 * math.sin(a * 3 + j) + j * 20
                w_ = 16 * (0.4 + 0.6 * abs(math.sin(tt * 9 + j)))
                d.line([(bx - 16, by - w_ + 8), (bx, by), (bx + 16, by - w_ + 8)], fill=INK, width=3)

def garland(d, tt):
    pts = [(x, 96 + 40 * math.sin(math.pi * x / W)) for x in range(-20, W + 21, 20)]
    d.line(pts, fill=(40, 90, 50), width=3)
    for j, (x, y) in enumerate(pts[1:-1:2]):
        on = (j + int(tt * 5)) % 3
        c = [(255, 80, 70), (255, 214, 90), (90, 200, 120)][on]
        d.ellipse([x - 7, y, x + 7, y + 16], fill=c, outline=INK)

def snow(d, tt):
    rnd = random.Random(77)
    for j in range(46):
        x0 = rnd.uniform(0, W); sp = rnd.uniform(40, 90); ph = rnd.uniform(0, 99); r = rnd.choice((3, 4, 5))
        y = (rnd.uniform(0, H) + sp * tt) % (H + 20) - 10; x = x0 + 18 * math.sin(tt * 0.9 + ph)
        if y < GROUND or y > 1180: d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE)

def speed_lines(d, tt):
    k = pos(tt); lt = tt - STARTS[k]
    if k == 0 or lt >= SCROLL or tt >= TOTAL - END: return
    v = math.sin(math.pi * lt / SCROLL)
    rnd = random.Random(k)
    for j in range(9):
        y = rnd.uniform(160, GROUND - 40); L = 80 + 160 * v; x = (rnd.uniform(0, W) - 1400 * lt) % (W + 200) - 100
        d.line([(x, y), (x + L, y)], fill=(255, 255, 255), width=4)

def dust(d, tt):
    if not walking(tt): return
    st = int(tt * 3.2); a = tt - st / 3.2
    if a < 0.3:
        side = -1 if st % 2 else 1
        for j in range(3):
            r = 6 + 20 * a; px = SAMI_X + side * 20 - 25 * a * (j + 1); py = GROUND - 4 - 8 * j * a
            d.ellipse([px - r, py - r * 0.6, px + r, py + r * 0.6], fill=(225, 225, 220), outline=(180, 180, 175))

# ---------------- étiquettes ----------------
sticker = B.sticker
def stk(im, k, lt, frag, txt, cx, cy, style="white", size=34, rot=-3, snd="pop", delay=0.0):
    a0 = at(k, frag, -99) if isinstance(frag, str) else frag
    if a0 < -50: return
    a0 += delay
    if lt >= a0:
        sfx(snd, STARTS[k] + a0, key=("stk", k, txt))
        sticker(im, txt, cx, cy, lt - a0, style, size, rot + 1.6 * math.sin(STARTS[k] * 0 + NOW * 2.4 + (hash(txt) % 7)))

# ---------------- dessins ----------------
def coin(d, x, y, r, tt=0.0):
    w = abs(math.cos(tt * 4)) * r
    d.ellipse([x - w, y - r, x + w, y + r], fill=(255, 200, 40), outline=INK, width=4)
    if w > r * 0.4: d.text((x, y), "€", font=font(int(r * 1.1)), fill=(150, 90, 0), anchor="mm")
    for j in range(4):
        ang = tt * 2 + j * math.tau / 4; q = 8 + 4 * math.sin(tt * 8 + j); px, py = x + (r + 24) * math.cos(ang), y + (r + 24) * math.sin(ang)
        d.line([(px - q, py), (px + q, py)], fill=GOLD, width=3); d.line([(px, py - q), (px, py + q)], fill=GOLD, width=3)

def bill(d, x, y, sc, label, col=(120, 190, 120)):
    w, h = int(150 * sc), int(78 * sc)
    if w < 6: return
    d.rounded_rectangle([x - w, y - h, x + w, y + h], max(4, int(12 * sc)), fill=col, outline=INK, width=4)
    d.ellipse([x - h * 0.6, y - h * 0.6, x + h * 0.6, y + h * 0.6], outline=(60, 120, 70), width=3)
    f = font(max(12, int(34 * sc)))
    d.text((x, y), label, font=f, fill=(20, 60, 30), anchor="mm", stroke_width=3, stroke_fill=WHITE)

def grey_shop(d, x, tt):
    d.rectangle([x - 170, GROUND - 260, x + 170, GROUND], fill=(176, 178, 186), outline=INK, width=4)
    d.rectangle([x - 170, GROUND - 260, x + 170, GROUND - 210], fill=(140, 142, 150), outline=INK, width=4)
    d.text((x, GROUND - 235), "QUINCAILLERIE", font=font(26), fill=(230, 230, 236), anchor="mm")
    d.rectangle([x - 140, GROUND - 190, x + 40, GROUND - 60], fill=(200, 210, 220), outline=INK, width=3)
    for j in range(3): d.rectangle([x - 125 + j * 55, GROUND - 120, x - 85 + j * 55, GROUND - 70], fill=(150, 150, 160), outline=INK, width=2)
    d.rectangle([x + 70, GROUND - 170, x + 140, GROUND], fill=(120, 120, 130), outline=INK, width=3)

def mini_person(d, x, y, col, sign, tt, j):
    b = int(4 * abs(math.sin(tt * 6 + j)))
    d.rectangle([x - 12, y - 60 - b, x + 12, y - 20 - b], fill=col, outline=INK, width=2)
    d.ellipse([x - 13, y - 88 - b, x + 13, y - 62 - b], fill=(240, 200, 160), outline=INK, width=2)
    d.line([(x - 6, y - 20), (x - 6, y)], fill=INK, width=4); d.line([(x + 6, y - 20), (x + 6, y)], fill=INK, width=4)
    d.line([(x + 12, y - 50 - b), (x + 22, y - 110 - b)], fill=INK, width=3)
    d.rectangle([x - 4, y - 140 - b, x + 50, y - 108 - b], fill=WHITE, outline=INK, width=2)
    d.text((x + 23, y - 124 - b), sign, font=font(13), fill=RED, anchor="mm")

def trendy_street(d, x, tt):
    for j, (nm, c) in enumerate((("RESTO", (214, 90, 70)), ("T-SHIRTS", (90, 110, 200)))):
        xx = x - 140 + j * 230
        d.rectangle([xx - 100, GROUND - 240, xx + 100, GROUND], fill=(250, 236, 214), outline=INK, width=4)
        for q in range(5): d.polygon([(xx - 100 + q * 40, GROUND - 200), (xx - 60 + q * 40, GROUND - 200), (xx - 60 + q * 40, GROUND - 175), (xx - 100 + q * 40, GROUND - 175)], fill=c if q % 2 == 0 else WHITE, outline=INK)
        d.rectangle([xx - 100, GROUND - 240, xx + 100, GROUND - 200], fill=c, outline=INK, width=3)
        d.text((xx, GROUND - 220), nm, font=font(24), fill=WHITE, anchor="mm")
        d.rectangle([xx - 70, GROUND - 160, xx + 70, GROUND - 40], fill=(190, 225, 245), outline=INK, width=3)
    cols = [(230, 70, 60), (60, 140, 220), (250, 200, 50), (90, 190, 110), (240, 140, 60), (170, 90, 200)]
    for j in range(6): mini_person(d, x - 210 + j * 70, GROUND, cols[j], "RESTO" if j % 2 else "T-SHIRT", tt, j)

def loop_sign(d, x, tt):
    d.rectangle([x - 8, GROUND - 150, x + 8, GROUND], fill=(80, 84, 94))
    d.ellipse([x - 90, GROUND - 330, x + 90, GROUND - 150], fill=WHITE, outline=INK, width=4)
    a0 = (tt * 120) % 360
    d.arc([x - 60, GROUND - 300, x + 60, GROUND - 180], a0, a0 + 300, fill=(40, 150, 80), width=12)
    ax = x + 60 * math.cos(math.radians(a0 + 300)); ay = GROUND - 240 + 60 * math.sin(math.radians(a0 + 300))
    d.ellipse([ax - 12, ay - 12, ax + 12, ay + 12], fill=(40, 150, 80))

def toilets(d, x, tt, lt):
    for j in range(3):
        xx = x - 130 + j * 120
        d.rounded_rectangle([xx - 48, GROUND - 230, xx + 48, GROUND], 10, fill=(40, 110, 200), outline=INK, width=4)
        d.rounded_rectangle([xx - 54, GROUND - 246, xx + 54, GROUND - 222], 10, fill=(30, 80, 160), outline=INK, width=3)
        d.rectangle([xx - 34, GROUND - 200, xx + 34, GROUND - 20], fill=(60, 140, 220), outline=INK, width=2)
        d.ellipse([xx + 18, GROUND - 116, xx + 28, GROUND - 106], fill=(220, 40, 40))
        for q in range(2):   # odeurs
            ph = (tt * 0.8 + q * 0.5 + j * 0.2) % 1; yy = GROUND - 260 - 60 * ph
            pts = [(xx - 10 + q * 20 + 8 * math.sin(yy / 9 + v), yy - v * 6) for v in range(6)]
            d.line(pts, fill=(120, 190, 90), width=3)
    if lt > 0: sfx("fly", STARTS[3] + 0.4, key="fly")
    for j in range(3):   # mouches
        ang = tt * (5 + j) + j * 2; fx_, fy = x - 10 + 120 * math.cos(ang), GROUND - 290 + 30 * math.sin(ang * 1.7)
        d.ellipse([fx_ - 4, fy - 4, fx_ + 4, fy + 4], fill=INK)
        w = 5 + 3 * abs(math.sin(tt * 40 + j))
        d.ellipse([fx_ - w, fy - 10, fx_, fy - 2], outline=INK, fill=WHITE); d.ellipse([fx_, fy - 10, fx_ + w, fy - 2], outline=INK, fill=WHITE)

def gutter_house(d, x, tt, lt):
    d.rectangle([x - 150, GROUND - 220, x + 150, GROUND], fill=(245, 214, 165), outline=INK, width=4)
    d.polygon([(x - 175, GROUND - 218), (x, GROUND - 330), (x + 175, GROUND - 218)], fill=(214, 90, 70), outline=INK)
    d.rectangle([x - 180, GROUND - 222, x + 180, GROUND - 206], fill=(170, 170, 180), outline=INK, width=3)   # gouttière
    d.rectangle([x + 166, GROUND - 206, x + 178, GROUND], fill=(170, 170, 180), outline=INK, width=2)
    for j in range(5): d.ellipse([x - 160 + j * 70, GROUND - 230, x - 136 + j * 70, GROUND - 212], fill=(200, 120, 40), outline=INK)   # feuilles bouchées
    d.rectangle([x - 40, GROUND - 120, x + 20, GROUND], fill=(120, 74, 44), outline=INK, width=3)
    d.rectangle([x + 50, GROUND - 170, x + 120, GROUND - 110], fill=(170, 215, 245), outline=INK, width=3)
    lx = x - 120   # échelle
    d.line([(lx - 30, GROUND), (lx + 10, GROUND - 230)], fill=(150, 110, 60), width=6); d.line([(lx + 10, GROUND), (lx + 50, GROUND - 230)], fill=(150, 110, 60), width=6)
    for j in range(6):
        yy = GROUND - 20 - j * 36; d.line([(lx - 26 + j * 6.5, yy), (lx + 14 + j * 6.5, yy)], fill=(150, 110, 60), width=4)

def falling_leaves(d, tt, k, lt):
    if k != 4: return
    rnd = random.Random(44)
    for j in range(10):
        x0 = rnd.uniform(60, 700); sp = rnd.uniform(60, 110); ph = rnd.uniform(0, 6)
        y = (rnd.uniform(-200, 600) + sp * lt) % 760 + 20; x = x0 + 30 * math.sin(lt * 2 + ph)
        c = [(214, 120, 40), (230, 170, 40), (190, 80, 40)][j % 3]
        d.ellipse([x - 10, y - 6, x + 10, y + 6], fill=c, outline=INK)

def van(d, x, tt, label="DÉBARRAS"):
    d.rectangle([x - 150, GROUND - 150, x + 60, GROUND - 30], fill=WHITE, outline=INK, width=4)
    d.polygon([(x + 60, GROUND - 130), (x + 120, GROUND - 130), (x + 150, GROUND - 80), (x + 150, GROUND - 30), (x + 60, GROUND - 30)], fill=WHITE, outline=INK)
    d.polygon([(x + 70, GROUND - 122), (x + 114, GROUND - 122), (x + 138, GROUND - 84), (x + 70, GROUND - 84)], fill=(190, 225, 245), outline=INK)
    d.rectangle([x - 150, GROUND - 100, x + 150, GROUND - 88], fill=(250, 170, 40))
    d.text((x - 45, GROUND - 124), label, font=font(22), fill=INK, anchor="mm")
    for wx in (x - 100, x + 100):
        d.ellipse([wx - 24, GROUND - 52, wx + 24, GROUND - 4], fill=INK); d.ellipse([wx - 10, GROUND - 38, wx + 10, GROUND - 18], fill=(200, 200, 205))

def debarras(d, x, tt, lt):
    van(d, x - 40, tt)
    fx0 = x + 170
    d.rounded_rectangle([fx0 - 34, GROUND - 160, fx0 + 34, GROUND], 8, fill=(235, 240, 245), outline=INK, width=3)   # vieux frigo
    d.line([(fx0 - 34, GROUND - 100), (fx0 + 34, GROUND - 100)], fill=INK, width=3)
    d.rectangle([fx0 + 20, GROUND - 140, fx0 + 26, GROUND - 112], fill=INK)
    for j in range(5):   # ferraille
        px = x + 110 + j * 18; d.line([(px, GROUND - 4), (px + 30, GROUND - 40 - j * 4)], fill=(120, 120, 130), width=6)
    if lt >= at(5, "ferraille"):
        for j in range(3):
            q = ((lt - at(5, "ferraille")) * 1.5 + j * 0.33) % 1
            coin(d, x + 120 + j * 30, GROUND - 60 - 120 * q, 12, tt + j)

def calculator(d, x, tt):
    d.rounded_rectangle([x - 90, GROUND - 260, x + 90, GROUND], 18, fill=(60, 64, 74), outline=INK, width=4)
    d.rectangle([x - 70, GROUND - 240, x + 70, GROUND - 190], fill=(170, 220, 160), outline=INK, width=3)
    d.text((x + 60, GROUND - 215), "= ?", font=font(30), fill=INK, anchor="rm")
    for r in range(4):
        for c in range(3):
            on = (r * 3 + c + int(tt * 6)) % 7 == 0
            d.rounded_rectangle([x - 66 + c * 46, GROUND - 175 + r * 42, x - 32 + c * 46, GROUND - 141 + r * 42], 6, fill=(255, 200, 60) if on else (220, 220, 228), outline=INK, width=2)

def scale_sacks(d, x, tt, lt):
    d.rectangle([x - 110, GROUND - 30, x + 110, GROUND], fill=(150, 150, 160), outline=INK, width=3)
    d.rectangle([x - 40, GROUND - 70, x + 40, GROUND - 30], fill=(60, 64, 74), outline=INK, width=3)
    d.text((x, GROUND - 50), "0,5 T", font=font(22), fill=(120, 230, 140), anchor="mm")
    for j in range(3):
        sx_ = x - 70 + j * 70; d.rounded_rectangle([sx_ - 30, GROUND - 130, sx_ + 30, GROUND - 70], 14, fill=(40, 40, 50), outline=INK, width=3)
    d.rectangle([x + 150, GROUND - 80, x + 230, GROUND], fill=(214, 90, 70), outline=INK, width=3)   # bout de toit
    d.polygon([(x + 140, GROUND - 78), (x + 190, GROUND - 130), (x + 240, GROUND - 78)], fill=(150, 60, 50), outline=INK)

def prop(k, d, x, lt, tt):
    if x < -500 or x > W + 500: return
    x = int(x)
    if k == 0: grey_shop(d, x, tt)
    elif k == 1: trendy_street(d, x, tt)
    elif k == 2: loop_sign(d, x, tt)
    elif k == 3: toilets(d, x, tt, lt)
    elif k == 4: gutter_house(d, x, tt, lt)
    elif k == 5: debarras(d, x, tt, lt)
    elif k == 7: van(d, x, tt, "MON CAMION")
    elif k == 8: scale_sacks(d, x, tt, lt)
    elif k == 10: calculator(d, x, tt)

def sky_items(k, im, d, dx, lt, tt):
    c = lambda x: x + dx
    if k == 0:
        if lt >= at(0, "rentable"): coin(d, c(520), 300, 46, tt)
        sticker(im, "LE PLUS ENNUYEUX…\nLE PLUS RENTABLE ?", c(380), 440, lt + 0.35, "red", 36, -3)   # accroche dès la 1re image (D-012)
    elif k == 1:
        stk(im, 1, lt, "resto", "OUVRIR UN RESTO", c(230), 200, "white", 32, -4)
        stk(im, 1, lt, "vêtements", "LANCER SA MARQUE", c(480), 280, "white", 32, 4)
        stk(im, 1, lt, "concurrence", "CONCURRENCE !!!", c(360), 400, "red", 52, -3, "hit")
    elif k == 2:
        stk(im, 2, lt, "problèmes", "LES PROBLÈMES\nQUI REVIENNENT", c(400), 230, "ink", 36, 3, "pop")
        stk(im, 2, lt, "Trois", "3 EXEMPLES", c(300), 380, "gold", 44, -4, "sparkle")
    elif k == 3:
        stk(im, 3, lt, "Un", "① TOILETTES MOBILES", c(360), 180, "navy", 36, -3, "pop")
        stk(im, 3, lt, "Chantiers", "CHANTIERS · FESTIVALS · MARCHÉS", c(360), 280, "white", 26, 2, "pop")
        stk(im, 3, lt, "livrer", "LIVRER · VIDER · NETTOYER", c(380), 380, "gold", 30, -3, "pop")
    elif k == 4:
        stk(im, 4, lt, "Deux", "② GOUTTIÈRES", c(300), 180, "navy", 38, -3, "pop")
        stk(im, 4, lt, "automne", "CHAQUE AUTOMNE", c(470), 270, "white", 32, 4, "pop")
        stk(im, 4, lt, "dix", "10 À 20 € / MÈTRE", c(360), 380, "green", 46, -3, "cash")
        stk(im, 4, lt, "sites", "source : sites de devis", c(420), 450, "white", 20, 2, "pop")
    elif k == 5:
        stk(im, 5, lt, "Trois", "③ DÉBARRAS", c(300), 180, "navy", 38, -3, "pop")
        stk(im, 5, lt, "Déménagement", "DÉMÉNAGEMENT", c(200), 270, "white", 28, -4)
        stk(im, 5, lt, "succession", "SUCCESSION", c(450), 290, "white", 28, 4)
        stk(im, 5, lt, "grenier", "GRENIER PLEIN", c(320), 360, "white", 28, -2)
        stk(im, 5, lt, "ferraille", "FERRAILLE = €", c(470), 440, "gold", 36, 3, "cash")
    elif k == 6:
        stk(im, 6, lt, "personne", "CE QUE PERSONNE\nNE TE DIT", c(400), 300, "red", 40, -3, "hit")
    elif k == 7:
        items = [("camion", "CAMION"), ("l'essence", "ESSENCE"), ("l'assurance", "ASSURANCE"), ("cotisations", "COTISATIONS"), ("déchetterie", "DÉCHETTERIE")]
        n = sum(1 for f, _ in items if lt >= at(7, f, 99))
        if lt >= at(7, "factures"):
            sfx("cash", STARTS[7] + at(7, "factures"), key="facture")
            bill(d, c(430), 300, 1.15 - 0.14 * n, "FACTURÉ" if n < 5 else "GAGNÉ", (120, 190, 120) if n < 5 else (255, 200, 60))
        for j, (f, txt) in enumerate(items):
            stk(im, 7, lt, f, "− " + txt, c([170, 560, 200, 560, 380][j]), [200, 210, 440, 450, 520][j], "red", 26, (-1) ** j * 4, "fall")
        stk(im, 7, lt, "factures", "FACTURÉ ≠ GAGNÉ", c(300), 120, "ink", 32, -2, "pop", 0.1)
    elif k == 8:
        stk(im, 8, lt, "règles", "IL Y A DES RÈGLES", c(330), 170, "red", 36, -3, "pop")
        stk(im, 8, lt, "demi-tonne", "> 0,5 T DE DÉCHETS\nPAR CHARGEMENT", c(450), 270, "white", 28, 3, "tick")
        stk(im, 8, lt, "préfecture", "DÉCLARATION EN PRÉFECTURE\n(FRANCE)", c(380), 380, "ink", 26, -2, "stamp")
        stk(im, 8, lt, "toit", "SÉCURITÉ D'ABORD", c(470), 480, "gold", 32, 4, "hit")
    elif k == 9:
        stk(im, 9, lt, 0.05, "LA RÈGLE DE SAMI", c(360), 180, "navy", 38, -3, "sparkle")
        for j, (f, txt) in enumerate((("problème", "✓ UN PROBLÈME QUI REVIENT"), ("concurrence", "✓ PEU DE CONCURRENCE"), ("honnête", "✓ UN CALCUL HONNÊTE"))):
            stk(im, 9, lt, f, txt, c(380 + (-1) ** j * 25), 290 + j * 100, ["white", "white", "green"][j], 30, (-1) ** j * 3, "pop")
    elif k == 10:
        stk(im, 10, lt, "commentaire", "QUEL BUSINESS\nJE CALCULE ?", c(380), 220, "white", 34, -3, "pop")
        a = lt - at(10, "abonne")
        if a >= 0:
            sfx("click", STARTS[10] + at(10, "abonne") + 0.4, key="sub")
            sticker(im, "ABONNE-TOI", c(400), 400, a, "red", int(46 * (1 + 0.07 * math.sin(tt * 6))), -2)

# ---------------- sous-titres sur la route ----------------
KEYW = {"business", "rentable", "ennuyeux", "resto", "marque", "vêtements", "concurrence", "problèmes", "trois", "toilettes", "mobiles",
        "partout", "livrer", "vider", "nettoyer", "gouttières", "automne", "dix", "vingt", "euros", "mètre", "débarras", "ferraille",
        "revend", "attention", "personne", "factures", "gagnes", "camion", "l'essence", "l'assurance", "cotisations", "déchetterie",
        "règles", "demi-tonne", "déclaration", "préfecture", "toit", "sécurité", "règle", "problème", "honnête", "commentaire", "abonne-toi"}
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

GAGS = {3: ("Ça sent le business… et pas que.", 0.62), 7: ("Le camion ne se paie pas tout seul.", 0.8)}
CONFETTI = {9: "honnête", 10: "abonne"}

def end_card(im, d, tt):
    k = tt - (TOTAL - END); dx = 720 * (1 - ease(k / SCROLL))
    sticker(im, "CE QU'IL FAUT RETENIR", 360 + dx, 170, k - 0.6, "navy", 34, -2)
    items = (("Ennuyeux ne veut pas dire facile :\nun problème qui revient = une demande.", "white"),
             ("Facturé ≠ gagné : enlève\ntoutes les charges.", "gold"),
             ("Chaque métier a ses règles :\nvérifie celles de ton pays.", "green"))
    for j, (txt, st) in enumerate(items):
        if k > 0.9 + j * 0.4: sfx("pop", TOTAL - END + 0.9 + j * 0.4, key=("end", j))
        sticker(im, txt, 360 + dx, 300 + j * 125, k - 0.9 - j * 0.4, st, 26, (-1) ** j * 2)
    sfx("jingle", TOTAL - END + 0.1, key="jingle_end")
    sticker(im, "SAMI · MR SECK", 470, 690, k - 2.2, "red", 40, -3)
    d.text((360, 1120), "Contenu éducatif, pas un conseil en investissement.", font=font(22), fill=(230, 230, 236), anchor="mm")
    d.text((360, 1154), "Aucun revenu n'est garanti.", font=font(22), fill=(230, 230, 236), anchor="mm")

def spotlight(im, k, lt):
    if k != 6: return im
    a = min(1, lt / 0.3) * 0.62
    mask = Image.new("L", (W, H), int(255 * a)); md = ImageDraw.Draw(mask)
    md.ellipse([SAMI_X - 150, GROUND - 330, SAMI_X + 150, GROUND + 30], fill=0)
    dark = Image.new("RGB", (W, H), (10, 10, 20))
    return Image.composite(dark, im, mask)

def _hcoin(d, x, y, r, tt):
    w = abs(math.cos(tt * 4)) * r
    d.ellipse([x - w, y - r, x + w, y + r], fill=(255, 200, 40), outline=INK, width=3)
    if w > r * 0.4: d.text((x, y), "€", font=font(int(r * 1.1)), fill=(150, 90, 0), anchor="mm")

def frame(tt):
    global NOW
    NOW = tt; wo = woff(tt)
    im = B.street(tt, wo); d = ImageDraw.Draw(im)
    endc = False   # plus de carte résumé : fin sur « abonne-toi » (D-012)
    k = NS - 1 if endc else pos(tt); lt = tt - STARTS[k]
    if endc: sfx("sting", TOTAL - END, key="sting")
    elif k == 0: sfx("boom", 0.0, key="hook"); sfx("hit", 0.0, key="hook2"); sfx("cash", 0.08, key="hook3"); sfx("slide_up", 0.18, key="hook4")
    else: sfx("swoosh", STARTS[k], key=("wh", k))
    if walking(tt):
        step = int(tt * 3.2); sfx("step", step / 3.2, key=("pas", step))
    garland(d, tt); speed_lines(d, tt)
    for j in (k - 1, k):
        if 0 <= j < NS: prop(j, d, PX + WEND[j] - wo, tt - STARTS[j], tt)
    if not endc: falling_leaves(d, tt, k, lt)
    if k == 6 and not endc: sfx("riser", STARTS[6] + 0.05, key="riser6")
    dust(d, tt)
    talk = (not endc) and speaking(tt)
    sx, sy = sami(im, d, tt, -1 if endc else k, lt, talk, "salut" if endc else POSE.get(k, "neutre"))
    im = spotlight(im, k, lt) if not endc else im; d = ImageDraw.Draw(im)
    if not endc:
        for j in (k - 1, k):
            if 0 <= j < NS: sky_items(j, im, d, WEND[j] - wo, tt - STARTS[j], tt)
    else: end_card(im, d, tt)
    if k == 0 and lt < 1.8 and not endc:   # étiquette du prénom
        sfx("plop", 0.2, key="nametag"); sticker(im, "SAMI", SAMI_X + 130, GROUND - 230, lt - 0.2, "gold", 28, -6)
    street_life(d, tt); snow(d, tt)
    kz, (shx, shy) = bubbles(d, k, lt, sx, sy) if not endc else (0.0, (0, 0))
    if not endc:
        if k in CONFETTI:
            a0 = at(k, CONFETTI[k]); X.confetti(d, lt - a0)
            if lt >= a0: sfx("sparkle", STARTS[k] + a0 + 0.05, key=("conf", k))
        if k in GAGS:
            txt, frac = GAGS[k]; a = lt - frac * dur(k)
            if a >= 0: sfx("boing", STARTS[k] + frac * dur(k), key=("gag", k)); X.note(im, txt, a, y=1225)
        caption(d, k, lt)
    if k == NS - 1 and lt >= at(k, "abonne"):   # mentions + signature sur le dernier plan (D-012)
        sfx("sting", TOTAL - END, key="sting")
        sticker(im, "SAMI · MR SECK", 500, 715, tt - (TOTAL - END) + 0.2, "red", 34, -3)
        d.text((360, 1190), 'Contenu éducatif, pas un conseil en investissement.', font=font(21), fill=(230, 230, 236), anchor="mm")
        d.text((360, 1224), "Aucun revenu n'est garanti.", font=font(21), fill=(230, 230, 236), anchor="mm")
    # HOOK VISUEL (D-012) : zoom choc + secousse dès la 1re image, pluie de pièces
    if tt < 0.5:
        kz = max(kz, 0.2 * (1 - ease(tt / 0.5)))
        r_ = random.Random(int(tt * 100)); shx, shy = r_.randint(-10, 10), r_.randint(-10, 10)
    if tt < 1.6:
        for j in range(9):
            q = tt / 1.6; cx_ = 60 + j * 78 + 20 * math.sin(j * 3); cy_ = 40 + 50 * (j % 4) + (700 + 90 * (j % 3)) * q
            _hcoin(d, cx_, cy_, 16, tt * 3 + j)
    if k > 0 and lt < 0.25: kz = max(kz, 0.03 * (1 - lt / 0.25))   # petit « punch » à chaque nouveau plan
    z = 1.0 + kz + 0.006 * max(0.0, 1 - ((tt * 100 / 60) % 1) * 4)
    if z > 1.001 or shx or shy:
        cw, ch = W / z, H / z
        cx = min(max(W / 2 + shx, cw / 2), W - cw / 2); cy = min(max(H / 2 + shy, ch / 2), H - ch / 2)
        im = im.resize((W, H), Image.BILINEAR, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
    d = ImageDraw.Draw(im)   # barre de progression (rétention, D-012)
    d.rectangle([0, 0, W, 8], fill=(30, 30, 40)); d.rectangle([0, 0, int(W * tt / TOTAL), 8], fill=GOLD)
    return im

def main():
    out = sys.argv[1]; tmp = out + ".video.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-t", f"{TOTAL:.2f}", tmp], stdin=subprocess.PIPE)
    for f in range(int(TOTAL * FPS)): p.stdin.write(frame(f / FPS).tobytes())
    p.stdin.close(); p.wait()
    fx.AMB = 'rue'
    trk = fx.build_track(EV, TOTAL, music_gain=0.13, bpm=100, ambience_gain=0.08, melody_gain=0.6); sfxwav = out + ".sfx.wav"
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
