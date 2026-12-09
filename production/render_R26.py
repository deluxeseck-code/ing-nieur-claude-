"""EXPLIQUÉ n° 26, format SÉRIE : « SMIC ou RSA : le calcul qui oublie la moitié » (09/12/2026).
Histoire inventée (Inès, caissière au SMIC ; Malik, son voisin au RSA, qui cherche un emploi). 16 répliques ElevenLabs
(audio_X30, 1 769 crédits validés) : Inès = Paula M, Malik = Solan, MR SECK = Kev.
Sources (légende seulement) : décret 2026-220 (RSA), décret 2026-1082 (SMIC), loi 2023-1196 pour le plein emploi,
CSS L911-7 (mutuelle d'entreprise), CSS R351-9 (trimestres), simulateurs de prime d'activité.
Style : D-016 à D-021 (lumineux, hook « iris », ambiances supermarché / maison).
Usage : python3 render_R26.py SORTIE.mp4
"""
import sys
from PIL import Image, ImageDraw
from render_R14 import *
import render_R09 as R9
import light_kit as LK

R9.SUITS["ines"] = (196, 70, 70); R9.SKINS["ines"] = (198, 146, 108)     # blouse rouge de caisse
R9.SUITS["malik"] = (96, 110, 88); R9.SKINS["malik"] = (122, 84, 60)

SPK = ["vo", "vo", "ines", "malik", "vo", "ines", "vo", "ines", "vo", "vo", "vo", "vo", "vo", "malik", "vo", "vo"]
NAME = {"ines": "INÈS", "malik": "MALIK", "vo": "MR SECK"}
NCOL = {"ines": (226, 140, 140), "malik": (150, 180, 130), "vo": (214, 190, 130)}

KEYW = {"smic", "rsa", "réseaux.", "faux…", "moitié", "inès,", "caissière", "malik,", "six", "pareil", "calcul,", "mille", "cinq", "cents",
        "prime", "cent", "cinquante", "soixante-treize", "écart", "essence,", "repas", "mutuelle.", "six", "quatre", "raison.", "rien.",
        "choses.", "quinze", "suspendu.", "moitié", "employeur.", "trimestres", "chômage.", "aucun.", "expérience.", "niveau.", "boulot.",
        "trajectoire", "salaire", "paie", "calcul", "commentaire,", "abonne-toi."}
HOLD = {k: 0.12 for k in range(16)}; HOLD.update({0: 0.3, 7: 0.35, 8: 0.25, 12: 0.25, 13: 0.3})

PLAN_DEF = [(0, None, 1, "hook"), (0, "calcul", 1, "viral"), (0, "n'est", 1, "half"),
            (1, None, 1, "ines_intro"), (1, "Malik,", 1, "malik_intro"),
            (2, None, 1, "ines_why"),
            (3, None, 1, "malik_calc"),
            (4, None, 1, "smic"), (4, "Avec", 1, "prime"), (4, "Malik,", 1, "rsa"),
            (5, None, 1, "gap1000"),
            (6, None, 1, "costs"), (6, "reste", 1, "gap600"), (6, "Divisé", 1, "hourly"),
            (7, None, 1, "ines_right"),
            (8, None, 1, "four"),
            (9, None, 1, "f1"), (9, "Sinon", 1, "f1b"),
            (10, None, 1, "f2"),
            (11, None, 1, "f3"), (11, "RSA,", 1, "f3b"),
            (12, None, 1, "f4"), (12, "RSA,", 1, "f4b"),
            (13, None, 1, "malik_job"),
            (14, None, 1, "traj"), (14, "bonne", 1, "question"), (14, "comment", 1, "answer"),
            (15, None, 1, "share"), (15, "toi,", 1, "askyou"), (15, "Dis-le", 1, "comment"), (15, "abonne", 1, "loop")]

def talk(V, tt, k, rest):
    lt = tt - V.STARTS[k]
    for _, a, b in V.CLIPS[k]["words"]:
        if a - 0.02 <= lt <= b + 0.02: return ("o", "big", "flat", "o")[int(tt * 11) % 4]
    return rest

def ines(d, x, feet, h=440, eyes="dot", mouth="flat", look=0.0):
    return person(d, x, feet, h, "ines", eyes, mouth, look, "long", (40, 26, 20))
