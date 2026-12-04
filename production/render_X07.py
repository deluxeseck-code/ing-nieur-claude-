"""EXPLIQUÉ PAR SAMI n° 5 — « Ton entourage règle ce qui te paraît possible » (04/12/2026).

Brief : episodes/EXPLIQUE05_entourage_BRIEF.md. Sujet repris d'une vidéo de référence ; texte, personnages,
visuels et sons originaux. Étude citée : Chetty et al., Nature 2022. Style « rue qui défile » animé (moteur de render_X06).
Tout est dessiné par code (aucune IA, D-001). Voix ElevenLabs Kev (D-002, D-011), dossier audio_X07.
Usage : python3 render_X07.py SORTIE.mp4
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
HERE = os.path.dirname(os.path.abspath(__file__)); ADIR = os.path.join(HERE, "audio_X07")

tighten.MAXP, tighten.TEMPO = 0.08, 1.09
CLIPS = tighten.tighten(json.load(open(os.path.join(ADIR, "clips.json"))), ADIR)
for _c in CLIPS: _c["words"] = [w for w in _c["words"] if w[0].strip(".,:;?!…«» ")]   # pas de « : » ni « ? » seuls
GAP, END = 0.12, 1.4   # pas de carte résumé à la fin (rétention, décision D-012)
HOLD = {0: 0.3, 1: 0.3, 2: 0.3, 4: 0.4, 5: 0.3, 6: 0.6, 7: 0.3, 9: 0.3, 10: 0.8}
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
    0: [("salaire", "joie", "€", "coin"), ("amis", "malice", "?", "boing")],
    1: [("pareil", "neutre", "=", "pop"), ("limite", "triste", "!", "hit"), ("imagines", "reflexion", "?", "pop")],
    2: [("boutique", "joie", "!", "pop"), ("marche", "rire", "✓", "ding")],
    3: [("bande", "choc", "!", "pop"), ("pourquoi", "malice", "?", "sparkle")],
    4: [("capacités", "reflexion", "=", "pop"), ("possible", "joie", "★", "sparkle")],
    5: [("impression", "malice", "!", "pop"), ("Nature", "reflexion", "✓", "stamp"), ("milliards", "choc", "!", "hit")],
    6: [("aisés", "reflexion", "?", "pop"), ("vingt", "choc", "%", "cash"), ("modestes", "joie", "✓", "pop")],
    7: [("Attention", "choc", "!", "hit"), ("recette", "malice", "✗", "pop"), ("dépenser", "peur", "€", "fall")],
    8: [("expliquent", "joie", "✓", "ding"), ("friment", "colere", "✗", "buzzer")],
    9: [("élargis", "joie", "!", "pop"), ("mentors", "joie", "★", "pop"), ("tabou", "malice", "€", "coin")],
    10: [("normal", "joie", "★", "sparkle"), ("abonne", "rire", "★", "sparkle")],
}
EXPR = {0: "joie", 1: "neutre", 2: "joie", 3: "choc", 4: "reflexion", 5: "reflexion", 6: "joie", 7: "reflexion", 8: "joie", 9: "joie", 10: "rire"}
POSE = {0: "explique", 1: "explique", 2: "explique", 3: "idee", 4: "explique", 5: "carnet", 6: "explique", 7: "explique", 8: "explique", 9: "hanches", 10: "salut"}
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
    if k == 1 and lt >= at(1, "limite"):   # plafond de verre au-dessus de SAMI
        q = min(1, (lt - at(1, "limite")) / 0.3); py = int(hy - 200 + 90 * q)
        d.rectangle([x - 110, py - 6, x + 110, py + 6], fill=(200, 230, 250), outline=(90, 140, 190), width=2)
        for j in range(4): d.line([(x - 90 + j * 55, py - 4), (x - 70 + j * 55, py + 4)], fill=WHITE, width=2)
    if k == 3 and lt >= at(3, "pourquoi"):   # ampoule au-dessus de SAMI
        d.ellipse([x - 22, hy - 150, x + 22, hy - 106], fill=(255, 236, 120), outline=INK, width=3)
        d.rectangle([x - 10, hy - 108, x + 10, hy - 94], fill=(160, 160, 170), outline=INK, width=2)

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

def flat_coin(d, x, y, r=20):
    d.ellipse([x - r, y - r * 0.4, x + r, y + r * 0.4], fill=(255, 200, 40), outline=INK, width=3)

SKIN = [(240, 200, 160), (200, 150, 110), (150, 100, 70)]
def kid(d, x, y, h, col, tt, j, skin=0, crown=False, mood="smile", bob=True, arm=None):
    """Mini-personnage de l'histoire (aîné, cadette, petit dernier, famille)."""
    b = int(3 * abs(math.sin(tt * 5 + j))) if bob else 0
    w = h * 0.2; r = h * 0.17; top = y - h - b
    d.line([(x - w * 0.45, y - h * 0.35 - b), (x - w * 0.45, y)], fill=INK, width=max(3, int(h / 28)))
    d.line([(x + w * 0.45, y - h * 0.35 - b), (x + w * 0.45, y)], fill=INK, width=max(3, int(h / 28)))
    d.rounded_rectangle([x - w, top + 2 * r, x + w, y - h * 0.33 - b], int(w * 0.5), fill=col, outline=INK, width=3)
    if arm == "up":
        d.line([(x + w, top + 2.4 * r), (x + w * 2.2, top + r * 0.6)], fill=INK, width=4)
    elif arm == "point":
        d.line([(x - w, top + 2.6 * r), (x - w * 2.6, top + 2.3 * r)], fill=INK, width=4)
    hx, hy = x, top + r
    d.ellipse([hx - r, hy - r, hx + r, hy + r], fill=SKIN[skin % 3], outline=INK, width=3)
    e = r * 0.35
    d.ellipse([hx - e - 3, hy - 4, hx - e + 3, hy + 2], fill=INK); d.ellipse([hx + e - 3, hy - 4, hx + e + 3, hy + 2], fill=INK)
    if mood == "laugh":
        o = r * (0.25 + 0.15 * abs(math.sin(tt * 14 + j)))
        d.chord([hx - r * 0.45, hy + 2, hx + r * 0.45, hy + 6 + o * 2], 0, 180, fill=(150, 40, 40), outline=INK)
    elif mood == "sad":
        d.arc([hx - r * 0.35, hy + r * 0.35, hx + r * 0.35, hy + r * 0.8], 200, 340, fill=INK, width=3)
    else:
        d.arc([hx - r * 0.4, hy, hx + r * 0.4, hy + r * 0.55], 20, 160, fill=INK, width=3)
    if crown:
        cy = hy - r - 4; pts = [(hx - r * 0.8, cy), (hx - r * 0.8, cy - r * 0.8), (hx - r * 0.4, cy - r * 0.35), (hx, cy - r),
                                (hx + r * 0.4, cy - r * 0.35), (hx + r * 0.8, cy - r * 0.8), (hx + r * 0.8, cy)]
        d.polygon(pts, fill=GOLD, outline=INK)
    return hx, hy, r

