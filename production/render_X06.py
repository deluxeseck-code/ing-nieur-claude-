"""EXPLIQUÉ PAR SAMI n° 4 — « Pourquoi le petit dernier est devenu le plus riche » (04/12/2026).

Brief : episodes/EXPLIQUE04_petit_dernier_BRIEF.md. Sujet repris d'une vidéo de référence ; histoire, personnages,
visuels et sons originaux. Histoire inventée (affichée comme telle). Style « rue qui défile » animé (moteur de render_X05).
Tout est dessiné par code (aucune IA, D-001). Voix ElevenLabs Kev (D-002, D-011), dossier audio_X06.
Usage : python3 render_X06.py SORTIE.mp4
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
HERE = os.path.dirname(os.path.abspath(__file__)); ADIR = os.path.join(HERE, "audio_X06")

tighten.MAXP, tighten.TEMPO = 0.08, 1.09
CLIPS = tighten.tighten(json.load(open(os.path.join(ADIR, "clips.json"))), ADIR)
for _c in CLIPS: _c["words"] = [w for w in _c["words"] if w[0].strip(".,:;?!…«» ")]   # pas de « : » ni « ? » seuls
GAP, END = 0.12, 1.4   # pas de carte résumé (D-012)
HOLD = {0: 0.4, 1: 0.2, 3: 0.2, 4: 0.5, 6: 0.4, 7: 0.5, 8: 0.6, 9: 0.3, 10: 0.6}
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
    0: [("frères", "joie", "★", "pop"), ("Vingt", "reflexion", "?", "tick"), ("d'argent", "choc", "€", "cash"), ("Pourquoi", "malice", "?", "boing")],
    1: [("pariait", "joie", "★", "pop"), ("Premier", "joie", "★", "sparkle"), ("mission", "reflexion", "!", "pop"), ("décevoir", "peur", "!", "hit")],
    2: [("voie", "reflexion", "→", "pop"), ("diplôme", "joie", "✓", "pop"), ("salaire", "joie", "€", "coin"), ("zéro", "malice", "0", "tick")],
    3: [("Personne", "triste", "…", "pop"), ("liberté", "rire", "★", "sparkle")],
    4: [("baskets", "joie", "!", "pop"), ("rigole", "malice", "?", "boing")],
    5: [("s'endette", "malice", "✓", "pop"), ("commence", "joie", "✓", "pop"), ("teste", "reflexion", "?", "pop"), ("trompe", "peur", "!", "boing"), ("réinvestit", "joie", "€", "cash")],
    6: [("ridicule", "triste", "…", "boing"), ("croit", "reflexion", "!", "pop")],
    7: [("secret", "malice", "?", "pop"), ("talent", "reflexion", "✗", "pop"), ("temps", "choc", "!", "hit")],
    8: [("cent", "joie", "€", "coin"), ("cinq", "reflexion", "%", "tick"), ("trente", "reflexion", "?", "tick"), ("quatre", "choc", "€", "cash"), ("versés", "malice", "✓", "pop")],
    9: [("Attention", "choc", "!", "hit"), ("inventée", "malice", "!", "pop"), ("échouent", "triste", "…", "fall"), ("garanti", "reflexion", "!", "stamp")],
    10: [("commence", "joie", "✓", "pop"), ("dette", "joie", "✓", "pop"), ("travailler", "joie", "✓", "pop"), ("Abonne", "rire", "★", "sparkle")],
}
EXPR = {0: "joie", 1: "joie", 2: "neutre", 3: "malice", 4: "joie", 5: "joie", 6: "triste", 7: "malice", 8: "joie", 9: "reflexion", 10: "rire"}
POSE = {0: "explique", 1: "explique", 2: "explique", 3: "explique", 4: "explique", 5: "explique", 6: "explique", 7: "idee", 8: "explique", 9: "explique", 10: "salut"}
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
    if k == 6 and lt > 0.3:   # petit nuage de pluie au-dessus de SAMI (la phase ridicule)
        cx = x + 6 * math.sin(tt * 2); cy = hy - 120
        for ox, r in ((-30, 26), (0, 34), (32, 24)): d.ellipse([cx + ox - r, cy - r, cx + ox + r, cy + r], fill=(150, 156, 170), outline=INK, width=2)
        for j in range(5):
            q = (tt * 2.2 + j * 0.21) % 1; px = cx - 40 + j * 20
            d.line([(px, cy + 24 + 60 * q), (px - 3, cy + 36 + 60 * q)], fill=(90, 150, 230), width=3)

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

AINE, CADETTE, PETIT = (60, 110, 210), (170, 90, 200), (250, 150, 40)

def family_house(d, x, tt, lt):
    d.rectangle([x - 160, GROUND - 230, x + 160, GROUND], fill=(250, 226, 190), outline=INK, width=4)
    d.polygon([(x - 185, GROUND - 228), (x, GROUND - 340), (x + 185, GROUND - 228)], fill=(214, 90, 70), outline=INK)
    d.rectangle([x + 90, GROUND - 330, x + 120, GROUND - 270], fill=(170, 80, 60), outline=INK, width=3)
    for j in range(3):   # fumée de cheminée
        q = (tt * 0.6 + j * 0.33) % 1; r = 10 + 16 * q
        d.ellipse([x + 105 - r + 20 * q, GROUND - 345 - 70 * q - r, x + 105 + r + 20 * q, GROUND - 345 - 70 * q + r], outline=(200, 200, 210), width=3)
    for wx in (x - 110, x + 70):
        d.rectangle([wx, GROUND - 200, wx + 50, GROUND - 150], fill=(190, 225, 245), outline=INK, width=3)
        d.line([(wx + 25, GROUND - 200), (wx + 25, GROUND - 150)], fill=INK, width=2)
    d.rectangle([x - 22, GROUND - 120, x + 30, GROUND], fill=(120, 74, 44), outline=INK, width=3)
    t_arg = at(0, "d'argent")
    n = 0 if lt < t_arg else min(6, 1 + int((lt - t_arg) * 10))
    for j in range(n): flat_coin(d, x + 120, GROUND - 6 - j * 9)
    if lt >= t_arg: sfx("coin", STARTS[0] + t_arg + 0.15, key="pile0")
    kid(d, x - 100, GROUND, 150, AINE, tt, 0, 0)
    kid(d, x + 15, GROUND, 120, CADETTE, tt, 1, 1)
    kid(d, x + 120, GROUND - n * 9, 88, PETIT, tt, 2, 2, arm="up" if n else None)
    if lt > 0.3:
        label_tag(d, x - 100, GROUND + 20, "L'AÎNÉ", 15); label_tag(d, x + 15, GROUND + 46, "LA CADETTE", 15); label_tag(d, x + 125, GROUND + 20, "LE PETIT DERNIER", 14)

def podium(d, x, tt, lt):
    d.polygon([(x - 40, 140), (x + 40, 140), (x + 130, GROUND - 160), (x - 130, GROUND - 160)], fill=(255, 246, 200))
    d.rectangle([x - 90, GROUND - 160, x + 90, GROUND], fill=(250, 200, 40), outline=INK, width=4)
    d.text((x, GROUND - 90), "1", font=font(90), fill=INK, anchor="mm")
    kid(d, x, GROUND - 160, 170, AINE, tt, 0, 0, crown=lt >= at(1, "Premier") - 0.1, arm="up")
    for j, sx_ in enumerate((x - 170, x + 170)):
        b = int(10 * abs(math.sin(tt * 6 + j)))
        kid(d, sx_, GROUND, 110, [(90, 190, 110), (230, 70, 60)][j], tt, j + 3, j, mood="laugh", arm="up")
        d.rectangle([sx_ + 6, GROUND - 190 - b, sx_ + 70, GROUND - 160 - b], fill=WHITE, outline=INK, width=2)
        d.text((sx_ + 38, GROUND - 175 - b), "BRAVO", font=font(14), fill=RED, anchor="mm")
    if lt >= at(1, "pariait"):
        for j in range(3):
            q = ((lt - at(1, "pariait")) * 0.8 + j * 0.33) % 1
            d.text((x - 60 + j * 60, GROUND - 380 - 80 * q), "★", font=font(30), fill=GOLD, anchor="mm", stroke_width=2, stroke_fill=INK)

def safe_road(d, x, tt, lt):
    ox = x + 60
    d.rectangle([ox - 110, GROUND - 400, ox + 110, GROUND], fill=(176, 186, 200), outline=INK, width=4)
    for r in range(7):
        for c in range(4):
            on = (r * 4 + c) % 5 == 2
            d.rectangle([ox - 92 + c * 48, GROUND - 380 + r * 50, ox - 62 + c * 48, GROUND - 346 + r * 50], fill=(255, 236, 150) if on else (200, 225, 240), outline=INK, width=2)
    d.rectangle([ox - 110, GROUND - 430, ox + 110, GROUND - 400], fill=(90, 100, 120), outline=INK, width=3)
    d.text((ox, GROUND - 415), "BUREAU", font=font(20), fill=WHITE, anchor="mm")
    px = x - 150
    d.rectangle([px - 6, GROUND - 220, px + 6, GROUND], fill=(80, 84, 94))
    d.polygon([(px - 70, GROUND - 230), (px + 60, GROUND - 230), (px + 90, GROUND - 205), (px + 60, GROUND - 180), (px - 70, GROUND - 180)], fill=(40, 150, 80), outline=INK)
    d.text((px - 2, GROUND - 205), "VOIE SÛRE", font=font(18), fill=WHITE, anchor="mm")
    kid(d, ox, GROUND, 140, AINE, tt, 0, 0, bob=False)
    d.rectangle([ox + 22, GROUND - 70, ox + 52, GROUND - 46], fill=(120, 80, 50), outline=INK, width=2)   # mallette

def gauge(d, x, y, val, label):
    d.chord([x - 80, y - 80, x + 80, y + 80], 180, 360, fill=WHITE, outline=INK, width=4)
    for j in range(5):
        ang = math.pi + j * math.pi / 4
        d.line([(x + 62 * math.cos(ang), y + 62 * math.sin(ang)), (x + 76 * math.cos(ang), y + 76 * math.sin(ang))], fill=INK, width=3)
    ang = math.pi + val * math.pi
    d.line([(x, y), (x + 60 * math.cos(ang), y + 60 * math.sin(ang))], fill=RED, width=6)
    d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=INK)
    d.text((x, y + 26), label, font=font(20), fill=INK, anchor="mm", stroke_width=3, stroke_fill=WHITE)

def freedom(d, x, tt, lt):
    gauge(d, x + 130, GROUND - 120, 0.02 + 0.02 * math.sin(tt * 9), "ATTENTES : 0")
    kx = x - 40
    hx, hy, r = kid(d, kx, GROUND, 95, PETIT, tt, 2, 2, arm="up")
    t0 = at(3, "liberté")
    hand = (kx + 95 * 0.44, GROUND - 95 + 95 * 0.17 * 0.6)
    if lt < t0: by = GROUND - 210; bx = kx + 30
    else:
        q = lt - t0; by = GROUND - 210 - 260 * q; bx = kx + 30 + 40 * math.sin(q * 3)
        sfx("slide_up", STARTS[3] + t0, key="ballon")
    if by > -80:
        pts = [(bx + 6 * math.sin(by / 20 + v), by + 50 + v * 12) for v in range(8)]
        if lt < t0: pts.append(hand)
        d.line(pts, fill=INK, width=2)
        d.ellipse([bx - 42, by - 50, bx + 42, by + 50], fill=(230, 70, 60), outline=INK, width=3)
        d.ellipse([bx - 24, by - 34, bx - 10, by - 14], fill=(255, 170, 160))
        d.text((bx, by), "LIBERTÉ", font=font(15), fill=WHITE, anchor="mm")

def sneaker(d, x, y, sc=1.0, col=WHITE):
    s = sc
    d.polygon([(x - 40 * s, y), (x - 40 * s, y - 22 * s), (x - 18 * s, y - 26 * s), (x + 4 * s, y - 14 * s), (x + 38 * s, y - 8 * s), (x + 42 * s, y)], fill=col, outline=INK)
    d.rectangle([x - 42 * s, y - 4 * s, x + 44 * s, y + 4 * s], fill=(230, 70, 60), outline=INK)
    for j in range(3): d.line([(x - 12 * s + j * 9 * s, y - 18 * s), (x - 6 * s + j * 9 * s, y - 10 * s)], fill=INK, width=2)

def dinner(d, x, tt, lt):
    t_r = at(4, "rigole"); t_b = at(4, "baskets")
    laugh = lt >= t_r
    fam = [(x - 150, 140, AINE, 0), (x - 60, 120, CADETTE, 1), (x + 30, 150, (90, 190, 110), 2), (x + 110, 140, (230, 70, 60), 0)]
    for j, (fx_, h, c, sk) in enumerate(fam):
        kid(d, fx_, GROUND - 40, h, c, tt * (3 if laugh else 1), j, sk, mood="laugh" if laugh else "smile")
    d.rectangle([x - 210, GROUND - 100, x + 190, GROUND - 80], fill=(240, 240, 236), outline=INK, width=3)
    for q in range(10): d.rectangle([x - 210 + q * 40, GROUND - 80, x - 190 + q * 40, GROUND - 60], fill=(230, 70, 60) if q % 2 else WHITE, outline=INK)
    d.line([(x - 180, GROUND - 60), (x - 180, GROUND)], fill=(120, 74, 44), width=8); d.line([(x + 160, GROUND - 60), (x + 160, GROUND)], fill=(120, 74, 44), width=8)
    for j in range(3): d.ellipse([x - 150 + j * 110, GROUND - 112, x - 100 + j * 110, GROUND - 98], fill=WHITE, outline=INK, width=2)
    kid(d, x + 200, GROUND, 95, PETIT, tt, 5, 2, mood="smile")
    if lt >= t_b:   # ordinateur + basket
        d.rectangle([x + 150, GROUND - 160, x + 250, GROUND - 100], fill=(60, 64, 74), outline=INK, width=3)
        d.rectangle([x + 158, GROUND - 152, x + 242, GROUND - 108], fill=(190, 225, 245))
        sneaker(d, x + 200, GROUND - 118, 0.8)
        d.text((x + 200, GROUND - 145), "À VENDRE", font=font(12), fill=RED, anchor="mm")
    if laugh:
        sfx("laugh", STARTS[4] + t_r + 0.05, key="rire4a"); sfx("laugh", STARTS[4] + t_r + 0.75, key="rire4b")
        for j, (fx_, h, c, sk) in enumerate(fam):
            q = ((lt - t_r) * 0.9 + j * 0.25) % 1
            d.text((fx_ + 10, GROUND - 40 - h - 30 - 50 * q), ["HAHA", "MDR", "HAHA", "LOL"][j], font=font(22), fill=RED, anchor="mm", stroke_width=3, stroke_fill=WHITE)

def loop_arrow(d, x, y, r, tt, col=(40, 150, 80)):
    a0 = (tt * 120) % 360
    d.arc([x - r, y - r, x + r, y + r], a0, a0 + 300, fill=col, width=10)
    ax = x + r * math.cos(math.radians(a0 + 300)); ay = y + r * math.sin(math.radians(a0 + 300))
    d.ellipse([ax - 11, ay - 11, ax + 11, ay + 11], fill=col)

def workshop(d, x, tt, lt):
    d.rectangle([x - 150, GROUND - 120, x + 150, GROUND], fill=(200, 150, 100), outline=INK, width=4)
    d.rectangle([x - 160, GROUND - 260, x + 160, GROUND - 230], fill=(90, 110, 200), outline=INK, width=3)
    d.text((x, GROUND - 245), "MON PETIT STAND", font=font(20), fill=WHITE, anchor="mm")
    d.line([(x - 150, GROUND - 230), (x - 150, GROUND - 120)], fill=INK, width=5); d.line([(x + 150, GROUND - 230), (x + 150, GROUND - 120)], fill=INK, width=5)
    steps = [at(5, f, 99) for f in ("commence", "teste", "réinvestit")]
    n = 1 + sum(1 for s in steps if lt >= s) + (2 if lt >= steps[2] + 0.6 else 0)
    for j in range(n):   # cartons de baskets qui s'empilent
        bx = x - 110 + (j % 3) * 80; by = GROUND - 120 - (j // 3) * 40
        d.rectangle([bx - 34, by - 36, bx + 34, by], fill=(230, 140, 60), outline=INK, width=3)
        d.line([(bx - 34, by - 26), (bx + 34, by - 26)], fill=INK, width=2)
    if lt >= at(5, "trompe"):
        q = lt - at(5, "trompe")
        if q < 1.2:   # un carton tombe (il se trompe)
            d.rectangle([x + 170, GROUND - 40 + min(0, -120 + 300 * q), x + 230, GROUND + min(0, -120 + 300 * q) - 4], fill=(180, 100, 50), outline=INK, width=3)
            sfx("slide_down", STARTS[5] + at(5, "trompe"), key="tombe")
    if lt >= steps[2]: loop_arrow(d, x + 140, GROUND - 320, 40, tt)

def ridicule(d, x, tt, lt):
    kx = x + 170
    kid(d, kx, GROUND, 100, PETIT, tt, 2, 2, mood="smile")
    d.rectangle([kx - 40, GROUND - 60, kx - 4, GROUND - 32], fill=(230, 140, 60), outline=INK, width=2)
    for j in range(4):
        px = x - 140 + j * 70
        kid(d, px, GROUND, 120 + 10 * (j % 2), [(60, 110, 210), (170, 90, 200), (90, 190, 110), (230, 70, 60)][j], tt * 3, j, j, mood="laugh", arm="point" if j % 2 == 0 else None)
    t0 = at(6, "ridicule")
    if lt >= t0:
        sfx("laugh", STARTS[6] + t0 + 0.05, key="rire6")
        for j in range(3):
            q = ((lt - t0) * 1.1 + j * 0.33) % 1
            d.text((x - 120 + j * 90, GROUND - 190 - 60 * q), "HAHA", font=font(22), fill=RED, anchor="mm", stroke_width=3, stroke_fill=WHITE)

def hourglass(d, x, tt, lt):
    k = 7; p = max(0.0, min(1.0, lt / dur(k)))
    cx, top, bot, hw = x + 40, GROUND - 400, GROUND - 20, 110
    mid = (top + bot) / 2
    d.rectangle([cx - hw - 20, top - 24, cx + hw + 20, top], fill=(150, 100, 60), outline=INK, width=4)
    d.rectangle([cx - hw - 20, bot, cx + hw + 20, bot + 24], fill=(150, 100, 60), outline=INK, width=4)
    d.polygon([(cx - hw, top), (cx + hw, top), (cx + 10, mid), (cx + hw, bot), (cx - hw, bot), (cx - 10, mid)], fill=(225, 240, 250), outline=INK)
    sand = (240, 190, 70)
    h1 = (mid - top - 20) * (1 - 0.8 * p); y1 = mid - 10 - h1
    w1 = 10 + (hw - 10) * h1 / (mid - top)
    d.polygon([(cx - w1, y1), (cx + w1, y1), (cx + 6, mid - 6), (cx - 6, mid - 6)], fill=sand)
    h2 = (bot - mid) * (0.15 + 0.6 * p)
    d.polygon([(cx - hw + 4, bot - 2), (cx + hw - 4, bot - 2), (cx, bot - h2)], fill=sand)
    d.line([(cx, mid - 6), (cx, bot - h2)], fill=sand, width=4)
    if lt < dur(k) - 0.2:
        sfx("tictac", STARTS[k] + int(lt) + 0.0, key=("tt", int(lt)))

def growth_chart(d, x, tt, lt):
    k = 8; x0, x1, y0, y1 = x - 210, x + 200, GROUND - 440, GROUND - 20
    d.rounded_rectangle([x0, y0, x1, y1], 14, fill=WHITE, outline=INK, width=4)
    bx0, bx1, by = x0 + 40, x1 - 20, y1 - 46
    d.line([(bx0, by), (bx1, by)], fill=INK, width=3); d.line([(bx0, by), (bx0, y0 + 30)], fill=INK, width=3)
    d.text((bx0, by + 18), "0", font=font(16), fill=INK, anchor="mm"); d.text((bx1 - 10, by + 18), "30 ANS", font=font(16), fill=INK, anchor="rm")
    r = 0.05 / 12; vmax = 83225.86; Hh = by - (y0 + 70)
    yrs = list(range(3, 31, 3)); n = len(yrs)
    t_a, t_b = at(k, "Après"), at(k, "quatre")
    shown = 0 if lt < t_a else min(n, int(n * (lt - t_a) / max(0.4, t_b - t_a)) + 1)
    bw = (bx1 - bx0 - 20) / n
    for j, yv in enumerate(yrs[:shown]):
        tot = 100 * ((1 + r) ** (12 * yv) - 1) / r; ver = 1200 * yv
        xx = bx0 + 14 + j * bw
        d.rectangle([xx, by - Hh * tot / vmax, xx + bw * 0.7, by], fill=(250, 200, 40), outline=INK, width=2)
        d.rectangle([xx, by - Hh * ver / vmax, xx + bw * 0.7, by], fill=(170, 175, 185), outline=INK, width=2)
        sfx("tick", STARTS[k] + t_a + j * max(0.4, t_b - t_a) / n, key=("bar", j))
    if lt >= t_b:
        xx = bx0 + 14 + (n - 1) * bw
        d.text((xx + bw * 0.35, by - Hh - 16), "≈ 83 226 €", font=font(20), fill=(170, 110, 0), anchor="rm", stroke_width=3, stroke_fill=WHITE)
    if lt >= at(k, "versés"):
        d.text((bx1 - 6, by - Hh * 36000 / vmax - 16), "36 000 € versés", font=font(17), fill=(80, 84, 94), anchor="rm", stroke_width=3, stroke_fill=WHITE)
    d.rectangle([x0 + 50, y0 + 20, x0 + 66, y0 + 36], fill=(250, 200, 40), outline=INK); d.text((x0 + 74, y0 + 28), "total", font=font(15), fill=INK, anchor="lm")
    d.rectangle([x0 + 140, y0 + 20, x0 + 156, y0 + 36], fill=(170, 175, 185), outline=INK); d.text((x0 + 164, y0 + 28), "versé", font=font(15), fill=INK, anchor="lm")
    d.text(((x0 + x1) / 2, y1 - 16), "exemple : 5 %/an supposé · non garanti", font=font(14), fill=(110, 110, 120), anchor="mm")

def crowd(d, x, tt, lt):
    k = 9; t_f = at(k, "échouent")
    d.polygon([(x + 60, 140), (x + 100, 140), (x + 130, GROUND - 120), (x + 30, GROUND - 120)], fill=(255, 246, 200))
    for row in range(2):
        for j in range(6):
            px = x - 190 + j * 70 + row * 35; py = GROUND - 40 + row * 40
            win = (row == 0 and j == 3)
            if win: kid(d, px, py, 100, GOLD, tt, j, 2, crown=True, arm="up")
            else:
                c = (150, 150, 160) if lt < t_f else (115, 115, 125)
                kid(d, px, py + (6 if lt >= t_f else 0), 92, c, tt, j + row * 6, (j + row) % 3, mood="sad" if lt >= t_f else "smile", bob=lt < t_f)

def growth_plant(d, x, tt, lt):
    k = 10; p = max(0.0, min(1.0, lt / (dur(k) * 0.8)))
    px = x + 110
    d.polygon([(px - 60, GROUND - 90), (px + 60, GROUND - 90), (px + 44, GROUND), (px - 44, GROUND)], fill=(200, 110, 60), outline=INK)
    d.rectangle([px - 66, GROUND - 104, px + 66, GROUND - 88], fill=(214, 120, 70), outline=INK, width=3)
    hgt = 40 + 170 * p; top = GROUND - 104 - hgt
    d.line([(px, GROUND - 104), (px + 8 * math.sin(tt * 2), top)], fill=(60, 140, 70), width=8)
    for j in range(int(1 + 5 * p)):
        ly = GROUND - 130 - j * 45; side = -1 if j % 2 else 1
        d.ellipse([px + side * 6 - (40 if side < 0 else 0), ly - 14, px + side * 6 + (40 if side > 0 else 0), ly + 14], fill=(90, 190, 110), outline=INK, width=2)
    if lt >= at(k, "temps"):
        for j in range(3):
            coin(d, px - 60 + j * 60, top + 60 + 40 * (j % 2), 18, tt + j)
    label_tag(d, px, GROUND - 50, "ÉPARGNE", 18)

def prop(k, d, x, lt, tt):
    if x < -500 or x > W + 500: return
    x = int(x)
    [family_house, podium, safe_road, freedom, dinner, workshop, ridicule, hourglass, growth_chart, crowd, growth_plant][k](d, x, tt, lt)

def sky_items(k, im, d, dx, lt, tt):
    c = lambda x: x + dx
    if k == 0:
        stk(im, 0, lt, 0.05, "HISTOIRE INVENTÉE", c(500), 150, "red", 26, 3, "pop")
        stk(im, 0, lt, "frères", "3 FRÈRES ET SŒURS", c(330), 250, "white", 34, -3)
        stk(im, 0, lt, "Vingt", "20 ANS PLUS TARD…", c(420), 350, "gold", 36, 3, "tick")
        sticker(im, "LE PETIT DERNIER,\nLE PLUS RICHE ?!", c(370), 445, lt + 0.35, "red", 38, -3)   # accroche dès la 1re image (D-012)
    elif k == 1:
        stk(im, 1, lt, "pariait", "TOUT LE MONDE\nPARIE SUR LUI", c(220), 220, "white", 28, -4)
        stk(im, 1, lt, "Premier", "1er DE LA CLASSE", c(520), 300, "gold", 30, 4, "sparkle")
        stk(im, 1, lt, "mission", "MISSION :\nNE JAMAIS DÉCEVOIR", c(300), 420, "red", 34, -3, "hit")
    elif k == 2:
        stk(im, 2, lt, "diplôme", "BON DIPLÔME ✓", c(260), 190, "white", 30, -4)
        stk(im, 2, lt, "salaire", "BON SALAIRE ✓", c(470), 260, "green", 30, 3, "coin")
        stk(im, 2, lt, "zéro", "0 RISQUE", c(330), 340, "ink", 42, -3, "tick")
    elif k == 3:
        stk(im, 3, lt, "Personne", "PERSONNE N'ATTENDAIT\nRIEN DE LUI", c(320), 200, "white", 28, -3)
        stk(im, 3, lt, "liberté", "= SA LIBERTÉ", c(260), 330, "gold", 40, 4, "sparkle")
    elif k == 4:
        stk(im, 4, lt, "seize", "16 ANS", c(220), 190, "navy", 36, -4)
        stk(im, 4, lt, "baskets", "REVEND DES BASKETS\nEN LIGNE", c(460), 230, "white", 28, 3)
        stk(im, 4, lt, "repas", "REPAS DE FAMILLE", c(330), 330, "gold", 30, -2)
    elif k == 5:
        items = [("s'endette", "0 DETTE", "green"), ("commence", "COMMENCER PETIT", "white"), ("teste", "TESTER", "white"),
                 ("trompe", "SE TROMPER", "red"), ("réinvestit", "RÉINVESTIR", "gold")]
        pos_ = [(210, 170), (470, 200), (230, 290), (470, 320), (330, 420)]
        for j, (f, txt, st) in enumerate(items):
            stk(im, 5, lt, f, txt, c(pos_[j][0]), pos_[j][1], st, 30 if j < 4 else 38, (-1) ** j * 4, "cash" if j == 4 else "pop")
    elif k == 6:
        stk(im, 6, lt, "phase", "LA PHASE RIDICULE", c(380), 200, "ink", 40, -3, "boing")
        stk(im, 6, lt, "personne", "PERSONNE NE TE CROIT", c(400), 320, "white", 30, 3)
    elif k == 7:
        stk(im, 7, lt, "secret", "LE VRAI SECRET ?", c(330), 150, "navy", 34, -3)
        if lt >= at(7, "talent"):
            stk(im, 7, lt, "talent", "LE TALENT", c(520), 250, "white", 30, 4)
            a = lt - at(7, "talent") - 0.4
            if a > 0:
                sfx("hit", STARTS[7] + at(7, "talent") + 0.4, key="barre")
                L = min(1, a / 0.2); x0 = c(520) - 100; d.line([(x0, 270), (x0 + 200 * L, 230)], fill=RED, width=9)
        stk(im, 7, lt, "temps", "LE TEMPS", c(260), 350, "gold", 52, -4, "sparkle")
    elif k == 8:
        stk(im, 8, lt, "cent", "100 € / MOIS", c(250), 130, "green", 30, -4, "coin")
        stk(im, 8, lt, "cinq", "5 % / AN (EXEMPLE)", c(500), 180, "white", 26, 3, "tick")
        stk(im, 8, lt, "trente", "30 ANS", c(250), 250, "navy", 30, -3, "tick")
    elif k == 9:
        stk(im, 9, lt, "Attention", "ATTENTION", c(250), 150, "red", 36, -4, "hit")
        stk(im, 9, lt, "inventée", "HISTOIRE INVENTÉE", c(470), 220, "ink", 30, 3)
        stk(im, 9, lt, "réussit", "1 RÉUSSIT…", c(230), 300, "gold", 30, -3)
        stk(im, 9, lt, "beaucoup", "… BEAUCOUP ÉCHOUENT", c(450), 360, "white", 28, 3, "fall")
        stk(im, 9, lt, "rendement", "AUCUN RENDEMENT\nGARANTI", c(330), 460, "red", 28, -2, "stamp")
        stk(im, 9, lt, "garanti", "biais du survivant", c(520), 530, "white", 20, 3, "pop")
    elif k == 10:
        stk(im, 10, lt, 0.05, "RETIENS ÇA", c(330), 140, "navy", 36, -3, "sparkle")
        for j, (f, txt) in enumerate((("commence", "✓ COMMENCE PETIT"), ("dette", "✓ SANS DETTE"), ("travailler", "✓ LAISSE LE TEMPS TRAVAILLER"))):
            stk(im, 10, lt, f, txt, c(360 + (-1) ** j * 25), 230 + j * 80, ["white", "white", "green"][j], 26, (-1) ** j * 3, "pop")
        a = lt - at(10, "Abonne")
        if a >= 0:
            sfx("click", STARTS[10] + at(10, "Abonne") + 0.4, key="sub")
            sticker(im, "ABONNE-TOI", c(360), 480, a, "red", int(46 * (1 + 0.07 * math.sin(tt * 6))), -2)

# ---------------- sous-titres sur la route ----------------
KEYW = {"trois", "frères", "sœurs", "vingt", "petit", "dernier", "d'argent", "pourquoi", "l'aîné", "pariait", "premier", "chouchou", "mission",
        "jamais", "décevoir", "voie", "sûre", "diplôme", "salaire", "zéro", "risque", "personne", "rien", "liberté", "seize", "baskets", "ligne",
        "repas", "rigole", "s'endette", "commence", "teste", "trompe", "réinvestit", "gagne", "phase", "ridicule", "croit", "secret", "talent",
        "temps", "cent", "euros", "cinq", "trente", "quatre-vingt-trois", "mille", "trente-six", "versés", "attention", "histoire", "inventée",
        "réussit", "beaucoup", "échouent", "aucun", "rendement", "garanti", "dette", "travailler", "abonne-toi"}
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

GAGS = {2: ("La sécurité, c'est aussi un choix.", 0.72), 4: ("« Haha… c'est ça, champion. »", 0.8)}
CONFETTI = {8: "quatre", 10: "Abonne"}

def end_card(im, d, tt):
    k = tt - (TOTAL - END); dx = 720 * (1 - ease(k / SCROLL))
    sticker(im, "CE QU'IL FAUT RETENIR", 360 + dx, 170, k - 0.6, "navy", 34, -2)
    items = (("Commence petit, sans dette :\nteste, apprends, réinvestis.", "white"),
             ("Le temps fait grossir l'épargne\n(intérêts composés).", "gold"),
             ("Histoire inventée : beaucoup\néchouent, rien n'est garanti.", "green"))
    for j, (txt, st) in enumerate(items):
        if k > 0.9 + j * 0.4: sfx("pop", TOTAL - END + 0.9 + j * 0.4, key=("end", j))
        sticker(im, txt, 360 + dx, 300 + j * 125, k - 0.9 - j * 0.4, st, 26, (-1) ** j * 2)
    sfx("jingle", TOTAL - END + 0.1, key="jingle_end")
    sticker(im, "SAMI · MR SECK", 470, 690, k - 2.2, "red", 40, -3)
    d.text((360, 1120), "Exemple illustratif : 5 %/an supposé, avant impôts et frais.", font=font(21), fill=(230, 230, 236), anchor="mm")
    d.text((360, 1154), "Contenu éducatif, pas un conseil en investissement.", font=font(21), fill=(230, 230, 236), anchor="mm")

def spotlight(im, k, lt):
    if k != 7: return im
    a = min(1, lt / 0.3) * 0.62 * (1 - ease((lt - at(7, "temps") - 0.3) / 0.4))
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
    if k == 7 and not endc: sfx("riser", STARTS[7] + 0.05, key="riser7")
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
        d.text((360, 1190), 'Histoire inventée. 5 %/an supposé, avant impôts et frais.', font=font(21), fill=(230, 230, 236), anchor="mm")
        d.text((360, 1224), 'Contenu éducatif, pas un conseil en investissement.', font=font(21), fill=(230, 230, 236), anchor="mm")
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
