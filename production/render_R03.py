"""Vidéo n° 3 au format REC : « Le business le plus rentable de ta rue… c'est peut-être le plus ennuyeux » (05/12/2026).
Voix d'origine (audio_X05, 0 crédit). Moteur : rec_base. Tout est dessiné par code (D-001).
Usage : python3 render_R03.py SORTIE.mp4
"""
import math, random, sys
from PIL import Image, ImageDraw
import rec_base as RB
import rec_props as P
E = RB.E
W, H, FLOOR = E.W, E.H, E.FLOOR
font, ease, back, person, tag, neon_card, bubble, bokeh, bg = E.font, E.ease, E.back, E.person, E.tag, E.neon_card, E.bubble, E.bokeh, E.bg
LIME, INK, WHITE, CORAL, MINT, GOLD, VIOLET, AMBER, RECRED = E.LIME, E.INK, E.WHITE, E.CORAL, E.MINT, E.GOLD, E.VIOLET, E.AMBER, E.RECRED
ICE = (170, 220, 255)

PLAN_DEF = [(0, None, 1, "hook"), (0, "peut-être", 1, "boring"),
            (1, None, 1, "crowd"), (1, "Résultat", 1, "competition"),
            (2, None, 1, "lens"),
            (3, None, 1, "toilets"), (3, "Chantiers", 1, "events"), (3, "livrer", 1, "service"),
            (4, None, 1, "gutter"), (4, "D'après", 1, "price"),
            (5, None, 1, "attic"), (5, "ferraille", 1, "scrap"),
            (6, None, 1, "warning"),
            (7, None, 1, "invoice"), (7, "Enlève", 1, "costs"),
            (8, None, 1, "rules"), (8, "Au-delà", 1, "tonne"), (8, "toit", 1, "roof"),
            (9, None, 1, "checklist"),
            (10, None, 1, "final")]
KEYW = {"business", "rentable", "rue", "ennuyeux", "resto", "marque", "vêtements", "énormément", "concurrence", "problèmes",
        "reviennent", "trois", "exemples", "toilettes", "mobiles", "partout", "livrer", "vider", "nettoyer", "gouttières",
        "automne", "devis", "dix", "vingt", "mètre", "débarras", "paient", "ferraille", "revend", "attention", "personne",
        "factures", "gagnes", "camion", "l'essence", "l'assurance", "cotisations", "déchetterie", "règles", "demi-tonne",
        "déclaration", "préfecture", "toit", "sécurité", "chantier", "revient", "peu", "calcul", "honnête", "commentaire",
        "abonne-toi"}
HOLD = {0: 0.4, 1: 0.2, 5: 0.2, 6: 0.5, 7: 0.4, 8: 0.3, 10: 0.6}

def street(im, tt, seed=1, dim=0.0):
    im.paste(bg("night"))
    if dim: im.paste(Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), dim))
    bokeh(im, tt, [AMBER, VIOLET, MINT], 10, seed, 700)
    return ImageDraw.Draw(im)

def shop(d, x, base, w, label, col, lit=True):
    d.rectangle([x - w / 2, base - 300, x + w / 2, base], fill=(60, 44, 70))
    d.rectangle([x - w / 2 + 16, base - 210, x + w / 2 - 16, base - 20], fill=(255, 210, 140) if lit else (40, 34, 50))
    for j in range(int(w / 40)): d.polygon([(x - w / 2 + j * 40, base - 270), (x - w / 2 + 20 + j * 40, base - 230), (x - w / 2 + 40 + j * 40, base - 270)], fill=col if j % 2 else WHITE)
    d.rectangle([x - w / 2, base - 300, x + w / 2, base - 270], fill=(30, 24, 40))
    d.text((x, base - 285), label, font=font(18), fill=WHITE, anchor="mm")

def leaf(d, x, y, a, col=(230, 140, 40)):
    d.ellipse([x - 12, y - 6, x + 12, y + 6], fill=col); d.line([(x - 14, y), (x + 14, y)], fill=(140, 80, 20), width=2)

