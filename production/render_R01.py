"""Vidéo n° 1 au format REC : « Pourquoi un casino n'a jamais d'horloge ? » (05/12/2026).
Voix d'origine (audio_X02, 0 crédit). Moteur : rec_base. Tout est dessiné par code (D-001).
Usage : python3 render_R01.py SORTIE.mp4
"""
import math, random, sys
from PIL import Image, ImageDraw
import rec_base as RB
import rec_props as P
E = RB.E
W, H, FLOOR = E.W, E.H, E.FLOOR
font, ease, back, person, tag, neon_card, bubble, bokeh, bg = E.font, E.ease, E.back, E.person, E.tag, E.neon_card, E.bubble, E.bokeh, E.bg
LIME, INK, WHITE, CORAL, MINT, GOLD, VIOLET, AMBER, RECRED = E.LIME, E.INK, E.WHITE, E.CORAL, E.MINT, E.GOLD, E.VIOLET, E.AMBER, E.RECRED

PLAN_DEF = [(0, None, 1, "hook"), (0, "horloge", 1, "noclock"),
            (1, None, 1, "promise"), (1, "case", 1, "case"),
            (2, None, 1, "enter"),
            (3, None, 1, "rule1"), (3, "fenêtre", 1, "nowindow"), (3, "quatorze", 1, "spin"), (3, "plus", 1, "counters"),
            (4, None, 1, "rule2"), (4, "toilettes", 1, "maze"),
            (5, None, 1, "rule3"), (5, "billet", 1, "note"), (5, "jeton", 2, "chip"), (5, "pourtant", 1, "same"),
            (6, None, 1, "croupier"),
            (7, None, 1, "maths"), (7, "trente-sept", 1, "grid"), (7, "rouge", 1, "odds"),
            (8, None, 1, "zero"), (8, "avantage", 1, "edge"),
            (9, None, 1, "chart"), (9, "chance", 1, "time"),
            (10, None, 1, "pocket"), (10, "horloge", 1, "apps"),
            (11, None, 1, "reflex"),
            (12, None, 1, "final")]
KEYW = {"casino", "horloge", "bout", "case", "gagner", "cent", "euros", "compteurs", "un", "l'heure", "fenêtre", "quatorze", "trois",
        "impossible", "joues", "deux", "labyrinthe", "toilettes", "machines", "jetons", "cinquante", "mal", "rouge", "moins", "même",
        "argent", "jeux", "plus", "secret", "maths", "trente-sept", "dix-huit", "dix-neuf", "zéro", "l'avantage", "sept", "mise",
        "parfois", "bas", "chance", "temps", "poche", "paris", "virtuelles", "notifications", "réflexes", "limite", "vrais",
        "maison", "gagne", "pain", "supermarché", "abonne-toi"}
HOLD = {6: 1.8, 9: 1.4, 10: 0.6}

