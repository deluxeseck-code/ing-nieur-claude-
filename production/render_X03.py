"""Vidéo casino avec SAMI, version « rue qui défile » (04/12/2026).

Même script et mêmes voix que render_X02 (audio_X02, aucun crédit ElevenLabs).
Mise en scène : SAMI marche sur un trottoir, la rue défile, des étiquettes apparaissent dans le ciel
sur les mots-clés et les sous-titres s'écrivent sur la route.
On reprend la mécanique de la vidéo de référence, pas son personnage, son nom, son logo ni sa couleur de ciel.
Tout est dessiné par code (aucune IA, D-001). Voix ElevenLabs (D-002).
Usage : python3 render_X03.py SORTIE.mp4
"""
import math, os, random, subprocess, sys, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import render_X02 as X
import sami as S_
import fx

W, H, FPS, font = X.W, X.H, X.FPS, X.font
INK, GOLD, RED, GREEN, WHITE, DGOLD = X.INK, X.GOLD, X.RED, X.GREEN, X.WHITE, X.DGOLD
CLIPS, STARTS, TOTAL, END, HOLD = X.CLIPS, X.STARTS, X.TOTAL, X.END, X.HOLD
at, sfx = X.at, X.sfx
END = 1.4; TOTAL = X.TOTAL - X.END + END; X.END, X.TOTAL = END, TOTAL   # pas de carte résumé (D-012)
SKY_T, SKY_B = (120, 200, 245), (200, 236, 252)
GROUND, CURB, ROAD, DASH = 790, 812, (52, 56, 66), (235, 235, 225)
SAMI_X, PX = 200, 500                 # SAMI à gauche, accessoire du plan à droite
SCROLL, WALK_SPEED = 0.9, 250         # durée du défilement entre deux plans, vitesse dans le labyrinthe
NS = len(CLIPS)

def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def dur(k): return CLIPS[k]["dur"] + X.GAP + HOLD.get(k, 0)

# ---------------- défilement du monde ----------------
def woff(tt):
    tot = 0.0
    for j in range(NS):
        if tt < STARTS[j]: break
        lt = tt - STARTS[j]
        if j > 0: tot += 720 * ease(lt / SCROLL)
        if j == 4: tot += WALK_SPEED * max(0.0, min(lt, dur(4) - 0.4) - SCROLL)
    return tot
WEND = [woff(STARTS[k] + SCROLL - 1e-4) if k else 0.0 for k in range(NS)]
def walking(tt):
    k = X.pos(tt); lt = tt - STARTS[k]
    return (k > 0 and lt < SCROLL) or (k == 4 and lt < dur(4) - 0.4)

# ---------------- décor ----------------
_SKY = None
def sky():
    global _SKY
    if _SKY is None:
        g = np.linspace(0, 1, GROUND)[:, None, None]
        a = np.array(SKY_T, np.float32) * (1 - g) + np.array(SKY_B, np.float32) * g
        im = Image.new("RGB", (W, H), ROAD); im.paste(Image.fromarray(np.repeat(a, W, 1).astype(np.uint8)), (0, 0))
        _SKY = im
    return _SKY.copy()

def cloud(d, x, y, s):
    for dx, dy, r in ((0, 0, 34), (40, -16, 40), (84, 0, 32), (40, 10, 34)):
        d.ellipse([x + dx * s - r * s, y + dy * s - r * s, x + dx * s + r * s, y + dy * s + r * s], fill=WHITE, outline=INK, width=3)
    for dx, dy, r in ((0, 0, 31), (40, -16, 37), (84, 0, 29), (40, 10, 31)):
        d.ellipse([x + dx * s - r * s, y + dy * s - r * s, x + dx * s + r * s, y + dy * s + r * s], fill=WHITE)

HOUSE_COLS = [(250, 214, 165), (245, 190, 150), (214, 226, 240), (250, 232, 190), (230, 200, 220)]
def house(d, x, base, w, h, col, roof):
    d.rectangle([x, base - h, x + w, base], fill=col, outline=INK, width=3)
    d.polygon([(x - 8, base - h), (x + w / 2, base - h - w * 0.45), (x + w + 8, base - h)], fill=roof, outline=INK)
    for wx in (x + w * 0.22, x + w * 0.62):
        d.rectangle([wx, base - h * 0.7, wx + w * 0.18, base - h * 0.45], fill=(170, 215, 245), outline=INK, width=2)
    d.rectangle([x + w * 0.42, base - h * 0.38, x + w * 0.58, base], fill=(150, 98, 64), outline=INK, width=2)

