"""Style visuel MR SECK commun (D-014, 05/12/2026) : palette « crépuscule d'hiver », rue, sous-titres Anton, écran de fin.

Tout est dessiné par code (aucune IA, D-001). Police Anton (OFL, fonts/Anton-OFL.txt).
"""
import math, os, random
from PIL import Image, ImageDraw, ImageFont
import sami as S_

W, H, GROUND, CURB = 720, 1280, 790, 812
HERE = os.path.dirname(os.path.abspath(__file__))
INK, WHITE = (24, 24, 32), (255, 255, 255)
SKY_T, SKY_M, SKY_B = (27, 42, 78), (92, 60, 122), (255, 154, 118)
ROAD = (40, 38, 58)
HOUSES = [(247, 232, 210), (120, 186, 176), (232, 160, 150)]   # crème, sauge, vieux rose
ROOF, DOOR, WIN, PINE, FAR = (38, 84, 98), (92, 60, 122), (255, 214, 122), (46, 110, 90), (74, 52, 104)
CORAL, MINT, GOLD, NIGHT = (255, 90, 95), (32, 178, 150), (255, 200, 60), (33, 30, 72)
STICKER_STYLES = {"ink": ((24, 24, 32), WHITE, WHITE), "white": (WHITE, INK, INK), "red": (CORAL, WHITE, INK),
                  "green": (MINT, WHITE, INK), "gold": (GOLD, INK, INK), "navy": (NIGHT, WHITE, INK)}

_F, _FC = {}, {}
def font(n):
    n = max(8, int(n))
    if n not in _F: _F[n] = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", n)
    return _F[n]
def fontc(n):
    n = max(8, int(n))
    if n not in _FC: _FC[n] = ImageFont.truetype(os.path.join(HERE, "fonts", "Anton-latin.woff"), n)
    return _FC[n]
def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def apply(B=None):
    """Costume de SAMI + couleurs des étiquettes du moteur de rue."""
    S_.set_outfit("costume")
    if B is not None: B.STYLES.update(STICKER_STYLES); B._STK.clear()

_BG = None
def sky():
    global _BG
    if _BG is None:
        im = Image.new("RGB", (W, H), ROAD); d = ImageDraw.Draw(im)
        for y in range(GROUND):
            t = y / GROUND
            a, b, u = (SKY_T, SKY_M, t / 0.5) if t < 0.5 else (SKY_M, SKY_B, (t - 0.5) / 0.5)
            d.line([(0, y), (W, y)], fill=tuple(int(a[i] + (b[i] - a[i]) * u) for i in range(3)))
        for r_ in range(150, 0, -6):   # soleil bas, halo doux
            k_ = r_ / 150; col = tuple(int(SKY_B[i] + ((255, 226, 170)[i] - SKY_B[i]) * (1 - k_) ** 0.6) for i in range(3))
            d.ellipse([520 - r_, GROUND - 170 - r_, 520 + r_, GROUND - 170 + r_], fill=col)
        _BG = im
    return _BG.copy()

def building(d, x, base, w, h, col, kind):
    if kind == 0:   # maison
        d.rectangle([x, base - h, x + w, base], fill=col, outline=INK, width=4)
        d.polygon([(x - 8, base - h), (x + w / 2, base - h - w * 0.42), (x + w + 8, base - h)], fill=ROOF, outline=INK)
        d.rectangle([x + w * 0.4, base - h * 0.45, x + w * 0.6, base], fill=DOOR, outline=INK, width=3)
        for wx in (0.12, 0.68):
            d.rectangle([x + w * wx, base - h * 0.8, x + w * (wx + 0.2), base - h * 0.55], fill=WIN, outline=INK, width=3)
    else:   # immeuble
        d.rectangle([x, base - h, x + w, base], fill=col, outline=INK, width=4)
        for r in range(int(h / 40) - 1):
            for c in range(int(w / 34)):
                d.rectangle([x + 10 + c * 34, base - h + 14 + r * 40, x + 30 + c * 34, base - h + 38 + r * 40],
                            fill=WIN if (r * 7 + c * 3 + int(x)) % 5 else (70, 72, 96), outline=INK, width=2)

