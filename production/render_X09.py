"""EXPLIQUÉ PAR SAMI n° 6 — « 3 habitudes d'argent que les gens remarquent direct » (05/12/2026).

Storyboard : episodes/EXPLIQUE06_3_habitudes_STORYBOARD.md. Format « REC · 3 … · PARTIE 1 » repris d'une vidéo
de référence (on garde le format, pas le contenu). Animation 2D flat minimaliste, ambiance nocturne :
personnages capsule, café, bar, galerie, scène à rideaux, mur de briques, bokeh, grain, vignettage.
Tout est dessiné par code (aucune IA, D-001). Voix ElevenLabs Kev (D-002, D-011), dossier audio_X09.
Polices : Montserrat (OFL, fonts/Montserrat-OFL.txt). Pas de barre de progression, pas d'écran de fin.
Usage : python3 render_X09.py SORTIE.mp4
"""
import json, math, os, random, subprocess, sys, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import tighten, fx

W, H, FPS = 720, 1280, 30
HERE = os.path.dirname(os.path.abspath(__file__)); ADIR = os.path.join(HERE, "audio_X09")

# ---------------- palette (D-014 + vert citron du format) ----------------
LIME = (198, 244, 50)
INK = (18, 16, 30); WHITE = (255, 255, 255); SKIN = (246, 240, 228); CHEEK = (255, 150, 170)
RECRED = (236, 52, 52); CORAL = (255, 90, 95); MINT = (32, 178, 150); GOLD = (255, 200, 60)
VIOLET = (170, 90, 255); NAVY = (24, 30, 64); PLUM = (92, 60, 122); AMBER = (255, 176, 80)
BODY = {"red": (232, 72, 72), "blue": (64, 120, 230), "green": (60, 180, 110), "yellow": (250, 200, 50),
        "violet": (150, 90, 220), "pink": (240, 120, 170), "orange": (250, 140, 60), "teal": (40, 170, 170)}

_F = {}
def font(n, w=800):
    n = max(8, int(n)); k = (n, w)
    if k not in _F: _F[k] = ImageFont.truetype(os.path.join(HERE, "fonts", f"montserrat-latin-{w}-normal.woff"), n)
    return _F[k]
def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def back(x):   # pop avec léger dépassement
    x = max(0.0, min(1.0, x)); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

# ---------------- voix et minutage ----------------
tighten.MAXP, tighten.TEMPO = 0.22, 1.0      # ton posé : on garde de petites respirations
CLIPS = tighten.tighten(json.load(open(os.path.join(ADIR, "clips.json"))), ADIR)
for _c in CLIPS: _c["words"] = [w for w in _c["words"] if w[0].strip(".,:;?!…«» ")]
GAP, END = 0.18, 0.7
HOLD = {6: 0.2, 7: 0.7, 10: 0.2}
STARTS, t = [], 0.0
for k, c in enumerate(CLIPS): STARTS.append(t); t += c["dur"] + GAP + HOLD.get(k, 0)
TOTAL = t - GAP + END; NS = len(CLIPS)

def at(k, frag, nth=1):
    n = 0
    for w, a, b in CLIPS[k]["words"]:
        if frag.lower() in w.lower():
            n += 1
            if n == nth: return a
    raise KeyError((k, frag))
def speaking(tt):
    for k in range(NS):
        lt = tt - STARTS[k]
        if any(a - 0.02 <= lt <= b + 0.02 for _, a, b in CLIPS[k]["words"]): return True
    return False

# plans : (réplique, mot de départ, n-ième occurrence, scène, lieu dans le HUD)
PLAN_DEF = [(0, None, 1, "hook", ""), (0, "remarquent", 1, "turn", ""),
            (1, None, 1, "cafe", "LE CAFÉ · 18:20"), (1, "tout", 1, "bill", "LE CAFÉ · 18:20"),
            (2, None, 1, "bar", "LE BAR · 23:00"), (2, "remarque", 2, "calm", "LE BAR · 23:00"),
            (3, None, 1, "card3", "N°3"), (4, None, 1, "anat3a", "N°3"), (4, "dit", 1, "anat3b", "N°3"),
            (4, "Entre", 1, "who3", "N°3 · POUR QUI ?"),
            (5, None, 1, "card2", "N°2"), (6, None, 1, "no", "N°2"), (6, "naturel", 1, "natural", "N°2"),
            (7, None, 1, "stage", "N°1"), (8, None, 1, "reveal", "N°1 · LA RÉVÉLATION"), (8, "Parce", 1, "piggy", "N°1"),
            (9, None, 1, "anat1", "N°1 · ANATOMIE"), (9, "conseille", 1, "months", "N°1 · ANATOMIE"),
            (10, None, 1, "grid", "LE TEST"), (10, "construit", 1, "sprout", "LE TEST"), (10, "Dix", 1, "count", "LE TEST · 10 €/SEMAINE"),
            (11, None, 1, "mystery", "???"), (11, "celle", 1, "glasses", "???"), (11, "Partie", 1, "part2", "PARTIE 2")]
PLANS = []
for k, frag, nth, sc, hud in PLAN_DEF:
    s = STARTS[k] + (at(k, frag, nth) - (0.25 if frag == "construit" else 0.05) if frag else 0.0)
    PLANS.append([max(0.0, s), sc, hud, k])
for j in range(len(PLANS)): PLANS[j].append(PLANS[j + 1][0] if j + 1 < len(PLANS) else TOTAL)
def plan_at(tt):
    for j in range(len(PLANS) - 1, -1, -1):
        if tt >= PLANS[j][0]: return j
    return 0

# ---------------- son ----------------
EV, _K = [], set()
def sfx(name, t, key=None):
    key = key or (name, round(t, 2))
    if key in _K: return
    _K.add(key); EV.append((name, max(0.0, t)))

# ---------------- décors (calculés une fois) ----------------
def vgrad(cols, h=H):
    im = Image.new("RGB", (W, h)); d = ImageDraw.Draw(im); n = len(cols) - 1
    for y in range(h):
        u = y / (h - 1) * n; i = min(n - 1, int(u)); f = u - i
        d.line([(0, y), (W, y)], fill=tuple(int(cols[i][c] + (cols[i + 1][c] - cols[i][c]) * f) for c in range(3)))
    return im
def glow_layer(draw_fn, blur=18, size=(W, H)):
    lay = Image.new("RGBA", size, (0, 0, 0, 0)); draw_fn(ImageDraw.Draw(lay))
    g = lay.filter(ImageFilter.GaussianBlur(blur)); g.alpha_composite(lay); return g

FLOOR = 870
NOW, LT, POP = 0.0, 9.0, True   # temps global, temps dans le plan (mis à jour par frame)
def _cafe():
    im = vgrad([(46, 24, 30), (96, 52, 36), (60, 34, 30)]); d = ImageDraw.Draw(im)
    d.rectangle([0, FLOOR, W, H], fill=(52, 30, 26))
    for x in range(-40, W, 140): d.rectangle([x, FLOOR, x + 70, H], fill=(58, 34, 28))
    d.rounded_rectangle([60, 220, 660, 560], 30, fill=(30, 22, 40))      # grande vitre sur la rue
    for j in range(5): d.line([(60 + j * 150, 220), (60 + j * 150, 560)], fill=(70, 44, 36), width=10)
    g = glow_layer(lambda q: [q.ellipse([x - r, y - r, x + r, y + r], fill=c + (170,)) for x, y, r, c in
                              [(150, 330, 26, AMBER), (300, 420, 34, (255, 120, 90)), (470, 310, 22, AMBER), (580, 460, 30, (255, 220, 140)),
                               (230, 500, 18, (255, 150, 80)), (520, 400, 16, AMBER)]], 14)
    im.paste(g, (0, 0), g); d = ImageDraw.Draw(im)
    for x in (160, 360, 560):   # suspensions
        d.line([(x, 0), (x, 120)], fill=(30, 20, 20), width=3)
        d.polygon([(x - 40, 160), (x + 40, 160), (x + 22, 120), (x - 22, 120)], fill=(40, 30, 30))
    g = glow_layer(lambda q: [q.ellipse([x - 70, 130, x + 70, 230], fill=(255, 190, 110, 150)) for x in (160, 360, 560)], 30)
    im.paste(g, (0, 0), g)
    return im