def street(tt, wo):
    im = sky(); d = ImageDraw.Draw(im)
    rnd = random.Random(3)
    for j in range(7):   # nuages qui dérivent (et défilent un peu)
        x0 = rnd.uniform(0, 1100); y = rnd.uniform(130, 560); s = rnd.uniform(0.6, 1.0)
        x = (x0 - 8 * tt - 0.15 * wo) % 1100 - 180
        cloud(d, x, y, s)
    # silhouettes de ville au loin (parallaxe lente)
    rnd = random.Random(5); xo = -(0.25 * wo) % 960
    for rep in (-1, 0, 1, 2):
        x = rep * 960 - xo; r2 = random.Random(5)
        while x < rep * 960 - xo + 960:
            w_ = r2.randint(50, 110); h_ = r2.randint(70, 190)
            d.rectangle([x, GROUND - 40 - h_, x + w_, GROUND], fill=(150, 196, 226))
            x += w_ + r2.randint(0, 12)
    # maisons (parallaxe moyenne)
    xo = -(0.6 * wo) % 1080
    for rep in (-1, 0, 1):
        r2 = random.Random(8); x = rep * 1080 - xo
        while x < rep * 1080 - xo + 1080:
            w_ = r2.randint(90, 140); h_ = r2.randint(70, 110); c = r2.choice(HOUSE_COLS)
            if -200 < x < W + 50: house(d, x, GROUND, w_, h_, c, r2.choice([(214, 90, 70), (120, 90, 80), (90, 110, 150)]))
            if r2.random() < 0.5:
                tx = x + w_ + 14
                if -60 < tx < W + 60:
                    d.line([(tx, GROUND), (tx, GROUND - 46)], fill=(120, 80, 50), width=5)
                    d.ellipse([tx - 24, GROUND - 92, tx + 24, GROUND - 40], fill=(120, 190, 100), outline=INK, width=3)
            x += w_ + r2.randint(30, 60)
    # trottoir + bordure
    d.rectangle([0, GROUND, W, CURB], fill=(206, 206, 200)); d.line([(0, GROUND), (W, GROUND)], fill=INK, width=3)
    d.rectangle([0, CURB, W, CURB + 10], fill=(150, 150, 148)); d.line([(0, CURB + 10), (W, CURB + 10)], fill=INK, width=2)
    for x in range(int(-(wo % 90)), W + 90, 90): d.line([(x, GROUND), (x, CURB)], fill=(170, 170, 165), width=2)
    # pointillés de la route
    yd = 1010
    for x in range(int(-(wo % 120)), W + 120, 120): d.rectangle([x, yd, x + 64, yd + 10], fill=DASH)
    return im

# ---------------- étiquettes autocollantes ----------------
_STK = {}
STYLES = {"ink": ((24, 24, 32), WHITE, WHITE), "white": (WHITE, INK, INK), "red": (RED, WHITE, INK), "green": ((36, 150, 80), WHITE, INK),
          "gold": ((255, 200, 60), INK, INK), "navy": ((36, 52, 92), WHITE, INK)}
