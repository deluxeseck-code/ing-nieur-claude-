"""Version « storytelling haute rétention » (script EXPLIQUE01_casino_SCRIPT_RETENTION.md), 13 répliques.
EXPLIQUÉ PAR MR SECK n° 1 — « Pourquoi un casino n'a presque jamais d'horloge ? »

Vidéo verticale 720×1280, MR SECK (dauphin en costume, fiche S01E01) présente.
Visuels, effets sonores et musique dessinés/fabriqués par code (aucune IA, D-001). Voix ElevenLabs (D-002).
Usage : python3 render_X01.py SORTIE.mp4
"""
import json, math, os, random, subprocess, sys, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import hires as HR   # rendu natif 1080p (style Crépuscule)
import render_S01E01 as R
import tighten, fx, decor

W, H, FPS, font = 720, 1280, 30, R.font
INK, GOLD, RED, GREEN, WHITE = (24, 24, 32), (255, 209, 102), (214, 40, 40), (40, 160, 90), (255, 255, 255)
GRAY, DGOLD = (214, 216, 222), (222, 140, 0)
SOFTRED, BLUE, BELLY = (255, 110, 110), (59, 130, 196), (168, 212, 240)
HERE = os.path.dirname(os.path.abspath(__file__)); ADIR = os.path.join(HERE, "audio_X02")

tighten.MAXP, tighten.TEMPO = 0.08, 1.09
CLIPS = tighten.tighten(json.load(open(os.path.join(ADIR, "clips.json"))), ADIR)
GAP, END = 0.10, 5.0
HOLD = {6: 1.8, 9: 1.4, 10: 0.6}          # roulette qui tourne, simulation
STARTS, t = [], 0.0
for i, c in enumerate(CLIPS):
    STARTS.append(t); t += c["dur"] + GAP + HOLD.get(i, 0)
TOTAL = t + END

def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def pos(tt):
    for k in range(len(CLIPS) - 1, -1, -1):
        if tt >= STARTS[k]: return k
    return 0
def at(i, frag, default=0.0):
    for w, a, b in CLIPS[i]["words"]:
        if frag.lower() in w.lower(): return a
    return default
def speaking(tt):
    k = pos(tt); lt = tt - STARTS[k]
    return CLIPS[k]["role"], any(a - 0.02 <= lt <= b + 0.02 for _, a, b in CLIPS[k]["words"])

# ---------------- son ----------------
NOW, SHOT, SHOT_T0 = 0.0, 0, 0.0
EV, _K, SEEN = [], set(), {}
def sfx(name, t=None, key=None):
    if key is not None:
        if key in _K: return
        _K.add(key)
    EV.append((name, NOW if t is None else t))
def age(key):
    if key not in SEEN: SEEN[key] = NOW
    return NOW - SEEN[key]

# ---------------- textes ----------------
def big(d, txt, y, col=WHITE, size=56, sound=True):
    a = age(("bg", SHOT, txt)); size = int(size * (1 + 0.2 * (1 - ease(a / 0.3))))
    if a == 0 and sound and NOW - SHOT_T0 > 0.15: sfx("hit" if col in (SOFTRED, RED) else "pop", key=("bg", SHOT, txt))
    while d.textlength(txt, font=font(size)) > W - 120 and size > 18: size -= 2
    col = {WHITE: INK, GOLD: DGOLD, SOFTRED: RED, (120, 230, 140): GREEN}.get(col, col)
    if a < 0.25: sfx("swoosh", key=("sw", SHOT, txt))
    if 0.05 < a < 0.6:
        sfx("sparkle", key=("sp", SHOT, txt)); rnd = random.Random(hash(txt) & 9999); tw = d.textlength(txt, font=font(size))
        for j in range(10):
            ang = rnd.uniform(0, math.tau); r0 = tw / 2 * rnd.uniform(0.6, 1.1); q = (1 - a / 0.6) * rnd.uniform(6, 14)
            px = W / 2 + math.cos(ang) * (r0 + 120 * a); py = y + math.sin(ang) * (40 + 90 * a)
            d.line([(px - q, py), (px + q, py)], fill=DGOLD, width=3); d.line([(px, py - q), (px, py + q)], fill=DGOLD, width=3)
    d.text((W / 2, y), txt, font=font(size), fill=col, anchor="mm", stroke_width=4, stroke_fill=WHITE)

def banner(d, txt, y, bg=RED, size=32):
    a = age(("bn", SHOT, txt)); size = int(size * (1 + 0.25 * (1 - ease(a / 0.18))))
    if a == 0: sfx("whoosh", key=("bn", SHOT, txt))
    while font(size).getlength(txt) > W - 150: size -= 2
    w = font(size).getlength(txt); off = int((1 - ease(a / 0.25)) * -W)
    d.rectangle([(W - w) / 2 - 18 + off, y, (W + w) / 2 + 18 + off, y + size + 18], fill=bg, outline=INK, width=3)
    d.text((W / 2 + off, y + (size + 18) / 2), txt, font=font(size), fill=WHITE, anchor="mm")

def note(im, txt, a, y=1150):
    f = font(26); w = int(ImageDraw.Draw(im).textlength(txt, font=f)) + 44
    n = Image.new("RGBA", (w, 64), (255, 236, 140, 255)); nd = ImageDraw.Draw(n)
    nd.rectangle([0, 0, w - 1, 63], outline=INK, width=3); nd.text((w / 2, 32), txt, font=f, fill=INK, anchor="mm")
    sc = 0.5 + 0.62 * ease(a / 0.18) - 0.12 * ease((a - 0.18) / 0.15)
    n = n.resize((max(1, int(w * sc)), max(1, int(64 * sc)))).rotate(-3 + 2 * math.sin(a * 3), expand=True, resample=Image.BICUBIC)
    im.paste(n, (int(W / 2 - HR.lw(n) / 2), int(y - HR.lh(n) / 2)), n)