def scene(V, name, im, lt, dur, tt, s0):
    s, T = V.sfx, V.T
    d = ImageDraw.Draw(im)
    if name == "hook":
        d = street(im, tt, 1, 0.25)
        for j, x in enumerate((150, 290, 430, 570)): P.toilet(d, x, FLOOR + 10, 1.1, [(60, 140, 220), (40, 170, 120), (60, 140, 220), (230, 120, 50)][j])
        E.coin_burst(d, lt - 0.32, 360, 600)
        E.slam_text(im, "LE PLUS RENTABLE ?", 360, 250, lt + 0.09, 54, LIME, -4)
        E.slam_text(im, "= LE PLUS ENNUYEUX", 360, 350, lt - 0.32, 46, WHITE, -2)
        V.hook_sounds(); s("cash", 0.6); s("riser", 1.0)
    elif name == "boring":
        d = street(im, tt, 2)
        hx, hy, r = person(d, 360, FLOOR + 30, 380, "green", "line", "flat", 0, "short", (40, 30, 30))
        if lt > 0.3: s("yawn", s0 + 0.3)
        d.text((hx + r + 40, hy - r - 20 - 20 * math.sin(tt * 3)), "Z", font=font(54), fill=ICE, anchor="mm")
        d.text((hx + r + 90, hy - r - 80 - 20 * math.sin(tt * 3 + 1)), "z", font=font(40), fill=ICE, anchor="mm")
        tag(im, "ENNUYEUX… ET RENTABLE ?", 360, 270, lt - 0.2, GOLD, INK, 30, -3); s("pop", s0 + 0.2)
    elif name == "crowd":
        d = street(im, tt, 3)
        shop(d, 200, FLOOR - 120, 300, "RESTO", CORAL); shop(d, 530, FLOOR - 120, 300, "MA MARQUE", VIOLET)
        for j in range(6):
            col = ["red", "yellow", "teal", "pink", "orange", "violet"][j]
            person(d, 80 + j * 115, FLOOR + 70, 230, col, "happy", "smile", 0, ["short", "bob", "tuft", "long", "short", "bob"][j], (50, 34, 30))
        tag(im, "TOUT LE MONDE VEUT ÇA", 360, 230, lt - 0.2, WHITE, INK, 28, -2); s("pop", s0 + 0.2)
    elif name == "competition":
        d = street(im, tt, 4, 0.15)
        n = min(8, 1 + int(8 * ease(lt / 1.0)))
        for j in range(n):
            x = 100 + (j % 4) * 175; base = 560 + (j // 4) * 280
            shop(d, x, base, 160, "RESTO" if j % 2 else "MARQUE", CORAL if j % 2 else VIOLET)
            s("pop", s0 + j / 8.0, key=("cmp", j))
        neon_card(im, "CONCURRENCE", 360, 200, tt - T(1, "concurrence"), None, (255, 120, 120), 460, 130); s("buzzer", T(1, "concurrence"))
    elif name == "lens":
        d = street(im, tt, 5)
        person(d, 180, FLOOR + 30, 340, "green", "dot", "smirk", 0.7, "short", (40, 30, 30))
        cx, cy = 480 + 40 * math.sin(lt * 2), 470
        d.ellipse([cx - 110, cy - 110, cx + 110, cy + 110], outline=(200, 200, 210), width=14); d.ellipse([cx - 96, cy - 96, cx + 96, cy + 96], fill=(70, 80, 120))
        d.line([(cx + 78, cy + 78), (cx + 160, cy + 160)], fill=(200, 200, 210), width=22)
        for j in range(3):   # flèches qui tournent = problème qui revient
            a = tt * 2 + j * 2.09
            d.arc([cx - 60, cy - 60, cx + 60, cy + 60], math.degrees(a), math.degrees(a) + 80, fill=LIME, width=10)
        tag(im, "LES PROBLÈMES QUI REVIENNENT", 360, 230, tt - T(2, "problèmes"), LIME, INK, 26, -2); s("whoosh", T(2, "problèmes"))
        tag(im, "3 EXEMPLES", 470, 720, tt - T(2, "Trois"), GOLD, INK, 30, 3); s("pop", T(2, "Trois"))
    elif name in ("toilets", "events", "service"):
        d = street(im, tt, 6)
        if name == "toilets":
            for j in range(3):
                a = lt - 0.2 - j * 0.2
                if a < 0: continue
                P.toilet(d, 200 + j * 160, FLOOR - 30 - 200 * max(0, 1 - a / 0.25), 1.2, [(60, 140, 220), (40, 170, 120), (230, 120, 50)][j]); s("hit", s0 + 0.2 + j * 0.2 + 0.25)
            neon_card(im, "1. TOILETTES MOBILES", 360, 250, lt - 0.05, None, (120, 200, 255), 520, 130)
        elif name == "events":
            for j, (lab, w) in enumerate((("CHANTIERS", "Chantiers"), ("FESTIVALS", "festivals"), ("MARCHÉS", "marchés"))):
                a = tt - T(3, w); x = 150 + j * 210
                P.toilet(d, x, FLOOR - 30, 1.0, [(60, 140, 220), (40, 170, 120), (230, 120, 50)][j])
                tag(im, lab, x, 420, a, [GOLD, VIOLET, MINT][j], INK if j == 0 else WHITE, 24, (-1) ** j * 3); s("pop", T(3, w))
            tag(im, "IL EN FAUT PARTOUT", 360, 240, tt - T(3, "partout"), LIME, INK, 32, -2); s("ding", T(3, "partout"))
        else:
            x = -200 + 560 * ease(lt / 0.8); P.truck(d, x, FLOOR + 10, 1.3, (240, 240, 248), "WC MOBILES")
            if lt < 0.8: s("carpass", s0)
            for j, (lab, w) in enumerate((("LIVRER", "livrer"), ("VIDER", "vider"), ("NETTOYER", "nettoyer"))):
                tag(im, lab, 160 + j * 200, 300 + (j % 2) * 70, tt - T(3, w), WHITE, INK, 28, (-1) ** j * 3); s("pop", T(3, w))
    elif name in ("gutter", "price"):
        d = street(im, tt, 7)
        P.house(d, 360, FLOOR, 380, 240)
        r = random.Random(2)
        for j in range(18):
            x0 = r.uniform(80, 640); sp = r.uniform(60, 120); ph = r.uniform(0, 10)
            y = (ph * 50 + tt * sp) % 700 + 150; leaf(d, x0 + 30 * math.sin(tt * 2 + ph), y, 0, [(230, 140, 40), (200, 80, 40), (240, 190, 60)][j % 3])
        for j in range(8): leaf(d, 190 + j * 46, FLOOR - 240 - 8, 0, (200, 110, 40))
        if name == "gutter":
            neon_card(im, "2. GOUTTIÈRES", 360, 220, lt - 0.05, None, (255, 180, 80), 460, 130); s("wind", s0 + 0.1)
        else:
            neon_card(im, "10 À 20 € / MÈTRE", 360, 250, tt - T(4, "dix"), "SOUVENT, SELON LES SITES DE DEVIS", (120, 255, 120), 540, 190); s("cash", T(4, "dix"))
            tag(im, "SITES DE DEVIS", 360, 420, lt - 0.1, WHITE, INK, 24, 2)
    elif name in ("attic", "scrap"):
        d = street(im, tt, 8)
        d.polygon([(40, FLOOR), (360, 260), (680, FLOOR)], fill=(80, 60, 70)); d.polygon([(80, FLOOR), (360, 300), (640, FLOOR)], fill=(110, 84, 80))
        if name == "attic":
            for j in range(6):
                a = lt - 0.2 - j * 0.12
                if a < 0: continue
                P.box(d, 210 + (j % 3) * 150, FLOOR - (j // 3) * 100, 1.2, (200, 150, 90)); s("plop", s0 + 0.2 + j * 0.12)
            neon_card(im, "3. DÉBARRAS", 360, 220, lt - 0.05, None, (255, 120, 200), 420, 130)
            tag(im, "LES GENS PAIENT", 360, 400, tt - T(5, "paient"), GOLD, INK, 28, 3); s("cash", T(5, "paient"))
        else:
            for j in range(5):
                x = 220 + j * 70; d.rectangle([x - 26, FLOOR - 160 + j * 10, x + 26, FLOOR], fill=(140, 140, 150)); d.line([(x - 20, FLOOR - 120), (x + 20, FLOOR - 60)], fill=(90, 90, 100), width=6)
            for j in range(5):
                a = lt - 0.3 - j * 0.12
                if a < 0: continue
                E.coin(d, 360 + 160 * a * math.cos(j), 520 - 220 * a + 300 * a * a, 22); s("coin", s0 + 0.3 + j * 0.12)
            tag(im, "LA FERRAILLE SE REVEND", 360, 260, tt - T(5, "revend"), LIME, INK, 30, -3); s("ding", T(5, "revend"))
    elif name == "warning":
        d = street(im, tt, 9, 0.2)
        for j in range(8): d.polygon([(j * 100 - 20, FLOOR + 40), (j * 100 + 30, FLOOR + 40), (j * 100 + 80, FLOOR - 20), (j * 100 + 30, FLOOR - 20)], fill=GOLD if j % 2 else INK)
        E.slam_text(im, "MAIS ATTENTION", 360, 360, lt - 0.05, 72, RECRED, -4); s("slam", s0 + 0.05); s("buzzer", s0 + 0.1)
        tag(im, "CE QUE PERSONNE NE TE DIT", 360, 520, tt - T(6, "personne"), WHITE, INK, 28, 2); s("pop", T(6, "personne"))
    elif name in ("invoice", "costs"):
        d = street(im, tt, 10)
        top, base, x = 260, FLOOR - 20, 250
        costs = [("CAMION", "camion"), ("ESSENCE", "l'essence"), ("ASSURANCE", "l'assurance"), ("COTISATIONS", "cotisations"), ("DÉCHETTERIE", "déchetterie")]
        hgt = base - top; cut = 0
        if name == "costs":
            for j, (lab, w) in enumerate(costs):
                a = tt - T(7, w)
                if a >= 0: cut += 0.13 * ease(a / 0.3)
        d.rounded_rectangle([x - 80, top, x + 80, base], 14, fill=(60, 56, 80))
        d.rounded_rectangle([x - 80, top + hgt * cut, x + 80, base], 14, fill=LIME)
        d.text((x, base + 30), "CE QUE TU FACTURES", font=font(18), fill=WHITE, anchor="mm")
        if name == "invoice":
            tag(im, "FACTURÉ, PAS GAGNÉ", 360, 200, lt - 0.1, CORAL, WHITE, 32, -3); s("pop", s0 + 0.1)
            person(d, 520, FLOOR + 30, 320, "green", "dot", "flat", -0.5, "short", (40, 30, 30))
        else:
            for j, (lab, w) in enumerate(costs):
                a = tt - T(7, w)
                tag(im, "– " + lab, 510, 300 + j * 100, a, [CORAL, GOLD, ICE, VIOLET, MINT][j], WHITE if j in (0, 3, 4) else INK, 24, (-1) ** j * 2)
                if a >= 0: s("swoosh", T(7, w))
    elif name in ("rules", "tonne", "roof"):
        d = street(im, tt, 11)
        if name == "rules":
            neon_card(im, "DES RÈGLES", 360, 440, lt - 0.05, "À CONNAÎTRE AVANT", (255, 120, 120), 460, 230); s("stamp", s0 + 0.05)
        elif name == "tonne":
            P.truck(d, 260, FLOOR + 10, 1.3, (200, 200, 210), "DÉCHETS")
            for j in range(5): P.box(d, 140 + j * 44, FLOOR - 200 - (j % 2) * 30, 0.5, (150, 120, 90))
            tag(im, "PLUS DE 0,5 TONNE", 360, 250, tt - T(8, "demi-tonne"), GOLD, INK, 32, -3); s("pop", T(8, "demi-tonne"))
            tag(im, "DÉCLARATION EN PRÉFECTURE", 360, 340, tt - T(8, "déclaration"), WHITE, INK, 26, 2); s("stamp", T(8, "déclaration"))
        else:
            P.house(d, 360, FLOOR, 420, 260)
            person(d, 300, FLOOR - 390, 200, "orange", "wide", "o", 0.3, "short", (40, 30, 30), sweat=True)
            tag(im, "PAS DE SÉCURITÉ", 360, 190, tt - T(8, "sécurité"), CORAL, WHITE, 30, -3); s("buzzer", T(8, "sécurité"))
            tag(im, "= PAS DE CHANTIER", 360, 270, tt - T(8, "chantier"), RECRED, WHITE, 30, 2); s("stamp", T(8, "chantier"))
    elif name == "checklist":
        d = street(im, tt, 12)
        tag(im, "MA RÈGLE", 360, 200, lt - 0.05, LIME, INK, 38, -3); s("whoosh", s0 + 0.05)
        for j, (lab, w) in enumerate((("UN PROBLÈME QUI REVIENT", "problème"), ("PEU DE CONCURRENCE", "peu"), ("UN CALCUL HONNÊTE", "calcul"))):
            a = tt - T(9, w); y = 380 + j * 150
            if a < 0: continue
            P.checkbox(d, 110, y, 34, (a - 0.1) / 0.3); s("ding", T(9, w) + 0.1)
            tag(im, lab, 400, y, a, WHITE, INK, 26, 0)
    elif name == "final":
        d = street(im, tt, 13)
        person(d, 170, FLOOR, 340, "green", "happy", "smile", 0.6, "short", (40, 30, 30))
        bubble(im, "Quel business je calcule ?", 430, 300, tt - T(10, "commentaire"), 26, "left"); s("plop", T(10, "commentaire"))
        tag(im, "DIS-LE EN COMMENTAIRE", 450, 440, tt - T(10, "commentaire") - 0.2, GOLD, INK, 24, 2)
        t_ab = T(10, "abonne"); tag(im, "ABONNE-TOI", 470, 660, tt - t_ab, CORAL, WHITE, 42, -4)
        if tt >= t_ab: s("pop", t_ab); s("sparkle", t_ab + 0.05)
        d = ImageDraw.Draw(im)
        d.text((360, 1172), "Contenu éducatif, pas un conseil en investissement.", font=font(19, 600), fill=(220, 220, 235), anchor="mm")
        d.text((360, 1202), "Aucun revenu n'est garanti.", font=font(19, 600), fill=(220, 220, 235), anchor="mm")
    return im

V = RB.Video("audio_X05", PLAN_DEF, KEYW, scene, hold=HOLD, bpm=94)
if __name__ == "__main__":
    V.render(sys.argv[1])
