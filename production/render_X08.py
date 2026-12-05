"""EXPLIQUÉ PAR SAMI n° 2 bis — « La prime de Noël + l'aide de fin d'année de ta mairie » (05/12/2026).

Storyboard : episodes/EXPLIQUE02b_prime_noel_mairie_STORYBOARD.md (gabarit de la direction : ciel moutarde,
sous-titres condensés, tampons, pastilles, écran de fin bleu nuit). SAMI en costume bleu marine.
Tout est dessiné par code (aucune IA, D-001). Voix ElevenLabs Kev (D-002, D-011), dossier audio_X08.
Sans clips.json, mode APERÇU : minutage estimé, sans voix (pour vérifier l'image avant de dépenser des crédits).
Usage : python3 render_X08.py SORTIE.mp4"""
import json, math, os, random, subprocess, sys, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import render_X03 as B          # décor de rue, étiquettes, SAMI
import render_X02 as X          # petits accessoires (billet, jetons, note, confettis)
import sami as S_
import tighten, fx
import style_mrseck as ST
S_.set_outfit("costume")   # costume bleu marine, chemise blanche, cravate rouge

W, H, FPS, font = B.W, B.H, B.FPS, B.font
INK, GOLD, RED, GREEN, WHITE, DGOLD = B.INK, B.GOLD, B.RED, B.GREEN, B.WHITE, B.DGOLD
NAVY, BLUE = (36, 52, 92), (40, 100, 200)
GROUND, SAMI_X, PX, SCROLL = B.GROUND, B.SAMI_X, B.PX, B.SCROLL
HERE = os.path.dirname(os.path.abspath(__file__)); ADIR = os.path.join(HERE, "audio_X08")

tighten.MAXP, tighten.TEMPO = 0.08, 1.09
PREVIEW = not os.path.exists(os.path.join(ADIR, "clips.json"))
if PREVIEW:   # minutage estimé à partir du script (≈ 17 caractères/s après resserrage)
    CLIPS = []
    for line in json.load(open(os.path.join(ADIR, "script.json"))):
        ws = line.split(); tot = sum(len(w) + 1 for w in ws); d_ = len(line) / 17.0; t_, words = 0.0, []
        for w in ws:
            dw = d_ * (len(w) + 1) / tot; words.append([w, round(t_, 3), round(t_ + dw * 0.85, 3)]); t_ += dw
        CLIPS.append({"file": None, "dur": round(d_, 2), "text": line, "words": words})
else:
    CLIPS = tighten.tighten(json.load(open(os.path.join(ADIR, "clips.json"))), ADIR)
for _c in CLIPS: _c["words"] = [w for w in _c["words"] if w[0].strip(".,:;?!…«» ")]   # pas de « : » ni « ? » seuls
GAP, END = 0.12, 1.4   # pas d'écran de fin : la vidéo finit sur l'appel à l'action
HOLD = {0: 0.3, 3: 0.3, 10: 0.5, 11: 0.4, 12: 0.2}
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
    0: [("mairie", "joie", "!", "pop"), ("cadeau", "joie", "★", "sparkle"), ("donner", "malice", "?", "boing")],
    1: [("D'abord", "neutre", "1", "pop"), ("automatiquement", "joie", "✓", "pop")],
    2: [("Cent", "joie", "€", "cash"), ("enfants", "joie", "+", "pop")],
    3: [("attends", "choc", "!", "hit")],
    4: [("Certaines", "malice", "!", "pop"), ("CCAS", "joie", "★", "sparkle")],
    5: [("Argent", "joie", "€", "coin"), ("dépend", "reflexion", "?", "pop")],
    6: [("critères", "reflexion", "?", "pop"), ("Même", "joie", "★", "sparkle")],
    7: [("mairie", "joie", "!", "pop")],
    8: [("inscrire", "malice", "✓", "pop"), ("Rien", "choc", "!", "hit")],
    9: [("limite", "peur", "!", "hit"), ("fini", "peur", "!", "fall")],
    10: [("astuce", "malice", "★", "sparkle"), ("Bonjour", "joie", "✓", "pop")],
    11: [("additionner", "rire", "€", "cash")],
    12: [("Envoie", "rire", "★", "sparkle")],
}
EXPR = {0: "joie", 1: "neutre", 2: "joie", 3: "choc", 4: "malice", 5: "joie", 6: "reflexion", 7: "joie", 8: "joie", 9: "peur", 10: "malice", 11: "rire", 12: "rire"}
POSE = {0: "explique", 1: "idee", 2: "explique", 3: "idee", 4: "explique", 5: "explique", 6: "idee", 7: "explique", 8: "carnet", 9: "panique", 10: "explique", 11: "hanches", 12: "salut"}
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
    if k == 12:  # petite danse de fin
        ad = lt - at(12, "Envoie")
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

# ---------------- style « ciel moutarde » (gabarit de la direction) ----------------
# Palette originale MR SECK « crépuscule d'hiver » : bleu nuit → prune → pêche,
# fenêtres allumées ambre, accents corail / menthe / or (complémentaires bleu-orangé).
SKY_T, SKY_M, SKY_B = (27, 42, 78), (92, 60, 122), (255, 154, 118)
MUSTARD, ROAD8 = (255, 154, 118), (40, 38, 58)
OCRE = [(247, 232, 210), (120, 186, 176), (232, 160, 150)]   # crème, sauge, vieux rose
ROOF8, DOOR8, WIN8, PINE8, FAR8 = (38, 84, 98), (92, 60, 122), (255, 214, 122), (46, 110, 90), (74, 52, 104)
RED8, GREEN8, YEL8, NIGHT = (255, 90, 95), (32, 178, 150), (255, 200, 60), (33, 30, 72)
FONT_C = os.path.join(HERE, "fonts", "Anton-latin.woff")
_FC = {}
def fontc(n):
    n = max(8, int(n))
    if n not in _FC: _FC[n] = ImageFont.truetype(FONT_C, n)
    return _FC[n]

