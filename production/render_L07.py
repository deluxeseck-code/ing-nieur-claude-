"""EXPLIQUÉ PAR SAMI n° 7 — « Crains le regret, pas l'échec », style « Lumière noire » (05/12/2026).

Ambiance inspirée du FORMAT de la vidéo de référence (fond noir, pictogrammes blancs lumineux, étiquette en haut,
compteurs, nappe sonore sombre) : dessins, textes et script sont les nôtres. Voix : audio_X10 (déjà générée, 0 crédit).
Rendu natif 1080 × 1920 (hires). Source : Gilovich et Medvec (1995), Psychological Review 102(2).
Tout est dessiné par code (D-001). Pas de HUD, pas de barre de progression, pas d'écran de fin.
Usage : python3 render_L07.py SORTIE.mp4
"""
import math, os, random, subprocess, sys, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import rec_base as RB                     # minutage, plans (importé AVANT hires)
import hires as HR                        # rendu natif 1080p
from PIL import Image, ImageDraw, ImageChops, ImageFilter
import fx

W, H, FPS = 720, 1280, 30
FLOOR = 900
font = RB.E.font
def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def back(x):
    x = max(0.0, min(1.0, x)); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def g(v, a=1.0): v = int(max(0, min(255, v * a))); return (v, v, v)

PLAN_DEF = [(0, None, 1, "hook"), (0, "Mauvaise", 1, "scale"),
            (1, None, 1, "desk"), (1, "idée", 1, "idea"),
            (2, None, 1, "doors"), (2, "L'échec", 1, "doors2"),
            (3, None, 1, "list"), (3, "rigolent", 1, "laugh"),
            (4, None, 1, "hourglass"), (4, "paie", 1, "bill"),
            (5, None, 1, "study"), (5, "moment", 1, "bars"), (5, "années", 1, "curves"),
            (6, None, 1, "stairs"), (6, "regret", 1, "clock"),
            (7, None, 1, "exercise"), (7, "soixante", 1, "old"),
            (8, None, 1, "shadow"), (8, "attention", 1, "cliff"),
            (9, None, 1, "plan"),
            (10, None, 1, "choose"), (10, "quoi", 1, "final")]
PILL = {"scale": "LA MAUVAISE PEUR", "desk": "UNE VIE CONFORTABLE", "idea": "UNE IDÉE QUI REVIENT",
        "doors": "DEUX PEURS, DEUX DIRECTIONS", "doors2": "DEUX PEURS, DEUX DIRECTIONS", "list": "CE QUE L'ÉCHEC CALCULE",
        "laugh": "CE QUE L'ÉCHEC CALCULE", "hourglass": "LE REGRET NE FAIT AUCUN BRUIT", "bill": "IL SE PAIE PLUS TARD",
        "study": "CE QUE DISENT LES CHERCHEURS", "bars": "SUR LE MOMENT", "curves": "AVEC LES ANNÉES",
        "stairs": "UN ÉCHEC SE CORRIGE", "clock": "UN REGRET, NON", "exercise": "L'EXERCICE", "old": "KARIM À 60 ANS",
        "shadow": "CETTE IMAGE LE POUSSE", "cliff": "MAIS PAS DANS LE VIDE", "plan": "SON PLAN PRUDENT",
        "choose": "LA PEUR NE DISPARAÎT JAMAIS", "final": "À TOI"}
KEYW = {"peur", "d'échouer", "mauvaise", "cher", "karim", "job", "salaire", "idée", "business", "peurs", "l'échec", "reste",
        "regret", "vas-y", "centime", "économies", "fondent", "rigolent", "bruit", "rien", "tard", "cornell", "fait",
        "années", "tenté", "échec", "leçon", "repars", "corriger", "exercice", "soixante", "bureau", "si", "risque",
        "vide", "garde", "teste", "week-end", "perdre", "euro", "jamais", "choisis", "décide", "commentaire", "abonne-toi"}
HOLD = {0: 0.3, 2: 0.2, 4: 0.3, 5: 0.4, 6: 0.3, 7: 0.4, 8: 0.2, 9: 0.3}

def _noscene(*a): return a[1]
V = RB.Video("audio_X10", [(k, f, n, s) for k, f, n, s in PLAN_DEF], KEYW, _noscene, hold=HOLD, bpm=72)
T, sfx = V.T, V.sfx