def malik(d, x, feet, h=440, eyes="dot", mouth="smile", look=0.0):
    return person(d, x, feet, h, "malik", eyes, mouth, look, "short", (20, 16, 14))
def I(V, tt, k, d, x=360, h=460, eyes="dot", mouth="flat", look=0.0):
    return ines(d, x, FLOOR + 170, h, eyes, talk(V, tt, k, mouth) if SPK[k] == "ines" else mouth, look)
def M(V, tt, k, d, x=360, h=460, eyes="dot", mouth="smile", look=0.0):
    return malik(d, x, FLOOR + 170, h, eyes, talk(V, tt, k, mouth) if SPK[k] == "malik" else mouth, look)

# ---------- décors clairs ----------
def _dimit(im, dim):
    if dim: im.paste(Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), dim * 0.3))
    return ImageDraw.Draw(im)
def shop(im, tt, dim=0.0):   # supermarché lumineux, rayons au fond, caisse au premier plan
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, FLOOR + 40], fill=(236, 238, 232)); d.rectangle([0, FLOOR + 40, W, H], fill=(206, 206, 198))
    for j in range(0, W, 90): d.line([(j, FLOOR + 40), (j - 70, H)], fill=(190, 190, 182), width=3)
    for j in range(4):
        x0 = 20 + j * 180; d.rectangle([x0, 170, x0 + 160, 560], fill=(210, 214, 218))
        for r in range(4):
            y = 200 + r * 90; d.rectangle([x0 + 6, y + 62, x0 + 154, y + 70], fill=(170, 176, 184))
            for c in range(6): d.rounded_rectangle([x0 + 10 + c * 24, y + 20, x0 + 30 + c * 24, y + 62], 4, fill=((230, 120, 90), (120, 170, 210), (240, 200, 90), (130, 190, 130))[(c + r + j) % 4])
    for j in range(3): d.rectangle([60 + j * 230, 60, 200 + j * 230, 74], fill=(255, 255, 240))
    g = E.glow_layer(lambda q: [q.rectangle([60 + j * 230, 50, 200 + j * 230, 84], fill=(255, 255, 230, 120)) for j in range(3)], 30); im.paste(g, (0, 0), g)
    return _dimit(im, dim)
def checkout(d, y=820):
    d.rounded_rectangle([0, y, W, y + 40], 10, fill=(70, 76, 90)); d.rectangle([0, y + 34, W, H], fill=(96, 102, 116))
    d.rectangle([0, y - 8, 420, y + 6], fill=(40, 44, 52))
    for j in range(8): d.line([(20 + j * 50, y - 6), (20 + j * 50, y + 4)], fill=(80, 84, 94), width=2)
    d.rounded_rectangle([470, y - 120, 640, y - 10], 10, fill=(40, 44, 56)); d.rounded_rectangle([482, y - 108, 628, y - 50], 6, fill=(170, 220, 190))
    d.text((555, y - 79), "TOTAL", font=font(26), fill=(30, 60, 40), anchor="mm")
def flat(im, tt, dim=0.0):   # palier / séjour clair
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, FLOOR + 40], fill=(232, 222, 206)); d.rectangle([0, FLOOR + 40, W, H], fill=(184, 156, 128))
    for j in range(0, W, 70): d.line([(j, FLOOR + 40), (j - 50, H)], fill=(168, 142, 116), width=3)
    d.rectangle([60, 260, 250, FLOOR + 40], fill=(150, 112, 80)); d.ellipse([220, 560, 236, 576], fill=(230, 200, 120))
    d.rectangle([470, 150, 670, 370], fill=(206, 228, 244), outline=(246, 242, 234), width=10)
    g = E.glow_layer(lambda q: q.rectangle([470, 150, 670, 370], fill=(255, 255, 255, 90)), 40); im.paste(g, (0, 0), g)
    return _dimit(im, dim)