# ---------------- MR SECK : dauphin bleu, costume noir, cravate rouge ----------------
def seck(d, x, y, s, talk, tt, pose=None):
    S = lambda v: int(v * s)
    shadow(d, x, y + S(310), S(110))
    bob = int(6 * math.sin(tt * (7 if talk else 3)))
    y += bob
    d.rounded_rectangle([x - S(80), y + S(40), x + S(80), y + S(300)], S(36), fill=(28, 28, 32), outline=INK, width=max(2, S(4)))
    d.polygon([(x - S(34), y + S(44)), (x + S(34), y + S(44)), (x, y + S(150))], fill=(250, 250, 250))
    d.polygon([(x - S(12), y + S(60)), (x + S(12), y + S(60)), (x + S(16), y + S(150)), (x, y + S(170)), (x - S(16), y + S(150))], fill=RED, outline=INK)
    # bras (nageoires dans des manches)
    g = math.sin(tt * 4) if talk else 0
    if pose == "point":   hand = (x - S(210), y + S(20))
    elif pose == "up":    hand = (x - S(150), y - S(90))
    elif pose == "wave":  hand = (x - S(170), y - S(40) + int(S(30) * math.sin(tt * 7)))
    else:                 hand = (x - S(150), y + S(130) - int(S(60) * g))
    for hx, hy, sx in ((hand[0], hand[1], x - S(70)), (x + S(120), y + S(250), x + S(70))):
        d.line([(sx, y + S(90)), (hx, hy)], fill=INK, width=max(4, S(38)))
        d.line([(sx, y + S(90)), (hx, hy)], fill=(28, 28, 32), width=max(2, S(30)))
        d.ellipse([hx - S(20), hy - S(20), hx + S(20), hy + S(20)], fill=BLUE, outline=INK, width=max(1, S(3)))
    # tête de dauphin
    d.polygon([(x + S(10), y - S(110)), (x + S(64), y - S(156)), (x + S(48), y - S(90))], fill=BLUE, outline=INK)
    d.ellipse([x - S(75), y - S(110), x + S(75), y + S(50)], fill=BLUE, outline=INK, width=max(2, S(4)))
    d.ellipse([x - S(122), y - S(18), x - S(30), y + S(36)], fill=BLUE, outline=INK, width=max(2, S(4)))
    d.ellipse([x - S(112), y - S(6), x + S(40), y + S(46)], fill=BELLY)
    blink = (tt % 3.3) < 0.12
    if blink: d.line([(x - S(32), y - S(40)), (x - S(2), y - S(40))], fill=INK, width=max(2, S(5)))
    else:
        d.ellipse([x - S(32), y - S(58), x - S(2), y - S(24)], fill=WHITE, outline=INK, width=max(1, S(3)))
        d.ellipse([x - S(24), y - S(50), x - S(8), y - S(32)], fill=INK)
        d.ellipse([x - S(20), y - S(48), x - S(14), y - S(42)], fill=WHITE)
    d.line([(x - S(40), y - S(74)), (x - S(4), y - S(80))], fill=INK, width=max(2, S(5)))  # sourcil malicieux
    if talk:
        o = S(10 + 12 * abs(math.sin(tt * 13)))
        d.chord([x - S(104), y + S(4), x - S(30), y + S(20) + o], 0, 180, fill=(120, 30, 40), outline=INK, width=max(1, S(3)))
    else:
        d.arc([x - S(104), y - S(12), x - S(24), y + S(30)], 20, 150, fill=INK, width=max(2, S(4)))

PERSO = os.environ.get("SECK", "sami")
if PERSO == "humain":   # essai humain du 04/12/2026 (abandonné)
    import seck_human
    seck = seck_human.draw
elif PERSO == "sami":   # personnage principal SAMI (D-009, D-010)
    import sami as _sami
    _POSE = {"point": "explique", "up": "idee", "wave": "salut", None: "neutre"}
    _EXPR = {0: "choc", 1: "malice", 2: "joie", 3: "malice", 4: "reflexion", 5: "malice", 7: "reflexion", 8: "malice", 9: "reflexion", 10: "choc", 11: "joie", 12: "rire"}
    def seck(d, x, y, s, talk, tt, pose=None):
        s2 = s * 0.95; y2 = y + 310 * s - 400 * s2          # mêmes pieds, même taille que l'ancien personnage
        y2 += int(5 * s * math.sin(tt * (7 if talk else 3)))
        e, a = key_state(SHOT, NOW)
        if a is not None and a < 0.35: y2 -= int(40 * s * math.sin(math.pi * a / 0.35))   # petit saut de réaction
        if s >= 0.3: SAMI_POS[:] = [x, int(y2), s2]; SAMI_ON[0] = True
        _sami.draw(d, x, int(y2), s2, e or _EXPR.get(SHOT, "joie"), _POSE.get(pose, "neutre"), tt, talk=talk and (a is None or a > 0.35))

# ---------------- décors : fond gris épuré ----------------
_GBG = None
KEYS = {
    0: [("jamais", "choc", "!", "hit")],
    1: [("seule", "malice", "?", "sparkle"), ("chaque", "malice", "★", "pop")],
    2: [("ensemble", "joie", "★", "pop"), ("euros", "joie", "€", "coin"), ("compteurs", "malice", "!", "pop")],
    3: [("oublier", "malice", "?", "pop"), ("Impossible", "choc", "!", "hit"), ("joues", "malice", "€", "coin")],
    4: [("labyrinthe", "choc", "?", "boing"), ("toilettes", "rire", "!", "pop"), ("machines", "malice", "€", "cash")],
    5: [("jetons", "malice", "€", "coin"), ("mal", "peur", "!", "pop"), ("même", "choc", "!", "hit")],
    7: [("secret", "malice", "★", "sparkle"), ("trente-sept", "reflexion", "?", "tick"), ("dix-neuf", "choc", "!", "hit")],
    8: [("zéro", "malice", "★", "sparkle"), ("écart", "reflexion", "!", "pop"), ("virgule", "malice", "%", "cash")],
    9: [("parfois", "joie", "€", "coin"), ("bas", "choc", "!", "hit"), ("temps", "malice", "★", "sparkle")],
    10: [("poche", "choc", "!", "hit"), ("notifications", "peur", "!", "ding")],
    11: [("limite", "joie", "✓", "pop"), ("euros", "joie", "✓", "pop"), ("gagne", "malice", "★", "sparkle")],
    12: [("jamais", "malice", "!", "pop"), ("pain", "reflexion", "?", "pop"), ("Abonne", "rire", "♥", "sparkle")],
}
KEYT = {k: [(STARTS[k] + at(k, f, -99), e, ic, sn) for f, e, ic, sn in v if at(k, f, -99) >= 0] for k, v in KEYS.items()}
SAMI_POS = [360, 700, 0.6]; SAMI_ON = [False]
CONFETTI = {3: 0.0, 4: 0.0, 5: 0.0, 11: 0.0, 12: None}
def key_state(k, tt):
    best = (None, None)
    for t0, e, ic, sn in KEYT.get(k, []):
        if tt >= t0: best = (e, tt - t0)
    return best