# ---------------- fond : noir, trame de points, halo en haut, vignettage (précalculé en taille physique) ----------------
_BG = None
def background():
    global _BG
    if _BG is None:
        PW, PH = HR.P(W), HR.P(H)
        yy, xx = np.mgrid[0:PH, 0:PW] / HR.S
        a = np.full((PH, PW), 7.0)
        a += 34 * np.exp(-(((xx - W / 2) / 260) ** 2 + ((yy - 120) / 230) ** 2))        # halo doux en haut
        dots = ((np.mod(xx, 26) < 1.6) & (np.mod(yy, 26) < 1.6)).astype(float) * 10      # trame de points
        a += dots
        a *= 1 - 0.45 * np.clip(((xx - W / 2) / (W * 0.8)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2, 0, 1)
        _BG = Image.fromarray(np.clip(np.stack([a, a, a * 1.04], -1), 0, 255).astype(np.uint8))
    return _BG

GRAIN = [np.random.default_rng(s).normal(0, 3.5, (HR.P(H), HR.P(W), 1)).astype(np.float32) for s in range(4)]

def floor_line(d, a=1.0, labels=()):
    for x in range(20, W - 20, 22): d.line([(x, FLOOR), (x + 11, FLOOR)], fill=g(120, a), width=2)
    for x, lab in labels: d.text((x, FLOOR + 26), lab, font=font(13, 600), fill=g(150, a), anchor="mm")

# ---------------- pictogrammes ----------------
def fig(d, x, feet, h=260, v=245, a=1.0, tie=False, old=False, sit=False, tilt=0.0, arms=None, now=0.0):
    br = 1 + 0.012 * math.sin(now * 2.3 + x * 0.01)
    if sit: feet -= h * 0.18
    r = h * 0.16; bw = h * 0.40; bt = feet - h * 0.60 * br
    hx = x + tilt * 0.5; hy = bt - r * 1.15 - (h * 0.04 if old else 0)
    if old: hx += 6; hy += 8
    col = g(v, a)
    d.rounded_rectangle([x - bw / 2, bt, x + bw / 2, feet + (0 if not sit else -h * 0.05)], int(bw * 0.42), fill=col)
    d.rectangle([x - bw / 2, (bt + feet) / 2, x + bw / 2, feet + (0 if not sit else -h * 0.05)], fill=col)
    d.ellipse([hx - r, hy - r, hx + r, hy + r], fill=col)
    if tie:
        d.polygon([(x - 7, bt + 4), (x + 7, bt + 4), (x + 4, bt + 18), (x, bt + 50), (x - 4, bt + 18)], fill=g(20, a))
    if arms:   # bras tendus (tir à la corde…)
        for sgn, ang in arms:
            ex, ey = x + sgn * bw * 0.45, bt + h * 0.12
            d.line([(ex, ey), (ex + sgn * h * 0.32 * math.cos(ang), ey + h * 0.32 * math.sin(ang))], fill=col, width=int(h * 0.07))
    return hx, hy, r

def outline_rect(d, box, a=1.0, v=235, w=3, r=6): d.rounded_rectangle(box, r, outline=g(v, a), width=w)

def desk(d, x, a=1.0, screen=0.0):
    c = g(230, a)
    d.line([(x - 110, FLOOR - 120), (x + 110, FLOOR - 120)], fill=c, width=4)
    d.line([(x - 95, FLOOR - 120), (x - 95, FLOOR)], fill=c, width=3); d.line([(x + 95, FLOOR - 120), (x + 95, FLOOR)], fill=c, width=3)
    outline_rect(d, [x - 50, FLOOR - 205, x + 50, FLOOR - 135], a, 230, 3, 6)
    if screen: d.rounded_rectangle([x - 44, FLOOR - 199, x + 44, FLOOR - 141], 4, fill=g(200 * screen, a))
    d.line([(x, FLOOR - 135), (x, FLOOR - 120)], fill=c, width=3)

def chair(d, x, a=1.0):
    c = g(200, a)
    d.line([(x - 30, FLOOR - 70), (x + 34, FLOOR - 70)], fill=c, width=4); d.line([(x - 30, FLOOR - 70), (x - 34, FLOOR - 170)], fill=c, width=4)
    d.line([(x, FLOOR - 70), (x, FLOOR - 20)], fill=c, width=3); d.line([(x - 26, FLOOR - 4), (x + 26, FLOOR - 4)], fill=c, width=3)

def pill(im, txt, a):
    if a <= 0 or not txt: return
    d = ImageDraw.Draw(im); f = font(21, 800)
    sp = 2.2; tw = sum(f.getlength(c) + sp for c in txt) - sp
    x0, y = W / 2 - tw / 2, 150
    d.rounded_rectangle([x0 - 20, y - 20, x0 + tw + 20, y + 20], 20, fill=g(245, a))
    x = x0
    for c in txt: d.text((x, y), c, font=f, fill=g(25), anchor="lm"); x += f.getlength(c) + sp

def bigtext(d, txt, cx, cy, size, a=1.0, v=250, w=800):
    d.text((cx, cy), txt, font=font(size, w), fill=g(v, a), anchor="mm")

def counter_txt(d, label, val, cx, cy, a=1.0, size=64):
    d.text((cx, cy - size * 0.75), label, font=font(15, 600), fill=g(200, a), anchor="mm")
    d.text((cx, cy), val, font=font(size), fill=g(250, a), anchor="mm")

def card(d, cx, cy, w, h, lines, a=1.0, head=None):
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 14, fill=g(14, 1), outline=g(235, a), width=3)
    y = cy - h / 2 + 30
    if head: d.text((cx, y), head, font=font(13, 600), fill=g(170, a), anchor="mm"); y += 30
    for ln in lines: d.text((cx, y), ln, font=font(24), fill=g(245, a), anchor="mm"); y += 34

