"""EXPLIQUÉ n° 13 au format REC : « Tu restes plus tard que ton collègue pour le même salaire : tes heures sup se paient » (06/12/2026).
Script à haute rétention (D-015). Voix Kev (audio_X17, 11 clips, 1 508 crédits validés). Histoire inventée (Karim).
Sources : Stanley, Neck & Neck, J. Exp. Soc. Psychol. 106 (2023) ; Code du travail L3121-28 (heures sup : majoration ou repos),
taux légaux 25 % / 50 % sans accord (economie.gouv.fr) ; Cass. soc. 14/11/2018 n° 17-16.959, 8/07/2020 n° 18-23.366 ;
prescription 3 ans (L3245-1). Calcul : SMIC 12,31 €/h × 1,25 × 6 h = 92 € brut par semaine.
Style : D-016 (une action visible par idée, un plan par phrase), D-017 (adultes, palette sobre, étalonnage).
Aucune mention à l'image : elles vont dans la légende. Tout est dessiné par code (D-001).
Usage : python3 render_R13.py SORTIE.mp4
"""
import math, sys
from PIL import Image, ImageDraw
from render_R11 import *          # helpers R09/R10/R11 : personnages adultes, bureau, tribunal, jauge, bouclier, étalonnage
import render_R09 as R9

R9.SUITS["karim"] = (64, 72, 96); R9.SKINS["karim"] = (176, 122, 88)
R9.SUITS["colleague"] = (110, 96, 80); R9.SKINS["colleague"] = (228, 186, 150)

KEYW = {"collègue", "17", "toi,", "19", "mois,", "salaire.", "loi", "paient.", "karim.", "soir,", "chef", "rester", "oui.", "toujours.",
        "pire", "2023", "managers", "gratuit", "loyaux.", "acceptent", "piège", "referme.", "35", "semaine.", "au-delà,", "supplémentaire.",
        "cher.", "accord", "25", "huit", "50", "repos", "quinze", "récup.", "signé", "cour", "cassation,", "dues", "acceptées,", "dire,",
        "travail", "nécessaires.", "trois", "réflexes.", "note", "heures.", "l'arrivée,", "départ,", "mails", "tard.", "preuve,", "paiement.",
        "fiche", "paie.", "sup", "majoration.", "écrit.", "ans", "réclamer.", "compte", "six", "smic,", "90", "bruts", "dernier",
        "bureau.", "combien", "trop", "commentaire,", "abonne-toi.", "temps,", "cadeau."}
HOLD = {k: 0.25 for k in range(10)}

PLAN_DEF = [(0, None, 1, "hook"), (0, "fin", 1, "payslips"), (0, "Sauf", 1, "law"),
            (1, None, 1, "karim"), (1, "Karim", 2, "yes"),
            (2, None, 1, "study"), (2, "acceptent", 1, "spiral"),
            (3, None, 1, "h35"),
            (4, None, 1, "rate"), (4, "alors", 1, "rest"),
            (5, None, 1, "nosign"), (5, "Cour", 1, "court"),
            (6, None, 1, "note"), (6, "Sans", 1, "proof"),
            (7, None, 1, "payslip"),
            (8, None, 1, "letter"), (8, "trois", 2, "years"),
            (9, None, 1, "count"),
            (10, None, 1, "share"), (10, "toi,", 1, "ask"), (10, "Dis-le", 1, "comment"), (10, "Parce", 1, "loop")]

# ---------- personnages ----------
def karim(d, x, feet, h=400, eyes="dot", mouth="smile", look=0.0, **kw):
    return person(d, x, feet, h, "karim", eyes, mouth, look, "short", (24, 18, 16), **kw)
def colleague(d, x, feet, h=400, eyes="dot", mouth="smile", look=0.0, **kw):
    return person(d, x, feet, h, "colleague", eyes, mouth, look, "tuft", (150, 110, 70), **kw)

# ---------- décors ----------
def openspace(im, tt, night_=0.0):
    """Plateau de bureaux ; night_ = 0 jour, 1 nuit (une seule lampe allumée)."""
    d = ImageDraw.Draw(im)
    top = tuple(int(a * (1 - night_) + b * night_) for a, b in zip((86, 92, 110), (22, 26, 44)))
    d.rectangle([0, 0, W, FLOOR + 40], fill=top); d.rectangle([0, FLOOR + 40, W, H], fill=tuple(int(v * (1 - 0.4 * night_)) for v in (60, 62, 74)))
    d.rectangle([40, 140, 680, 400], fill=tuple(int(a * (1 - night_) + b * night_) for a, b in zip((150, 176, 200), (16, 20, 38))))
    for j in range(5): d.rectangle([40 + j * 160 - 4, 140, 40 + j * 160 + 4, 400], fill=(80, 84, 100))
    if night_ > 0.5:
        for j in range(9): d.ellipse([70 + (j * 71) % 600, 160 + (j * 43) % 220, 74 + (j * 71) % 600, 164 + (j * 43) % 220], fill=(220, 220, 236))
    return d