_BG8 = None
def sky8():
    global _BG8
    if _BG8 is None:
        im = Image.new("RGB", (W, H), ROAD8); d = ImageDraw.Draw(im)
        for y in range(GROUND):
            t = y / GROUND
            a, b, u = (SKY_T, SKY_M, t / 0.5) if t < 0.5 else (SKY_M, SKY_B, (t - 0.5) / 0.5)
            d.line([(0, y), (W, y)], fill=tuple(int(a[i] + (b[i] - a[i]) * u) for i in range(3)))
        for r_ in range(150, 0, -6):   # soleil bas, halo doux
            k_ = r_ / 150; col = tuple(int(SKY_B[i] + ((255, 226, 170)[i] - SKY_B[i]) * (1 - k_) ** 0.6) for i in range(3))
            d.ellipse([520 - r_, GROUND - 170 - r_, 520 + r_, GROUND - 170 + r_], fill=col)
        _BG8 = im
    return _BG8.copy()

def building8(d, x, base, w, h, col, kind):
    if kind == 0:   # maison
        d.rectangle([x, base - h, x + w, base], fill=col, outline=INK, width=4)
        d.polygon([(x - 8, base - h), (x + w / 2, base - h - w * 0.42), (x + w + 8, base - h)], fill=ROOF8, outline=INK)
        d.rectangle([x + w * 0.4, base - h * 0.45, x + w * 0.6, base], fill=DOOR8, outline=INK, width=3)
        d.rectangle([x + w * 0.12, base - h * 0.8, x + w * 0.32, base - h * 0.55], fill=WIN8, outline=INK, width=3)
        d.rectangle([x + w * 0.68, base - h * 0.8, x + w * 0.88, base - h * 0.55], fill=WIN8, outline=INK, width=3)
    else:   # immeuble
        d.rectangle([x, base - h, x + w, base], fill=col, outline=INK, width=4)
        for r in range(int(h / 40) - 1):
            for c in range(int(w / 34)):
                d.rectangle([x + 10 + c * 34, base - h + 14 + r * 40, x + 30 + c * 34, base - h + 38 + r * 40], fill=WIN8 if (r * 7 + c * 3 + int(x)) % 5 else (70, 72, 96), outline=INK, width=2)

def street8(tt, wo):
    im = sky8(); d = ImageDraw.Draw(im)
    rnd = random.Random(3)
    for j in range(40):   # étoiles qui scintillent dans le haut du ciel
        x0 = rnd.uniform(0, W); y = rnd.uniform(20, 420); ph = rnd.uniform(0, 6.3)
        rr = 1.5 + 1.5 * (0.5 + 0.5 * math.sin(tt * 3 + ph)) * (1 - y / 420)
        d.ellipse([x0 - rr, y - rr, x0 + rr, y + rr], fill=(255, 240, 220))
    xo = -(0.25 * wo) % 960   # silhouettes lointaines (aplats ocre, sans contour)
    for rep in (-1, 0, 1, 2):
        x = rep * 960 - xo; r2 = random.Random(5)
        while x < rep * 960 - xo + 960:
            w_ = r2.randint(60, 120); h_ = r2.randint(90, 230)
            d.rectangle([x, GROUND - 30 - h_, x + w_, GROUND], fill=FAR8)
            x += w_ + r2.randint(0, 10)
    xo = -(0.6 * wo) % 1080   # maisons et immeubles beige/ocre + arbres ronds
    for rep in (-1, 0, 1):
        r2 = random.Random(8); x = rep * 1080 - xo
        while x < rep * 1080 - xo + 1080:
            kind = 1 if r2.random() < 0.35 else 0
            w_ = r2.randint(90, 130); h_ = r2.randint(150, 220) if kind else r2.randint(80, 110)
            if -200 < x < W + 50: building8(d, x, GROUND, w_, h_, r2.choice(OCRE[:2]), kind)
            if r2.random() < 0.6:
                tx = x + w_ + 16
                if -60 < tx < W + 60:
                    d.line([(tx, GROUND), (tx, GROUND - 40)], fill=(70, 50, 60), width=6)
                    d.ellipse([tx - 28, GROUND - 96, tx + 28, GROUND - 36], fill=PINE8, outline=INK, width=4)
            x += w_ + r2.randint(24, 56)
    d.rectangle([0, GROUND, W, B.CURB], fill=(206, 196, 216)); d.line([(0, GROUND), (W, GROUND)], fill=INK, width=4)
    d.rectangle([0, B.CURB, W, B.CURB + 10], fill=(150, 138, 168)); d.line([(0, B.CURB + 10), (W, B.CURB + 10)], fill=INK, width=3)
    for x in range(int(-(wo % 120)), W + 120, 120): d.rectangle([x, 1010, x + 64, 1020], fill=WHITE)
    return im

def stamp(im, txt, cx, cy, a, rot=-8, size=64, col=RED8):
    """Tampon incliné qui s'écrase (grand → normal) avec double bordure."""
    if a < 0: return
    f = fontc(size); tw = int(f.getlength(txt)); w, h = tw + size, int(size * 1.6)
    lay = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle([10, 10, w + 10, h + 10], 10, fill=(255, 248, 225, 235), outline=col + (255,), width=7)
    ld.rounded_rectangle([20, 20, w, h], 6, outline=col + (255,), width=3)
    ld.text((10 + w / 2, 10 + h / 2), txt, font=f, fill=col + (255,), anchor="mm")
    sc = 1.0 + 0.7 * (1 - ease(a / 0.16)) if a < 0.16 else 1.0 + 0.04 * math.sin(min(1, (a - 0.16) / 0.2) * math.pi)
    lay = lay.rotate(rot, expand=True, resample=Image.BICUBIC)
    lay = lay.resize((max(1, int(lay.width * sc)), max(1, int(lay.height * sc))), Image.BILINEAR)
    im.paste(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)), lay)

