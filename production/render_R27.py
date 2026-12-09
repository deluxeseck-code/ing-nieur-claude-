"""EXPLIQUÉ n° 27, format SÉRIE : « Le plus brillant à l'oral ne gagne pas toujours » (09/12/2026).
Histoire inventée (Hugo, brillant à l'oral ; Nadia, discrète ; la manager). 15 répliques (audio_X31) :
Hugo = Hugo, Nadia = Lisa, manager = Corinne, MR SECK = Kev.
ATTENTION : au 09/12/2026, seules 01, 02, 03 et 06 sont de vraies voix. Les 11 autres sont des silences PROVISOIRES
(« provisoire »: true dans clips.json, minutage estimé). Quand les vraies voix arrivent : remplacer les mp3 et clips.json,
puis supprimer audio_X31/_tight/ (cache).
Sources (légende seulement) : Kaplan, Klebanov & Sorensen, Journal of Finance 2012 ; Botelho et al., HBR 2017 (CEO Genome) ;
méta-analyses personnalité et revenus.
Style : D-016 à D-021 (lumineux, hook « whip », ambiance bureau).
Usage : python3 render_R27.py SORTIE.mp4
"""
import sys, json
from PIL import Image, ImageDraw
from render_R14 import *
import render_R09 as R9
import light_kit as LK

R9.SUITS["hugo"] = (60, 90, 160); R9.SKINS["hugo"] = (232, 196, 164)
R9.SUITS["nadia"] = (120, 100, 140); R9.SKINS["nadia"] = (170, 118, 86)
R9.SUITS["boss"] = (70, 74, 84); R9.SKINS["boss"] = (214, 170, 136)

SPK = ["vo", "vo", "hugo", "nadia", "vo", "manager", "vo", "vo", "vo", "vo", "vo", "vo", "nadia", "vo", "vo"]
NAME = {"hugo": "HUGO", "nadia": "NADIA", "manager": "LA MANAGER", "vo": "MR SECK"}
NCOL = {"hugo": (130, 160, 220), "nadia": (180, 160, 200), "manager": (170, 176, 188), "vo": (214, 190, 130)}

KEYW = {"charismatique", "réussir", "recruteurs", "résultats,", "brillant", "l'oral", "gagnait.", "hugo", "nadia.", "équipe,", "poste.",
        "présentation", "adoré", "tableau", "lundi.", "réunion,", "remarque.", "projet.", "trois", "retard.", "client", "hasard.", "charisme",
        "valeur,", "l'exécution", "finir,", "délais,", "rate.", "2012", "seize", "pdg.", "d'exécution.", "introvertis", "attentes.", "aide",
        "extraversion", "salaire", "faible.", "quelqu'un", "s'apprend.", "sérieux,", "place.", "moi", "présente.", "travail.", "montrer.",
        "discrète", "hugo", "nadia", "commentaire,", "abonne-toi."}
HOLD = {k: 0.12 for k in range(15)}; HOLD.update({0: 0.3, 5: 0.35, 6: 0.3, 10: 0.25, 12: 0.3})

PLAN_DEF = [(0, None, 1, "hook"), (0, "Beaucoup", 1, "recruit"), (0, "Pourtant,", 1, "loop_open"),
            (1, None, 1, "intro"), (1, "Même", 1, "same"),
            (2, None, 1, "hugo_pres"),
            (3, None, 1, "nadia_super"), (3, "Moi,", 1, "nadia_table"),
            (4, None, 1, "meeting"),
            (5, None, 1, "boss"),
            (6, None, 1, "later"), (6, "Et", 1, "client"),
            (7, None, 1, "not_luck"), (7, "charisme", 1, "charisma"), (7, "Mais", 1, "execution"),
            (8, None, 1, "study"), (8, "entreprises", 1, "liked"), (8, "Mais", 1, "result"),
            (9, None, 1, "genome"),
            (10, None, 1, "caveat"), (10, "Dans", 1, "weak_link"), (10, "Mais", 1, "weak"),
            (11, None, 1, "no_change"), (11, "parole,", 1, "learn"), (11, "heures", 1, "hours"),
            (12, None, 1, "nadia_present"),
            (13, None, 1, "do_work"), (13, "Puis", 1, "show_it"),
            (14, None, 1, "share"), (14, "toi,", 1, "askyou"), (14, "Dis-le", 1, "comment"), (14, "abonne", 1, "loop")]