GREEN, GREY = (90, 190, 120), (170, 176, 188)
def bars(im, d, vals, t_in, labels=("INÈS · SMIC", "MALIK · RSA"), xs=(220, 500), base=780, scale=0.27, notes=None, hide=()):
    """vals : montants affichés ; t_in : temps d'apparition (sec) de chaque barre (<0 = déjà là)."""
    d.line([(90, base), (630, base)], fill=(120, 126, 140), width=4)
    for i, (v, a) in enumerate(zip(vals, t_in)):
        if v is None: continue
        k = 1.0 if a >= 0.6 else ease(max(0.0, a / 0.6))
        hgt = v * scale * k; x = xs[i]
        d.rounded_rectangle([x - 70, base - hgt, x + 70, base], 12, fill=GREEN if i == 0 else GREY)
        if k > 0.3 and i not in hide: d.text((x, base - hgt - 34), "%s €" % format(int(round(v * k)), ",").replace(",", " "), font=font(40), fill=INK, anchor="mm")
        d.text((x, base + 36), labels[i], font=font(24), fill=INK, anchor="mm")

def big_num(im, txt, x, y, a, size=110, col=GOLD):
    if a < 0: return
    d = ImageDraw.Draw(im); k = back(a / 0.25) if a < 0.25 else 1.0
    if k > 0.1: d.text((x + 5, y + 7), txt, font=font(int(size * k)), fill=(0, 0, 0), anchor="mm"); d.text((x, y), txt, font=font(int(size * k)), fill=col, anchor="mm", stroke_width=5, stroke_fill=(12, 10, 16))

def checklist(im, d, n_on, a_last, x=60, y=250):
    items = ["15 H D'ACTIVITÉ", "MUTUELLE PAYÉE À 50 %", "RETRAITE + CHÔMAGE", "SALAIRE QUI MONTE"]
    for i, t in enumerate(items):
        yy = y + i * 110; on = i < n_on
        d.rounded_rectangle([x, yy, W - x, yy + 84], 18, fill=WHITE if on else (226, 230, 238), outline=(180, 186, 198), width=3)
        d.text((x + 70, yy + 42), "%d" % (i + 1), font=font(40), fill=GOLD if on else (170, 176, 188), anchor="mm")
        d.text((x + 110, yy + 42), t, font=font(26), fill=INK if on else (160, 166, 178), anchor="lm")
        if on:
            k = 1.0 if i < n_on - 1 else min(1.0, max(0.0, a_last / 0.25))
            if k > 0: d.line([(W - x - 80, yy + 44), (W - x - 62, yy + 62), (W - x - 62 + 34 * k, yy + 62 - 40 * k)], fill=MINT, width=8)