def key_fx(im, d, k, tt):
    """Icône de réaction au-dessus de SAMI + son ; renvoie (zoom, secousse)."""
    zoom, shake = 0.0, (0, 0)
    for j, (t0, e, ic, sn) in enumerate(KEYT.get(k, [])):
        a = tt - t0
        if a < 0: continue
        sfx(sn, t0, key=("kw", k, j))
        if a < 0.25: zoom = max(zoom, 0.05 * (1 - a / 0.25))
        if sn == "hit" and a < 0.3:
            r = random.Random(int(tt * 100)); shake = (r.randint(-9, 9), r.randint(-9, 9))
        if a < 1.0 and SAMI_ON[0]:
            x, y, sc = SAMI_POS; side = 1 if x + int(120 * sc / 0.6) < W - 70 else -1; bx = x + side * int(120 * sc / 0.6); by = y - int(150 * sc / 0.6) - int(60 * a)
            if sc < 0.4: side = -1 if x > W / 2 else 1; bx = x + side * 80; by = y - 20 - int(30 * a)
            pop = (1 + 0.6 * math.sin(math.pi * min(1, a / 0.2))) if a < 0.2 else 1.0
            r_ = int(40 * pop * max(0.5, sc / 0.6))
            col = RED if ic in ("!",) else (GREEN if ic in ("✓", "€", "%") else DGOLD)
            d.ellipse([bx - r_, by - r_, bx + r_, by + r_], fill=WHITE, outline=col, width=5)
            d.polygon([(bx - r_ * 0.4, by + r_ * 0.8), (bx - r_ * 0.9, by + r_ * 1.4), (bx, by + r_ * 0.95)], fill=WHITE, outline=col)
            d.text((bx, by), ic, font=font(int(r_ * 1.2)), fill=col, anchor="mm")
            for q in range(3):   # traits d'impact
                ang = -2.4 + q * 0.5; rr0, rr1 = r_ + 10, r_ + 10 + 22 * (1 - a)
                d.line([(bx + rr0 * math.cos(ang), by + rr0 * math.sin(ang)), (bx + rr1 * math.cos(ang), by + rr1 * math.sin(ang))], fill=col, width=4)
    return zoom, shake
def confetti(d, a):
    if not 0 <= a < 1.6: return
    rnd = random.Random(12)
    for j in range(40):
        x0 = rnd.uniform(0, W); vy = rnd.uniform(500, 900); vx = rnd.uniform(-120, 120); rot = rnd.uniform(0, 6)
        x = x0 + vx * a; y = -30 + vy * a - 200 * math.sin(min(1, a * 3)) * rnd.uniform(0, 1)
        col = [RED, GREEN, DGOLD, (40, 100, 200)][j % 4]; w_ = 8 + 6 * abs(math.sin(rot + a * 8))
        d.rectangle([x - w_, y - 5, x + w_, y + 5], fill=col)

def gray_bg(tt=0):
    global _GBG
    if _GBG is None:
        a = np.zeros((HR.P(H), HR.P(W), 3), np.float32) + np.array(GRAY, np.float32)
        yy, xx = np.mgrid[0:HR.P(H), 0:HR.P(W)] / HR.S
        r = np.sqrt(((xx - W / 2) / (W * 0.9)) ** 2 + ((yy - H * 0.45) / (H * 0.7)) ** 2)
        a *= (1.06 - 0.16 * np.clip(r, 0, 1))[:, :, None]
        _GBG = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    im = _GBG.copy(); d = ImageDraw.Draw(im)
    for j, (ox, sp) in enumerate(((120, 0.35), (600, -0.3))):   # projecteurs de salle
        a0 = math.pi / 2 + 0.45 * math.sin(tt * sp + j)
        L = 1500; w = 0.13
        d.polygon([(ox, -40), (ox + L * math.cos(a0 - w), -40 + L * math.sin(a0 - w)), (ox + L * math.cos(a0 + w), -40 + L * math.sin(a0 + w))], fill=(222, 224, 230))
    rnd = random.Random(21)
    for j in range(14):
        x0, sp, ph, kind = rnd.uniform(0, W), rnd.uniform(25, 60), rnd.uniform(0, 99), j % 4
        y = (rnd.uniform(0, H) - sp * tt) % (H + 120) - 60; x = x0 + 30 * math.sin(tt * 0.6 + ph)
        c = (198, 200, 208); r = 18 + j % 3 * 8
        if kind == 0: d.text((x, y), "€", font=font(int(r * 2.2)), fill=c, anchor="mm")
        elif kind == 1: d.ellipse([x - r, y - r, x + r, y + r], outline=c, width=5); d.ellipse([x - r / 2, y - r / 2, x + r / 2, y + r / 2], outline=c, width=3)
        elif kind == 2:
            a_ = tt * 0.8 + ph; pts = [(x + r * math.cos(a_ + q * math.pi / 2), y + r * 1.3 * math.sin(a_ + q * math.pi / 2)) for q in range(4)]
            d.polygon(pts, outline=c, width=4)
        else:
            q = r * (0.6 + 0.4 * abs(math.sin(tt * 2 + ph)))
            d.line([(x - q, y), (x + q, y)], fill=c, width=4); d.line([(x, y - q), (x, y + q)], fill=c, width=4)
    return im

def shadow(d, x, y, w):
    d.ellipse([x - w, y - w * 0.16, x + w, y + w * 0.16], fill=(186, 188, 196))

def casino_bg(tt):
    im = gray_bg(tt); d = ImageDraw.Draw(im)
    d.line([(0, 860), (W, 860)], fill=(170, 172, 180), width=4)
    for k, x in enumerate(range(20, W, 140)):
        shadow(d, x + 60, 812, 70); machine(d, x + 60, 700, 0.7, tt + k * 0.37)
    return im

def machine(d, x, y, s, tt, spin=False):
    S = lambda v: int(v * s)
    d.rounded_rectangle([x - S(80), y - S(150), x + S(80), y + S(150)], S(18), fill=(200, 30, 40), outline=INK, width=max(2, S(4)))
    d.rounded_rectangle([x - S(70), y - S(190), x + S(70), y - S(140)], S(14), fill=GOLD, outline=INK, width=max(2, S(3)))
    for j in range(3):
        on = int(tt * 6 + j) % 2 == 0
        d.ellipse([x - S(50) + j * S(40), y - S(178), x - S(30) + j * S(40), y - S(158)], fill=WHITE if on else (230, 150, 40))
    d.rectangle([x - S(62), y - S(100), x + S(62), y - S(20)], fill=WHITE, outline=INK, width=max(1, S(3)))
    syms = "7€$"
    for j in range(3):
        c = syms[(j + int(tt * (14 if spin else 0.5))) % 3]
        d.text((x - S(41) + j * S(41), y - S(60)), c, font=font(max(10, S(40))), fill=RED if c == "7" else GREEN, anchor="mm")
    d.line([(x + S(80), y - S(40)), (x + S(110), y - S(110))], fill=(180, 180, 190), width=max(2, S(8)))
    d.ellipse([x + S(98), y - S(130), x + S(122), y - S(106)], fill=RED, outline=INK, width=max(1, S(2)))

def clock_icon(d, x, y, r, tt, speed=1.0):
    d.ellipse([x - r, y - r, x + r, y + r], fill=(250, 246, 235), outline=INK, width=5)
    for h in range(12):
        a = h * math.tau / 12
        d.line([(x + (r - 12) * math.cos(a), y + (r - 12) * math.sin(a)), (x + (r - 4) * math.cos(a), y + (r - 4) * math.sin(a))], fill=INK, width=3)
    for ln, sp, w in ((r * 0.5, 0.2, 6), (r * 0.75, 2.4, 4)):
        a = tt * sp * speed
        d.line([(x, y), (x + ln * math.sin(a), y - ln * math.cos(a))], fill=INK, width=w)
    d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=RED)