def talk(V, tt, k, rest):
    lt = tt - V.STARTS[k]
    for _, a, b in V.CLIPS[k]["words"]:
        if a - 0.02 <= lt <= b + 0.02: return ("o", "big", "flat", "o")[int(tt * 11) % 4]
    return rest
def hugo(d, x, feet, h=450, eyes="dot", mouth="smile", look=0.0):
    return person(d, x, feet, h, "hugo", eyes, mouth, look, "tuft", (120, 80, 40))
def nadia(d, x, feet, h=440, eyes="dot", mouth="flat", look=0.0):
    return person(d, x, feet, h, "nadia", eyes, mouth, look, "bob", (24, 16, 14), glasses=True)
def boss(d, x, feet, h=460, eyes="dot", mouth="flat", look=0.0):
    return person(d, x, feet, h, "boss", eyes, mouth, look, "short", (150, 150, 156))
def Hg(V, tt, k, d, x=360, h=450, eyes="dot", mouth="smile", look=0.0):
    return hugo(d, x, FLOOR + 170, h, eyes, talk(V, tt, k, mouth) if SPK[k] == "hugo" else mouth, look)
def Nd(V, tt, k, d, x=360, h=440, eyes="dot", mouth="flat", look=0.0):
    return nadia(d, x, FLOOR + 170, h, eyes, talk(V, tt, k, mouth) if SPK[k] == "nadia" else mouth, look)
def Bs(V, tt, k, d, x=360, h=460, eyes="dot", mouth="flat", look=0.0):
    return boss(d, x, FLOOR + 170, h, eyes, talk(V, tt, k, mouth) if SPK[k] == "manager" else mouth, look)

# ---------- décors clairs ----------
def _dimit(im, dim):
    if dim: im.paste(Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), dim * 0.3))
    return ImageDraw.Draw(im)
def openspace(im, tt, dim=0.0):   # open space : baie vitrée (light_kit.office) + bureaux au premier plan
    d = LK.office(im, tt, table=False)
    for x0 in (30, 400):
        d.rounded_rectangle([x0, FLOOR - 30, x0 + 290, FLOOR], 8, fill=(236, 232, 224)); d.rectangle([x0 + 20, FLOOR, x0 + 34, FLOOR + 110], fill=(170, 166, 160)); d.rectangle([x0 + 256, FLOOR, x0 + 270, FLOOR + 110], fill=(170, 166, 160))
        d.rounded_rectangle([x0 + 90, FLOOR - 150, x0 + 210, FLOOR - 60], 8, fill=(44, 48, 60)); d.rectangle([x0 + 145, FLOOR - 60, x0 + 155, FLOOR - 30], fill=(130, 136, 146))
        d.rounded_rectangle([x0 + 98, FLOOR - 142, x0 + 202, FLOOR - 68], 5, fill=(214, 232, 246))
    return _dimit(im, dim)
def meeting(im, tt, spot_x=None, dim=0.0):   # salle de réunion : grand écran, table
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, FLOOR + 40], fill=(228, 230, 236)); d.rectangle([0, FLOOR + 40, W, H], fill=(150, 154, 166))
    d.rounded_rectangle([150, 120, 570, 380], 14, fill=(40, 44, 56)); d.rounded_rectangle([164, 134, 556, 366], 8, fill=(236, 242, 250))
    for j, hgt in enumerate((60, 110, 90, 150)): d.rectangle([210 + j * 80, 330 - hgt, 260 + j * 80, 330], fill=(110, 150, 220))
    d.text((360, 160), "PRÉSENTATION", font=font(26), fill=INK, anchor="mm")
    if spot_x is not None:
        g = E.glow_layer(lambda q: q.polygon([(spot_x - 30, 0), (spot_x + 30, 0), (spot_x + 160, FLOOR + 180), (spot_x - 160, FLOOR + 180)], fill=(255, 240, 200, 90)), 30); im.paste(g, (0, 0), g)
    return _dimit(im, dim)