def pastille(d, x, y, n, a, col=NIGHT):
    if a < 0: return
    r = 36 * (1 + 0.3 * math.sin(math.pi * min(1, a / 0.2))) if a < 0.2 else 36
    d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=INK, width=4)
    d.text((x, y + 2), str(n), font=fontc(r * 1.3), fill=WHITE, anchor="mm")

def bubble(im, txt, cx, cy, a, size=26, width=420):
    """Bulle de dialogue blanche (le texte s'écrit mot à mot)."""
    if a < 0: return
    d = ImageDraw.Draw(im); f = font(size); words = txt.split()
    n = max(1, min(len(words), int(a * 6) + 1)); lines, cur = [], ""
    for wd in words[:n]:
        if d.textlength((cur + " " + wd).strip(), font=f) > width - 40: lines.append(cur); cur = wd
        else: cur = (cur + " " + wd).strip()
    lines.append(cur)
    lh = int(size * 1.3); h = lh * len(lines) + 30; sc = min(1, 0.6 + a * 3)
    w = width * sc; x0, y0 = cx - w / 2, cy - h / 2
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], 26, fill=WHITE, outline=INK, width=4)
    d.polygon([(x0 + 50, y0 + h - 2), (x0 + 30, y0 + h + 34), (x0 + 90, y0 + h - 2)], fill=WHITE, outline=INK)
    d.line([(x0 + 52, y0 + h - 2), (x0 + 88, y0 + h - 2)], fill=WHITE, width=5)
    if sc >= 1:
        for j, l in enumerate(lines): d.text((cx, y0 + 15 + lh * j + lh / 2), l, font=f, fill=INK, anchor="mm")

def gift(d, x, y, s=1.0, col=RED8, rib=YEL8):
    S = lambda v: int(v * s)
    d.rectangle([x - S(80), y - S(130), x + S(80), y], fill=col, outline=INK, width=6)
    d.rectangle([x - S(92), y - S(160), x + S(92), y - S(124)], fill=col, outline=INK, width=6)
    d.rectangle([x - S(14), y - S(160), x + S(14), y], fill=rib, outline=INK, width=4)
    for side in (-1, 1):
        d.ellipse([x + side * S(8) - S(40) + side * S(22), y - S(200), x + side * S(8) + S(40) + side * S(22) - S(10) * side, y - S(160)], fill=rib, outline=INK, width=4)

def sparkles(d, x, y, r, tt, n=6):
    for j in range(n):
        ang = tt * 2 + j * math.tau / n; q = 8 + 4 * math.sin(tt * 8 + j); px, py = x + r * math.cos(ang), y + r * math.sin(ang)
        d.line([(px - q, py), (px + q, py)], fill=YEL8, width=4); d.line([(px, py - q), (px, py + q)], fill=YEL8, width=4)

def mairie(d, x, base, s=1.0, label="MAIRIE", tt=0.0):
    S = lambda v: int(v * s)
    d.rectangle([x - S(150), base - S(220), x + S(150), base], fill=(232, 210, 166), outline=INK, width=5)
    d.polygon([(x - S(165), base - S(218)), (x, base - S(300)), (x + S(165), base - S(218))], fill=(120, 130, 160), outline=INK)
    d.ellipse([x - S(26), base - S(286), x + S(26), base - S(234)], fill=WHITE, outline=INK, width=4)
    d.line([(x, base - S(260)), (x, base - S(278))], fill=INK, width=3); d.line([(x, base - S(260)), (x + S(12), base - S(256))], fill=INK, width=3)
    d.rectangle([x - S(150), base - S(222), x + S(150), base - S(190)], fill=(201, 154, 91), outline=INK, width=4)
    d.text((x, base - S(206)), label, font=fontc(S(26)), fill=WHITE, anchor="mm")
    for wx in (x - S(115), x - S(70), x + S(40), x + S(85)):
        d.rectangle([wx, base - S(170), wx + S(30), base - S(110)], fill=(170, 215, 245), outline=INK, width=3)
    d.rounded_rectangle([x - S(28), base - S(110), x + S(28), base], S(10), fill=(40, 90, 170), outline=INK, width=4)
    fx_ = x + S(150) + S(10); d.line([(fx_, base - S(220)), (fx_, base - S(320))], fill=INK, width=4)   # drapeau stylisé
    wv = int(S(4) * math.sin(tt * 6))
    for j, c in enumerate(((40, 70, 160), WHITE, RED8)):
        d.polygon([(fx_ + j * S(18), base - S(320) + wv * j), (fx_ + (j + 1) * S(18), base - S(320) + wv * (j + 1)),
                   (fx_ + (j + 1) * S(18), base - S(286) + wv * (j + 1)), (fx_ + j * S(18), base - S(286) + wv * j)], fill=c, outline=INK)

