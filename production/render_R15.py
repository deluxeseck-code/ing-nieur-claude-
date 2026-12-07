"""EXPLIQUÉ n° 15 au format REC : « Enfant majeur à la maison : ton frigo plein compte pour tes impôts » (07/12/2026).
Même sujet que la n° 10, refait à la demande de l'utilisateur avec d'autres personnages et une autre accroche (D-015, D-018).
Voix Kev (audio_X19, 11 clips, 1 456 crédits validés). Histoire inventée (Laurent, Hugo, Inès).
Sources : economie.gouv.fr et service-public F34931 (forfait 4 075 € revenus 2025) ; impots.gouv.fr et service-public F35777 (6EL / 6EM,
enfant non rattaché, l'enfant déclare la somme) ; correction en ligne du 29/07 au 30/11/2026 (impots.gouv.fr) ; LPF R*196-1 (réclamation,
revenus 2023 jusqu'au 31/12/2026). Calcul : 4 075 × 30 % = 1 222,50 € ; × 2 = 2 445 €.
Style : D-016, D-017. Aucune mention à l'image (elles vont dans la légende). Tout est dessiné par code (D-001).
Usage : python3 render_R15.py SORTIE.mp4
"""
import math, sys
from PIL import Image, ImageDraw
from render_R14 import *          # cuisine, frigo, produits, liste + helpers R09/R10/R11 (déclaration, téléphone, étalonnage)
import render_R09 as R9

R9.SUITS["laurent"] = (72, 78, 92); R9.SKINS["laurent"] = (214, 168, 132)
R9.SUITS["hugo"] = (96, 110, 84); R9.SKINS["hugo"] = (214, 168, 132)
R9.SUITS["ines"] = (120, 84, 100); R9.SKINS["ines"] = (214, 168, 132)

KEYW = {"majeur", "frigo", "compte", "impôts.", "31", "décembre.", "laurent.", "hugo,", "inès,", "loge,", "nourrit.", "rien.", "pension",
        "nature.", "déduit", "tickets", "forfait", "4", "075", "enfant,", "2025.", "deux", "forfaits.", "6el", "6em", "conditions.",
        "rattaché", "seul.", "30", "novembre.", "faux.", "réclamation,", "impots.gouv.", "trois", "2023,", "2026.", "somme", "non",
        "imposables.", "1", "200", "an.", "2", "400.", "grand", "déclaré,", "commentaire,", "abonne-toi.", "plein,"}
HOLD = {k: 0.25 for k in range(10)}

PLAN_DEF = [(0, None, 1, "hook"), (0, "Ce", 1, "taxes"), (0, "Et", 2, "deadline"),
            (1, None, 1, "laurent"), (1, "Il", 1, "pays"),
            (2, None, 1, "pension"),
            (3, None, 1, "forfait"),
            (4, None, 1, "cases"),
            (5, None, 1, "conditions"),
            (6, None, 1, "missed"), (6, "Il", 1, "claim"),
            (7, None, 1, "years"),
            (8, None, 1, "kids"),
            (9, None, 1, "gain"),
            (10, None, 1, "share"), (10, "toi,", 1, "ask"), (10, "Dis-le", 1, "comment"), (10, "Parce", 1, "loop")]

_decl = decl
def decl(d, x, y, s, *a, **k):   # ignore les tailles nulles ou négatives (début d'animation « back »)
    if s < 0.1: return (x, y, x, y)
    return _decl(d, x, y, s, *a, **k)

# ---------- personnages ----------
def laurent(d, x, feet, h=420, eyes="dot", mouth="smile", look=0.0, **kw):
    return person(d, x, feet, h, "laurent", eyes, mouth, look, "short", (150, 146, 140), glasses=True, **kw)
def hugo(d, x, feet, h=380, eyes="dot", mouth="smile", look=0.0, **kw):
    return person(d, x, feet, h, "hugo", eyes, mouth, look, "tuft", (90, 64, 44), **kw)
def ines(d, x, feet, h=370, eyes="dot", mouth="smile", look=0.0, **kw):
    return person(d, x, feet, h, "ines", eyes, mouth, look, "long", (60, 40, 30), **kw)

def plate(d, cx, cy, s=1.0):
    d.ellipse([cx - 70 * s, cy - 24 * s, cx + 70 * s, cy + 24 * s], fill=(236, 236, 236)); d.ellipse([cx - 40 * s, cy - 14 * s, cx + 40 * s, cy + 10 * s], fill=(196, 120, 80))

