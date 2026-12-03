"""MR SECK — personnages du feuilleton « Le compteur », dessinés par code (aucune IA, D-001).

draw(d, kind, x, y, talk, tt, pose=None, emo=None)
  kind : "max" | "lea" | "victor" | "karim"
  (x, y) : centre de la tête ; le corps descend jusqu'à y + 240 (même repère que les anciens personnages).
  emo : "neutral" | "happy" | "greedy" | "suspicious" | "shocked" | "scared" | "sad" | "angry" | "smug"
  pose : None | "phone" | "fork"

Signes distinctifs (silhouette reconnaissable même en petit) :
  TONTON MAX : gros ventre, chemise hawaïenne orange à fleurs, crâne chauve, touffes grises, grosse moustache.
               Quand il rêve d'argent, ses yeux deviennent des « € ».
  LÉA        : grand chignon afro avec bandeau jaune, grandes lunettes rondes qui brillent, sweat turquoise.
  VICTOR     : tête allongée, banane gominée brillante, lunettes noires, fine moustache, dent en or qui scintille,
               costume noir, cravate rouge, pochette et montre en or.
  KARIM      : casquette à l'envers, casque audio autour du cou, sweat violet, grands yeux sincères.
"""
import math

INK = (24, 24, 32)
GOLD = (255, 209, 102)
WHITE = (255, 255, 255)

SKIN = {"max": (184, 124, 84), "lea": (124, 80, 54), "victor": (238, 214, 190), "karim": (104, 68, 46)}
DEFAULT_EMO = {"max": "happy", "lea": "neutral", "victor": "smug", "karim": "neutral"}

def _blink(tt, kind):
    off = {"max": 0.0, "lea": 1.3, "victor": 2.1, "karim": 0.7}[kind]
    return ((tt + off) % 3.6) < 0.13

def _eyes(d, x, y, kind, emo, tt, sep=26, r=13, look=0):
    if kind == "victor":  # lunettes noires anguleuses
        d.polygon([(x - 54, y - 20), (x - 6, y - 20), (x - 10, y + 6), (x - 50, y + 6)], fill=INK)
        d.polygon([(x + 6, y - 20), (x + 54, y - 20), (x + 50, y + 6), (x + 10, y + 6)], fill=INK)
        d.line([(x - 6, y - 14), (x + 6, y - 14)], fill=INK, width=4)
        d.line([(x - 44, y - 15), (x - 30, y - 15)], fill=(110, 110, 130), width=3)  # reflet
        d.line([(x + 16, y - 15), (x + 30, y - 15)], fill=(110, 110, 130), width=3)
        return
    for s in (-1, 1):
        ex = x + s * sep
        if emo == "greedy" and kind == "max":
            d.text((ex, y - 2), "€", fill=GOLD, anchor="mm", font=_font(34), stroke_width=3, stroke_fill=INK)
            continue
        if _blink(tt, kind) and emo not in ("shocked", "scared"):
            d.line([(ex - r, y), (ex + r, y)], fill=INK, width=4); continue
        rr = r + (5 if emo in ("shocked", "scared") else 0)
        d.ellipse([ex - rr, y - rr, ex + rr, y + rr], fill=WHITE, outline=INK, width=3)
        pr = 5 if emo in ("shocked", "scared") else 7
        px = ex + look * 4
        d.ellipse([px - pr, y - pr + 1, px + pr, y + pr + 1], fill=INK)
        d.ellipse([px - pr + 2, y - pr + 2, px - pr + 6, y - pr + 6], fill=WHITE)
        if emo == "sad" and s == 1:  # larme
            ty = y + rr + ((tt * 60) % 40)
            d.ellipse([ex + 2, ty, ex + 12, ty + 16], fill=(90, 160, 240))

def _brows(d, x, y, kind, emo, tt):
    col = {"max": (130, 130, 130), "lea": (40, 26, 20), "victor": INK, "karim": (30, 20, 16)}[kind]
    w = 7 if kind == "max" else 5
    yb = y - 30 - (6 if emo in ("shocked", "scared") else 0)
    for s in (-1, 1):
        x0, x1 = x + s * 12, x + s * 40
        if emo == "angry": a, b = yb + 8, yb - 4
        elif emo in ("sad", "scared"): a, b = yb - 6, yb + 6
        elif emo == "suspicious": a, b = (yb - 10, yb - 14) if s == 1 else (yb + 4, yb + 4)
        else: a, b = yb, yb - 3
        if kind == "victor": a -= 6; b -= 6
        d.line([(x0, a), (x1, b)], fill=col, width=w)