def sticker_img(txt, style, size):
    key = (txt, style, size)
    if key not in _STK:
        bg, fg, ol = STYLES[style]; f = font(size); lines = txt.split("\n")
        tw = max(int(f.getlength(l)) for l in lines); lh = int(size * 1.2)
        w, h = tw + int(size * 0.9), lh * len(lines) + int(size * 0.5)
        im = Image.new("RGBA", (w + 12, h + 12), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([6, 6, w + 6, h + 6], int(size * 0.3), fill=(0, 0, 0, 0), outline=None)
        d.rounded_rectangle([8, 10, w + 10, h + 10], int(size * 0.3), fill=(0, 0, 0, 90))   # ombre
        d.rounded_rectangle([4, 4, w + 4, h + 4], int(size * 0.3), fill=bg, outline=ol, width=3)
        for j, l in enumerate(lines): d.text((4 + w / 2, 4 + int(size * 0.25) + lh * j + lh / 2), l, font=f, fill=fg, anchor="mm")
        _STK[key] = im
    return _STK[key]

def sticker(im, txt, cx, cy, a, style="white", size=34, rot=-3):
    """Étiquette qui apparaît (pop) à l'âge a ≥ 0."""
    if a < 0: return
    sc = 0.2 + 0.95 * ease(a / 0.16) - 0.15 * ease((a - 0.16) / 0.12) if a < 0.28 else 1.0
    s = sticker_img(txt, style, size)
    s = s.resize((max(1, int(s.width * sc)), max(1, int(s.height * sc))), Image.BICUBIC).rotate(rot, expand=True, resample=Image.BICUBIC)
    im.paste(s, (int(cx - s.width / 2), int(cy - s.height / 2)), s)

def stk(im, k, lt, frag, txt, cx, cy, style="white", size=34, rot=-3, snd="pop", delay=0.0, until=None):
    a0 = at(k, frag, -99) if isinstance(frag, str) else frag
    if a0 < -50: return
    a0 += delay
    if until is not None and lt >= at(k, until, 999): return
    if lt >= a0:
        sfx(snd, STARTS[k] + a0, key=("stk", k, txt))
        sticker(im, txt, cx, cy, lt - a0, style, size, rot)

# ---------------- SAMI ----------------
def sami(d, x, tt, k, talk, pose="neutre", s=0.5):
    e, a = X.key_state(k, tt) if k >= 0 else (None, None)
    wk = walking(tt)
    y = GROUND - 400 * s
    if wk: y -= abs(int(6 * math.sin(tt * 2 * math.pi * 1.6)))
    elif a is not None and a < 0.35: y -= int(36 * s * math.sin(math.pi * a / 0.35))
    else: y += int(3 * math.sin(tt * (7 if talk else 3)))
    d.ellipse([x - 60 * s * 2, GROUND - 8, x + 60 * s * 2, GROUND + 8], fill=(160, 160, 156))
    X.SAMI_POS[:] = [x, int(y), s]; X.SAMI_ON[0] = True
    S_.draw(d, x, int(y), s, e or X._EXPR.get(k, "joie"), "neutre" if wk else pose, tt, talk=talk and (a is None or a > 0.35),
            walk=(tt * 1.6) if wk else None)

# ---------------- accessoires sur le trottoir (coordonnées du monde) ----------------
def street_clock(d, x, lt, tt):
    a_h = at(0, "horloge"); a_b = a_h + 0.7
    d.rectangle([x - 8, GROUND - 230, x + 8, GROUND], fill=(60, 64, 74), outline=INK, width=2)
    d.rectangle([x - 30, GROUND - 12, x + 30, GROUND], fill=(60, 64, 74), outline=INK, width=2)
    if lt < a_b: X.clock_icon(d, x, GROUND - 290, 70, tt, 1 + 25 * ease((lt - a_h) / 0.6) if lt > a_h else 1)
    else:
        sfx("shatter", STARTS[0] + a_b, key="x1"); X.shards(d, x, GROUND - 290, lt - a_b)
        d.ellipse([x - 70, GROUND - 360, x + 70, GROUND - 220], outline=(60, 64, 74), width=6)

def facade(d, x, lt, tt, title="CASINO", door=True):
    x0, x1, top = x - 170, x + 170, GROUND - 330
    d.rectangle([x0, top, x1, GROUND], fill=(250, 226, 180), outline=INK, width=4)
    for c in range(x0 + 30, x1 - 20, 56): d.rectangle([c, top + 60, c + 22, GROUND], fill=(236, 206, 160))
    d.polygon([(x0 - 22, top + 6), (x, top - 80), (x1 + 22, top + 6)], fill=RED, outline=INK)
    d.rounded_rectangle([x - 120, top - 46, x + 120, top + 8], 12, fill=(20, 20, 28), outline=GOLD, width=4)
    lit = int(tt * 6) % 2
    d.text((x, top - 19), title, font=font(36), fill=GOLD if lit else (255, 240, 180), anchor="mm")
    for j in range(9):   # ampoules
        bx = x - 160 + j * 40; on = (j + int(tt * 8)) % 3 == 0
        d.ellipse([bx - 6, top + 14, bx + 6, top + 26], fill=(255, 214, 90) if on else (200, 190, 160), outline=INK)
    if door:
        op = ease((lt - 1.0) / 0.8)
        d.rectangle([x - 60, GROUND - 160, x + 60, GROUND], fill=(255, 210, 120) if op > 0.3 else (30, 30, 36), outline=INK, width=3)
        d.rectangle([x - 60, GROUND - 160, x - 60 + int(60 * (1 - op)), GROUND], fill=(30, 30, 36), outline=INK, width=2)
        d.rectangle([x + 60 - int(60 * (1 - op)), GROUND - 160, x + 60, GROUND], fill=(30, 30, 36), outline=INK, width=2)
        if lt > 1.0: sfx("click", STARTS[2] + 1.0, key="door")

def wall_window(d, x, lt, tt):
    d.rectangle([x - 170, GROUND - 300, x + 170, GROUND], fill=(150, 40, 50), outline=INK, width=4)
    for j in range(4): d.line([(x - 170, GROUND - 300 + 75 * j), (x + 170, GROUND - 300 + 75 * j)], fill=(120, 30, 40), width=2)
    a_f = at(3, "fenêtre")
    X.window_icon(d, x - 75, GROUND - 200, 55, int(lt * 4) % 2 == 0)
    X.window_icon(d, x + 75, GROUND - 200, 55, int(lt * 4) % 2 == 1)
    if lt >= a_f:
        sfx("stamp", STARTS[3] + a_f, key="x2")
        X.stamp_x(d, x - 75, GROUND - 200, 45, (lt - a_f) / 0.2); X.stamp_x(d, x + 75, GROUND - 200, 45, (lt - a_f) / 0.2)
    X.machine(d, x, GROUND - 58, 0.36, tt)

def maze(d, x, lt, tt, wo):
    """Plan 4 : des machines défilent le long du trottoir, les toilettes arrivent tout au fond."""
    n = 0
    for i in range(40):
        mx = x + 150 * i
        if mx < SAMI_X: n += 1
        if -80 < mx < W + 80 and mx < x + WALK_SPEED * (dur(4) - 0.4 - SCROLL) - 120:
            X.machine(d, mx, GROUND - 70, 0.42, tt + i * 0.37)
    wx = x + WALK_SPEED * (dur(4) - 0.4 - SCROLL) + 110
    if -100 < wx < W + 100:
        d.rectangle([wx - 6, GROUND - 210, wx + 6, GROUND], fill=(80, 84, 94), outline=INK, width=2)
        d.rounded_rectangle([wx - 60, GROUND - 270, wx + 60, GROUND - 200], 12, fill=(90, 160, 240), outline=INK, width=4)
        d.text((wx, GROUND - 235), "WC", font=font(38), fill=WHITE, anchor="mm")
    return n

def cashier(d, x, lt, tt):
    d.rectangle([x - 150, GROUND - 260, x + 150, GROUND], fill=(240, 220, 170), outline=INK, width=4)
    d.rectangle([x - 120, GROUND - 230, x + 120, GROUND - 120], fill=(180, 220, 245), outline=INK, width=3)
    for c in range(x - 110, x + 120, 30): d.line([(c, GROUND - 230), (c, GROUND - 120)], fill=INK, width=2)
    d.rounded_rectangle([x - 110, GROUND - 300, x + 110, GROUND - 250], 10, fill=(36, 52, 92), outline=INK, width=3)
    d.text((x, GROUND - 275), "CAISSE · JETONS", font=font(24), fill=WHITE, anchor="mm")
    d.rectangle([x - 150, GROUND - 120, x + 150, GROUND - 100], fill=(150, 98, 64), outline=INK, width=2)
    for j in range(5): X.chip(d, x - 80 + j * 40, GROUND - 130, 16, [RED, (40, 90, 200), GREEN, (30, 30, 34), RED][j])

def table(d, x, lt, tt, rot=0.0, ball=None):
    d.rectangle([x - 160, GROUND - 120, x - 140, GROUND], fill=(120, 74, 44), outline=INK, width=2)
    d.rectangle([x + 140, GROUND - 120, x + 160, GROUND], fill=(120, 74, 44), outline=INK, width=2)
    d.rounded_rectangle([x - 190, GROUND - 150, x + 190, GROUND - 110], 14, fill=(30, 110, 60), outline=INK, width=4)
    X.roulette(d, x, GROUND - 175, 46, rot, ball)

def balance(d, x, lt, tt, k):
    tilt = 0.25 * ease((lt - at(k, "avantage")) / 0.6)
    cx, cy = x, GROUND - 250
    d.line([(cx, cy), (cx, GROUND - 10)], fill=DGOLD, width=10); d.polygon([(cx - 60, GROUND), (cx + 60, GROUND), (cx, GROUND - 40)], fill=DGOLD, outline=INK)
    lx, ly = cx - 140 * math.cos(tilt), cy - 140 * math.sin(tilt); rx, ry = cx + 140 * math.cos(tilt), cy + 140 * math.sin(tilt)
    d.line([(lx, ly), (rx, ry)], fill=DGOLD, width=9)
    for px, py, lab in ((lx, ly, "TOI"), (rx, ry, "CASINO")):
        d.line([(px, py), (px - 45, py + 70)], fill=DGOLD, width=3); d.line([(px, py), (px + 45, py + 70)], fill=DGOLD, width=3)
        d.chord([px - 60, py + 46, px + 60, py + 100], 0, 180, fill=(120, 74, 44), outline=INK, width=3)
        d.text((px, py + 122), lab, font=font(24), fill=INK, anchor="mm", stroke_width=3, stroke_fill=WHITE)

def big_phone(d, x, lt, tt):
    S = 0.62
    d.rounded_rectangle([x - 150 * S, GROUND - 540 * S, x + 150 * S, GROUND], int(34 * S), fill=(30, 30, 40), outline=INK, width=5)
    d.rectangle([x - 132 * S, GROUND - 505 * S, x + 132 * S, GROUND - 35 * S], fill=(36, 20, 60))
    X.machine(d, x, GROUND - 230 * S, 0.5, tt, spin=True)
    if lt >= at(10, "pièces"):
        for j in range(4):
            cx = x - 60 + j * 40; cy = GROUND - 60 - int(12 * abs(math.sin(tt * 5 + j)))
            d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=GOLD, outline=INK, width=2)