def table_front(d, y=None):
    y = y or FLOOR + 30
    d.rounded_rectangle([20, y, 700, y + 40], 12, fill=(176, 140, 108)); d.rectangle([60, y + 40, 80, H], fill=(130, 100, 80)); d.rectangle([640, y + 40, 660, H], fill=(130, 100, 80))

def sheet(d, x, y, k, title="TABLEAU", done=True):
    if k <= 0: return
    w, h = 170 * k, 220 * k
    d.rounded_rectangle([x - w + 6, y - h + 8, x + w + 6, y + h + 8], 12, fill=(160, 164, 172))
    d.rounded_rectangle([x - w, y - h, x + w, y + h], 12, fill=PAPER)
    if k > 0.5:
        d.text((x, y - h + 40 * k), title, font=font(int(30 * k)), fill=INK, anchor="mm")
        for r in range(5):
            for c in range(3):
                yy = y - h + (80 + r * 50) * k; xx = x - w + (24 + c * 106) * k
                d.rounded_rectangle([xx, yy, xx + 92 * k, yy + 34 * k], 4, fill=(220, 232, 244) if (r + c) % 2 else (236, 242, 248))
        if done: d.line([(x + w - 60 * k, y + h - 40 * k), (x + w - 40 * k, y + h - 20 * k), (x + w - 10 * k, y + h - 64 * k)], fill=MINT, width=max(3, int(8 * k)))

def gauge(d, x, y, label, v, col, a):
    k = 1.0 if a >= 0.6 else ease(max(0.0, a / 0.6))
    d.rounded_rectangle([x, y, x + 440, y + 50], 24, fill=(226, 230, 238))
    if k > 0.02: d.rounded_rectangle([x, y, x + max(50, 440 * v * k), y + 50], 24, fill=col)
    d.text((x, y - 28), label, font=font(26), fill=WHITE, anchor="lm", stroke_width=3, stroke_fill=(20, 24, 34))

def big_num(im, txt, x, y, a, size=110, col=GOLD):
    if a < 0: return
    d = ImageDraw.Draw(im); k = back(a / 0.25) if a < 0.25 else 1.0
    if k > 0.1: d.text((x + 5, y + 7), txt, font=font(int(size * k)), fill=(0, 0, 0), anchor="mm"); d.text((x, y), txt, font=font(int(size * k)), fill=col, anchor="mm", stroke_width=5, stroke_fill=(12, 10, 16))

