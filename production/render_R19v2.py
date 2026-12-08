"""EXPLIQUÉ n° 19 au format REC : « 15 km pour aller bosser ? Tu paies peut-être trop d'impôts » (07/12/2026).
Script à haute rétention (D-015), public d'abord (D-018). Voix Kev (audio_X23, 11 clips, 1 542 crédits validés). Histoire inventée (Malik).
Sources : déduction forfaitaire de 10 % (revenus 2025 : minimum 509 €, maximum 14 555 €) ; barème kilométrique inchangé depuis l'arrêté
du 27/03/2023 (5 CV, de 5 001 à 20 000 km : d × 0,357 + 1 395) ; règle des 40 km ; remboursements de l'employeur à ajouter au salaire ;
réclamation (LPF R*196-1) : la déclaration 2024 peut être corrigée jusqu'au 31/12/2026. Calcul : 6 600 × 0,357 + 1 395 = 3 751 ;
3 751 − 2 500 = 1 251 ; 1 251 × 11 % ≈ 138 €.
Style : D-016, D-017. Aucune mention à l'image (elles vont dans la légende). Tout est dessiné par code (D-001).
v2 (08/12/2026) : nouveau style D-019 / D-020 (décors clairs light_kit.py, hook « iris », ambiance par scène). Voix inchangée.
Usage : python3 render_R19v2.py SORTIE.mp4
"""
import math, sys, random
from PIL import Image, ImageDraw, ImageFilter
from render_R14 import *          # helpers R09/R10/R11/R14
import render_R09 as R9
from render_R18 import spot, stage   # scène sombre + projecteur

R9.SUITS["malik"] = (70, 84, 104); R9.SKINS["malik"] = (176, 122, 88)
R9.SUITS["rh"] = (96, 70, 74); R9.SKINS["rh"] = (220, 176, 140)

KEYW = {"15", "kilomètres", "voiture", "impôts", "31", "décembre", "malik", "25", "000", "défaut", "10", "%", "2", "500", "frais", "réels",
        "route", "barème", "officiel", "30", "220", "6", "600", "5", "chevaux", "0,357", "1", "395", "3", "751", "251", "11", "138",
        "employeur", "salaire", "40", "raison", "trois", "réclamation", "2024", "preuves", "carte", "grise", "calcul", "contrôle",
        "justifier", "toi", "commentaire", "abonne-toi", "arrange"}
HOLD = {k: 0.25 for k in range(10)}

PLAN_DEF = [(0, None, 1, "hook"), (0, "Alors", 1, "overpay"), (0, "jusqu", 1, "deadline"),
            (1, None, 1, "malik"), (1, "Il", 1, "commute"),
            (2, None, 1, "default"), (2, "Soit", 1, "tenpct"),
            (3, None, 1, "choose"), (3, "Là", 1, "road"),
            (4, None, 1, "bareme"), (4, "15", 1, "km"),
            (5, None, 1, "cv"), (5, "calcul", 1, "calc"), (5, "Soit", 1, "result"),
            (6, None, 1, "versus"), (6, "Dans", 1, "saving"),
            (7, None, 1, "warn"), (7, "au-delà", 1, "forty"),
            (8, None, 1, "three"), (8, "Pour", 1, "limit"),
            (9, None, 1, "proofs"), (9, "En", 1, "control"),
            (10, None, 1, "share"), (10, "toi,", 1, "askyou"), (10, "Dis-le", 1, "comment"), (10, "Parce", 1, "loop")]

def malik(d, x, feet, h=400, eyes="dot", mouth="smile", look=0.0, **kw):
    return person(d, x, feet, h, "malik", eyes, mouth, look, "short", (24, 18, 16), **kw)

CARC = (150, 62, 58)
# ---------- décors ----------
def road_bg(im, tt, dim=0.0, move=0.0):
    """Fin de journée, immeubles au loin, route au premier plan (move = défilement des pointillés)."""
    d = ImageDraw.Draw(im)
    for j in range(16):
        c = (46 + j * 3, 50 + j * 3, 70 + j * 2); d.rectangle([0, j * 50, W, j * 50 + 50], fill=c)
    for j in range(9):
        x = j * 90 - 20; hh = 140 + (j * 73) % 170
        d.rectangle([x, FLOOR - 60 - hh, x + 78, FLOOR - 60], fill=(54, 58, 76))
        for i in range(int(hh / 40)):
            if (i + j) % 3 == 0: d.rectangle([x + 16, FLOOR - 60 - hh + 16 + i * 40, x + 30, FLOOR - 60 - hh + 30 + i * 40], fill=(196, 170, 112))
    d.rectangle([0, FLOOR - 60, W, H], fill=(52, 52, 58)); d.rectangle([0, FLOOR - 64, W, FLOOR - 56], fill=(120, 120, 126))
    off = (move * 400) % 120
    for j in range(8): d.rectangle([j * 120 - off, FLOOR + 70, j * 120 - off + 60, FLOOR + 80], fill=(200, 196, 170))
    if dim: im.paste(Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), dim))
    return ImageDraw.Draw(im)