def supermarket(d, x, lt, tt):
    x0, x1, top = x - 180, x + 180, GROUND - 300
    d.rectangle([x0, top, x1, GROUND], fill=(235, 240, 245), outline=INK, width=4)
    d.rectangle([x0, top, x1, top + 54], fill=(40, 140, 80), outline=INK, width=4)
    d.text((x, top + 27), "SUPERMARCHÉ", font=font(30), fill=WHITE, anchor="mm")
    d.rectangle([x0 + 24, top + 80, x1 - 24, GROUND - 20], fill=(190, 225, 245), outline=INK, width=3)
    for j in range(4):   # rayons vus à travers la vitrine
        d.rectangle([x0 + 40 + j * 74, top + 110, x0 + 90 + j * 74, GROUND - 30], fill=(200, 200, 215), outline=INK, width=2)
    q = 1 + 0.12 * math.sin(tt * 6)
    bx, by = x1 - 70, top + 120
    d.ellipse([bx - 34 * q, by - 14 * q, bx + 34 * q, by + 14 * q], fill=(220, 160, 80), outline=INK, width=3)
    for j in range(3): d.line([(bx - 18 + j * 16, by - 8), (bx - 10 + j * 16, by + 8)], fill=(170, 110, 50), width=3)

def prop(k, d, x, lt, tt, wo):
    if x < -500 or x > W + 500: return
    x = int(x)
    if k == 0: street_clock(d, x, lt, tt)
    elif k == 1:
        d.rectangle([x - 6, GROUND - 120, x + 6, GROUND], fill=(80, 84, 94))
        d.rounded_rectangle([x - 90, GROUND - 170, x + 90, GROUND - 110], 12, fill=WHITE, outline=INK, width=4)
        d.text((x, GROUND - 140), "CASINO →", font=font(30), fill=RED, anchor="mm")
    elif k == 2: facade(d, x, lt, tt)
    elif k == 3: wall_window(d, x, lt, tt)
    elif k == 4: return maze(d, x - PX + SAMI_X + 260, lt, tt, wo)
    elif k == 5: cashier(d, x, lt, tt)
    elif k == 6:
        dd = dur(6); st = max(0.0, lt); st = min(st, dd)
        rot = 720 * (st - st ** 2 / (2 * dd)); ball = -9 * (st - st ** 2 / (2 * dd))
        if st > dd - 0.6: ball = math.radians(rot + 0.5 * 360 / 37)
        table(d, x, lt, tt, rot, ball)
    elif k == 7: table(d, x, lt, tt, 0, None)
    elif k == 8: balance(d, x, lt, tt, 8)
    elif k == 9:
        d.rectangle([x - 6, GROUND - 120, x + 6, GROUND], fill=(80, 84, 94))
        d.rounded_rectangle([x - 100, GROUND - 170, x + 100, GROUND - 110], 12, fill=(36, 52, 92), outline=INK, width=4)
        d.text((x, GROUND - 140), "SIMULATION", font=font(26), fill=WHITE, anchor="mm")
    elif k == 10: big_phone(d, x, lt, tt)
    elif k == 11:
        d.rectangle([x - 60, GROUND - 140, x + 60, GROUND], fill=(150, 98, 64), outline=INK, width=3)
        d.rectangle([x - 70, GROUND - 160, x + 70, GROUND - 140], fill=(120, 74, 44), outline=INK, width=3)
        d.rectangle([x - 40, GROUND - 230, x + 40, GROUND - 160], fill=RED, outline=INK, width=3)
        d.text((x, GROUND - 195), "€", font=font(44), fill=WHITE, anchor="mm")
    elif k == 12: supermarket(d, x, lt, tt)

