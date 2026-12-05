"""TEST format « REC » sur la vidéo n° 5 « Ton entourage règle ce qui te paraît possible » (05/12/2026).

Même voix que render_X07 (audio_X07, 0 crédit). Moteur graphique de render_X09 (personnages capsule, nuit,
HUD REC, sous-titres Montserrat avec mot-clé vert citron). Étude : Chetty et al., Nature 2022.
Tout est dessiné par code (aucune IA, D-001). Pas de barre de progression, pas d'écran de fin.
Usage : python3 render_R05.py SORTIE.mp4
"""
import json, math, os, random, subprocess, sys, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import render_X09 as E          # boîte à outils graphique du format REC
import tighten, fx

W, H, FPS = E.W, E.H, E.FPS
font, ease, back, person, tag, neon_card, bubble, bokeh, bg = E.font, E.ease, E.back, E.person, E.tag, E.neon_card, E.bubble, E.bokeh, E.bg
heart, hearts, confetti, cross, coin = E.heart, E.hearts, E.confetti, E.cross, E.coin
LIME, INK, WHITE, CORAL, MINT, GOLD, VIOLET, AMBER, RECRED = E.LIME, E.INK, E.WHITE, E.CORAL, E.MINT, E.GOLD, E.VIOLET, E.AMBER, E.RECRED
FLOOR = E.FLOOR
HERE = os.path.dirname(os.path.abspath(__file__)); ADIR = os.path.join(HERE, "audio_X07")

tighten.MAXP, tighten.TEMPO = 0.08, 1.09          # même minutage que la version validée
CLIPS = tighten.tighten(json.load(open(os.path.join(ADIR, "clips.json"))), ADIR)
for _c in CLIPS: _c["words"] = [w for w in _c["words"] if w[0].strip(".,:;?!…«» ")]
GAP, END = 0.15, 0.8
HOLD = {0: 0.2, 1: 0.2, 4: 0.3, 5: 0.2, 6: 0.4, 9: 0.2}
LEAD = 0.45   # l'impact du hook tombe avant la première syllabe
STARTS, t = [], LEAD
for k, c in enumerate(CLIPS): STARTS.append(t); t += c["dur"] + GAP + HOLD.get(k, 0)
TOTAL = t - GAP + END; NS = len(CLIPS)

def at(k, frag, nth=1):
    n = 0
    for w, a, b in CLIPS[k]["words"]:
        if frag.lower() in w.lower():
            n += 1
            if n == nth: return a
    raise KeyError((k, frag))
def T(k, frag, nth=1): return STARTS[k] + at(k, frag, nth)   # temps absolu d'un mot
def speaking(tt):
    for k in range(NS):
        lt = tt - STARTS[k]
        if any(a - 0.02 <= lt <= b + 0.02 for _, a, b in CLIPS[k]["words"]): return True
    return False

PLAN_DEF = [(0, None, 1, "hook", ""), (0, "amis", 1, "turn", ""),
            (1, None, 1, "cafe", "LE CAFÉ · 19:00"), (1, "chiffre", 1, "ceiling", "LE CAFÉ · 19:00"), (1, "Parce", 2, "think", "LE CAFÉ · 19:00"),
            (2, None, 1, "shop", "LA BOUTIQUE · 10:00"), (2, "marche", 1, "shop_ok", "LA BOUTIQUE · 18:00"),
            (3, None, 1, "bulbs", "LE BAR · 23:00"),
            (4, None, 1, "before", "AVANT · APRÈS"),
            (5, None, 1, "proof", "LA PREUVE"), (5, "vingt", 1, "network", "LA PREUVE · ÉTATS-UNIS"),
            (6, None, 1, "reveal", "LA PREUVE"), (6, "revenu", 1, "bars", "LA PREUVE · ESTIMATION"),
            (7, None, 1, "notrecipe", "ATTENTION"), (7, "entourage", 1, "spend", "LE PIÈGE · 22:30"),
            (8, None, 1, "phone", "TON TÉLÉPHONE · 00:47"),
            (9, None, 1, "circle", "MON CONSEIL"), (9, "parle", 1, "taboo", "MON CONSEIL"),
            (10, None, 1, "normal", "À TOI")]