def _bar():
    im = vgrad([(16, 12, 30), (40, 22, 56), (20, 14, 30)]); d = ImageDraw.Draw(im)
    for row, y in enumerate((260, 400, 540)):
        d.rectangle([40, y, 680, y + 12], fill=(70, 46, 40))
        r = random.Random(row)
        x = 60
        while x < 650:
            c = r.choice([(170, 90, 255), (60, 220, 160), (255, 176, 80), (255, 90, 120), (90, 170, 255)]); bw = r.randint(26, 40); bh = r.randint(70, 110)
            d.rounded_rectangle([x, y - bh, x + bw, y], 8, fill=tuple(int(v * 0.55) for v in c))
            d.rectangle([x + bw / 2 - 5, y - bh - 26, x + bw / 2 + 5, y - bh + 4], fill=tuple(int(v * 0.5) for v in c))
            x += bw + r.randint(8, 18)
    g = glow_layer(lambda q: [q.rectangle([40, y - 120, 680, y], fill=(170, 90, 255, 40)) for y in (260, 400, 540)], 30)
    im.paste(g, (0, 0), g); d = ImageDraw.Draw(im)
    d.rectangle([0, FLOOR - 40, W, FLOOR + 10], fill=(60, 36, 34)); d.rectangle([0, FLOOR + 10, W, H], fill=(26, 18, 26))
    g = glow_layer(lambda q: q.text((560, 150), "BAR", font=font(70), fill=(255, 90, 140, 255), anchor="mm"), 12)
    im.paste(g, (0, 0), g)
    return im
def _bricks():
    im = Image.new("RGB", (W, H), (22, 28, 60)); d = ImageDraw.Draw(im)
    for r in range(0, FLOOR // 44 + 1):
        off = 0 if r % 2 else 50
        for x in range(-100 + off, W, 100):
            sh = random.Random(r * 31 + x).randint(-6, 6)
            d.rectangle([x + 3, r * 44 + 3, x + 97, r * 44 + 41], fill=(30 + sh, 38 + sh, 78 + sh))
    d.rectangle([0, FLOOR, W, H], fill=(16, 18, 36))
    top = Image.new("L", (W, H), 0); ImageDraw.Draw(top).ellipse([60, -300, 660, 700], fill=90)
    top = top.filter(ImageFilter.GaussianBlur(80)); im = Image.composite(Image.new("RGB", (W, H), (120, 110, 200)), im, top)
    return im
def _gallery():
    im = vgrad([(34, 26, 48), (58, 40, 70), (30, 22, 40)]); d = ImageDraw.Draw(im)
    for x, y, w, h, c in ((40, 200, 150, 190, (90, 60, 120)), (540, 230, 140, 170, (60, 90, 120)), (560, 470, 120, 140, (120, 70, 80))):
        d.rectangle([x, y, x + w, y + h], fill=(200, 170, 110)); d.rectangle([x + 12, y + 12, x + w - 12, y + h - 12], fill=c)
    d.rectangle([0, FLOOR, W, H], fill=(28, 22, 34))
    g = glow_layer(lambda q: [q.ellipse([x - 90, 120, x + 90, 240], fill=(255, 220, 160, 70)) for x in (115, 610)], 30)
    im.paste(g, (0, 0), g)
    return im
def _stage():
    im = vgrad([(10, 6, 14), (26, 10, 18), (12, 8, 12)]); d = ImageDraw.Draw(im)
    d.rectangle([0, FLOOR, W, H], fill=(40, 20, 20)); d.rectangle([0, FLOOR, W, FLOOR + 14], fill=(90, 40, 30))
    return im
def curtains(d, op):   # op : 0 fermé → 1 ouvert
    cw = W / 2 * (1 - 0.82 * ease(op))
    for side in (0, 1):
        x0, x1 = (0, cw) if side == 0 else (W - cw, W)
        d.rectangle([x0, 0, x1, FLOOR], fill=(150, 20, 34))
        for x in np.arange(x0, x1, 36): d.line([(x, 0), (x, FLOOR)], fill=(110, 12, 26), width=10)
    d.rectangle([0, 0, W, 70], fill=(120, 14, 28))
    for x in range(0, W, 60): d.pieslice([x, 40, x + 60, 100], 0, 180, fill=(120, 14, 28))
def _night():
    return vgrad([(40, 26, 70), (20, 26, 60), (46, 30, 28)])
BG = {}
def bg(name):
    if name not in BG: BG[name] = {"cafe": _cafe, "bar": _bar, "bricks": _bricks, "gallery": _gallery, "stage": _stage, "night": _night}[name]()
    return BG[name].copy()

# bokeh : petits disques flous qui dérivent
_BOK = {}
def bokeh_sprite(r, col):
    k = (r, col)
    if k not in _BOK:
        s = Image.new("RGBA", (r * 4, r * 4), (0, 0, 0, 0)); ImageDraw.Draw(s).ellipse([r, r, r * 3, r * 3], fill=col + (90,))
        _BOK[k] = s.filter(ImageFilter.GaussianBlur(r / 3))
    return _BOK[k]
def bokeh(im, tt, cols, n=14, seed=1, ymax=820):
    r = random.Random(seed)
    for j in range(n):
        x0, y0, rr, sp = r.uniform(0, W), r.uniform(60, ymax), r.randint(10, 34), r.uniform(4, 14)
        x = (x0 + sp * tt) % (W + 100) - 50; y = y0 + 10 * math.sin(tt * 0.6 + j)
        s = bokeh_sprite(rr, cols[j % len(cols)]); im.paste(s, (int(x - rr * 2), int(y - rr * 2)), s)

# ---- outils d'accroche (hook) : glitch RGB, explosion de pièces, texte qui s'écrase ----
def glitch(im, amt, seed=0):
    a = np.asarray(im).copy(); r = random.Random(seed); s_ = int(amt)
    if s_:
        a[:, s_:, 0] = a[:, :-s_, 0].copy(); a[:, :-s_, 2] = a[:, s_:, 2].copy()
        for _ in range(int(amt / 2) + 2):
            y = r.randrange(0, H - 40); h_ = r.randint(8, 46); off = r.randint(-int(amt * 3), int(amt * 3))
            a[y:y + h_] = np.roll(a[y:y + h_], off, axis=1)
    return Image.fromarray(a)
def coin_burst(d, lt, cx=360, cy=430, n=26, seed=2):
    if lt < 0 or lt > 1.6: return
    r = random.Random(seed)
    for j in range(n):
        ang = r.uniform(0, 2 * math.pi); v = r.uniform(420, 900)
        x = cx + math.cos(ang) * v * lt; y = cy + math.sin(ang) * v * lt + 700 * lt * lt
        rr = r.randint(12, 24) * (1 - lt / 2)
        if -40 < x < W + 40 and y < H: coin(d, x, y, rr)
def slam_text(im, txt, cx, cy, a, size=96, col=LIME, rot=-3):
    """Texte géant qui s'écrase (grand et transparent → taille normale)."""
    if a < 0: return
    f = font(size); tw = f.getlength(txt)
    lay = Image.new("RGBA", (int(tw + 60), int(size * 1.5)), (0, 0, 0, 0)); q = ImageDraw.Draw(lay)
    q.text((lay.width / 2 + 6, lay.height / 2 + 8), txt, font=f, fill=(0, 0, 0, 200), anchor="mm")
    q.text((lay.width / 2, lay.height / 2), txt, font=f, fill=col + (255,), anchor="mm", stroke_width=6, stroke_fill=(10, 8, 16, 255))
    sc = 2.4 - 1.4 * ease(a / 0.12) if a < 0.12 else 1.0 + 0.06 * math.sin(min(1, (a - 0.12) / 0.15) * math.pi)
    lay = lay.rotate(rot, expand=True, resample=Image.BICUBIC)
    lay = lay.resize((max(1, int(lay.width * sc)), max(1, int(lay.height * sc))), Image.BILINEAR)
    if a < 0.12: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * (0.3 + 0.7 * a / 0.12))))
    im.paste(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)), lay)
