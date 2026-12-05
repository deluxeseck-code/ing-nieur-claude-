"""Accessoires dessinés par code pour le format REC (horloge, roulette, jetons, billets, téléphone, bâtiments…).
Aucune image générée (D-001)."""
import math, random
from PIL import Image, ImageDraw
import render_X09 as E

W, H, FLOOR = E.W, E.H, E.FLOOR
font, ease, back = E.font, E.ease, E.back
LIME, INK, WHITE, CORAL, MINT, GOLD, VIOLET, AMBER, RECRED = E.LIME, E.INK, E.WHITE, E.CORAL, E.MINT, E.GOLD, E.VIOLET, E.AMBER, E.RECRED

def clock(d, x, y, r, hours=10.1, col=WHITE):
    d.ellipse([x - r - 8, y - r - 8, x + r + 8, y + r + 8], fill=(40, 34, 56))
    d.ellipse([x - r, y - r, x + r, y + r], fill=col)
    for j in range(12):
        a = j * math.pi / 6; l = 0.14 if j % 3 == 0 else 0.07
        d.line([(x + math.sin(a) * r * (0.9 - l), y - math.cos(a) * r * (0.9 - l)), (x + math.sin(a) * r * 0.9, y - math.cos(a) * r * 0.9)], fill=INK, width=max(3, int(r * 0.05)))
    ah = hours / 12 * 2 * math.pi; am = (hours % 1) * 2 * math.pi
    d.line([(x, y), (x + math.sin(ah) * r * 0.5, y - math.cos(ah) * r * 0.5)], fill=INK, width=max(4, int(r * 0.08)))
    d.line([(x, y), (x + math.sin(am) * r * 0.75, y - math.cos(am) * r * 0.75)], fill=INK, width=max(3, int(r * 0.05)))
    d.ellipse([x - r * 0.07, y - r * 0.07, x + r * 0.07, y + r * 0.07], fill=RECRED)

ROUGE, NOIR, VERT = (210, 40, 50), (24, 22, 30), (30, 150, 80)
def wheel(d, x, y, r, ang=0.0, ball=None, hi_zero=False):
    d.ellipse([x - r - 22, y - r - 22, x + r + 22, y + r + 22], fill=(110, 64, 34))
    d.ellipse([x - r - 10, y - r - 10, x + r + 10, y + r + 10], fill=(70, 40, 22))
    n = 37
    for j in range(n):
        a0 = math.degrees(ang) + j * 360 / n - 90
        c = VERT if j == 0 else (ROUGE if j % 2 else NOIR)
        if hi_zero and j == 0: c = LIME
        d.pieslice([x - r, y - r, x + r, y + r], a0, a0 + 360 / n, fill=c, outline=(200, 170, 90))
    d.ellipse([x - r * 0.62, y - r * 0.62, x + r * 0.62, y + r * 0.62], fill=(120, 70, 36))
    d.ellipse([x - r * 0.18, y - r * 0.18, x + r * 0.18, y + r * 0.18], fill=GOLD)
    for j in range(4):
        a = ang * 1.5 + j * math.pi / 2
        d.line([(x, y), (x + math.cos(a) * r * 0.45, y + math.sin(a) * r * 0.45)], fill=GOLD, width=6)
    if ball is not None:
        bx, by = x + math.cos(ball) * r * 0.82, y + math.sin(ball) * r * 0.82
        d.ellipse([bx - 9, by - 9, bx + 9, by + 9], fill=WHITE)

def chip(d, x, y, r=40, col=ROUGE, label=""):
    d.ellipse([x - r, y - r * 0.9 + 8, x + r, y + r * 0.9 + 8], fill=tuple(int(v * 0.6) for v in col))
    d.ellipse([x - r, y - r * 0.9, x + r, y + r * 0.9], fill=col)
    for j in range(8):
        a = j * math.pi / 4
        d.ellipse([x + math.cos(a) * r * 0.8 - r * 0.12, y + math.sin(a) * r * 0.72 - r * 0.1, x + math.cos(a) * r * 0.8 + r * 0.12, y + math.sin(a) * r * 0.72 + r * 0.1], fill=WHITE)
    d.ellipse([x - r * 0.55, y - r * 0.5, x + r * 0.55, y + r * 0.5], outline=WHITE, width=3)
    if label: d.text((x, y), label, font=font(int(r * 0.5)), fill=WHITE, anchor="mm")

def banknote(d, x, y, s=1.0, val="50 €", col=(255, 160, 80), rot=0):
    w, h = 220 * s, 116 * s
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], int(10 * s), fill=col, outline=tuple(int(v * 0.7) for v in col), width=4)
    d.ellipse([x - h * 0.35, y - h * 0.35, x + h * 0.35, y + h * 0.35], outline=tuple(int(v * 0.7) for v in col), width=4)
    d.text((x - w * 0.32, y - h * 0.26), val, font=font(int(26 * s)), fill=INK, anchor="mm")
    d.text((x + w * 0.3, y + h * 0.26), val, font=font(int(22 * s)), fill=INK, anchor="mm")