# ---------------- éléments du ciel, par plan ----------------
def sky_items(k, im, d, dx, lt, tt):
    c = lambda x: x + dx
    if k == 0:
        stk(im, 0, lt, "casino", "CASINO", c(470), 300, "red", 40, -4, "pop")
        sticker(im, "POURQUOI JAMAIS\nD'HORLOGE ?", c(370), 430, lt + 0.35, "red", 40, -3)   # accroche dès la 1re image (D-012)
    elif k == 1:
        X.roulette(d, c(520), 330, 110, tt * 40, None)
        if lt >= at(1, "case"):
            sfx("ding", STARTS[1] + at(1, "case"), key="loop_ding")
            q = 1 + 0.15 * math.sin(tt * 10)
            d.ellipse([c(520) - 44 * q, 330 - 44 * q, c(520) + 44 * q, 330 + 44 * q], fill=WHITE, outline=RED, width=7)
            d.text((c(520), 330), "?", font=font(int(66 * q)), fill=RED, anchor="mm")
        stk(im, 1, lt, 0.0, "RESTE JUSQU'AU BOUT", c(250), 190, "gold", 30, 4, "pop")
        stk(im, 1, lt, "seule", "LA SEULE CASE", c(220), 330, "red", 34, -5, "sparkle")
        stk(im, 1, lt, "gagner", "QUI FAIT GAGNER\nLE CASINO", c(260), 470, "white", 30, 3, "pop")
        stk(im, 1, lt, "chaque", "À CHAQUE FOIS.", c(520), 540, "green", 32, -3, "hit")
    elif k == 2:
        stk(im, 2, lt, "ensemble", "ON ENTRE", c(230), 260, "white", 34, -4)
        stk(im, 2, lt, "euros", "100 €", c(480), 340, "green", 56, 5, "coin")
        stk(im, 2, lt, "compteurs", "SURVEILLE\nTES COMPTEURS", c(300), 470, "ink", 30, -3)
    elif k == 3:
        stk(im, 3, lt, 0.05, "RÈGLE N° 1", c(170), 150, "red", 34, -5, "stamp")
        stk(im, 3, lt, "oublier", "OUBLIER L'HEURE", c(440), 230, "ink", 38, 3, "pop")
        stk(im, 3, lt, "Quatorze", "14 H ?", c(190), 330, "white", 40, -6)
        stk(im, 3, lt, "trois", "3 H ?", c(520), 330, "white", 40, 5)
        stk(im, 3, lt, "plus", "+ DE TEMPS = + DE JEU", c(420), 420, "gold", 34, -2, "coin")
    elif k == 4:
        stk(im, 4, lt, 0.05, "RÈGLE N° 2", c(170), 150, "red", 34, -5, "stamp")
        stk(im, 4, lt, "labyrinthe", "LE LABYRINTHE", c(450), 230, "ink", 38, 3, "boing")
        stk(im, 4, lt, "toilettes", "JUSTE LES TOILETTES…", c(380), 360, "white", 32, -3)
    elif k == 5:
        stk(im, 5, lt, 0.05, "RÈGLE N° 3", c(170), 150, "red", 34, -5, "stamp")
        stk(im, 5, lt, "jetons", "LES JETONS", c(460), 230, "ink", 38, 3, "coin")
        a_b, a_j = at(5, "billet"), at(5, "jeton")
        if lt >= a_b:
            X.bill(d, c(190), 330, 0.7); stk(im, 5, lt, "billet", "AÏE", c(190), 405, "red", 34, -6, "hit", 0.4)
        if lt >= a_j:
            X.chip(d, c(520), 330, 50 + 3 * math.sin(tt * 8)); stk(im, 5, lt, "jeton", "bof", c(520), 405, "white", 34, 6, "pop", 0.4)
        stk(im, 5, lt, "même", "= LE MÊME ARGENT", c(330), 455, "gold", 38, -2, "hit")
    elif k == 6:
        dd = dur(6); st = min(max(0.0, lt), dd)
        rot = 720 * (st - st ** 2 / (2 * dd)); ball = -9 * (st - st ** 2 / (2 * dd))
        if st > dd - 0.6: ball = math.radians(rot + 0.5 * 360 / 37)
        X.roulette(d, c(420), 340, 135, rot, ball)
        if int(lt * 30 * (0.2 + max(0, 1 - st / dd))) != int((lt - 1 / 30) * 30 * (0.2 + max(0, 1 - st / dd))): sfx("tick")
        stk(im, 6, lt, 0.1, "FAITES VOS JEUX…", c(260), 150, "gold", 32, -4, "pop", until="Rien")
        stk(im, 6, lt, "Rien", "RIEN NE VA PLUS !", c(400), 540, "red", 38, 3, "hit")
        stk(im, 6, lt, dd - 0.6, "ZÉRO : LE CASINO GAGNE", c(360), 150, "green", 32, -2, "cash")
    elif k == 7:
        a37, aR, aP = at(7, "trente"), at(7, "rouge"), at(7, "perds")
        hl = "red" if aR <= lt < aP else ("zero" if lt >= aP else None)
        X.roulette(d, c(480), 300, 110, 0, None, hl)
        stk(im, 7, lt, "secret", "LE VRAI SECRET", c(220), 150, "ink", 32, -4, "sparkle")
        stk(im, 7, lt, "trente", "37 CASES", c(190), 300, "white", 40, -5, "tick")
        stk(im, 7, lt, "rouge", "GAGNÉ : 18", c(200), 440, "green", 36, 4)
        stk(im, 7, lt, "perds", "PERDU : 19", c(500), 490, "red", 36, -4, "hit")
    elif k == 8:
        stk(im, 8, lt, "zéro", "LA CASE PROMISE :\nLE ZÉRO", c(300), 190, "green", 34, -3, "sparkle")
        stk(im, 8, lt, "Une", "1 CASE SUR 37", c(200), 330, "white", 36, 4)
        stk(im, 8, lt, "deux", "≈ 2,7 %", c(510), 340, "gold", 70, -5, "cash")
        stk(im, 8, lt, "avantage", "POUR LE CASINO", c(470), 450, "ink", 30, 3)
    elif k == 9:
        a_t = 0.3
        x0, x1, y0, y1 = c(70), c(650), 220, 600
        if lt >= a_t:
            sfx("whoosh", STARTS[9] + a_t, key="simpanel")
            d.rounded_rectangle([x0 - 14, y0 - 60, x1 + 14, y1 + 70], 18, fill=(20, 20, 30), outline=INK, width=4)
            d.text(((x0 + x1) / 2, y0 - 30), "SIMULATION : 1 000 MISES DE 1 € SUR LE ROUGE", font=font(20), fill=WHITE, anchor="mm")
            lo, hi = min(min(X.SIM), -40), max(max(X.SIM), 20)
            Y = lambda v: y1 - (v - lo) / (hi - lo) * (y1 - y0)
            d.line([(x0, Y(0)), (x1, Y(0))], fill=(120, 120, 140), width=2)
            p = ease((lt - a_t) / 5.0); n = max(2, int(1000 * p))
            d.line([(x0 + j / 1000 * (x1 - x0), Y(X.SIM[j])) for j in range(0, n + 1, 4)], fill=(255, 110, 110), width=4)
            d.line([(x0, Y(0)), (x0 + n / 1000 * (x1 - x0), Y(-n / 37))], fill=GOLD, width=3)
            d.text((x0, y1 + 16), "— une partie simulée", font=font(20), fill=(255, 140, 140))
            d.text((x0, y1 + 40), "— moyenne attendue : −1/37 par mise", font=font(20), fill=GOLD)
            if p > 0.98: stk(im, 9, lt, a_t + 4.9, f"RÉSULTAT : {X.SIM_END:+d} €".replace("-", "−"), c(360), 680, "red", 32, -3, "hit")
        stk(im, 9, lt, "temps", "IL A LE TEMPS", c(470), 120, "gold", 32, 4, "sparkle")
    elif k == 10:
        stk(im, 10, lt, "poche", "DANS TA POCHE", c(250), 230, "red", 36, -4, "hit")
        if lt >= at(10, "notifications"):
            for j, txt in enumerate(("BONUS x2 !", "REVIENS JOUER !", "DERNIÈRE CHANCE !")):
                stk(im, 10, lt, "notifications", "🔔 " * 0 + txt, c(470 - j * 40), 340 + j * 85, "white", 30, (-1) ** j * 3, "ding", j * 0.35)
    elif k == 11:
        stk(im, 11, lt, 0.05, "MES 3 RÉFLEXES", c(360), 180, "navy", 38, -3, "pop")
        for j, (frag, txt) in enumerate((("limite", "✓ LIMITE D'ARGENT + DE TEMPS"), ("Traduis", "✓ JETON = VRAIS EUROS"), ("souviens", "✓ LA MAISON GAGNE"))):
            stk(im, 11, lt, frag, txt, c(360 + (-1) ** j * 30), 300 + j * 110, ["white", "white", "green"][j], 30, (-1) ** j * 3, "pop")
    elif k == 12:
        stk(im, 12, lt, 0.05, "PROCHAINE VIDÉO", c(250), 190, "red", 32, -4)
        stk(im, 12, lt, "pain", "POURQUOI LE PAIN\nEST TOUT AU FOND ?", c(380), 330, "white", 34, 3, "pop")
        a = at(12, "Abonne")
        if lt >= a:
            sfx("click", STARTS[12] + a + 0.4, key="sub")
            s = 1 + 0.07 * math.sin(tt * 6)
            sticker(im, "ABONNE-TOI", c(380), 500, lt - a, "red", int(44 * s), -2)