def car(d, x, base, s=1.0, col=CARC, t=0.0, flip=False):
    """Voiture de profil ; t fait tourner les roues."""
    f = -1 if flip else 1
    d.rounded_rectangle([x - 150 * s, base - 90 * s, x + 150 * s, base - 30 * s], int(22 * s), fill=col)
    cab = [(x - 90 * s * f, base - 88 * s), (x - 55 * s * f, base - 140 * s), (x + 50 * s * f, base - 140 * s), (x + 95 * s * f, base - 88 * s)]
    d.polygon(cab, fill=col)
    d.polygon([(x - 78 * s * f, base - 92 * s), (x - 50 * s * f, base - 130 * s), (x - 5 * s * f, base - 130 * s), (x - 5 * s * f, base - 92 * s)], fill=(150, 176, 196))
    d.polygon([(x + 5 * s * f, base - 92 * s), (x + 5 * s * f, base - 130 * s), (x + 44 * s * f, base - 130 * s), (x + 80 * s * f, base - 92 * s)], fill=(150, 176, 196))
    d.rectangle([x + 136 * s * f - 8 * s, base - 80 * s, x + 136 * s * f + 8 * s, base - 64 * s], fill=(255, 226, 150))
    for wx in (-90, 90):
        cx, cy, r = x + wx * s, base - 28 * s, 30 * s
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(24, 24, 28)); d.ellipse([cx - r * 0.5, cy - r * 0.5, cx + r * 0.5, cy + r * 0.5], fill=(150, 150, 156))
        a = t * 9 * f
        d.line([(cx - math.cos(a) * r * 0.45, cy - math.sin(a) * r * 0.45), (cx + math.cos(a) * r * 0.45, cy + math.sin(a) * r * 0.45)], fill=(60, 60, 66), width=max(2, int(4 * s)))

def home(d, cx, base, s=1.0):
    d.rectangle([cx - 70 * s, base - 110 * s, cx + 70 * s, base], fill=(150, 120, 96))
    d.polygon([(cx - 90 * s, base - 106 * s), (cx, base - 180 * s), (cx + 90 * s, base - 106 * s)], fill=(96, 62, 54))
    d.rectangle([cx - 18 * s, base - 60 * s, cx + 18 * s, base], fill=(60, 42, 36)); d.rectangle([cx + 30 * s, base - 90 * s, cx + 58 * s, base - 62 * s], fill=(236, 206, 140))

def tower(d, cx, base, s=1.0, label="TRAVAIL"):
    d.rectangle([cx - 70 * s, base - 300 * s, cx + 70 * s, base], fill=(84, 96, 120))
    for i in range(8):
        for k in range(3): d.rectangle([cx - 52 * s + k * 40 * s, base - 284 * s + i * 34 * s, cx - 30 * s + k * 40 * s, base - 264 * s + i * 34 * s], fill=(210, 190, 130) if (i * 3 + k) % 4 else (60, 70, 92))
    if label: d.text((cx, base - 320 * s), label, font=font(int(26 * s)), fill=WHITE, anchor="mm")

ROUTE = [(140, 820), (140, 640), (380, 640), (380, 420), (580, 420), (580, 300)]
def map_bg(im, tt, dim=0.0):
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, H], fill=(34, 38, 48))
    for i in range(7):
        for k in range(5): d.rounded_rectangle([20 + k * 140, 120 + i * 130, 130 + k * 140, 220 + i * 130], 10, fill=(46, 52, 64))
    for k in range(6): d.rectangle([5 + k * 140, 100, 15 + k * 140, 1000], fill=(70, 76, 88))
    for i in range(8): d.rectangle([0, 105 + i * 130, W, 115 + i * 130], fill=(70, 76, 88))
    if dim: im.paste(Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), dim))
    return ImageDraw.Draw(im)

def route_pt(p):
    segs = [(ROUTE[j], ROUTE[j + 1]) for j in range(len(ROUTE) - 1)]
    L = [math.dist(a, b) for a, b in segs]; tot = sum(L); t = max(0, min(1, p)) * tot
    for (a, b), l in zip(segs, L):
        if t <= l: return (a[0] + (b[0] - a[0]) * t / l, a[1] + (b[1] - a[1]) * t / l), (b[0] - a[0], b[1] - a[1])
        t -= l
    return ROUTE[-1], (0, -1)

def draw_route(d, p, col=GOLD):
    pts = [ROUTE[0]]; tot = sum(math.dist(ROUTE[j], ROUTE[j + 1]) for j in range(len(ROUTE) - 1)); t = p * tot
    for j in range(len(ROUTE) - 1):
        l = math.dist(ROUTE[j], ROUTE[j + 1])
        if t >= l: pts.append(ROUTE[j + 1]); t -= l
        else:
            a, b = ROUTE[j], ROUTE[j + 1]; pts.append((a[0] + (b[0] - a[0]) * t / l, a[1] + (b[1] - a[1]) * t / l)); break
    if len(pts) > 1: d.line(pts, fill=col, width=12, joint="curve")
    pt, dr = route_pt(p)
    ang = math.atan2(dr[1], dr[0]); ca, sa = math.cos(ang), math.sin(ang)
    corners = [(-34, -18), (34, -18), (34, 18), (-34, 18)]
    d.polygon([(pt[0] + cx * ca - cy * sa, pt[1] + cx * sa + cy * ca) for cx, cy in corners], fill=CARC, outline=(20, 20, 24))
    d.polygon([(pt[0] + cx * ca - cy * sa, pt[1] + cx * sa + cy * ca) for cx, cy in [(4, -14), (22, -14), (22, 14), (4, 14)]], fill=(150, 176, 196))

def map_icons(d):
    house_icon(d, 140, 870, 0.6, (196, 160, 120)); d.text((140, 950), "MAISON", font=font(24), fill=WHITE, anchor="mm")
    d.rectangle([540, 170, 620, 280], fill=(100, 116, 146))
    for i in range(3):
        for k in range(2): d.rectangle([552 + k * 36, 184 + i * 30, 572 + k * 36, 202 + i * 30], fill=(214, 190, 130))
    d.text((580, 145), "TRAVAIL", font=font(24), fill=WHITE, anchor="mm")