def etat(d, x, base, tt, lt):
    d.rectangle([x - 160, base - 30, x + 160, base], fill=(220, 220, 214), outline=INK, width=5)
    for j in range(4): d.rectangle([x - 130 + j * 76, base - 230, x - 96 + j * 76, base - 30], fill=WHITE, outline=INK, width=4)
    d.polygon([(x - 175, base - 230), (x, base - 320), (x + 175, base - 230)], fill=(200, 200, 194), outline=INK)
    d.text((x, base - 262), "ÉTAT", font=fontc(34), fill=INK, anchor="mm")
    t0 = at(1, "automatiquement")
    if lt >= t0:
        q = ((lt - t0) * 0.8) % 1; bx = x - 40 + 160 * q; by = base - 110 + 60 * math.sin(q * math.pi) * -1
        d.rounded_rectangle([bx - 46, by - 24, bx + 46, by + 24], 6, fill=(120, 190, 120), outline=INK, width=4)
        d.text((bx, by), "€", font=fontc(28), fill=(20, 60, 30), anchor="mm")
        sfx("cash", STARTS[1] + t0, key="etat_cash")

def calendar8(d, x, y, s=1.0, num="15", mon="DÉC."):
    S = lambda v: int(v * s)
    d.rounded_rectangle([x - S(70), y - S(70), x + S(70), y + S(70)], S(14), fill=WHITE, outline=INK, width=5)
    d.rounded_rectangle([x - S(70), y - S(70), x + S(70), y - S(24)], S(14), fill=RED8, outline=INK, width=5)
    d.text((x, y - S(46)), mon, font=fontc(S(28)), fill=WHITE, anchor="mm")
    d.text((x, y + S(22)), num, font=fontc(S(70)), fill=INK, anchor="mm")
    for j in (-1, 1): d.rounded_rectangle([x + j * S(36) - S(6), y - S(86), x + j * S(36) + S(6), y - S(56)], 4, fill=(160, 160, 170), outline=INK, width=3)

def money_pile(d, x, base, tt):
    for j, (dx, rot) in enumerate(((-60, -12), (0, 0), (60, 12))):
        cx, cy = x + dx, base - 150 - (10 if j == 1 else 0)
        pts = [(-80, -40), (80, -40), (80, 40), (-80, 40)]; c, s_ = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        P = [(cx + px * c - py * s_, cy + px * s_ + py * c) for px, py in pts]
        d.polygon(P, fill=(120, 190, 120), outline=INK); d.line(P + [P[0]], fill=INK, width=4)
        d.text((cx, cy), "€", font=fontc(40), fill=(20, 60, 30), anchor="mm")
    for j in range(4):
        cx = x - 90 + j * 60; cy = base - 30
        d.ellipse([cx - 28, cy - 28, cx + 28, cy + 28], fill=(255, 200, 40), outline=INK, width=4); d.text((cx, cy), "€", font=fontc(28), fill=(150, 90, 0), anchor="mm")
    d.rectangle([x - 140, base - 6, x + 140, base], fill=INK)