def scene_raw(V, name, im, lt, dur, tt, s0):
    s, T = V.sfx, V.T
    d = ImageDraw.Draw(im)
    if name == "hook":   # « Travailler trente-cinq heures au SMIC pour gagner à peine plus que le RSA ? »
        d = shop(im, tt); V.hook_sounds(); checkout(d)
        I(V, tt, 0, d, 360, 440, "dot", "flat", 0.0)
        tag(im, "35 H AU SMIC", 190, 150, tt - T(0, "trente-cinq"), GREEN, WHITE, 36, -3); s("ui_tick", T(0, "trente-cinq"))
        tag(im, "≃ RSA ?".replace("≃ ", "= "), 530, 150, tt - T(0, "RSA"), WHITE, INK, 40, 3); s("pop", T(0, "RSA"))
    elif name == "viral":   # « Ce calcul fait le tour des réseaux. »
        d = flat(im, tt, 0.1)
        x0, y0, x1, y1 = P.phone(d, 360, 560, 0.85, (40, 60, 90))
        d.rounded_rectangle([x0 + 16, y0 + 60, x1 - 16, y0 + 300], 16, fill=(232, 236, 244))
        d.text(((x0 + x1) / 2, y0 + 130), "SMIC / RSA", font=font(26), fill=INK, anchor="mm")
        d.text(((x0 + x1) / 2, y0 + 210), "- DE 4 €/H", font=font(30), fill=RECRED, anchor="mm")
        n = int(max(0, lt - 0.2) * 9)
        for j in range(min(n, 6)): d.ellipse([x1 - 52, y1 - 152 - j * 40, x1 - 28, y1 - 128 - j * 40], fill=(230, 90, 110) if j % 2 else CAFB)
        tag(im, "VIRAL", 360, 150, tt - T(0, "réseaux."), CORAL, WHITE, 40, -3); s("ding", T(0, "réseaux."))
    elif name == "half":   # « Il n'est pas faux… mais il oublie la moitié de l'addition. »
        d = LK.stage(im, tt, 360)
        a = tt - T(0, "moitié"); r = 190
        d.pieslice([360 - r, 520 - r, 360 + r, 520 + r], 90, 270, fill=WHITE)
        if a > 0: d.pieslice([360 - r, 520 - r, 360 + r, 520 + r], -90, 90, outline=GOLD, width=8); s("swoosh", T(0, "moitié"))
        E.slam_text(im, "?", 450, 520, a, 150, GOLD, 0)
        tag(im, "PAS FAUX", 360, 200, tt - T(0, "faux"), WHITE, INK, 36, -2)
        tag(im, "MAIS INCOMPLET", 360, 820, a, CORAL, WHITE, 36, 2)
    elif name == "ines_intro":   # « Voici Inès, vingt-six ans, caissière à temps plein. »
        d = shop(im, tt); checkout(d); I(V, tt, 1, d, 300, 450, "dot", "smile", 0.3)
        tag(im, "INÈS · 26 ANS", 360, 150, tt - T(1, "Inès,"), WHITE, INK, 36, -2); s("ui_tick", T(1, "Inès,"))
        tag(im, "CAISSIÈRE · TEMPS PLEIN", 360, 240, tt - T(1, "caissière"), GREEN, WHITE, 30, 2); s("recbeep", T(1, "caissière"))
    elif name == "malik_intro":   # « Et Malik, son voisin, au RSA. »
        d = flat(im, tt); M(V, tt, 1, d, 420, 450, "dot", "smile", -0.3)
        tag(im, "MALIK · LE VOISIN", 360, 150, tt - T(1, "Malik,"), WHITE, INK, 36, -2); s("step", s0 + 0.1)
        tag(im, "RSA", 360, 240, tt - T(1, "RSA."), GREY, WHITE, 34, 2)
    elif name == "ines_why":   # Inès : « Franchement, Malik, je me lève à six heures pour quoi ? Tu touches presque pareil que moi. »
        d = flat(im, tt); I(V, tt, 2, d, 220, 450, "dot", "flat", 0.4); M(V, tt, 2, d, 520, 440, "dot", "smile", -0.4)
        a = tt - T(2, "six")
        if a > 0:
            dd = ImageDraw.Draw(im); cx, cy, r = 360, 200, 70
            dd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=WHITE, outline=INK, width=6)
            dd.line([(cx, cy), (cx, cy - 50)], fill=INK, width=6); dd.line([(cx, cy), (cx, cy + 40)], fill=RECRED, width=5)
            dd.text((cx, cy + 105), "6 H 00", font=font(30), fill=INK, anchor="mm"); s("tictac", T(2, "six"))
        tag(im, "PRESQUE PAREIL ?", 360, 380, tt - T(2, "pareil"), CORAL, WHITE, 32, -2)
    elif name == "malik_calc":   # Malik : « Presque pareil ? Fais le calcul, tu vas voir. »
        d = flat(im, tt); I(V, tt, 3, d, 220, 450, "dot", "o", 0.4); M(V, tt, 3, d, 520, 450, "dot", "smile", -0.4)
        E.slam_text(im, "FAIS LE CALCUL", 360, 180, tt - T(3, "calcul,"), 60, GOLD, -3); s("slam", T(3, "calcul,"))
    elif name in ("smic", "prime", "rsa"):   # MR SECK pose les montants
        d = LK.stage(im, tt, 360)
        a1 = tt - T(4, "SMIC,"); a2 = tt - T(4, "prime"); a3 = tt - T(4, "soixante-treize")
        v1 = 1500 + (150 * (1.0 if a2 >= 0.6 else ease(max(0, a2 / 0.6))) if a2 > 0 else 0)
        bars(im, d, [v1, 573 if a3 > 0 else None], [a1 if name == "smic" else 1, a3])
        if name == "smic": s("counter", T(4, "SMIC,")); tag(im, "SMIC NET (DÉC. 2026)", 360, 120, a1 - 0.4, WHITE, INK, 24, -2)
        if name == "prime": tag(im, "+ PRIME D'ACTIVITÉ ~150 €", 360, 120, a2, GOLD, INK, 28, -2); s("coin", T(4, "prime"))
        if name == "rsa": tag(im, "AIDE AU LOGEMENT À PART", 500, 120, tt - T(4, "logement"), WHITE, INK, 24, 2); s("ui_tick", T(4, "soixante-treize"))
    elif name == "gap1000":   # Inès : « Ça fait déjà mille euros d'écart ! »
        d = flat(im, tt); I(V, tt, 5, d, 360, 470, "happy", "big", 0.0)
        big_num(im, "+1 000 €", 360, 200, tt - T(5, "mille"), 100, GREEN); s("cash", T(5, "mille"))
    elif name in ("costs", "gap600"):   # « Dans le calcul qui circule, on enlève l'essence, les repas et la mutuelle. Il reste environ six cents euros d'écart. »
        d = LK.stage(im, tt, 360)
        cut = 0   # barre qui descend jusqu'à « environ 600 € d'écart » (montants du calcul qui circule, non affichés)
        for w, c in (("essence,", 160), ("repas", 160), ("mutuelle.", 60)):
            if tt > T(6, w): cut += c
        cut += 97 * min(1, max(0, (tt - T(6, "mutuelle.") - 0.3) / 0.5))
        v1 = 1650 - cut
        bars(im, d, [v1, 573], [1, 1], hide=(0,))
        for j, (w, lab) in enumerate((("essence,", "- ESSENCE"), ("repas", "- REPAS"), ("mutuelle.", "- MUTUELLE…"))):
            tag(im, lab, 220, 150 + j * 70, tt - T(6, w), CORAL, WHITE, 26, -2); s("fall", T(6, w), key="c%d" % j)
        tag(im, "LE CALCUL QUI CIRCULE", 500, 130, tt - T(6, "circule,"), WHITE, INK, 22, 3)
        if name == "gap600":
            a = tt - T(6, "six"); tag(im, "~600 € D'ÉCART", 360, 470, a, GOLD, INK, 40, -2); s("stamp", T(6, "six"))
    elif name == "hourly":   # « Divisé par ses heures : moins de quatre euros de l'heure. »
        d = LK.stage(im, tt, 360)
        d.text((360, 330), "600 € ÷ 151 H", font=font(52), fill=WHITE, anchor="mm", stroke_width=4, stroke_fill=(20, 24, 34)); s("type", s0 + 0.1)
        big_num(im, "- DE 4 €/H", 360, 520, tt - T(6, "quatre"), 100, CORAL); s("slam", T(6, "quatre"))
    elif name == "ines_right":   # Inès : « Donc j'ai raison. Travailler, ça ne sert à rien. »
        d = shop(im, tt, 0.15); checkout(d); I(V, tt, 7, d, 360, 450, "dot", "flat", 0.0)
        tag(im, "ÇA NE SERT À RIEN ?", 360, 170, tt - T(7, "rien."), CORAL, WHITE, 36, -3); s("sting", T(7, "rien."))
    elif name == "four":   # « Pas si vite. Ce calcul oublie quatre choses. »
        d = LK.stage(im, tt, 360); V.sfx("scratch", s0)
        E.slam_text(im, "PAS SI VITE", 360, 150, lt - 0.02, 66, GOLD, -3)
        checklist(im, d, 0, 0)
        big_num(im, "4 OUBLIS", 360, 760, tt - T(8, "quatre"), 80, WHITE)
    elif name in ("f1", "f1b", "f2", "f3", "f3b", "f4", "f4b"):
        d = LK.stage(im, tt, 360)
        k = {"f1": 9, "f1b": 9, "f2": 10, "f3": 11, "f3b": 11, "f4": 12, "f4b": 12}[name]; n = k - 8
        a_last = tt - V.STARTS[k] - 0.1
        checklist(im, d, n, a_last)
        if name in ("f1", "f2", "f3", "f4") and lt < 0.3: s("ding", s0 + 0.1)
        if name == "f1": tag(im, "DEPUIS 2025 · EN GÉNÉRAL", 360, 170, tt - T(9, "quinze"), WHITE, INK, 26, -2)
        if name == "f1b": tag(im, "SINON : SUSPENSION POSSIBLE", 360, 760, tt - T(9, "suspendu."), CORAL, WHITE, 28, 2); s("stamp", T(9, "suspendu."))
        if name == "f2": tag(im, "AU MOINS 50 % PAYÉS PAR L'EMPLOYEUR", 360, 760, tt - T(10, "moitié"), MINT, WHITE, 24, 2)
        if name == "f3": tag(im, "1 AN AU SMIC = 4 TRIMESTRES", 360, 760, tt - T(11, "trimestres"), MINT, WHITE, 26, 2); s("coin", T(11, "trimestres"))
        if name == "f3b": tag(im, "1 AN DE RSA = 0 (EN GÉNÉRAL)", 360, 760, tt - T(11, "aucun."), GREY, WHITE, 26, 2)
        if name in ("f4", "f4b"):
            a = ease(max(0, min(1, (tt - T(12, "monter")) / 0.8)))
            d.line([(160, 820), (160 + 400 * a, 820 - 90 * a)], fill=GREEN, width=8)
            if name == "f4b": d.line([(160, 840), (560, 840)], fill=GREY, width=8); tag(im, "RSA : MÊME NIVEAU", 360, 900 - 20, tt - T(12, "niveau."), GREY, WHITE, 24, 2)
    elif name == "malik_job":   # Malik : « Moi, justement, je cherche un boulot. Ton salaire, ce n'est pas seulement ce mois-ci. »
        d = flat(im, tt); I(V, tt, 13, d, 220, 450, "dot", "o", 0.4); M(V, tt, 13, d, 520, 460, "happy", "smile", -0.4)
        tag(im, "JE CHERCHE UN BOULOT", 360, 160, tt - T(13, "boulot."), MINT, WHITE, 32, -2); s("ui_tick", T(13, "boulot."))
        tag(im, "PAS SEULEMENT CE MOIS-CI", 360, 260, tt - T(13, "seulement"), WHITE, INK, 28, 2)
    elif name == "traj":   # « La vraie comparaison… une trajectoire contre une autre. »
        d = LK.stage(im, tt, 360)
        a = ease(max(0, min(1, (lt - 0.2) / max(0.6, dur - 0.6))))
        d.line([(100, 760), (100 + 520 * a, 760 - 380 * a * a)], fill=GREEN, width=10); d.line([(100, 780), (100 + 520 * a, 780)], fill=GREY, width=10)
        tag(im, "1 MOIS vs 1 MOIS", 360, 170, lt - 0.1, WHITE, INK, 30, -2)
        tag(im, "TRAJECTOIRE", 470, 300, tt - T(14, "trajectoire"), GOLD, INK, 36, 3); s("shimmer", T(14, "trajectoire"))
    elif name == "question":   # « Et la bonne question n'est pas : travailler, ça vaut le coup ? »
        d = LK.stage(im, tt, 360)
        tag(im, "TRAVAILLER, ÇA VAUT LE COUP ?", 360, 420, lt - 0.05, WHITE, INK, 30, -2)
        E.cross(d, 360, 420, 110, (tt - T(14, "coup") - 0.2) / 0.4)
    elif name == "answer":   # « C'est : comment faire monter ce salaire ? »
        d = shop(im, tt); checkout(d); I(V, tt, 14, d, 360, 460, "happy", "smile", 0.0)
        E.slam_text(im, "COMMENT FAIRE", 360, 130, lt - 0.05, 52, GOLD, -2); E.slam_text(im, "MONTER CE SALAIRE ?", 360, 210, lt - 0.15, 52, GOLD, -2); s("slam", s0)
    elif name == "share":   # « Envoie ça à quelqu'un qui pense que travailler ne paie pas. »
        d = flat(im, tt, 0.1)
        x0, y0, x1, y1 = P.phone(d, 220, 580, 0.7, (40, 60, 90))
        d.rounded_rectangle([x0 + 14, y0 + 40, x1 - 14, y0 + 110], 16, fill=GOLD); d.text(((x0 + x1) / 2, y0 + 75), "regarde ça", font=font(24), fill=INK, anchor="mm")
        pressed = lt > 0.35
        d.rounded_rectangle([x0 + 30, y1 - 110, x1 - 30, y1 - 40], 30, fill=(120, 120, 130) if pressed else CAFB)
        d.text(((x0 + x1) / 2, y1 - 75), "ENVOYÉ" if pressed else "ENVOYER", font=font(26), fill=WHITE, anchor="mm")
        if pressed: s("click", s0 + 0.35)
        M(V, tt, 15, d, 540, 430, "dot", "smile", -0.5)
        E.slam_text(im, "ENVOIE ÇA", 360, 180, lt - 0.02, 72, GOLD, -4); s("slam", s0)
    elif name == "askyou":   # « Et toi, qu'est-ce que tu ajouterais au calcul ? »
        d = LK.stage(im, tt, 360)
        checklist(im, d, 4, 1)
        E.slam_text(im, "ET TOI ?", 360, 140, lt - 0.02, 84, GOLD, -3); s("slam", s0)
        tag(im, "5. ... ?", 360, 760, tt - T(15, "ajouterais"), GOLD, INK, 36, 3)
    elif name == "comment":   # « Dis-le en commentaire, »
        d = flat(im, tt, 0.05)
        I(V, tt, 15, d, 160, 420, "happy", "smile", 0.6)
        k = back((lt - 0.05) / 0.3)
        if k > 0.1:
            cx, cy = 490, 440
            d.rounded_rectangle([cx - 140 * k, cy - 100 * k, cx + 140 * k, cy + 80 * k], int(40 * k), fill=WHITE, outline=(150, 156, 164), width=3)
            d.polygon([(cx - 60 * k, cy + 78 * k), (cx - 100 * k, cy + 140 * k), (cx - 10 * k, cy + 78 * k)], fill=WHITE)
            for j in range(3): d.ellipse([cx - 70 + j * 70 - 15 * k, cy - 10 - 15 * k, cx - 70 + j * 70 + 15 * k, cy - 10 + 15 * k], fill=INK)
            s("plop", s0 + 0.05)
        tag(im, "DIS-LE EN COMMENTAIRE", 360, 200, lt - 0.05, GOLD, INK, 32, -2)
    else:   # loop : « et abonne-toi. » → retour à la caisse du hook
        d = shop(im, tt); checkout(d)
        I(V, tt, 15, d, 360, 440, "happy", "smile", 0.0)
        b = lt - 0.05
        if b > 0:
            kb = back(b / 0.2); pressed = b > 0.35; cx, cy = 360, 160
            if kb > 0.1:
                d.rounded_rectangle([cx - 160 * kb, cy - 55 * kb, cx + 160 * kb, cy + 55 * kb], int(28 * kb), fill=(120, 120, 130) if pressed else RECRED)
                d.text((cx, cy), "ABONNÉ" if pressed else "S'ABONNER", font=font(int(38 * min(1, kb))), fill=WHITE, anchor="mm")
            if pressed: s("click", s0 + 0.4); s("sparkle", s0 + 0.42)
    return im