def tax_form(d, x, y, s=1.0, p0=1.0, p1=0.0, x0=0.0, hl=None):
    """Formulaire générique (aucun vrai formulaire reproduit) : deux options de frais."""
    w, h = 520 * s, 420 * s
    d.rounded_rectangle([x - w / 2 + 8, y - h / 2 + 10, x + w / 2 + 8, y + h / 2 + 10], int(14 * s), fill=(0, 0, 0))
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], int(14 * s), fill=PAPER)
    d.rectangle([x - w / 2, y - h / 2, x + w / 2, y - h / 2 + 64 * s], fill=CAFB)
    d.text((x, y - h / 2 + 32 * s), "DÉCLARATION · FRAIS", font=font(int(30 * s)), fill=WHITE, anchor="mm")
    for j, (lab, p) in enumerate((("10 % AUTOMATIQUE", p0), ("FRAIS RÉELS", p1))):
        yy = y - h / 2 + (150 + j * 130) * s
        if hl == j: d.rounded_rectangle([x - w / 2 + 16 * s, yy - 50 * s, x + w / 2 - 16 * s, yy + 50 * s], int(16 * s), fill=(240, 226, 186))
        d.rounded_rectangle([x - w / 2 + 40 * s, yy - 30 * s, x - w / 2 + 100 * s, yy + 30 * s], int(8 * s), outline=INK, width=max(2, int(4 * s)), fill=WHITE)
        if p > 0:
            q = min(1, p * 2); r = max(0, min(1, p * 2 - 1)); bx = x - w / 2 + 70 * s
            d.line([(bx - 18 * s, yy), (bx - 18 * s + 12 * s * q, yy + 14 * s * q)], fill=(40, 120, 90), width=max(3, int(8 * s)))
            if r > 0: d.line([(bx - 6 * s, yy + 14 * s), (bx - 6 * s + 26 * s * r, yy + 14 * s - 34 * s * r)], fill=(40, 120, 90), width=max(3, int(8 * s)))
        d.text((x - w / 2 + 126 * s, yy), lab, font=font(int(32 * s)), fill=INK, anchor="lm")
    if x0 > 0: E.cross(d, x - w / 2 + 70 * s, y - h / 2 + 150 * s, 30 * s, x0)

def doc(d, x, y, s, title, rows=4, col=CAFB, w0=300, h0=380):
    w, h = w0 * s, h0 * s
    d.rounded_rectangle([x - w / 2 + 8, y - h / 2 + 10, x + w / 2 + 8, y + h / 2 + 10], int(12 * s), fill=(0, 0, 0))
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], int(12 * s), fill=PAPER)
    d.rectangle([x - w / 2, y - h / 2, x + w / 2, y - h / 2 + 56 * s], fill=col)
    d.text((x, y - h / 2 + 28 * s), title, font=font(int(24 * s)), fill=WHITE, anchor="mm")
    for j in range(rows): d.line([(x - w / 2 + 24 * s, y - h / 2 + (100 + j * 42) * s), (x + w / 2 - (40 + 30 * (j % 2)) * s, y - h / 2 + (100 + j * 42) * s)], fill=(190, 190, 200), width=max(2, int(6 * s)))
    return x - w / 2, y - h / 2, x + w / 2, y + h / 2

def stamp(im, txt, x, y, a, col=RECRED, size=54, rot=-12):
    if a < 0: return
    k = back(a / 0.2) if a < 0.2 else 1.0
    f = font(size); tw = f.getlength(txt)
    lay = Image.new("RGBA", (int(tw + 60), int(size * 1.9)), (0, 0, 0, 0)); q = ImageDraw.Draw(lay)
    q.rounded_rectangle([6, 6, lay.width - 6, lay.height - 6], 12, outline=col + (255,), width=8)
    q.text((lay.width / 2, lay.height / 2), txt, font=f, fill=col + (255,), anchor="mm")
    lay = lay.rotate(rot, expand=True, resample=Image.BICUBIC)
    sc = 1.8 - 0.8 * k if a < 0.2 else 1.0
    lay = lay.resize((max(1, int(lay.width * sc)), max(1, int(lay.height * sc))), Image.BILINEAR)
    im.paste(lay, (int(x - lay.width / 2), int(y - lay.height / 2)), lay)

def big_num(im, txt, x, y, a, size=110, col=GOLD):
    if a < 0: return
    d = ImageDraw.Draw(im); k = back(a / 0.25) if a < 0.25 else 1.0
    if k > 0.1: d.text((x + 5, y + 7), txt, font=font(int(size * k)), fill=(0, 0, 0), anchor="mm"); d.text((x, y), txt, font=font(int(size * k)), fill=col, anchor="mm", stroke_width=5, stroke_fill=(12, 10, 16))

def line_txt(d, x, y, txt, a, size=56, col=WHITE, anchor="mm"):
    if a < 0: return
    k = ease(a / 0.2); d.text((x, y + 20 * (1 - k)), txt, font=font(size), fill=tuple(int(v * (0.3 + 0.7 * k)) for v in col), anchor=anchor)

def folder(d, x, y, s=1.0, open_=0.0):
    d.rounded_rectangle([x - 220 * s, y - 150 * s, x - 60 * s, y - 110 * s], int(12 * s), fill=(176, 140, 80))
    d.rounded_rectangle([x - 220 * s, y - 120 * s, x + 220 * s, y + 160 * s], int(16 * s), fill=(196, 160, 96))

def magnifier(d, x, y, s=1.0):
    d.line([(x + 50 * s, y + 50 * s), (x + 120 * s, y + 120 * s)], fill=(60, 50, 44), width=int(22 * s))
    d.ellipse([x - 70 * s, y - 70 * s, x + 70 * s, y + 70 * s], outline=(210, 210, 220), width=int(14 * s))

