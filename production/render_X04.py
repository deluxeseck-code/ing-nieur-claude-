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
GAP, END = 0.12, 1.4   # pas de carte résumé (D-012)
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
    return tot
WEND = [woff(STARTS[k] + SCROLL - 1e-4) if k else 0.0 for k in range(NS)]
def walking(tt):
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
    if k == 0:   # gag : il saute pour attraper le cadeau… raté
        aj = lt - (at(0, "mais") - 0.1)
        if 0 <= aj < 0.6:
            jump = int(130 * math.sin(math.pi * aj / 0.6)); sqy += 0.12 * math.sin(math.pi * aj / 0.6)
            sfx("slide_up", STARTS[0] + at(0, "mais") - 0.1, key="jump"); sfx("slide_down", STARTS[0] + at(0, "mais") + 0.25, key="jump2")
    if k == 5:   # gag : la peau de banane du « piège »
        ab = lt - at(5, "piège")
        if 0.25 <= ab < 0.95:
            q = (ab - 0.25) / 0.7; jump = int(110 * math.sin(math.pi * q)); sfx("slide_up", STARTS[5] + at(5, "piège") + 0.25, key="banane")
            if q > 0.85: sfx("boing", STARTS[5] + at(5, "piège") + 0.85, key="banane2")
    if k == 10:  # petite danse de fin
        ad = lt - at(10, "abonne")
        if ad >= 0: jump = int(30 * abs(math.sin(ad * 7))); sqy += 0.05 * math.sin(ad * 14)
    # gestes : il change de pose quand il parle (pas pendant la marche)
    if wk: pz = "neutre"
    elif jump: pz = "panique" if k in (0, 5) else ["salut", "idee", "hanches"][int(tt * 4) % 3]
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
    if k == 2:   # gag : le petit nuage de pluie au-dessus de sa tête, chassé par « Attends »
        a0, a1 = at(2, "rien"), at(2, "Attends")
        if a0 <= lt:
            off = 0 if lt < a1 else int(900 * (lt - a1) ** 2 + 300 * (lt - a1))
            if off < 800:
                if lt >= a1: sfx("whoosh", STARTS[2] + a1, key="nuage")
                cx, cy = x + off, hy - 130
                for dx, dy, r in ((-30, 0, 26), (0, -12, 32), (30, 0, 26)): d.ellipse([cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r], fill=(120, 124, 140), outline=INK, width=2)
                if lt < a1:
                    for j in range(6):
                        rx = cx - 40 + j * 16; ry = cy + 30 + (tt * 300 + j * 23) % 70
                        d.line([(rx, ry), (rx - 3, ry + 10)], fill=(90, 150, 230), width=3)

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

def tumbleweed(d, k, lt, tt):
    if k != 6: return
    a = lt - 0.3
    if 0 <= a < 3.0:
        sfx("wind", STARTS[6] + 0.3, key="vent")
        x = W + 60 - 330 * a; y = GROUND - 30 - abs(int(40 * math.sin(a * 5))); r = 30
        d.ellipse([x - r, y - r, x + r, y + r], outline=(170, 130, 70), width=4)
        for j in range(5):
            ang = -a * 6 + j * 1.25
            d.arc([x - r * 0.7, y - r * 0.7, x + r * 0.7, y + r * 0.7], math.degrees(ang), math.degrees(ang) + 120, fill=(150, 110, 60), width=3)

def banana(d, k, lt):
    if k != 5: return
    a = lt - at(5, "piège")
    if 0 <= a < 2.5:
        x = SAMI_X + max(0, 500 - 1000 * a) + (0 if a < 0.95 else 600 * (a - 0.95)); y = GROUND - 6
        d.chord([x - 26, y - 22, x + 26, y + 14], 180, 360, fill=(250, 220, 60), outline=INK, width=3)
        d.line([(x - 4, y - 18), (x - 16, y - 30)], fill=(250, 220, 60), width=6)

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
        # le cadeau passe au-dessus de SAMI et s'envole
        a = lt - at(0, "prime")
        if a >= 0:
            gx = 640 - 200 * min(1, a / 0.8) if lt < at(0, "mais") else 440 - 50 + 600 * (lt - at(0, "mais"))
            gy = 560 + 20 * math.sin(tt * 6) - (0 if lt < at(0, "mais") else 500 * (lt - at(0, "mais")))
            if gx < W + 100 and gy > -100: gift(d, c(gx), gy, 0.6)
        sticker(im, "PRIME DE NOËL :\nPAS POUR TOI ?", c(380), 440, lt + 0.35, "red", 40, -3)   # accroche dès la 1re image (D-012)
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
    sfx("jingle", TOTAL - END + 0.1, key="jingle_end")
    sticker(im, "SAMI · MR SECK", 470, 690, k - 2.2, "red", 40, -3)
    d.text((360, 1120), "Contenu éducatif. Vérifie tes droits auprès de", font=font(22), fill=(230, 230, 236), anchor="mm")
    d.text((360, 1154), "ta CAF / MSA et de ta mairie.", font=font(22), fill=(230, 230, 236), anchor="mm")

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
    elif k == 0: sfx("boom", 0.0, key="hook"); sfx("hit", 0.0, key="hook2"); sfx("cash", 0.08, key="hook3"); sfx("slide_up", 0.18, key="hook4"); sfx("jingle", 0.15, key="jingle0")
    else: sfx("swoosh", STARTS[k], key=("wh", k))
    if walking(tt):
        step = int(tt * 3.2); sfx("step", step / 3.2, key=("pas", step))
    garland(d, tt); speed_lines(d, tt)
    for j in (k - 1, k):
        if 0 <= j < NS: prop(j, d, PX + WEND[j] - wo, tt - STARTS[j], tt)
    if not endc: tumbleweed(d, k, lt, tt); banana(d, k, lt)
    if k == 7 and not endc and lt >= at(7, "appelle"): sfx("ring", STARTS[7] + at(7, "appelle"), key="ring")
    if k == 3 and not endc: sfx("jingle", STARTS[3] + at(3, "mairies"), key="jingle3")
    dust(d, tt)
    talk = (not endc) and speaking(tt)
    sx, sy = sami(im, d, tt, -1 if endc else k, lt, talk, "salut" if endc else POSE.get(k, "neutre"))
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
        d.text((360, 1190), 'Contenu éducatif. Vérifie tes droits auprès de', font=font(21), fill=(230, 230, 236), anchor="mm")
        d.text((360, 1224), 'ta CAF / MSA et de ta mairie.', font=font(21), fill=(230, 230, 236), anchor="mm")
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