def scene_raw(V, name, im, lt, dur, tt, s0):
    s, T = V.sfx, V.T
    d = ImageDraw.Draw(im)
    # ---------- clip 0 ----------
    if name == "hook":   # « Ton enfant majeur vit encore chez toi, et le frigo se vide plus vite que ton compte ? »
        d = kitchen(im, tt, 0.2)
        a = tt - T(0, "frigo"); b = tt - T(0, "compte")
        n = 6 if a < 0 else max(0, 6 - int(a / 0.22))
        fridge(d, 200, FLOOR + 40, 1.0, n); s("click", 0.05); s("whoosh", 0.1)
        if a > 0:
            for j in range(6 - n): s("pop", T(0, "frigo") + j * 0.22, key=("fr", j))
            e = (a % 0.22) / 0.22
            if n > 0: item(d, ("jar", "milk", "tomato", "box", "egg", "bottle")[n - 1], 240 + 260 * e, 420 - 160 * math.sin(e * math.pi), 1.4)
        amt = 1240 - int(980 * ease(min(1, max(0, a) / 1.6)))
        bank_app(d, 560, 560, 0.62, "%d €" % amt, amt < 600)
        if b > 0: s("glitch", T(0, "compte")); s("slide_down", T(0, "compte") + 0.1)
        tag(im, "LE FRIGO", 200, 200, tt - T(0, "frigo"), WHITE, INK, 40, -3)
        tag(im, "TON COMPTE", 560, 200, b, CORAL, WHITE, 40, 3)
        V.hook_sounds()
        im = pulse(im, 0.25 * abs(math.sin(lt * 6)))
    elif name == "taxes":   # « Ce que tu dépenses pour lui peut faire baisser tes impôts. »
        d = night(im, tt, 3, 0.2)
        notice(d, 360, 560, 1.3, "IMPÔTS", "TON IMPÔT", CAFB)
        a = tt - T(0, "baisser")
        if a > 0:
            k = ease(min(1, a / 0.5)); arrow(d, 560, 400, 560, 400 + 260 * k, MINT, 16); s("slide_down", T(0, "baisser"))
        tag(im, "CE QUE TU DÉPENSES POUR LUI", 360, 190, lt - 0.05, WHITE, INK, 32, -3)
        E.slam_text(im, "BAISSE TES IMPÔTS", 360, 860, tt - T(0, "impôts"), 52, MINT, -3); s("cash", T(0, "impôts"))
    elif name == "deadline":   # « Et pour une des années, ça se joue avant le 31 décembre. »
        d = night(im, tt, 4, 0.25)
        k = back((lt - 0.05) / 0.3)
        if k > 0.1: P.calendar(d, 360, 560, 1.5 * min(1.05, k), "31", "DÉC", ring=min(1, max(0, tt - T(0, "31")) / 0.6))
        s("tictac", s0 + 0.1); s("stamp", T(0, "31"))
        tag(im, "POUR UNE DES ANNÉES", 360, 220, lt - 0.05, WHITE, INK, 38, -3)
        E.slam_text(im, "AVANT LE 31 DÉCEMBRE", 360, 870, tt - T(0, "31"), 46, CORAL, -3)
    # ---------- clip 1 ----------
    elif name == "laurent":   # « Voici Laurent. Hugo, vingt ans, et Inès, vingt-deux ans, vivent toujours chez lui. »
        d = kitchen(im, tt)
        laurent(d, 360, FLOOR + 140, 420, "dot", "smile", 0)
        tag(im, "LAURENT", 360, 170, lt - 0.1, GOLD, INK, 44, -3); s("pop", s0 + 0.1)
        a = tt - T(1, "Hugo"); b = tt - T(1, "Inès")
        if a > 0:
            hugo(d, 130 + 30 * (1 - ease(min(1, a / 0.4))), FLOOR + 160, 360, "dot", "smile", 0.4); s("pop", T(1, "Hugo"))
            tag(im, "HUGO, 20 ANS", 150, 300, a, WHITE, INK, 30, -3)
        if b > 0:
            ines(d, 590 - 30 * (1 - ease(min(1, b / 0.4))), FLOOR + 160, 350, "dot", "smile", -0.4); s("pop", T(1, "Inès"))
            tag(im, "INÈS, 22 ANS", 570, 300, b, WHITE, INK, 30, 3)
    elif name == "pays":   # « Il les loge, il les nourrit. Sur sa déclaration : rien. »
        d = kitchen(im, tt, 0.2)
        a = tt - T(1, "nourrit"); c = tt - T(1, "déclaration")
        if c < 0:
            k = back((lt - 0.05) / 0.3)
            if k > 0.1: house_icon(d, 200, 520, 1.2 * min(1.05, k)); s("pop", s0 + 0.05)
            tag(im, "IL LES LOGE", 200, 700, lt - 0.1, WHITE, INK, 34, -3)
            if a > 0:
                plate(d, 520, 520, 1.6 * min(1.05, back(a / 0.3))); s("pop", T(1, "nourrit"))
                tag(im, "IL LES NOURRIT", 520, 700, a, WHITE, INK, 34, 3)
        else:
            bx0, by0, bx1, by1 = decl(d, 360, 560, 1.5, "LAURENT", "6EL", "")
            d.text((bx1 - 14, (by0 + by1) / 2), "VIDE", font=font(30), fill=RECRED, anchor="rm")
            E.slam_text(im, "RIEN", 360, 200, tt - T(1, "rien"), 80, CORAL, -3); s("buzzer", T(1, "rien"))
    # ---------- clip 2 ----------
    elif name == "pension":   # « Pourtant, loger et nourrir un enfant majeur, c'est une pension alimentaire en nature. Et ça se déduit de tes revenus. »
        d = night(im, tt, 5, 0.2)
        a = tt - T(2, "pension"); b = tt - T(2, "déduit")
        house_icon(d, 220, 470, 0.9); plate(d, 500, 480, 1.3)
        d.text((360, 470), "+", font=font(90), fill=WHITE, anchor="mm")
        tag(im, "LOGER + NOURRIR", 360, 190, lt - 0.05, WHITE, INK, 40, -3); s("pop", s0 + 0.05)
        if a > 0: E.slam_text(im, "PENSION ALIMENTAIRE EN NATURE", 360, 660, a, 30, GOLD, -3); s("stamp", T(2, "pension"))
        if b > 0:
            tag(im, "SE DÉDUIT DE TES REVENUS", 360, 800, b, MINT, WHITE, 34, 2); s("cash", T(2, "déduit"))
    # ---------- clip 3 ----------
    elif name == "forfait":   # « Pas besoin de tickets de caisse. Il existe un forfait : 4 075 euros par an et par enfant, pour les revenus 2025. »
        d = night(im, tt, 6, 0.2)
        a = tt - T(3, "forfait"); b = tt - T(3, "enfant"); c = tt - T(3, "2025")
        if a < 0:
            for j in range(3):
                ticket(d, 200 + j * 160, 380, 300, 1.0); E.cross(d, 200 + j * 160, 530, 140, (lt - 0.4 - j * 0.12) / 0.25)
                s("scratch", s0 + 0.4 + j * 0.12, key=("tk", j))
            tag(im, "PAS DE TICKETS DE CAISSE", 360, 200, lt - 0.05, WHITE, INK, 34, -3)
        else:
            tag(im, "UN FORFAIT", 360, 200, a, GOLD, INK, 44, -3)
            E.slam_text(im, "4 075 €", 360, 480, tt - T(3, "075"), 120, GOLD, -3); s("cash", T(3, "075")); s("cine_hit", T(3, "075"))
            tag(im, "PAR AN ET PAR ENFANT", 360, 640, b, WHITE, INK, 36, 2); s("pop", T(3, "enfant"))
            tag(im, "REVENUS 2025", 360, 760, c, MINT, WHITE, 34, -2); s("ding", T(3, "2025"))
    # ---------- clip 4 ----------
    elif name == "cases":   # « Avec deux enfants, ça fait deux forfaits. Case 6EL pour le premier, case 6EM pour le deuxième. »
        d = kitchen(im, tt, 0.4)
        a = tt - T(4, "6EL"); b = tt - T(4, "6EM")
        tag(im, "2 ENFANTS = 2 FORFAITS", 360, 180, lt - 0.05, GOLD, INK, 40, -3); s("pop", s0 + 0.05)
        hugo(d, 180, FLOOR + 160, 300, "happy", "smile", 0.3); ines(d, 540, FLOOR + 160, 290, "happy", "smile", -0.3)
        if a > 0:
            decl(d, 180, 470, 1.0 * min(1.05, back(a / 0.3)), "HUGO", "6EL", "4 075 €", label="6EL"); s("stamp", T(4, "6EL"))
        if b > 0:
            decl(d, 540, 470, 1.0 * min(1.05, back(b / 0.3)), "INÈS", "6EM", "4 075 €", label="6EM"); s("stamp", T(4, "6EM"))
    # ---------- clip 5 ----------
    elif name == "conditions":   # « Mais il y a deux conditions. L'enfant n'est pas rattaché à ton foyer fiscal. Et il n'a pas de quoi vivre seul. »
        d = night(im, tt, 7, 0.2)
        tag(im, "2 CONDITIONS", 360, 200, lt - 0.05, CORAL, WHITE, 46, -3); s("sting", s0)
        for j, (txt, w) in enumerate((("PAS RATTACHÉ À TON FOYER FISCAL", "rattaché"), ("PAS DE QUOI VIVRE SEUL", "vivre"))):
            c = tt - T(5, w)
            if c > 0:
                yy = 470 + j * 200
                d.rounded_rectangle([60, yy - 60, 660, yy + 60], 20, fill=(44, 46, 64))
                P.checkbox(d, 120, yy, 30, (c - 0.3) / 0.4)
                d.text((165, yy), txt, font=font(24), fill=WHITE, anchor="lm")
                s("pop", T(5, w), key=("cd", j)); s("ding", T(5, w) + 0.6, key=("cdd", j))
    # ---------- clip 6 ----------
    elif name == "missed":   # « Laurent pensait avoir raté le coche : la correction en ligne fermait le 30 novembre. Faux. »
        d = kitchen(im, tt, 0.35)
        f = tt - T(6, "Faux")
        laurent(d, 520, FLOOR + 140, 400, "happy" if f > 0 else "line", "smile" if f > 0 else "flat", -0.4)
        a = tt - T(6, "correction")
        if a > 0:
            P.calendar(d, 200, 480, 0.9 * min(1.05, back(a / 0.3)), "30", "NOV")
            tag(im, "CORRECTION EN LIGNE FERMÉE", 360, 260, a, WHITE, INK, 30, -3); s("slam", T(6, "30"))
            if f < 0: E.cross(d, 200, 480, 180, (tt - T(6, "novembre")) / 0.3)
        tag(im, "RATÉ LE COCHE ?", 360, 170, lt - 0.05, CORAL, WHITE, 40, -3)
        if f > 0: E.slam_text(im, "FAUX", 360, 760, f, 110, MINT, -5); s("cine_hit", T(6, "Faux"))
    elif name == "claim":   # « Il reste la réclamation, depuis sa messagerie sur impots.gouv. »
        d = night(im, tt, 8, 0.2)
        a = tt - T(6, "réclamation"); b = tt - T(6, "messagerie")
        rows = [("MESSAGERIE", INK)]
        if b > 0: rows.append(("RÉCLAMATION", INK))
        if b > 0.5: rows.append(("CASE 6EL · 4 075 €", (40, 120, 90)))
        phone_screen(d, 360, 600, 0.95, "impots.gouv", rows, hl=len(rows) - 1)
        if b > 0: s("click", T(6, "messagerie")); s("type", T(6, "messagerie") + 0.5)
        tag(im, "IL RESTE LA RÉCLAMATION", 360, 180, a, GOLD, INK, 38, -3); s("ding", T(6, "réclamation"))
    # ---------- clip 7 ----------
    elif name == "years":   # « Et il peut remonter trois ans en arrière. Mais pour les revenus 2023, la date limite, c'est le 31 décembre 2026. »
        d = night(im, tt, 9, 0.2)
        a = tt - T(7, "2023"); b = tt - T(7, "31")
        tag(im, "3 ANS EN ARRIÈRE", 360, 180, lt - 0.05, WHITE, INK, 42, -3)
        for j, y in enumerate(("2023", "2024", "2025")):
            k = back((lt - 0.2 - j * 0.15) / 0.3)
            if k > 0.1:
                sc = 1.1 * min(1.05, k) * (1.15 if (j == 0 and a > 0) else 1)
                cx = 160 + j * 200; w2, h2 = 85 * sc, 100 * sc
                d.rounded_rectangle([cx - w2, 480 - h2, cx + w2, 480 + h2], int(16 * sc), fill=WHITE)
                d.rounded_rectangle([cx - w2, 480 - h2, cx + w2, 480 - h2 + 50 * sc], int(16 * sc), fill=RECRED if (j == 0 and a > 0) else (90, 96, 130))
                d.text((cx, 480 - h2 + 25 * sc), "REVENUS", font=font(int(22 * sc)), fill=WHITE, anchor="mm")
                d.text((cx, 480 + 25 * sc), y, font=font(int(50 * sc)), fill=INK, anchor="mm")
                if j == 0 and b > 0: d.ellipse([cx - w2 - 14, 480 - h2 - 14, cx + w2 + 14, 480 + h2 + 14], outline=RECRED, width=8)
            s("pop", s0 + 0.2 + j * 0.15, key=("yr", j))
        if a > 0: tag(im, "REVENUS 2023", 160, 650, a, CORAL, WHITE, 30, -3); s("sting", T(7, "2023"))
        if b > 0: E.slam_text(im, "LIMITE : 31/12/2026", 360, 840, b, 40, CORAL, -3); s("stamp", T(7, "31")); s("tictac", T(7, "31") + 0.3)
    # ---------- clip 8 ----------
    elif name == "kids":   # « En face, Hugo et Inès déclarent la somme reçue. Avec peu de revenus, ils peuvent rester non imposables. »
        d = kitchen(im, tt, 0.35)
        a = tt - T(8, "somme"); b = tt - T(8, "non")
        hugo(d, 180, FLOOR + 160, 320, "dot", "smile", 0.3); ines(d, 540, FLOOR + 160, 310, "dot", "smile", -0.3)
        tag(im, "EN FACE", 360, 170, lt - 0.05, WHITE, INK, 40, -3)
        if a > 0:
            for j, (x, who) in enumerate(((180, "HUGO"), (540, "INÈS"))):
                decl(d, x, 480, 0.85 * min(1.05, back((a - j * 0.2) / 0.3)), who, "", "4 075 €", label="REÇU"); s("pop", T(8, "somme") + j * 0.2, key=("kd", j))
        if b > 0: tag(im, "PEUVENT RESTER NON IMPOSABLES", 360, 860, b, MINT, WHITE, 30, 2); s("shimmer", T(8, "non"))
    # ---------- clip 9 ----------
    elif name == "gain":   # « Dans la tranche à 30 %, un forfait, c'est plus de 1 200 euros d'impôt en moins par an. Avec deux enfants, plus de 2 400. »
        d = night(im, tt, 10, 0.2)
        a = tt - T(9, "1"); b = tt - T(9, "deux")
        tag(im, "TRANCHE À 30 %", 360, 180, lt - 0.05, WHITE, INK, 42, -3); s("pop", s0 + 0.05)
        tag(im, "4 075 € × 30 %", 360, 290, tt - T(9, "forfait"), GOLD, INK, 36, 2)
        n = 2 if b > 0 else 1
        for j in range(n):
            h = 300 * ease(min(1, (a if j == 0 else b) / 0.6))
            x = 360 if n == 1 else 230 + j * 260
            d.rounded_rectangle([x - 90, 820 - h, x + 90, 820], 16, fill=MINT)
        if a > 0: E.slam_text(im, "+ DE 1 200 € / AN", 360, 440, a, 54, MINT, -3); s("cash", T(9, "1")); s("slide_up", T(9, "1"))
        if b > 0: E.slam_text(im, "2 ENFANTS : + DE 2 400 €", 360, 900, b, 44, GOLD, -2); s("cash", T(9, "deux"), key="g2")
    # ---------- clip 10 ----------
    elif name == "share":   # « Envoie ça à un parent qui a encore un grand à la maison. »
        d = night(im, tt, 12, 0, "bricks")
        x0, y0, x1, y1 = P.phone(d, 200, 600, 0.7, (40, 60, 90))
        d.rounded_rectangle([x0 + 14, y0 + 40, x1 - 14, y0 + 110], 16, fill=GOLD); d.text(((x0 + x1) / 2, y0 + 75), "regarde ça", font=font(26), fill=INK, anchor="mm")
        pressed = lt > 0.35
        d.rounded_rectangle([x0 + 30, y1 - 110, x1 - 30, y1 - 40], 30, fill=(120, 120, 130) if pressed else CAFB)
        d.text(((x0 + x1) / 2, y1 - 75), "ENVOYÉ" if pressed else "ENVOYER", font=font(26), fill=WHITE, anchor="mm")
        if pressed: s("click", s0 + 0.35)
        a = tt - T(10, "parent")
        if a > 0:
            laurent(d, 560, FLOOR + 40, 400, "dot", "smile", -0.5)
            if a < 0.6:
                px = 300 + 200 * ease(a / 0.6); py = 450 - 120 * math.sin(min(1, a / 0.6) * math.pi)
                d.polygon([(px - 30, py + 10), (px + 30, py - 14), (px - 8, py + 24)], fill=WHITE); s("swoosh", T(10, "parent"))
            else: s("ding", T(10, "parent") + 0.6)
        E.slam_text(im, "ENVOIE ÇA", 360, 170, lt - 0.02, 72, GOLD, -4); s("slam", s0)
        tag(im, "À UN PARENT AVEC UN GRAND À LA MAISON", 360, 880, tt - T(10, "grand"), WHITE, INK, 26, 2)
    elif name == "ask":   # « Et toi, tu l'as déjà déclaré, ce forfait ? »
        d = kitchen(im, tt, 0.3)
        laurent(d, 360, FLOOR + 40, 460, "dot", "smile", 0)
        E.slam_text(im, "ET TOI ?", 360, 170, lt - 0.02, 84, GOLD, -3); s("slam", s0)
        tag(im, "TU L'AS DÉJÀ DÉCLARÉ ?", 360, 290, tt - T(10, "déclaré"), WHITE, INK, 34, 3); s("pop", T(10, "déclaré"))
    elif name == "comment":   # « Dis-le en commentaire, et abonne-toi. »
        d = night(im, tt, 12, 0, "bricks")
        laurent(d, 160, FLOOR + 40, 380, "happy", "smile", 0.6)
        k = back((lt - 0.05) / 0.3)
        if k > 0.1:
            cx, cy = 490, 440
            d.rounded_rectangle([cx - 140 * k, cy - 100 * k, cx + 140 * k, cy + 80 * k], int(40 * k), fill=WHITE)
            d.polygon([(cx - 60 * k, cy + 78 * k), (cx - 100 * k, cy + 140 * k), (cx - 10 * k, cy + 78 * k)], fill=WHITE)
            for j in range(3): d.ellipse([cx - 70 + j * 70 - 15 * k, cy - 10 - 15 * k, cx - 70 + j * 70 + 15 * k, cy - 10 + 15 * k], fill=INK)
            s("plop", s0 + 0.05)
        tag(im, "DIS-LE EN COMMENTAIRE", 360, 200, lt - 0.05, GOLD, INK, 32, -2)
        a = tt - T(10, "abonne")
        if a > 0:
            kb = back(a / 0.2); pressed = a > 0.28; cx, cy = 490, 700
            if kb > 0.1:
                d.rounded_rectangle([cx - 160 * kb, cy - 55 * kb, cx + 160 * kb, cy + 55 * kb], int(28 * kb), fill=(120, 120, 130) if pressed else RECRED)
                d.text((cx, cy), "ABONNÉ" if pressed else "S'ABONNER", font=font(int(38 * min(1, kb))), fill=WHITE, anchor="mm")
            if pressed: s("click", T(10, "abonne") + 0.28); s("sparkle", T(10, "abonne") + 0.3)
    else:   # loop : « Parce que ce frigo plein, il compte aussi pour tes impôts. » : retour au frigo, cette fois il se remplit
        d = kitchen(im, tt, 0.2)
        a = tt - T(10, "plein"); b = tt - T(10, "impôts")
        fridge(d, 200, FLOOR + 40, 1.0, min(6, int(max(0, a) / 0.15)))
        if a > 0:
            for j in range(min(6, int(a / 0.15))): s("pop", T(10, "plein") + j * 0.15, key=("lp", j))
        if b > 0: decl(d, 540, 520, 0.9 * min(1.05, back(b / 0.3)), "LAURENT", "6EL", "4 075 €", label="6EL"); s("stamp", T(10, "impôts"))
        E.slam_text(im, "CE FRIGO PLEIN", 360, 160, lt - 0.02, 54, WHITE, -3); s("slam", s0); s("riser", s0)
        E.slam_text(im, "COMPTE POUR TES IMPÔTS", 360, 240, b, 40, GOLD, -2); s("cine_hit", T(10, "impôts"))
    return im

def scene(V, name, im, lt, dur, tt, s0):
    return grade(scene_raw(V, name, im, lt, dur, tt, s0))

V = RB.Video("audio_X19", PLAN_DEF, KEYW, scene, hold=HOLD, bpm=88)
V.recut = False
if __name__ == "__main__":
    V.render(sys.argv[1])