def red_flash(im, k):
    if k <= 0: return im
    lay = Image.new("RGB", (W, H), RECRED); return Image.blend(im, lay, min(0.45, k))

# grain + vignettage (précalculés)
_yy, _xx = np.mgrid[0:H, 0:W]
VIG = (1 - 0.55 * np.clip(((_xx - W / 2) / (W * 0.75)) ** 2 + ((_yy - H / 2) / (H * 0.68)) ** 2, 0, 1) ** 1.3)[..., None].astype(np.float32)
GRAIN = [np.random.default_rng(s).normal(0, 6, (H, W, 1)).astype(np.float32) for s in range(6)]
def finish(im, tt):
    a = np.asarray(im, np.float32) * VIG + GRAIN[int(tt * 24) % 6]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

# ---------------- personnages capsule ----------------
def person(d, x, feet, h=300, col="blue", eyes="dot", mouth="smile", look=0.0, hair=None, hair_col=(50, 34, 30),
           glasses=False, sweat=False, tilt=0.0, bob=0.0, dark=False):
    """Grosse tête ronde blanc cassé, corps capsule uni, joues roses."""
    c = BODY.get(col, col) if isinstance(col, str) else col
    # animation : apparition en « pop » à chaque coupe, respiration, balancement, clignement des yeux
    ph = (x * 0.013 + h * 0.007) % 6.283
    if POP and LT < 0.6:
        dl = 0.03 + (x / W) * 0.18
        sc = back((LT - dl) / 0.3) if LT < dl + 0.3 else 1.0
        if sc <= 0.03: return x, feet - h * 0.7, h * 0.25
        h *= sc
    br = math.sin(NOW * 2.4 + ph)
    bob += -h * 0.012 * br + 2.5 * math.sin(NOW * 1.7 + ph * 2)
    tilt += 3.5 * math.sin(NOW * 1.3 + ph)
    if eyes in ("dot", "wide", "happy") and (NOW + ph) % 3.4 < 0.13: eyes = "line"
    bw = h * 0.40 * (1 + 0.03 * br); btop = feet - h * 0.58 + bob
    if hair == "long":   # cheveux longs derrière la tête
        r = h * 0.25; hy = btop - r * 0.72 + tilt
        d.rounded_rectangle([x - r * 1.08, hy - r * 0.6, x + r * 1.08, hy + r * 1.35], int(r * 0.6), fill=hair_col)
    d.rounded_rectangle([x - bw / 2, btop, x + bw / 2, feet], int(bw / 2), fill=(10, 10, 14) if dark else c)
    r = h * 0.25; hx, hy = x + tilt * 0.4, btop - r * 0.72 + tilt * 0.2
    d.ellipse([hx - r, hy - r, hx + r, hy + r], fill=(26, 24, 30) if dark else SKIN)
    if hair in ("short", "long", "bob"):
        d.chord([hx - r * 1.02, hy - r * 1.04, hx + r * 1.02, hy + r * 0.5], 180, 360, fill=hair_col)
        if hair == "bob":
            d.rounded_rectangle([hx - r * 1.05, hy - r * 0.3, hx - r * 0.7, hy + r * 0.7], 10, fill=hair_col)
            d.rounded_rectangle([hx + r * 0.7, hy - r * 0.3, hx + r * 1.05, hy + r * 0.7], 10, fill=hair_col)
    elif hair == "tuft":
        d.polygon([(hx - r * 0.3, hy - r * 0.92), (hx, hy - r * 1.35), (hx + r * 0.25, hy - r * 0.9)], fill=hair_col)
    ex, ey, es = r * 0.38, hy - r * 0.05, r * 0.11; lx = look * r * 0.18
    if glasses: eyes = None
    ink = (230, 230, 240) if dark else INK
    for sgn in (-1, 1):
        cx = hx + sgn * ex + lx
        if eyes == "dot": d.ellipse([cx - es, ey - es, cx + es, ey + es], fill=ink)
        elif eyes == "happy": d.arc([cx - es * 1.6, ey - es * 1.2, cx + es * 1.6, ey + es * 1.6], 200, 340, fill=ink, width=max(3, int(es * 0.7)))
        elif eyes == "line": d.line([(cx - es * 1.4, ey), (cx + es * 1.4, ey)], fill=ink, width=max(3, int(es * 0.6)))
        elif eyes == "wide":
            d.ellipse([cx - es * 1.9, ey - es * 1.9, cx + es * 1.9, ey + es * 1.9], fill=WHITE, outline=ink, width=3)
            d.ellipse([cx - es * 0.9, ey - es * 0.9, cx + es * 0.9, ey + es * 0.9], fill=ink)
        elif eyes == "heart": heart(d, cx, ey, es * 2.4, CORAL)
    if not dark:
        for sgn in (-1, 1): d.ellipse([hx + sgn * r * 0.62 - r * 0.16, hy + r * 0.25 - r * 0.09, hx + sgn * r * 0.62 + r * 0.16, hy + r * 0.25 + r * 0.09], fill=CHEEK)
    my = hy + r * 0.42
    if mouth == "smile": d.arc([hx - r * 0.22, my - r * 0.16, hx + r * 0.22, my + r * 0.12], 20, 160, fill=ink, width=max(3, int(r * 0.07)))
    elif mouth == "big": d.chord([hx - r * 0.26, my - r * 0.12, hx + r * 0.26, my + r * 0.24], 0, 180, fill=(120, 30, 40))
    elif mouth == "o": d.ellipse([hx - r * 0.09, my - r * 0.06, hx + r * 0.09, my + r * 0.14], fill=(120, 30, 40))
    elif mouth == "flat": d.line([(hx - r * 0.14, my), (hx + r * 0.14, my)], fill=ink, width=max(3, int(r * 0.07)))
    elif mouth == "smirk": d.arc([hx - r * 0.05, my - r * 0.18, hx + r * 0.3, my + r * 0.08], 20, 120, fill=ink, width=max(3, int(r * 0.07)))
    if glasses:
        gy = ey
        for sgn in (-1, 1): d.rounded_rectangle([hx + sgn * ex - r * 0.3, gy - r * 0.17, hx + sgn * ex + r * 0.3, gy + r * 0.17], int(r * 0.08), fill=(6, 6, 10), outline=(150, 110, 230) if dark else None, width=max(2, int(r * 0.03)))
        d.line([(hx - ex + r * 0.3, gy - r * 0.05), (hx + ex - r * 0.3, gy - r * 0.05)], fill=(6, 6, 10), width=max(3, int(r * 0.06)))
    if sweat:
        sx, sy = hx + r * 0.85, hy - r * 0.35
        d.polygon([(sx, sy - r * 0.2), (sx - r * 0.09, sy), (sx + r * 0.09, sy)], fill=(140, 200, 255)); d.ellipse([sx - r * 0.09, sy - r * 0.07, sx + r * 0.09, sy + r * 0.11], fill=(140, 200, 255))
    return hx, hy, r

def heart(d, x, y, s, col=CORAL):
    s = max(2, s)
    d.ellipse([x - s, y - s * 0.75, x, y + s * 0.25], fill=col); d.ellipse([x, y - s * 0.75, x + s, y + s * 0.25], fill=col)
    d.polygon([(x - s * 0.97, y - s * 0.12), (x + s * 0.97, y - s * 0.12), (x, y + s)], fill=col)
def hearts(d, x, y, lt, n=4, seed=0):
    r = random.Random(seed)
    for j in range(n):
        a = (lt - j * 0.25) % 1.6
        if lt < j * 0.25: continue
        hx = x + r.uniform(-50, 50) + 10 * math.sin(lt * 3 + j); hy = y - a * 120
        heart(d, hx, hy, 14 * (1 - a / 1.6) + 4, (255, 120, 170))