# ---------------- compteurs (autocollants du haut) ----------------
def counters(im, tt, k, lt):
    if k < 3: tm = "20:00"
    elif k == 3 and lt < at(3, "Pas"): tm = f"{20 + int(lt * 2) % 4:02d}:{int(lt * 37) % 60:02d}"
    else: tm = "??:??" if int(tt * 3) % 4 else "  :  "
    money = 100
    if k >= 5 and (k > 5 or lt > at(5, "jeton")): money = 80
    if k >= 8 and (k > 8 or lt > at(8, "zéro")): money = 70
    if k >= 9 and (k > 9 or lt > at(9, "bas")): money = 64
    if k >= 2 or k < 0:
        sticker(im, f"TON TEMPS  {tm}", 190, 62, 9, "ink", 24, 2)
        sticker(im, f"TON ARGENT  {money} €", 530, 62, 9, "green" if money >= 100 else "red", 24, -2)
    return money

# ---------------- sous-titres sur la route ----------------
KEYW = {"horloge", "d'horloge", "jamais", "case", "100", "euros", "oublier", "l'heure", "labyrinthe", "toilettes", "jetons", "jeton",
        "même", "argent", "maths", "trente-sept", "dix-neuf", "zéro", "casino", "virgule", "pour", "cent", "bas", "temps", "poche",
        "limite", "vrais", "maison", "pain", "fond", "abonne-toi"}