def label_tag(d, x, y, txt, size=18, fill=WHITE, col=INK):
    tw = d.textlength(txt, font=font(size))
    d.rounded_rectangle([x - tw / 2 - 8, y - size * 0.7, x + tw / 2 + 8, y + size * 0.7], 6, fill=fill, outline=INK, width=2)
    d.text((x, y), txt, font=font(size), fill=col, anchor="mm")

FRIENDS = [(60, 110, 210), (170, 90, 200), (90, 190, 110), (230, 70, 60)]

def sneaker(d, x, y, sc=1.0, col=WHITE):
    s = sc
    d.polygon([(x - 40 * s, y), (x - 40 * s, y - 22 * s), (x - 18 * s, y - 26 * s), (x + 4 * s, y - 14 * s), (x + 38 * s, y - 8 * s), (x + 42 * s, y)], fill=col, outline=INK)
    d.rectangle([x - 42 * s, y - 4 * s, x + 44 * s, y + 4 * s], fill=(230, 70, 60), outline=INK)
    for j in range(3): d.line([(x - 12 * s + j * 9 * s, y - 18 * s), (x - 6 * s + j * 9 * s, y - 10 * s)], fill=INK, width=2)

def loop_arrow(d, x, y, r, tt, col=(40, 150, 80)):
    a0 = (tt * 120) % 360
    d.arc([x - r, y - r, x + r, y + r], a0, a0 + 300, fill=col, width=10)
    ax = x + r * math.cos(math.radians(a0 + 300)); ay = y + r * math.sin(math.radians(a0 + 300))
    d.ellipse([ax - 11, ay - 11, ax + 11, ay + 11], fill=col)

def vgauge(d, x, y, hgt, val, label=None, col=(90, 190, 110)):
    """Jauge verticale (y = bas)."""
    d.rounded_rectangle([x - 12, y - hgt, x + 12, y], 8, fill=WHITE, outline=INK, width=3)
    v = max(0.0, min(1.0, val))
    if v > 0.02: d.rounded_rectangle([x - 8, y - 4 - (hgt - 8) * v, x + 8, y - 4], 6, fill=col)
    if label: d.text((x, y + 14), label, font=font(12), fill=INK, anchor="mm", stroke_width=2, stroke_fill=WHITE)