def window_icon(d, x, y, w, sun=True):
    d.rectangle([x - w, y - w, x + w, y + w], fill=(150, 98, 64), outline=INK, width=5)
    d.rectangle([x - w + 12, y - w + 12, x + w - 12, y + w - 12], fill=(140, 200, 250) if sun else (30, 30, 80))
    if sun: d.ellipse([x + 4, y - w + 22, x + 34, y - w + 52], fill=(255, 210, 60))
    else: d.ellipse([x + 4, y - w + 22, x + 30, y - w + 48], fill=(250, 245, 210))
    d.line([(x, y - w + 12), (x, y + w - 12)], fill=(150, 98, 64), width=6); d.line([(x - w + 12, y), (x + w - 12, y)], fill=(150, 98, 64), width=6)

def shards(d, x, y, a):
    rnd = random.Random(9)
    for j in range(16):
        ang = rnd.uniform(0, math.tau); sp = rnd.uniform(250, 600); rot = rnd.uniform(-8, 8)
        px = x + math.cos(ang) * sp * a; py = y + math.sin(ang) * sp * a + 900 * a * a
        s_ = rnd.uniform(14, 30)
        pts = [(px + s_ * math.cos(rot * a + k * 2.1), py + s_ * math.sin(rot * a + k * 2.1)) for k in range(3)]
        d.polygon(pts, fill=(250, 246, 235), outline=INK)

def chips_rain(d, a, n=14):
    rnd = random.Random(4)
    for j in range(n):
        x = rnd.uniform(40, W - 40); y0 = rnd.uniform(-400, 0); sp = rnd.uniform(500, 900)
        y = min(980, y0 + sp * a); col = [RED, (40, 90, 200), GREEN, (30, 30, 34)][j % 4]
        chip(d, x, y, 24, col)

def stamp_x(d, x, y, r, k):
    r = r * (1.6 - 0.6 * ease(k))
    d.line([(x - r, y - r), (x + r, y + r)], fill=RED, width=14); d.line([(x - r, y + r), (x + r, y - r)], fill=RED, width=14)

def chip(d, x, y, r, col=RED):
    d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=INK, width=4)
    for k in range(8):
        a = k * math.tau / 8
        d.rectangle([x + (r - 10) * math.cos(a) - 5, y + (r - 10) * math.sin(a) - 5, x + (r - 10) * math.cos(a) + 5, y + (r - 10) * math.sin(a) + 5], fill=WHITE)
    d.ellipse([x - r * 0.55, y - r * 0.55, x + r * 0.55, y + r * 0.55], outline=WHITE, width=3)

def bill(d, x, y, s=1.0, val="50 €"):
    S = lambda v: int(v * s)
    d.rounded_rectangle([x - S(130), y - S(65), x + S(130), y + S(65)], S(10), fill=(120, 190, 120), outline=INK, width=4)
    d.ellipse([x - S(40), y - S(40), x + S(40), y + S(40)], outline=(60, 120, 70), width=4)
    d.text((x, y), val, font=font(S(40)), fill=(30, 80, 40), anchor="mm")

REDS = {1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36}
ORDER = [0, 32, 15, 19, 4, 21, 2, 25, 17, 34, 6, 27, 13, 36, 11, 30, 8, 23, 10, 5, 24, 16, 33, 1, 20, 14, 31, 9, 22, 18, 29, 7, 28, 12, 35, 3, 26]
def roulette(d, x, y, r, rot, ball=None, highlight=None):
    d.ellipse([x - r - 26, y - r - 26, x + r + 26, y + r + 26], fill=(120, 74, 44), outline=INK, width=5)
    n = 37
    for k, num in enumerate(ORDER):
        a0 = rot + k * 360 / n; a1 = a0 + 360 / n
        col = GREEN if num == 0 else (RED if num in REDS else (30, 30, 34))
        if highlight == "red" and num not in REDS: col = tuple(int(c * 0.35) for c in col)
        if highlight == "zero" and num != 0: col = tuple(int(c * 0.35) for c in col)
        d.pieslice([x - r, y - r, x + r, y + r], a0, a1, fill=col, outline=(220, 200, 150))
    d.ellipse([x - r * 0.62, y - r * 0.62, x + r * 0.62, y + r * 0.62], fill=(150, 96, 56), outline=INK, width=4)
    for k in range(4):
        a = math.radians(rot * 1.0 + k * 90)
        d.line([(x, y), (x + r * 0.5 * math.cos(a), y + r * 0.5 * math.sin(a))], fill=GOLD, width=8)
    d.ellipse([x - 22, y - 22, x + 22, y + 22], fill=GOLD, outline=INK, width=3)
    if ball is not None:
        br = r * 0.82
        d.ellipse([x + br * math.cos(ball) - 11, y + br * math.sin(ball) - 11, x + br * math.cos(ball) + 11, y + br * math.sin(ball) + 11], fill=WHITE, outline=INK, width=2)

def phone(d, x, y, s=1.0):
    S = lambda v: int(v * s)
    d.rounded_rectangle([x - S(150), y - S(270), x + S(150), y + S(270)], S(34), fill=(30, 30, 40), outline=INK, width=5)
    d.rectangle([x - S(132), y - S(236), x + S(132), y + S(236)], fill=(36, 20, 60))

# ---------------- simulation (vraie) : 1 000 mises de 1 € sur le rouge ----------------
_rng = random.Random(2026)
SIM = [0]
for _ in range(1000): SIM.append(SIM[-1] + (1 if _rng.randrange(37) in REDS else -1))
SIM_END = SIM[-1]

# ---------------- compteurs ----------------
def counters(d, tt, k, lt):
    # temps : 20:00 qui avance, puis « ??:?? » une fois l'horloge disparue
    if k < 3: tm = "20:00"
    elif k == 3 and lt < at(3, "Pas"): tm = f"{20 + int(lt * 2) % 4:02d}:{int(lt * 37) % 60:02d}"
    else: tm = "??:??" if int(tt * 3) % 4 else "  :  "
    money = 100
    if k >= 5 and (k > 5 or lt > at(5, "jeton")): money = 80
    if k >= 8 and (k > 8 or lt > at(8, "zéro")): money = 70
    if k >= 9 and (k > 9 or lt > at(9, "bas")): money = 64
    for x0, lab, val, col in ((30, "TON TEMPS", tm, (150, 210, 255)), (370, "TON ARGENT", f"{money} €", GOLD if money >= 100 else SOFTRED)):
        col = {GOLD: DGOLD, SOFTRED: RED, (150, 210, 255): (40, 100, 200)}.get(col, col)
        d.rounded_rectangle([x0, 40, x0 + 320, 100], 22, fill=WHITE, outline=INK, width=3)
        d.text((x0 + 20, 70), lab, font=font(20), fill=(110, 110, 125), anchor="lm")
        d.text((x0 + 300, 70), val, font=font(30), fill=col, anchor="rm")
    return money