PLANS = []
for k, frag, nth, sc, hud_ in PLAN_DEF:
    s = (STARTS[k] + (at(k, frag, nth) - 0.05 if frag else 0.0)) if (frag or k) else 0.0
    PLANS.append([max(0.0, s), sc, hud_, k])
for j in range(len(PLANS)): PLANS[j].append(PLANS[j + 1][0] if j + 1 < len(PLANS) else TOTAL)
def plan_at(tt):
    for j in range(len(PLANS) - 1, -1, -1):
        if tt >= PLANS[j][0]: return j
    return 0

EV, _K = [], set()
def sfx(name, t, key=None):
    key = key or (name, round(t, 2))
    if key in _K: return
    _K.add(key); EV.append((name, max(0.0, t)))

FRIENDS = [("red", "short", (40, 30, 30)), ("yellow", "bob", (60, 40, 30)), ("teal", "tuft", (40, 30, 30)), ("pink", "long", (90, 50, 30))]
def gauge(d, x, y, hgt, val, col=MINT, label="POSSIBLE", w=26):
    d.rounded_rectangle([x - w / 2, y - hgt, x + w / 2, y], w // 2, fill=(40, 34, 60))
    d.rounded_rectangle([x - w / 2, y - hgt * max(0.08, val), x + w / 2, y], w // 2, fill=col)
    if label: d.text((x, y + 18), label, font=font(13), fill=(220, 220, 235), anchor="mm")
def bulb(d, x, y, on, s=1.0):
    if on:
        g = E.glow_layer(lambda q: q.ellipse([40 - 30 * s, 40 - 30 * s, 40 + 30 * s, 40 + 30 * s], fill=(255, 230, 120, 200)), 10, (80, 80))
        d._image.paste(g, (int(x - 40), int(y - 40)), g)
    d.ellipse([x - 16 * s, y - 18 * s, x + 16 * s, y + 14 * s], fill=(255, 230, 120) if on else (90, 90, 110))
    d.rectangle([x - 8 * s, y + 12 * s, x + 8 * s, y + 22 * s], fill=(160, 160, 170))
def shopfront(d, x, base, lit):
    d.rectangle([x - 200, base - 330, x + 200, base], fill=(60, 44, 70))
    d.rectangle([x - 170, base - 230, x + 170, base - 20], fill=(255, 210, 140) if lit else (40, 34, 50))
    for j in range(8): d.polygon([(x - 200 + j * 50, base - 300), (x - 175 + j * 50, base - 250), (x - 150 + j * 50, base - 300)], fill=CORAL if j % 2 else WHITE)
    d.rectangle([x - 200, base - 330, x + 200, base - 300], fill=(40, 30, 50))
    d.text((x, base - 315), "CHEZ MON POTE", font=font(22), fill=WHITE, anchor="mm")

def scene(name, im, lt, dur, tt, s0):
    d = ImageDraw.Draw(im)
    if name == "hook":   # HOOK VISUEL : plein dès la 1re image (miniature), texte qui s'écrase, pièces qui explosent
        im.paste(bg("bar")); dim = Image.new("RGB", (W, H), (0, 0, 0)); im.paste(Image.blend(im, dim, 0.35))
        bokeh(im, tt, [VIOLET, (255, 90, 140), AMBER], 12, 7, 700); d = ImageDraw.Draw(im)
        for j, (col, hair, hc) in enumerate(FRIENDS):
            x = 120 + j * 160
            hx, hy, r = person(d, x, FLOOR + 40, 300, col, "wide", "o", 0, hair, hc)
            tag(im, "1 800 €", x, hy - r - 46, lt - 0.55 - j * 0.09, GOLD, INK, 24, (-1) ** j * 5)
            if lt >= 0.55 + j * 0.09: sfx("cash" if j == 3 else "pop", s0 + 0.55 + j * 0.09)
        d = ImageDraw.Draw(im); E.coin_burst(d, lt, 360, 420)
        E.slam_text(im, "TES AMIS", 360, 300, lt + 0.09, 104, LIME, -4)
        E.slam_text(im, "= TON SALAIRE ?", 360, 425, lt - 0.32, 60, WHITE, -2)
        sfx("bassdrop", 0.0); sfx("glitch", 0.0); sfx("recbeep", 0.02); sfx("slam", 0.32); sfx("glitch", 0.32, key="g2")
        sfx("whoosh", 0.25); sfx("riser", max(0.0, s0 + 1.2))
    elif name == "turn":
        im.paste(bg("night")); bokeh(im, tt, [VIOLET, AMBER], 12, 3); d = ImageDraw.Draw(im)
        for j, (col, hair, hc) in enumerate(FRIENDS):
            x = 120 + j * 160; tn = lt > 0.25 + j * 0.08
            if tn: sfx("pop", s0 + 0.25 + j * 0.08)
            hx_, hy_, r_ = person(d, x, FLOOR, 300, col, "wide" if tn else "line", "o" if tn else "flat", 0, hair, hc)
            if not tn: d.ellipse([hx_ - r_, hy_ - r_, hx_ + r_, hy_ + r_], fill=hc)
        tag(im, "TES AMIS = TON SALAIRE ?", 360, 300, lt - 0.5, LIME, INK, 32, -3); sfx("whoosh", s0 + 0.5)
    elif name in ("cafe", "ceiling", "think"):
        im.paste(bg("cafe")); bokeh(im, tt, [AMBER, (255, 220, 150)], 10, 5, 600); d = ImageDraw.Draw(im)
        lvl = 0.42
        for j, (col, hair, hc) in enumerate(FRIENDS):
            x = 120 + j * 160
            person(d, x, FLOOR - 20, 290, col, "dot" if name != "think" else "line", "smile" if name == "cafe" else "flat", 0, hair, hc, bob=2 * math.sin(tt * 2 + j))
            gauge(d, x + 58, FLOOR - 60, 200, lvl * ease(lt / 0.5) if name == "cafe" else lvl)
        if name == "cafe":
            tag(im, "TOUT LE MONDE GAGNE PAREIL", 360, 330, lt - 0.6, WHITE, INK, 26, -2); sfx("pop", s0 + 0.6)
        else:
            y = 220 + (FLOOR - 60 - 200 * lvl - 6 - 220) * (ease(lt / 0.5) if name == "ceiling" else 1)
            d.rectangle([20, y - 6, 700, y + 6], fill=(170, 220, 255)); d.line([(20, y - 6), (700, y - 6)], fill=WHITE, width=2)
            for j in range(6): d.line([(60 + j * 110, y - 6), (90 + j * 110, y + 6)], fill=(230, 245, 255), width=2)
            if name == "ceiling":
                if lt > 0.5: sfx("stamp", s0 + 0.5)
                tag(im, "MA LIMITE ?", 360, 300, lt - 0.6, CORAL, WHITE, 36, -4); sfx("pop", s0 + 0.6)
            else:
                bubble(im, "je n'imagine pas plus…", 380, 300, lt - 0.2, 28, "left"); sfx("plop", s0 + 0.2)
    elif name in ("shop", "shop_ok"):
        im.paste(bg("night")); bokeh(im, tt, [AMBER, VIOLET], 10, 21); d = ImageDraw.Draw(im)
        rise = ease(lt / 0.5) if name == "shop" else 1
        shopfront(d, 380, FLOOR + int(340 * (1 - rise)), name == "shop_ok" or lt > 0.6)
        if name == "shop" and lt < 0.5: sfx("slide_up", s0)
        if rise >= 1: person(d, 380, FLOOR - 40, 220, "blue", "happy", "big" if name == "shop_ok" else "smile", 0, "short", (40, 30, 30))
        if name == "shop_ok":
            for j, (col, hair, hc) in enumerate(FRIENDS[:3]):
                x = -60 + (lt * 200 + j * 90) % 260
                person(d, x + 40, FLOOR + 60, 240, col, "happy", "smile", 0.8, hair, hc)
            tag(im, "ÇA MARCHE !", 450, 300, lt - 0.1, MINT, WHITE, 36, -4); sfx("ding", s0 + 0.1); sfx("cash", s0 + 0.5)
            hearts(d, 380, 520, lt, 5, 4)
    elif name == "bulbs":
        im.paste(bg("bar")); bokeh(im, tt, [VIOLET, (255, 90, 140), MINT], 10, 9, 600); d = ImageDraw.Draw(im)
        for j, (col, hair, hc) in enumerate(FRIENDS):
            x = 120 + j * 160; on = lt > 0.5 + j * 0.35
            if on: sfx("ding", s0 + 0.5 + j * 0.35)
            hx, hy, r = person(d, x, FLOOR - 20, 290, col, "wide" if on else "dot", "big" if on else "flat", 0, hair, hc)
            bulb(d, x, hy - r - 50, on)
            gauge(d, x + 58, FLOOR - 60, 200, 0.42 + (0.4 * ease((lt - 0.5 - j * 0.35) / 0.5) if on else 0))
        bubble(im, "pourquoi pas moi ?", 360, 230, tt - T(3, "pourquoi"), 30, "left")
        if tt >= T(3, "pourquoi"): sfx("plop", T(3, "pourquoi"))
    elif name == "before":
        im.paste(bg("bricks")); bokeh(im, tt, [VIOLET], 6, 11); d = ImageDraw.Draw(im)
        for j, (lab, x, v2) in enumerate((("AVANT", 200, 0.42), ("APRÈS", 520, 0.85))):
            a = lt - 0.1 - j * 0.4
            if a < 0: continue
            neon_card(im, lab, x, 260, a, None, VIOLET if j == 0 else (120, 255, 120), 240, 110)
            sfx("whoosh", s0 + 0.1 + j * 0.4); d = ImageDraw.Draw(im)
            gauge(d, x - 50, 720, 320, 0.6, GOLD, "CAPACITÉS", 40)
            gauge(d, x + 50, 720, 320, 0.42 if j == 0 else 0.42 + 0.43 * ease((lt - T(4, "possible") + s0) / 0.6), MINT, "POSSIBLE", 40)
        if tt >= T(4, "possible"): sfx("slide_up", T(4, "possible"))
        tag(im, "MÊMES CAPACITÉS", 360, 820, tt - T(4, "capacités"), WHITE, INK, 24);
    elif name in ("proof", "network"):
        im.paste(bg("gallery")); bokeh(im, tt, [AMBER], 6, 12); d = ImageDraw.Draw(im)
        if name == "proof":
            a = lt - 0.3; sc = back(a / 0.35) if 0 <= a < 0.35 else (1 if a >= 0 else 0)
            if sc > 0:
                cx, cy, w, h = 360, 520, 300 * sc, 400 * sc
                d.rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], fill=(250, 248, 240))
                d.rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + 90 * sc], fill=(200, 40, 40))
                if sc > 0.9:
                    d.text((cx, cy - h / 2 + 45), "Nature", font=font(46), fill=WHITE, anchor="mm")
                    d.text((cx, cy - 60), "2022", font=font(30), fill=INK, anchor="mm")
                    for j in range(5): d.line([(cx - 110, cy + j * 30), (cx + 110 - (j % 2) * 40, cy + j * 30)], fill=(180, 180, 190), width=6)
                sfx("whoosh", s0 + 0.3)
            tag(im, "UNE GRANDE ÉTUDE", 360, 230, tt - T(5, "étude"), LIME, INK, 32); sfx("pop", T(5, "étude"))
        else:
            r = random.Random(3); pts = [(r.uniform(60, 660), r.uniform(240, 780)) for _ in range(46)]
            p = ease(lt / 2.2); n = int(len(pts) * p)
            for j in range(1, n):
                q = pts[r.randrange(0, j)] if j > 1 else pts[0]; d.line([pts[j], q], fill=(170, 130, 255), width=2)
            for j in range(n): d.ellipse([pts[j][0] - 7, pts[j][1] - 7, pts[j][0] + 7, pts[j][1] + 7], fill=LIME if j % 5 == 0 else WHITE)
            if int(lt * 8) != int((lt - 1 / 30) * 8): sfx("plop", tt)
            tag(im, "21 MILLIARDS D'AMITIÉS", 360, 860 - 20, lt - 0.3, LIME, INK, 32); sfx("pop", s0 + 0.3)
            tag(im, "ÉTATS-UNIS", 360, 230, tt - T(5, "États"), WHITE, INK, 26); sfx("pop", T(5, "États"))
    elif name in ("reveal", "bars"):
        im.paste(bg("stage")); d = ImageDraw.Draw(im)
        if E.SPOT is None: E.SPOT = E.spot_layer(360, 60, 230, 120)
        E.curtains(d, 1.0); im.paste(E.SPOT, (0, 0), E.SPOT); d = ImageDraw.Draw(im)
        if name == "reveal":
            E.curtains(d, ease(lt / 0.6)); sfx("boom", s0 + 0.05)
            person(d, 360, FLOOR, 340, "orange", "happy", "smile", 0, "tuft", (40, 30, 30))
            for j, (col, hair, hc) in enumerate(FRIENDS[:2]):
                person(d, 200 + j * 320, FLOOR + 30, 280, col, "happy", "smile", 0.6 if j == 0 else -0.6, hair, hc)
            tag(im, "AMIS AISÉS", 360, 300, tt - T(6, "aisés"), GOLD, INK, 34, -3); sfx("pop", T(6, "aisés"))
        else:
            neon_card(im, "+20 %", 360, 260, lt - 0.1, "REVENU ADULTE", (120, 255, 120), 360, 200)
            confetti(d, lt, 5, 360, 80); sfx("sparkle", s0 + 0.1); sfx("jingle", s0 + 0.15)
            for j, (v, lab) in enumerate(((1.0, "SANS"), (1.2, "AVEC"))):
                x = 260 + j * 200; hgt = 300 * v * (ease((lt - 0.3 - j * 0.3) / 0.5))
                d.rounded_rectangle([x - 50, FLOOR - 20 - hgt, x + 50, FLOOR - 20], 10, fill=(150, 150, 170) if j == 0 else LIME)
                d.text((x, FLOOR + 10), lab, font=font(20), fill=WHITE, anchor="mm")
            d.text((360, 410), "estimation des chercheurs, enfants modestes", font=font(20, 600), fill=(230, 230, 240), anchor="mm")
    elif name == "notrecipe":
        im.paste(bg("bricks")); bokeh(im, tt, [VIOLET], 6, 14); d = ImageDraw.Draw(im)
        neon_card(im, "UN LIEN", 360, 440, lt - 0.05, "PAS UNE RECETTE MAGIQUE", (255, 120, 120), 480, 230)
        sfx("buzzer", s0 + 0.05)
    elif name == "spend":
        im.paste(bg("bar")); bokeh(im, tt, [VIOLET, (255, 90, 140)], 10, 15, 600); d = ImageDraw.Draw(im)
        person(d, 200, FLOOR - 30, 330, "violet", "happy", "big", 0.4, "short", (30, 20, 20), tilt=6 * math.sin(tt * 4))
        for j, lab in enumerate(("RESTO CHIC", "NOUVEAU TÉL", "VACANCES")):
            tag(im, lab, 230 + (j % 2) * 60, 300 + j * 80, lt - 0.2 - j * 0.45, GOLD, INK, 24, (-1) ** j * 4); sfx("cash", s0 + 0.2 + j * 0.45)
        hx, hy, r = person(d, 520, FLOOR - 30, 320, "green", "wide" if lt > 1 else "dot", "o" if lt > 1 else "flat", -0.5, "short", (40, 30, 30), sweat=lt > 1)
        wx, wy = 600, 680
        d.rounded_rectangle([wx - 60, wy - 40, wx + 60, wy + 40], 10, fill=(120, 80, 50))
        n = max(0, 3 - int(lt / 0.5))
        for j in range(n): d.rounded_rectangle([wx - 48 + j * 6, wy - 60 - j * 6, wx + 40 + j * 6, wy - 30 - j * 6], 4, fill=(110, 190, 120))
        if lt > 0.5:
            for j in range(min(3, int(lt / 0.5))):
                a = lt - 0.5 * (j + 1)
                if 0 <= a < 0.8:
                    d.rounded_rectangle([wx - 40 + 60 * a, wy - 70 - 200 * a, wx + 40 + 60 * a, wy - 40 - 200 * a], 4, fill=(110, 190, 120)); sfx("swoosh", s0 + 0.5 * (j + 1))
        d.text((wx, wy + 60), "MON PORTEFEUILLE", font=font(14), fill=WHITE, anchor="mm")
    elif name == "phone":
        im.paste(bg("night")); bokeh(im, tt, [VIOLET, MINT], 10, 16); d = ImageDraw.Draw(im)
        d.rounded_rectangle([170, 200, 550, 900], 50, fill=(14, 12, 20)); d.rounded_rectangle([190, 230, 530, 870], 36, fill=(30, 28, 44))
        d.rounded_rectangle([320, 210, 400, 222], 6, fill=(50, 50, 60))
        for j, (lab, ok) in enumerate((("EXPLIQUE", True), ("FRIME", False))):
            t_on = s0 + 0.2 if j == 0 else T(8, "friment") - 0.1; a = tt - t_on
            if a < 0: continue
            y = 380 + j * 300; sfx("pop", t_on)
            d.rounded_rectangle([215, y - 120, 505, y + 120], 24, fill=(240, 240, 248))
            d.text((360, y - 90), lab, font=font(28), fill=INK, anchor="mm")
            if ok:
                d.line([(250, y + 60), (320, y), (380, y + 30), (470, y - 50)], fill=MINT, width=8)
                d.ellipse([440, y - 110, 490, y - 60], fill=MINT); d.line([(452, y - 85), (462, y - 74), (480, y - 98)], fill=WHITE, width=5)
            else:
                d.rounded_rectangle([270, y - 10, 450, y + 50], 20, fill=CORAL); d.ellipse([290, y + 35, 330, y + 75], fill=INK); d.ellipse([390, y + 35, 430, y + 75], fill=INK)
                d.text((360, y + 95), "voiture louée 1 h", font=font(16, 600), fill=(120, 120, 130), anchor="mm")
                cross(d, 360, y, 90, (a - 0.3) / 0.25)
                if a > 0.3: sfx("buzzer", t_on + 0.3)
    elif name in ("circle", "taboo"):
        im.paste(bg("cafe" if name == "taboo" else "night")); bokeh(im, tt, [AMBER, VIOLET], 10, 17, 700); d = ImageDraw.Draw(im)
        if name == "circle":
            R = 120 + 140 * ease(lt / 2.5)
            d.ellipse([360 - R, 560 - R * 0.75, 360 + R, 560 + R * 0.75], outline=LIME, width=5)
            labs = [("ASSOCIATIONS", "associations"), ("CLUBS", "clubs"), ("MENTORS", "mentors"), ("AUTRES MÉTIERS", "métiers")]
            cols = ["orange", "teal", "violet", "pink"]
            for j, (lab, w) in enumerate(labs):
                a = tt - T(9, w); ang = -math.pi / 2 + j * math.pi / 2 + 0.4
                px, py = 360 + R * math.cos(ang), 560 + R * 0.75 * math.sin(ang)
                if a >= 0:
                    person(d, px, py + 80, 150, cols[j], "happy", "smile", 0, ["short", "long", "tuft", "bob"][j]); sfx("pop", T(9, w))
                    tag(im, lab, px, py - 70, a, WHITE, INK, 20)
            person(d, 360, 640, 220, "green", "happy", "smile", 0, "short", (40, 30, 30))
            tag(im, "ÉLARGIS TON CERCLE", 360, 230, tt - T(9, "élargis"), LIME, INK, 32); sfx("whoosh", T(9, "élargis"))
        else:
            d.ellipse([160, 790, 560, 850], fill=(40, 24, 20))
            for j, (col, hair, hc) in enumerate(FRIENDS[:3]):
                person(d, 190 + j * 170, FLOOR - 40, 290, col, "happy", "big" if j == 1 else "smile", 0, hair, hc, bob=2 * math.sin(tt * 3 + j))
            bubble(im, "ARGENT : SANS TABOU", 360, 330, lt - 0.2, 32, "left"); sfx("plop", s0 + 0.2)
    elif name == "normal":
        im.paste(bg("bricks")); d = ImageDraw.Draw(im)
        person(d, 190, FLOOR, 360, "green", "happy", "smile", 0.5, "short", (40, 30, 30))
        neon_card(im, "TON NORMAL", 460, 400, lt, "CHOISIS-LE", VIOLET, 460, 190)
        t_ab = T(10, "abonne"); tag(im, "ABONNE-TOI", 470, 640, tt - t_ab, CORAL, WHITE, 40, -4)
        if tt >= t_ab: sfx("pop", t_ab); sfx("sparkle", t_ab + 0.05)
        sfx("riser", s0)
        d = ImageDraw.Draw(im)
        d.text((360, 1172), "Étude : Chetty et al., Nature 2022 (États-Unis).", font=font(19, 600), fill=(220, 220, 235), anchor="mm")
        d.text((360, 1202), "Un lien statistique, pas une garantie. Contenu éducatif.", font=font(19, 600), fill=(220, 220, 235), anchor="mm")
    return im