def caption(d, k, lt):
    ws = CLIPS[k]["words"]; cur = None
    for j, (w, a, b) in enumerate(ws):
        if lt >= a - 0.02: cur = j
    if cur is None or lt > ws[-1][2] + 0.4: return
    g = next(g for g in X.groups(ws) if cur in g); words = [ws[j][0].rstrip(".,:;…").upper() for j in g]
    size = 56
    while d.textlength(" ".join(words), font=font(size)) > W - 60: size -= 2
    sp = d.textlength(" ", font=font(size)) * 1.7; fn = font(size)
    tw = sum(d.textlength(w, font=fn) for w in words) + sp * (len(words) - 1); x = (W - tw) / 2
    pop = 1 + 0.07 * (1 - ease((lt - ws[cur][1]) / 0.12))
    for j, w in zip(g, words):
        key = w.lower().strip("?!«» ")
        col = (255, 80, 70) if key in KEYW else WHITE
        f = font(int(size * pop)) if j == cur else fn
        d.text((x + d.textlength(w, font=fn) / 2, 905), w, font=f, fill=col, anchor="mm", stroke_width=3, stroke_fill=(20, 20, 26))
        x += d.textlength(w, font=fn) + sp

# ---------------- carte de fin ----------------
def end_card(im, d, tt, wo):
    k = tt - (TOTAL - END)
    dx = 720 * (1 - ease(k / SCROLL))
    sticker(im, "CE QU'IL FAUT RETENIR", 360 + dx, 170, k - 0.6, "navy", 34, -2)
    for j, (txt, st) in enumerate((("Pas d'horloge, labyrinthe, jetons :\ntout est fait pour te faire rester.", "white"),
                                   ("Roulette : 1 case sur 37 ≈ 2,7 %\npour le casino, à chaque mise.", "gold"))):
        sticker(im, txt, 360 + dx, 300 + j * 140, k - 0.9 - j * 0.4, st, 26, (-1) ** j * 2)
    if k > 0.9: sfx("pop", TOTAL - END + 0.9, key="end1")
    if k > 1.3: sfx("pop", TOTAL - END + 1.3, key="end2")
    sticker(im, "SAMI · MR SECK", 470, 560, k - 1.5, "red", 40, -3)
    d.text((360, 1120), "Les jeux d'argent peuvent créer une dépendance.", font=font(22), fill=(230, 230, 236), anchor="mm")
    d.text((360, 1156), "Contenu éducatif. Simulation illustrative.", font=font(20), fill=(210, 210, 218), anchor="mm")

# ---------------- image ----------------
LAST = {"money": 100}; DROPS = []
def _hcoin(d, x, y, r, tt):
    w = abs(math.cos(tt * 4)) * r
    d.ellipse([x - w, y - r, x + w, y + r], fill=(255, 200, 40), outline=INK, width=3)
    if w > r * 0.4: d.text((x, y), "€", font=font(int(r * 1.1)), fill=(150, 90, 0), anchor="mm")