def friends_row(d, x, tt, lt, levels, bulbs=None, h=118):
    """La bande d'amis, chacun avec sa jauge POSSIBLE."""
    for j in range(4):
        px = x - 170 + j * 110
        kid(d, px, GROUND, h + (j % 2) * 12, FRIENDS[j], tt, j, j % 3)
        vgauge(d, px + 38, GROUND - 10, 110, levels[j], "POSSIBLE" if j == 0 else None)
        if bulbs is not None and bulbs[j]:
            by = GROUND - h - 70 - (j % 2) * 12
            d.ellipse([px - 16, by - 16, px + 16, by + 16], fill=(255, 236, 120), outline=INK, width=3)
            d.rectangle([px - 7, by + 14, px + 7, by + 24], fill=(160, 160, 170), outline=INK, width=2)
            for q in range(6):
                a_ = q * math.tau / 6 + tt; d.line([(px + 22 * math.cos(a_), by + 22 * math.sin(a_)), (px + 32 * math.cos(a_), by + 32 * math.sin(a_))], fill=GOLD, width=3)

def dream_friends(d, x, tt, lt):
    for j in range(4):
        px = x - 160 + j * 105; walk_in = max(0.0, 1 - ease(lt / 1.2))
        kid(d, px + int(300 * walk_in), GROUND, 118 + (j % 2) * 12, FRIENDS[j], tt * (2 if walk_in > 0 else 1), j, j % 3)
    if lt >= at(0, "amis"):
        sfx("plop", STARTS[0] + at(0, "amis"), key="amis0")
        for j in range(4):
            d.text((x - 160 + j * 105, GROUND - 170 - (j % 2) * 12), "♥", font=font(26), fill=RED, anchor="mm", stroke_width=2, stroke_fill=WHITE)

def gauges_scene(d, x, tt, lt):
    friends_row(d, x, tt, lt, [0.32 + 0.01 * math.sin(tt * 3 + j) for j in range(4)])
    t0 = at(1, "limite")
    if lt >= t0:
        q = min(1, (lt - t0) / 0.35); yy = int(GROUND - 160 + 70 * q)
        sfx("slide_down", STARTS[1] + t0, key="plafond")
        d.rectangle([x - 220, yy - 7, x + 230, yy + 7], fill=(200, 230, 250), outline=(90, 140, 190), width=2)
        for j in range(8): d.line([(x - 200 + j * 55, yy - 5), (x - 180 + j * 55, yy + 5)], fill=WHITE, width=2)
        label_tag(d, x + 180, yy - 22, "PLAFOND", 15, (220, 236, 250))

def shop(d, x, tt, lt):
    t0 = at(2, "boutique"); rise = ease((lt - t0 + 0.4) / 0.6)
    if rise > 0:
        oy = int(260 * (1 - rise)); sx_ = x + 40; Y = lambda v: min(GROUND, v + oy)
        d.rectangle([sx_ - 150, Y(GROUND - 230), sx_ + 150, GROUND], fill=(250, 236, 214), outline=INK, width=4)
        if Y(GROUND - 172) < GROUND:
            for q in range(6): d.rectangle([sx_ - 150 + q * 50, Y(GROUND - 200), sx_ - 100 + q * 50, Y(GROUND - 172)], fill=(40, 150, 80) if q % 2 == 0 else WHITE, outline=INK)
        if Y(GROUND - 200) < GROUND:
            d.rectangle([sx_ - 150, Y(GROUND - 240), sx_ + 150, Y(GROUND - 200)], fill=(40, 150, 80), outline=INK, width=3)
            d.text((sx_, Y(GROUND - 220)), "CHEZ MON POTE", font=font(22), fill=WHITE, anchor="mm")
        if oy < 40:
            d.rectangle([sx_ - 120, Y(GROUND - 160), sx_ + 20, Y(GROUND - 40)], fill=(190, 225, 245), outline=INK, width=3)
            kid(d, sx_ - 50, Y(GROUND - 40), 100, FRIENDS[2], tt, 2, 2, arm="up")
            d.rectangle([sx_ - 130, Y(GROUND - 60), sx_ + 30, Y(GROUND - 40)], fill=(150, 100, 60), outline=INK, width=2)
        if Y(GROUND - 150) < GROUND: d.rectangle([sx_ + 50, Y(GROUND - 150), sx_ + 120, GROUND], fill=(120, 74, 44), outline=INK, width=3)
        if lt >= at(2, "marche"):
            sfx("ding", STARTS[2] + at(2, "marche"), key="cloche")
            label_tag(d, sx_ + 85, GROUND - 175, "OUVERT ✓", 16, (220, 250, 220), (30, 120, 50))
            for j in range(2):   # clients
                q = min(1, (lt - at(2, "marche")) / 1.2); cx = x + 330 - int(110 * q) + j * 60
                kid(d, cx, GROUND, 105, [(240, 140, 60), (60, 140, 220)][j], tt * 2, j + 7, j)