GAGS = {4: ("Spoiler : les toilettes sont toujours au fond.", 0.55), 5: ("Le jeton : le déguisement préféré de ton argent.", 0.75),
        6: ("Le zéro : le meilleur ami du casino.", 0.55), 9: ("Le casino ne dort jamais. Ses maths non plus.", 0.75)}
HOOK_COL = {"horloge": RED, "d'horloge": RED, "jamais": RED, "casino": GREEN}

O2N = {0: 0, 1: 2, 2: 3, 3: 4, 4: 5, 5: 6, 6: 7, 7: 8, 8: 10, 9: 11, 10: 12}
N2O = {v: k for k, v in O2N.items()}
SIMSHOT = [False]

def scene_loop(lt, tt):
    """Plan 1 : la boucle ouverte — « la seule case qui fait gagner le casino »."""
    im = gray_bg(tt); d = ImageDraw.Draw(im); talk = speaking(tt) == ("seck", True)
    a_s = at(1, "seule"); a_c = at(1, "case")
    roulette(d, 360, 380, 170, tt * 40, None)
    if lt >= a_c:
        sfx("ding", STARTS[1] + a_c, key="loop_ding")
        q = 1 + 0.15 * math.sin(tt * 10)
        d.ellipse([360 - 60 * q, 380 - 60 * q, 360 + 60 * q, 380 + 60 * q], fill=WHITE, outline=RED, width=8)
        d.text((360, 380), "?", font=font(int(90 * q)), fill=RED, anchor="mm")
    if lt >= a_s: big(d, "LA SEULE CASE", 640, RED, 60)
    if lt >= at(1, "gagner"): big(d, "QUI FAIT GAGNER LE CASINO", 710, INK, 40)
    if lt >= at(1, "chaque"): big(d, "À CHAQUE FOIS.", 780, GREEN, 48)
    if lt < 0.6: big(d, "RESTE JUSQU'AU BOUT", 150, DGOLD, 44)
    seck(d, 600, 900, 0.4, talk, tt, "up" if lt >= a_s else None)
    return im

def scene(k, lt, tt):
    if k == 1: return scene_loop(lt, tt)
    SIMSHOT[0] = (k == 9)
    return scene_old(N2O.get(k, 7), lt, tt)