def street(tt, wo):
    im = sky(); d = ImageDraw.Draw(im)
    rnd = random.Random(3)
    for j in range(40):   # étoiles qui scintillent
        x0 = rnd.uniform(0, W); y = rnd.uniform(20, 420); ph = rnd.uniform(0, 6.3)
        rr = 1.5 + 1.5 * (0.5 + 0.5 * math.sin(tt * 3 + ph)) * (1 - y / 420)
        d.ellipse([x0 - rr, y - rr, x0 + rr, y + rr], fill=(255, 240, 220))
    xo = -(0.25 * wo) % 960   # silhouettes lointaines
    for rep in (-1, 0, 1, 2):
        x = rep * 960 - xo; r2 = random.Random(5)
        while x < rep * 960 - xo + 960:
            w_ = r2.randint(60, 120); h_ = r2.randint(90, 230)
            d.rectangle([x, GROUND - 30 - h_, x + w_, GROUND], fill=FAR)
            x += w_ + r2.randint(0, 10)
    xo = -(0.6 * wo) % 1080   # maisons, immeubles, arbres
    for rep in (-1, 0, 1):
        r2 = random.Random(8); x = rep * 1080 - xo
        while x < rep * 1080 - xo + 1080:
            kind = 1 if r2.random() < 0.35 else 0
            w_ = r2.randint(90, 130); h_ = r2.randint(150, 220) if kind else r2.randint(80, 110)
            if -200 < x < W + 50: building(d, x, GROUND, w_, h_, r2.choice(HOUSES[:2] if kind else HOUSES), kind)
            if r2.random() < 0.6:
                tx = x + w_ + 16
                if -60 < tx < W + 60:
                    d.line([(tx, GROUND), (tx, GROUND - 40)], fill=(70, 50, 60), width=6)
                    d.ellipse([tx - 28, GROUND - 96, tx + 28, GROUND - 36], fill=PINE, outline=INK, width=4)
            x += w_ + r2.randint(24, 56)
    d.rectangle([0, GROUND, W, CURB], fill=(206, 196, 216)); d.line([(0, GROUND), (W, GROUND)], fill=INK, width=4)
    d.rectangle([0, CURB, W, CURB + 10], fill=(150, 138, 168)); d.line([(0, CURB + 10), (W, CURB + 10)], fill=INK, width=3)
    for x in range(int(-(wo % 120)), W + 120, 120): d.rectangle([x, 1010, x + 64, 1020], fill=WHITE)
    return im

def groups(ws):
    out, cur = [], []
    for k, (w, a, b) in enumerate(ws):
        cur.append(k)
        if len(cur) == 4 or w[-1] in ".,:;?!…»": out.append(cur); cur = []
    if cur: out.append(cur)
    return out

def caption(d, ws, lt, keyw):
    """Sous-titres sur la route : Anton, blanc + ombre, mots-clés en or, mot courant qui « pop »."""
    cur = None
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
        col = GOLD if w.lower() in keyw else WHITE
        f = fontc(size * pop) if j == cur else fn; cx = x + d.textlength(w, font=fn) / 2
        d.text((cx + 4, 912), w, font=f, fill=(10, 10, 14), anchor="mm")
        d.text((cx, 906), w, font=f, fill=col, anchor="mm", stroke_width=2, stroke_fill=(10, 10, 14))
        x += d.textlength(w, font=fn) + sp

def end_screen(tt, total, end, mentions, sfx):
    """Écran de fin : dégradé indigo → prune, avatar, MR SECK, SAMI qui salue, bouton « ENVOIE ÇA → »."""
    a = tt - (total - end)
    im = Image.new("RGB", (W, H), NIGHT); d = ImageDraw.Draw(im)
    for y in range(H):
        u = y / H; d.line([(0, y), (W, y)], fill=tuple(int(NIGHT[i] + (SKY_M[i] - NIGHT[i]) * u) for i in range(3)))
    rnd = random.Random(9)
    for j in range(40):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H); r = 2 + (j % 3)
        if (j + int(tt * 4)) % 5: d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 200, 170))
    ax, ay, R = 360, 250, 90
    sc = min(1, a / 0.25)
    d.ellipse([ax - R * sc, ay - R * sc, ax + R * sc, ay + R * sc], fill=SKY_B, outline=WHITE, width=6)
    if sc >= 1: S_.head(d, ax, ay - 8, 0.42, "joie", tt)
    d.text((ax, ay + 130), "MR SECK", font=fontc(52), fill=WHITE, anchor="mm")
    lay = Image.new("RGBA", (420, 520), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    S_.draw(ld, 210, 30, 0.55, "joie", "salut", tt)
    im.paste(lay, (360 - 210, 430), lay)
    p = 1 + 0.06 * math.sin(tt * 8); bw, bh = 200 * p, 50 * p; by = 1060
    d.rounded_rectangle([360 - bw, by - bh, 360 + bw, by + bh], int(bh), fill=CORAL, outline=WHITE, width=5)
    d.text((325, by), "ENVOIE ÇA", font=fontc(48 * p), fill=WHITE, anchor="mm")
    d.polygon([(468, by - 18), (498, by), (468, by + 18)], fill=WHITE); d.line([(438, by), (472, by)], fill=WHITE, width=8)
    for j, m in enumerate(mentions):
        d.text((360, 1180 + 28 * j), m, font=font(17), fill=(200, 206, 222), anchor="mm")
    sfx("sting", total - end, key="sting"); sfx("whoosh", total - end, key="end_wh")
    return im