def big_question(d, x, base, tt, lt):
    ang = math.sin(tt * 5) * 10
    lay = Image.new("RGBA", (260, 300), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.text((130, 150), "?", font=fontc(260), fill=YEL8 + (255,), anchor="mm", stroke_width=8, stroke_fill=INK + (255,))
    return lay.rotate(ang, resample=Image.BICUBIC), (x - 130, base - 340)

def three_items(d, x, base, tt, lt):
    k = 5
    t = [at(k, "Argent"), at(k, "bon"), at(k, "colis")]
    if lt >= t[0]:   # billet
        d.rounded_rectangle([x - 200, base - 110, x - 100, base - 50], 8, fill=(120, 190, 120), outline=INK, width=4); d.text((x - 150, base - 80), "€", font=fontc(34), fill=(20, 60, 30), anchor="mm")
    if lt >= t[1]:   # bon d'achat
        d.rectangle([x - 60, base - 120, x + 60, base - 50], fill=YEL8, outline=INK, width=4)
        for j in range(5): d.ellipse([x - 66, base - 116 + j * 14, x - 54, base - 104 + j * 14], fill=MUSTARD if False else (255, 255, 255), outline=INK, width=2)
        d.text((x + 6, base - 85), "BON", font=fontc(30), fill=INK, anchor="mm")
    if lt >= t[2]:   # colis
        d.rectangle([x + 100, base - 140, x + 220, base - 30], fill=(201, 154, 91), outline=INK, width=5)
        d.rectangle([x + 152, base - 140, x + 168, base - 30], fill=RED8, outline=INK, width=3); d.rectangle([x + 100, base - 94, x + 220, base - 78], fill=RED8, outline=INK, width=3)
    d.rectangle([x - 230, base - 10, x + 240, base], fill=INK)

def silhouette(d, x, base, col, sc=1.0, halo=False, tt=0.0):
    S = lambda v: int(v * sc)
    if halo: d.ellipse([x - S(80), base - S(230), x + S(80), base - S(40)], fill=(255, 236, 140))
    d.rounded_rectangle([x - S(42), base - S(130), x + S(42), base], S(30), fill=col, outline=INK, width=4)
    d.ellipse([x - S(34), base - S(200), x + S(34), base - S(132)], fill=col, outline=INK, width=4)

def guichet(d, x, base, tt, lt):
    d.rectangle([x - 170, base - 300, x + 170, base], fill=(232, 210, 166), outline=INK, width=5)
    d.rectangle([x - 130, base - 250, x + 130, base - 120], fill=(200, 230, 245), outline=INK, width=4)
    d.ellipse([x - 30, base - 200, x + 30, base - 140], outline=INK, width=3)   # hygiaphone
    for j in range(3): d.line([(x - 18 + j * 18, base - 186), (x - 18 + j * 18, base - 154)], fill=INK, width=2)
    d.rectangle([x - 190, base - 120, x + 190, base - 90], fill=(150, 100, 60), outline=INK, width=4)
    d.rectangle([x - 110, base - 360, x + 110, base - 310], fill=NIGHT, outline=INK, width=4)
    d.text((x, base - 335), "ACCUEIL CCAS", font=fontc(28), fill=WHITE, anchor="mm")
    d.line([(x - 90, base - 360), (x - 90, base - 300)], fill=INK, width=3); d.line([(x + 90, base - 360), (x + 90, base - 300)], fill=INK, width=3)
    bx = x + 120; d.chord([bx - 22, base - 142, bx + 22, base - 106], 180, 360, fill=(255, 200, 40), outline=INK, width=3)
    d.rectangle([bx - 26, base - 126, bx + 26, base - 120], fill=INK)
    if lt >= at(7, "CCAS"): sfx("ding", STARTS[7] + at(7, "CCAS"), key="sonnette")

def form8(d, x, base, tt, lt):
    d.rectangle([x - 110, base - 300, x + 110, base - 20], fill=WHITE, outline=INK, width=5)
    d.text((x, base - 270), "INSCRIPTION", font=fontc(26), fill=INK, anchor="mm")
    for j in range(5): d.line([(x - 80, base - 230 + j * 34), (x + 80, base - 230 + j * 34)], fill=(180, 180, 190), width=4)
    cbx, cby = x - 70, base - 70
    d.rectangle([cbx - 16, cby - 16, cbx + 16, cby + 16], fill=WHITE, outline=INK, width=4)
    t0 = at(8, "inscrire")
    if lt >= t0:
        d.line([(cbx - 10, cby), (cbx - 2, cby + 10), (cbx + 14, cby - 12)], fill=GREEN8, width=6)
        q = min(1, (lt - t0) / 0.4); px, py = x + 60 - 40 * q, base - 120 + 30 * q   # stylo
        d.line([(px, py), (px + 70, py - 70)], fill=NIGHT, width=12); d.polygon([(px - 6, py + 6), (px + 4, py - 4), (px - 2, py - 8)], fill=INK)
        sfx("stamp", STARTS[8] + t0 + 0.5, key="inscrit")
    if lt >= t0 + 0.5:
        stamp_on = Image.new("RGBA", (1, 1)); d.text((x + 40, base - 70), "INSCRIT ✓", font=font(24), fill=GREEN8, anchor="mm")

def hourglass8(d, x, base, tt, lt):
    k = 9; p = max(0.0, min(1.0, lt / dur(k))); cx, top, bot, hw = x + 60, base - 330, base - 20, 90
    mid = (top + bot) / 2
    d.rectangle([cx - hw - 16, top - 20, cx + hw + 16, top], fill=(150, 100, 60), outline=INK, width=4)
    d.rectangle([cx - hw - 16, bot, cx + hw + 16, bot + 20], fill=(150, 100, 60), outline=INK, width=4)
    d.polygon([(cx - hw, top), (cx + hw, top), (cx + 8, mid), (cx + hw, bot), (cx - hw, bot), (cx - 8, mid)], fill=(240, 246, 250), outline=INK)
    h1 = (mid - top - 16) * (1 - 0.85 * p); y1 = mid - 8 - h1; w1 = 8 + (hw - 8) * h1 / (mid - top)
    d.polygon([(cx - w1, y1), (cx + w1, y1), (cx + 5, mid - 5), (cx - 5, mid - 5)], fill=YEL8)
    h2 = (bot - mid) * (0.1 + 0.6 * p); d.polygon([(cx - hw + 4, bot - 2), (cx + hw - 4, bot - 2), (cx, bot - h2)], fill=YEL8)
    d.line([(cx, mid - 5), (cx, bot - h2)], fill=YEL8, width=4)
    calendar8(d, x - 120, base - 120, 0.9, "?", "LIMITE")
    d.ellipse([x - 190, base - 150, x - 50, base - 50], outline=RED8, width=6)
    if lt < dur(k) - 0.2: sfx("tictac", STARTS[k] + int(lt), key=("tt8", int(lt)))

def phone8(d, x, base, tt, lt):
    vib = int(4 * math.sin(tt * 60)) if lt < at(10, "Bonjour") else 0
    px = x + 40 + vib
    d.rounded_rectangle([px - 100, base - 400, px + 100, base - 20], 30, fill=(30, 32, 40), outline=INK, width=5)
    d.rounded_rectangle([px - 84, base - 370, px + 84, base - 50], 16, fill=WHITE)
    d.text((px, base - 320), "MAIRIE", font=fontc(30), fill=INK, anchor="mm")
    d.text((px, base - 285), "CCAS", font=fontc(22), fill=(120, 120, 130), anchor="mm")
    on = lt >= at(10, "Bonjour")
    d.ellipse([px - 40, base - 170, px + 40, base - 90], fill=GREEN8 if not on else RED8, outline=INK, width=4)
    d.text((px, base - 130), "☎", font=font(40), fill=WHITE, anchor="mm")
    if not on:
        for j in range(3): d.arc([px - 140 - j * 18, base - 300 - j * 18, px + 140 + j * 18, base - 60 + j * 18], -30, 30, fill=INK, width=4)
        if lt >= at(10, "appelle"): sfx("ring", STARTS[10] + at(10, "appelle"), key="sonne")
    else:
        d.text((px, base - 220), "00:0" + str(min(9, int(lt - at(10, "Bonjour")))), font=fontc(28), fill=GREEN8, anchor="mm")

def two_gifts(d, x, base, tt, lt):
    t1, t2 = at(11, "prime"), at(11, "mairie")
    if lt >= t1: gift(d, x - 110, base - int(14 * abs(math.sin(tt * 4))), 0.8, GREEN8, YEL8);
    if lt >= t2: gift(d, x + 120, base - int(14 * abs(math.sin(tt * 4 + 1))), 0.8, RED8, YEL8)
    if lt >= at(11, "additionner"):
        d.text((x + 5, base - 100), "+", font=fontc(120), fill=WHITE, anchor="mm", stroke_width=8, stroke_fill=INK)
        sfx("cash", STARTS[11] + at(11, "additionner"), key="plus")

def hook_scene(d, x, base, tt, lt):
    mairie(d, x + 40, base, 0.75, "MAIRIE", tt)
    q = min(1.0, lt / 0.45); gy = base - 600 * (1 - ease(q)) - (abs(math.sin((lt - 0.45) * 9)) * 40 * max(0, 1 - (lt - 0.45) * 1.5) if lt > 0.45 else 0)
    gift(d, x - 60, int(gy), 0.9)
    if lt > 0.45: sparkles(d, x - 60, base - 100, 130, tt)
    if 0.45 <= lt < 0.6: sfx("boing", 0.45, key="gift_land")

PASTE = []
def prop(k, d, x, lt, tt):
    if x < -500 or x > W + 500: return
    x = int(x); base = GROUND
    if k == 0: hook_scene(d, x, base, tt, lt)
    elif k == 1: etat(d, x, base, tt, lt)
    elif k == 2: money_pile(d, x, base, tt)
    elif k == 3: PASTE.append(big_question(d, x, base, tt, lt))
    elif k == 4: mairie(d, x, base, 1.0, "MAIRIE", tt); d.rectangle([x + 40, base - 100, x + 120, base - 70], fill=INK); d.text((x + 80, base - 85), "CCAS", font=fontc(20), fill=WHITE, anchor="mm")
    elif k == 5: three_items(d, x, base, tt, lt)
    elif k == 6:
        tm = at(6, "Même")
        for j, sx_ in enumerate((x - 140, x, x + 140)):
            lit = j == 1 and lt >= tm
            silhouette(d, sx_, base, (60, 110, 210) if lit else (154, 154, 165), 1.0, lit, tt)
        if lt >= tm: sfx("sparkle", STARTS[6] + tm, key="silh")
    elif k == 7: guichet(d, x, base, tt, lt)
    elif k == 8: form8(d, x, base, tt, lt)
    elif k == 9: hourglass8(d, x, base, tt, lt)
    elif k == 10: phone8(d, x, base, tt, lt)
    elif k == 11: two_gifts(d, x, base, tt, lt)
    elif k == 12:
        for j in range(3): silhouette(d, x - 120 + j * 120, base, (154, 154, 165) if j != 1 else (240, 140, 60), 0.9, j == 1, tt)

def sky_items(k, im, d, dx, lt, tt):
    c = lambda x: x + dx
    if k == 0:
        sticker(im, "TA MAIRIE A UN CADEAU\nPOUR TOI ?", c(380), 300, lt + 0.35, "red", 38, -3)   # accroche visible dès la 1re image (D-012)
        if lt >= at(0, "donner"): bubble(im, "… si tu le demandes !", c(470), 470, lt - at(0, "donner"), 26, 330)
    elif k == 1:
        a = lt - at(1, "quinze")
        if a >= 0: sfx("pop", STARTS[1] + at(1, "quinze"), key="cal1"); calendar8(d, c(560), 220, 0.9 + 0.2 * (1 - ease(a / 0.2)))
        for j, f in enumerate(("RSA", "ASS", "AER")):
            stk(im, 1, lt, f, f, c(170 + j * 120), 330, "green", 36, (-1) ** j * 4, "pop")
        if lt >= at(1, "automatiquement"): stamp(im, "AUTOMATIQUE", c(330), 200, lt - at(1, "automatiquement"), -7, 44, INK)
    elif k == 2:
        stk(im, 2, lt, "Cent", "152,45 €", c(360), 220, "gold", 64, -3, "cash")
        stk(im, 2, lt, "seule", "PERSONNE SEULE", c(250), 330, "white", 28, 3)
        stk(im, 2, lt, "enfants", "+ AVEC ENFANTS", c(480), 400, "green", 30, -3)
    elif k == 3:
        if lt >= at(3, "attends") - 0.05:
            sfx("hit", STARTS[3] + at(3, "attends"), key="attends"); stamp(im, "ATTENDS…", c(360), 260, lt - at(3, "attends") + 0.05, -8, 80)
    elif k == 4:
        stk(im, 4, lt, "Certaines", "CERTAINES MAIRIES", c(300), 170, "ink", 32, -3)
        stk(im, 4, lt, "CCAS", "CCAS", c(470), 260, "green", 50, 4, "pop")
        if lt >= at(4, "centre"): bubble(im, "Centre communal d'action sociale", c(380), 380, lt - at(4, "centre"), 24, 400)
    elif k == 5:
        for j, (f, txt, st) in enumerate((("Argent", "ARGENT", "green"), ("bon", "BON D'ACHAT", "gold"), ("colis", "COLIS", "white"))):
            stk(im, 5, lt, f, txt, c(170 + j * 190), 200 + (j % 2) * 40, st, 32, (-1) ** j * 4, "pop")
        if lt >= at(5, "dépend"): stamp(im, "SELON TA COMMUNE", c(380), 360, lt - at(5, "dépend"), 6, 40)
    elif k == 6:
        pastille(d, c(140), 170, 1, lt); stk(im, 6, lt, 0.0, "QUI ?", c(260), 170, "ink", 40, -3)
        for j, f in enumerate(("Âge", "revenus", "adresse")):
            stk(im, 6, lt, f, f.upper().replace("ÂGE", "ÂGE"), c(170 + j * 170), 280, "white", 30, (-1) ** j * 4)
        if lt >= at(6, "Même"): bubble(im, "MÊME SANS RSA… PARFOIS !", c(420), 410, lt - at(6, "Même"), 26, 380)
    elif k == 7:
        pastille(d, c(140), 170, 2, lt); stk(im, 7, lt, 0.0, "OÙ ?", c(250), 170, "ink", 40, -3)
        stk(im, 7, lt, "mairie", "MAIRIE · CCAS", c(400), 280, "green", 36, 3)
    elif k == 8:
        pastille(d, c(140), 170, 3, lt); stk(im, 8, lt, 0.0, "COMMENT ?", c(330), 170, "ink", 40, -3)
        if lt >= at(8, "inscrire"): stamp(im, "S'INSCRIRE", c(420), 290, lt - at(8, "inscrire"), -6, 50)
        stk(im, 8, lt, "Rien", "AUTOMATIQUE ✗", c(300), 400, "ink", 30, 3, "buzzer")
    elif k == 9:
        pastille(d, c(140), 170, 4, lt)
        if lt >= at(9, "limite") - 0.1: sfx("hit", STARTS[9] + at(9, "limite"), key="limite"); stamp(im, "DATE LIMITE", c(380), 190, lt - at(9, "limite") + 0.1, -7, 56)
        stk(im, 9, lt, "Passe", "APRÈS = FINI", c(330), 330, "ink", 34, 3, "fall")
    elif k == 10:
        stk(im, 10, lt, "astuce", "MON ASTUCE", c(250), 160, "gold", 38, -4, "sparkle")
        t0 = at(10, "Bonjour")
        if lt >= t0: bubble(im, "« Bonjour, est-ce que la commune a une aide de fin d'année, et comment je m'inscris ? »", c(360), 330, (lt - t0) * 1.6, 26, 560)
    elif k == 11:
        stk(im, 11, lt, "prime", "PRIME DE L'ÉTAT", c(220), 180, "green", 30, -4)
        stk(im, 11, lt, "mairie", "AIDE DE TA MAIRIE", c(480), 240, "gold", 30, 4)
        if lt >= at(11, "Selon"): stamp(im, "SELON TA COMMUNE", c(360), 360, lt - at(11, "Selon"), -5, 36)
    elif k == 12:
        stk(im, 12, lt, "Envoie", "ENVOIE ÇA !", c(360), 220, "red", 48, -3, "whoosh")

# ---------------- sous-titres (police condensée, blanc + ombre, mot-clé rouge) ----------------
KEYW = {"mairie", "cadeau", "noël", "donner", "prime", "l'état", "quinze", "décembre", "automatiquement", "rsa", "l'ass", "l'aer",
        "cent", "cinquante-deux", "euros", "seule", "enfants", "attends", "autre", "certaines", "mairies", "aide", "ccas", "centre",
        "argent", "bon", "d'achat", "colis", "commune", "qui", "critères", "âge", "revenus", "adresse", "droit", "où", "comment",
        "s'inscrire", "automatique", "limite", "fini", "astuce", "exactement", "bonjour", "m'inscris", "additionner", "envoie", "rien"}
def groups(ws):
    out, cur = [], []
    for k, (w, a, b) in enumerate(ws):
        cur.append(k)
        if len(cur) == 4 or w[-1] in ".,:;?!…»": out.append(cur); cur = []
    if cur: out.append(cur)
    return out
def caption(d, k, lt):
    ws = CLIPS[k]["words"]; cur = None
    for j, (w, a, b) in enumerate(ws):
        if lt >= a - 0.02: cur = j
    if cur is None or lt > ws[-1][2] + 0.4: return
    g = next(g for g in groups(ws) if cur in g); words = [ws[j][0].strip(".,:;…!?«» ").upper() for j in g]
    size = 78
    while d.textlength("  ".join(words), font=fontc(size)) > W - 50: size -= 2
    fn = fontc(size); sp = d.textlength(" ", font=fn) * 1.4
    tw = sum(d.textlength(w, font=fn) for w in words) + sp * (len(words) - 1); x = (W - tw) / 2
    pop = 1 + 0.1 * (1 - ease((lt - ws[cur][1]) / 0.12))
    for j, w in zip(g, words):
        col = YEL8 if w.lower() in KEYW else WHITE
        f = fontc(size * pop) if j == cur else fn; cx = x + d.textlength(w, font=fn) / 2
        d.text((cx + 4, 912), w, font=f, fill=(10, 10, 14), anchor="mm")          # ombre
        d.text((cx, 906), w, font=f, fill=col, anchor="mm", stroke_width=2, stroke_fill=(10, 10, 14))
        x += d.textlength(w, font=fn) + sp

GAGS = {}
CONFETTI = {11: "additionner"}

# ---------------- écran de fin (bleu nuit) ----------------
def end_screen(tt):
    a = tt - (TOTAL - END)
    im = Image.new("RGB", (W, H), NIGHT); d = ImageDraw.Draw(im)
    for y in range(H):   # dégradé indigo → prune, comme le haut du ciel
        u = y / H; d.line([(0, y), (W, y)], fill=tuple(int(NIGHT[i] + (SKY_M[i] - NIGHT[i]) * u) for i in range(3)))
    rnd = random.Random(9)
    for j in range(40):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H); r = 2 + (j % 3)
        if (j + int(tt * 4)) % 5: d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 200, 170))
    ax, ay, R = 360, 250, 90   # avatar
    sc = min(1, a / 0.25)
    d.ellipse([ax - R * sc, ay - R * sc, ax + R * sc, ay + R * sc], fill=MUSTARD, outline=WHITE, width=6)
    if sc >= 1: S_.head(d, ax, ay - 8, 0.42, "joie", tt)
    d.text((ax, ay + 130), "MR SECK", font=fontc(52), fill=WHITE, anchor="mm")
    S_.set_outfit("costume")
    lay = Image.new("RGBA", (420, 520), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    S_.draw(ld, 210, 30, 0.55, "joie", "salut", tt)
    im.paste(lay, (360 - 210, 430), lay)
    p = 1 + 0.06 * math.sin(tt * 8); bw, bh = 200 * p, 50 * p; by = 1060
    d.rounded_rectangle([360 - bw, by - bh, 360 + bw, by + bh], int(bh), fill=RED8, outline=WHITE, width=5)
    d.text((325, by), "ENVOIE ÇA", font=fontc(48 * p), fill=WHITE, anchor="mm")
    d.polygon([(468, by - 18), (498, by), (468, by + 18)], fill=WHITE); d.line([(438, by), (472, by)], fill=WHITE, width=8)
    d.text((360, 1180), "Contenu éducatif. Les règles changent selon la commune :", font=font(17), fill=(200, 206, 222), anchor="mm")
    d.text((360, 1208), "renseigne-toi auprès de ta mairie ou de ton CCAS, et de ta CAF / MSA.", font=font(17), fill=(200, 206, 222), anchor="mm")
    sfx("sting", TOTAL - END, key="sting"); sfx("whoosh", TOTAL - END, key="end_wh")
    pass   # barre de progression retirée (demande du 05/12/2026)
    return im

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
    return im
    a = min(1, lt / 0.3) * 0.55 * (1 - ease((lt - at(7, "recette") - 0.5) / 0.4))
    mask = Image.new("L", (W, H), int(255 * a)); md = ImageDraw.Draw(mask)
    md.ellipse([SAMI_X - 150, GROUND - 330, SAMI_X + 150, GROUND + 30], fill=0)
    dark = Image.new("RGB", (W, H), (10, 10, 20))
    return Image.composite(dark, im, mask)

MENTIONS = ["Contenu éducatif. Les règles changent selon la commune :", "renseigne-toi à ta mairie, ton CCAS, ta CAF ou ta MSA."]

def frame(tt):
    global NOW
    NOW = tt; wo = woff(tt)
    im = street8(tt, wo); d = ImageDraw.Draw(im)
    endc = False   # plus de carte de fin : la vidéo se termine sur « abonne-toi »
    k = NS - 1 if endc else pos(tt); lt = tt - STARTS[k]
    if endc: sfx("sting", TOTAL - END, key="sting")
    elif k == 0:   # HOOK SONORE : impact + caisse + sifflet qui monte
        sfx("boom", 0.0, key="hook"); sfx("hit", 0.0, key="hook2"); sfx("slide_down", 0.05, key="hook3"); sfx("ding", 0.45, key="hook4")
    else: sfx("swoosh", STARTS[k], key=("wh", k))
    if walking(tt):
        step = int(tt * 3.2); sfx("step", step / 3.2, key=("pas", step))
    speed_lines(d, tt)
    for j in (k - 1, k):
        if 0 <= j < NS: prop(j, d, PX + WEND[j] - wo, tt - STARTS[j], tt)
    for lay, (px_, py_) in PASTE: im.paste(lay, (int(px_), int(py_)), lay)
    PASTE.clear(); d = ImageDraw.Draw(im)
    if k == 2 and not endc: sfx("riser", STARTS[3] - 1.3, key="riser3")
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
    street_life(d, tt)
    kz, (shx, shy) = bubbles(d, k, lt, sx, sy) if not endc else (0.0, (0, 0))
    if not endc:
        if k in CONFETTI:
            a0 = at(k, CONFETTI[k]); X.confetti(d, lt - a0)
            if lt >= a0: sfx("sparkle", STARTS[k] + a0 + 0.05, key=("conf", k))
        if k in GAGS:
            txt, frac = GAGS[k]; a = lt - frac * dur(k)
            if a >= 0: sfx("boing", STARTS[k] + frac * dur(k), key=("gag", k)); X.note(im, txt, a, y=1225)
        caption(d, k, lt)
    if k == NS - 1 and lt >= at(k, "Envoie"):   # mentions sur le dernier plan : la vidéo finit sur l'appel à l'action
        for j_, m_ in enumerate(MENTIONS):
            d.text((360, 1190 + 34 * j_), m_, font=ST.font(20), fill=(230, 230, 236), anchor="mm", stroke_width=2, stroke_fill=(20, 20, 26))
    # HOOK VISUEL : zoom choc + secousse dès la 1re image, pluie de pièces
    if tt < 0.5:
        kz = max(kz, 0.2 * (1 - ease(tt / 0.5)))
        r_ = random.Random(int(tt * 100)); shx, shy = r_.randint(-10, 10), r_.randint(-10, 10)
    if k > 0 and lt < 0.25: kz = max(kz, 0.03 * (1 - lt / 0.25))   # petit « punch » à chaque nouveau plan
    z = 1.0 + kz + 0.006 * max(0.0, 1 - ((tt * 100 / 60) % 1) * 4)
    if z > 1.001 or shx or shy:
        cw, ch = W / z, H / z
        cx = min(max(W / 2 + shx, cw / 2), W - cw / 2); cy = min(max(H / 2 + shy, ch / 2), H - ch / 2)
        im = im.resize((W, H), Image.BILINEAR, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
    d = ImageDraw.Draw(im)   # barre de progression (rétention), au-dessus du zoom
    pass   # barre de progression retirée (demande du 05/12/2026)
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
    if PREVIEW:   # aperçu : image + effets sonores, sans voix
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", tmp, "-i", sfxwav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-shortest", out], check=True)
        os.remove(tmp); os.remove(sfxwav); print(f"{out} — APERÇU sans voix — {TOTAL:.1f} s"); return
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
