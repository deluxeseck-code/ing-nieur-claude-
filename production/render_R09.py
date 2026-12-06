"""EXPLIQUÉ PAR SAMI n° 9 au format REC : « Trop-perçu de la CAF : tes deux recours » (06/12/2026).
Script à haute rétention (D-015). Voix Kev (audio_X13, 11 clips, 1 366 crédits validés). Histoire inventée (Yanis).
Sources : art. L553-2 du Code de la sécurité sociale (dette réduite ou remise en cas de précarité, sauf fraude ou fausses déclarations) ;
pages officielles des CAF (contestation écrite devant la commission de recours amiable sous deux mois). Aucun montant à l'écran.
Aucune mention à l'image : elles vont dans la légende. Tout est dessiné par code (D-001).
Usage : python3 render_R09.py SORTIE.mp4
"""
import math, random, sys
from PIL import Image, ImageDraw
import rec_base as RB
import rec_props as P
E = RB.E
W, H, FLOOR = E.W, E.H, E.FLOOR
font, ease, back, person, tag, neon_card, bubble, bokeh, bg = E.font, E.ease, E.back, E.person, E.tag, E.neon_card, E.bubble, E.bokeh, E.bg
LIME, INK, WHITE, CORAL, MINT, GOLD, VIOLET, AMBER, RECRED = E.LIME, E.INK, E.WHITE, E.CORAL, E.MINT, E.GOLD, E.VIOLET, E.AMBER, E.RECRED
ICE = (170, 220, 255); GREY = (190, 190, 200); PAPER = (245, 243, 236); CAFB = (40, 110, 200)

PLAN_DEF = [(0, None, 1, "hook"), (0, "Avant", 1, "wait"), (0, "deux", 1, "promise"),
            (1, None, 1, "yanis"), (1, "Une", 1, "error"),
            (2, None, 1, "call"),
            (3, None, 1, "secret"), (3, "Et", 1, "written"),
            (4, None, 1, "contest"), (4, "commission", 1, "cra"),
            (5, None, 1, "remise"), (5, "L'article", 1, "law"), (5, "précarité", 1, "erase"),
            (6, None, 1, "except"), (6, "jamais", 1, "auto"),
            (7, None, 1, "letter"), (7, "si", 1, "letter2"),
            (8, None, 1, "proofs"), (8, "l'envoie", 1, "send"),
            (9, None, 1, "result"),
            (10, None, 1, "share"), (10, "toi,", 1, "final"), (10, "Parce", 1, "loop")]
KEYW = {"caf", "trop-perçu", "payer,", "attends", "deux", "recours", "fin", "lettre", "yanis", "courrier", "trop", "erreur", "lui",
        "attente", "rembourser", "personne", "écrit", "contester", "mois", "notification", "commission", "amiable", "remise", "dette",
        "l553-2", "sociale", "précarité", "réduite", "effacée", "fraude", "fausse", "déclaration", "jamais", "automatique", "demander",
        "prouver", "conteste", "moi", "maintenue", "précaire", "justificatifs", "paie", "loyer", "factures", "recommandé", "résultat",
        "petit", "commentaire", "abonne-toi", "dernier", "mot"}
HOLD = {0: 0.2, 1: 0.2, 2: 0.2, 3: 0.2, 4: 0.3, 5: 0.3, 6: 0.3, 7: 0.3, 8: 0.2, 9: 0.3}

def night(im, tt, seed=1, dim=0.0, place="night"):
    im.paste(bg(place))
    if dim: im.paste(Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), dim))
    bokeh(im, tt, [VIOLET, AMBER, ICE], 10, seed, 700)
    return ImageDraw.Draw(im)

def yanis(d, x, feet, h=320, eyes="dot", mouth="smile", look=0.0, **kw):
    return person(d, x, feet, h, "orange", eyes, mouth, look, "short", (30, 22, 20), **kw)

def clerk(d, x, feet, h=300, eyes="dot", mouth="flat", look=0.0, **kw):   # le comptable public
    return person(d, x, feet, h, (110, 120, 140), eyes, mouth, look, "short", (90, 90, 95), glasses=True, **kw)