def _mouth(d, x, y, kind, emo, talk, tt):
    my = y + 34
    if talk:
        o = 6 + 10 * abs(math.sin(tt * 17)) + 5 * abs(math.sin(tt * 7.3))
        d.chord([x - 18, my - 8, x + 18, my + o + 6], 0, 180, fill=(120, 30, 40), outline=INK, width=3)
        d.chord([x - 18, my - 8, x + 18, my + 8], 0, 180, fill=WHITE)
        d.line([(x - 18, my), (x + 18, my)], fill=INK, width=3)
    elif emo in ("shocked", "scared"):
        d.ellipse([x - 12, my - 6, x + 12, my + 20], fill=(120, 30, 40), outline=INK, width=3)
    elif emo == "sad":
        d.arc([x - 18, my + 2, x + 18, my + 22], 200, 340, fill=INK, width=4)
    elif emo == "angry":
        d.line([(x - 16, my + 8), (x + 16, my + 4)], fill=INK, width=5)
    elif emo in ("happy", "greedy"):
        d.chord([x - 24, my - 10, x + 24, my + 22], 0, 180, fill=(120, 30, 40), outline=INK, width=3)
        d.chord([x - 22, my - 10, x + 22, my + 6], 0, 180, fill=WHITE)
    elif emo == "smug" or kind == "victor":
        d.chord([x - 26, my - 12, x + 26, my + 16], 0, 180, fill=WHITE, outline=INK, width=3)
        for k in range(-18, 22, 9): d.line([(x + k, my - 2), (x + k, my + 12)], fill=(200, 200, 200), width=1)
        d.rectangle([x + 4, my, x + 12, my + 11], fill=GOLD)  # dent en or
        if (tt % 2.4) < 0.35:  # scintillement
            s = 10 * math.sin((tt % 2.4) / 0.35 * math.pi)
            cx, cy = x + 16, my - 6
            d.polygon([(cx, cy - s), (cx + s / 3, cy), (cx, cy + s), (cx - s / 3, cy)], fill=WHITE)
            d.polygon([(cx - s, cy), (cx, cy - s / 3), (cx + s, cy), (cx, cy + s / 3)], fill=WHITE)
    elif emo == "suspicious":
        d.line([(x - 14, my + 8), (x + 14, my + 2)], fill=INK, width=4)
    else:
        d.arc([x - 16, my - 4, x + 16, my + 14], 20, 160, fill=INK, width=4)

_FC = {}
def _font(s):
    if s not in _FC:
        from PIL import ImageFont
        try: _FC[s] = ImageFont.truetype("DejaVuSans-Bold.ttf", s)
        except OSError: _FC[s] = ImageFont.load_default()
    return _FC[s]

def _arm(d, sx, sy, hx, hy, col, skin, w=22):
    d.line([(sx, sy), (hx, hy)], fill=INK, width=w + 8)
    d.line([(sx, sy), (hx, hy)], fill=col, width=w)
    d.ellipse([hx - 15, hy - 15, hx + 15, hy + 15], fill=skin, outline=INK, width=3)

def _phone_in_hand(d, hx, hy):
    d.rounded_rectangle([hx - 30, hy - 70, hx + 30, hy + 20], 8, fill=(30, 30, 40), outline=INK, width=3)
    d.rectangle([hx - 24, hy - 62, hx + 24, hy + 10], fill=(150, 220, 255))
    d.text((hx, hy - 26), "€", fill=(40, 150, 80), anchor="mm", font=_font(30))

def _arms(d, kind, x, y, body, skin, talk, tt, pose, half):
    sy = y + 100
    g = math.sin(tt * 6) if talk else 0.0
    L = (x - half - 30, y + 210)
    Rr = (x + half + 30, y + 210)
    if talk and pose is None:
        Rr = (x + half + 70, y + 120 - 50 * g)
    if pose == "phone":
        L = (x - half - 40, y + 30); _arm(d, x - half + 8, sy, *L, body, skin); _phone_in_hand(d, *L)
    else:
        _arm(d, x - half + 8, sy, *L, body, skin)
    if pose == "fork":
        Rr = (x + half + 50, y + 10)
        _arm(d, x + half - 8, sy, *Rr, body, skin)
        d.line([(Rr[0], Rr[1] - 10), (Rr[0] + 8, Rr[1] - 60)], fill=(190, 190, 200), width=6)
        for k in (-8, 0, 8): d.line([(Rr[0] + 8 + k, Rr[1] - 60), (Rr[0] + 10 + k, Rr[1] - 80)], fill=(190, 190, 200), width=3)
    else:
        _arm(d, x + half - 8, sy, *Rr, body, skin)
    if kind == "victor":  # montre en or au poignet droit
        d.ellipse([Rr[0] - 22, Rr[1] - 34, Rr[0] - 2, Rr[1] - 14], fill=GOLD, outline=INK, width=2)