# ---------------- éléments graphiques ----------------
_NEON = {}
def neon_card(im, txt, cx, cy, a, sub=None, col=VIOLET, w=420, h=260):
    if a < 0: return
    k = (txt, sub, col, w, h)
    if k not in _NEON:
        lay = Image.new("RGBA", (w + 120, h + 120), (0, 0, 0, 0)); q = ImageDraw.Draw(lay)
        q.rounded_rectangle([60, 60, 60 + w, 60 + h], 34, fill=(20, 12, 40, 235))
        gl = Image.new("RGBA", lay.size, (0, 0, 0, 0)); g = ImageDraw.Draw(gl)
        g.rounded_rectangle([60, 60, 60 + w, 60 + h], 34, outline=col + (255,), width=10)
        fs = int(h * 0.42)
        while font(fs).getlength(txt) > w - 50: fs -= 2
        g.text((60 + w / 2, 60 + h * (0.42 if sub else 0.5)), txt, font=font(fs), fill=col + (255,), anchor="mm")
        glow = gl.filter(ImageFilter.GaussianBlur(14)); lay.alpha_composite(glow); lay.alpha_composite(glow)
        q2 = ImageDraw.Draw(lay)
        q2.rounded_rectangle([60, 60, 60 + w, 60 + h], 34, outline=(235, 210, 255, 255), width=4)
        q2.text((60 + w / 2, 60 + h * (0.42 if sub else 0.5)), txt, font=font(fs), fill=(250, 240, 255, 255), anchor="mm")
        if sub: q2.text((60 + w / 2, 60 + h * 0.8), sub, font=font(int(h * 0.11)), fill=WHITE + (255,), anchor="mm")
        _NEON[k] = lay
    lay = _NEON[k]; sc = back(a / 0.35) if a < 0.35 else 1.0
    flick = 1.0 if a > 0.5 or int(a * 30) % 3 else 0.55
    phs = (NOW + cx * 0.01) % 4.5
    if 2.0 < phs < 2.07 or 2.13 < phs < 2.2: flick = 0.6          # petit grésillement néon de temps en temps
    if a >= 0.35: sc = 1.0 + 0.015 * math.sin(NOW * 3 + cx * 0.02)
    s = lay.resize((max(1, int(lay.width * sc)), max(1, int(lay.height * sc))), Image.BILINEAR)
    if flick < 1: s.putalpha(s.getchannel("A").point(lambda v: int(v * flick)))
    im.paste(s, (int(cx - s.width / 2), int(cy - s.height / 2)), s)

def tag(im, txt, cx, cy, a, bgc=WHITE, fg=INK, size=26, rot=0, arrow_to=None):
    if a < 0: return
    d = ImageDraw.Draw(im); f = font(size)
    if arrow_to is not None:
        p = ease(a / 0.3); tx, ty = arrow_to
        ex, ey = cx + (tx - cx) * p, cy + (ty - cy) * p
        d.line([(cx, cy), (ex, ey)], fill=(240, 240, 250), width=4)
        if p > 0.95: d.ellipse([tx - 8, ty - 8, tx + 8, ty + 8], fill=(240, 240, 250))
    tw = f.getlength(txt); pw, ph = tw + size * 1.1, size * 1.9
    lay = Image.new("RGBA", (int(pw + 20), int(ph + 20)), (0, 0, 0, 0)); q = ImageDraw.Draw(lay)
    q.rounded_rectangle([10, 10, 10 + pw, 10 + ph], int(ph / 2.4), fill=bgc + (255,))
    q.text((10 + pw / 2, 10 + ph / 2 + 1), txt, font=f, fill=fg + (255,), anchor="mm")
    sc = back(a / 0.25) if a < 0.25 else 1.0
    if a >= 0.25: cy += 4 * math.sin(NOW * 2.2 + cx * 0.05); rot += 1.5 * math.sin(NOW * 1.7 + cx * 0.03)   # étiquette qui flotte
    lay = lay.rotate(rot, expand=True, resample=Image.BICUBIC)
    lay = lay.resize((max(1, int(lay.width * sc)), max(1, int(lay.height * sc))), Image.BILINEAR)
    im.paste(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)), lay)

def ticket(d, x, y, s=1.0, txt="ADDITION", amount="42,60 €", cut=0.0):
    w, h = 120 * s, 170 * s
    if cut <= 0:
        d.rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], fill=(250, 248, 240))
        for j in range(8): d.polygon([(x - w / 2 + j * w / 8, y + h / 2), (x - w / 2 + (j + 0.5) * w / 8, y + h / 2 + 8 * s), (x - w / 2 + (j + 1) * w / 8, y + h / 2)], fill=(250, 248, 240))
        d.text((x, y - h * 0.32), txt, font=font(int(15 * s)), fill=INK, anchor="mm")
        for j in range(3): d.line([(x - w * 0.36, y - h * 0.12 + j * 18 * s), (x + w * 0.36, y - h * 0.12 + j * 18 * s)], fill=(190, 190, 200), width=max(2, int(3 * s)))
        d.text((x, y + h * 0.3), amount, font=font(int(20 * s)), fill=INK, anchor="mm")
    else:
        for j in range(3):
            ox = (j - 1) * (w / 3 + 30 * cut * s)
            d.rectangle([x + ox - w / 6 + 2, y - h / 2, x + ox + w / 6 - 2, y + h / 2], fill=(250, 248, 240))
            d.text((x + ox, y), "14,20", font=font(int(15 * s)), fill=INK, anchor="mm")
def piggy(d, x, y, s=1.0, label="RÉSERVE", col=(255, 150, 180)):
    w, h = 190 * s, 130 * s
    for lx in (-0.3, 0.25): d.rounded_rectangle([x + lx * w - 14 * s, y + h * 0.35, x + lx * w + 14 * s, y + h * 0.62], 6, fill=tuple(v - 40 for v in col))
    d.ellipse([x - w / 2, y - h / 2, x + w / 2, y + h / 2], fill=col)
    d.ellipse([x + w * 0.38, y - h * 0.12, x + w * 0.6, y + h * 0.14], fill=tuple(v - 30 for v in col))
    d.ellipse([x + w * 0.45, y - h * 0.04, x + w * 0.49, y + h * 0.02], fill=INK); d.ellipse([x + w * 0.52, y - h * 0.04, x + w * 0.56, y + h * 0.02], fill=INK)
    d.polygon([(x - w * 0.05, y - h * 0.45), (x + w * 0.1, y - h * 0.75), (x + w * 0.18, y - h * 0.42)], fill=tuple(v - 20 for v in col))
    d.ellipse([x + w * 0.18, y - h * 0.22, x + w * 0.24, y - h * 0.16], fill=INK)
    d.rounded_rectangle([x - w * 0.15, y - h * 0.5, x + w * 0.12, y - h * 0.42], 3, fill=(120, 60, 80))
    if label:
        d.rounded_rectangle([x - w * 0.33, y + h * 0.02, x + w * 0.25, y + h * 0.26], 8, fill=WHITE)
        d.text((x - w * 0.04, y + h * 0.14), label, font=font(int(16 * s)), fill=INK, anchor="mm")
def coin(d, x, y, r=16):
    d.ellipse([x - r, y - r, x + r, y + r], fill=GOLD); d.ellipse([x - r * 0.7, y - r * 0.7, x + r * 0.7, y + r * 0.7], outline=(200, 140, 20), width=3)
    d.text((x, y + 1), "€", font=font(int(r * 1.1)), fill=(170, 110, 10), anchor="mm")
def confetti(d, lt, seed=4, cx=360, top=120):
    r = random.Random(seed)
    for j in range(70):
        x0 = cx + r.uniform(-260, 260); vy = r.uniform(180, 380); ph = r.uniform(0, 6)
        y = top + vy * lt - 40 + 8 * math.sin(lt * 5 + ph)
        if y > FLOOR: continue
        x = x0 + 30 * math.sin(lt * 2 + ph); c = r.choice([LIME, CORAL, GOLD, VIOLET, MINT, (255, 255, 255)])
        a = lt * 8 + ph; w = 7 * abs(math.cos(a)) + 2
        d.rectangle([x - w, y - 4, x + w, y + 4], fill=c)