def bulbs_scene(d, x, tt, lt):
    t0 = at(3, "bande"); on = [lt >= t0 + 0.35 * j for j in range(4)]
    for j in range(4):
        if on[j]: sfx("ding", STARTS[3] + t0 + 0.35 * j, key=("bulb", j))
    lv = [0.32 + 0.45 * ease((lt - t0 - 0.35 * j) / 0.6) for j in range(4)]
    friends_row(d, x, tt, lt, lv, on)

def before_after(d, x, tt, lt):
    p = ease((lt - at(4, "possible")) / 0.6)
    for side, lab in ((0, "AVANT"), (1, "APRÈS")):
        cx = x - 110 + side * 250
        label_tag(d, cx + 20, GROUND - 300, lab, 24, (230, 236, 250))
        kid(d, cx - 35, GROUND, 150, FRIENDS[0], tt, side, 0)
        vgauge(d, cx + 30, GROUND - 10, 220, 0.6, None, (60, 140, 220)); vgauge(d, cx + 72, GROUND - 10, 220, 0.3 + (0.5 * p if side else 0), None)
        d.text((cx + 30, GROUND + 14), "CAPACITÉS", font=font(14), fill=INK, anchor="mm", stroke_width=2, stroke_fill=WHITE)
        d.text((cx + 76, GROUND + 32), "POSSIBLE", font=font(14), fill=(30, 120, 50), anchor="mm", stroke_width=2, stroke_fill=WHITE)
    d.text((x, GROUND - 110), "=", font=font(60), fill=INK, anchor="mm", stroke_width=3, stroke_fill=WHITE)

NODES = [(random.Random(5 + i).uniform(-120, 150), random.Random(50 + i).uniform(-380, -60)) for i in range(26)]
def study(d, x, tt, lt):
    t_n = at(5, "Nature"); t_m = at(5, "milliards")
    shown = 0 if lt < t_n else min(len(NODES), 4 + int((lt - t_n) * 9))
    for i in range(shown):
        for j in range(i):
            if (i * 7 + j * 3) % 5 == 0:
                a_, b_ = NODES[i], NODES[j]
                d.line([(x + a_[0] + 60, GROUND + a_[1]), (x + b_[0] + 60, GROUND + b_[1])], fill=(150, 170, 200), width=2)
    for i in range(shown):
        nx, ny = NODES[i]; r = 9 + 2 * math.sin(tt * 4 + i)
        d.ellipse([x + nx + 60 - r, GROUND + ny - r, x + nx + 60 + r, GROUND + ny + r], fill=FRIENDS[i % 4], outline=INK, width=2)
    if lt >= at(5, "étude") - 0.1:   # couverture de revue (dessin générique)
        q = ease((lt - at(5, "étude") + 0.1) / 0.4); jx = x - 130; jy = GROUND - 20 - int(300 * q)
        d.rectangle([jx - 70, jy - 0, jx + 70, jy + 190], fill=WHITE, outline=INK, width=4)
        d.rectangle([jx - 70, jy, jx + 70, jy + 44], fill=(200, 40, 40), outline=INK, width=3)
        d.text((jx, jy + 22), "Nature", font=font(28), fill=WHITE, anchor="mm")
        d.text((jx, jy + 62), "2022", font=font(18), fill=INK, anchor="mm")
        for j in range(5): d.line([(jx - 52, jy + 90 + j * 18), (jx + 52 - (j % 2) * 30, jy + 90 + j * 18)], fill=(170, 170, 180), width=4)

def bars20(d, x, tt, lt):
    t0 = at(6, "vingt"); base = 210; p = ease((lt - t0) / 0.6)
    for j, (lab, h, col) in enumerate((("PEU D'AMIS\nAISÉS", base, (170, 175, 185)), ("PLUS D'AMIS\nAISÉS", base * (1 + 0.2 * p), (250, 200, 40)))):
        bx = x - 60 + j * 170
        d.rectangle([bx - 50, GROUND - 40 - h, bx + 50, GROUND - 40], fill=col, outline=INK, width=3)
        d.multiline_text((bx, GROUND - 20), lab, font=font(14), fill=INK, anchor="mm", align="center", stroke_width=2, stroke_fill=WHITE)
        if j and p > 0.05: d.text((bx, GROUND - 60 - h), "≈ +20 %", font=font(26), fill=(170, 110, 0), anchor="mm", stroke_width=3, stroke_fill=WHITE)
    d.text((x + 25, GROUND - 315), "revenu adulte (enfants modestes)", font=font(15), fill=INK, anchor="mm", stroke_width=3, stroke_fill=WHITE)