def frame(tt):
    X.NOW = tt
    wo = woff(tt)
    im = street(tt, wo); d = ImageDraw.Draw(im)
    endc = False   # plus de carte résumé : fin sur « abonne-toi » (D-012)
    k = NS - 1 if endc else X.pos(tt); lt = tt - STARTS[k]
    X.SHOT, X.SHOT_T0 = (-1, TOTAL - END) if endc else (k, STARTS[k])
    if endc: sfx("sting", TOTAL - END, key="sting")
    elif k == 0: sfx("boom", 0.0, key="hook"); sfx("hit", 0.0, key="hook2"); sfx("cash", 0.08, key="hook3"); sfx("slide_up", 0.18, key="hook4")
    else: sfx("swoosh", STARTS[k], key=("wh", k))
    if not endc and k == 6: sfx("riser", STARTS[6], key="riser")
    if walking(tt):   # bruits de pas
        step = int(tt * 3.2)
        sfx("click", step / 3.2, key=("pas", step))
    # accessoires : plan précédent qui sort, plan courant qui arrive
    for j in (k - 1, k):
        if 0 <= j < NS: prop(j, d, PX + WEND[j] - wo, tt - STARTS[j], tt, wo)
    X.SAMI_ON[0] = False
    role, tk = X.speaking(tt)
    pose = {1: "idee", 3: "explique", 7: "explique", 8: "explique", 11: "carnet", 12: "salut"}.get(k, "neutre")
    if endc: pose = "salut"
    sami(d, SAMI_X, tt, -1 if endc else k, (not endc) and tk and role == "seck", pose)
    # ciel : étiquettes du plan précédent qui sortent, du plan courant qui arrivent
    for j in (k - 1, k):
        if 0 <= j < NS and not endc: sky_items(j, im, d, WEND[j] - wo, tt - STARTS[j], tt)
    if endc:
        sky_items(k, im, d, WEND[k] - wo, tt - STARTS[k], tt); end_card(im, d, tt, wo)
    kz, (shx, shy) = X.key_fx(im, d, k, tt) if not endc else (0.0, (0, 0))
    money = counters(im, tt, -1 if endc else k, lt)
    if money != LAST["money"]:
        sfx("fall"); LAST["money"] = money; DROPS.append(tt)
        for j in range(5): sfx("coin", tt + 0.08 * j)
    for t0 in DROPS:
        a = tt - t0
        if 0 <= a < 1.2:
            rnd = random.Random(int(t0 * 10))
            for j in range(9):
                vx, vy = rnd.uniform(-260, 120), rnd.uniform(-420, -150)
                cx, cy = 560 + vx * a, 75 + vy * a + 900 * a * a; r_ = 14 * (1 - a / 1.6)
                d.ellipse([cx - r_, cy - r_, cx + r_, cy + r_], fill=GOLD, outline=INK, width=2)
                d.text((cx, cy), "€", font=font(int(r_ * 1.3) + 1), fill=INK, anchor="mm")
    if not endc:
        if k in X.CONFETTI and (k != 12 or lt >= at(12, "Abonne")):
            a0 = 0 if k != 12 else at(12, "Abonne"); X.confetti(d, lt - a0 - (SCROLL if k != 12 else 0))
        if k in X.GAGS:
            txt, frac = X.GAGS[k]; a = lt - frac * dur(k)
            if a >= 0: sfx("boing", STARTS[k] + frac * dur(k), key=("gag", k)); X.note(im, txt, a, y=1160)
        caption(d, k, lt)
    if k == NS - 1 and lt >= at(k, "abonne"):   # mentions + signature sur le dernier plan (D-012)
        sfx("sting", TOTAL - END, key="sting")
        sticker(im, "SAMI · MR SECK", 500, 715, tt - (TOTAL - END) + 0.2, "red", 34, -3)
        d.text((360, 1190), "Les jeux d'argent peuvent créer une dépendance.", font=font(21), fill=(230, 230, 236), anchor="mm")
        d.text((360, 1224), 'Contenu éducatif. Simulation illustrative.', font=font(21), fill=(230, 230, 236), anchor="mm")
    # HOOK VISUEL (D-012) : zoom choc + secousse dès la 1re image, pluie de pièces
    if tt < 0.5:
        kz = max(kz, 0.2 * (1 - ease(tt / 0.5)))
        r_ = random.Random(int(tt * 100)); shx, shy = r_.randint(-10, 10), r_.randint(-10, 10)
    if tt < 1.6:
        for j in range(9):
            q = tt / 1.6; cx_ = 60 + j * 78 + 20 * math.sin(j * 3); cy_ = 40 + 50 * (j % 4) + (700 + 90 * (j % 3)) * q
            _hcoin(d, cx_, cy_, 16, tt * 3 + j)
    if k > 0 and lt < 0.25: kz = max(kz, 0.03 * (1 - lt / 0.25))   # petit « punch » à chaque nouveau plan
    # petite caméra : zoom sur les mots-clés et secousse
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
    EV = X.EV
    trk = fx.build_track(EV, TOTAL, music_gain=0.13, bpm=100, ambience_gain=0.06, melody_gain=0.6); sfxwav = out + ".sfx.wav"
    with wave.open(sfxwav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(fx.SR); w.writeframes((np.clip(trk, -1, 1) * 32767).astype("<i2").tobytes())
    files = [os.path.join(X.ADIR, c["file"]) for c in CLIPS]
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