KEYW = {"salaire", "rêve", "amis", "pareil", "limite", "imagines", "boutique", "marche", "bande", "moi", "capacités", "possible",
        "changé", "impression", "étude", "nature", "vingt", "milliards", "d'amitiés", "états-unis", "aisés", "cent", "revenu",
        "modestes", "lien", "recette", "magique", "dépenser", "réseaux", "expliquent", "friment", "élargis", "cercle",
        "associations", "clubs", "mentors", "métiers", "tabou", "normal", "abonne-toi"}
SUB_Y = 1010
def subtitle(d, tt):
    for k in range(NS):
        lt = tt - STARTS[k]; ws = CLIPS[k]["words"]
        if lt < ws[0][1] - 0.02 or lt > ws[-1][2] + 0.35: continue
        cur = max(j for j, (w, a, b) in enumerate(ws) if lt >= a - 0.02)
        g = next(g for g in E.groups(ws) if cur in g); words = [ws[j][0].strip(".,:;…!?«» ").upper() for j in g]
        size = 66
        while d.textlength(" ".join(words), font=font(size)) > W - 70: size -= 2
        fn = font(size); sp = size * 0.4
        tw = sum(d.textlength(w, font=fn) for w in words) + sp * (len(words) - 1); x = (W - tw) / 2
        for j, w in zip(g, words):
            pop = 1 + 0.08 * (1 - ease((lt - ws[j][1]) / 0.12)) if j == cur else 1.0
            col = LIME if w.lower().strip("…") in KEYW else WHITE
            if lt < ws[j][1] - 0.02: col = tuple(int(v * 0.6) for v in col)
            f = font(size * pop); cx = x + d.textlength(w, font=fn) / 2
            d.text((cx + 3, SUB_Y + 5), w, font=f, fill=(0, 0, 0), anchor="mm")
            d.text((cx, SUB_Y), w, font=f, fill=col, anchor="mm", stroke_width=3, stroke_fill=(10, 8, 16))
            x += d.textlength(w, font=fn) + sp
        return