def phone(d, x, y, s=1.0, screen=(30, 28, 44)):
    w, h = 320 * s, 620 * s
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], int(46 * s), fill=(14, 12, 20))
    d.rounded_rectangle([x - w / 2 + 16 * s, y - h / 2 + 26 * s, x + w / 2 - 16 * s, y + h / 2 - 26 * s], int(32 * s), fill=screen)
    d.rounded_rectangle([x - 36 * s, y - h / 2 + 10 * s, x + 36 * s, y - h / 2 + 20 * s], 5, fill=(50, 50, 60))
    return (x - w / 2 + 16 * s, y - h / 2 + 26 * s, x + w / 2 - 16 * s, y + h / 2 - 26 * s)

def slot(d, x, base, s=1.0, col=(200, 50, 80), lit=0.0, sym=("7", "7", "€")):
    w, h = 130 * s, 260 * s
    d.rounded_rectangle([x - w / 2, base - h, x + w / 2, base], int(14 * s), fill=col)
    d.rounded_rectangle([x - w / 2 + 6, base - h - 30 * s, x + w / 2 - 6, base - h + 20 * s], int(12 * s), fill=(255, 210, 90) if int(lit * 6) % 2 == 0 else (255, 120, 160))
    d.rounded_rectangle([x - w * 0.38, base - h * 0.78, x + w * 0.38, base - h * 0.5], 6, fill=WHITE)
    for j, c in enumerate(sym): d.text((x - w * 0.25 + j * w * 0.25, base - h * 0.64), c, font=font(int(26 * s)), fill=RECRED, anchor="mm")
    d.line([(x + w / 2, base - h * 0.7), (x + w / 2 + 20 * s, base - h * 0.9)], fill=(200, 200, 210), width=int(6 * s))
    d.ellipse([x + w / 2 + 10 * s, base - h * 0.96, x + w / 2 + 30 * s, base - h * 0.84], fill=RECRED)

def building(d, x, base, w=420, h=360, label="MAIRIE", lit=True):
    d.rectangle([x - w / 2, base - h, x + w / 2, base], fill=(70, 66, 100))
    d.polygon([(x - w / 2 - 20, base - h), (x, base - h - 110), (x + w / 2 + 20, base - h)], fill=(90, 80, 130))
    d.ellipse([x - 34, base - h - 82, x + 34, base - h - 14], fill=(240, 230, 200)); d.line([(x, base - h - 48), (x, base - h - 72)], fill=INK, width=4); d.line([(x, base - h - 48), (x + 16, base - h - 48)], fill=INK, width=4)
    d.rectangle([x - w / 2 + 10, base - h + 10, x + w / 2 - 10, base - h + 50], fill=(40, 36, 60)); d.text((x, base - h + 30), label, font=font(26), fill=WHITE, anchor="mm")
    for j in range(4):
        for i in range(2):
            wx = x - w / 2 + 50 + j * (w - 100) / 3; wy = base - h + 90 + i * 100
            d.rounded_rectangle([wx - 24, wy, wx + 24, wy + 60], 20, fill=(255, 220, 140) if lit and (i + j) % 3 else (40, 36, 60))
    d.rounded_rectangle([x - 40, base - 100, x + 40, base], 30, fill=(50, 34, 40))
    for j in range(3): d.rectangle([x - w / 2 - 20 + j * 0, base - 12 + j * 0, x + w / 2 + 20, base], fill=(90, 86, 120))

def gift(d, x, y, s=1.0, col=(230, 60, 80), rib=GOLD):
    w = 120 * s
    d.rectangle([x - w / 2, y - w * 0.4, x + w / 2, y + w / 2], fill=col)
    d.rectangle([x - w / 2 - 8 * s, y - w * 0.55, x + w / 2 + 8 * s, y - w * 0.35], fill=tuple(int(v * 0.85) for v in col))
    d.rectangle([x - 10 * s, y - w * 0.55, x + 10 * s, y + w / 2], fill=rib)
    d.ellipse([x - 40 * s, y - w * 0.8, x - 4 * s, y - w * 0.52], outline=rib, width=int(8 * s)); d.ellipse([x + 4 * s, y - w * 0.8, x + 40 * s, y - w * 0.52], outline=rib, width=int(8 * s))

def calendar(d, x, y, s=1.0, day="15", month="DÉC", ring=0.0):
    w, h = 200 * s, 220 * s
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], int(18 * s), fill=WHITE)
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y - h / 2 + 60 * s], int(18 * s), fill=RECRED)
    d.rectangle([x - w / 2, y - h / 2 + 40 * s, x + w / 2, y - h / 2 + 60 * s], fill=RECRED)
    d.text((x, y - h / 2 + 30 * s), month, font=font(int(30 * s)), fill=WHITE, anchor="mm")
    d.text((x, y + 30 * s), day, font=font(int(90 * s)), fill=INK, anchor="mm")
    for sx in (-0.25, 0.25): d.rounded_rectangle([x + sx * w - 6 * s, y - h / 2 - 16 * s, x + sx * w + 6 * s, y - h / 2 + 14 * s], 4, fill=(120, 120, 130))
    if ring > 0:
        p = min(1.0, ring); d.arc([x - 80 * s, y - 30 * s, x + 80 * s, y + 90 * s], -90, -90 + 360 * p, fill=RECRED, width=int(9 * s))