def bubble(d, cx, cy, txt, a=1.0, size=30):
    f = font(size); tw = f.getlength(txt); w, h = tw + 44, size * 1.9
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], int(h / 2), outline=g(235, a), width=3)
    for j, (dx, dy, rr) in enumerate(((-w * 0.3, h * 0.75, 9), (-w * 0.38, h * 1.15, 6))):
        d.ellipse([cx + dx - rr, cy + dy - rr, cx + dx + rr, cy + dy + rr], outline=g(235, a), width=3)
    d.text((cx, cy), txt, font=f, fill=g(245, a), anchor="mm")

def hourglass(d, x, y, s, p, a=1.0):
    w, h = 90 * s, 150 * s; c = g(235, a)
    d.line([(x - w, y - h), (x + w, y - h)], fill=c, width=5); d.line([(x - w, y + h), (x + w, y + h)], fill=c, width=5)
    d.line([(x - w * 0.8, y - h), (x - 6, y), (x - w * 0.8, y + h)], fill=c, width=3); d.line([(x + w * 0.8, y - h), (x + 6, y), (x + w * 0.8, y + h)], fill=c, width=3)
    top = 1 - p
    if top > 0.03: d.polygon([(x - w * 0.7 * top, y - h * top * 0.9), (x + w * 0.7 * top, y - h * top * 0.9), (x, y - 4)], fill=g(220, a))
    if p > 0.03: d.polygon([(x - w * 0.75, y + h - 2), (x + w * 0.75, y + h - 2), (x, y + h - h * 0.75 * p)], fill=g(220, a))
    if 0.03 < p < 0.97: d.line([(x, y), (x, y + h - h * 0.75 * p)], fill=g(220, a), width=2)

def clock(d, x, y, r, hours, a=1.0):
    c = g(235, a); d.ellipse([x - r, y - r, x + r, y + r], outline=c, width=4)
    for j in range(12):
        an = j * math.pi / 6; d.line([(x + math.sin(an) * r * 0.82, y - math.cos(an) * r * 0.82), (x + math.sin(an) * r * 0.92, y - math.cos(an) * r * 0.92)], fill=c, width=3)
    ah = hours / 12 * 2 * math.pi; am = (hours % 1) * 2 * math.pi
    d.line([(x, y), (x + math.sin(ah) * r * 0.5, y - math.cos(ah) * r * 0.5)], fill=c, width=6)
    d.line([(x, y), (x + math.sin(am) * r * 0.75, y - math.cos(am) * r * 0.75)], fill=c, width=4)

def check(d, x, y, s, p, a=1.0):
    outline_rect(d, [x - s, y - s, x + s, y + s], a, 235, 3, int(s * 0.3))
    p = min(1.0, max(0.0, p))
    if p > 0:
        q = min(1, p * 2); r = max(0, p * 2 - 1)
        d.line([(x - s * 0.55, y), (x - s * 0.55 + s * 0.4 * q, y + s * 0.45 * q)], fill=g(250, a), width=int(s * 0.25))
        if r > 0: d.line([(x - s * 0.15, y + s * 0.45), (x - s * 0.15 + s * 0.75 * r, y + s * 0.45 - s * 0.95 * r)], fill=g(250, a), width=int(s * 0.25))

def fade(lt, t0=0.0, dur=0.35): return ease((lt - t0) / dur)
def slide(lt, t0=0.0, dist=24): return dist * (1 - ease((lt - t0) / 0.4))