def desk(d, x, base, lit=True, screen=True):
    d.rounded_rectangle([x - 150, base - 20, x + 150, base + 6], 6, fill=(110, 86, 66))
    d.rectangle([x - 136, base + 6, x - 122, base + 120], fill=(88, 68, 54)); d.rectangle([x + 122, base + 6, x + 136, base + 120], fill=(88, 68, 54))
    if screen:
        d.rounded_rectangle([x - 70, base - 130, x + 70, base - 40], 8, fill=(30, 30, 38)); d.rectangle([x - 60, base - 122, x + 60, base - 48], fill=(120, 170, 200) if lit else (40, 44, 56))
        d.rectangle([x - 8, base - 40, x + 8, base - 20], fill=(60, 60, 70))
    # lampe d'architecte
    d.line([(x + 110, base - 20), (x + 90, base - 120), (x + 40, base - 160)], fill=(70, 70, 80), width=7)
    d.polygon([(x + 20, base - 180), (x + 70, base - 150), (x + 30, base - 120)], fill=(70, 70, 80))
    if lit: d.polygon([(x + 50, base - 135), (x - 40, base - 20), (x + 120, base - 20)], fill=(70, 66, 52))

def lamp_glow(im, x, base, k=1.0):
    ov = Image.new("RGB", (W, H), (0, 0, 0)); od = ImageDraw.Draw(ov)
    od.polygon([(x + 40, base - 140), (x - 120, base + 160), (x + 220, base + 160)], fill=(int(90 * k), int(80 * k), int(50 * k)))
    return Image.fromarray(np.minimum(255, np.asarray(im).astype(int) + np.asarray(ov).astype(int)).astype("uint8"))

def payslip(d, x, y, s=1.0, name="KARIM", amount="", rows=(), col=CAFB):
    x0, y0, x1, y1 = notice(d, x, y, s, "FICHE DE PAIE", name, col)
    for j, (txt, c) in enumerate(rows):
        yy = y0 + (130 + j * 46) * s
        d.rounded_rectangle([x0 + 16 * s, yy - 18 * s, x1 - 16 * s, yy + 18 * s], int(6 * s), fill=(255, 240, 200) if c else WHITE, outline=(200, 200, 210), width=2)
        d.text((x0 + 26 * s, yy), txt, font=font(int(18 * s)), fill=c or INK, anchor="lm")
    if amount: d.text((x, y1 - 40 * s), amount, font=font(int(34 * s)), fill=INK, anchor="mm")
    return x0, y0, x1, y1

def notebook(d, x, y, s=1.0):
    w, h = 380 * s, 460 * s
    d.rounded_rectangle([x - w / 2 + 8, y - h / 2 + 10, x + w / 2 + 8, y + h / 2 + 10], int(14 * s), fill=(0, 0, 0))
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], int(14 * s), fill=PAPER)
    for j in range(8): d.ellipse([x - w / 2 - 10 * s, y - h / 2 + (30 + j * 54) * s, x - w / 2 + 10 * s, y - h / 2 + (50 + j * 54) * s], fill=(120, 120, 130))
    for j in range(9): d.line([(x - w / 2 + 30 * s, y - h / 2 + (60 + j * 46) * s), (x + w / 2 - 20 * s, y - h / 2 + (60 + j * 46) * s)], fill=(200, 210, 226), width=2)
    return (x - w / 2, y - h / 2, x + w / 2, y + h / 2)