def scene_raw(V, name, im, lt, dur, tt, s0):
    s, T = V.sfx, V.T
    d = ImageDraw.Draw(im)
    # ---------- clip 0 ----------
    if name == "hook":   # « Tu fais 15 kilomètres en voiture pour aller au travail ? »
        d = map_bg(im, tt); map_icons(d)
        p = ease(max(0, lt - 0.1) / 2.3)
        draw_route(d, p)
        V.hook_sounds(); s("whoosh", 0.1, key="eng"); s("tictac", 0.5)
        km = int(round(15 * p))
        big_num(im, f"{km} KM", 470, 830, lt - 0.05, 96, WHITE if p < 1 else GOLD)
        if p >= 1: s("ding", s0 + 2.4)
        tag(im, "TOUS LES JOURS", 260, 520, tt - T(0, "travail") - 0.2, WHITE, INK, 32, -3)
    elif name == "overpay":   # « Alors tu paies peut-être trop d'impôts. »
        d = office(im, tt, True, 0.25)
        notice(d, 360, 520, 1.25, "IMPÔTS", "AVIS D'IMPÔT")
        s("cash", T(0, "paies"))
        b = tt - T(0, "trop")
        if b > 0: stamp(im, "TROP PAYÉ", 360, 560, b, RECRED, 60, -10); s("stamp", T(0, "trop")); s("buzzer", T(0, "trop") + 0.05); im = pulse(im, 0.3 * max(0, 1 - b / 0.5))
        tag(im, "PEUT-ÊTRE", 200, 220, lt - 0.05, GOLD, INK, 36, -3); s("whoosh", s0)
    elif name == "deadline":   # « Et tu as jusqu'au 31 décembre pour récupérer une partie des années passées. »
        d = night(im, tt, 19, 0.3, "bricks")
        a = tt - T(0, "31")
        P.calendar(d, 360, 420, 1.2, "31", "DÉC", max(0, a / 0.5)); s("whoosh", s0)
        if a > 0: s("ding", T(0, "31")); s("tictac", T(0, "31") + 0.2)
        c = tt - T(0, "récupérer")
        for j in range(3):
            e = c - j * 0.15
            if e > 0:
                k = back(e / 0.25) if e < 0.25 else 1.0
                doc(d, 170 + j * 190, 780, 0.42 * k + 0.01, ("2024", "2025", "2026")[j], 3, CAFB)
                s("pop", T(0, "récupérer") + j * 0.15, key=("yr", j))
        tag(im, "LES ANNÉES PASSÉES", 360, 940 - 30, tt - T(0, "passées"), GOLD, INK, 32, 2)
    # ---------- clip 1 ----------
    elif name == "malik":   # « Voici Malik. »
        d = road_bg(im, tt, 0.1)
        car(d, 480, FLOOR + 60, 1.0, CARC, 0)
        malik(d, 190, FLOOR + 60, 400, "dot", "smile", 0.5)
        tag(im, "MALIK · 34 ANS", 220, 240, lt - 0.1, GOLD, INK, 38, -3); s("pop", s0 + 0.1)
    elif name == "commute":   # « Il habite à 15 km de son travail, il y va en voiture tous les jours, et il gagne 25 000 euros par an. »
        d = road_bg(im, tt, 0.15, lt)
        home(d, 110, FLOOR - 60, 1.0); tower(d, 620, FLOOR - 60, 0.9, "")
        p = (lt * 0.45) % 1.0
        car(d, 120 + 480 * p, FLOOR + 50, 0.62, CARC, lt)
        a = tt - T(1, "15")
        if a > 0:
            k = ease(a / 0.4); d.line([(110, 420), (110 + 510 * k, 420)], fill=GOLD, width=8)
            for xx in (110, 110 + 510 * k): d.line([(xx, 400), (xx, 440)], fill=GOLD, width=8)
            tag(im, "15 KM", 365, 370, a, GOLD, INK, 40, -2); s("swoosh", T(1, "15"))
        tag(im, "TOUS LES JOURS", 360, 500, tt - T(1, "tous"), WHITE, INK, 32, 2); s("pop", T(1, "tous"))
        g = tt - T(1, "gagne")
        if g > 0: tag(im, "25 000 € / AN", 360, 200, g, MINT, WHITE, 44, -3); s("cash", T(1, "gagne"))
    # ---------- clip 2 ----------
    elif name == "default":   # « Chaque année, il laisse l'option par défaut : les impôts retirent 10 % de son salaire pour ses frais. »
        d = office(im, tt, True, 0.3)
        tax_form(d, 360, 540, 1.15, 1.0, 0.0, hl=0 if tt > T(2, "défaut") else None)
        tag(im, "CHAQUE ANNÉE", 200, 170, lt - 0.05, WHITE, INK, 32, -3); s("whoosh", s0)
        a = tt - T(2, "défaut")
        if a > 0: tag(im, "PAR DÉFAUT", 520, 250, a, GOLD, INK, 38, 3); s("click", T(2, "défaut"))
        b = tt - T(2, "10")
        if b > 0: E.slam_text(im, "− 10 %", 360, 870, b, 80, CORAL, -3); s("slam", T(2, "10"))
    elif name == "tenpct":   # « Soit 2 500 euros. »
        d = night(im, tt, 23, 0.35, "bricks")
        x0, x1, y = 70, 650, 520
        d.rounded_rectangle([x0, y - 50, x1, y + 50], 18, fill=(70, 74, 92))
        d.text((360, y - 90), "SALAIRE : 25 000 €", font=font(36), fill=INK, anchor="mm")
        a = tt - T(2, "2")
        cut = (x1 - x0) * 0.1
        if a > 0:
            k = ease(a / 0.4)
            d.rounded_rectangle([x1 - cut, y - 50 + 160 * k, x1, y + 50 + 160 * k], 12, fill=GOLD); d.rounded_rectangle([x0, y - 50, x1 - cut - 6, y + 50], 18, fill=(70, 74, 92))
            s("swoosh", T(2, "2"))
        big_num(im, "2 500 €", 360, 820, tt - T(2, "500"), 110, GOLD)
        if tt > T(2, "500"): s("cash", T(2, "500"))
    # ---------- clip 3 ----------
    elif name == "choose":   # « Mais il peut choisir l'autre option : les frais réels. »
        d = office(im, tt, True, 0.3)
        a = tt - T(3, "réels")
        tax_form(d, 360, 540, 1.15, 1.0 if a < 0 else 0.0, max(0, a / 0.3), hl=1 if a > 0 else None)
        tag(im, "L'AUTRE OPTION", 360, 230, tt - T(3, "l'autre"), WHITE, INK, 36, -3); s("whoosh", T(3, "l'autre"))
        if a > 0: s("ui_tick", T(3, "réels")); s("swoosh", T(3, "réels") + 0.05); tag(im, "FRAIS RÉELS", 360, 860, a, MINT, WHITE, 46, 2)
    elif name == "road":   # « Là, il déduit ce que lui coûte vraiment la route. »
        d = road_bg(im, tt, 0.1, lt * 2)
        car(d, 440, FLOOR + 60, 1.0, CARC, lt * 2)
        for j in range(7):
            e = lt - 0.3 - j * 0.25
            if e > 0 and e < 1.4:
                px = 270 - e * 120; py = FLOOR - 10 - 160 * e + 90 * e * e
                d.ellipse([px - 26, py - 26, px + 26, py + 26], fill=GOLD, outline=(150, 120, 50), width=4); d.text((px, py), "€", font=font(30), fill=INK, anchor="mm")
                s("plop", s0 + 0.3 + j * 0.25, key=("co", j))
        tag(im, "CE QUE COÛTE LA ROUTE", 360, 230, tt - T(3, "coûte"), GOLD, INK, 36, -3)
    # ---------- clip 4 ----------
    elif name == "bareme":   # « Pour la voiture, il existe un barème officiel. »
        d = office(im, tt, True, 0.35)
        x0, y0, x1, y1 = doc(d, 360, 540, 1.35, "BARÈME KILOMÉTRIQUE", 0, CAFB)
        for j, lab in enumerate(("3 CV", "4 CV", "5 CV", "6 CV", "7 CV ET +")):
            yy = y0 + 120 + j * 64
            if j == 2: d.rounded_rectangle([x0 + 16, yy - 26, x1 - 16, yy + 26], 10, fill=(240, 226, 186))
            d.text((x0 + 34, yy), lab, font=font(30), fill=INK, anchor="lm"); d.line([(x0 + 200, yy), (x1 - 40, yy)], fill=(190, 190, 200), width=6)
        s("whoosh", s0)
        a = tt - T(4, "officiel")
        if a > 0: stamp(im, "OFFICIEL", 520, 760, a, (40, 120, 90), 46, 10); s("stamp", T(4, "officiel"))
    elif name == "km":   # « 15 km aller, 30 aller-retour, 220 jours travaillés : 6 600 km par an. »
        d = stage(im, tt, 360, 0.1)
        line_txt(d, 360, 260, "15 KM ALLER", lt - 0.02, 54, WHITE); s("pop", s0)
        line_txt(d, 360, 380, "× 2 = 30 KM", tt - T(4, "30"), 54, WHITE); s("pop", T(4, "30"))
        line_txt(d, 360, 500, "× 220 JOURS", tt - T(4, "220"), 54, WHITE); s("pop", T(4, "220"))
        a = tt - T(4, "600")
        if a > 0: d.line([(140, 580), (580, 580)], fill=GOLD, width=6)
        big_num(im, "6 600 KM / AN", 360, 680, a, 76, GOLD)
        if a > 0: s("ding", T(4, "600"))
    # ---------- clip 5 ----------
    elif name == "cv":   # « Avec une voiture de 5 chevaux fiscaux, »
        d = office(im, tt, True, 0.35)
        w, h, x, y = 520, 330, 360, 520
        d.rounded_rectangle([x - w / 2 + 8, y - h / 2 + 10, x + w / 2 + 8, y + h / 2 + 10], 16, fill=(0, 0, 0))
        d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], 16, fill=(196, 206, 196))
        d.text((x - w / 2 + 30, y - h / 2 + 40), "CARTE GRISE", font=font(34), fill=INK, anchor="lm")
        for j in range(3): d.line([(x - w / 2 + 30, y - h / 2 + 100 + j * 40), (x + w / 2 - 60 - 40 * j, y - h / 2 + 100 + j * 40)], fill=(150, 160, 150), width=6)
        a = tt - T(5, "5")
        d.text((x - w / 2 + 30, y + h / 2 - 50), "PUISSANCE FISCALE :", font=font(28), fill=INK, anchor="lm")
        if a > 0:
            d.rounded_rectangle([x + 110, y + h / 2 - 84, x + 230, y + h / 2 - 16], 12, outline=RECRED, width=6); d.text((x + 170, y + h / 2 - 50), "5", font=font(48), fill=RECRED, anchor="mm")
            s("ding", T(5, "5"))
        tag(im, "5 CHEVAUX FISCAUX", 360, 800, tt - T(5, "chevaux"), GOLD, INK, 36, 2)
    elif name == "calc":   # « le calcul donne : 6 600 fois 0,357, plus 1 395. »
        d = stage(im, tt, 360, 0.1)
        line_txt(d, 360, 300, "6 600 KM", tt - T(5, "600"), 60, WHITE); s("pop", T(5, "600"))
        line_txt(d, 360, 420, "× 0,357", tt - T(5, "0,357"), 60, WHITE); s("pop", T(5, "0,357"))
        line_txt(d, 360, 540, "+ 1 395", tt - T(5, "plus"), 60, WHITE); s("pop", T(5, "plus"))
        tag(im, "LE CALCUL", 360, 170, lt - 0.05, GOLD, INK, 36, -3); s("type", s0)
    elif name == "result":   # « Soit 3 751 euros. »
        d = stage(im, tt, 360, 0.1)
        line_txt(d, 360, 300, "6 600 × 0,357 + 1 395", 1.0, 44, (180, 180, 190))
        d.line([(140, 370), (580, 370)], fill=GOLD, width=6)
        a = tt - T(5, "751")
        big_num(im, "3 751 €", 360, 520, a, 130, GOLD)
        if a > 0: s("slam", T(5, "751")); s("sparkle", T(5, "751") + 0.2)
        tag(im, "DE FRAIS RÉELS", 360, 700, tt - T(5, "euros"), MINT, WHITE, 38, 2)
    # ---------- clip 6 ----------
    elif name == "versus":   # « 3 751 contre 2 500 : il déduit 1 251 euros de plus. »
        d = night(im, tt, 27, 0.35, "bricks")
        base = 820; sc = 520 / 3751
        a = ease((lt - 0.05) / 0.5)
        for j, (val, lab, col) in enumerate(((2500, "10 %", (120, 124, 140)), (3751, "FRAIS RÉELS", MINT))):
            x = 220 + j * 280; hh = val * sc * (a if j == 1 else ease((tt - T(6, "2")) / 0.5))
            d.rounded_rectangle([x - 90, base - hh, x + 90, base], 14, fill=col)
            d.text((x, base + 40), lab, font=font(30), fill=INK, anchor="mm")
            if hh > 60: d.text((x, base - hh + 40), f"{val:,}".replace(",", " ") + " €", font=font(34), fill=INK if j else WHITE, anchor="mm")
        s("swoosh", s0); s("swoosh", T(6, "2"), key="sw2")
        b = tt - T(6, "251")
        if b > 0:
            k = ease(b / 0.3); y0, y1 = base - 3751 * sc, base - 2500 * sc
            d.line([(330, y1), (330, y1 - (y1 - y0) * k)], fill=GOLD, width=8)
            tag(im, "+ 1 251 €", 470, 200, b, GOLD, INK, 44, -3); s("ding", T(6, "251"))
    elif name == "saving":   # « Dans la tranche à 11 %, c'est environ 138 euros d'impôt en moins par an. »
        d = office(im, tt, True, 0.3)
        tag(im, "TRANCHE À 11 %", 360, 220, tt - T(6, "11"), WHITE, INK, 38, -3); s("pop", T(6, "11"))
        a = tt - T(6, "138")
        big_num(im, "− 138 €", 360, 500, a, 130, MINT)
        if a > 0: s("cash", T(6, "138")); s("sparkle", T(6, "138") + 0.1)
        tag(im, "D'IMPÔT EN MOINS PAR AN", 360, 700, tt - T(6, "moins"), GOLD, INK, 34, 2)
        tag(im, "ENVIRON", 560, 380, tt - T(6, "environ"), (120, 124, 140), WHITE, 28, 6)
    # ---------- clip 7 ----------
    elif name == "warn":   # « Attention : si son employeur lui rembourse une partie de ses trajets, il doit l'ajouter à son salaire. »
        d = office(im, tt, False, 0.25)
        k = back((lt - 0.02) / 0.25)
        if k > 0.1:
            d.regular_polygon((360, 200, 80 * min(1.05, k)), 3, rotation=0, fill=GOLD); d.text((360, 215), "!", font=font(int(80 * min(1, k))), fill=INK, anchor="mm")
        s("sting", s0)
        a = tt - T(7, "employeur")
        if a > 0:
            person(d, 170, FLOOR + 60, 380, "rh", "dot", "smile", 0.6, "bob", (60, 40, 34)); s("pop", T(7, "employeur"))
            tag(im, "EMPLOYEUR", 170, 330, a, WHITE, INK, 30, -3)
        malik(d, 560, FLOOR + 60, 380, "dot", "smile", -0.6) if a > 0 else None
        b = tt - T(7, "rembourse")
        if b > 0:
            p = ease(b / 0.6); envelope(d, 260 + 200 * p, 560 - 60 * math.sin(p * math.pi), 0.55); s("swoosh", T(7, "rembourse"))
            tag(im, "TRAJETS REMBOURSÉS", 360, 440, b - 0.3, GOLD, INK, 30, 2)
        c = tt - T(7, "l'ajouter")
        if c > 0: tag(im, "+ À AJOUTER AU SALAIRE", 360, 900, c, CORAL, WHITE, 34, -2); s("stamp", T(7, "l'ajouter"))
    elif name == "forty":   # « Et au-delà de 40 kilomètres aller, il faut une vraie raison. »
        d = map_bg(im, tt, 0.2)
        a = ease((lt - 0.05) / 0.5); cx, cy, r = 260, 620, 230 * a
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=GOLD, width=8)
        house_icon(d, cx, cy, 0.5, (196, 160, 120))
        if tt > T(7, "40"): tag(im, "40 KM", cx, cy - 240, tt - T(7, "40"), GOLD, INK, 38, -2); s("swoosh", T(7, "40"))
        b = tt - T(7, "aller")
        if b > 0:
            d.rectangle([560, 230, 640, 340], fill=(100, 116, 146)); d.line([(cx + 40, cy - 40), (590, 350)], fill=(200, 200, 210), width=6)
            s("pop", T(7, "aller"))
        c = tt - T(7, "raison")
        if c > 0: tag(im, "VRAIE RAISON ?", 470, 860, c, CORAL, WHITE, 40, 3); s("buzzer", T(7, "raison"))
    # ---------- clip 8 ----------
    elif name == "three":   # « Et il peut corriger ses trois dernières déclarations, par une réclamation sur impots.gouv. »
        d = office(im, tt, True, 0.3)
        a = tt - T(8, "trois")
        for j, yr in enumerate(("2024", "2025", "2026")):
            e = a - j * 0.15
            if e > 0:
                k = back(e / 0.25) if e < 0.25 else 1.0
                doc(d, 140 + j * 220, 420, 0.6 * k + 0.01, "DÉCL. " + yr, 4, CAFB); s("pop", T(8, "trois") + j * 0.15, key=("d", j))
        c = tt - T(8, "corriger")
        if c > 0 and a < 0: tag(im, "CORRIGER", 360, 420, c, GOLD, INK, 40, -3)
        r = tt - T(8, "réclamation")
        if r > 0:
            x0, y0, x1, y1 = P.phone(d, 360, 790, 0.62, (30, 40, 64))
            d.text(((x0 + x1) / 2, y0 + 50), "impots.gouv", font=font(24), fill=WHITE, anchor="mm")
            d.rounded_rectangle([x0 + 16, y0 + 90, x1 - 16, y0 + 150], 14, fill=GOLD); d.text(((x0 + x1) / 2, y0 + 120), "RÉCLAMATION", font=font(22), fill=INK, anchor="mm")
            s("click", T(8, "réclamation"))
    elif name == "limit":   # « Pour celle de 2024, la limite, c'est le 31 décembre. »
        d = night(im, tt, 33, 0.3, "bricks")
        doc(d, 200, 470, 0.9, "DÉCL. 2024", 5, CAFB)
        a = tt - T(8, "2024")
        if a > 0: d.rounded_rectangle([60, 280, 340, 660], 16, outline=GOLD, width=8); s("ding", T(8, "2024"))
        b = tt - T(8, "31")
        P.calendar(d, 520, 470, 1.0, "31", "DÉC", max(0, b / 0.5))
        if b > 0: s("tictac", T(8, "31")); s("stamp", T(8, "31"))
        tag(im, "DERNIER DÉLAI", 360, 820, tt - T(8, "limite"), RECRED, WHITE, 44, -2)
    # ---------- clip 9 ----------
    elif name == "proofs":   # « Il garde ses preuves : sa carte grise, ses jours travaillés, et son calcul. »
        d = office(im, tt, True, 0.3)
        folder(d, 360, 600, 1.2)
        for j, (w, lab) in enumerate((("carte", "CARTE GRISE"), ("jours", "JOURS TRAVAILLÉS"), ("calcul", "CALCUL"))):
            e = tt - T(9, w)
            if e > 0:
                k = ease(e / 0.3); yy = 300 + j * 150 + (1 - k) * 80
                d.rounded_rectangle([140, yy - 50, 580, yy + 50], 12, fill=PAPER); d.text((360, yy), lab, font=font(36), fill=INK, anchor="mm")
                s("slide_up", T(9, w), key=("pr", j))
        tag(im, "SES PREUVES", 360, 180, tt - T(9, "preuves"), GOLD, INK, 38, -3)
    elif name == "control":   # « En cas de contrôle, il doit pouvoir tout justifier. »
        d = office(im, tt, True, 0.35)
        folder(d, 360, 600, 1.2)
        for j, lab in enumerate(("CARTE GRISE", "JOURS TRAVAILLÉS", "CALCUL")):
            yy = 300 + j * 150; d.rounded_rectangle([140, yy - 50, 580, yy + 50], 12, fill=PAPER); d.text((340, yy), lab, font=font(34), fill=INK, anchor="mm")
        mx = 360 + 160 * math.sin(lt * 2.2); my = 450 + 120 * math.sin(lt * 1.3)
        magnifier(d, mx, my, 1.0); s("whoosh", s0)
        c = tt - T(9, "justifier")
        if c > 0:
            for j in range(3): P.checkbox(d, 545, 300 + j * 150, 26, min(1, (c - j * 0.12) / 0.25)) if c - j * 0.12 > 0 else None
            s("ui_tick", T(9, "justifier")); tag(im, "TOUT JUSTIFIER", 360, 900, c, MINT, WHITE, 40, 2)
        tag(im, "CONTRÔLE", 360, 180, tt - T(9, "contrôle"), CORAL, WHITE, 38, -3)
    # ---------- clip 10 ----------
    elif name == "share":   # « Envoie ça à quelqu'un qui prend sa voiture tous les jours. »
        d = road_bg(im, tt, 0.1, lt)
        x0, y0, x1, y1 = P.phone(d, 200, 560, 0.7, (40, 60, 90))
        d.rounded_rectangle([x0 + 14, y0 + 40, x1 - 14, y0 + 110], 16, fill=GOLD); d.text(((x0 + x1) / 2, y0 + 75), "frais réels", font=font(24), fill=INK, anchor="mm")
        pressed = lt > 0.35
        d.rounded_rectangle([x0 + 30, y1 - 110, x1 - 30, y1 - 40], 30, fill=(120, 120, 130) if pressed else CAFB)
        d.text(((x0 + x1) / 2, y1 - 75), "ENVOYÉ" if pressed else "ENVOYER", font=font(26), fill=WHITE, anchor="mm")
        if pressed: s("click", s0 + 0.35)
        a = tt - T(10, "voiture")
        if a > 0: car(d, 520, FLOOR + 60, 0.7, CARC, lt); s("ding", T(10, "voiture"))
        E.slam_text(im, "ENVOIE ÇA", 360, 170, lt - 0.02, 72, GOLD, -4); s("slam", s0)
        tag(im, "À QUI PREND SA VOITURE", 360, 900, tt - T(10, "jours"), WHITE, INK, 30, 2)
    elif name == "askyou":   # « Et toi, tu fais combien de kilomètres pour aller travailler ? »
        d = map_bg(im, tt, 0.3)
        house_icon(d, 360, 560, 0.9, (196, 160, 120))
        E.slam_text(im, "ET TOI ?", 360, 200, lt - 0.02, 84, GOLD, -3); s("slam", s0)
        tag(im, "COMBIEN DE KM ?", 360, 820, tt - T(10, "combien"), WHITE, INK, 38, 3); s("pop", T(10, "combien"))
    elif name == "comment":   # « Dis-le en commentaire, et abonne-toi. »
        d = road_bg(im, tt, 0.1)
        malik(d, 160, FLOOR + 40, 380, "happy", "smile", 0.6)
        k = back((lt - 0.05) / 0.3)
        if k > 0.1:
            cx, cy = 490, 440
            d.rounded_rectangle([cx - 140 * k, cy - 100 * k, cx + 140 * k, cy + 80 * k], int(40 * k), fill=WHITE)
            d.polygon([(cx - 60 * k, cy + 78 * k), (cx - 100 * k, cy + 140 * k), (cx - 10 * k, cy + 78 * k)], fill=WHITE)
            d.text((cx, cy - 10), "… KM", font=font(int(54 * min(1, k))), fill=INK, anchor="mm")
            s("plop", s0 + 0.05)
        tag(im, "DIS-LE EN COMMENTAIRE", 360, 200, lt - 0.05, GOLD, INK, 32, -2)
        a = tt - T(10, "abonne")
        if a > 0:
            kb = back(a / 0.2); pressed = a > 0.28; cx, cy = 490, 700
            if kb > 0.1:
                d.rounded_rectangle([cx - 160 * kb, cy - 55 * kb, cx + 160 * kb, cy + 55 * kb], int(28 * kb), fill=(120, 120, 130) if pressed else RECRED)
                d.text((cx, cy), "ABONNÉ" if pressed else "S'ABONNER", font=font(int(38 * min(1, kb))), fill=WHITE, anchor="mm")
            if pressed: s("click", T(10, "abonne") + 0.28); s("sparkle", T(10, "abonne") + 0.3)
    else:   # loop : « Parce que l'option par défaut, ce n'est pas toujours celle qui t'arrange. » → case cochée, puis la voiture repart (renvoie au hook)
        b = tt - T(10, "toujours")
        if b < 0.9:
            d = office(im, tt, True, 0.3)
            tax_form(d, 360, 540, 1.15, 1.0 if b < 0 else 0.0, max(0, b / 0.3), x0=max(0, b / 0.3), hl=1 if b > 0 else 0)
            tag(im, "PAR DÉFAUT ?", 360, 230, lt - 0.05, WHITE, INK, 36, -3); s("riser", s0)
            if b > 0: s("ui_tick", T(10, "toujours"))
        else:
            d = map_bg(im, tt); map_icons(d)
            draw_route(d, ease((b - 0.9) / 1.6) * 0.3); s("whoosh", T(10, "toujours") + 0.9); s("cine_hit", T(10, "arrange"))
    return im