def scene_old(k, lt, tt):
    """Renvoie l'image du plan k (avant caméra et habillage)."""
    talk = speaking(tt) == ("seck", True)
    ws = CLIPS[O2N[k]]["words"]
    if k == 0:   # accroche : la question s'écrit mot par mot
        im = gray_bg(tt); d = ImageDraw.Draw(im)
        shown = [w for w, a, b in ws if lt >= a - 0.05]
        for j, (w, a, b) in enumerate(ws):
            if lt >= a - 0.05: sfx("type", STARTS[O2N[0]] + a - 0.05, key=("ty", j))
        lines, cur = [], ""
        for w in shown:
            if len(cur + " " + w) > 18: lines.append(cur); cur = w
            else: cur = (cur + " " + w).strip()
        lines.append(cur)
        y = 210
        for ln in lines:
            parts = ln.split(" "); f = font(50); tw = sum(d.textlength(p + " ", font=f) for p in parts); x = (W - tw) / 2
            for p in parts:
                key = p.lower().strip("?…,")
                col = HOOK_COL.get(key, INK)
                d.text((x, y), p, font=f, fill=col, anchor="lm"); x += d.textlength(p + " ", font=f)
            y += 66
        if lt >= at(O2N[0], "horloge"):
            a_ni = at(O2N[0], "horloge") + 0.7
            if lt < a_ni: clock_icon(d, 200, 600, int(90 * (1 + 0.3 * (1 - ease((lt - at(O2N[0], "horloge")) / 0.2)))), tt, 6)
            else:
                sfx("shatter", key="x1"); shards(d, 200, 600, lt - a_ni)
        if lt >= at(O2N[0], "fenêtre", 99):
            window_icon(d, 520, 600, 90)
            if lt >= at(O2N[0], "fenêtre", 99) + 0.5: stamp_x(d, 520, 600, 70, (lt - at(O2N[0], "fenêtre", 99) - 0.5) / 0.2); sfx("stamp", key="x2")
        seck(d, 360, 900, 0.8, talk, tt, "up")
        return im
    if k == 1:   # entrée du casino
        im = gray_bg(tt); d = ImageDraw.Draw(im)
        d.rectangle([110, 330, 610, 820], fill=(240, 220, 180), outline=INK, width=5)
        for x in range(150, 600, 70): d.rectangle([x, 380, x + 30, 820], fill=(225, 200, 160))
        d.polygon([(80, 340), (360, 200), (640, 340)], fill=RED, outline=INK)
        d.rounded_rectangle([200, 230, 520, 300], 14, fill=(20, 20, 28), outline=GOLD, width=4)
        lit = int(tt * 6) % 2
        d.text((360, 265), "CASINO", font=font(46), fill=GOLD if lit else (255, 240, 180), anchor="mm")
        open_ = ease((lt - 1.0) / 1.0)
        d.rectangle([300 - int(80 * open_), 600, 360, 820], fill=(30, 30, 36), outline=INK, width=3)
        d.rectangle([360, 600, 420 + int(80 * open_), 820], fill=(30, 30, 36), outline=INK, width=3)
        d.rectangle([300, 600, 420, 820], fill=(255, 210, 120)) if open_ > 0.5 else None
        d.polygon([(250, 820), (470, 820), (520, 900), (200, 900)], fill=RED)
        seck(d, 600 - int(200 * ease(lt / 2.5)), 760, 0.6, talk, tt, "wave" if lt < 1 else None)
        return im
    if k == 2:   # règle 1 : oublier l'heure
        im = casino_bg(tt); d = ImageDraw.Draw(im)
        banner(d, "RÈGLE N° 1 : OUBLIER L'HEURE", 130, RED, 32)
        a_jour = at(O2N[2], "fenêtre"); a_q = at(O2N[2], "Quatorze"); a_plus = at(O2N[2], "plus")
        if lt < a_jour: clock_icon(d, 360, 340, 100, tt, 1 + 20 * ease(lt / max(0.1, a_jour)))
        else:
            ph = int(lt * 4) % 2
            window_icon(d, 220, 340, 80, ph == 0); window_icon(d, 500, 340, 80, ph == 1)
            stamp_x(d, 220, 340, 60, (lt - a_jour) / 0.2); stamp_x(d, 500, 340, 60, (lt - a_jour) / 0.2)
        if lt >= a_q and lt < a_plus: big(d, "14 H ? 3 H ?", 480, WHITE, 60)
        if lt >= a_plus: big(d, "+ DE TEMPS = + DE JEU", 480, GOLD, 52)
        seck(d, 560, 760, 0.55, talk, tt, "point" if lt > a_jour else None)
        return im
    if k == 3:   # règle 2 : le labyrinthe (vu de haut)
        im = gray_bg(tt); d = ImageDraw.Draw(im)
        banner(d, "RÈGLE N° 2 : LE LABYRINTHE", 130, RED, 32)
        d.rectangle([60, 220, 660, 900], fill=(246, 238, 216), outline=INK, width=6)
        walls = [(60, 330, 520, 330), (200, 450, 660, 450), (60, 570, 520, 570), (200, 690, 660, 690), (60, 810, 520, 810)]
        for x0, y0, x1, y1 in walls: d.line([(x0, y0), (x1, y1)], fill=INK, width=8)
        rnd = random.Random(1)
        for row in range(5):
            for c in range(7):
                x = 110 + c * 75 + (row % 2) * 30; y = 280 + row * 120
                if 80 < x < 640: d.rectangle([x - 14, y - 18, x + 14, y + 18], fill=(230, 60, 60) if int(tt * 5 + c + row) % 3 else GOLD, outline=INK, width=2)
        path = [(600, 870), (600, 760), (110, 760), (110, 630), (600, 630), (600, 510), (110, 510), (110, 390), (600, 390), (600, 270)]
        L = [math.dist(path[i], path[i + 1]) for i in range(len(path) - 1)]; tot = sum(L)
        p = ease(lt / max(1.0, CLIPS[O2N[3]]["dur"] - 0.3)) * tot
        pts = [path[0]]; acc = 0
        for i, l in enumerate(L):
            if acc + l <= p: pts.append(path[i + 1]); acc += l
            else:
                f_ = (p - acc) / l; pts.append((path[i][0] + f_ * (path[i + 1][0] - path[i][0]), path[i][1] + f_ * (path[i + 1][1] - path[i][1]))); break
        d.line(pts, fill=RED, width=6, joint="curve")
        hx, hy = pts[-1]; seck(d, hx, hy - 30, 0.18, False, tt)
        d.rounded_rectangle([560, 236, 650, 300], 10, fill=(90, 160, 240), outline=INK, width=3); d.text((605, 268), "WC", font=font(30), fill=WHITE, anchor="mm")
        n_mach = int(36 * p / tot)
        big(d, f"MACHINES CROISÉES : {n_mach}", 945, GOLD, 40, sound=False)
        return im
    if k == 4:   # règle 3 : les jetons
        im = gray_bg(tt); d = ImageDraw.Draw(im)
        banner(d, "RÈGLE N° 3 : LES JETONS", 130, RED, 32)
        a_b, a_j, a_m = at(O2N[4], "billet"), at(O2N[4], "jeton"), at(O2N[4], "même")
        if lt >= a_b:
            bill(d, 190, 380, 0.9)
            pain = ease((lt - a_b) / 0.6)
            d.rectangle([90, 500, 290, 540], outline=WHITE, width=3); d.rectangle([93, 503, 93 + int(194 * 0.95 * pain), 537], fill=SOFTRED)
            d.text((190, 570), "« AÏE »", font=font(32), fill=SOFTRED, anchor="mm", stroke_width=4, stroke_fill=INK)
        if lt >= a_j:
            chips_rain(d, lt - a_j)
            for j in range(4): sfx("coin", STARTS[O2N[4]] + a_j + 0.25 * j, key=("coin", j))
            chip(d, 530, 380, 70 + 4 * math.sin(tt * 8))
            pain = ease((lt - a_j) / 0.6)
            d.rectangle([430, 500, 630, 540], outline=WHITE, width=3); d.rectangle([433, 503, 433 + int(194 * 0.2 * pain), 537], fill=(120, 230, 140))
            d.text((530, 570), "« bof »", font=font(32), fill=(120, 230, 140), anchor="mm", stroke_width=4, stroke_fill=INK)
        if lt >= a_m: big(d, "= LE MÊME ARGENT", 690, GOLD, 56)
        seck(d, 360, 820, 0.55, talk, tt)
        return im
    if k == 5:   # croupier + roulette qui tourne
        im = casino_bg(tt); d = ImageDraw.Draw(im)
        spin_t = lt; dur = CLIPS[O2N[5]]["dur"] + HOLD.get(6, 0)
        speed = max(0.0, 1 - spin_t / dur)
        rot = 720 * (spin_t - spin_t ** 2 / (2 * dur))
        land = math.radians(rot + 0.5 * 360 / 37) + math.pi * 0  # case 0 au départ
        ball = -1.5 * (spin_t - spin_t ** 2 / (2 * dur)) * 6 + 0.0
        if spin_t > dur - 0.6: ball = math.radians(rot + 0.5 * 360 / 37)
        roulette(d, 360, 470, 230, rot, ball)
        if lt < at(O2N[5], "Rien"): big(d, "FAITES VOS JEUX…", 820, GOLD, 50)
        else: big(d, "RIEN NE VA PLUS !", 820, SOFTRED, 56)
        if spin_t > dur - 0.6: big(d, "ZÉRO : LE CASINO GAGNE", 900, (120, 230, 140), 40)
        if int(lt * 30 * (0.2 + speed)) != int((lt - 1 / 30) * 30 * (0.2 + speed)): sfx("tick")
        return im
    if k == 6:   # les maths : 37 cases, 18 contre 19
        im = gray_bg(tt); d = ImageDraw.Draw(im)
        a37, aR, aP = at(O2N[6], "trente"), at(O2N[6], "rouge"), at(O2N[6], "perds")
        hl = "red" if aR <= lt < aP else ("zero" if lt >= aP else None)
        roulette(d, 360, 430, 200, 0, None, hl)
        if lt >= a37: big(d, "37 CASES", 190, WHITE, 56)
        if lt >= aR:
            d.rounded_rectangle([60, 700, 340, 820], 20, fill=(30, 90, 50), outline=INK, width=4); d.text((200, 760), "GAGNÉ : 18", font=font(38), fill=WHITE, anchor="mm")
        if lt >= aP:
            d.rounded_rectangle([380, 700, 660, 820], 20, fill=(130, 30, 30), outline=INK, width=4); d.text((520, 760), "PERDU : 19", font=font(38), fill=WHITE, anchor="mm")
            big(d, "LE ZÉRO EST POUR LE CASINO", 900, GOLD, 40)
        return im
    if k == 7:   # 2,7 % + simulation
        im = gray_bg(tt); d = ImageDraw.Draw(im)
        a_t = 0.3 if SIMSHOT[0] else 99
        if lt < a_t:
            big(d, "1 CASE SUR 37", 260, WHITE, 56)
            if lt >= at(O2N[7], "deux"): big(d, "≈ 2,7 %", 380, GOLD, 110)
            tilt = 0.25 * ease((lt - at(O2N[7], "avantage")) / 0.6)
            cx, cy = 360, 640
            d.line([(cx, cy), (cx, cy + 220)], fill=GOLD, width=10); d.polygon([(cx - 70, cy + 230), (cx + 70, cy + 230), (cx, cy + 190)], fill=GOLD)
            lx, ly = cx - 200 * math.cos(tilt), cy - 200 * math.sin(tilt); rx, ry = cx + 200 * math.cos(tilt), cy + 200 * math.sin(tilt)
            d.line([(lx, ly), (rx, ry)], fill=GOLD, width=10)
            for px, py, lab in ((lx, ly, "TOI"), (rx, ry, "CASINO")):
                d.line([(px, py), (px - 60, py + 90)], fill=GOLD, width=3); d.line([(px, py), (px + 60, py + 90)], fill=GOLD, width=3)
                d.chord([px - 80, py + 60, px + 80, py + 130], 0, 180, fill=(120, 74, 44), outline=INK, width=3)
                d.text((px, py + 160), lab, font=font(30), fill=INK, anchor="mm")
        else:   # simulation : 1 000 mises de 1 €
            banner(d, "SIMULATION : 1 000 MISES DE 1 € SUR LE ROUGE", 150, (36, 52, 92), 26)
            x0, x1, y0, y1 = 70, 650, 280, 860
            d.rectangle([x0, y0, x1, y1], fill=(20, 20, 30), outline=WHITE, width=3)
            lo, hi = min(min(SIM), -40), max(max(SIM), 20)
            Y = lambda v: y1 - (v - lo) / (hi - lo) * (y1 - y0)
            d.line([(x0, Y(0)), (x1, Y(0))], fill=(120, 120, 140), width=2)
            p = ease((lt - a_t) / 5.0); n = max(2, int(1000 * p))
            d.line([(x0 + j / 1000 * (x1 - x0), Y(SIM[j])) for j in range(0, n + 1, 4)], fill=SOFTRED, width=4)
            d.line([(x0, Y(0)), (x0 + n / 1000 * (x1 - x0), Y(-n / 37))], fill=GOLD, width=3)
            d.text((x0, y1 + 16), "— Toi (une partie simulée)", font=font(24), fill=RED)
            d.text((x0, y1 + 48), "— Moyenne attendue : −1/37 par mise", font=font(24), fill=DGOLD)
            if p > 0.98:
                big(d, f"RÉSULTAT : {SIM_END:+d} €  (moyenne ≈ −27 €)".replace("-", "−"), 230, WHITE, 32)
        return im
    if k == 8:   # le casino dans ta poche
        im = gray_bg(tt); d = ImageDraw.Draw(im)
        phone(d, 360, 520, 1.0)
        machine(d, 360, 520, 0.9, tt, spin=True)
        d.text((360, 290), "PAS D'HEURE", font=font(24), fill=(200, 200, 215), anchor="mm")
        if lt >= at(O2N[8], "pièces"):
            for j in range(5):
                cx = 230 + j * 65; cy = 720 - int(20 * abs(math.sin(tt * 5 + j)))
                d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=GOLD, outline=INK, width=3); d.text((cx, cy), "¢", font=font(22), fill=INK, anchor="mm")
        if lt >= at(O2N[8], "notifications"):
            for j, txt in enumerate(("BONUS x2 !", "REVIENS JOUER !", "DERNIÈRE CHANCE !")):
                a0 = at(O2N[8], "notifications") + j * 0.35
                if lt >= a0:
                    sfx("ding", key=("notif", j))
                    y = 260 + j * 90; s = ease((lt - a0) / 0.2)
                    d.rounded_rectangle([90, y, 90 + int(540 * s), y + 70], 18, fill=WHITE, outline=INK, width=3)
                    if s > 0.9:
                        d.ellipse([110, y + 18, 144, y + 52], fill=SOFTRED); d.text((127, y + 35), "!", font=font(26), fill=WHITE, anchor="mm")
                        d.text((170, y + 35), txt, font=font(30), fill=INK, anchor="lm")
        big(d, "LE CASINO DANS TA POCHE", 960, GOLD, 42)
        return im
    if k == 9:   # 3 réflexes
        im = gray_bg(tt); d = ImageDraw.Draw(im)
        banner(d, "MES 3 RÉFLEXES", 140, (36, 52, 92), 36)
        items = [(at(O2N[9], "limite"), "LIMITE D'ARGENT + DE TEMPS"), (at(O2N[9], "Traduis"), "JETON = VRAIS EUROS"), (at(O2N[9], "souviens"), "SUR LA DURÉE, LA MAISON GAGNE")]
        y = 250
        for a, txt in items:
            if lt >= a:
                s = ease((lt - a) / 0.25); sfx("pop", key=("it", txt))
                d.rounded_rectangle([50, y, 50 + int(620 * s), y + 100], 22, fill=WHITE, outline=INK, width=3)
                if s > 0.9:
                    f = font(30)
                    while f.getlength(txt) > 500: f = font(f.size - 2)
                    d.text((150, y + 50), txt, font=f, fill=INK, anchor="lm")
                    d.line([(80, y + 50), (96, y + 66), (124, y + 34)], fill=GREEN, width=8)
            y += 130
        seck(d, 520, 820, 0.5, talk, tt, "point")
        return im
    # k == 10 : prochaine vidéo
    im = gray_bg(tt); d = ImageDraw.Draw(im)
    banner(d, "PROCHAINE VIDÉO", 150, RED, 34)
    for j in range(5):  # rayon de supermarché en perspective
        d.polygon([(60 + j * 20, 300 + j * 40), (300, 520), (300, 560), (60 + j * 20, 380 + j * 40)], fill=(200 - j * 20, 200 - j * 20, 220 - j * 20))
        d.polygon([(660 - j * 20, 300 + j * 40), (420, 520), (420, 560), (660 - j * 20, 380 + j * 40)], fill=(200 - j * 20, 200 - j * 20, 220 - j * 20))
    d.ellipse([320, 500, 400, 540], fill=(220, 160, 80), outline=INK, width=3)
    big(d, "POURQUOI LE PAIN", 680, WHITE, 46); big(d, "EST TOUT AU FOND ?", 740, GOLD, 46)
    if lt >= at(O2N[10], "Abonne"):
        sfx("click", STARTS[O2N[10]] + at(O2N[10], "Abonne") + 0.4, key="sub")
        s = 1 + 0.06 * math.sin(tt * 5)
        d.rounded_rectangle([210, 820, 510, 900], 40, fill=RED, outline=INK, width=4)
        d.text((360, 860), "ABONNE-TOI", font=font(int(36 * s)), fill=WHITE, anchor="mm")
    seck(d, 600, 900, 0.4, talk, tt, "wave")
    return im