def bags(d, x, y):
    for j, c in enumerate(((230, 70, 60), (90, 110, 200), (250, 200, 40))):
        bx = x + j * 30; d.rectangle([bx - 14, y - 40, bx + 14, y], fill=c, outline=INK, width=2)
        d.arc([bx - 8, y - 52, bx + 8, y - 32], 180, 360, fill=INK, width=2)

def spending(d, x, tt, lt):
    fx0 = x + 60
    kid(d, fx0, GROUND, 130, FRIENDS[3], tt, 3, 0, crown=False, arm="up")
    bags(d, fx0 + 26, GROUND - 20)
    for j, txt in enumerate(("RESTO CHIC", "NOUVEAU TÉL", "VACANCES")):
        if lt >= at(7, "riche") + 0.3 * j:
            sfx("cash", STARTS[7] + at(7, "riche") + 0.3 * j, key=("dep", j))
            label_tag(d, fx0 - 10, GROUND - 300 + j * 44, txt + " −€", 18, (255, 230, 230), RED)
    wx = x - 120; t_d = at(7, "dépenser")   # portefeuille de SAMI
    d.rounded_rectangle([wx - 50, GROUND - 90, wx + 50, GROUND - 30], 10, fill=(120, 74, 44), outline=INK, width=3)
    d.line([(wx - 50, GROUND - 70), (wx + 50, GROUND - 70)], fill=INK, width=2)
    label_tag(d, wx, GROUND - 112, "MON PORTEFEUILLE", 15)
    if lt >= t_d:
        for j in range(4):
            q = ((lt - t_d) * 1.4 + j * 0.25) % 1
            coin(d, wx + 20 + 160 * q, GROUND - 90 - 140 * math.sin(math.pi * q), 13, tt + j)
        d.text((wx, GROUND - 60), "0 €", font=font(20), fill=WHITE, anchor="mm")

def lux_car(d, x, y):
    d.polygon([(x - 60, y), (x - 60, y - 18), (x - 30, y - 36), (x + 24, y - 36), (x + 60, y - 16), (x + 64, y)], fill=(230, 60, 60), outline=INK)
    for wx in (x - 36, x + 36): d.ellipse([wx - 12, y - 12, wx + 12, y + 12], fill=INK)

def phone_cards(d, x, tt, lt):
    px = x + 40
    d.rounded_rectangle([px - 130, GROUND - 440, px + 130, GROUND - 10], 30, fill=(40, 44, 56), outline=INK, width=4)
    d.rounded_rectangle([px - 112, GROUND - 410, px + 112, GROUND - 40], 16, fill=(245, 246, 250))
    d.rounded_rectangle([px - 30, GROUND - 430, px + 30, GROUND - 420], 4, fill=(90, 94, 106))
    # carte 1 : explique
    y1 = GROUND - 390
    d.rounded_rectangle([px - 100, y1, px + 100, y1 + 150], 12, fill=WHITE, outline=INK, width=3)
    d.ellipse([px - 90, y1 + 10, px - 60, y1 + 40], fill=FRIENDS[0], outline=INK, width=2)
    d.text((px - 50, y1 + 25), "explique", font=font(16), fill=INK, anchor="lm")
    d.line([(px - 80, y1 + 130), (px - 40, y1 + 110), (px, y1 + 118), (px + 40, y1 + 80), (px + 80, y1 + 60)], fill=(40, 150, 80), width=5)
    if lt >= at(8, "expliquent"):
        d.ellipse([px + 60, y1 - 14, px + 108, y1 + 34], fill=(40, 150, 80), outline=INK, width=3)
        d.text((px + 84, y1 + 10), "✓", font=font(28), fill=WHITE, anchor="mm")
    # carte 2 : frime
    y2 = GROUND - 220
    d.rounded_rectangle([px - 100, y2, px + 100, y2 + 150], 12, fill=WHITE, outline=INK, width=3)
    d.ellipse([px - 90, y2 + 10, px - 60, y2 + 40], fill=FRIENDS[3], outline=INK, width=2)
    d.text((px - 50, y2 + 25), "frime", font=font(16), fill=INK, anchor="lm")
    lux_car(d, px, y2 + 120)
    if lt >= at(8, "friment") + 0.3:
        label_tag(d, px + 40, y2 + 64, "LOUÉE 1 H", 13, (255, 236, 150))
    if lt >= at(8, "friment"):
        d.ellipse([px + 60, y2 - 14, px + 108, y2 + 34], fill=RED, outline=INK, width=3)
        d.text((px + 84, y2 + 10), "✗", font=font(28), fill=WHITE, anchor="mm")