_CAS = {}
def _casino():
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / FLOOR if y < FLOOR else 1
        d.line([(0, y), (W, y)], fill=(int(70 - 40 * k), int(14 + 6 * k), int(40 + 30 * k)) if y < FLOOR else (18, 70, 50))
    for j in range(6):   # arches dorées au mur
        x = 60 + j * 120
        d.rounded_rectangle([x - 46, 190, x + 46, FLOOR - 20], 46, outline=(150, 110, 50), width=4)
        d.rounded_rectangle([x - 34, 204, x + 34, FLOOR - 34], 34, fill=(60, 18, 44))
    for y in range(FLOOR, H, 40):   # moquette de casino
        for x in range(0, W, 40):
            if (x // 40 + y // 40) % 2: d.ellipse([x + 12, y + 12, x + 28, y + 28], fill=(30, 96, 66))
    d.rectangle([0, FLOOR - 8, W, FLOOR + 4], fill=(150, 110, 50))
    g = E.glow_layer(lambda q: q.text((W // 2, 90), "CASINO", font=font(78), fill=(255, 200, 60, 255), anchor="mm"), 14)
    im.paste(g, (0, 0), g); d = ImageDraw.Draw(im)
    d.rounded_rectangle([170, 34, 550, 146], 22, outline=(255, 200, 60), width=5)
    d.text((W // 2, 90), "CASINO", font=font(78), fill=(255, 236, 170), anchor="mm")
    return im
def casino_bg(im, tt, seed=1, dim=0.0):
    if "c" not in _CAS: _CAS["c"] = _casino()
    im.paste(_CAS["c"]); d = ImageDraw.Draw(im)
    for j in range(16):   # ampoules qui clignotent autour de l'enseigne
        x = 180 + j * 24; on = (j + int(tt * 6)) % 3 == 0
        for y in (34, 146): d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(255, 240, 180) if on else (120, 90, 40))
    if dim: im.paste(Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), dim))
    bokeh(im, tt, [GOLD, (255, 90, 140), VIOLET], 12, seed, 700)
    return ImageDraw.Draw(im)

def counters(im, money, hours, a=1.0):
    tag(im, f"ARGENT : {money} €", 200, 170, a, GOLD, INK, 26, -2)
    tag(im, f"TEMPS : {hours}", 520, 170, a - 0.1, (170, 220, 255), INK, 26, 2)

def scene(V, name, im, lt, dur, tt, s0):
    s, T = V.sfx, V.T
    d = ImageDraw.Draw(im)
    if name == "hook":
        d = casino_bg(im, tt, 1, 0.3)
        for j in range(4): P.slot(d, 90 + j * 180, FLOOR + 30, 1.0, [(200, 50, 80), (120, 60, 200), (40, 150, 160), (220, 120, 40)][j], tt)
        P.clock(d, 360, 560, 120, 3.0 + tt * 2); E.cross(d, 360, 560, 140, (lt - 0.32) / 0.2)
        E.coin_burst(d, lt - 0.32, 360, 560)
        E.slam_text(im, "JAMAIS", 360, 260, lt + 0.09, 110, LIME, -4)
        E.slam_text(im, "D'HORLOGE ?", 360, 380, lt - 0.32, 80, WHITE, -2)
        V.hook_sounds(); s("ring", 0.05); s("buzzer", 0.5); s("riser", 1.0)
    elif name == "noclock":
        d = casino_bg(im, tt, 2)
        d.rectangle([60, 260, 660, 820], fill=(60, 30, 50)); d.rectangle([80, 280, 640, 800], fill=(90, 40, 60))
        P.clock(d, 360, 520 + 900 * max(0.0, (lt - 0.2) / 0.5) ** 2, 140, 10.1)
        if lt > 0.2: s("whoosh", s0 + 0.2)
        tag(im, "AUCUNE HORLOGE", 360, 300, lt - 0.6, CORAL, WHITE, 34, -3); s("stamp", s0 + 0.6)
    elif name in ("promise", "case"):
        d = casino_bg(im, tt, 3, 0.2)
        P.wheel(d, 360, 560, 230, tt * 1.6, None, name == "case" and int(lt * 6) % 2 == 0)
        if name == "promise":
            person(d, 130, FLOOR + 60, 300, "green", "happy", "smirk", 0.6, "short", (40, 30, 30))
            tag(im, "RESTE JUSQU'AU BOUT", 360, 250, lt - 0.3, LIME, INK, 32, -3); s("pop", s0 + 0.3)
        else:
            tag(im, "1 SEULE CASE", 360, 250, lt - 0.1, GOLD, INK, 38, -3, arrow_to=(360, 335)); s("ding", s0 + 0.1)
            tag(im, "GAGNE À CHAQUE FOIS", 360, 840, tt - T(1, "chaque"), WHITE, INK, 28, 2); s("pop", T(1, "chaque"))
    elif name == "enter":
        d = casino_bg(im, tt, 4)
        person(d, 250, FLOOR, 330, "green", "happy", "smile", 0.4, "short", (40, 30, 30))
        person(d, 470, FLOOR, 310, "blue", "wide", "o", -0.3, "bob", (70, 40, 30))
        P.banknote(d, 590, 740, 0.6, "100 €", (120, 200, 140), 0)
        counters(im, 100, "0 H 00", tt - T(2, "compteurs")); s("ding", T(2, "compteurs"))
        tag(im, "TU AS 100 €", 360, 300, tt - T(2, "cent"), GOLD, INK, 34, -3); s("cash", T(2, "cent"))
    elif name == "rule1":
        d = casino_bg(im, tt, 5)
        neon_card(im, "RÈGLE N° 1", 360, 440, lt - 0.05, "OUBLIER L'HEURE", (120, 200, 255), 460, 230); s("sting", s0 + 0.05)
    elif name == "nowindow":
        d = casino_bg(im, tt, 6)
        for j, (x, kind) in enumerate(((210, "win"), (510, "clk"))):
            a = tt - (T(3, "fenêtre") if j == 0 else T(3, "d'horloge"))
            if a < 0: continue
            if kind == "win":
                d.rectangle([x - 110, 340, x + 110, 600], fill=(40, 60, 110)); d.line([(x, 340), (x, 600)], fill=WHITE, width=8); d.line([(x - 110, 470), (x + 110, 470)], fill=WHITE, width=8)
                d.ellipse([x + 20, 370, x + 80, 430], fill=(250, 240, 200))
            else: P.clock(d, x, 470, 110, 8.3)
            E.cross(d, x, 470, 120, (a - 0.15) / 0.25); s("buzzer", (T(3, "fenêtre") if j == 0 else T(3, "d'horloge")) + 0.15)
            tag(im, "PAS DE FENÊTRE" if j == 0 else "PAS D'HORLOGE", x, 680, a, WHITE, INK, 22)
    elif name == "spin":
        d = casino_bg(im, tt, 7, 0.2)
        P.clock(d, 360, 480, 190, 2 + lt * 9)
        if int(lt * 4) != int((lt - 1 / 30) * 4): s("tick", tt)
        tag(im, "14 H ?", 200, 260, tt - T(3, "quatorze"), GOLD, INK, 36, -4); s("pop", T(3, "quatorze"))
        tag(im, "3 H DU MATIN ?", 500, 760, tt - T(3, "trois"), (170, 220, 255), INK, 32, 3); s("pop", T(3, "trois"))
    elif name == "counters":
        d = casino_bg(im, tt, 8)
        p = ease(lt / max(0.5, dur - 0.3))
        hours = f"{int(p * 5)} H {int(p * 300) % 60:02d}"; money = 100 - int(p * 60)
        counters(im, money, hours, 1.0)
        d = ImageDraw.Draw(im)
        person(d, 360, FLOOR + 40, 360, "green", "dot" if p < 0.5 else "line", "smile" if p < 0.5 else "flat", 0, "short", (40, 30, 30), sweat=p > 0.6)
        if int(lt * 5) != int((lt - 1 / 30) * 5): s("coin", tt)
        tag(im, "PLUS TU RESTES…", 360, 300, lt - 0.1, WHITE, INK, 30, -2)
        tag(im, "…PLUS TU JOUES", 360, 380, tt - T(3, "joues"), CORAL, WHITE, 34, 2); s("pop", T(3, "joues"))
    elif name == "rule2":
        d = casino_bg(im, tt, 9)
        neon_card(im, "RÈGLE N° 2", 360, 440, lt - 0.05, "LE LABYRINTHE", (255, 120, 200), 460, 230); s("sting", s0 + 0.05)
    elif name == "maze":
        d = casino_bg(im, tt, 10, 0.15)
        off = -lt * 160
        for j in range(8): P.slot(d, 60 + j * 150 + off % 150 - 150, FLOOR - 40, 0.85, [(200, 50, 80), (120, 60, 200), (40, 150, 160), (220, 120, 40)][j % 4], tt + j)
        d.rounded_rectangle([560, 220, 680, 300], 14, fill=(40, 120, 200)); d.text((620, 260), "WC →", font=font(30), fill=WHITE, anchor="mm")
        person(d, 300, FLOOR + 70, 300, "green", "line", "flat", 1, "short", (40, 30, 30), bob=8 * abs(math.sin(tt * 7)))
        if int(lt * 3.5) != int((lt - 1 / 30) * 3.5): s("step", tt)
        tag(im, "DES DIZAINES DE MACHINES", 360, 360, tt - T(4, "dizaines"), GOLD, INK, 28, -2); s("ding", T(4, "dizaines"))
    elif name == "rule3":
        d = casino_bg(im, tt, 11)
        neon_card(im, "RÈGLE N° 3", 360, 440, lt - 0.05, "LES JETONS", (255, 200, 80), 460, 230); s("sting", s0 + 0.05)
    elif name == "note":
        d = casino_bg(im, tt, 12)
        hx, hy, r = person(d, 250, FLOOR, 340, "green", "wide", "o", 0.5, "short", (40, 30, 30), sweat=True)
        P.banknote(d, 470, 560, 1.2 + 0.05 * math.sin(tt * 6), "50 €", (255, 160, 80))
        tag(im, "ÇA FAIT MAL", 470, 380, tt - T(5, "mal"), CORAL, WHITE, 34, -3); s("hit", T(5, "mal"))
    elif name == "chip":
        d = casino_bg(im, tt, 13)
        person(d, 250, FLOOR, 340, "green", "happy", "smile", 0.5, "short", (40, 30, 30))
        P.chip(d, 480, 560 - 30 * abs(math.sin(lt * 5)) * max(0, 1 - lt), 70, P.ROUGE, "50")
        s("coin", s0 + 0.1)
        tag(im, "BEAUCOUP MOINS", 470, 380, tt - T(5, "moins"), MINT, WHITE, 34, 3); s("pop", T(5, "moins"))
    elif name == "same":
        d = casino_bg(im, tt, 14)
        P.banknote(d, 190, 500, 0.9, "50 €", (255, 160, 80)); P.chip(d, 540, 500, 70, P.ROUGE, "50")
        d.text((360, 500), "=", font=font(110), fill=LIME, anchor="mm", stroke_width=4, stroke_fill=INK)
        tag(im, "LE MÊME ARGENT", 360, 300, tt - T(5, "même"), LIME, INK, 38, -3); s("stamp", T(5, "même"))
    elif name == "croupier":
        d = casino_bg(im, tt, 15, 0.1)
        sp = max(0.0, 1 - lt / 4.0)
        P.wheel(d, 360, 640, 210, tt * 3 * sp + lt * 2, -tt * 6 * sp - lt * 3)
        hx, hy, r = person(d, 360, 440, 260, (20, 20, 26), "dot", "smirk", 0, "short", (20, 16, 16))
        d.polygon([(hx - 26, hy + r + 34), (hx, hy + r + 46), (hx - 26, hy + r + 58)], fill=RECRED); d.polygon([(hx + 26, hy + r + 34), (hx, hy + r + 46), (hx + 26, hy + r + 58)], fill=RECRED)
        tag(im, "FAITES VOS JEUX…", 360, 200, lt - 0.1, GOLD, INK, 30, -3)
        tag(im, "RIEN NE VA PLUS !", 360, 830, tt - T(6, "Rien"), RECRED, WHITE, 34, 3); s("ding", T(6, "Rien"))
        s("tictac", s0 + 0.3); s("slide_down", s0 + 1.0)
    elif name == "maths":
        d = casino_bg(im, tt, 16)
        neon_card(im, "LE VRAI SECRET", 360, 440, lt - 0.05, "LES MATHS", (120, 255, 120), 480, 230); s("boom", s0 + 0.05)
    elif name in ("grid", "odds"):
        d = casino_bg(im, tt, 17, 0.35)
        n_on = 37 if name == "odds" else int(37 * ease(lt / 0.8))
        if name == "grid" and int(lt * 25) != int((lt - 1 / 30) * 25) and n_on < 37: s("tick", tt)
        x0, y0, cw, chh = 120, 240, 160, 50
        for j in range(n_on):
            if j == 0: x, y, w_, h_ = x0, y0 - chh, cw * 3, chh - 4; c = P.VERT
            else:
                q = j - 1; x, y, w_, h_ = x0 + (q % 3) * cw, y0 + (q // 3) * chh, cw - 4, chh - 4
                c = P.ROUGE if j % 2 else P.NOIR
            if name == "odds" and j > 0 and c != P.ROUGE and tt > T(7, "perds"): c = (90, 90, 100)
            d.rectangle([x, y, x + w_, y + h_], fill=c, outline=(200, 170, 90))
            d.text((x + w_ / 2, y + h_ / 2), str(j), font=font(20), fill=WHITE, anchor="mm")
        if name == "grid": tag(im, "37 CASES", 360, 140, tt - T(7, "trente-sept"), GOLD, INK, 34, -3); s("pop", T(7, "trente-sept"))
        else:
            tag(im, "18 GAGNANTES", 200, 160, tt - T(7, "dix-huit"), P.ROUGE, WHITE, 28, -3); s("ding", T(7, "dix-huit"))
            tag(im, "19 PERDANTES", 520, 160, tt - T(7, "dix-neuf"), (90, 90, 100), WHITE, 28, 3); s("buzzer", T(7, "dix-neuf"))
    elif name == "zero":
        d = casino_bg(im, tt, 18, 0.3)
        if E.SPOT is None: E.SPOT = E.spot_layer(360, 60, 230, 120)
        im.paste(E.SPOT, (0, 0), E.SPOT); d = ImageDraw.Draw(im)
        sc = back((lt - 0.2) / 0.35) if lt < 0.55 else 1.0
        if lt > 0.2:
            d.rounded_rectangle([360 - 150 * sc, 520 - 190 * sc, 360 + 150 * sc, 520 + 190 * sc], int(20 * sc), fill=P.VERT, outline=GOLD, width=6)
            d.text((360, 520), "0", font=font(int(230 * sc)), fill=WHITE, anchor="mm")
            s("boom", s0 + 0.2)
        tag(im, "LA CASE PROMISE", 360, 240, lt - 0.05, LIME, INK, 34, -3)
        E.confetti(d, lt, 5, 360, 120)
    elif name == "edge":
        d = casino_bg(im, tt, 19)
        neon_card(im, "2,7 %", 360, 400, lt - 0.05, "DE CHAQUE MISE (ENVIRON)", (120, 255, 120), 460, 230)
        s("sparkle", s0 + 0.05)
        for j in range(6):
            a = lt - 0.5 - j * 0.25
            if a < 0: continue
            P.chip(d, 120 + j * 96, 720 - min(1, a / 0.3) * 0, 34, P.ROUGE if j % 2 else (40, 100, 200))
            s("coin", s0 + 0.5 + j * 0.25)
        tag(im, "L'AVANTAGE DU CASINO", 360, 840, lt - 0.3, GOLD, INK, 28, 2)
    elif name == "chart":
        d = casino_bg(im, tt, 20, 0.45)
        d.line([(80, 300), (80, 820), (660, 820)], fill=(200, 200, 220), width=4)
        r = random.Random(4); pts, v = [], 300
        for j in range(40):
            v += r.uniform(-28, 22) + 9; pts.append((80 + j * 14.5, min(800, 420 + (v - 300) * 0.9)))
        P.line_chart(d, pts, ease(lt / max(0.6, dur - 0.2)), CORAL, 7)
        tag(im, "TU GAGNES PARFOIS", 250, 260, tt - T(9, "parfois"), MINT, WHITE, 26, -3); s("ding", T(9, "parfois"))
        tag(im, "LA LIGNE DESCEND", 470, 780, tt - T(9, "ligne"), CORAL, WHITE, 30, 2); s("slide_down", T(9, "ligne"))
    elif name == "time":
        d = casino_bg(im, tt, 21)
        P.clock(d, 360, 620, 130, 3 + tt * 0.6)
        neon_card(im, "IL A LE TEMPS", 360, 330, tt - T(9, "temps"), "PAS BESOIN DE CHANCE", (255, 200, 80), 480, 210); s("sting", T(9, "temps"))
    elif name in ("pocket", "apps"):
        im.paste(bg("night")); bokeh(im, tt, [VIOLET, GOLD], 10, 22); d = ImageDraw.Draw(im)
        sx0, sy0, sx1, sy1 = P.phone(d, 360, 540, 1.2 if name == "apps" else 0.4 + 0.6 * ease(lt / 0.5))
        if name == "pocket":
            if lt < 0.5: s("whoosh", s0)
            tag(im, "DANS TA POCHE", 360, 190, tt - T(10, "poche"), LIME, INK, 34, -3); s("pop", T(10, "poche"))
            tag(im, "LES APPLIS DE PARIS", 360, 860, tt - T(10, "applis"), GOLD, INK, 30, 2); s("ding", T(10, "applis"))
        else:
            items = [("PAS D'HORLOGE", "horloge"), ("PIÈCES VIRTUELLES", "pièces"), ("NOTIFICATIONS", "notifications")]
            for j, (lab, w) in enumerate(items):
                a = tt - T(10, w)
                if a < 0: continue
                y = 340 + j * 150; s("pop", T(10, w))
                d.rounded_rectangle([sx0 + 14, y - 55, sx1 - 14, y + 55], 20, fill=(240, 240, 248))
                if j == 0: P.clock(d, sx0 + 70, y, 34, 4); E.cross(d, sx0 + 70, y, 38, a / 0.3)
                elif j == 1: E.coin(d, sx0 + 70, y, 30)
                else: d.ellipse([sx0 + 44, y - 26, sx0 + 96, y + 26], fill=RECRED); d.text((sx0 + 70, y), "3", font=font(28), fill=WHITE, anchor="mm")
                d.text((sx0 + 118, y), lab, font=font(18), fill=INK, anchor="lm")
            if tt > T(10, "notifications"):
                if int(lt * 3) % 2 == 0: s("ring", tt, key=("ring", int(tt * 3)))
    elif name == "reflex":
        d = casino_bg(im, tt, 23)
        person(d, 140, FLOOR + 40, 330, "green", "happy", "smile", 0.6, "short", (40, 30, 30))
        tag(im, "MES 3 RÉFLEXES", 400, 210, lt - 0.05, LIME, INK, 34, -3); s("whoosh", s0 + 0.05)
        for j, (lab, w, col) in enumerate((("1. LIMITE ARGENT + TEMPS", "limite", GOLD), ("2. JETON = VRAIS EUROS", "Traduis", (170, 220, 255)), ("3. LA MAISON GAGNE", "maison", CORAL))):
            tag(im, lab, 430, 380 + j * 150, tt - T(11, w), col, INK if j < 2 else WHITE, 26, (-1) ** j * 2); s("pop", T(11, w))
    elif name == "final":
        d = casino_bg(im, tt, 24)
        P.clock(d, 170, 620, 100, 10.1); E.cross(d, 170, 620, 110, (lt - 0.3) / 0.3); s("stamp", s0 + 0.3)
        tag(im, "PROCHAINE FOIS :", 460, 300, tt - T(12, "Prochaine"), WHITE, INK, 24, -2); s("pop", T(12, "Prochaine"))
        tag(im, "LE PAIN DU SUPERMARCHÉ", 420, 380, tt - T(12, "pain"), GOLD, INK, 24, 2); s("pop", T(12, "pain"))
        t_ab = T(12, "Abonne"); tag(im, "ABONNE-TOI", 470, 660, tt - t_ab, CORAL, WHITE, 42, -4)
        if tt >= t_ab: s("pop", t_ab); s("sparkle", t_ab + 0.05)
        d = ImageDraw.Draw(im)
        d.text((360, 1172), "Les jeux d'argent peuvent créer une dépendance.", font=font(19, 600), fill=(220, 220, 235), anchor="mm")
        d.text((360, 1202), "Contenu éducatif. Simulation illustrative.", font=font(19, 600), fill=(220, 220, 235), anchor="mm")
    return im

V = RB.Video("audio_X02", PLAN_DEF, KEYW, scene, hold=HOLD, bpm=92)
if __name__ == "__main__":
    V.render(sys.argv[1])