class SerieVideo(RB.Video):
    def subtitle(self, d, tt, y=1010):
        for k in range(self.NS):
            lt = tt - self.STARTS[k]; ws = self.CLIPS[k]["words"]
            if ws[0][1] - 0.02 <= lt <= ws[-1][2] + 0.35:
                who = SPK[k]; txt = NAME[who]; f = font(26); tw = d.textlength(txt, font=f)
                d.rounded_rectangle([W / 2 - tw / 2 - 18, y - 92, W / 2 + tw / 2 + 18, y - 52], 14, fill=NCOL[who])
                d.text((W / 2, y - 72), txt, font=f, fill=(16, 14, 18), anchor="mm")
                break
        super().subtitle(d, tt, y)

def scene(V, name, im, lt, dur, tt, s0):
    return LK.grade_light(scene_raw(V, name, im, lt, dur, tt, s0))

V = SerieVideo("audio_X30", PLAN_DEF, KEYW, scene, hold=HOLD, end=1.3, bpm=86)
V.recut = False
V.light = True; V.hook_style = "iris"
_SHOP = {"hook", "ines_intro", "ines_right", "answer", "loop"}
_HOME = {"viral", "malik_intro", "ines_why", "malik_calc", "gap1000", "malik_job", "share", "comment"}
V.bed = [(a, b, "magasin" if nm in _SHOP else "home" if nm in _HOME else "none") for a, nm, k, b in V.PLANS]; V.bed_gain = 0.45   # D-020
V.score = [(0.0, V.TOTAL, 0.8)]; V.score_kind = "bright"; V.score_gain = 0.2
V.clip_fx = {k: "aecho=0.8:0.5:18|32:0.08|0.05" for k in (2, 3, 5, 7, 13)}   # pièce (dialogues)
if __name__ == "__main__":
    V.render(sys.argv[1])