def circle_scene(d, x, tt, lt):
    cx = x - 300; p = ease((lt - at(9, "élargis")) / 1.0)
    rx, ry = 120 + 210 * p, 28 + 30 * p
    d.ellipse([cx - rx, GROUND - ry, cx + rx, GROUND + ry], outline=(40, 150, 80), width=5)
    names = [("Associations", (240, 140, 60)), ("clubs", (60, 140, 220)), ("mentors", (170, 90, 200)), ("métiers", (90, 190, 110))]
    for j, (f, c) in enumerate(names):
        if lt >= at(9, f):
            sfx("plop", STARTS[9] + at(9, f), key=("cer", j))
            px = cx + rx * [0.45, 0.7, 0.95, -0.55][j]
            if 0 < px < W: kid(d, px, GROUND + int(ry * 0.4), 105, c, tt, j + 10, j % 3, arm="up")

def billboard(d, x, tt, lt):
    bx = x + 40
    d.rectangle([bx - 10, GROUND - 160, bx + 10, GROUND], fill=(80, 84, 94))
    d.rounded_rectangle([bx - 160, GROUND - 330, bx + 160, GROUND - 150], 16, fill=WHITE, outline=INK, width=5)
    for j in range(10):
        a_ = j * math.tau / 10; on = (j + int(tt * 6)) % 2
        d.ellipse([bx + 150 * math.cos(a_) - 6, GROUND - 240 + 80 * math.sin(a_) - 6, bx + 150 * math.cos(a_) + 6, GROUND - 240 + 80 * math.sin(a_) + 6], fill=GOLD if on else (255, 250, 220), outline=INK)
    d.multiline_text((bx, GROUND - 240), "MON\nNORMAL", font=font(40), fill=NAVY, anchor="mm", align="center")

def prop(k, d, x, lt, tt):
    if x < -500 or x > W + 500: return
    x = int(x)
    [dream_friends, gauges_scene, shop, bulbs_scene, before_after, study, bars20, spending, phone_cards, circle_scene, billboard][k](d, x, tt, lt)