def rays(im, cx, cy, a, col=(255, 230, 120), n=12, r0=60, r1=170):
    if a < 0: return
    k = ease(a / 0.3)
    def f(q):
        for j in range(n):
            ang = j * 2 * math.pi / n + a * 0.8
            q.line([(100 + math.cos(ang) * r0 * k / 2, 100 + math.sin(ang) * r0 * k / 2),
                    (100 + math.cos(ang) * r1 * k / 2, 100 + math.sin(ang) * r1 * k / 2)], fill=col + (220,), width=6)
    g = E.glow_layer(f, 6, (200, 200)); im.paste(g, (int(cx - 100), int(cy - 100)), g)

_m = Image.new("L", (W, H), 0); _q = ImageDraw.Draw(_m)
for _j in range(30): _q.rectangle([_j * 6, _j * 6, W - _j * 6, H - _j * 6], outline=int(150 * (1 - _j / 30)), width=6)
VIG_MASK = _m
def pulse(im, k, col=RECRED):
    if k <= 0: return im
    return Image.composite(Image.new("RGB", (W, H), col), im, VIG_MASK.point(lambda v: int(v * min(1.0, k))))

def avis(d, x, y, s, amount, maj=False, rot_shake=0.0):
    """Avis de contravention dessiné (aucun vrai document reproduit)."""
    w, h = 230 * s, 300 * s; x += rot_shake
    d.rounded_rectangle([x - w / 2 + 8, y - h / 2 + 10, x + w / 2 + 8, y + h / 2 + 10], int(14 * s), fill=(0, 0, 0))
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], int(14 * s), fill=PAPER)
    d.rectangle([x - w / 2, y - h / 2, x + w / 2, y - h / 2 + 46 * s], fill=RECRED if maj else (60, 90, 170))
    d.text((x, y - h / 2 + 23 * s), "AMENDE MAJORÉE" if maj else "AVIS D'AMENDE", font=font(int(19 * s)), fill=WHITE, anchor="mm")
    for j in range(4): d.line([(x - w / 2 + 20 * s, y - h / 2 + (76 + j * 26) * s), (x + w / 2 - (40 + 25 * (j % 2)) * s, y - h / 2 + (76 + j * 26) * s)], fill=(190, 190, 200), width=max(2, int(5 * s)))
    d.text((x, y + h / 2 - 60 * s), amount, font=font(int(52 * s)), fill=RECRED if maj else INK, anchor="mm")
    for j in range(14): d.rectangle([x - w / 2 + (20 + j * 13) * s, y + h / 2 - 26 * s, x - w / 2 + (26 + j * 13) * s, y + h / 2 - 12 * s], fill=INK)

def envelope(d, x, y, s=1.0, label=None):
    w, h = 240 * s, 150 * s
    d.rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], fill=(240, 228, 200))
    d.polygon([(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x, y + 10 * s)], fill=(222, 206, 172))
    if label:
        d.rounded_rectangle([x - 90 * s, y + 20 * s, x + 90 * s, y + 58 * s], int(8 * s), fill=RECRED)
        d.text((x, y + 39 * s), label, font=font(int(18 * s)), fill=WHITE, anchor="mm")

def mailbox(d, x, base, label, col):
    d.rectangle([x - 10, base - 200, x + 10, base], fill=(80, 80, 90))
    d.rounded_rectangle([x - 110, base - 330, x + 110, base - 190], 30, fill=col)
    d.rectangle([x - 70, base - 290, x + 70, base - 276], fill=(20, 20, 26))
    n = label.count("|") + 1
    d.rounded_rectangle([x - 105, base - 175, x + 105, base - 165 + 22 * n], 8, fill=(20, 20, 28))
    for j, ln in enumerate(label.split("|")): d.text((x, base - 158 + j * 22), ln, font=font(16), fill=WHITE, anchor="mm")