def hud(d, tt, place):
    if int(tt * 2) % 2 == 0: d.ellipse([36, 48, 56, 68], fill=RECRED)
    d.text((66, 58), "REC · TON ENTOURAGE", font=font(20), fill=WHITE, anchor="lm", stroke_width=2, stroke_fill=(0, 0, 0))
    s = int(tt); d.text((36, 108), f"{s // 60:02d}:{s % 60:02d}", font=font(56), fill=RECRED, anchor="lm", stroke_width=2, stroke_fill=(30, 0, 0))
    talk = speaking(tt)
    for j in range(12):
        hgt = (6 + 20 * abs(math.sin(tt * 9 + j * 1.7)) * abs(math.sin(tt * 4.3 + j))) if talk else 4
        x = 218 + j * 10; d.rounded_rectangle([x, 108 - hgt, x + 5, 108 + hgt], 2, fill=RECRED)
    if place: d.text((38, 160), place, font=font(20, 600), fill=(225, 225, 235), anchor="lm", stroke_width=2, stroke_fill=(0, 0, 0))

def frame(tt):
    j = plan_at(tt); s0, name, place, k, e = PLANS[j]; lt = tt - s0; dur = e - s0
    E_ = E; E_.NOW, E_.LT = tt, lt; E_.POP = name != "hook"
    im = Image.new("RGB", (W, H), (0, 0, 0))
    im = scene(name, im, lt, dur, tt, s0)
    if j > 0: sfx("click", s0, key=("cut", j))
    E_.NOW, E_.LT = tt, lt
    # caméra « à l'épaule » (REC) + push-in lent + punch à chaque coupe
    z = 1.04 + 0.035 * lt / max(1.0, dur) + 0.06 * max(0.0, 1 - lt / 0.2)
    shx = 5 * math.sin(tt * 1.1) + 3 * math.sin(tt * 2.7 + 1); shy = 4 * math.sin(tt * 1.6 + 2) + 2 * math.sin(tt * 3.3)
    if dur > 3.2 and lt > dur / 2:   # plan long : recadrage serré au milieu (effet de coupe)
        m = lt - dur / 2; z += 0.10 + 0.06 * max(0.0, 1 - m / 0.2); shy -= 60; sfx("click", s0 + dur / 2, key=("recut", s0))
    if tt < 0.6:
        z += 0.16 * (1 - ease(tt / 0.6)); r_ = random.Random(int(tt * 100)); shx, shy = r_.randint(-18, 18), r_.randint(-18, 18)
    if 0.32 < tt < 0.5:
        r_ = random.Random(int(tt * 100) + 1); shx += r_.randint(-14, 14); shy += r_.randint(-14, 14)
    cw, ch = W / z, H / z
    cx = min(max(W / 2 + shx, cw / 2), W - cw / 2); cy = min(max(H / 2 + shy, ch / 2), H - ch / 2)
    im = im.resize((W, H), Image.BILINEAR, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
    if name == "hook":
        if lt < 0.2: im = E.glitch(im, 7 * (1 - lt / 0.2) + 2, int(tt * 30))
        elif 0.32 < lt < 0.46: im = E.glitch(im, 10, int(tt * 30) + 7)
        im = E.red_flash(im, 0.15 * max(0.0, 1 - lt / 0.12) + 0.3 * max(0.0, 1 - abs(lt - 0.36) / 0.08))
    im = E.finish(im, tt); d = ImageDraw.Draw(im)
    hud(d, tt, place); subtitle(d, tt)
    return im

def main():
    out = sys.argv[1]; tmp = out + ".video.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23", "-maxrate", "6M", "-bufsize", "12M", "-t", f"{TOTAL:.2f}", tmp], stdin=subprocess.PIPE)
    for f in range(int(TOTAL * FPS)): p.stdin.write(frame(f / FPS).tobytes())
    p.stdin.close(); p.wait()
    fx.AMB = 'casino'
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