def sky_items(k, im, d, dx, lt, tt):
    c = lambda x: x + dx
    if k == 0:
        if lt >= at(0, "salaire") - 0.2:   # bulle de rêve
            bx, by = c(330), 250
            for ox, oy, r in ((-90, 10, 60), (-20, -20, 76), (70, 0, 64), (10, 40, 60)):
                d.ellipse([bx + ox - r, by + oy - r, bx + ox + r, by + oy + r], fill=WHITE, outline=INK, width=3)
            for ox, oy, r in ((-60, 30, 60), (0, -10, 70), (60, 30, 56)): d.ellipse([bx + ox - r + 3, by + oy - r + 3, bx + ox + r - 3, by + oy + r - 3], fill=WHITE)
            d.text((bx, by + 6), "SALAIRE\nDE RÊVE ?", font=font(30), fill=NAVY, anchor="mm", align="center")
            for j, (ox, oy) in enumerate(((-150, 120), (-175, 165), (-190, 200))): d.ellipse([bx + ox - 12 + j * 4, by + oy - 12 + j * 4, bx + ox + 12 - j * 4, by + oy + 12 - j * 4], fill=WHITE, outline=INK, width=2)
        sticker(im, "TES AMIS = TON SALAIRE ?", c(370), 405, lt + 0.35, "red", 40, -3)   # accroche visible dès la 1re image
    elif k == 1:
        stk(im, 1, lt, "pareil", "TOUT LE MONDE GAGNE PAREIL", c(360), 170, "white", 28, -3)
        stk(im, 1, lt, "limite", "= MA LIMITE ?", c(300), 270, "red", 40, 3, "hit")
        stk(im, 1, lt, "imagines", "JE N'IMAGINE PAS PLUS", c(420), 370, "ink", 30, -2)
    elif k == 2:
        stk(im, 2, lt, "ami", "UN AMI OUVRE\nSA BOUTIQUE", c(300), 190, "white", 30, -3)
        stk(im, 2, lt, "marche", "ET ÇA MARCHE ✓", c(440), 300, "green", 36, 4, "ding")
    elif k == 3:
        stk(im, 3, lt, "fait", "S'IL L'A FAIT…", c(280), 180, "white", 34, -4)
        stk(im, 3, lt, "pourquoi", "POURQUOI PAS MOI ?", c(420), 280, "gold", 40, 3, "sparkle")
    elif k == 4:
        stk(im, 4, lt, "capacités", "MÊMES CAPACITÉS", c(330), 170, "white", 32, -3)
        stk(im, 4, lt, "possible", "LE POSSIBLE A CHANGÉ", c(380), 270, "gold", 36, 3, "sparkle")
    elif k == 5:
        stk(im, 5, lt, "impression", "PAS QU'UNE IMPRESSION", c(360), 160, "ink", 30, -3)
        stk(im, 5, lt, "milliards", "21 MILLIARDS D'AMITIÉS", c(420), 250, "red", 32, 3, "hit")
        stk(im, 5, lt, "États", "FACEBOOK · ÉTATS-UNIS", c(330), 330, "white", 26, -2)
    elif k == 6:
        stk(im, 6, lt, "chercheurs", "D'APRÈS LES CHERCHEURS", c(340), 160, "navy", 30, -3)
        stk(im, 6, lt, "vingt", "≈ +20 % DE REVENU", c(400), 250, "gold", 38, 3, "cash")
        stk(im, 6, lt, "modestes", "Chetty et al., Nature 2022", c(330), 330, "white", 22, -2)
    elif k == 7:
        stk(im, 7, lt, "Attention", "ATTENTION", c(240), 150, "red", 36, -4, "hit")
        stk(im, 7, lt, "lien", "UN LIEN ≠ UNE RECETTE", c(420), 230, "ink", 30, 3)
        stk(im, 7, lt, "dépenser", "PIÈGE : TROP DÉPENSER", c(330), 310, "red", 28, -2, "fall")
    elif k == 8:
        stk(im, 8, lt, "réseaux", "SUR LES RÉSEAUX", c(240), 150, "navy", 30, -4)
        stk(im, 8, lt, "expliquent", "SUIS CEUX QUI\nEXPLIQUENT ✓", c(220), 260, "green", 26, -3, "ding")
    elif k == 9:
        stk(im, 9, lt, "conseil", "MON CONSEIL", c(240), 140, "navy", 32, -4)
        stk(im, 9, lt, "élargis", "ÉLARGIS TON CERCLE", c(420), 220, "gold", 36, 3, "sparkle")
        stk(im, 9, lt, "Associations", "ASSOCIATIONS · CLUBS", c(300), 310, "white", 26, -3)
        stk(im, 9, lt, "mentors", "MENTORS · AUTRES MÉTIERS", c(420), 380, "white", 26, 3)
        stk(im, 9, lt, "parle", "ARGENT : SANS TABOU", c(320), 460, "green", 30, -2, "coin")
    elif k == 10:
        stk(im, 10, lt, "Choisis", "CHOISIS TON NORMAL", c(380), 170, "red", 42, -3, "sparkle")
        a = lt - at(10, "abonne")
        if a >= 0:
            sfx("click", STARTS[10] + at(10, "abonne") + 0.4, key="sub")
            sticker(im, "ABONNE-TOI", c(400), 320, a, "gold", int(46 * (1 + 0.07 * math.sin(tt * 6))), 2)

# ---------------- sous-titres sur la route ----------------
KEYW = {"salaire", "rêve", "amis", "pareil", "chiffre", "limite", "peux", "n'imagines", "ami", "boutique", "marche", "bande", "pourquoi",
        "moi", "capacités", "possible", "changé", "impression", "étude", "nature", "vingt", "milliards", "d'amitiés", "facebook", "états-unis",
        "chercheurs", "aisés", "d'amis", "cent", "revenu", "modestes", "attention", "lien", "recette", "magique", "riche", "dépenser",
        "réseaux", "expliquent", "friment", "conseil", "élargis", "cercle", "associations", "clubs", "mentors", "métiers", "d'argent", "tabou",
        "choisis", "normal", "abonne-toi"}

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

GAGS = {7: ("Suivre le train de vie des autres coûte cher.", 0.82), 8: ("La voiture est louée. La frime aussi.", 0.8)}
CONFETTI = {3: "pourquoi", 10: "abonne"}

def end_card(im, d, tt):
    k = tt - (TOTAL - END); dx = 720 * (1 - ease(k / SCROLL))
    sticker(im, "CE QU'IL FAUT RETENIR", 360 + dx, 170, k - 0.6, "navy", 34, -2)
    items = (("Ton entourage influence ce\nqui te paraît possible.", "white"),
             ("Élargis ton cercle, suis ceux\nqui expliquent, pas ceux qui friment.", "gold"),
             ("Un lien statistique, pas une recette :\nattention au piège des dépenses.", "green"))
    for j, (txt, st) in enumerate(items):
        if k > 0.9 + j * 0.4: sfx("pop", TOTAL - END + 0.9 + j * 0.4, key=("end", j))
        sticker(im, txt, 360 + dx, 300 + j * 125, k - 0.9 - j * 0.4, st, 26, (-1) ** j * 2)
    sfx("jingle", TOTAL - END + 0.1, key="jingle_end")
    sticker(im, "SAMI · MR SECK", 470, 690, k - 2.2, "red", 40, -3)
    d.text((360, 1190), "Étude : Chetty et al., Nature 2022 (États-Unis).", font=font(21), fill=(230, 230, 236), anchor="mm")
    d.text((360, 1224), "Contenu éducatif, pas un conseil en investissement.", font=font(21), fill=(230, 230, 236), anchor="mm")