def end_card(tt):
    k = tt - (TOTAL - END)
    im = gray_bg(tt); d = ImageDraw.Draw(im)
    d.rounded_rectangle([50, 150, 670, 560], 26, fill=(20, 20, 28), outline=GOLD, width=4)
    d.rectangle([180, 130, 540, 180], fill=(36, 52, 92)); d.text((360, 155), "CE QU'IL FAUT RETENIR", font=font(28), fill=WHITE, anchor="mm")
    lines = ["Pas d'horloge, labyrinthe, jetons :", "tout est fait pour te faire rester.", "Roulette : 1 case sur 37 ≈ 2,7 %", "pour le casino, à chaque mise."]
    for j, ln in enumerate(lines):
        if k >= 0.2 + j * 0.35:
            d.text((360, 230 + j * 80), ln, font=font(32), fill=GOLD if j >= 2 else WHITE, anchor="mm")
    seck(d, 360, 760, 0.55, False, tt, "wave")
    d.text((360, 1120), "SAMI · MR SECK", font=font(46), fill=GOLD, anchor="mm", stroke_width=5, stroke_fill=INK)
    d.text((360, 1175), "Les jeux d'argent peuvent créer une dépendance.", font=font(20), fill=(220, 220, 230), anchor="mm")
    d.text((360, 1210), "Contenu éducatif. Simulation illustrative.", font=font(18), fill=(200, 200, 210), anchor="mm")
    return im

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
    g = next(g for g in groups(ws) if cur in g); words = [ws[j][0].rstrip(".,:;") for j in g]
    size = 52
    while d.textlength(" ".join(words), font=font(size)) > W - 60: size -= 2
    pop = 1 + 0.18 * (1 - ease((lt - ws[cur][1]) / 0.15))
    fonts = [font(int(size * (1.12 * pop if j == cur else 1))) for j in g]; sp = d.textlength(" ", font=font(size))
    tw = sum(d.textlength(w, font=f) for w, f in zip(words, fonts)) + sp * (len(words) - 1); x = (W - tw) / 2
    for j, w, f in zip(g, words, fonts):
        d.text((x, 1080), w, font=f, fill=GOLD if j == cur else WHITE, stroke_width=7, stroke_fill=INK, anchor="ls"); x += d.textlength(w, font=f) + sp