# ---------------- scènes ----------------
def scene(name, d, im, lt, dur, tt, s0):
    s = sfx
    def tick_at(t, key=None): s("ui_tick", t, key)
    if name == "hook":
        p = ease(min(1.0, tt / 1.5))
        sh = 1.0 + 0.25 * p   # l'ombre (Karim à 60 ans) grandit derrière lui
        fig(d, 210, FLOOR + 10, 460 * sh, 46, 1.0, now=tt)
        floor_line(d, 1.0, [(250, "ÉCHEC"), (520, "REGRET")])
        fig(d, 470, FLOOR, 230, 250, 1.0, tie=True, now=tt)
        counter_txt(d, "ÂGE DE KARIM", f"{30 + int(30 * p)} ANS", 470, 560, 1.0, 54)
        bigtext(d, "PEUR D'ÉCHOUER ?", 360, 300, 56 if lt > 0.12 else 56 + 26 * (1 - lt / 0.12), 1.0)
        a = lt - 0.32
        if a > 0:
            bigtext(d, "ÉCHEC", 200, 360, 40, 0.6); d.line([(125, 360), (275, 360)], fill=g(250), width=6)
            bigtext(d, "REGRET", 480, 360, 52 + 40 * max(0, 1 - a / 0.12), 1.0)
        s("cine_hit", 0.0); s("heartbeat", 0.05); s("counter", 0.05); s("slam", 0.32); s("ui_tick", 0.34, "h1"); s("heartbeat", 1.05, "hb2")
    elif name == "scale":   # balance : l'échec léger, le regret lourd
        floor_line(d, 1.0)
        tilt = 0.28 * ease((tt - T(0, "coûte")) / 0.8) if tt > T(0, "coûte") else 0.0
        cx, cy = 360, 560; L = 220
        d.line([(cx, cy), (cx, FLOOR)], fill=g(220), width=5); d.polygon([(cx - 50, FLOOR), (cx + 50, FLOOR), (cx, FLOOR - 40)], outline=g(220), width=3)
        lx, ly = cx - L * math.cos(tilt), cy - L * math.sin(tilt); rx, ry = cx + L * math.cos(tilt), cy + L * math.sin(tilt)
        d.line([(lx, ly), (rx, ry)], fill=g(240), width=6); d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=g(250))
        for (px, py, lab, v) in ((lx, ly, "ÉCHEC", 170), (rx, ry, "REGRET", 250)):
            d.line([(px - 60, py + 120), (px, py), (px + 60, py + 120)], fill=g(200), width=2)
            d.arc([px - 70, py + 80, px + 70, py + 160], 0, 180, fill=g(235), width=4)
            d.text((px, py + 180), lab, font=font(26), fill=g(v), anchor="mm")
        if tt > T(0, "coûte"): s("cine_hit", T(0, "coûte"), "sc"); bigtext(d, "BIEN PLUS CHER", 360, 340, 44, fade(tt, T(0, "coûte") + 0.2))
        tick_at(s0 + 0.05)
    elif name in ("desk", "idea"):
        floor_line(d, 1.0)
        chair(d, 230); desk(d, 420, 1.0, 0.6 if name == "idea" else 0.3)
        hx, hy, r = fig(d, 250, FLOOR, 230, 250, 1.0, tie=True, sit=True, now=tt)
        if name == "desk":
            for j, (lab, w) in enumerate((("BON JOB", "job"), ("BON SALAIRE", "salaire"))):
                a = fade(tt, T(1, w)); y = 380 + j * 70 + slide(tt - T(1, w))
                if a > 0: d.text((520, y), lab, font=font(30), fill=g(245, a), anchor="mm"); tick_at(T(1, w))
            d.text((250, hy - r - 40), "KARIM", font=font(18, 600), fill=g(210, fade(lt, 0.1)), anchor="mm"); tick_at(s0 + 0.1)
        else:
            on = fade(lt, 0.1, 0.25)
            bx, by = hx, hy - r - 90
            d.ellipse([bx - 26, by - 30, bx + 26, by + 22], outline=g(250, 0.5 + 0.5 * on), width=4, fill=g(250, on))
            d.line([(bx - 12, by + 30), (bx + 12, by + 30)], fill=g(220), width=4)
            if on > 0: s("shimmer", s0 + 0.1)
            a = fade(tt, T(1, "lancer"))
            if a > 0:
                card(d, 470, 470 + slide(tt - T(1, "lancer")), 340, 130, ["SON PROPRE", "BUSINESS"], a, "L'IDÉE"); s("piano", T(1, "lancer"))
    elif name in ("doors", "doors2"):
        floor_line(d, 1.0, [(130, "PEUR DE L'ÉCHEC"), (590, "PEUR DU REGRET")])
        # gauche : fauteuil (rester) ; droite : porte ouverte avec lumière (avancer)
        c = g(220); x = 130
        d.rounded_rectangle([x - 70, FLOOR - 120, x + 70, FLOOR - 40], 18, outline=c, width=4); d.rounded_rectangle([x - 70, FLOOR - 190, x + 70, FLOOR - 110], 18, outline=c, width=4)
        d.line([(x - 60, FLOOR - 40), (x - 60, FLOOR)], fill=c, width=4); d.line([(x + 60, FLOOR - 40), (x + 60, FLOOR)], fill=c, width=4)
        x = 590; d.rectangle([x - 55, FLOOR - 230, x + 55, FLOOR], outline=g(235), width=4)
        d.polygon([(x - 55, FLOOR - 230), (x - 10, FLOOR - 210), (x - 10, FLOOR - 10), (x - 55, FLOOR)], fill=g(30), outline=g(200), width=3)
        d.polygon([(x - 10, FLOOR - 210), (x + 55, FLOOR - 230), (x + 55, FLOOR), (x - 10, FLOOR - 10)], fill=g(235))
        sway = 30 * math.sin(tt * 2.6)
        fig(d, 360 + sway, FLOOR, 230, 250, 1.0, tie=True, arms=[(-1, math.pi - 0.15 + 0.1 * math.sin(tt * 2.6)), (1, 0.15 - 0.1 * math.sin(tt * 2.6))], now=tt)
        d.line([(190, FLOOR - 140), (360 + sway - 80, FLOOR - 145)], fill=g(200), width=3); d.line([(360 + sway + 80, FLOOR - 145), (535, FLOOR - 140)], fill=g(200), width=3)
        if int(lt * 2.6 / math.pi * 2) != int((lt - 1 / 30) * 2.6 / math.pi * 2): s("whoosh", tt, ("sw", round(tt, 1)))
        if name == "doors2":
            for (lab, w, x) in (("« RESTE »", "reste", 150), ("« VAS-Y »", "vas-y", 570)):
                a = fade(tt, T(2, w))
                if a > 0: bigtext(d, lab, x, 520 + slide(tt - T(2, w)), 40, a); tick_at(T(2, w))
    elif name in ("list", "laugh"):
        floor_line(d, 1.0)
        if name == "list":
            fig(d, 150, FLOOR, 220, 250, 1.0, tie=True, now=tt)
            items = [("PLUS DE SALAIRE", "salaire"), ("ÉCONOMIES QUI FONDENT", "économies")]
            for j, (lab, w) in enumerate(items):
                a = fade(tt, T(3, w))
                if a <= 0: continue
                y = 370 + j * 110 + slide(tt - T(3, w)); tick_at(T(3, w))
                d.rounded_rectangle([250, y - 38, 680, y + 38], 14, outline=g(235, a), width=3)
                d.text((280, y), "–", font=font(34), fill=g(245, a), anchor="lm"); d.text((320, y), lab, font=font(24), fill=g(245, a), anchor="lm")
            a = tt - T(3, "fondent")
            if a > -0.5:
                lvl = 1 - 0.75 * ease(a / 1.2) if a > 0 else 1
                d.rounded_rectangle([420, 620, 640, 660], 10, outline=g(220), width=3); d.rounded_rectangle([424, 624, 424 + 212 * lvl, 656], 8, fill=g(235))
                d.text((530, 690), "ÉPARGNE", font=font(15, 600), fill=g(190), anchor="mm")
                if a > 0: s("counter", T(3, "fondent"))
            d.text((150, 560), "AU CENTIME", font=font(18, 600), fill=g(220, fade(tt, T(3, "centime"))), anchor="mm")
        else:
            fig(d, 360, FLOOR, 240, 250, 1.0, tie=True, now=tt)
            for j, x in enumerate((110, 220, 500, 610)):
                fig(d, x, FLOOR, 190, 140, 1.0, now=tt + j)
                a = fade(lt, 0.1 + j * 0.1)
                if a > 0: bubble(d, x, 560 - (j % 2) * 50 + 4 * math.sin(tt * 8 + j), "HA HA", a, 20); tick_at(s0 + 0.1 + j * 0.1, ("hh", j))
            s("laugh", s0 + 0.1)
    elif name in ("hourglass", "bill"):
        floor_line(d, 1.0)
        if name == "hourglass":
            hourglass(d, 360, 560, 1.15, min(1.0, lt / max(1.0, dur)))
            d.text((360, 800), "0 € AUJOURD'HUI", font=font(26), fill=g(245, fade(tt, T(4, "rien"))), anchor="mm")
            if tt > T(4, "rien"): tick_at(T(4, "rien"))
            s("shimmer", s0 + 0.05)
        else:
            fig(d, 180, FLOOR, 220, 250, 1.0, tie=True, now=tt)
            a = fade(lt, 0.1); y = 520 + slide(lt, 0.1, 60)
            card(d, 470, y, 330, 170, ["À PAYER :", "PLUS TARD"], a, "LA FACTURE DU REGRET"); s("piano", s0 + 0.1)
    elif name in ("study", "bars", "curves"):
        floor_line(d, 1.0)
        if name == "study":
            card(d, 360, 500 + slide(lt, 0.05, 30), 480, 170, ["UNIVERSITÉ", "CORNELL"], fade(lt, 0.05), "DES CHERCHEURS L'ONT OBSERVÉ")
            d.text((360, 640), "Gilovich & Medvec, Psychological Review, 1995", font=font(17, 600), fill=g(190, fade(lt, 0.4)), anchor="mm")
            s("piano", s0 + 0.05)
        elif name == "bars":
            for j, (lab, v, col) in enumerate((("CE QU'ON A FAIT", 1.0, 245), ("CE QU'ON N'A PAS TENTÉ", 0.42, 130))):
                x = 250 + j * 220; hgt = 330 * v * ease((lt - 0.2 - j * 0.15) / 0.6)
                d.rounded_rectangle([x - 55, FLOOR - 10 - hgt, x + 55, FLOOR - 10], 10, fill=g(col))
                d.text((x, FLOOR + 30), lab, font=font(15, 600), fill=g(200), anchor="mm")
                if lt > 0.2 + j * 0.15: tick_at(s0 + 0.2 + j * 0.15, ("b", j))
            d.text((360, 470), "regret ressenti (schéma)", font=font(17, 600), fill=g(170), anchor="mm")
        else:
            x0, x1, base = 90, 650, FLOOR - 20
            d.line([(x0, 300), (x0, base), (x1, base)], fill=g(150), width=3)
            p = ease(lt / 2.2); n = max(2, int(60 * p))
            fait = [(x0 + j * (x1 - x0) / 59, base - 330 + j * 3.5) for j in range(60)]
            pas = [(x0 + j * (x1 - x0) / 59, base - 120 - j * 7.0) for j in range(60)]
            d.line(fait[:n], fill=g(140), width=5); d.line(pas[:n], fill=g(250), width=7)
            ex, ey = pas[n - 1]; d.ellipse([ex - 9, ey - 9, ex + 9, ey + 9], fill=g(255))
            if int(lt * 10) != int((lt - 1 / 30) * 10) and p < 1: s("ui_tick", tt, ("c", int(tt * 10)))
            d.text((x1, base + 26), "LE TEMPS", font=font(14, 600), fill=g(170), anchor="rm")
            if tt > T(5, "tenté"): d.text((ex - 10, ey - 40), "JAMAIS TENTÉ", font=font(24), fill=g(250, fade(tt, T(5, "tenté"))), anchor="rm"); s("piano", T(5, "tenté"))
            d.text((fait[n - 1][0] - 10, fait[n - 1][1] + 30), "CE QU'ON A FAIT", font=font(15, 600), fill=g(150, fade(lt, 0.5)), anchor="rm")
    elif name in ("stairs", "clock"):
        floor_line(d, 1.0)
        if name == "stairs":
            for j in range(5): d.line([(120 + j * 100, FLOOR - j * 70), (220 + j * 100, FLOOR - j * 70), (220 + j * 100, FLOOR - (j + 1) * 70)], fill=g(220), width=4)
            st = 1 + 2.5 * ease((lt - 0.7) / 1.6) if lt > 0.5 else 1.4 - 0.4 * ease(lt / 0.4)
            k = int(st); x = 170 + st * 100; feet = FLOOR - k * 70
            fig(d, x, feet, 170, 250, 1.0, tie=True, tilt=25 if lt < 0.5 else 0, now=tt)
            if lt < 0.1: s("fall", s0)
            d.text((360, 400), "UN ÉCHEC = UNE LEÇON", font=font(32), fill=g(245, fade(tt, T(6, "leçon"))), anchor="mm")
            if tt > T(6, "leçon"): tick_at(T(6, "leçon"))
        else:
            clock(d, 360, 540, 160, 11.92)
            bigtext(d, "TROP TARD", 360, 790, 64 + 40 * max(0, 1 - (tt - T(6, "tard")) / 0.12) if tt > T(6, "tard") else 64, 1.0 if tt > T(6, "tard") else 0)
            if tt > T(6, "tard"): s("cine_hit", T(6, "tard"), "tt")
    elif name in ("exercise", "old"):
        floor_line(d, 1.0)
        chair(d, 230); desk(d, 420, 1.0, 0.3)
        if name == "exercise":
            hx, hy, r = fig(d, 250, FLOOR, 230, 250, 1.0, tie=True, sit=True, now=tt)
            d.text((hx, hy - r - 50), "?", font=font(54), fill=g(240, fade(lt, 0.3)), anchor="mm"); tick_at(s0 + 0.3)
        else:
            hx, hy, r = fig(d, 250, FLOOR, 215, 120, 1.0, tie=True, sit=True, old=True, now=tt)
            d.line([(hx - 40, hy + 40), (hx - 70, FLOOR)], fill=g(150), width=4); d.arc([hx - 58, hy + 26, hx - 30, hy + 54], 180, 360, fill=g(150), width=4)   # canne
            counter_txt(d, "ÂGE", f"{min(60, 30 + int(30 * ease(lt / 0.9)))} ANS", 520, 340, 1.0, 50)
            if lt < 0.9: s("counter", s0)
            if tt > T(7, "si"): bubble(d, 470, 470, "et si… ?", fade(tt, T(7, "si")), 38); s("piano", T(7, "si"))
    elif name in ("shadow", "cliff"):
        floor_line(d, 1.0)
        if name == "shadow":
            fig(d, 300, FLOOR + 10, 600, 44, fade(lt, 0, 0.6), now=tt)
            fig(d, 430, FLOOR, 230, 250, 1.0, tie=True, now=tt)
            d.text((360, 330), "PLUS PEUR", font=font(46), fill=g(250, fade(lt, 0.1)), anchor="mm")
            d.text((360, 390), "QUE LE RISQUE", font=font(28), fill=g(200, fade(lt, 0.3)), anchor="mm")
            s("heartbeat", s0 + 0.05); s("heartbeat", s0 + 1.0, "hb3")
        else:
            d.line([(0, FLOOR), (430, FLOOR)], fill=g(0), width=8)
            d.line([(20, FLOOR - 1), (430, FLOOR - 1)], fill=g(230), width=4); d.line([(430, FLOOR), (440, 1000)], fill=g(230), width=4)
            x = 395 - 140 * ease((lt - 0.4) / 0.5)
            fig(d, x, FLOOR - 2, 230, 250, 1.0, tie=True, now=tt)
            if lt > 0.4: s("whoosh", s0 + 0.4)
            d.text((570, 960), "LE VIDE", font=font(18, 600), fill=g(110), anchor="mm")
    elif name == "plan":
        floor_line(d, 1.0)
        for j, (lab, w) in enumerate((("IL GARDE SON SALAIRE", "garde"), ("IL TESTE LE SOIR ET LE WEEK-END", "teste"), ("UNE PERTE MAXIMUM, FIXÉE AVANT", "fixe"))):
            a = fade(tt, T(9, w)); y = 380 + j * 130 + slide(tt - T(9, w))
            if a <= 0: continue
            check(d, 100, y, 28, (tt - T(9, w) - 0.15) / 0.35, a); s("ui_tick", T(9, w) + 0.15, ("pl", j))
            d.text((150, y), lab, font=font(24), fill=g(245, a), anchor="lm")
        if tt > T(9, "euro"): d.text((360, 790), "PAS UN EURO DE PLUS", font=font(30), fill=g(250, fade(tt, T(9, "euro"))), anchor="mm"); s("piano", T(9, "euro"))
    elif name in ("choose", "final"):
        floor_line(d, 1.0)
        if name == "choose":
            fig(d, 360, FLOOR, 240, 250, 1.0, tie=True, now=tt)
            fig(d, 200, FLOOR + 6, 380, 40, 1.0, now=tt); fig(d, 540, FLOOR + 6, 300, 40, 1.0, now=tt)
            d.text((200, 470), "ÉCHEC", font=font(20, 600), fill=g(150), anchor="mm"); d.text((540, 520), "REGRET", font=font(20, 600), fill=g(150), anchor="mm")
            a = fade(tt, T(10, "choisis"))
            if a > 0: bigtext(d, "TU CHOISIS", 360, 330, 54, a); d.text((360, 390), "LAQUELLE DÉCIDE", font=font(26), fill=g(210, a), anchor="mm"); s("piano", T(10, "choisis"))
        else:
            fig(d, 200, FLOOR, 240, 250, 1.0, tie=True, now=tt)
            bubble(d, 450, 360, "ton « et si » ?", fade(lt, 0.05), 34); tick_at(s0 + 0.05)
            a = fade(tt, T(10, "commentaire"))
            if a > 0: d.text((460, 470), "DIS-LE EN COMMENTAIRE", font=font(22), fill=g(230, a), anchor="mm"); tick_at(T(10, "commentaire"))
            t_ab = T(10, "abonne"); a = tt - t_ab
            if a >= 0:
                sc = back(a / 0.3)
                d.rounded_rectangle([460 - 140 * sc, 620 - 36 * sc, 460 + 140 * sc, 620 + 36 * sc], int(36 * sc), fill=g(250))
                if sc > 0.9: d.text((460, 620), "ABONNE-TOI", font=font(32), fill=g(15), anchor="mm")
                s("cine_hit", t_ab); s("shimmer", t_ab + 0.05)
            d.text((360, 1180), "Histoire inventée. Contenu éducatif, pas un conseil financier.", font=font(17, 600), fill=g(200), anchor="mm")
            d.text((360, 1206), "Étude : Gilovich & Medvec, Psychological Review, 1995.", font=font(17, 600), fill=g(200), anchor="mm")