def cross(d, x, y, s, p, col=RECRED):
    if p <= 0: return
    p = min(1.0, p)
    p1, p2 = min(1, p * 2), max(0, p * 2 - 1)
    d.line([(x - s, y - s), (x - s + 2 * s * p1, y - s + 2 * s * p1)], fill=col, width=12)
    if p2 > 0: d.line([(x + s, y - s), (x + s - 2 * s * p2, y - s + 2 * s * p2)], fill=col, width=12)
def sprout(d, x, y, s, p):
    if p <= 0: return
    hgt = s * 1.6 * ease(p)
    d.line([(x, y + s * 0.6), (x, y + s * 0.6 - hgt)], fill=(80, 200, 90), width=8)
    if p > 0.4:
        q = ease((p - 0.4) / 0.6) * s * 0.7
        d.ellipse([x - q * 1.4, y + s * 0.6 - hgt - q * 0.4, x, y + s * 0.6 - hgt + q * 0.4], fill=(110, 220, 100))
        d.ellipse([x, y + s * 0.6 - hgt - q * 0.6, x + q * 1.4, y + s * 0.6 - hgt + q * 0.2], fill=(110, 220, 100))
def bubble(im, txt, cx, cy, a, size=28, tail="left"):
    if a < 0: return
    d = ImageDraw.Draw(im); f = font(size); tw = f.getlength(txt); w, h = tw + 50, size * 2.1
    sc = back(a / 0.25) if a < 0.25 else 1.0; w *= sc; h *= sc
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], int(h / 2), fill=WHITE)
    tx = cx - w * 0.25 if tail == "left" else cx + w * 0.25
    d.polygon([(tx - 12, cy + h / 2 - 4), (tx + 12, cy + h / 2 - 4), (tx - 18 if tail == "left" else tx + 18, cy + h / 2 + 22)], fill=WHITE)
    if sc >= 0.98: d.text((cx, cy + 1), txt, font=f, fill=INK, anchor="mm")
def spot_layer(cx, top_w, bot_w, alpha):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); q = ImageDraw.Draw(lay)
    q.polygon([(cx - top_w, 0), (cx + top_w, 0), (cx + bot_w, FLOOR + 30), (cx - bot_w, FLOOR + 30)], fill=(255, 240, 200, int(alpha)))
    q.ellipse([cx - bot_w - 20, FLOOR - 10, cx + bot_w + 20, FLOOR + 50], fill=(255, 240, 200, int(alpha * 1.3)))
    return lay.filter(ImageFilter.GaussianBlur(16))
SPOT = None