import light_kit as LK
from light_kit import grade_light
_SEEN = []
def _rec(fn):
    def w(*a, **k): _SEEN.append(fn.__name__); return fn(*a, **k)
    w.__name__ = fn.__name__; return w
night, stage, road_bg, map_bg, resto, cafe, meeting, office = (_rec(f) for f in (LK.night, LK.stage, LK.road_bg, LK.map_bg, LK.resto, LK.cafe, LK.meeting, LK.office))   # D-019 : décors clairs

def scene(V, name, im, lt, dur, tt, s0):
    return grade_light(scene_raw(V, name, im, lt, dur, tt, s0))

V = RB.Video("audio_X23", PLAN_DEF, KEYW, scene, hold=HOLD, bpm=88)
V.recut = False
V.light = True; V.hook_style = "iris"
_KIND = {'road_bg': 'street', 'night': 'home', 'office': 'home', 'map_bg': 'none', 'stage': 'none'}
class _Stub: sfx = staticmethod(lambda *a, **k: None); hook_sounds = staticmethod(lambda *a, **k: None); T = V.T
def _deco(a, nm, b):   # décor réellement utilisé par le plan (passe à blanc à mi-plan)
    _SEEN.clear(); t = (a + b) / 2
    try: scene_raw(_Stub, nm, Image.new("RGB", (W, H)), t - a, b - a, t, a)
    except Exception: pass
    return _SEEN[0] if _SEEN else ""
V.bed = [(a, b, _KIND.get(_deco(a, nm, b), "none")) for a, nm, k, b in V.PLANS]; V.bed_gain = 0.45   # D-020
V.score = [(0.0, V.TOTAL, 0.8)]; V.score_kind = "bright"; V.score_gain = 0.22
if __name__ == "__main__":
    V.render(sys.argv[1])