LAST = {"money": 100}; DROPS = []
def frame(tt):
    global NOW, SHOT, SHOT_T0
    NOW = tt
    if tt >= TOTAL - END:
        SHOT, SHOT_T0 = -1, TOTAL - END; sfx("sting", TOTAL - END, key="sting"); return end_card(tt)
    k = pos(tt); lt = tt - STARTS[k]; SHOT, SHOT_T0 = k, STARTS[k]
    if k == 0: sfx("boom", 0.0, key="hook")
    else: sfx("whoosh", max(0, STARTS[k] - 0.12), key=("wh", k))
    if k == 6: sfx("riser", STARTS[6], key="riser")
    SAMI_ON[0] = False
    im = scene(k, lt, tt)
    if not SAMI_ON[0] and k in (7, 8, 9, 10):   # SAMI reste à l'écran, en coin, pour commenter
        role, tk = speaking(tt); seck(ImageDraw.Draw(im), 110 if k == 8 else 640, 800 if k == 10 else 890, 0.32, tk and role == "seck", tt, "point")
    kz, (shx, shy) = key_fx(im, ImageDraw.Draw(im), k, tt)
    dur = CLIPS[k]["dur"] + HOLD.get(k, 0)
    z = 1.0 + 0.06 * min(1.0, lt / dur) + 0.08 * (1 - ease(lt / 0.3)) + kz + 0.008 * max(0.0, 1 - ((tt * 100 / 60) % 1) * 4)
    z = max(z, 1.03); cw, ch = W / z, H / z
    cx = min(max(W / 2 + 8 * math.sin(tt * 0.9) + shx, cw / 2), W - cw / 2); cy = min(max(H / 2 - 40 + shy, ch / 2), H - ch / 2)
    im = im.resize((W, H), Image.BILINEAR, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
    if k > 0 and lt < 0.16:
        p = ease(lt / 0.16); off = int((1 - p) * W * 0.45)
        base = Image.new("RGB", (W, H), (20, 20, 28)); base.paste(im, (off, 0)); im = base
        bd = ImageDraw.Draw(im)
        for j in range(10): bd.line([(0, 80 + j * 120), (off + 60, 80 + j * 120)], fill=WHITE, width=3)
    d = ImageDraw.Draw(im)
    money = counters(d, tt, k, lt)
    if money != LAST["money"]:
        sfx("fall"); LAST["money"] = money; DROPS.append(tt)
        for j in range(5): sfx("coin", tt + 0.08 * j)
    for t0 in DROPS:
        a = tt - t0
        if 0 <= a < 1.2:
            rnd = random.Random(int(t0 * 10))
            for j in range(9):
                vx, vy = rnd.uniform(-260, 120), rnd.uniform(-420, -150)
                cx, cy = 600 + vx * a, 75 + vy * a + 900 * a * a
                r_ = 14 * (1 - a / 1.6)
                d.ellipse([cx - r_, cy - r_, cx + r_, cy + r_], fill=GOLD, outline=INK, width=2)
                d.text((cx, cy), "€", font=font(int(r_ * 1.3) + 1), fill=INK, anchor="mm")
    # guirlande d'ampoules de casino sur les bords + étoiles scintillantes
    for j in range(22):
        for x_ in (10, W - 10):
            y_ = 130 + j * 50; on = (j + int(tt * 8) + (x_ > 100)) % 3 == 0
            d.ellipse([x_ - 6, y_ - 6, x_ + 6, y_ + 6], fill=(255, 214, 90) if on else (200, 196, 180), outline=INK)
    rs = random.Random(int(tt * 4))
    for j in range(4):
        sx, sy = rs.uniform(40, W - 40), rs.uniform(140, 1000); ph = (tt * 4) % 1; q = 10 * math.sin(math.pi * ph)
        d.line([(sx - q, sy), (sx + q, sy)], fill=WHITE, width=3); d.line([(sx, sy - q), (sx, sy + q)], fill=WHITE, width=3)
    if speaking(tt)[0] == "seck" and k not in (0,):
        pass
    if k in CONFETTI and (k != 12 or lt >= at(12, "Abonne")):
        a0 = 0 if k != 12 else at(12, "Abonne"); confetti(d, lt - a0)
        sfx("cash" if k == 11 else "sparkle", STARTS[k] + a0 + 0.05, key=("conf", k))
    if k > 0 and lt < 0.1:   # flash au changement de plan
        fl = Image.new("RGB", (W, H), (255, 255, 255)); im.paste(Image.blend(im, fl, 0.5 * (1 - lt / 0.1))); d = ImageDraw.Draw(im)
    caption(d, k, lt)
    if k in GAGS:
        txt, frac = GAGS[k]; a = lt - frac * dur
        if a >= 0: sfx("boing", key=("gag", k)); note(im, txt, a)
    return im

def main():
    out = sys.argv[1]; tmp = out + ".video.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{HR.P(W)}x{HR.P(H)}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-t", f"{TOTAL:.2f}", tmp], stdin=subprocess.PIPE)
    for f in range(int(TOTAL * FPS)): p.stdin.write(frame(f / FPS).tobytes())
    p.stdin.close(); p.wait()
    trk = fx.build_track(EV, TOTAL, music_gain=0.13, bpm=100, ambience_gain=0.16, melody_gain=0.55); sfxwav = out + ".sfx.wav"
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
    print(f"{out} — {TOTAL:.1f} s — {len(EV)} effets sonores — simulation : {SIM_END:+d} €")

if __name__ == "__main__":
    main()