def spotlight(im, k, lt):
    if k != 7: return im
    a = min(1, lt / 0.3) * 0.55 * (1 - ease((lt - at(7, "recette") - 0.5) / 0.4))
    mask = Image.new("L", (W, H), int(255 * a)); md = ImageDraw.Draw(mask)
    md.ellipse([SAMI_X - 150, GROUND - 330, SAMI_X + 150, GROUND + 30], fill=0)
    dark = Image.new("RGB", (W, H), (10, 10, 20))
    return Image.composite(dark, im, mask)

def frame(tt):
    global NOW
    NOW = tt; wo = woff(tt)
    im = B.street(tt, wo); d = ImageDraw.Draw(im)
    endc = False   # plus de carte de fin : la vidéo se termine sur « abonne-toi »
    k = NS - 1 if endc else pos(tt); lt = tt - STARTS[k]
    if endc: sfx("sting", TOTAL - END, key="sting")
    elif k == 0:   # HOOK SONORE : impact + caisse + sifflet qui monte
        sfx("boom", 0.0, key="hook"); sfx("hit", 0.0, key="hook2"); sfx("cash", 0.08, key="hook3"); sfx("slide_up", 0.18, key="hook4")
    else: sfx("swoosh", STARTS[k], key=("wh", k))
    if walking(tt):
        step = int(tt * 3.2); sfx("step", step / 3.2, key=("pas", step))
    garland(d, tt); speed_lines(d, tt)
    for j in (k - 1, k):
        if 0 <= j < NS: prop(j, d, PX + WEND[j] - wo, tt - STARTS[j], tt)
    if k == 5 and not endc: sfx("riser", STARTS[5] + 0.05, key="riser5")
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
    if k == NS - 1 and lt >= at(k, "abonne"):   # mentions + signature sur le dernier plan
        sfx("sting", TOTAL - END, key="sting")
        sticker(im, "SAMI · MR SECK", 500, 715, tt - (TOTAL - END) + 0.2, "red", 34, -3)
        d.text((360, 1190), "Étude : Chetty et al., Nature 2022 (États-Unis).", font=font(21), fill=(230, 230, 236), anchor="mm")
        d.text((360, 1224), "Contenu éducatif, pas un conseil en investissement.", font=font(21), fill=(230, 230, 236), anchor="mm")
    # HOOK VISUEL : zoom choc + secousse dès la 1re image, pluie de pièces
    if tt < 0.5:
        kz = max(kz, 0.2 * (1 - ease(tt / 0.5)))
        r_ = random.Random(int(tt * 100)); shx, shy = r_.randint(-10, 10), r_.randint(-10, 10)
    if tt < 1.6:
        for j in range(9):
            q = tt / 1.6; cx_ = 60 + j * 78 + 20 * math.sin(j * 3); cy_ = 40 + 50 * (j % 4) + (700 + 90 * (j % 3)) * q
            coin(d, cx_, cy_, 16, tt * 3 + j)
    if k > 0 and lt < 0.25: kz = max(kz, 0.03 * (1 - lt / 0.25))   # petit « punch » à chaque nouveau plan
    z = 1.0 + kz + 0.006 * max(0.0, 1 - ((tt * 100 / 60) % 1) * 4)
    if z > 1.001 or shx or shy:
        cw, ch = W / z, H / z
        cx = min(max(W / 2 + shx, cw / 2), W - cw / 2); cy = min(max(H / 2 + shy, ch / 2), H - ch / 2)
        im = im.resize((W, H), Image.BILINEAR, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
    d = ImageDraw.Draw(im)   # barre de progression (rétention), au-dessus du zoom
    d.rectangle([0, 0, W, 8], fill=(30, 30, 40)); d.rectangle([0, 0, int(W * tt / TOTAL), 8], fill=GOLD)
    return im

def main():
    out = sys.argv[1]; tmp = out + ".video.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-t", f"{TOTAL:.2f}", tmp], stdin=subprocess.PIPE)
    for f in range(int(TOTAL * FPS)): p.stdin.write(frame(f / FPS).tobytes())
    p.stdin.close(); p.wait()
    fx.AMB = 'rue'
    trk = fx.build_track(EV, TOTAL, music_gain=0.13, bpm=96, ambience_gain=0.08, melody_gain=0.6); sfxwav = out + ".sfx.wav"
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