def toggle(im, d, x, y, label, a, col=LIME):
    if a < 0: return
    k = back(a / 0.3)
    tag(im, label, x - 60, y, a, WHITE, INK, 26, 0)
    on = a > 0.35
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([x + 150, y - 24, x + 240, y + 24], 24, fill=col if on else (80, 80, 96))
    cx = x + 174 + (42 * ease((a - 0.35) / 0.15) if on else 0)
    d.ellipse([cx - 18, y - 18, cx + 18, y + 18], fill=WHITE)

def bank_app(d, x, y, s, amount, red=True):
    x0, y0, x1, y1 = P.phone(d, x, y, s, (24, 26, 40))
    d.rounded_rectangle([x0 + 14, y0 + 40 * s, x1 - 14, y0 + 190 * s], int(16 * s), fill=RECRED if red else MINT)
    d.text(((x0 + x1) / 2, y0 + 80 * s), "SOLDE", font=font(int(22 * s)), fill=WHITE, anchor="mm")
    d.text(((x0 + x1) / 2, y0 + 140 * s), amount, font=font(int(64 * s)), fill=WHITE, anchor="mm")
    for j in range(4): d.rounded_rectangle([x0 + 20, y0 + (230 + j * 70) * s, x1 - 20, y0 + (280 + j * 70) * s], int(10 * s), fill=(44, 46, 64))

def courrier(d, x, y, s=1.0, shake=0.0, stamp=0.0):
    """Courrier générique (texte seul, pas de logo) : « TROP-PERÇU — À REMBOURSER »."""
    w, h = 250 * s, 330 * s; x += shake
    d.rounded_rectangle([x - w / 2 + 8, y - h / 2 + 10, x + w / 2 + 8, y + h / 2 + 10], int(12 * s), fill=(0, 0, 0))
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], int(12 * s), fill=PAPER)
    d.rectangle([x - w / 2, y - h / 2, x + w / 2, y - h / 2 + 50 * s], fill=CAFB)
    d.text((x, y - h / 2 + 25 * s), "CAF", font=font(int(26 * s)), fill=WHITE, anchor="mm")
    d.text((x, y - h / 2 + 82 * s), "TROP-PERÇU", font=font(int(26 * s)), fill=INK, anchor="mm")
    for j in range(4): d.line([(x - w / 2 + 22 * s, y - h / 2 + (120 + j * 26) * s), (x + w / 2 - (40 + 25 * (j % 2)) * s, y - h / 2 + (120 + j * 26) * s)], fill=(190, 190, 200), width=max(2, int(5 * s)))
    d.rounded_rectangle([x - w / 2 + 20 * s, y + h / 2 - 80 * s, x + w / 2 - 20 * s, y + h / 2 - 24 * s], int(8 * s), fill=(255, 225, 225))
    d.text((x, y + h / 2 - 52 * s), "À REMBOURSER", font=font(int(22 * s)), fill=RECRED, anchor="mm")

def debt_bar(d, x, y, w, frac, col=RECRED, label="DETTE"):
    d.rounded_rectangle([x, y, x + w, y + 60], 14, fill=(50, 50, 66))
    if frac > 0.01: d.rounded_rectangle([x, y, x + w * frac, y + 60], 14, fill=col)
    d.text((x, y - 24), label, font=font(26), fill=WHITE, anchor="lm")