def scene_raw(V, name, im, lt, dur, tt, s0):
    s, T = V.sfx, V.T
    d = ImageDraw.Draw(im)
    if name == "hook":   # « Tu penses qu'il faut être charismatique pour réussir ? »
        d = meeting(im, tt, 220); V.hook_sounds()
        Hg(V, tt, 0, d, 220, 460, "happy", "big", 0.3); Nd(V, tt, 0, d, 560, 400, "dot", "flat", -0.3)
        tag(im, "CHARISMATIQUE ?", 360, 440, tt - T(0, "charismatique"), GOLD, INK, 38, -3); s("pop", T(0, "charismatique"))
    elif name == "recruit":   # « Beaucoup de recruteurs aussi. »
        d = openspace(im, tt)
        for j, x in enumerate((180, 360, 540)):
            d.rounded_rectangle([x - 70, 560, x + 70, 740], 10, fill=WHITE, outline=(180, 186, 198), width=3)
            d.ellipse([x - 22, 590, x + 22, 634], fill=(200, 206, 216)); d.rectangle([x - 40, 650, x + 40, 660], fill=(200, 206, 216)); d.rectangle([x - 40, 676, x + 20, 686], fill=(200, 206, 216))
        a = tt - T(0, "recruteurs")
        if a > 0: d.rounded_rectangle([110, 550, 250, 750], 12, outline=GOLD, width=8); s("ui_tick", T(0, "recruteurs"))
        tag(im, "« À L'AISE À L'ORAL »", 180, 470, a, GOLD, INK, 26, -3)
    elif name == "loop_open":   # « Pourtant, quand des chercheurs ont regardé les résultats, ce n'est pas le plus brillant à l'oral qui gagnait. »
        d = LK.stage(im, tt, 360)
        a = ease(max(0, min(1, (tt - T(0, "résultats,")) / 0.8)))
        d.rounded_rectangle([170, 420, 550, 720], 18, fill=WHITE); d.text((360, 460), "RÉSULTATS", font=font(30), fill=INK, anchor="mm")
        for j, (v, c) in enumerate(((0.55, (110, 150, 220)), (0.85, MINT))):
            hh = 200 * v * a; d.rectangle([250 + j * 140, 690 - hh, 330 + j * 140, 690], fill=c)
        tag(im, "LE PLUS BRILLANT ?", 360, 200, tt - T(0, "brillant"), WHITE, INK, 34, -2); s("sting", T(0, "gagnait."))
        E.cross(d, 360, 200, 60, (tt - T(0, "gagnait.")) / 0.4)
    elif name == "intro":   # « Voici Hugo et Nadia. »
        d = openspace(im, tt); Hg(V, tt, 1, d, 200, 460, "happy", "smile", 0.3); Nd(V, tt, 1, d, 530, 440, "dot", "smile", -0.3)
        tag(im, "HUGO", 200, 150, tt - T(1, "Hugo"), (130, 160, 220), WHITE, 36, -3); s("ui_tick", T(1, "Hugo"))
        tag(im, "NADIA", 530, 150, tt - T(1, "Nadia."), (180, 160, 200), WHITE, 36, 3); s("ui_tick", T(1, "Nadia."), key="n")
    elif name == "same":   # « Même équipe, même poste. »
        d = openspace(im, tt); Hg(V, tt, 1, d, 200, 460, "dot", "smile", 0.3); Nd(V, tt, 1, d, 530, 440, "dot", "smile", -0.3)
        tag(im, "MÊME ÉQUIPE", 360, 150, tt - T(1, "équipe,"), WHITE, INK, 34, -2)
        tag(im, "MÊME POSTE", 360, 240, tt - T(1, "poste."), WHITE, INK, 34, 2); s("pop", T(1, "poste."))
    elif name == "hugo_pres":   # Hugo : « Vous avez vu ma présentation ? Le client a adoré ! »
        d = meeting(im, tt, 250); table_front(d); Hg(V, tt, 2, d, 250, 470, "happy", "big", 0.2)
        Nd(V, tt, 2, d, 600, 380, "dot", "flat", -0.4)
        tag(im, "LE CLIENT A ADORÉ !", 360, 440, tt - T(2, "adoré"), GOLD, INK, 34, -3); s("cash", T(2, "adoré"))
    elif name == "nadia_super":   # Nadia : « Super. »
        d = openspace(im, tt); Nd(V, tt, 3, d, 360, 450, "dot", "smile", 0.0)
    elif name == "nadia_table":   # « Moi, j'ai fini le tableau qu'il attendait depuis lundi. »
        d = openspace(im, tt); Nd(V, tt, 3, d, 480, 440, "dot", "smile", -0.4)
        sheet(d, 210, 470, 0.7 * back(min(1, (tt - T(3, "tableau")) / 0.3)) if tt > T(3, "tableau") else 0); s("paper", T(3, "tableau"))
        tag(im, "DEPUIS LUNDI", 210, 170, tt - T(3, "lundi."), CORAL, WHITE, 30, -3)
    elif name == "meeting":   # « En réunion, tout le monde regarde Hugo. Nadia, personne ne la remarque. »
        d = meeting(im, tt, 220, 0.0); table_front(d)
        Hg(V, tt, 4, d, 220, 470, "happy", "big", 0.2); Nd(V, tt, 4, d, 580, 380, "dot", "flat", -0.2)
        for j, x in enumerate((380, 470)):
            d.ellipse([x - 26, FLOOR - 10, x + 26, FLOOR + 42], fill=(200, 206, 216))
        a = tt - T(4, "remarque.")
        tag(im, "TOUS LES REGARDS", 220, 120, tt - T(4, "regarde"), GOLD, INK, 28, -3); s("ui_tick", T(4, "regarde"))
        if a > 0: d.ellipse([580 - 90, FLOOR - 220, 600 + 90, FLOOR + 200], outline=(170, 176, 188), width=4)
        tag(im, "PERSONNE", 580, 440, a, (170, 176, 188), WHITE, 26, 3)
    elif name == "boss":   # Manager : « Hugo, tu prends le nouveau projet. »
        d = openspace(im, tt); Bs(V, tt, 5, d, 160, 470, "dot", "smile", 0.4); Hg(V, tt, 5, d, 400, 450, "happy", "smile", -0.3); Nd(V, tt, 5, d, 610, 410, "dot", "flat", -0.4)
        tag(im, "NOUVEAU PROJET → HUGO".replace("→", ">"), 360, 150, tt - T(5, "projet."), (130, 160, 220), WHITE, 30, -2); s("stamp", T(5, "projet."))
    elif name == "later":   # « Trois mois plus tard, le projet a pris du retard. »
        d = openspace(im, tt, 0.1)
        a = tt - T(6, "Trois")
        if a > 0:
            d.rounded_rectangle([120, 220, 320, 420], 16, fill=WHITE, outline=(170, 176, 186), width=3); d.rounded_rectangle([120, 220, 320, 280], 16, fill=RECRED)
            d.text((220, 250), "+ 3 MOIS", font=font(30), fill=WHITE, anchor="mm"); d.text((220, 350), "?", font=font(70), fill=INK, anchor="mm"); s("swoosh", T(6, "Trois"))
        b = tt - T(6, "retard.")
        if b > 0:
            d.rounded_rectangle([380, 300, 640, 360], 20, fill=(226, 230, 238)); d.rounded_rectangle([380, 300, 380 + 260 * 0.35, 360], 20, fill=CORAL)
            d.text((510, 400), "EN RETARD", font=font(30), fill=CORAL, anchor="mm"); s("buzzer", T(6, "retard."))
        Hg(V, tt, 6, d, 520, 420, "dot", "o", -0.3)
    elif name == "client":   # « Et c'est le client qui demande : qui a fait ce tableau ? »
        d = openspace(im, tt)
        sheet(d, 230, 440, 0.62)
        bubble(im, "Qui a fait ce tableau ?", 470, 230, tt - T(6, "demande"), 28, "left"); s("plop", T(6, "demande"))
        Nd(V, tt, 6, d, 540, 430, "happy", "smile", -0.4)
    elif name == "not_luck":   # « Ce n'est pas un hasard. »
        d = LK.stage(im, tt, 360)
        E.slam_text(im, "PAS UN HASARD", 360, 480, lt - 0.05, 66, GOLD, -3); s("slam", s0 + 0.05)
    elif name == "charisma":   # « Le charisme attire l'attention au début. »
        d = LK.stage(im, tt, 360)
        hugo(d, 360, FLOOR + 170, 460, "happy", "big", 0.0)
        tag(im, "CHARISME = ATTENTION", 360, 160, tt - T(7, "charisme"), GOLD, INK, 32, -2); s("shimmer", T(7, "charisme"))
        tag(im, "AU DÉBUT", 360, 250, tt - T(7, "début."), WHITE, INK, 30, 2)
    elif name == "execution":   # « Mais ce qui crée de la valeur, c'est l'exécution : finir, tenir les délais, recommencer quand ça rate. »
        d = LK.stage(im, tt, 360)
        nadia(d, 170, FLOOR + 170, 420, "dot", "smile", 0.4)
        tag(im, "VALEUR = EXÉCUTION", 420, 160, tt - T(7, "l'exécution"), MINT, WHITE, 32, -2); s("ding", T(7, "l'exécution"))
        for j, (w, lab) in enumerate((("finir,", "FINIR"), ("délais,", "TENIR LES DÉLAIS"), ("recommencer", "RECOMMENCER"))):
            tag(im, "✓ " .replace("✓ ", "") + lab, 470, 300 + j * 100, tt - T(7, w), WHITE, INK, 28, 0); s("ui_tick", T(7, w), key="e%d" % j)
    elif name in ("study", "liked", "result"):   # étude de 2012 (316 candidats PDG)
        d = LK.stage(im, tt, 360)
        a0 = tt - T(8, "2012")
        if a0 > 0:
            d.rounded_rectangle([120, 120, 600, 300], 18, fill=WHITE)
            d.text((360, 170), "ÉTUDE · 2012", font=font(30), fill=(110, 116, 130), anchor="mm")
        a1 = tt - T(8, "seize")
        if a1 > 0: d.text((360, 245), "316 CANDIDATS PDG", font=font(int(44 * min(1, back(a1 / 0.25)))), fill=INK, anchor="mm"); s("stamp", T(8, "seize"))
        if name in ("liked", "result"):
            gauge(d, 140, 420, "RECRUTÉS POUR : L'ORAL", 0.8, (110, 150, 220), tt - T(8, "entreprises"))
        if name == "result":
            gauge(d, 140, 560, "RÉUSSITE : L'EXÉCUTION", 0.9, MINT, tt - T(8, "réussite"))
            tag(im, "PLUS LIÉE À L'EXÉCUTION", 360, 700, tt - T(8, "d'exécution."), MINT, WHITE, 28, -2); s("ding", T(8, "d'exécution."))
    elif name == "genome":   # « Une autre grande étude sur des dirigeants le confirme : les introvertis dépassaient un peu plus souvent les attentes. »
        d = LK.stage(im, tt, 360)
        tag(im, "AUTRE ÉTUDE · DIRIGEANTS", 360, 160, lt - 0.05, WHITE, INK, 28, -2)
        a = tt - T(9, "introvertis")
        nadia(d, 250, FLOOR + 170, 360, "dot", "smile", 0.2); hugo(d, 480, FLOOR + 170, 360, "dot", "smile", -0.2)
        if a > 0:
            k = min(1, a / 0.6); base = 470
            d.rounded_rectangle([200, base - 150 * k, 300, base], 10, fill=MINT); d.rounded_rectangle([430, base - 120 * k, 530, base], 10, fill=(110, 150, 220))
            d.text((250, base + 30), "INTROVERTIS", font=font(22), fill=WHITE, anchor="mm"); d.text((480, base + 30), "EXTRAVERTIS", font=font(22), fill=WHITE, anchor="mm")
        tag(im, "UN PEU PLUS SOUVENT", 360, 300, tt - T(9, "souvent"), GOLD, INK, 30, 2); s("ui_tick", T(9, "souvent"))
    elif name in ("caveat", "weak_link", "weak"):   # « Attention, le charisme aide quand même… le lien existe. Mais il est faible. »
        d = LK.stage(im, tt, 360)
        tag(im, "ATTENTION", 360, 160, tt - T(10, "Attention,"), CORAL, WHITE, 36, -3); s("sting", s0) if name == "caveat" else None
        tag(im, "LE CHARISME AIDE", 360, 260, tt - T(10, "aide"), WHITE, INK, 30, 2)
        if name in ("weak_link", "weak"):
            tag(im, "EXTRAVERSION ↔ SALAIRE".replace("↔", "/"), 360, 400, tt - T(10, "extraversion"), (110, 150, 220), WHITE, 28, -2)
            a = tt - T(10, "faible.")
            gauge(d, 140, 560, "FORCE DU LIEN", 0.12, GOLD, a if name == "weak" else -1)
            if name == "weak": tag(im, "FAIBLE", 360, 680, a, GOLD, INK, 40, 2); s("pop", T(10, "faible."))
    elif name == "no_change":   # « Donc tu n'as pas besoin de devenir quelqu'un d'autre. »
        d = openspace(im, tt); Nd(V, tt, 11, d, 360, 450, "happy", "smile", 0.0)
        tag(im, "RESTE TOI-MÊME", 360, 160, tt - T(11, "quelqu'un"), MINT, WHITE, 34, -2); s("sparkle", T(11, "quelqu'un"))
    elif name == "learn":   # « La parole, ça s'apprend. »
        d = meeting(im, tt, 360); Nd(V, tt, 11, d, 360, 450, "dot", "smile", 0.0)
        tag(im, "LA PAROLE S'APPREND", 360, 440, tt - T(11, "s'apprend."), GOLD, INK, 32, -2); s("ding", T(11, "s'apprend."))
    elif name == "hours":   # « Les heures de travail sérieux, personne ne peut les faire à ta place. »
        d = openspace(im, tt, 0.05); Nd(V, tt, 11, d, 520, 430, "dot", "smile", -0.3)
        n = int(max(0, lt - 0.1) * 6)
        for j in range(min(n, 12)):
            x = 90 + (j % 4) * 80; y = 240 + (j // 4) * 90
            d.ellipse([x - 30, y - 30, x + 30, y + 30], fill=WHITE, outline=INK, width=4); d.line([(x, y), (x, y - 20)], fill=INK, width=4); d.line([(x, y), (x + 14, y)], fill=INK, width=4)
        if n: s("tictac", s0 + 0.15)
        tag(im, "PERSONNE À TA PLACE", 360, 140, tt - T(11, "place."), WHITE, INK, 30, -2)
    elif name == "nadia_present":   # Nadia : « Cette fois, c'est moi qui présente. »
        d = meeting(im, tt, 260); table_front(d); Nd(V, tt, 12, d, 260, 460, "happy", "smile", 0.2); Hg(V, tt, 12, d, 600, 380, "dot", "smile", -0.4)
        tag(im, "C'EST MOI QUI PRÉSENTE", 360, 440, tt - T(12, "présente."), MINT, WHITE, 30, -2); s("shimmer", T(12, "présente."))
    elif name == "do_work":   # « Fais le travail. »
        d = LK.stage(im, tt, 360)
        sheet(d, 360, 520, 0.85 * back(min(1, (lt - 0.05) / 0.3)) if lt > 0.05 else 0)
        E.slam_text(im, "FAIS LE TRAVAIL", 360, 170, lt - 0.05, 62, GOLD, -3); s("slam", s0 + 0.05)
    elif name == "show_it":   # « Puis apprends à le montrer. »
        d = meeting(im, tt, 360); Nd(V, tt, 13, d, 360, 450, "happy", "big", 0.0)
        E.slam_text(im, "PUIS MONTRE-LE", 360, 440, lt - 0.05, 56, GOLD, -3); s("slam", s0 + 0.05)
    elif name == "share":   # « Envoie ça à la personne la plus discrète de ton équipe. »
        d = openspace(im, tt, 0.1)
        x0, y0, x1, y1 = P.phone(d, 220, 580, 0.7, (40, 60, 90))
        d.rounded_rectangle([x0 + 14, y0 + 40, x1 - 14, y0 + 110], 16, fill=GOLD); d.text(((x0 + x1) / 2, y0 + 75), "pour toi", font=font(24), fill=INK, anchor="mm")
        pressed = lt > 0.35
        d.rounded_rectangle([x0 + 30, y1 - 110, x1 - 30, y1 - 40], 30, fill=(120, 120, 130) if pressed else CAFB)
        d.text(((x0 + x1) / 2, y1 - 75), "ENVOYÉ" if pressed else "ENVOYER", font=font(26), fill=WHITE, anchor="mm")
        if pressed: s("click", s0 + 0.35)
        Nd(V, tt, 14, d, 540, 430, "dot", "smile", -0.5)
        E.slam_text(im, "ENVOIE ÇA", 360, 180, lt - 0.02, 72, GOLD, -4); s("slam", s0)
    elif name == "askyou":   # « Et toi, tu es plutôt Hugo ou plutôt Nadia ? »
        d = openspace(im, tt); Hg(V, tt, 14, d, 200, 450, "happy", "smile", 0.3); Nd(V, tt, 14, d, 530, 440, "happy", "smile", -0.3)
        E.slam_text(im, "ET TOI ?", 360, 150, lt - 0.02, 84, GOLD, -3); s("slam", s0)
        tag(im, "HUGO", 200, 280, tt - T(14, "Hugo"), (130, 160, 220), WHITE, 34, -3)
        tag(im, "NADIA", 530, 280, tt - T(14, "Nadia"), (180, 160, 200), WHITE, 34, 3); s("ui_tick", T(14, "Nadia"))
    elif name == "comment":   # « Dis-le en commentaire, »
        d = openspace(im, tt, 0.05); Nd(V, tt, 14, d, 160, 420, "happy", "smile", 0.6)
        k = back((lt - 0.05) / 0.3)
        if k > 0.1:
            cx, cy = 490, 440
            d.rounded_rectangle([cx - 140 * k, cy - 100 * k, cx + 140 * k, cy + 80 * k], int(40 * k), fill=WHITE, outline=(150, 156, 164), width=3)
            d.polygon([(cx - 60 * k, cy + 78 * k), (cx - 100 * k, cy + 140 * k), (cx - 10 * k, cy + 78 * k)], fill=WHITE)
            for j in range(3): d.ellipse([cx - 70 + j * 70 - 15 * k, cy - 10 - 15 * k, cx - 70 + j * 70 + 15 * k, cy - 10 + 15 * k], fill=INK)
            s("plop", s0 + 0.05)
        tag(im, "DIS-LE EN COMMENTAIRE", 360, 200, lt - 0.05, GOLD, INK, 32, -2)
    else:   # loop : « et abonne-toi. » → retour à la salle de réunion du hook, Nadia dans la lumière cette fois
        d = meeting(im, tt, 560); Hg(V, tt, 14, d, 220, 430, "dot", "smile", 0.3); Nd(V, tt, 14, d, 560, 450, "happy", "smile", -0.3)
        b = lt - 0.05
        if b > 0:
            kb = back(b / 0.2); pressed = b > 0.35; cx, cy = 360, 450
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

V = SerieVideo("audio_X31", PLAN_DEF, KEYW, scene, hold=HOLD, end=1.3, bpm=86)
V.recut = False
V.light = True; V.hook_style = "whip"
_STAGE = {"loop_open", "not_luck", "charisma", "execution", "study", "liked", "result", "genome", "caveat", "weak_link", "weak", "do_work"}
V.bed = [(a, b, "none" if nm in _STAGE else "bureau") for a, nm, k, b in V.PLANS]; V.bed_gain = 0.45   # D-020
V.score = [(0.0, V.TOTAL, 0.8)]; V.score_kind = "bright"; V.score_gain = 0.2
V.clip_fx = {k: "aecho=0.8:0.5:22|40:0.10|0.06" for k in (2, 3, 5, 12)}   # salle de réunion / open space
PROVISOIRE = [c["file"] for c in json.load(open("audio_X31/clips.json")) if c.get("provisoire")]
if __name__ == "__main__":
    if PROVISOIRE: print("ATTENTION : voix provisoires (silence) :", ", ".join(PROVISOIRE))
    V.render(sys.argv[1])