def draw(d, kind, x, y, talk, tt, pose=None, emo=None):
    emo = emo or DEFAULT_EMO[kind]
    skin = SKIN[kind]
    if kind == "max":
        body, half = (238, 120, 40), 78
        # gros ventre + chemise hawaïenne
        d.chord([x - half - 18, y + 50, x + half + 18, y + 300], 180, 360, fill=body, outline=INK, width=4)
        d.rectangle([x - half - 16, y + 172, x + half + 16, y + 245], fill=body)
        d.line([(x - half - 16, y + 172), (x - half - 16, y + 245)], fill=INK, width=4)
        d.line([(x + half + 16, y + 172), (x + half + 16, y + 245)], fill=INK, width=4)
        for fx_, fy in ((-50, 120), (30, 100), (-10, 175), (55, 190), (-60, 210)):
            for a in range(5):
                ang = a * 1.2566
                d.ellipse([x + fx_ + 10 * math.cos(ang) - 6, y + fy + 10 * math.sin(ang) - 6, x + fx_ + 10 * math.cos(ang) + 6, y + fy + 10 * math.sin(ang) + 6], fill=(255, 220, 90))
            d.ellipse([x + fx_ - 4, y + fy - 4, x + fx_ + 4, y + fy + 4], fill=(214, 40, 40))
        d.polygon([(x - 26, y + 62), (x, y + 100), (x + 26, y + 62)], fill=(255, 245, 230), outline=INK)
    elif kind == "lea":
        body, half = (32, 178, 160), 54
        d.rounded_rectangle([x - half, y + 60, x + half, y + 240], 30, fill=body, outline=INK, width=4)
        d.rounded_rectangle([x - 34, y + 160, x + 34, y + 205], 10, outline=(20, 120, 110), width=4)
        d.line([(x - 14, y + 66), (x - 18, y + 120)], fill=WHITE, width=4); d.line([(x + 14, y + 66), (x + 18, y + 120)], fill=WHITE, width=4)
    elif kind == "victor":
        body, half = (34, 34, 42), 56
        d.rounded_rectangle([x - half, y + 70, x + half, y + 250], 26, fill=body, outline=INK, width=4)
        d.polygon([(x - 22, y + 74), (x + 22, y + 74), (x, y + 150)], fill=WHITE)
        d.polygon([(x - 9, y + 80), (x + 9, y + 80), (x + 12, y + 140), (x, y + 155), (x - 12, y + 140)], fill=(214, 40, 40), outline=INK)
        d.polygon([(x + 22, y + 118), (x + 44, y + 118), (x + 40, y + 132), (x + 26, y + 132)], fill=GOLD)
        d.line([(x - 22, y + 74), (x - 6, y + 200)], fill=(60, 60, 72), width=4); d.line([(x + 22, y + 74), (x + 6, y + 200)], fill=(60, 60, 72), width=4)
    else:  # karim
        body, half = (124, 82, 210), 52
        d.rounded_rectangle([x - half, y + 60, x + half, y + 240], 30, fill=body, outline=INK, width=4)
        d.line([(x - 12, y + 70), (x - 14, y + 130)], fill=WHITE, width=4); d.line([(x + 12, y + 70), (x + 14, y + 130)], fill=WHITE, width=4)
        d.rounded_rectangle([x - 40, y + 170, x + 40, y + 210], 10, outline=(90, 56, 170), width=4)

    _arms(d, kind, x, y, body, skin, talk, tt, pose, half)

    # ---- tête
    if kind == "lea":  # chignon afro + bandeau
        d.ellipse([x - 52, y - 150, x + 52, y - 46], fill=(40, 26, 20), outline=INK, width=4)
        for k in range(10):
            a = k * 0.628; d.ellipse([x + 44 * math.cos(a) - 12, y - 98 + 44 * math.sin(a) - 12, x + 44 * math.cos(a) + 12, y - 98 + 44 * math.sin(a) + 12], fill=(48, 32, 24))
    if kind == "victor":
        d.ellipse([x - 60, y - 84, x + 60, y + 76], fill=skin, outline=INK, width=4)
    else:
        r = 74 if kind == "max" else 68
        d.ellipse([x - r, y - r, x + r, y + r], fill=skin, outline=INK, width=4)
    for s in (-1, 1):  # oreilles
        ex = x + s * (60 if kind == "victor" else (74 if kind == "max" else 68))
        d.ellipse([ex - 12, y - 8, ex + 12, y + 22], fill=skin, outline=INK, width=3)
    if kind == "max":
        for s in (-1, 1):  # touffes grises
            d.chord([x + s * 76 - 22, y - 46, x + s * 76 + 22, y + 6], 0, 360, fill=(170, 170, 170), outline=INK, width=3)
        d.arc([x - 30, y - 64, x - 4, y - 50], 200, 340, fill=(230, 170, 130), width=4)  # reflet du crâne
        for s in (-1, 1):  # joues roses
            d.ellipse([x + s * 44 - 14, y + 12, x + s * 44 + 14, y + 30], fill=(230, 120, 110))
    if kind == "lea":
        d.chord([x - 68, y - 70, x + 68, y + 10], 180, 360, fill=(40, 26, 20), outline=INK, width=4)
        d.rectangle([x - 66, y - 46, x + 66, y - 34], fill=GOLD)
        for s in (-1, 1): d.ellipse([x + s * 70 - 6, y + 22, x + s * 70 + 6, y + 34], fill=GOLD, outline=INK, width=2)
    if kind == "victor":  # banane gominée
        d.chord([x - 62, y - 100, x + 62, y - 10], 180, 360, fill=(20, 20, 26), outline=INK, width=4)
        d.ellipse([x - 40, y - 118, x + 50, y - 60], fill=(20, 20, 26), outline=INK, width=4)
        d.arc([x - 20, y - 110, x + 30, y - 80], 200, 320, fill=(120, 120, 150), width=4)
    if kind == "karim":
        d.chord([x - 68, y - 70, x + 68, y + 0], 180, 360, fill=(26, 18, 14), outline=INK, width=4)
        d.chord([x - 70, y - 84, x + 70, y - 14], 180, 360, fill=(214, 40, 40), outline=INK, width=4)  # casquette
        d.rounded_rectangle([x - 100, y - 40, x - 50, y - 22], 8, fill=(214, 40, 40), outline=INK, width=3)  # visière à l'envers
        # casque audio autour du cou
        d.arc([x - 58, y + 30, x + 58, y + 100], 20, 160, fill=(40, 40, 50), width=8)
        for s in (-1, 1): d.rounded_rectangle([x + s * 50 - 14, y + 60, x + s * 50 + 14, y + 92], 8, fill=(40, 40, 50), outline=INK, width=2)

    look = 0
    _brows(d, x, y, kind, emo, tt)
    _eyes(d, x, y, kind, emo, tt, look=look)
    if kind == "lea":  # grandes lunettes rondes + reflet animé
        for s in (-1, 1):
            ex = x + s * 26
            d.ellipse([ex - 22, y - 22, ex + 22, y + 22], outline=(40, 26, 20), width=5)
        d.line([(x - 4, y - 4), (x + 4, y - 4)], fill=(40, 26, 20), width=5)
        g = (tt % 3.0)
        if g < 0.4:
            gx = x - 46 + 40 * (g / 0.4)
            d.line([(gx, y - 16), (gx + 12, y - 4)], fill=WHITE, width=4)
    if kind == "max":  # grosse moustache qui rebondit
        bob = 3 * math.sin(tt * 14) if talk else 0
        d.chord([x - 42, y + 8 + bob, x + 2, y + 40 + bob], 180, 360, fill=(70, 66, 66), outline=INK, width=3)
        d.chord([x - 2, y + 8 + bob, x + 42, y + 40 + bob], 180, 360, fill=(70, 66, 66), outline=INK, width=3)
    if kind == "victor":  # fine moustache
        d.line([(x - 22, y + 22), (x - 4, y + 18)], fill=INK, width=4); d.line([(x + 4, y + 18), (x + 22, y + 22)], fill=INK, width=4)
    d.ellipse([x - 7, y + 8, x + 7, y + 20], fill=tuple(max(0, c - 30) for c in skin))  # nez
    _mouth(d, x, y + (8 if kind == "max" else 0), kind, emo, talk, tt)