def scene(V, name, im, lt, dur, tt, s0):
    s, T = V.sfx, V.T
    d = ImageDraw.Draw(im)
    if name == "hook":   # HOOK : le courrier « TROP-PERÇU » s'écrase, Yanis en sueur
        d = night(im, tt, 1, 0.35)
        yanis(d, 190, FLOOR + 30, 330, "wide", "o", 0.6, sweat=True, bob=5 * abs(math.sin(tt * 14)))
        courrier(d, 510, 560, 1.05, 6 * math.sin(tt * 40))
        E.slam_text(im, "LA CAF TE RÉCLAME", 360, 200, lt + 0.09, 58, WHITE, -3)
        E.slam_text(im, "UN TROP-PERÇU ?", 360, 300, lt - 0.3, 60, RECRED, -4)
        im = pulse(im, 0.6 * abs(math.sin(lt * 7)))
        V.hook_sounds(); s("heartbeat", 0.05); s("stamp", 0.32); s("riser", 0.3)
    elif name == "wait":   # « Avant de payer, attends. »
        d = night(im, tt, 2, 0.15)
        yanis(d, 190, FLOOR + 30, 320, "wide", "o", 0.6)
        courrier(d, 510, 600, 0.8)
        a = tt - T(0, "attends")
        if a > 0:   # main « stop »
            k = back(a / 0.3); cx, cy = 510, 600
            d = ImageDraw.Draw(im); d.ellipse([cx - 120 * k, cy - 120 * k, cx + 120 * k, cy + 120 * k], fill=RECRED, outline=WHITE, width=8)
            d.text((cx, cy), "STOP", font=font(int(60 * max(0.2, k))), fill=WHITE, anchor="mm"); s("stamp", T(0, "attends")); s("hit", T(0, "attends"))
        tag(im, "AVANT DE PAYER…", 360, 230, lt - 0.05, WHITE, INK, 36, -3); s("pop", s0 + 0.05)
        tag(im, "ATTENDS", 360, 320, a, AMBER, INK, 40, 3)
    elif name == "promise":   # boucle ouverte : 2 recours + la lettre à la fin
        d = night(im, tt, 3, 0.1)
        yanis(d, 170, FLOOR + 30, 300, "dot", "smile", 0.6)
        for j in range(2):
            a = lt - 0.05 - j * 0.2
            neon_card(im, f"RECOURS {j + 1}", 420 + j * 0, 330 + j * 140, a, None, (LIME, ICE)[j], 330, 110); s("ui_tick", s0 + 0.05 + j * 0.2, key=("rc", j))
        a = tt - T(0, "fin")
        y = 720 - 10 * abs(math.sin(tt * 6))
        rays(im, 470, y, a - 0.1, GOLD, 12, 80, 240); d = ImageDraw.Draw(im)
        if a > 0.05: envelope(d, 470, y, 0.9 * min(1, back(a / 0.3))); s("whoosh", T(0, "fin"))
        tag(im, "LA LETTRE, À LA FIN", 400, 860, tt - T(0, "lettre"), GOLD, INK, 28, 2); s("ding", T(0, "lettre"))
    elif name in ("yanis", "error"):
        d = night(im, tt, 4)
        if name == "yanis":
            mailbox(d, 520, FLOOR + 20, "BOÎTE AUX LETTRES", (60, 90, 140))
            yanis(d, 220, FLOOR + 20, 320, "happy", "smile", 0.6, bob=3 * math.sin(tt * 9))
            tag(im, "YANIS", 220, 330, lt - 0.05, LIME, INK, 38, -3); s("pop", s0 + 0.05)
            a = tt - T(1, "courrier")
            if a > 0:
                y = FLOOR - 260 - 200 * ease(a / 0.5)
                courrier(d, 520, y, 0.6); s("slide_up", T(1, "courrier"))
            tag(im, "VERSÉ EN TROP", 470, 230, tt - T(1, "versé"), CORAL, WHITE, 28, 3); s("hit", T(1, "versé"))
        else:
            yanis(d, 190, FLOOR + 20, 320, "wide", "o", 0.6)
            courrier(d, 500, 560, 1.0)
            a = tt - T(1, "erreur")
            E.slam_text(im, "ERREUR", 470, 240, a, 80, AMBER, -5); s("slam", T(1, "erreur"))
            tag(im, "PAS LA SIENNE", 470, 350, tt - T(1, "lui", 2), WHITE, INK, 30, 3); s("pop", T(1, "lui", 2))
    elif name == "call":
        d = night(im, tt, 5, 0.15)
        yanis(d, 180, FLOOR + 20, 320, "line" if lt < 2 else "wide", "flat" if lt < 2 else "o", 0.6, sweat=lt > 2)
        x0, y0, x1, y1 = P.phone(d, 500, 560, 0.7, (30, 40, 70))
        cx = (x0 + x1) / 2
        d.text((cx, y0 + 60), "EN ATTENTE", font=font(22), fill=WHITE, anchor="mm")
        for j in range(8):   # roue de chargement
            ang = j * math.pi / 4 + tt * 4; c = int(90 + 165 * (j / 7))
            d.ellipse([cx + 50 * math.cos(ang) - 10, y0 + 170 + 50 * math.sin(ang) - 10, cx + 50 * math.cos(ang) + 10, y0 + 170 + 50 * math.sin(ang) + 10], fill=(c, c, c))
        if int(lt * 2) != int((lt - 1 / 30) * 2): s("tictac", tt)
        tag(im, "LONGUE ATTENTE…", 360, 230, tt - T(2, "attente"), WHITE, INK, 32, -3); s("ring", s0)
        a = tt - T(2, "rembourser")
        E.slam_text(im, "IL FAUT REMBOURSER", 360, 330, a, 42, RECRED, -3); s("buzzer", T(2, "rembourser")); s("slam", T(2, "rembourser"))
        if a > 0: im = pulse(im, 0.6 * max(0, 1 - a / 0.6))
    elif name in ("secret", "written"):
        d = night(im, tt, 6, 0, "gallery")
        if name == "secret":
            yanis(d, 200, FLOOR + 30, 320, "dot", "flat", 0.6)
            tag(im, "CE QUE PERSONNE NE DIT", 360, 230, lt - 0.05, WHITE, INK, 30, -3); s("whoosh", s0 + 0.05); s("shimmer", s0 + 0.1)
            a = tt - T(3, "deux")
            for j in range(2):
                neon_card(im, f"RECOURS {j + 1}", 480, 420 + j * 150, a - j * 0.2, None, (LIME, ICE)[j], 300, 110); s("pop", T(3, "deux") + j * 0.2, key=("sc", j))
        else:
            yanis(d, 160, FLOOR + 30, 300, "happy", "smile", 0.6)
            E.slam_text(im, "PAR ÉCRIT", 360, 220, lt - 0.02, 76, LIME, -4); s("slam", s0)
            x0, y0, x1, y1 = P.phone(d, 400, 560, 0.45, (30, 40, 70))
            d = ImageDraw.Draw(im); E.cross(d, 400, 560, 80, (lt - 0.3) / 0.3)
            if lt > 0.3: s("buzzer", s0 + 0.3)
            if lt > 0.6:
                envelope(d, 580, 560, 0.7); P.checkbox(d, 580, 430, 34, (lt - 0.6) / 0.3); s("ding", s0 + 0.6)
    elif name in ("contest", "cra"):
        d = night(im, tt, 7)
        if name == "contest":
            yanis(d, 180, FLOOR + 20, 320, "dot", "smile", 0.6)
            neon_card(im, "RECOURS 1", 470, 280, lt - 0.05, "CONTESTER", LIME, 360, 170); s("sting", s0 + 0.05)
            a = tt - T(4, "mois")
            if a > 0:
                k = back(a / 0.3); cx, cy = 480, 560
                d = ImageDraw.Draw(im)
                d.rounded_rectangle([cx - 110 * k, cy - 100 * k, cx + 110 * k, cy + 110 * k], 14, fill=WHITE); d.rectangle([cx - 110 * k, cy - 100 * k, cx + 110 * k, cy - 50 * k], fill=RECRED)
                if k > 0.6: d.text((cx, cy + 30), "2 MOIS", font=font(int(46 * min(1, k))), fill=INK, anchor="mm")
                s("ding", T(4, "mois")); s("tictac", T(4, "mois") + 0.2)
            tag(im, "APRÈS LA NOTIFICATION", 470, 760, tt - T(4, "notification"), WHITE, INK, 24, 2); s("pop", T(4, "notification"))
        else:
            yanis(d, 140, FLOOR + 20, 280, "dot", "smile", 0.6)
            P.building(d, 470, FLOOR + 20, 380, 330, "CAF", True)
            tag(im, "COMMISSION DE", 470, 230, lt - 0.05, ICE, INK, 30, -3); s("pop", s0 + 0.05)
            tag(im, "RECOURS AMIABLE", 470, 310, tt - T(4, "amiable"), ICE, INK, 30, 3); s("pop", T(4, "amiable"))
            a = lt - 0.4
            if a > 0:
                ex = 200 + 230 * ease(a / 0.6); ey = FLOOR - 200 - 80 * math.sin(min(1, a / 0.6) * math.pi)
                if a < 0.6: envelope(d, ex, ey, 0.4); s("whoosh", s0 + 0.4)
    elif name in ("remise", "law", "erase"):
        d = night(im, tt, 8)
        if name == "remise":
            yanis(d, 180, FLOOR + 20, 320, "dot", "smile", 0.6)
            neon_card(im, "RECOURS 2", 470, 280, lt - 0.05, "REMISE DE DETTE", ICE, 380, 170); s("sting", s0 + 0.05)
            debt_bar(d, 300, 560, 360, 1.0)
        elif name == "law":
            neon_card(im, "ARTICLE L553-2", 360, 380, lt - 0.05, "CODE DE LA SÉCURITÉ SOCIALE", ICE, 540, 230); s("sting", s0 + 0.05); s("shimmer", s0 + 0.1)
            yanis(d, 200, FLOOR + 30, 300, "happy", "big", 0.6)
            rays(im, 360, 380, lt - 0.1, ICE, 16, 260, 420)
            tag(im, "C'EST PRÉVU", 470, 620, tt - T(5, "prévoit"), LIME, INK, 30, 3); s("ding", T(5, "prévoit"))
        else:
            yanis(d, 160, FLOOR + 20, 300, "wide", "big", 0.6)
            tag(im, "EN CAS DE PRÉCARITÉ", 400, 230, lt - 0.05, WHITE, INK, 30, -3); s("pop", s0 + 0.05)
            a1 = tt - T(5, "réduite"); a2 = tt - T(5, "effacée")
            f = 1.0
            if a1 > 0: f = 1 - 0.55 * ease(a1 / 0.5)
            if a2 > 0: f = 0.45 * (1 - ease(a2 / 0.6))
            debt_bar(d, 300, 500, 360, f)
            tag(im, "RÉDUITE", 480, 640, a1, AMBER, INK, 32, -3); s("slide_down", T(5, "réduite"))
            if a2 > 0:
                tag(im, "OU EFFACÉE", 480, 740, a2, MINT, WHITE, 34, 3); s("sparkle", T(5, "effacée"))
                d = ImageDraw.Draw(im); ex = 300 + 360 * f
                d.rounded_rectangle([ex - 10, 492, ex + 40, 568], 10, fill=(255, 150, 180))
    elif name in ("except", "auto"):
        d = night(im, tt, 9, 0.15)
        if name == "except":
            yanis(d, 360, FLOOR + 20, 320, "dot", "flat", 0)
            E.slam_text(im, "SAUF", 360, 210, lt - 0.02, 86, AMBER, -4); s("slam", s0)
            for j, (lab, w) in enumerate((("FRAUDE", "fraude"), ("FAUSSE DÉCLARATION", "fausse"))):
                a = tt - T(6, w)
                neon_card(im, lab, 360, 360 + j * 130, a, None, (255, 120, 120), 420, 100); s("buzzer", T(6, w))
        else:
            yanis(d, 170, FLOOR + 20, 320, "dot", "flat", 0.6)
            toggle(im, d, 400, 300, "AUTOMATIQUE", lt - 0.05, (80, 80, 96))
            E.slam_text(im, "JAMAIS", 470, 420, lt - 0.1, 70, RECRED, -4); s("slam", s0 + 0.1)
            tag(im, "À DEMANDER", 470, 560, tt - T(6, "demander"), WHITE, INK, 30, -3); s("pop", T(6, "demander"))
            tag(im, "À PROUVER", 470, 660, tt - T(6, "prouver"), LIME, INK, 30, 3); s("stamp", T(6, "prouver"))
    elif name in ("letter", "letter2"):
        d = night(im, tt, 10, 0.1, "cafe")
        k = max(0.05, back((lt - 0.05) / 0.35)) if name == "letter" else 1
        lx, ly, lw_, lh_ = 400, 510, 270 * k, 300 * k
        d.rounded_rectangle([lx - lw_, ly - lh_, lx + lw_, ly + lh_], 14, fill=PAPER)
        yanis(d, 110, FLOOR + 40, 260, "dot", "smile", 0.8)
        d = ImageDraw.Draw(im)
        if name == "letter":
            E.slam_text(im, "LA LETTRE", 360, 150, lt - 0.02, 66, GOLD, -3); s("slam", s0); s("sparkle", s0 + 0.1)
            lines = [("Je conteste le", "conteste"), ("trop-perçu, car", "trop-perçu"), ("l'erreur ne vient", "l'erreur"), ("pas de moi.", "moi")]
        else:
            lines = [("Si la dette est", "si"), ("maintenue, je", "maintenue"), ("demande une remise,", "remise"), ("car ma situation", "situation"), ("est précaire.", "précaire")]
            for j, ln in enumerate(("Je conteste le", "trop-perçu, car", "l'erreur ne vient", "pas de moi.")):
                d.text((175, 260 + j * 40), ln, font=font(22), fill=(150, 150, 165), anchor="lm")
        k7 = 7
        for j, (ln, w) in enumerate(lines):
            a = tt - T(k7, w)
            if a <= 0 or k < 0.9: continue
            n = int(len(ln) * min(1, a / 0.35)); y = (300 if name == "letter" else 470) + j * 56
            if j == 0 and name == "letter2": d.rectangle([160, 440, 650, 760], fill=(255, 240, 160))
            d.text((175, y), ln[:n], font=font(30), fill=INK, anchor="lm"); s("type", T(k7, w), key=("ty", name, j))
    elif name in ("proofs", "send"):
        d = night(im, tt, 11)
        yanis(d, 170, FLOOR + 20, 300, "happy", "smile", 0.6)
        if name == "proofs":
            tag(im, "SES JUSTIFICATIFS", 400, 220, lt - 0.05, WHITE, INK, 32, -2); s("pop", s0 + 0.05)
            for j, (lab, w, col) in enumerate((("FICHES DE PAIE", "fiches", MINT), ("LOYER", "loyer", GOLD), ("FACTURES", "factures", CORAL))):
                a = tt - T(8, w)
                if a < 0: continue
                y = 760 - j * 120 - 30 * (1 - back(a / 0.3))
                d.rounded_rectangle([300 + j * 14, y - 50, 570 + j * 14, y + 50], 10, fill=PAPER, outline=col, width=6)
                d.text((435 + j * 14, y), lab, font=font(28), fill=INK, anchor="mm"); s("plop", T(8, w))
        else:
            a = lt
            x = 480 + 400 * ease((a - 0.8) / 0.5) if a > 0.8 else 480
            envelope(d, x, 560, 1.2, "RECOMMANDÉ" if a > 0.25 else None)
            if a > 0.25: s("stamp", s0 + 0.25)
            if a > 0.8: s("whoosh", s0 + 0.8)
            tag(im, "EN RECOMMANDÉ", 400, 260, lt - 0.05, LIME, INK, 34, -3)
    elif name == "result":
        d = night(im, tt, 12)
        yanis(d, 170, FLOOR + 20, 320, "happy", "big", 0.6, bob=4 * abs(math.sin(tt * 8)))
        E.slam_text(im, "RÉSULTAT", 360, 200, lt - 0.02, 76, LIME, -4); s("slam", s0)
        a = tt - T(9, "réduite")
        f = 1 - 0.6 * ease(a / 0.5) if a > 0 else 1
        debt_bar(d, 300, 380, 360, f)
        tag(im, "DETTE RÉDUITE", 480, 500, a, MINT, WHITE, 30, -3); s("ding", T(9, "réduite")); s("slide_down", T(9, "réduite"))
        b = tt - T(9, "petit")
        if b > 0:
            for j in range(5):   # petites échéances
                if b > j * 0.15:
                    d = ImageDraw.Draw(im); E.coin(d, 360 + j * 60, 640 - 10 * back((b - j * 0.15) / 0.3), 20); s("coin", T(9, "petit") + j * 0.15, key=("cn", j))
            tag(im, "PETIT À PETIT", 480, 740, b, GOLD, INK, 30, 3)
    elif name in ("share", "final", "loop"):
        d = night(im, tt, 14, 0, "bricks")
        if name == "share":
            yanis(d, 190, FLOOR + 20, 320, "happy", "smile", 0.6, bob=3 * abs(math.sin(tt * 6)))
            sx, sy = 510, 600; k = back((lt - 0.05) / 0.35)
            if k > 0.15:
                x0, y0, x1, y1 = P.phone(d, sx, sy, 0.6 * k, (40, 60, 90)); s("whoosh", s0 + 0.05)
                if k > 0.8:
                    d.rounded_rectangle([x0 + 14, y0 + 40, x1 - 14, y0 + 100], 14, fill=LIME)
                    d.text(((x0 + x1) / 2, y0 + 70), "regarde ça", font=font(18), fill=INK, anchor="mm")
                    d.ellipse([(x0 + x1) / 2 - 30, y1 - 80, (x0 + x1) / 2 + 30, y1 - 20], fill=MINT)
                    d.polygon([((x0 + x1) / 2 - 12, y1 - 64), ((x0 + x1) / 2 + 16, y1 - 50), ((x0 + x1) / 2 - 12, y1 - 36)], fill=WHITE)
            E.slam_text(im, "ENVOIE ÇA", 360, 210, lt - 0.02, 72, LIME, -4); s("slam", s0)
            tag(im, "À CELUI QUI A REÇU UN COURRIER", 380, 320, tt - T(10, "recevoir"), WHITE, INK, 22, 3); s("pop", T(10, "recevoir"))
        elif name == "final":
            t_ab = T(10, "abonne")
            if tt >= t_ab: E.confetti(d, tt - t_ab, 11, 360, 120)
            yanis(d, 190, FLOOR, 330, "happy", "smile", 0.5, bob=3 * abs(math.sin(tt * 6)))
            bubble(im, "tu connaissais ?", 450, 300, lt - 0.05, 34, "left"); s("plop", s0 + 0.05)
            tag(im, "DIS-LE EN COMMENTAIRE", 460, 450, tt - T(10, "commentaire"), GOLD, INK, 26, 2); s("pop", T(10, "commentaire"))
            tag(im, "ABONNE-TOI", 470, 640, tt - t_ab, CORAL, WHITE, 46, -4)
            if tt >= t_ab:
                s("pop", t_ab); s("sparkle", t_ab + 0.05)
                d = ImageDraw.Draw(im); E.hearts(d, 620, 580, tt - t_ab, 4, 2)
        else:   # boucle sur le hook
            d = night(im, tt, 1, 0.35)
            yanis(d, 190, FLOOR + 30, 330, "happy", "smile", 0.6)
            courrier(d, 510, 600, 0.9)
            E.slam_text(im, "UN COURRIER DE LA CAF", 360, 200, lt - 0.02, 42, WHITE, -3); s("slam", s0)
            a = tt - T(10, "dernier")
            E.slam_text(im, "PAS LE DERNIER MOT", 360, 310, a, 46, LIME, -2); s("stamp", T(10, "dernier")); s("cine_hit", T(10, "dernier"))
            s("riser", s0)
    return im

V = RB.Video("audio_X13", PLAN_DEF, KEYW, scene, hold=HOLD, bpm=88)
if __name__ == "__main__":
    V.render(sys.argv[1])