def scene_raw(V, name, im, lt, dur, tt, s0):
    s, T = V.sfx, V.T
    d = ImageDraw.Draw(im)
    # ---------- clip 0 ----------
    if name == "hook":   # « Ton collègue part à 17 heures. Toi, tu restes jusqu'à 19 heures. »
        a = tt - T(0, "Toi"); b = tt - T(0, "19")
        d = openspace(im, tt, min(1.0, max(0.0, a / 1.2)))
        desk(d, 180, FLOOR, lit=False); desk(d, 540, FLOOR, lit=True)
        if a > 0: im = lamp_glow(im, 540, FLOOR - 20, min(1, a / 0.6)); d = ImageDraw.Draw(im)
        cx = 180 - 260 * ease(max(0, tt - T(0, "part")) / 1.2)   # le collègue s'en va avec sa veste
        colleague(d, cx, FLOOR + 140, 380, "happy", "smile", -0.6)
        karim(d, 540, FLOOR + 140, 380, "line" if b > 0 else "dot", "flat", 0)
        hours = 17 + (2 * ease(b / 0.8) if b > 0 else 0)
        P.clock(d, 360, 270, 90, hours, WHITE)
        tag(im, "17 H", 180, 470, tt - T(0, "17"), WHITE, INK, 40, -3); s("ding", T(0, "17"))
        tag(im, "19 H", 540, 470, b, CORAL, WHITE, 40, 3); s("tictac", T(0, "Toi"))
        im = pulse(im, 0.35 * abs(math.sin(lt * 7)))
        V.hook_sounds(); s("heartbeat", 0.25)
    elif name == "payslips":   # « Et à la fin du mois, même salaire. » : deux fiches de paie identiques, signe =
        d = night(im, tt, 4, 0.2)
        k = back(lt / 0.3)
        a = tt - T(0, "salaire")
        payslip(d, 190, 560, 0.85 * min(1.05, k), "LUI", "2 100 €" if a > 0 else "", (("35 H", None),))
        payslip(d, 530, 560, 0.85 * min(1.05, k), "TOI", "2 100 €" if a > 0 else "", (("35 H + 10 H", RECRED),))
        s("whoosh", s0); s("pop", s0 + 0.2)
        if a > 0:
            kk = back(a / 0.3)
            for dy in (-22, 22): d.rounded_rectangle([360 - 40 * kk, 560 + dy - 10, 360 + 40 * kk, 560 + dy + 10], 5, fill=GOLD)
            s("stamp", T(0, "salaire"))
        tag(im, "À LA FIN DU MOIS", 360, 190, lt - 0.05, WHITE, INK, 40, -3)
        E.slam_text(im, "MÊME SALAIRE", 360, 870, a, 56, CORAL, -3)
    elif name == "law":   # « Sauf que ces heures en plus, la loi dit qu'elles se paient. »
        d = night(im, tt, 4, 0.15)
        P.clock(d, 230, 520, 110, 19, WHITE)
        a = tt - T(0, "loi"); b = tt - T(0, "paient")
        if a > 0:
            k = back(a / 0.3)
            if k > 0.1: R9.book(d, 520, 520, 0.9 * min(1.05, k), "CODE DU TRAVAIL"); s("hit", T(0, "loi"))
        if b > 0:
            for j in range(4):
                c = b - j * 0.12
                if c > 0: P.banknote(d, 230 + 70 * math.sin(j * 1.7), 520 - 260 * ease(min(1, c / 0.5)) + j * 30, 0.6, "€", (150, 190, 150)); s("cash", T(0, "paient") + j * 0.12, key=("lw", j))
        tag(im, "TES HEURES EN PLUS", 360, 200, lt - 0.05, WHITE, INK, 40, -3)
        E.slam_text(im, "ÇA SE PAIE", 360, 830, b, 66, GOLD, -3)
    # ---------- clip 1 ----------
    elif name == "karim":   # « Voici Karim. Chaque soir, son chef passe : tu peux rester un peu ? »
        d = openspace(im, tt, 0.8)
        desk(d, 470, FLOOR, lit=True); im = lamp_glow(im, 470, FLOOR - 20); d = ImageDraw.Draw(im)
        karim(d, 470, FLOOR + 140, 400, "dot", "smile", -0.3)
        tag(im, "KARIM", 470, 200, lt - 0.1, GOLD, INK, 46, -3); s("pop", s0 + 0.1)
        a = tt - T(1, "chef")
        if a > 0:
            bx = -100 + 260 * ease(a / 0.6)
            boss(d, bx, FLOOR + 40, 440, "dot", "smile", 0.6); s("step", T(1, "chef"))
            bubble(im, "tu peux rester un peu ?", 260, 320, tt - T(1, "rester"), 32, "left"); s("plop", T(1, "rester"))
    elif name == "yes":   # « Et Karim dit oui. Toujours. » : oui, oui, oui… les soirs s'empilent
        d = openspace(im, tt, 0.85)
        desk(d, 470, FLOOR, lit=True); im = lamp_glow(im, 470, FLOOR - 20); d = ImageDraw.Draw(im)
        karim(d, 470, FLOOR + 140, 400, "happy", "smile", -0.3)
        bubble(im, "OUI", 560, 330, lt - 0.05, 46, "right"); s("pop", s0 + 0.05)
        a = tt - T(1, "Toujours")
        if a > 0:
            for j in range(5):
                c = a - j * 0.14
                if c > 0: P.calendar(d, 90 + j * 130, 820, 0.5, ("LUN", "MAR", "MER", "JEU", "VEN")[j], "19 H"); s("ui_tick", T(1, "Toujours") + j * 0.14, key=("yy", j))
            tag(im, "TOUJOURS", 360, 200, a, CORAL, WHITE, 48, -3)
    # ---------- clip 2 ----------
    elif name == "study":   # « Le pire ? Une étude de 2023 a montré que les managers demandent plus de travail gratuit aux employés les plus loyaux. »
        d = night(im, tt, 5, 0.2)
        tag(im, "LE PIRE ?", 360, 180, lt - 0.05, CORAL, WHITE, 46, -3); s("sting", s0)
        a = tt - T(2, "2023"); b = tt - T(2, "managers"); c = tt - T(2, "loyaux")
        if a > 0:
            x0, y0, x1, y1 = notice(d, 360, 420, 0.8 * min(1.05, back(a / 0.3)), "ÉTUDE 2023", "1 400 MANAGERS", (90, 96, 130)); s("pop", T(2, "2023"))
        if b > 0:
            for j in range(4):
                x = 140 + j * 150; loyal = j == 2
                person(d, x, FLOOR + 160, 280, "karim" if loyal else "colleague", "dot", "smile", 0, "short", (40, 30, 26))
                if loyal and c > 0:
                    for q in range(3):
                        e = c - q * 0.15
                        if e > 0: d.rounded_rectangle([x - 50, FLOOR - 230 - q * 34 - 30 * (1 - ease(min(1, e / 0.3))), x + 50, FLOOR - 200 - q * 34 - 30 * (1 - ease(min(1, e / 0.3)))], 4, fill=PAPER, outline=(160, 160, 170), width=2)
                        s("plop", T(2, "loyaux") + q * 0.15, key=("ld", q))
            if c < 0: tag(im, "TRAVAIL GRATUIT", 360, 870, tt - T(2, "gratuit"), WHITE, INK, 34, 2)
        if c > 0: tag(im, "AUX PLUS LOYAUX", 360, 870, c, GOLD, INK, 38, -2)
    elif name == "spiral":   # « Et ceux qui acceptent passent pour encore plus loyaux. Le piège se referme. »
        d = night(im, tt, 5, 0.25)
        hx, hy, r = karim(d, 360, FLOOR + 40, 420, "dot", "smile", 0)
        a = tt - T(2, "piège")
        rot = lt * 2.2
        for j in range(3):   # cercle « OUI → LOYAL → PLUS DE TRAVAIL »
            ang = rot + j * 2 * math.pi / 3
            px, py = 360 + 170 * math.cos(ang), 420 + 130 * math.sin(ang)
            tag(im, ("OUI", "« LOYAL »", "+ DE TRAVAIL")[j], px, py, lt - 0.1 - j * 0.1, (GOLD, WHITE, CORAL)[j], INK if j < 2 else WHITE, 30, 0)
        s("whoosh", s0 + 0.1)
        if a > 0:   # le piège se referme : deux mâchoires de barreaux
            k = ease(a / 0.5)
            for side in (-1, 1):
                xe = 360 + side * (360 - 200 * k)
                for q in range(5): d.rectangle([xe - 8 + side * q * 40, 300, xe + 8 + side * q * 40, 1000], fill=(90, 92, 104))
            s("slam", T(2, "piège") + 0.3)
            E.slam_text(im, "LE PIÈGE SE REFERME", 360, 200, a, 44, CORAL, -3)
    # ---------- clip 3 ----------
    elif name == "h35":   # « Sauf que Karim est payé pour 35 heures par semaine. Chaque heure au-delà, c'est une heure supplémentaire. »
        d = night(im, tt, 6, 0.15)
        a = tt - T(3, "35"); b = tt - T(3, "au-delà")
        x0, y1 = 120, 760
        f = min(1.0, ease(a / 0.8)) if a > 0 else 0
        d.rounded_rectangle([x0, 640, x0 + 420 * f, y1], 14, fill=MINT)
        if a > 0: d.text((x0 + 210, 700), "35 H", font=font(56), fill=INK, anchor="mm"); s("slide_up", T(3, "35"))
        if b > 0:
            for j in range(3):
                c = b - j * 0.2
                if c > 0:
                    k = back(c / 0.25); xx = x0 + 440 + j * 54
                    d.rounded_rectangle([xx, 700 - 60 * k, xx + 44, 700 + 60 * k], 8, fill=GOLD); s("pop", T(3, "au-delà") + j * 0.2, key=("hs", j))
            tag(im, "HEURES SUP", 560, 560, tt - T(3, "supplémentaire"), GOLD, INK, 36, 3); s("ding", T(3, "supplémentaire"))
        tag(im, "PAYÉ POUR 35 H", 360, 190, lt - 0.05, WHITE, INK, 42, -3)
    # ---------- clip 4 ----------
    elif name == "rate":   # « Et elle se paie plus cher. Sans accord dans ton entreprise, c'est 25 % de plus pour les huit premières, 50 % au-delà. »
        d = night(im, tt, 6, 0.15)
        tag(im, "ELLE SE PAIE PLUS CHER", 360, 180, lt - 0.05, GOLD, INK, 38, -3); s("cash", s0 + 0.1)
        tag(im, "SANS ACCORD D'ENTREPRISE", 360, 260, tt - T(4, "accord"), WHITE, INK, 28, 2)
        a = tt - T(4, "25"); b = tt - T(4, "50")
        for j, (val, hmax, col, lab, e) in enumerate(((100, 260, (150, 150, 170), "HEURE NORMALE", 0), (125, 325, GOLD, "8 PREMIÈRES", a), (150, 390, CORAL, "AU-DELÀ", b))):
            if j and e < 0: continue
            x = 160 + j * 200; h = hmax * (ease(e / 0.5) if j else 1)
            d.rounded_rectangle([x - 70, 880 - h, x + 70, 880], 14, fill=col)
            d.text((x, 880 - h - 36), ("100 %", "+ 25 %", "+ 50 %")[j], font=font(36), fill=WHITE, anchor="mm")
            d.text((x, 915), lab, font=font(20), fill=WHITE, anchor="mm")
            if j: s("slide_up", T(4, ("25", "50")[j - 1]), key=("rt", j))
    elif name == "rest":   # « Ou alors en repos : une heure sup, une heure quinze de récup. »
        d = night(im, tt, 7, 0.1)
        tag(im, "OU EN REPOS", 360, 190, lt - 0.05, ICE, INK, 44, -3); s("pop", s0 + 0.05)
        a = tt - T(4, "sup"); b = tt - T(4, "quinze")
        if a > 0: P.clock(d, 200, 560, 100, 1.0, WHITE); tag(im, "1 H SUP", 200, 720, a, GOLD, INK, 34, -2); s("ding", T(4, "sup"))
        if b > 0:
            d.polygon([(330, 545), (370, 545), (370, 525), (400, 560), (370, 595), (370, 575), (330, 575)], fill=WHITE)
            P.clock(d, 530, 560, 100, 1.25, WHITE)
            d.pieslice([430, 460, 630, 660], -90, 0, fill=(104, 170, 152))
            tag(im, "1 H 15 DE RÉCUP", 530, 720, b, MINT, WHITE, 34, 2); s("shimmer", T(4, "quinze"))
    # ---------- clip 5 ----------
    elif name == "nosign":   # « Ton chef ne t'a jamais rien signé ? »
        d = openspace(im, tt, 0.8)
        x0, y0, x1, y1 = notice(d, 360, 560, 1.3, "AUTORISATION", "HEURES SUP", (120, 120, 140))
        d.line([(x0 + 40, y1 - 60), (x1 - 40, y1 - 60)], fill=INK, width=3)
        d.text((x0 + 40, y1 - 84), "Signature :", font=font(22), fill=INK, anchor="lm")
        d.text((x1 - 70, y1 - 90), "?", font=font(54), fill=RECRED, anchor="mm")
        tag(im, "JAMAIS RIEN SIGNÉ ?", 360, 190, lt - 0.05, WHITE, INK, 40, -3); s("plop", s0 + 0.1)
    elif name == "court":   # « Pour la Cour de cassation, elles sont dues si l'employeur les a acceptées, même sans le dire, ou si ton travail les rendait nécessaires. »
        a = tt - T(5, "acceptées"); b = tt - T(5, "travail")
        if b < 0:
            d = night(im, tt, 6, 0.15)
            court_building(d, 360, 520, 0.7)
            d.text((360, 240), "COUR DE CASSATION", font=font(32), fill=WHITE, anchor="mm")
            if a > 0:   # le chef voit Karim rester et ne dit rien : il hoche la tête
                boss(d, 160, FLOOR + 140, 360, "dot", "smile", 0.6, bob=0.04 * math.sin(lt * 9))
                karim(d, 560, FLOOR + 140, 360, "dot", "smile", -0.5)
                tag(im, "ACCEPTÉES, MÊME SANS LE DIRE", 360, 620, a, GOLD, INK, 30, -2); s("stamp", T(5, "acceptées"))
            swing = -0.6 + 0.6 * ease(((tt - T(5, "Cour")) % 1.2) / 0.25)
            gavel(d, 600, 430, 0.6, swing); s("stamp", T(5, "Cour") + 0.25)
            E.slam_text(im, "DUES", 360, 160, tt - T(5, "dues"), 70, MINT, -3); s("slam", T(5, "dues"))
        else:   # ou rendues nécessaires : pile de dossiers impossible à finir avant 17 h
            d = openspace(im, tt, 0.8)
            desk(d, 400, FLOOR, lit=True, screen=False); im = lamp_glow(im, 400, FLOOR - 20); d = ImageDraw.Draw(im)
            for q in range(int(min(9, 2 + b * 10))): d.rounded_rectangle([300, FLOOR - 50 - q * 36, 480, FLOOR - 20 - q * 36], 4, fill=PAPER, outline=(160, 160, 170), width=2)
            karim(d, 600, FLOOR + 140, 380, "wide", "o", -0.5, sweat=True)
            P.clock(d, 140, 330, 70, 17, WHITE)
            tag(im, "OU SI TON TRAVAIL L'EXIGE", 360, 190, b, CORAL, WHITE, 34, -3); s("plop", T(5, "travail"))
            E.slam_text(im, "DUES AUSSI", 360, 880, tt - T(5, "nécessaires"), 50, MINT, -3); s("stamp", T(5, "nécessaires"))
    # ---------- clip 6 ----------
    elif name == "note":   # « Alors, trois réflexes. Un : note tes heures. Chaque jour, l'arrivée, le départ, les mails envoyés tard. »
        d = night(im, tt, 8, 0.15)
        a = tt - T(6, "note")
        if a < 0:
            for j in range(3):
                k = back((lt - 0.2 - j * 0.15) / 0.3)
                if k > 0.1:
                    cx = 160 + j * 200; d.ellipse([cx - 70 * k, 520 - 70 * k, cx + 70 * k, 520 + 70 * k], fill=GOLD)
                    d.text((cx, 520), str(j + 1), font=font(int(80 * min(1, k))), fill=INK, anchor="mm")
                s("pop", s0 + 0.2 + j * 0.15, key=("r3", j))
            tag(im, "3 RÉFLEXES", 360, 190, lt - 0.05, WHITE, INK, 52, -3)
        else:
            x0, y0, x1, y1 = notebook(d, 360, 580, 1.2)
            for j, (txt, w) in enumerate((("LUN · 8 H 30 - 19 H 10", "l'arrivée"), ("MAR · 8 H 45 - 19 H 30", "départ"), ("MAIL ENVOYÉ À 21 H 04", "mails"))):
                c = tt - T(6, w)
                if c > 0: d.text((x0 + 44, y0 + 110 + j * 92), txt[:int(len(txt) * min(1, c / 0.5))], font=font(26), fill=INK if j < 2 else RECRED, anchor="lm"); s("type", T(6, w), key=("nt", j))
            tag(im, "1 · NOTE TES HEURES", 360, 190, a, GOLD, INK, 40, -3)
    elif name == "proof":   # « Sans preuve, pas de paiement. »
        d = night(im, tt, 8, 0.2)
        x0, y0, x1, y1 = notebook(d, 360, 580, 1.0)
        tag(im, "SANS PREUVE", 360, 190, lt - 0.05, WHITE, INK, 44, -3)
        E.slam_text(im, "PAS DE PAIEMENT", 360, 870, tt - T(6, "paiement"), 54, CORAL, -3); s("buzzer", T(6, "paiement"))
        d.text((360, 580), "?", font=font(200), fill=(150, 150, 170), anchor="mm")
    # ---------- clip 7 ----------
    elif name == "payslip":   # « Deux : vérifie ta fiche de paie. Tes heures sup doivent y apparaître, avec leur majoration. »
        d = night(im, tt, 9, 0.15)
        a = tt - T(7, "sup"); b = tt - T(7, "majoration")
        rows = [("SALAIRE DE BASE 35 H", None)]
        if a > 0: rows.append(("HEURES SUP", (40, 120, 90)))
        if b > 0: rows.append(("MAJORATION 25 %", (40, 120, 90)))
        payslip(d, 360, 560, 1.45, "KARIM", "", rows)
        if a > 0: s("ding", T(7, "sup"))
        if b > 0: s("ding", T(7, "majoration"), key="mj")
        # loupe
        lx, ly = 520 - 40 * math.sin(lt * 1.5), 520 + 40 * math.cos(lt * 1.5)
        d.ellipse([lx - 70, ly - 70, lx + 70, ly + 70], outline=(200, 200, 210), width=12); d.line([(lx + 50, ly + 50), (lx + 120, ly + 120)], fill=(200, 200, 210), width=18)
        tag(im, "2 · VÉRIFIE TA FICHE DE PAIE", 360, 190, lt - 0.05, GOLD, INK, 34, -3); s("pop", s0 + 0.05)
    # ---------- clip 8 ----------
    elif name == "letter":   # « Trois : si elles n'y sont pas, demande-les par écrit. »
        d = night(im, tt, 10, 0.15)
        a = tt - T(8, "écrit")
        x0, y0, x1, y1 = notice(d, 300, 580, 1.2, "DEMANDE", "HEURES SUP", CAFB)
        for j in range(3):
            c = (tt - T(8, "demande")) - j * 0.2
            if c > 0: d.line([(x0 + 26, y0 + 130 + j * 40), (x0 + 26 + (x1 - x0 - 60) * min(1, c / 0.4), y0 + 130 + j * 40)], fill=INK, width=5)
        pen_hand(d, x0 + 30 + (x1 - x0 - 60) * ((lt * 1.5) % 1), y0 + 130 + 40 * int(lt * 1.5 % 3), 0.0)
        if a > 0: envelope(d, 560, 420, 0.8, "ÉCRIT"); s("swoosh", T(8, "écrit"))
        tag(im, "3 · DEMANDE PAR ÉCRIT", 360, 190, lt - 0.05, GOLD, INK, 38, -3); s("pop", s0 + 0.05)
    elif name == "years":   # « Et tu as trois ans pour réclamer. »
        d = night(im, tt, 10, 0.15)
        for j in range(3):
            k = back((lt - 0.1 - j * 0.15) / 0.3)
            if k > 0.1: P.calendar(d, 160 + j * 200, 540, 0.85 * min(1.05, k), ("2024", "2025", "2026")[j].replace("20", "'"), "AN " + str(j + 1))
            s("pop", s0 + 0.1 + j * 0.15, key=("yr", j))
        E.slam_text(im, "3 ANS POUR RÉCLAMER", 360, 820, tt - T(8, "ans"), 48, GOLD, -3); s("stamp", T(8, "ans"))
    # ---------- clip 9 ----------
    elif name == "count":   # « Karim fait le compte : six heures de plus par semaine. Au SMIC, c'est plus de 90 euros bruts chaque semaine. »
        d = openspace(im, tt, 0.6)
        karim(d, 150, FLOOR + 140, 400, "dot", "smile", 0.5)
        a = tt - T(9, "six"); b = tt - T(9, "SMIC"); c = tt - T(9, "90")
        x0, y0, x1, y1 = P.phone(d, 480, 560, 0.85, (238, 238, 244))
        d.rectangle([x0, y0 + 10, x1, y0 + 66], fill=(90, 96, 130)); d.text(((x0 + x1) / 2, y0 + 38), "CALCUL", font=font(26), fill=WHITE, anchor="mm")
        lines = []
        if a > 0: lines.append(("6 H SUP", INK))
        if b > 0: lines.append(("× 12,31 € × 1,25", INK))
        if c > 0: lines.append(("= 92 € BRUT", (40, 120, 90)))
        for j, (txt, col) in enumerate(lines): d.text(((x0 + x1) / 2, y0 + 130 + j * 70), txt, font=font(30 if j < 2 else 36), fill=col, anchor="mm")
        if a > 0: s("type", T(9, "six"))
        if b > 0: s("type", T(9, "SMIC"), key="sm")
        if c > 0: E.slam_text(im, "+ 90 € / SEMAINE", 360, 200, c, 54, GOLD, -3); s("cash", T(9, "90"))
        else: tag(im, "KARIM FAIT LE COMPTE", 360, 200, lt - 0.05, WHITE, INK, 38, -3)
    # ---------- clip 10 ----------
    elif name == "share":   # « Envoie ça à quelqu'un qui part toujours le dernier du bureau. »
        d = night(im, tt, 12, 0, "bricks")
        x0, y0, x1, y1 = P.phone(d, 200, 600, 0.7, (40, 60, 90))
        d.rounded_rectangle([x0 + 14, y0 + 40, x1 - 14, y0 + 110], 16, fill=GOLD); d.text(((x0 + x1) / 2, y0 + 75), "regarde ça", font=font(26), fill=INK, anchor="mm")
        pressed = lt > 0.35
        d.rounded_rectangle([x0 + 30, y1 - 110, x1 - 30, y1 - 40], 30, fill=(120, 120, 130) if pressed else CAFB)
        d.text(((x0 + x1) / 2, y1 - 75), "ENVOYÉ" if pressed else "ENVOYER", font=font(26), fill=WHITE, anchor="mm")
        if pressed: s("click", s0 + 0.35)
        a = tt - T(10, "quelqu'un")
        if a > 0:
            colleague(d, 560, FLOOR + 40, 400, "line", "flat", -0.5)
            if a < 0.6:
                px = 300 + 200 * ease(a / 0.6); py = 450 - 120 * math.sin(min(1, a / 0.6) * math.pi)
                d.polygon([(px - 30, py + 10), (px + 30, py - 14), (px - 8, py + 24)], fill=WHITE); s("swoosh", T(10, "quelqu'un"))
            else: s("ding", T(10, "quelqu'un") + 0.6)
        E.slam_text(im, "ENVOIE ÇA", 360, 170, lt - 0.02, 72, GOLD, -4); s("slam", s0)
        tag(im, "TOUJOURS LE DERNIER ?", 360, 880, tt - T(10, "dernier"), WHITE, INK, 32, 2)
    elif name == "ask":   # « Et toi, tu fais combien d'heures en trop ? »
        d = openspace(im, tt, 0.8)
        karim(d, 360, FLOOR + 40, 480, "dot", "smile", 0)
        E.slam_text(im, "ET TOI ?", 360, 180, lt - 0.02, 84, GOLD, -3); s("slam", s0)
        tag(im, "COMBIEN D'HEURES EN TROP ?", 360, 290, tt - T(10, "combien"), WHITE, INK, 32, 3); s("pop", T(10, "combien"))
    elif name == "comment":   # « Dis-le en commentaire, et abonne-toi. »
        d = night(im, tt, 12, 0, "bricks")
        karim(d, 160, FLOOR + 40, 380, "happy", "smile", 0.6)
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
    else:   # loop : « Parce que ton temps, ce n'est pas un cadeau. » : retour aux deux bureaux ; Karim éteint sa lampe et part à 17 h
        d = openspace(im, tt, 0.3)
        desk(d, 180, FLOOR, lit=False); desk(d, 540, FLOOR, lit=False)
        P.clock(d, 360, 440, 80, 17, WHITE)
        a = tt - T(10, "cadeau")
        karim(d, 540 + (260 * ease(a / 1.0) if a > 0 else 0), FLOOR + 140, 380, "happy", "smile", 0.6)
        colleague(d, 180 - 200 * ease(lt / 1.5), FLOOR + 140, 380, "happy", "smile", -0.6)
        if a > 0:
            d.rectangle([300, 600, 420, 700], fill=(150, 60, 70)); d.rectangle([352, 600, 368, 700], fill=GOLD); E.cross(d, 360, 650, 180, a / 0.3); s("scratch", T(10, "cadeau"))
        E.slam_text(im, "TON TEMPS", 360, 160, lt - 0.02, 50, WHITE, -3); s("slam", s0); s("riser", s0)
        E.slam_text(im, "N'EST PAS UN CADEAU", 360, 240, a, 44, GOLD, -2); s("cine_hit", T(10, "cadeau"))
    return im

def scene(V, name, im, lt, dur, tt, s0):
    return grade(scene_raw(V, name, im, lt, dur, tt, s0))

import numpy as np
V = RB.Video("audio_X17", PLAN_DEF, KEYW, scene, hold=HOLD, bpm=88)
V.recut = False
if __name__ == "__main__":
    V.render(sys.argv[1])