# ---------------- scènes ----------------
def scene(name, im, lt, dur, tt, s0):
    global SPOT
    d = ImageDraw.Draw(im)
    if name == "hook":
        im.paste((4, 4, 8), [0, 0, W, H])
        if lt > 0.12:
            bokeh(im, tt, [VIOLET, AMBER, (255, 120, 170)], 10, 7)
            neon_card(im, "3", 360, 520, lt - 0.12, None, VIOLET, 300, 340)
        if lt < 0.12: d.rectangle([0, 0, W, H], fill=(255, 255, 255))
        sfx("boom", s0); sfx("hit", s0 + 0.02); sfx("ding", s0 + 0.12); sfx("riser", s0 + 0.3)
    elif name == "turn":
        im.paste(bg("night")); bokeh(im, tt, [VIOLET, AMBER], 12, 3); d = ImageDraw.Draw(im)
        for j, (x, col, hair) in enumerate(((180, "red", "short"), (360, "blue", "tuft"), (540, "green", "long"))):
            turned = lt > 0.25 + j * 0.08
            if turned: sfx("pop", s0 + 0.25 + j * 0.08)
            hx_, hy_, r_ = person(d, x, FLOOR, 330, col, "wide" if turned else "line", "o" if turned else "flat", 0, hair, (60, 40, 30) if j != 2 else (120, 70, 40))
            if not turned: d.ellipse([hx_ - r_, hy_ - r_, hx_ + r_, hy_ + r_], fill=(60, 40, 30) if j != 2 else (120, 70, 40))
        sfx("whoosh", s0)
    elif name in ("cafe", "bill"):
        im.paste(bg("cafe")); bokeh(im, tt, [AMBER, (255, 220, 150)], 10, 5, 600); d = ImageDraw.Draw(im)
        if name == "cafe":
            d.ellipse([160, 790, 560, 850], fill=(40, 24, 20)); d.rectangle([340, 820, 380, FLOOR + 60], fill=(40, 24, 20))
            for j, (x, col, hair, hc) in enumerate(((190, "yellow", "bob", (60, 40, 30)), (360, "blue", "short", (40, 30, 30)), (530, "violet", "long", (30, 24, 30)))):
                person(d, x, FLOOR - 40, 300, col, "dot", "smile", 0.6 if x < 360 else -0.6, hair, hc, bob=2 * math.sin(tt * 2 + j))
            for x in (270, 450):
                d.rounded_rectangle([x - 22, 770, x + 22, 806], 8, fill=WHITE)
                for j in range(2): d.arc([x - 10 + j * 10, 730 + 6 * math.sin(tt * 3 + j), x + 10 + j * 10, 770], 200, 340, fill=(230, 220, 210), width=3)
            d.rectangle([150, 790, 570, 800], fill=(70, 40, 30))
        else:
            arr = ease(lt / 0.35)
            d.ellipse([60, 840, 660, 980], fill=(40, 24, 20))
            ticket(d, 360, 760 - 300 * (1 - arr), 1.3)
            if lt > 0.35: sfx("ding", s0 + 0.35)
            for x, col, ok, hair, hc in ((150, "yellow", False, "bob", (60, 40, 30)), (570, "violet", False, "long", (30, 24, 30))):
                person(d, x, FLOOR + 40, 340, col, "line" if lt > 0.5 else "dot", "flat", 0.8 if x < 360 else -0.8, hair, hc, sweat=lt > 0.6)
            person(d, 360, FLOOR + 380, 520, "blue", "happy" if lt > 0.5 else "dot", "smile", 0, "short", (40, 30, 30))
            if lt > 0.6: hearts(d, 360, 560, lt - 0.6, 5, 2); sfx("sparkle", s0 + 0.6)
    elif name in ("bar", "calm"):
        im.paste(bg("bar")); bokeh(im, tt, [VIOLET, (255, 90, 140), MINT], 10, 9, 600); d = ImageDraw.Draw(im)
        if name == "bar":
            person(d, 250, FLOOR - 30, 340, "red", "happy", "big", 0.4, "short", (30, 20, 20), tilt=8 * math.sin(tt * 4))
            px, py = 330, 600 + 10 * math.sin(tt * 8)
            for j in range(4): d.rounded_rectangle([px + j * 6, py - j * 8, px + 120 + j * 6, py + 56 - j * 8], 6, fill=(110, 190, 120), outline=(60, 120, 70), width=3)
            d.text((px + 78, py - 2), "€€€", font=font(26), fill=(40, 90, 50), anchor="mm")
            tag(im, "LE PLUS CHER", 460, 470, lt - 0.3, GOLD, INK, 26, -6); sfx("pop", s0 + 0.3); sfx("cash", s0 + 0.1)
            person(d, 560, FLOOR - 30, 300, "teal", "dot", "flat", -0.8, "tuft", (40, 30, 30))
        else:
            k = ease((lt - 0.2) / 0.5)
            person(d, 140, FLOOR - 30, 300, "red", "dot", "flat", -0.5, "short", (30, 20, 20), dark=False)
            d.rectangle([0, 0, 0, 0])
            person(d, 360, FLOOR - 30, 340, "blue", "happy", "smile", 0, "short", (40, 30, 30))
            d.rounded_rectangle([420, 660, 456, 720], 6, fill=(200, 230, 255)); d.rectangle([420, 680, 456, 720], fill=(150, 200, 250))
            for x, col, hair, hc in ((560, "pink", "long", (90, 50, 30)), (660, "violet", "bob", (30, 24, 30))):
                person(d, x, FLOOR - 30, 300, col, "heart" if lt > 0.6 else "dot", "smile", -1 + (1 - k) * 0.5, hair, hc)
            if lt > 0.6: hearts(d, 600, 520, lt - 0.6, 6, 3); sfx("sparkle", s0 + 0.6)
            if lt > 0.15: sfx("swoosh", s0 + 0.15)
    elif name in ("card3", "card2"):
        im.paste(bg("bricks")); bokeh(im, tt, [VIOLET], 6, 11); d = ImageDraw.Draw(im)
        n, sub = ("N°3", "PARLER D'ARGENT SANS GÊNE") if name == "card3" else ("N°2", "SAVOIR DIRE NON")
        neon_card(im, n, 360, 470, lt - 0.05, sub, VIOLET, 460, 300)
        sfx("whoosh", s0); sfx("stamp", s0 + 0.1)
    elif name in ("anat3a", "anat3b"):
        im.paste(bg("gallery")); bokeh(im, tt, [AMBER], 6, 12); d = ImageDraw.Draw(im)
        hx, hy, r = person(d, 360, FLOOR, 380, "green", "happy" if name == "anat3b" else "dot", "smile", 0, "short", (40, 30, 30))
        if name == "anat3a":
            tag(im, "DEMANDE LE PRIX", 230, 300, lt - 0.2, WHITE, INK, 26, -3, (hx - 40, hy - 10)); sfx("pop", s0 + 0.2)
            bubble(im, "c'est combien ?", 500, 330, lt - 0.5, 26, "left"); sfx("plop", s0 + 0.5)
            ap = at(4, "partage") - (s0 - STARTS[4])
            tag(im, "ADDITION PARTAGÉE", 500, 470, lt - ap, WHITE, INK, 24, 3, (hx + 70, hy + 140)); sfx("pop", s0 + ap)
            ticket(d, 560, 680, 0.9, cut=ease((lt - ap - 0.3) / 0.4)); sfx("click", s0 + ap + 0.35)
        else:
            tag(im, "DEMANDE LE PRIX", 230, 300, 9, WHITE, INK, 22, -3, (hx - 40, hy - 10))
            tag(im, "ADDITION PARTAGÉE", 500, 470, 9, WHITE, INK, 22, 3, (hx + 70, hy + 140))
            ticket(d, 560, 680, 0.9, cut=1.0)
            bubble(im, "je te rembourse demain", 470, 210, lt - 0.3, 24, "left"); sfx("plop", s0 + 0.3)
            af = at(4, "fait") - (s0 - STARTS[4])
            tag(im, "… ET IL LE FAIT", 470, 300, lt - af, MINT, WHITE, 28, -3); sfx("ding", s0 + af)
    elif name == "who3":
        im.paste(bg("gallery")); bokeh(im, tt, [AMBER], 6, 13); d = ImageDraw.Draw(im)
        tag(im, "POUR QUI ?", 360, 230, lt, LIME, INK, 40)
        items = (("AMIS", 150), ("COUPLE", 360), ("TRAVAIL", 570))
        for j, (lab, x) in enumerate(items):
            a = lt - 0.35 - j * 0.45
            if a < 0: continue
            sfx("pop", s0 + 0.35 + j * 0.45); sc = back(a / 0.3) if a < 0.3 else 1
            d.rounded_rectangle([x - 90 * sc, 420 - 110 * sc, x + 90 * sc, 420 + 110 * sc], 30, fill=(40, 30, 60))
            if sc > 0.9:
                if lab == "AMIS":
                    person(d, x - 35, 470, 150, "orange", "happy", "smile"); person(d, x + 35, 470, 150, "teal", "happy", "smile")
                elif lab == "COUPLE":
                    person(d, x - 35, 470, 150, "pink", "happy", "smile", 0, "long", (90, 50, 30)); person(d, x + 35, 470, 150, "blue", "happy", "smile", 0, "short")
                    heart(d, x, 330, 18, CORAL)
                else:
                    person(d, x, 470, 160, "violet", "dot", "smile", 0, "short")
                    d.rounded_rectangle([x + 30, 420, x + 86, 462], 6, fill=(120, 80, 50)); d.rectangle([x + 48, 410, x + 68, 420], outline=(120, 80, 50), width=4)
                d.text((x, 560), lab, font=font(24), fill=WHITE, anchor="mm")
        person(d, 360, FLOOR + 120, 300, "green", "happy", "smile", 0, "short", (40, 30, 30))
    elif name in ("no", "natural"):
        im.paste(bg("cafe")); bokeh(im, tt, [AMBER], 8, 14, 600); d = ImageDraw.Draw(im)
        hy_ = person(d, 220, FLOOR, 340, "yellow", "happy" if name == "natural" else "wide", "smile" if name == "natural" else "big", 0.6, "bob", (60, 40, 30))
        gx, gy, gr = person(d, 500, FLOOR, 360, "green", "dot", "smile", -0.6, "short", (40, 30, 30))
        if name == "no":
            fx_, fy_ = 330, 560 + 6 * math.sin(tt * 5)
            d.rounded_rectangle([fx_ - 80, fy_ - 60, fx_ + 80, fy_ + 60], 10, fill=(255, 250, 230))
            d.text((fx_, fy_ - 24), "WEEK-END", font=font(22), fill=INK, anchor="mm"); d.text((fx_, fy_ + 14), "400 €", font=font(36), fill=CORAL, anchor="mm")
            bubble(im, "pas ce mois-ci", 520, 330, lt - at(6, "Juste") + (s0 - STARTS[6]) * -1 if False else lt - 1.3, 30, "right"); sfx("plop", s0 + 1.3)
        else:
            tag(im, "NATUREL", 380, 300, lt - 0.1, GOLD, INK, 38, -5); sfx("pop", s0 + 0.1)
            if lt > 0.3:   # flèche courbe vers le personnage vert
                pts = [(380 + 140 * u, 340 + 120 * u - 60 * math.sin(math.pi * u)) for u in np.linspace(0, ease((lt - 0.3) / 0.4), 12)]
                if len(pts) > 1: d.line(pts, fill=GOLD, width=7)
                if lt > 0.7: d.polygon([(gx - 20, gy - gr - 30), (gx + 8, gy - gr - 4), (gx - 30, gy - gr + 2)], fill=GOLD)
            hearts(d, 220, 420, max(0, lt - 0.6), 4, 5)
            p = ease((lt - 0.8) / 1.2)   # jauge CONFIANCE
            d.rounded_rectangle([640, 300, 680, 700], 20, fill=(40, 30, 50)); d.rounded_rectangle([640, 700 - 400 * (0.2 + 0.75 * p), 680, 700], 20, fill=MINT)
            d.text((660, 730), "CONFIANCE", font=font(16), fill=WHITE, anchor="mm")
            if lt > 0.8: sfx("slide_up", s0 + 0.8)
    elif name in ("stage", "reveal", "piggy"):
        im.paste(bg("stage")); d = ImageDraw.Draw(im)
        if name == "stage":
            curtains(d, 0)
            for j in range(int(lt * 14)): sfx("tick", s0 + j / 14)
            d.rectangle([0, 0, W, H], fill=None)
        else:
            if SPOT is None: SPOT = spot_layer(360, 60, 230, 120)
            op = 1.0 if name == "piggy" else ease((lt - 0.15) / 0.6)
            if name == "reveal": sfx("boom", s0 + 0.05); sfx("click", s0 + 0.02)
            sp = SPOT if name == "piggy" or lt > 0.2 else None
            curtains(d, op)
            if sp is not None: im.paste(sp, (0, 0), sp)
            d = ImageDraw.Draw(im)
            neon_card(im, "N°1", 360, 250, (lt - 0.3) if name == "reveal" else 9, None, GOLD, 260, 160)
            gx, gy, gr = person(d, 300, FLOOR, 360, "green", "happy", "smile", 0.3, "short", (40, 30, 30))
            if name == "reveal":
                fy = min(560, 60 + 900 * max(0, lt - 0.9) ** 2)
                if lt > 0.9:
                    d.rounded_rectangle([450, fy - 70, 640, fy + 70], 10, fill=(255, 250, 235))
                    d.text((545, fy - 30), "RÉPARATION", font=font(22), fill=INK, anchor="mm"); d.text((545, fy + 18), "600 €", font=font(44), fill=CORAL, anchor="mm")
                if fy >= 560: sfx("fall", s0 + 0.9 + math.sqrt(500 / 900))
            else:
                confetti(d, lt, 4, 360, 80); sfx("sparkle", s0); sfx("jingle", s0 + 0.05)
                piggy(d, 520, 760, 1.1 * (back(lt / 0.35) if lt < 0.35 else 1)); sfx("pop", s0 + 0.05)
                b = lt - 0.7
                if b > 0:
                    by = 560 - 500 * b + 1400 * b * b; bx = 545 + 220 * b
                    if by < 760 or b < 0.2:
                        d.rounded_rectangle([bx - 95, by - 70, bx + 95, by + 70], 10, fill=(255, 250, 235)); d.text((bx, by + 18), "600 €", font=font(44), fill=CORAL, anchor="mm")
                    sfx("boing", s0 + 0.7)
    elif name in ("anat1", "months"):
        im.paste(bg("gallery")); bokeh(im, tt, [AMBER, GOLD], 8, 15); d = ImageDraw.Draw(im)
        if name == "anat1":
            piggy(d, 360, 560, 1.6)
            tag(im, "ÉPARGNE DE PRÉCAUTION", 360, 250, lt, LIME, INK, 32); sfx("pop", s0)
            tag(im, "À CÔTÉ DU COMPTE COURANT", 230, 760, lt - 0.7, WHITE, INK, 22, -3, (300, 640)); sfx("pop", s0 + 0.7)
            tag(im, "POUR LES IMPRÉVUS (PAS LES ENVIES)", 400, 840, lt - 1.4, WHITE, INK, 20, 2, (450, 650)); sfx("pop", s0 + 1.4)
        else:
            tag(im, "3 À 6 MOIS DE DÉPENSES", 360, 260, lt, LIME, INK, 34); sfx("pop", s0)
            for j in range(6):
                x = 110 + j * 100; y = 520; a = lt - 0.3 - j * 0.25
                full = j < 3 and a > 0
                if j < 3 and a > 0: sfx("plop", s0 + 0.3 + j * 0.25)
                d.rounded_rectangle([x - 40, y - 50, x + 40, y + 50], 12, fill=MINT if full else None, outline=MINT if j < 3 else (200, 200, 220), width=4)
                d.rectangle([x - 40, y - 50, x + 40, y - 30], fill=CORAL if full else (90, 80, 110))
                d.text((x, y + 10), f"M{j + 1}", font=font(26), fill=WHITE, anchor="mm")
            d.text((360, 640), "conseil courant, à adapter à ta situation", font=font(22, 600), fill=(220, 220, 235), anchor="mm")
    elif name in ("grid", "sprout"):
        im.paste(bg("night")); bokeh(im, tt, [VIOLET], 6, 16); d = ImageDraw.Draw(im)
        cols = ["red", "blue", "green", "yellow", "violet", "pink", "orange", "teal", "blue"]
        hairs = ["short", "long", "tuft", "bob", "short", "long", "tuft", "short", "bob"]
        for j in range(9):
            x = 150 + (j % 3) * 210; y = 330 + (j // 3) * 210
            d.rounded_rectangle([x - 95, y - 95, x + 95, y + 95], 22, fill=(32, 30, 64))
            happy = name == "sprout" and lt > 0.3 + j * 0.06
            person(d, x, y + 90, 170, cols[j], "happy" if happy else "dot", "smile" if happy else "flat", 0, hairs[j], (50, 34, 30))
            if name == "grid" and j != 4:
                a = lt - 0.25 - [0, 1, 2, 3, None, 4, 5, 6, 7][j] * 0.22
                cross(d, x, y, 60, a / 0.18)
                if a > 0: sfx("tick", s0 + 0.25 + [0, 1, 2, 3, 0, 4, 5, 6, 7][j] * 0.22)
            if name == "sprout": sprout(d, x + 60, y + 40, 26, (lt - 0.2 - j * 0.06) / 0.4)
        if name == "sprout":
            tag(im, "DU JOUR AU LENDEMAIN", 360, 870, 9, (70, 60, 90), (200, 190, 210), 24)
            if lt > 0.3: d.line([(190, 870), (530, 870)], fill=RECRED, width=6)
            if lt > 0.3: sfx("sparkle", s0 + 0.3)
    elif name == "count":
        im.paste(bg("night")); bokeh(im, tt, [GOLD, AMBER], 8, 17); d = ImageDraw.Draw(im)
        p = ease((lt - 0.2) / max(0.5, dur - 1.0)); wk = int(52 * p)
        piggy(d, 360, 640, 1.6, "RÉSERVE")
        for j in range(3):
            q = (lt * 2.2 + j / 3) % 1
            if lt > 0.2 and p < 1: coin(d, 340, 380 + 220 * q, 18)
        if lt > 0.2 and p < 1: sfx("coin", s0 + 0.2 + int((lt - 0.2) * 4) / 4, key=("c", int((lt - 0.2) * 4)))
        d.text((360, 250), f"SEMAINE {max(1, wk)} / 52", font=font(30), fill=(220, 220, 235), anchor="mm")
        d.text((360, 830), f"{10 * wk} €", font=font(90), fill=LIME if wk == 52 else WHITE, anchor="mm")
        if wk == 52: sfx("cash", s0 + 0.2 + max(0.5, dur - 1.0))
        d.text((360, 900), "10 € × 52 semaines, sans intérêts", font=font(22, 600), fill=(200, 200, 220), anchor="mm")
    elif name in ("mystery", "glasses"):
        im.paste(bg("night")); d = ImageDraw.Draw(im)
        dim = Image.new("RGB", (W, H), (0, 0, 0)); im.paste(Image.blend(im, dim, 0.55))
        bokeh(im, tt, [VIOLET], 6, 18); d = ImageDraw.Draw(im)
        if name == "mystery":
            g = glow_layer(lambda q: q.text((560, 330), "?", font=font(200), fill=VIOLET + (255,), anchor="mm"), 16)
            im.paste(g, (0, 0), g); d = ImageDraw.Draw(im)
            hx, hy, r = person(d, 330, FLOOR, 420, (12, 12, 18), "dot", "smirk", 0, "short", (14, 12, 16), glasses=True, dark=True)
            d.arc([hx - r - 6, hy - r - 6, hx + r + 6, hy + r + 6], 200, 320, fill=VIOLET, width=5)
            sfx("whoosh", s0); sfx("slide_down", s0 + 0.1)
        else:
            hx, hy, r = person(d, 360, FLOOR + 700, 1400, (12, 12, 18), "dot", "smirk", 0, "short", (14, 12, 16), glasses=True, dark=True)
            q = (lt * 0.8) % 1.2   # reflet qui balaie les lunettes
            if q < 1:
                gx = hx - r * 0.7 + r * 1.4 * q
                d.polygon([(gx - 18, hy - r * 0.22), (gx + 4, hy - r * 0.22), (gx - 14, hy + r * 0.12), (gx - 36, hy + r * 0.12)], fill=(230, 230, 255))
            sfx("sparkle", s0 + 0.2)
    elif name == "part2":
        im.paste(bg("bricks")); d = ImageDraw.Draw(im)
        hx, hy, r = person(d, 200, FLOOR, 360, (12, 12, 18), "dot", "smirk", 0.5, "short", (14, 12, 16), glasses=True, dark=True)
        if 0.5 < lt % 2.0 < 0.8:   # clin d'œil : un verre se soulève
            d.rounded_rectangle([hx + 0.38 * r - r * 0.3, hy - r * 0.45, hx + 0.38 * r + r * 0.3, hy - r * 0.15], 6, fill=(6, 6, 10))
            d.line([(hx + 0.2 * r, hy), (hx + 0.55 * r, hy)], fill=SKIN, width=5)
        neon_card(im, "PARTIE 2", 470, 420, lt, None, VIOLET, 400, 170)
        t_ab = STARTS[11] + at(11, "Abonne"); a = tt - t_ab
        tag(im, "ABONNE-TOI", 470, 640, a, CORAL, WHITE, 40, -4)
        if a >= 0: sfx("pop", t_ab); sfx("sparkle", t_ab + 0.05)
        sfx("riser", s0)
        d = ImageDraw.Draw(im)
        d.text((360, 1180), "Contenu éducatif, pas un conseil financier.", font=font(20, 600), fill=(220, 220, 235), anchor="mm")
    return im

# ---------------- sous-titres (milieu de l'écran, mot-clé vert citron) ----------------
KEYW = {"trois", "remarquent", "café", "l'aise", "bar", "calme", "numéro", "gêne", "prix", "partage", "rembourse", "partout",
        "deux", "non", "mensonge", "mois-ci", "naturel", "confiance", "panique", "réserve", "épargne", "précaution",
        "six", "personne", "construit", "dix", "cinq", "vingt", "quatrième", "partie", "abonne-toi", "direct", "dépense"}
SUB_Y = 1010
def groups(ws):
    out, cur = [], []
    for k, (w, a, b) in enumerate(ws):
        cur.append(k)
        if len(cur) == 3 or w[-1] in ".,:;?!…»": out.append(cur); cur = []
    if cur: out.append(cur)
    return out
def subtitle(d, tt):
    for k in range(NS):
        lt = tt - STARTS[k]; ws = CLIPS[k]["words"]
        if lt < ws[0][1] - 0.02 or lt > ws[-1][2] + 0.35: continue
        cur = max(j for j, (w, a, b) in enumerate(ws) if lt >= a - 0.02)
        g = next(g for g in groups(ws) if cur in g); words = [ws[j][0].strip(".,:;…!?«» ").upper() for j in g]
        size = 66
        while d.textlength(" ".join(words), font=font(size)) > W - 70: size -= 2
        fn = font(size); sp = size * 0.4
        tw = sum(d.textlength(w, font=fn) for w in words) + sp * (len(words) - 1); x = (W - tw) / 2
        for j, w in zip(g, words):
            pop = 1 + 0.08 * (1 - ease((lt - ws[j][1]) / 0.12)) if j == cur else 1.0
            col = LIME if w.lower().strip("…") in KEYW else WHITE
            if lt < ws[j][1] - 0.02: col = tuple(int(v * 0.6) for v in col)   # mot pas encore dit, un peu éteint
            f = font(size * pop); cx = x + d.textlength(w, font=fn) / 2
            d.text((cx + 3, SUB_Y + 5), w, font=f, fill=(0, 0, 0), anchor="mm")
            d.text((cx, SUB_Y), w, font=f, fill=col, anchor="mm", stroke_width=3, stroke_fill=(10, 8, 16))
            x += d.textlength(w, font=fn) + sp
        return

# ---------------- HUD REC ----------------
def hud(d, tt, place):
    if int(tt * 2) % 2 == 0: d.ellipse([36, 48, 56, 68], fill=RECRED)
    d.text((66, 58), "REC · 3 HABITUDES · PARTIE 1", font=font(20), fill=WHITE, anchor="lm", stroke_width=2, stroke_fill=(0, 0, 0))
    s = int(tt); d.text((36, 108), f"{s // 60:02d}:{s % 60:02d}", font=font(56), fill=RECRED, anchor="lm", stroke_width=2, stroke_fill=(30, 0, 0))
    talk = speaking(tt)
    for j in range(12):
        hgt = (6 + 20 * abs(math.sin(tt * 9 + j * 1.7)) * abs(math.sin(tt * 4.3 + j))) if talk else 4
        x = 218 + j * 10; d.rounded_rectangle([x, 108 - hgt, x + 5, 108 + hgt], 2, fill=RECRED)
    if place: d.text((38, 160), place, font=font(20, 600), fill=(225, 225, 235), anchor="lm", stroke_width=2, stroke_fill=(0, 0, 0))

# ---------------- image ----------------
def frame(tt):
    j = plan_at(tt); s0, name, place, k, e = PLANS[j]; lt = tt - s0; dur = e - s0
    E_ = sys.modules[__name__]; E_.NOW, E_.LT = tt, lt
    im = Image.new("RGB", (W, H), (0, 0, 0))
    im = scene(name, im, lt, dur, tt, s0)
    if j > 0 and name not in ("hook",): sfx("click", s0, key=("cut", j))
    # caméra : léger push-in continu + punch à chaque coupe, choc au hook
    E_.NOW, E_.LT = tt, lt
    # caméra « à l'épaule » (REC) + push-in lent + punch à chaque coupe
    z = 1.04 + 0.035 * lt / max(1.0, dur) + 0.06 * max(0.0, 1 - lt / 0.2)
    shx = 5 * math.sin(tt * 1.1) + 3 * math.sin(tt * 2.7 + 1); shy = 4 * math.sin(tt * 1.6 + 2) + 2 * math.sin(tt * 3.3)
    if dur > 3.2 and lt > dur / 2:   # plan long : recadrage serré au milieu (effet de coupe)
        m = lt - dur / 2; z += 0.10 + 0.06 * max(0.0, 1 - m / 0.2); shy -= 60; sfx("click", s0 + dur / 2, key=("recut", s0))
    if tt < 0.5:
        z += 0.15 * (1 - ease(tt / 0.5)); r_ = random.Random(int(tt * 100)); shx, shy = r_.randint(-12, 12), r_.randint(-12, 12)
    if name == "reveal" and 0.05 < lt < 0.35:
        r_ = random.Random(int(tt * 100)); shx, shy = r_.randint(-6, 6), r_.randint(-6, 6)
    cw, ch = W / z, H / z
    cx = min(max(W / 2 + shx, cw / 2), W - cw / 2); cy = min(max(H / 2 + shy, ch / 2), H - ch / 2)
    im = im.resize((W, H), Image.BILINEAR, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
    im = finish(im, tt)
    d = ImageDraw.Draw(im)
    hud(d, tt, place)
    subtitle(d, tt)
    return im

def main():
    out = sys.argv[1]; tmp = out + ".video.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23", "-maxrate", "6M", "-bufsize", "12M", "-t", f"{TOTAL:.2f}", tmp], stdin=subprocess.PIPE)
    for f in range(int(TOTAL * FPS)): p.stdin.write(frame(f / FPS).tobytes())
    p.stdin.close(); p.wait()
    fx.AMB = 'casino'   # murmure de salle (café / bar)
    trk = fx.build_track(EV, TOTAL, music_gain=0.12, bpm=84, ambience_gain=0.04, melody_gain=0.35); sfxwav = out + ".sfx.wav"
    with wave.open(sfxwav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(fx.SR); w.writeframes((np.clip(trk, -1, 1) * 32767).astype("<i2").tobytes())
    files = [os.path.join(ADIR, c["file"]) for c in CLIPS]
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", tmp] + sum((["-i", f] for f in files), []) + ["-i", sfxwav]
    n = len(files)
    parts = [f"[{k + 1}:a]aresample=44100,pan=stereo|c0=c0|c1=c0,adelay={int(STARTS[k] * 1000)}|{int(STARTS[k] * 1000)}[a{k}]" for k in range(n)]
    fc = ";".join(parts) + ";" + "".join(f"[a{k}]" for k in range(n)) + f"amix=inputs={n}:normalize=0,highpass=f=80,acompressor=threshold=-24dB:ratio=3.5:attack=4:release=80:makeup=5,equalizer=f=3000:t=q:w=1.2:g=4,equalizer=f=200:t=q:w=1:g=2,equalizer=f=7500:t=q:w=1.5:g=-2,apad[vo];"
    fc += f"[{n + 1}:a]volume=0.4[fx];[vo][fx]amix=inputs=2:normalize=0,loudnorm=I=-13:TP=-1.2:LRA=9,aresample=44100[a]"
    subprocess.run(cmd + ["-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                          "-movflags", "+faststart", "-t", f"{TOTAL:.2f}", out], check=True)
    os.remove(tmp); os.remove(sfxwav)
    print(f"{out} — {TOTAL:.1f} s — {len(PLANS)} plans — {len(EV)} effets sonores")

if __name__ == "__main__":
    main()
