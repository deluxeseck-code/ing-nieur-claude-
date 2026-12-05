"""EXPLIQUÉ PAR SAMI n° 8 au format REC : « Amende majorée : le recours que tu ne connais pas » (05/12/2026).
Script à haute rétention (D-015). Voix Kev (audio_X12, 10 clips, 1 333 crédits validés). Histoire inventée (Inès).
Source : article 530-4 du Code de procédure pénale (demande motivée au comptable public : délais ou remise gracieuse
partielle ou totale, si l'infraction n'est pas contestée et en cas de difficultés financières). Montants légaux 135 € / 375 €.
Aucune mention à l'image (demande de l'utilisateur) : elles vont dans la légende. Tout est dessiné par code (D-001).
Usage : python3 render_R08.py SORTIE.mp4
"""
import math, random, sys
from PIL import Image, ImageDraw
import rec_base as RB
import rec_props as P
E = RB.E
W, H, FLOOR = E.W, E.H, E.FLOOR
font, ease, back, person, tag, neon_card, bubble, bokeh, bg = E.font, E.ease, E.back, E.person, E.tag, E.neon_card, E.bubble, E.bokeh, E.bg
LIME, INK, WHITE, CORAL, MINT, GOLD, VIOLET, AMBER, RECRED = E.LIME, E.INK, E.WHITE, E.CORAL, E.MINT, E.GOLD, E.VIOLET, E.AMBER, E.RECRED
ICE = (170, 220, 255); GREY = (190, 190, 200); PAPER = (245, 243, 236)

PLAN_DEF = [(0, None, 1, "hook"), (0, "rien", 1, "zero"), (0, "Il", 1, "law"), (0, "fin", 1, "promise"),
            (1, None, 1, "ines"), (1, "amende", 1, "fine"), (1, "mois", 1, "drawer"),
            (2, None, 1, "weeks"), (2, "là,", 1, "panic"),
            (3, None, 1, "why"), (3, "L'article", 1, "article"),
            (4, None, 1, "who"), (4, "écris", 1, "mailbox"),
            (5, None, 1, "options"), (5, "Ou", 1, "options2"),
            (6, None, 1, "letter"), (6, "Une", 1, "phrase"),
            (7, None, 1, "proofs"), (7, "l'envoies", 1, "send"),
            (8, None, 1, "warn"), (8, "C'est", 1, "decide"), (8, "si", 1, "nocontest"),
            (9, None, 1, "share"), (9, "toi,", 1, "final"), (9, "Parce", 1, "loop")]
KEYW = {"375", "euros", "rien", "compte", "recours", "loi", "fin", "lettre", "inès", "excès", "vitesse", "135", "serré", "tiroir",
        "erreur", "majorée", "panique", "pourquoi", "530-4", "pénale", "contestes", "difficultés", "comptable", "public", "délais",
        "remise", "gracieuse", "partielle", "totale", "numéro", "date", "montant", "conteste", "payer", "justificatifs", "revenus",
        "loyer", "factures", "recommandé", "attention", "astuce", "décide", "contester", "tiroir", "commentaire", "abonne-toi"}
HOLD = {0: 0.2, 1: 0.2, 2: 0.2, 3: 0.2, 4: 0.3, 5: 0.3, 6: 0.3, 7: 0.2, 8: 0.3}
INES = dict(col="violet", hair="long", hair_col=(40, 26, 22))

def night(im, tt, seed=1, dim=0.0, place="night"):
    im.paste(bg(place))
    if dim: im.paste(Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), dim))
    bokeh(im, tt, [VIOLET, AMBER, ICE], 10, seed, 700)
    return ImageDraw.Draw(im)

def ines(d, x, feet, h=320, eyes="dot", mouth="smile", look=0.0, **kw):
    return person(d, x, feet, h, INES["col"], eyes, mouth, look, INES["hair"], INES["hair_col"], **kw)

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