# ---------------- sous-titres monochromes (mot-clé blanc lumineux, le reste gris) ----------------
SUB_Y = 1075
def subtitle(d, tt):
    for k in range(V.NS):
        lt = tt - V.STARTS[k]; ws = V.CLIPS[k]["words"]
        if lt < ws[0][1] - 0.02 or lt > ws[-1][2] + 0.35: continue
        cur = max(j for j, (w, a, b) in enumerate(ws) if lt >= a - 0.02)
        gr = next(x for x in RB.E.groups(ws) if cur in x); words = [ws[j][0].strip(".,:;…!?«» ").upper() for j in gr]
        size = 58
        while sum(font(size).getlength(w) for w in words) + size * 0.4 * (len(words) - 1) > W - 90: size -= 2
        fn = font(size); sp = size * 0.4
        tw = sum(fn.getlength(w) for w in words) + sp * (len(words) - 1); x = (W - tw) / 2
        for j, w in zip(gr, words):
            pop = 1 + 0.06 * (1 - ease((lt - ws[j][1]) / 0.12)) if j == cur else 1.0
            v = 255 if w.lower().strip("…") in KEYW else 175
            if lt < ws[j][1] - 0.02: v = 80
            cx = x + fn.getlength(w) / 2
            d.text((cx, SUB_Y), w, font=font(size * pop), fill=g(v), anchor="mm")
            x += fn.getlength(w) + sp
        return