def house(d, x, base, w=360, h=230, col=(120, 100, 150)):
    d.rectangle([x - w / 2, base - h, x + w / 2, base], fill=col)
    d.polygon([(x - w / 2 - 30, base - h), (x, base - h - 150), (x + w / 2 + 30, base - h)], fill=(70, 50, 80))
    d.rectangle([x - w / 2 - 30, base - h - 10, x + w / 2 + 30, base - h + 6], fill=(180, 180, 200))   # gouttière
    d.rounded_rectangle([x - 40, base - 110, x + 40, base], 6, fill=(60, 40, 40))
    for sx in (-1, 1): d.rectangle([x + sx * 120 - 36, base - h + 50, x + sx * 120 + 36, base - h + 120], fill=(255, 220, 140))

def truck(d, x, base, s=1.0, col=(240, 240, 248), label=""):
    d.rounded_rectangle([x - 170 * s, base - 160 * s, x + 60 * s, base - 30 * s], int(10 * s), fill=col)
    d.rounded_rectangle([x + 60 * s, base - 120 * s, x + 150 * s, base - 30 * s], int(16 * s), fill=CORAL)
    d.rounded_rectangle([x + 90 * s, base - 110 * s, x + 140 * s, base - 76 * s], 6, fill=(170, 220, 255))
    for wx in (x - 120 * s, x + 100 * s): d.ellipse([wx - 30 * s, base - 60 * s, wx + 30 * s, base], fill=INK); d.ellipse([wx - 12 * s, base - 42 * s, wx + 12 * s, base - 18 * s], fill=(160, 160, 170))
    if label: d.text((x - 55 * s, base - 95 * s), label, font=font(int(22 * s)), fill=INK, anchor="mm")

def toilet(d, x, base, s=1.0, col=(60, 140, 220)):
    w, h = 110 * s, 230 * s
    d.rounded_rectangle([x - w / 2, base - h, x + w / 2, base], int(10 * s), fill=col)
    d.rounded_rectangle([x - w / 2 - 6, base - h - 16 * s, x + w / 2 + 6, base - h + 8 * s], int(8 * s), fill=tuple(int(v * 0.7) for v in col))
    d.rounded_rectangle([x - w * 0.36, base - h * 0.82, x + w * 0.36, base - h * 0.05], int(6 * s), fill=tuple(min(255, int(v * 1.2)) for v in col))
    d.text((x, base - h * 0.62), "WC", font=font(int(26 * s)), fill=WHITE, anchor="mm")
    d.ellipse([x + w * 0.2, base - h * 0.45, x + w * 0.3, base - h * 0.38], fill=WHITE)

def box(d, x, base, s=1.0, col=(200, 150, 90), label=""):
    w, h = 120 * s, 100 * s
    d.rectangle([x - w / 2, base - h, x + w / 2, base], fill=col, outline=tuple(int(v * 0.7) for v in col), width=3)
    d.rectangle([x - w / 2, base - h, x + w / 2, base - h + 16 * s], fill=tuple(int(v * 0.85) for v in col))
    d.line([(x, base - h), (x, base - h + 40 * s)], fill=tuple(int(v * 0.6) for v in col), width=4)
    if label: d.text((x, base - h * 0.45), label, font=font(int(16 * s)), fill=INK, anchor="mm")

def checkbox(d, x, y, s, p):
    p = min(1.0, p)
    d.rounded_rectangle([x - s, y - s, x + s, y + s], int(s * 0.3), fill=WHITE)
    if p > 0:
        q = min(1, p * 2); r = max(0, p * 2 - 1)
        d.line([(x - s * 0.55, y), (x - s * 0.55 + s * 0.4 * q, y + s * 0.45 * q)], fill=MINT, width=int(s * 0.28))
        if r > 0: d.line([(x - s * 0.15, y + s * 0.45), (x - s * 0.15 + s * 0.75 * r, y + s * 0.45 - s * 0.95 * r)], fill=MINT, width=int(s * 0.28))

def line_chart(d, pts, p, col=LIME, width=7):
    n = max(2, int(len(pts) * p))
    d.line(pts[:n], fill=col, width=width, joint="curve")
    x, y = pts[n - 1]; d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=col)

def snow(d, tt, n=50, seed=7):
    r = random.Random(seed)
    for _ in range(n):
        x0, sp, ph, s = r.uniform(0, W), r.uniform(40, 90), r.uniform(0, 1000), r.uniform(2, 5)
        y = (ph + tt * sp) % (FLOOR + 80) - 40; x = x0 + 14 * math.sin(tt + ph)
        d.ellipse([x - s, y - s, x + s, y + s], fill=(235, 240, 255))