def scene(V, name, im, lt, dur, tt, s0):
    s, T = V.sfx, V.T
    d = ImageDraw.Draw(im)
    if name == "hook":   # HOOK : 375 € qui s'écrase sur un compte à 0 €, sirène rouge
        d = night(im, tt, 1, 0.35)
        hx, hy, r = ines(d, 190, FLOOR + 30, 330, "wide", "o", 0.6, sweat=True, bob=5 * abs(math.sin(tt * 14)))
        bank_app(d, 520, 640, 0.75, "0 €")
        E.slam_text(im, "375 €", 360, 210, lt + 0.09, 120, RECRED, -5)
        E.slam_text(im, "D'AMENDE", 360, 330, lt - 0.25, 56, WHITE, -2)
        im = pulse(im, 0.6 * abs(math.sin(lt * 7)))
        V.hook_sounds(); s("heartbeat", 0.05); s("stamp", 0.32); s("riser", 0.3)
    elif name == "zero":   # « et rien sur ton compte ? »
        d = night(im, tt, 1, 0.4)
        ines(d, 170, FLOOR + 30, 300, "wide", "o", 0.6, sweat=True)
        kz = back((lt - 0.02) / 0.3)
        if kz > 0.15: bank_app(d, 480, 600, 0.95 * kz, "0 €")
        s("whoosh", s0)
        E.slam_text(im, "RIEN SUR TON COMPTE ?", 360, 200, lt - 0.1, 46, WHITE, -2); s("buzzer", s0 + 0.1)
        im = pulse(im, 0.5 * abs(math.sin(lt * 7)))
    elif name == "law":
        d = night(im, tt, 2, 0.15)
        ines(d, 190, FLOOR + 30, 320, "wide", "o", 0.6)
        k = back((lt - 0.05) / 0.35)
        if k > 0:   # balance de la justice
            cx, cy = 500, 560; sw = 10 * math.sin(tt * 3)
            d.rectangle([cx - 8, cy - 160 * k, cx + 8, cy + 120 * k], fill=GOLD); d.rectangle([cx - 70 * k, cy + 110 * k, cx + 70 * k, cy + 130 * k], fill=GOLD)
            d.line([(cx - 140 * k, cy - 140 * k + sw), (cx + 140 * k, cy - 140 * k - sw)], fill=GOLD, width=10)
            for sg in (-1, 1):
                px, py = cx + sg * 140 * k, cy - 140 * k - sg * sw
                d.line([(px, py), (px - 50 * k, py + 90 * k)], fill=GOLD, width=3); d.line([(px, py), (px + 50 * k, py + 90 * k)], fill=GOLD, width=3)
                d.chord([px - 60 * k, py + 60 * k, px + 60 * k, py + 120 * k], 0, 180, fill=GOLD)
            s("sting", s0 + 0.05)
        tag(im, "UN RECOURS", 360, 230, tt - T(0, "recours"), LIME, INK, 40, -3); s("pop", T(0, "recours"))
        tag(im, "PRÉVU PAR LA LOI", 360, 320, tt - T(0, "loi"), WHITE, INK, 30, 2); s("ding", T(0, "loi"))
    elif name == "promise":   # boucle ouverte : la lettre, à la fin
        d = night(im, tt, 3, 0.1)
        ines(d, 190, FLOOR + 30, 320, "dot", "smile", 0.6)
        y = 560 - 10 * abs(math.sin(tt * 6)); k = back((lt - 0.05) / 0.35)
        rays(im, 500, y, lt - 0.2, GOLD, 12, 90, 260); d = ImageDraw.Draw(im)
        if k > 0.1: envelope(d, 500, y, 1.1 * k); s("whoosh", s0 + 0.05)
        if k > 0.7: d.text((500, y - 10), "?", font=font(70), fill=RECRED, anchor="mm")
        tag(im, "À LA FIN", 500, 330, lt - 0.1, LIME, INK, 40, -3); s("hit", s0 + 0.1)
        tag(im, "LA LETTRE", 500, 800, tt - T(0, "lettre"), GOLD, INK, 34, 2); s("ding", T(0, "lettre"))
    elif name in ("ines", "fine", "drawer"):
        d = night(im, tt, 4)
        if name == "ines":
            d.rectangle([0, FLOOR - 10, W, FLOOR + 60], fill=(40, 40, 52))
            for j in range(6): d.rectangle([j * 140 + (tt * 600) % 140 - 140, FLOOR + 20, j * 140 + (tt * 600) % 140 - 80, FLOOR + 30], fill=(230, 230, 230))
            ines(d, 300, FLOOR, 320, "happy", "smile", 0.6, bob=3 * math.sin(tt * 9))
            tag(im, "INÈS", 300, 330, lt - 0.05, LIME, INK, 38, -3); s("pop", s0 + 0.05); s("carpass", s0)
            a = tt - T(1, "vitesse")
            if a > 0:   # flash du radar
                d = ImageDraw.Draw(im); d.rounded_rectangle([560, 360, 650, 520], 12, fill=(60, 60, 70)); d.ellipse([580, 390, 630, 440], fill=(255, 255, 230) if a < 0.3 else (120, 120, 130))
                if a < 0.15: im = Image.blend(im, Image.new("RGB", (W, H), WHITE), 0.55 * (1 - a / 0.15))
                s("click", T(1, "vitesse")); s("ding", T(1, "vitesse") + 0.02)
            tag(im, "EXCÈS DE VITESSE", 360, 220, tt - T(1, "excès"), CORAL, WHITE, 30, 2); s("hit", T(1, "excès"))
        elif name == "fine":
            ines(d, 190, FLOOR + 20, 320, "wide", "o", 0.6)
            ka = back((lt - 0.05) / 0.35)
            if ka > 0.15: avis(d, 500, 520, 1.1 * ka, "135 €")
            s("slide_up", s0 + 0.05)
            tag(im, "135 €", 500, 260, tt - T(1, "135"), GOLD, INK, 40, -3); s("cash", T(1, "135"))
        else:
            ines(d, 190, FLOOR + 20, 320, "line", "flat", 0.6)
            dx = 500; dy = 640
            d.rectangle([dx - 170, dy - 40, dx + 170, dy + 200], fill=(120, 80, 50))
            k = ease((tt - T(1, "range")) / 0.5) if tt > T(1, "range") else 0
            avis(d, dx, dy - 120 + 160 * k, 0.6, "135 €")
            d.rectangle([dx - 150, dy - 20 + 0, dx + 150, dy + 60], fill=(150, 100, 60)); d.rectangle([dx - 30, dy + 14, dx + 30, dy + 26], fill=GOLD)
            if k > 0: s("slide_down", T(1, "range"))
            tag(im, "LE MOIS EST SERRÉ", 360, 230, lt - 0.05, WHITE, INK, 30, -2); s("pop", s0 + 0.05)
            a = tt - T(1, "Erreur")
            E.slam_text(im, "ERREUR", 380, 360, a, 96, RECRED, -6); s("stamp", T(1, "Erreur")); s("buzzer", T(1, "Erreur") + 0.05)
    elif name in ("weeks", "panic"):
        d = night(im, tt, 5, 0.15)
        if name == "weeks":
            ines(d, 190, FLOOR + 20, 320, "dot", "flat", 0.6)
            for j in range(4):   # pages de calendrier qui s'envolent
                a = lt - j * 0.25
                if a < 0: continue
                x = 500 + 260 * ease(a / 0.6); y = 420 - 200 * ease(a / 0.6)
                if a < 0.6:
                    d.rounded_rectangle([x - 70, y - 80, x + 70, y + 80], 10, fill=WHITE); d.rectangle([x - 70, y - 80, x + 70, y - 50], fill=RECRED)
                    s("swoosh", s0 + j * 0.25, key=("cal", j))
            a = tt - T(2, "majorée")
            if a > 0:
                v = int(135 + (375 - 135) * ease(a / 0.6))
                avis(d, 500, 560, 1.0, f"{v} €", True, 5 * math.sin(tt * 40) if a < 0.6 else 0); s("counter", T(2, "majorée"))
            tag(im, "QUELQUES SEMAINES PLUS TARD", 360, 230, lt - 0.05, WHITE, INK, 26, -2); s("tictac", s0 + 0.05)
        else:
            sh = 5 * math.sin(tt * 40)
            ines(d, 360 + sh, FLOOR + 20, 360, "wide", "o", 0, sweat=True)
            E.slam_text(im, "375 €", 360, 240, lt - 0.02, 110, RECRED, -4); s("slam", s0)
            tag(im, "PANIQUE", 360, 380, tt - T(2, "panique"), AMBER, INK, 36, 4); s("heartbeat", T(2, "panique"))
            im = pulse(im, 0.7 * abs(math.sin(lt * 4)))
    elif name in ("why", "article"):
        d = night(im, tt, 6, 0, "gallery")
        if name == "why":
            ines(d, 360, FLOOR + 30, 330, "wide", "o", 0)
            E.slam_text(im, "POURQUOI ?", 360, 230, lt - 0.02, 86, LIME, -4); s("slam", s0)
            a = tt - T(2 + 1, "sait")
            tag(im, "ELLE NE SAIT PAS", 360, 360, a, WHITE, INK, 30, 3); s("pop", T(3, "sait"))
        else:
            neon_card(im, "ARTICLE 530-4", 360, 380, lt - 0.05, "CODE DE PROCÉDURE PÉNALE", ICE, 520, 230); s("sting", s0 + 0.05); s("shimmer", s0 + 0.1)
            ines(d, 200, FLOOR + 30, 300, "happy", "big", 0.6)
            rays(im, 360, 380, lt - 0.1, ICE, 16, 260, 420)
    elif name in ("who", "mailbox"):
        d = night(im, tt, 7)
        if name == "who":
            ines(d, 190, FLOOR + 20, 320, "dot", "flat", 0.6)
            tag(im, "TU NE CONTESTES PAS", 470, 300, tt - T(4, "contestes"), WHITE, INK, 26, -3); s("pop", T(4, "contestes"))
            a = tt - T(4, "difficultés")
            tag(im, "VRAIES DIFFICULTÉS", 470, 400, a, CORAL, WHITE, 26, 3); s("hit", T(4, "difficultés"))
            if a > 0: bank_app(d, 500, 680, 0.45, "0 €")
        else:
            ines(d, 140, FLOOR + 20, 280, "dot", "smile", 0.6)
            mailbox(d, 330, FLOOR + 20, "OFFICIER DU|MINISTÈRE PUBLIC", (90, 90, 110))
            mailbox(d, 580, FLOOR + 20, "COMPTABLE PUBLIC", (40, 140, 110))
            a = tt - T(4, "l'officier")
            if a > 0: d = ImageDraw.Draw(im); E.cross(d, 330, FLOOR - 245, 70, a / 0.3); s("buzzer", T(4, "l'officier"))
            b = tt - T(4, "comptable", 2)
            if b > 0:
                d = ImageDraw.Draw(im); P.checkbox(d, 580, FLOOR - 400, 40, b / 0.3); s("ding", T(4, "comptable", 2))
                envelope(d, 580 - 200 * (1 - ease(b / 0.5)), FLOOR - 260 - 60 * (1 - ease(b / 0.5)), 0.4); s("whoosh", T(4, "comptable", 2))
            tag(im, "TU ÉCRIS AU…", 360, 230, lt - 0.05, LIME, INK, 34, -3); s("pop", s0 + 0.05)
    elif name in ("options", "options2"):
        d = night(im, tt, 8)
        clerk(d, 130, FLOOR + 20, 300, "dot", "flat", 0.6)
        tag(im, "COMPTABLE PUBLIC", 200, 380, lt - 0.05 if name == "options" else 1, (110, 120, 140), WHITE, 22, -3)
        if name == "options":
            tag(im, "DEMANDE JUSTIFIÉE ?", 400, 230, tt - T(5, "justifiée"), WHITE, INK, 30, -2); s("pop", T(5, "justifiée"))
            toggle(im, d, 420, 460, "DÉLAIS", tt - T(5, "délais")); s("ui_tick", T(5, "délais")); s("click", T(5, "délais") + 0.35)
        else:
            toggle(im, d, 420, 460, "DÉLAIS", 1)
            toggle(im, d, 420, 560, "REMISE PARTIELLE", tt - T(5, "partielle")); s("ui_tick", T(5, "partielle")); s("click", T(5, "partielle") + 0.35)
            toggle(im, d, 420, 660, "REMISE TOTALE", tt - T(5, "totale")); s("ui_tick", T(5, "totale")); s("click", T(5, "totale") + 0.35, key="t3")
            tag(im, "REMISE GRACIEUSE", 400, 230, tt - T(5, "remise"), LIME, INK, 32, -2); s("sparkle", T(5, "remise"))
    elif name in ("letter", "phrase"):
        d = night(im, tt, 9, 0.1, "cafe")
        k = max(0.05, back((lt - 0.05) / 0.35)) if name == "letter" else 1
        lx, ly, lw_, lh_ = 400, 510, 270 * k, 300 * k
        d.rounded_rectangle([lx - lw_, ly - lh_, lx + lw_, ly + lh_], 14, fill=PAPER)
        ines(d, 110, FLOOR + 40, 260, "dot", "smile", 0.8)
        if name == "letter":
            E.slam_text(im, "LA LETTRE", 360, 150, lt - 0.02, 66, GOLD, -3); s("slam", s0); s("sparkle", s0 + 0.1)
            for j, (lab, w) in enumerate((("N° DE L'AVIS", "numéro"), ("DATE", "date"), ("MONTANT", "montant"))):
                a = tt - T(6, w)
                if a > 0 and k > 0.9:
                    d = ImageDraw.Draw(im); y = 260 + j * 70
                    d.text((170, y), lab, font=font(24), fill=INK, anchor="lm")
                    d.line([(370, y + 10), (370 + 250 * ease(a / 0.4), y + 10)], fill=(150, 150, 170), width=4)
                    P.checkbox(d, 650, y, 22, a / 0.3); s("type", T(6, w)); s("ding", T(6, w) + 0.2, key=("lt", j))
        else:
            d = ImageDraw.Draw(im)
            for j, lab in enumerate(("N° DE L'AVIS", "DATE", "MONTANT")):
                d.text((170, 260 + j * 70), lab, font=font(24), fill=(150, 150, 165), anchor="lm")
            lines = ["Je ne conteste pas", "l'infraction, mais ma", "situation financière", "ne me permet pas", "de payer."]
            ws = ["conteste", "l'infraction", "situation", "permet", "payer"]
            for j, (ln, w) in enumerate(zip(lines, ws)):
                a = tt - T(6, w)
                if a <= 0: continue
                n = int(len(ln) * min(1, a / 0.35)); y = 500 + j * 60
                if j == 0: d.rectangle([160, 470, 650, 790], fill=(255, 240, 160))
                d.text((175, y), ln[:n], font=font(30), fill=INK, anchor="lm"); s("type", T(6, w), key=("ty", j))
    elif name in ("proofs", "send"):
        d = night(im, tt, 10)
        if name == "proofs":
            ines(d, 170, FLOOR + 20, 300, "happy", "smile", 0.6)
            tag(im, "TES JUSTIFICATIFS", 400, 220, lt - 0.05, WHITE, INK, 32, -2); s("pop", s0 + 0.05)
            for j, (lab, w, col) in enumerate((("REVENUS", "revenus", MINT), ("LOYER", "loyer", GOLD), ("FACTURES", "factures", CORAL))):
                a = tt - T(7, w)
                if a < 0: continue
                y = 760 - j * 120 - 30 * (1 - back(a / 0.3))
                d.rounded_rectangle([340 + j * 14, y - 50, 600 + j * 14, y + 50], 10, fill=PAPER, outline=col, width=6)
                d.text((470 + j * 14, y), lab, font=font(30), fill=INK, anchor="mm"); s("plop", T(7, w))
        else:
            ines(d, 170, FLOOR + 20, 300, "happy", "smile", 0.6)
            a = lt
            x = 480 + 400 * ease((a - 0.8) / 0.5) if a > 0.8 else 480
            envelope(d, x, 560, 1.2, "RECOMMANDÉ" if a > 0.25 else None)
            if a > 0.25: s("stamp", s0 + 0.25)
            if a > 0.8: s("whoosh", s0 + 0.8)
            tag(im, "EN RECOMMANDÉ", 400, 260, lt - 0.05, LIME, INK, 34, -3)
    elif name in ("warn", "decide", "nocontest"):
        d = night(im, tt, 11, 0.15)
        if name == "warn":
            ines(d, 360, FLOOR + 20, 330, "wide", "o", 0)
            E.slam_text(im, "ATTENTION", 360, 220, lt - 0.02, 82, AMBER, -4); s("slam", s0); s("buzzer", s0 + 0.05)
            a = tt - T(8, "astuce")
            tag(im, "PAS UNE ASTUCE", 360, 350, a, CORAL, WHITE, 32, 3); s("hit", T(8, "astuce"))
            if a > 0: d = ImageDraw.Draw(im); E.cross(d, 560, 470, 50, (a - 0.2) / 0.3)
        elif name == "decide":
            clerk(d, 230, FLOOR + 20, 330, "dot", "flat", 0.6)
            d.rectangle([380, FLOOR - 140, 680, FLOOR - 120], fill=(120, 80, 50))
            a = lt - 0.3; ty = FLOOR - 260 + (80 * ease(a / 0.2) if a > 0 else 0)
            d.rectangle([520, ty - 70, 540, ty], fill=(90, 60, 40)); d.rounded_rectangle([490, ty, 570, ty + 30], 6, fill=(60, 60, 70))
            if a > 0.2: s("stamp", s0 + 0.5)
            tag(im, "C'EST LUI QUI DÉCIDE", 400, 240, lt - 0.05, WHITE, INK, 30, -3); s("pop", s0 + 0.05)
        else:
            ines(d, 190, FLOOR + 20, 320, "dot", "flat", 0.6)
            tag(im, "REMISE OBTENUE", 470, 280, tt - T(8, "remise"), MINT, WHITE, 28, -3); s("ding", T(8, "remise"))
            a = tt - T(8, "contester")
            neon_card(im, "CONTESTER", 470, 480, a, None, (255, 120, 120), 300, 110); s("ui_tick", T(8, "contester"))
            if a > 0.2: d = ImageDraw.Draw(im); d.line([(330, 480), (330 + 280 * min(1, (a - 0.2) / 0.2), 480)], fill=RECRED, width=12); s("scratch", T(8, "contester") + 0.2)
            tag(im, "PLUS POSSIBLE", 470, 620, a - 0.4, CORAL, WHITE, 30, 3)
    elif name in ("share", "final", "loop"):
        d = night(im, tt, 14, 0, "bricks")
        if name == "share":
            ines(d, 190, FLOOR + 20, 320, "happy", "smile", 0.6, bob=3 * abs(math.sin(tt * 6)))
            sx, sy = 510, 600; k = back((lt - 0.05) / 0.35)
            if k > 0.15:
                x0, y0, x1, y1 = P.phone(d, sx, sy, 0.6 * k, (40, 60, 90)); s("whoosh", s0 + 0.05)
                if k > 0.8:
                    d.rounded_rectangle([x0 + 14, y0 + 40, x1 - 14, y0 + 100], 14, fill=LIME)
                    d.text(((x0 + x1) / 2, y0 + 70), "regarde ça", font=font(18), fill=INK, anchor="mm")
                    d.ellipse([(x0 + x1) / 2 - 30, y1 - 80, (x0 + x1) / 2 + 30, y1 - 20], fill=MINT)
                    d.polygon([((x0 + x1) / 2 - 12, y1 - 64), ((x0 + x1) / 2 + 16, y1 - 50), ((x0 + x1) / 2 - 12, y1 - 36)], fill=WHITE)
            E.slam_text(im, "ENVOIE ÇA", 360, 210, lt - 0.02, 72, LIME, -4); s("slam", s0)
            tag(im, "AMENDE AU FOND D'UN TIROIR ?", 400, 320, tt - T(9, "tiroir"), WHITE, INK, 24, 3); s("pop", T(9, "tiroir"))
        elif name == "final":
            t_ab = T(9, "abonne")
            if tt >= t_ab: E.confetti(d, tt - t_ab, 11, 360, 120)
            ines(d, 190, FLOOR, 330, "happy", "smile", 0.5, bob=3 * abs(math.sin(tt * 6)))
            bubble(im, "tu connaissais ?", 450, 300, lt - 0.05, 34, "left"); s("plop", s0 + 0.05)
            tag(im, "DIS-LE EN COMMENTAIRE", 460, 450, tt - T(9, "commentaire"), GOLD, INK, 26, 2); s("pop", T(9, "commentaire"))
            tag(im, "ABONNE-TOI", 470, 640, tt - t_ab, CORAL, WHITE, 46, -4)
            if tt >= t_ab:
                s("pop", t_ab); s("sparkle", t_ab + 0.05)
                d = ImageDraw.Draw(im); E.hearts(d, 620, 580, tt - t_ab, 4, 2)
        else:   # boucle sur le hook
            d = night(im, tt, 1, 0.35)
            ines(d, 190, FLOOR + 30, 330, "happy", "smile", 0.6)
            bank_app(d, 520, 640, 0.75, "0 €")
            E.slam_text(im, "375 €", 360, 210, lt - 0.02, 120, RECRED, -5); s("slam", s0)
            a = tt - T(9, "toujours")
            E.slam_text(im, "PAS TOUJOURS", 360, 340, a, 60, WHITE, -2); s("stamp", T(9, "toujours")); s("cine_hit", T(9, "toujours"))
            if a > 0: d = ImageDraw.Draw(im); d.line([(220, 230), (500, 190)], fill=LIME, width=12)
            s("riser", s0)
    return im

V = RB.Video("audio_X12", PLAN_DEF, KEYW, scene, hold=HOLD, bpm=88)
if __name__ == "__main__":
    V.render(sys.argv[1])