def frame(tt):
    j = V.plan_at(tt); s0, name, k, e = V.PLANS[j]; lt = tt - s0; dur = e - s0
    C = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(C)
    scene(name, d, C, lt, dur, tt, s0)
    if j > 0: sfx("whoosh", s0 - 0.05, ("cut", j))
    # caméra calme : léger push-in, petit recadrage au milieu des plans longs
    z = 1.0 + 0.04 * ease(lt / max(1.0, dur)); shy = 0
    if dur > 3.2 and lt > dur / 2 and name != "hook": z += 0.07; shy = -40; sfx("ui_tick", s0 + dur / 2, ("rc", j))
    if tt < 0.5: z += 0.10 * (1 - ease(tt / 0.5))
    if 0.32 < tt < 0.45: z += 0.04
    cw, ch = W / z, H / z; cx, cy = W / 2, min(max(H / 2 - shy, ch / 2), H - ch / 2)
    C = C.resize((W, H), Image.BICUBIC, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
    # halo lumineux (bloom) : deux flous additionnés
    b1 = C.filter(ImageFilter.BoxBlur(HR.P(5))).filter(ImageFilter.BoxBlur(HR.P(5)))
    b2 = C.filter(ImageFilter.BoxBlur(HR.P(18))).filter(ImageFilter.BoxBlur(HR.P(18)))
    out = ImageChops.add(background(), C)
    out = ImageChops.screen(out, b1); out = ImageChops.screen(out, ImageChops.multiply(b2, Image.new("RGB", (W, H), (150, 150, 160))))
    # fondu d'entrée de plan (sauf hook) + flash blanc doux sur le hook
    a = np.asarray(out, np.float32)
    if name != "hook" and lt < 0.12: a *= 0.35 + 0.65 * lt / 0.12
    if tt < 0.08: a = a + 55 * (1 - tt / 0.08)
    if 0.32 < tt < 0.40: a = a + 70 * (1 - (tt - 0.32) / 0.08)
    a += GRAIN[int(tt * 24) % 4]
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    if name != "hook": pill(out, PILL.get(name, ""), fade(lt, 0.05, 0.3))
    subtitle(ImageDraw.Draw(out), tt)
    return out

def main():
    out = sys.argv[1]; tmp = out + ".video.mp4"; TOTAL = V.TOTAL
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{HR.P(W)}x{HR.P(H)}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-maxrate", "8M", "-bufsize", "16M", "-t", f"{TOTAL:.2f}", tmp], stdin=subprocess.PIPE)
    for f in range(int(TOTAL * FPS)): p.stdin.write(frame(f / FPS).tobytes())
    p.stdin.close(); p.wait()
    n = int((TOTAL + 3) * fx.SR); y = np.zeros(n); cache = {}
    for nm, t in V.EV:
        if nm not in cache: f_, g_ = fx.SFX[nm]; cache[nm] = f_() * g_
        s_ = cache[nm]; i = max(0, int(t * fx.SR)); m = min(len(s_), n - i)
        if m > 0: y[i:i + m] += s_[:m]
    y[: int(TOTAL * fx.SR)] += fx.dark_music(TOTAL, 72) * 0.30
    y = y[: int(TOTAL * fx.SR)]; y /= max(1.0, np.abs(y).max() / 0.9)
    trk = np.stack([y, y], 1).astype(np.float32); sfxwav = out + ".sfx.wav"
    with wave.open(sfxwav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(fx.SR); w.writeframes((np.clip(trk, -1, 1) * 32767).astype("<i2").tobytes())
    files = [os.path.join(V.ADIR, c["file"]) for c in V.CLIPS]; S = V.STARTS
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", tmp] + sum((["-i", f] for f in files), []) + ["-i", sfxwav]
    nn = len(files)
    parts = [f"[{k + 1}:a]aresample=44100,pan=stereo|c0=c0|c1=c0,adelay={int(S[k] * 1000)}|{int(S[k] * 1000)}[a{k}]" for k in range(nn)]
    fc = ";".join(parts) + ";" + "".join(f"[a{k}]" for k in range(nn)) + f"amix=inputs={nn}:normalize=0,highpass=f=80,acompressor=threshold=-24dB:ratio=3.5:attack=4:release=80:makeup=5,equalizer=f=3000:t=q:w=1.2:g=4,equalizer=f=200:t=q:w=1:g=2,aecho=0.8:0.5:40:0.12,apad[vo];"
    fc += f"[{nn + 1}:a]volume=0.5[fx];[vo][fx]amix=inputs=2:normalize=0,loudnorm=I=-13:TP=-1.2:LRA=9,aresample=44100[a]"
    subprocess.run(cmd + ["-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                          "-movflags", "+faststart", "-t", f"{TOTAL:.2f}", out], check=True)
    os.remove(tmp); os.remove(sfxwav)
    print(f"{out} — {TOTAL:.1f} s — {len(V.PLANS)} plans — {len(V.EV)} effets sonores")

if __name__ == "__main__":
    main()
