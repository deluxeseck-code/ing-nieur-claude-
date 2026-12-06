"""EXPLIQUÉ PAR SAMI n° 9 au format REC : « Trop-perçu de la CAF : tes deux recours » (06/12/2026).
Script à haute rétention (D-015). Voix Kev (audio_X13, 11 clips, 1 366 crédits validés). Histoire inventée (Yanis).
Sources : art. L553-2 du Code de la sécurité sociale (dette réduite ou remise en cas de précarité, sauf fraude ou fausses déclarations) ;
pages officielles des CAF (contestation écrite devant la commission de recours amiable sous deux mois). Aucun montant à l'écran.
Aucune mention à l'image : elles vont dans la légende. Tout est dessiné par code (D-001).
Version 4 (06/12/2026, D-016 corrigée) : chaque idée de la voix off = une action visible, objets en grand, MAIS sans multiplier les coupes :
31 plans (un par phrase) ; les idées s'enchaînent à l'intérieur du plan, dans le même décor, calées sur le mot.
Version 5 (06/12/2026) : allure « mature » : personnages adultes (veste, proportions réelles), palette sobre, sans confettis ni cœurs,
étalonnage cinéma (désaturation, vignettage).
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

PLAN_DEF = [(0, None, 1, "hook"), (0, "trop-perçu", 1, "tp"), (0, "Avant", 1, "stop"), (0, "attends", 1, "wait"), (0, "deux", 1, "two"),
            (0, "fin", 1, "promise"), (0, "lettre", 1, "gift"),
            (1, None, 1, "voici"), (1, "matin", 1, "morning"), (1, "courrier", 1, "mail"), (1, "réclame", 1, "claim"), (1, "l'argent", 1, "money"),
            (1, "Une", 1, "error"), (1, "vient", 1, "notme"),
            (2, None, 1, "call"), (2, "Longue", 1, "hold"), (2, "seule", 1, "answer"), (2, "faut", 1, "pay"),
            (3, None, 1, "secret"), (3, "deux", 1, "two2"), (3, "Et", 1, "write"),
            (4, None, 1, "c1"), (4, "contester", 1, "contest"), (4, "deux", 1, "months"), (4, "après", 1, "notif"), (4, "pour", 1, "cra"),
            (4, "commission", 1, "cra2"),
            (5, None, 1, "c2"), (5, "demander", 1, "remise"), (5, "L'article", 1, "article"), (5, "code", 1, "law"), (5, "précarité", 1, "poor"),
            (5, "réduite", 1, "reduce"), (5, "même", 1, "erase"),
            (6, None, 1, "fraud"), (6, "fausse", 1, "fake"), (6, "Et", 1, "auto"), (6, "demander", 1, "prove"), (6, "prouver", 1, "proof2"),
            (7, None, 1, "letter"), (7, "si", 1, "letter2"),
            (8, None, 1, "proofs"), (8, "fiches", 1, "paie"), (8, "loyer", 1, "loyer"), (8, "factures", 1, "fact"), (8, "Et", 1, "send"),
            (8, "recommandé", 1, "reco"),
            (9, None, 1, "result"), (9, "réduite", 1, "reduced"), (9, "reste", 1, "rest"), (9, "rembourse", 1, "little"),
            (10, None, 1, "share"), (10, "quelqu'un", 1, "friend"), (10, "toi,", 1, "ask"), (10, "connaissais", 1, "know"),
            (10, "Dis-le", 1, "comment"), (10, "abonne", 1, "sub"), (10, "Parce", 1, "loop"), (10, "toujours", 1, "lastword")]

MORNING = None
def morning_bg(im, tt, lt):
    global MORNING
    if MORNING is None: MORNING = E.vgrad([(70, 90, 170), (250, 150, 110), (255, 205, 140)])
    im.paste(MORNING); d = ImageDraw.Draw(im)
    sy = 520 - 140 * ease(lt / 1.5)
    g = E.glow_layer(lambda q: q.ellipse([40, 40, 200, 200], fill=(255, 240, 170, 255)), 24, (240, 240)); im.paste(g, (480 - 120, int(sy - 120)), g)
    d = ImageDraw.Draw(im)
    for j in range(6):   # immeubles en ombre
        x = j * 130 - 20; hh = 260 + (j * 73) % 160
        d.rectangle([x, FLOOR - hh, x + 120, FLOOR + 60], fill=(60, 50, 80))
        for i in range(3):
            for k in range(int(hh / 70)): d.rectangle([x + 16 + i * 34, FLOOR - hh + 20 + k * 70, x + 36 + i * 34, FLOOR - hh + 50 + k * 70], fill=(255, 210, 140) if (i + k + j) % 3 == 0 else (80, 70, 100))
    d.rectangle([0, FLOOR + 30, W, H], fill=(50, 44, 60))
    return d

def wallet(d, x, y, s=1.0, open_=False):
    d.rounded_rectangle([x - 80 * s, y - 50 * s, x + 80 * s, y + 50 * s], int(14 * s), fill=(120, 80, 50))
    if open_:
        d.rounded_rectangle([x - 70 * s, y - 40 * s, x + 70 * s, y + 10 * s], int(10 * s), fill=(60, 40, 30))
    d.rectangle([x + 40 * s, y - 14 * s, x + 80 * s, y + 14 * s], fill=(90, 60, 40)); d.ellipse([x + 52 * s, y - 6 * s, x + 64 * s, y + 6 * s], fill=GOLD)

def book(d, x, y, s, label, page=None, op=1.0):
    w, h = 200 * s, 260 * s
    if page is None or op < 0.5:
        d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], int(12 * s), fill=(40, 70, 140))
        d.rectangle([x - w / 2, y - h / 2, x - w / 2 + 24 * s, y + h / 2], fill=(30, 50, 110))
        for j, ln in enumerate(label.split("|")): d.text((x + 10 * s, y - 30 * s + j * 34 * s), ln, font=font(int(24 * s)), fill=GOLD, anchor="mm")
    else:
        d.rounded_rectangle([x - w, y - h / 2, x + w, y + h / 2], int(12 * s), fill=PAPER)
        d.line([(x, y - h / 2), (x, y + h / 2)], fill=(190, 190, 200), width=4)
        d.text((x + w / 2, y - h / 2 + 40 * s), page, font=font(int(34 * s)), fill=INK, anchor="mm")
        for j in range(5):
            d.line([(x - w + 20 * s, y - h / 2 + (60 + j * 32) * s), (x - 20 * s, y - h / 2 + (60 + j * 32) * s)], fill=(190, 190, 200), width=5)
            d.line([(x + 20 * s, y - h / 2 + (90 + j * 28) * s), (x + w - 20 * s, y - h / 2 + (90 + j * 28) * s)], fill=(255, 220, 120) if j == 1 else (190, 190, 200), width=8 if j == 1 else 5)

def pen_hand(d, x, y, ang=0.0):
    d.polygon([(x, y), (x + 14, y - 10), (x + 120 + 6 * math.sin(ang), y - 130), (x + 106 + 6 * math.sin(ang), y - 140)], fill=(240, 200, 60))
    d.polygon([(x, y), (x + 6, y - 22), (x + 16, y - 10)], fill=INK)
    d.ellipse([x + 86, y - 130, x + 150, y - 70], fill=(245, 205, 170))

def scene_v2(V, name, im, lt, dur, tt, s0):
    s, T = V.sfx, V.T
    d = ImageDraw.Draw(im)
    # ---------- clip 0 : hook + promesse ----------
    if name == "hook":   # « Un courrier de la CAF te réclame un trop-perçu ? »
        d = night(im, tt, 1, 0.35)
        yanis(d, 180, FLOOR + 40, 380, "wide", "o", 0.6, sweat=True, bob=5 * abs(math.sin(tt * 14)))
        courrier(d, 500, 580, 1.25, 6 * math.sin(tt * 40))
        E.slam_text(im, "LA CAF TE RÉCLAME", 360, 190, lt + 0.09, 58, WHITE, -3)
        E.slam_text(im, "UN TROP-PERÇU ?", 360, 290, lt - 0.3, 62, RECRED, -4)
        im = pulse(im, 0.6 * abs(math.sin(lt * 7)))
        V.hook_sounds(); s("heartbeat", 0.05); s("stamp", 0.32); s("riser", 0.3)
    elif name == "stop":   # « Avant de payer, attends. » : il tend l'argent, le STOP l'arrête
        d = night(im, tt, 2, 0.15)
        hx, hy, r = yanis(d, 170, FLOOR + 40, 380, "dot", "flat", 0.6)
        a_stop = tt - T(0, "attends")
        bx = 300 + (160 * ease(lt / 0.6) if a_stop < 0 else 160)
        P.banknote(d, bx, hy + r * 1.8, 0.9, "", (120, 200, 140), -8)
        courrier(d, 560, 560, 0.75)
        tag(im, "AVANT DE PAYER…", 360, 200, lt - 0.05, WHITE, INK, 38, -3); s("pop", s0 + 0.05); s("slide_up", s0 + 0.1)
        if a_stop > 0:
            k = back(a_stop / 0.3); cx, cy = 460, 470
            d = ImageDraw.Draw(im); d.ellipse([cx - 130 * k, cy - 130 * k, cx + 130 * k, cy + 130 * k], fill=RECRED, outline=WHITE, width=10)
            d.text((cx, cy), "STOP", font=font(int(66 * max(0.2, k))), fill=WHITE, anchor="mm"); s("stamp", T(0, "attends")); s("hit", T(0, "attends"))
            tag(im, "ATTENDS", 360, 300, a_stop, AMBER, INK, 44, 3)
    elif name in ("two", "two2"):   # « Tu as deux recours. » / « il a deux recours. »
        d = night(im, tt, 3, 0.1, "gallery")
        for j in range(2):   # deux grandes portes numérotées qui s'ouvrent
            a = lt - 0.05 - j * 0.25; x = 220 + j * 280
            k = back(a / 0.35) if a > 0 else 0
            if k <= 0.05: continue
            d.rounded_rectangle([x - 110 * k, FLOOR - 470 * k, x + 110 * k, FLOOR + 20], 20, fill=(40, 34, 70), outline=(LIME, ICE)[j], width=8)
            d.text((x, FLOOR - 300 * k), str(j + 1), font=font(int(150 * min(1, k))), fill=(LIME, ICE)[j], anchor="mm")
            d.text((x, FLOOR - 120 * k), "RECOURS", font=font(int(30 * min(1, k))), fill=WHITE, anchor="mm")
            s("whoosh", s0 + 0.05 + j * 0.25, key=("door", name, j)); s("ui_tick", s0 + 0.2 + j * 0.25, key=("dt", name, j))
        tag(im, "2 RECOURS", 360, 200, lt - 0.05, LIME, INK, 46, -3)
    elif name == "promise":   # « Et à la fin, je te donne la lettre. »
        d = night(im, tt, 3, 0.1)
        hx, hy, r = yanis(d, 180, FLOOR + 40, 360, "happy", "smile", 0.6)
        y = 560 - 12 * abs(math.sin(tt * 6)); k = back((lt - 0.05) / 0.4)
        rays(im, 480, y, lt - 0.2, GOLD, 14, 100, 300); d = ImageDraw.Draw(im)
        if k > 0.1: envelope(d, 480, y, 1.4 * k); s("whoosh", s0 + 0.05)
        if k > 0.7: d.text((480, y - 14), "?", font=font(80), fill=RECRED, anchor="mm")
        tag(im, "À LA FIN", 480, 300, lt - 0.1, LIME, INK, 44, -3); s("hit", s0 + 0.1)
        tag(im, "LA LETTRE", 480, 790, tt - T(0, "lettre"), GOLD, INK, 40, 2); s("ding", T(0, "lettre"))
    # ---------- clip 1 : l'histoire ----------
    elif name == "voici":   # « Voici Yanis. »
        d = night(im, tt, 4, 0, "bricks")
        g = E.spot_layer(360, 120, 520, 0.5 * ease(lt / 0.3)); im.paste(g, (0, 0), g); d = ImageDraw.Draw(im)
        yanis(d, 360, FLOOR + 40, 440, "happy", "big", 0, bob=4 * abs(math.sin(tt * 6)))
        tag(im, "YANIS", 360, 230, lt - 0.1, LIME, INK, 52, -3); s("pop", s0 + 0.1); s("sparkle", s0 + 0.15)
    elif name == "morning":   # « Un matin, »
        d = morning_bg(im, tt, lt)
        yanis(d, 260, FLOOR + 30, 380, "line" if lt < 0.6 else "dot", "flat", 0.6)
        d.rounded_rectangle([420, FLOOR - 170, 500, FLOOR - 70], 14, fill=WHITE); d.arc([480, FLOOR - 150, 530, FLOOR - 100], -90, 90, fill=WHITE, width=10)
        for j in range(3):   # vapeur du café
            yy = FLOOR - 190 - ((lt * 60 + j * 30) % 90)
            d.line([(440 + j * 18, yy), (446 + j * 18, yy - 24)], fill=(255, 255, 255), width=5)
        tag(im, "UN MATIN", 360, 210, lt - 0.05, AMBER, INK, 44, -3); s("chirp", s0); s("pop", s0 + 0.05)
    elif name == "mail":   # « un courrier de la CAF : » : il sort la lettre de la boîte
        d = morning_bg(im, tt, 1.5)
        mailbox(d, 520, FLOOR + 30, "BOÎTE AUX LETTRES", (60, 90, 140))
        hx, hy, r = yanis(d, 220, FLOOR + 30, 380, "dot", "o", 0.6)
        k = ease((lt - 0.1) / 0.6)
        courrier(d, 520 - 240 * k, FLOOR - 260 - 200 * k, 0.55 + 0.35 * k); s("slide_up", s0 + 0.1)
        tag(im, "COURRIER DE LA CAF", 360, 200, lt - 0.05, ICE, INK, 34, -2); s("pop", s0 + 0.05)
    elif name == "claim":   # « on lui réclame de l'argent versé en trop. »
        d = night(im, tt, 5, 0.1)
        yanis(d, 160, FLOOR + 30, 360, "wide", "o", 0.6)
        x0, y0 = 360, FLOOR - 20   # pile de pièces qui dépasse la ligne « TROP »
        n = int(min(12, 1 + (lt / 0.12)))
        for j in range(n):
            P.chip(d, 480, y0 - j * 34, 48, GOLD, "€") if hasattr(P, "chip") else None
            if j < 12: s("coin", s0 + j * 0.12, key=("pile", j))
        d.line([(380, y0 - 8 * 34), (640, y0 - 8 * 34)], fill=RECRED, width=8)
        d.text((640, y0 - 8 * 34 - 24), "LIMITE", font=font(24), fill=RECRED, anchor="rm")
        a = tt - T(1, "trop")
        tag(im, "VERSÉ EN TROP", 480, 220, a, CORAL, WHITE, 40, 3); s("hit", T(1, "trop"))
        if a > 0: d = ImageDraw.Draw(im); d.rounded_rectangle([420, y0 - n * 34 - 20, 540, y0 - 8 * 34 - 12], 16, outline=RECRED, width=6)
        tag(im, "ON LUI RÉCLAME", 480, 320, lt - 0.05, WHITE, INK, 30, -3)
    elif name == "error":   # « Une erreur qui ne vient pas de lui. »
        d = night(im, tt, 6, 0)
        P.building(d, 510, FLOOR + 20, 330, 300, "CAF", True)
        sh = 10 * math.sin(tt * 12)   # il secoue la tête
        hx, hy, r = yanis(d, 170 + sh * 0.3, FLOOR + 30, 360, "dot", "flat", 0.4)
        a = tt - T(1, "erreur")
        if a > 0:
            k = back(a / 0.3)
            d.rounded_rectangle([510 - 120 * k, FLOOR - 470 - 40 * k, 510 + 120 * k, FLOOR - 470 + 40 * k], 12, fill=AMBER)
            if k > 0.6: d.text((510, FLOOR - 470), "ERREUR", font=font(40), fill=INK, anchor="mm")
            s("buzzer", T(1, "erreur"))
        b = tt - T(1, "lui", 2)
        if b > 0:
            d.polygon([(hx - 40, hy - r - 80), (hx + 40, hy - r - 80), (hx, hy - r - 30)], fill=WHITE)
            tag(im, "PAS DE LUI", 200, 300, b, WHITE, INK, 36, -3); s("pop", T(1, "lui", 2))
            E.cross(d, hx, hy - r - 130, 34, b / 0.3)
    # ---------- clip 2 : l'appel ----------
    elif name == "call":   # « Il appelle. »
        d = night(im, tt, 7, 0.15)
        hx, hy, r = yanis(d, 300, FLOOR + 40, 420, "dot", "o", 0.6)
        x0, y0, x1, y1 = P.phone(d, hx + r + 30, hy + 10, 0.32, (30, 40, 70))
        for j in range(3):   # ondes de sonnerie
            rr = 30 + ((lt * 120 + j * 40) % 120)
            d.arc([x1 + 10 - rr, y0 + 40 - rr, x1 + 10 + rr, y0 + 40 + rr], -50, 50, fill=WHITE, width=5)
        tag(im, "IL APPELLE", 360, 200, lt - 0.05, WHITE, INK, 44, -3); s("ring", s0 + 0.05)
    elif name == "hold":   # « Longue attente, »
        d = night(im, tt, 7, 0.2)
        hx, hy, r = yanis(d, 200, FLOOR + 40, 380, "line", "flat", 0.6)
        P.phone(d, hx + r + 20, hy + 10, 0.3, (30, 40, 70))
        P.clock(d, 520, 470, 130, 9 + lt * 6)   # aiguilles qui tournent vite
        for j in range(3):
            zx = hx + 60 + j * 34; zy = hy - r - 30 - j * 40 - (lt * 20) % 20
            d.text((zx, zy), "z", font=font(30 + j * 8), fill=ICE, anchor="mm")
        if int(lt * 3) != int((lt - 1 / 30) * 3): s("tictac", tt)
        tag(im, "LONGUE ATTENTE…", 360, 200, lt - 0.05, WHITE, INK, 40, -3)
    elif name == "answer":   # « et une seule réponse : il faut rembourser. »
        d = night(im, tt, 7, 0.2)
        hx, hy, r = yanis(d, 170, FLOOR + 40, 380, "wide", "o", 0.6, sweat=True)
        x0, y0, x1, y1 = P.phone(d, 480, 600, 0.6, (30, 40, 70))
        a = tt - T(2, "rembourser")
        d.rounded_rectangle([x0 + 14, y0 + 60, x1 - 14, y0 + 140], 16, fill=(60, 70, 110)); d.text(((x0 + x1) / 2, y0 + 100), "CAF", font=font(30), fill=WHITE, anchor="mm")
        E.slam_text(im, "IL FAUT", 360, 230, a, 70, RECRED, -3)
        E.slam_text(im, "REMBOURSER", 360, 320, a - 0.1, 70, RECRED, -3); s("buzzer", T(2, "rembourser")); s("slam", T(2, "rembourser"))
        tag(im, "UNE SEULE RÉPONSE", 360, 200 if a < 0 else 120, lt - 0.05, WHITE, INK, 30, -2)
        if a > 0: im = pulse(im, 0.6 * max(0, 1 - a / 0.6))
    # ---------- clip 3 ----------
    elif name == "secret":   # « Ce que personne ne lui dit : »
        d = night(im, tt, 8, 0.1, "cafe")
        for j, (col, hair, x) in enumerate((("blue", "bob", 110), ("green", "short", 610))):
            person(d, x, FLOOR + 40, 320, col, "line", "flat", 1 if j == 0 else -1, hair, (50, 34, 30))
            d.text((x + (40 if j == 0 else -40), FLOOR - 330), "chut", font=font(30), fill=ICE, anchor="mm")
        yanis(d, 360, FLOOR + 40, 380, "dot", "o", 0)
        tag(im, "PERSONNE NE LUI DIT", 360, 200, lt - 0.05, WHITE, INK, 36, -3); s("whoosh", s0 + 0.05); s("shimmer", s0 + 0.1)
    elif name == "write":   # « Et il faut les faire par écrit. »
        d = night(im, tt, 9, 0.1, "cafe")
        d.rounded_rectangle([140, 380, 580, 860], 14, fill=PAPER)
        n = int(min(5, lt / 0.25))
        for j in range(n): d.line([(180, 440 + j * 70), (180 + 330 * (1 if j < n - 1 else ((lt / 0.25) % 1)), 440 + j * 70)], fill=(60, 70, 110), width=7)
        px = 180 + 330 * ((lt / 0.25) % 1); py = 440 + max(0, n - 1) * 70
        pen_hand(d, px, py, tt * 20)
        if int(lt * 8) != int((lt - 1 / 30) * 8): s("type", tt)
        E.slam_text(im, "PAR ÉCRIT", 360, 220, lt - 0.02, 84, LIME, -4); s("slam", s0)
    # ---------- clip 4 : recours 1 ----------
    elif name == "c1":   # « Premier recours : contester. »
        d = night(im, tt, 10)
        hx, hy, r = yanis(d, 200, FLOOR + 40, 400, "dot", "big", 0.6)
        d.text((520, 520), "1", font=font(260), fill=LIME, anchor="mm", stroke_width=8, stroke_fill=(10, 8, 16)); s("whoosh", s0)
        a = tt - T(4, "contester")
        bubble(im, "je conteste !", 300, 300, a, 40, "left"); s("plop", T(4, "contester")); s("stamp", T(4, "contester") + 0.1)
        tag(im, "PREMIER RECOURS", 360, 180, lt - 0.05, WHITE, INK, 36, -2)
    elif name == "months":   # « Il a deux mois après la notification »
        d = night(im, tt, 10)
        yanis(d, 150, FLOOR + 40, 340, "dot", "flat", 0.6)
        for j in range(2):   # deux pages de calendrier
            a = lt - 0.1 - j * 0.35
            if a < 0: continue
            k = back(a / 0.3); x = 380 + j * 200
            d.rounded_rectangle([x - 90 * k, 420 - 110 * k, x + 90 * k, 420 + 110 * k], 14, fill=WHITE); d.rectangle([x - 90 * k, 420 - 110 * k, x + 90 * k, 420 - 60 * k], fill=RECRED)
            if k > 0.6: d.text((x, 440), f"MOIS {j + 1}", font=font(34), fill=INK, anchor="mm")
            s("ui_tick", s0 + 0.1 + j * 0.35, key=("m", j))
        tag(im, "2 MOIS", 480, 220, lt - 0.05, AMBER, INK, 50, -3); s("ding", s0 + 0.05)
        a = tt - T(4, "notification")
        if a > 0: courrier(d, 480, 720, 0.45)
        tag(im, "APRÈS LA NOTIFICATION", 470, 860, a, WHITE, INK, 28, 2); s("pop", T(4, "notification"))
    elif name == "cra":   # « pour écrire à la commission de recours amiable de sa CAF. »
        d = night(im, tt, 11)
        P.building(d, 500, FLOOR + 30, 360, 330, "CAF", True)
        hx, hy, r = yanis(d, 150, FLOOR + 40, 340, "happy", "smile", 0.6)
        a = lt - 0.2
        if 0 < a < 0.9:
            ex = 220 + 280 * ease(a / 0.8); ey = FLOOR - 260 - 120 * math.sin(min(1, a / 0.8) * math.pi)
            envelope(d, ex, ey, 0.55); s("whoosh", s0 + 0.2)
        if a > 0.9: s("ding", s0 + 1.1)
        tag(im, "COMMISSION DE RECOURS AMIABLE", 360, 200, tt - T(4, "commission"), ICE, INK, 28, -2); s("pop", T(4, "commission"))
    # ---------- clip 5 : recours 2 ----------
    elif name == "c2":   # « Deuxième recours : demander une remise de dette. »
        d = night(im, tt, 12)
        hx, hy, r = yanis(d, 200, FLOOR + 40, 400, "dot", "smile", 0.6)
        d.text((520, 500), "2", font=font(260), fill=ICE, anchor="mm", stroke_width=8, stroke_fill=(10, 8, 16)); s("whoosh", s0)
        a = tt - T(5, "remise")
        bubble(im, "une remise, svp", 300, 300, a, 36, "left"); s("plop", T(5, "remise"))
        tag(im, "DEUXIÈME RECOURS", 360, 180, lt - 0.05, WHITE, INK, 36, -2)
    elif name == "law":   # « L'article L553-2 du code de la sécurité sociale le prévoit : »
        d = night(im, tt, 12, 0, "gallery")
        op = ease((tt - T(5, "sociale") - 0.2) / 0.4) if tt > T(5, "sociale") + 0.2 else 0
        kb = back((tt - T(5, "code")) / 0.35) if tt > T(5, "code") else 0
        if kb > 0.1: book(d, 400, 520, 1.3 * min(1.1, kb), "CODE DE LA|SÉCURITÉ|SOCIALE", "L553-2", op); s("whoosh", T(5, "code"))
        if op > 0: s("swoosh", T(5, "sociale") + 0.2); s("shimmer", T(5, "sociale") + 0.3)
        tag(im, "C'EST PRÉVU", 400, 820, tt - T(5, "prévoit"), LIME, INK, 38, 3); s("ding", T(5, "prévoit"))
        tag(im, "ARTICLE L553-2", 360, 200, lt - 0.05, ICE, INK, 44, -3); s("sting", s0 + 0.05)
        yanis(d, 120, FLOOR + 50, 280, "happy", "big", 0.8)
    elif name == "poor":   # « en cas de précarité, »
        d = night(im, tt, 13, 0.2)
        hx, hy, r = yanis(d, 220, FLOOR + 40, 380, "line", "flat", 0.6)
        wallet(d, 500, 560, 1.4, True)
        for j in range(3):   # papillon de poussière qui s'échappe du portefeuille vide
            a = (lt * 0.8 + j * 0.3) % 1
            d.ellipse([480 + j * 20 - 6, 500 - a * 180 - 6, 480 + j * 20 + 6, 500 - a * 180 + 6], fill=(150, 150, 160))
        tag(im, "PRÉCARITÉ", 400, 220, lt - 0.05, CORAL, WHITE, 46, -3); s("fly", s0 + 0.05)
    elif name == "reduce":   # « la dette peut être réduite, ou même effacée. »
        d = night(im, tt, 13)
        yanis(d, 150, FLOOR + 40, 340, "wide", "big", 0.6)
        a1 = lt; a2 = tt - T(5, "effacée")
        f = 1 - 0.55 * ease(a1 / 0.5)
        if a2 > 0: f = 0.45 * (1 - ease(a2 / 0.6))
        debt_bar(d, 240, 470, 440, f)
        tag(im, "RÉDUITE", 460, 640, a1 - 0.05, AMBER, INK, 40, -3); s("slide_down", s0)
        if a2 > 0:
            ex = 240 + 440 * f
            d.rounded_rectangle([ex - 10, 462, ex + 50, 538], 10, fill=(255, 150, 180)); s("scratch", T(5, "effacée"))
            tag(im, "OU EFFACÉE", 460, 760, a2, MINT, WHITE, 44, 3); s("sparkle", T(5, "effacée"))
    # ---------- clip 6 : limites ----------
    elif name == "fraud":   # « Sauf en cas de fraude ou de fausse déclaration. »
        d = night(im, tt, 14, 0.2)
        a1 = tt - T(6, "fraude"); a2 = tt - T(6, "fausse")
        if a1 > 0:   # fraudeur masqué
            hx, hy, r = person(d, 210, FLOOR + 40, 340, (60, 60, 70), "dot", "flat", 0.4, "short", (20, 20, 24))
            d.rectangle([hx - r, hy - r * 0.35, hx + r, hy + r * 0.05], fill=(20, 20, 24))
            d.ellipse([hx - r * 0.55, hy - r * 0.25, hx - r * 0.15, hy - r * 0.05], fill=WHITE); d.ellipse([hx + r * 0.15, hy - r * 0.25, hx + r * 0.55, hy - r * 0.05], fill=WHITE)
            tag(im, "FRAUDE", 210, 360, a1, (255, 120, 120), INK, 36, -3); s("buzzer", T(6, "fraude"))
            E.cross(d, 210, FLOOR - 200, 120, (a1 - 0.2) / 0.3)
        if a2 > 0:   # formulaire mensonger
            d = ImageDraw.Draw(im); d.rounded_rectangle([420, 440, 640, 740], 12, fill=PAPER)
            for j in range(4): d.line([(440, 490 + j * 50), (620, 490 + j * 50)], fill=(190, 190, 200), width=5)
            d.text((530, 690), "FAUX", font=font(40), fill=RECRED, anchor="mm")
            tag(im, "FAUSSE DÉCLARATION", 500, 360, a2, (255, 120, 120), INK, 26, 3); s("buzzer", T(6, "fausse"), key="b2")
            E.cross(d, 530, 590, 120, (a2 - 0.2) / 0.3)
        E.slam_text(im, "SAUF", 360, 200, lt - 0.02, 86, AMBER, -4); s("slam", s0)
    elif name == "auto":   # « Et ce n'est jamais automatique : »
        d = night(im, tt, 14, 0.1)
        yanis(d, 170, FLOOR + 40, 360, "dot", "flat", 0.6)
        d.rounded_rectangle([340, 420, 640, 540], 60, fill=(80, 80, 96)); d.ellipse([352, 432, 448, 528], fill=WHITE)
        d.text((490, 600), "AUTOMATIQUE", font=font(34), fill=WHITE, anchor="mm")
        E.slam_text(im, "JAMAIS", 470, 300, tt - T(6, "jamais"), 90, RECRED, -4); s("slam", T(6, "jamais")); s("buzzer", T(6, "jamais") + 0.05)
    elif name == "prove":   # « il faut le demander, et le prouver. »
        d = night(im, tt, 14)
        hx, hy, r = yanis(d, 170, FLOOR + 40, 380, "happy", "smile", 0.6)
        bubble(im, "je demande", 340, 300, lt - 0.05, 34, "left"); s("plop", s0 + 0.05)
        a = tt - T(6, "prouver")
        if a > 0:
            k = back(a / 0.3)
            d.rounded_rectangle([430, 520 - 120 * k, 650, 520 + 120 * k], 14, fill=(240, 200, 110))
            d.rectangle([430, 520 - 120 * k, 540, 520 - 100 * k], fill=(220, 180, 90))
            if k > 0.6: d.text((540, 540), "PREUVES", font=font(32), fill=INK, anchor="mm"); P.checkbox(d, 610, 420, 30, (a - 0.2) / 0.3)
            s("stamp", T(6, "prouver")); s("ding", T(6, "prouver") + 0.2)
            tag(im, "ET LE PROUVER", 470, 780, a, LIME, INK, 36, 3)
    # ---------- clip 7 : la lettre ----------
    elif name in ("letter", "letter2"):
        d = night(im, tt, 15, 0.1, "cafe")
        k = max(0.05, back((lt - 0.05) / 0.35)) if name == "letter" else 1
        lx, ly, lw_, lh_ = 380, 520, 290 * k, 320 * k
        d.rounded_rectangle([lx - lw_, ly - lh_, lx + lw_, ly + lh_], 14, fill=PAPER)
        d = ImageDraw.Draw(im)
        if name == "letter":
            E.slam_text(im, "LA LETTRE", 360, 140, lt - 0.02, 70, GOLD, -3); s("slam", s0); s("sparkle", s0 + 0.1)
            lines = [("Je conteste le", "conteste"), ("trop-perçu, car", "trop-perçu"), ("l'erreur ne vient", "l'erreur"), ("pas de moi.", "moi")]
        else:
            lines = [("Si la dette est", "si"), ("maintenue, je", "maintenue"), ("demande une remise,", "remise"), ("car ma situation", "situation"), ("est précaire.", "précaire")]
            for j, ln in enumerate(("Je conteste le", "trop-perçu, car", "l'erreur ne vient", "pas de moi.")):
                d.text((115, 240 + j * 40), ln, font=font(24), fill=(150, 150, 165), anchor="lm")
        last = None
        for j, (ln, w) in enumerate(lines):
            a = tt - T(7, w)
            if a <= 0 or k < 0.9: continue
            n = int(len(ln) * min(1, a / 0.35)); y = (290 if name == "letter" else 450) + j * 62
            if j == 0 and name == "letter2": d.rectangle([100, 420, 660, 760], fill=(255, 240, 160))
            d.text((115, y), ln[:n], font=font(34), fill=INK, anchor="lm"); s("type", T(7, w), key=("ty", name, j))
            last = (115 + font(34).getlength(ln[:n]), y)
        if last: pen_hand(d, last[0] + 6, last[1] + 14, tt * 20)
    # ---------- clip 8 : justificatifs + recommandé ----------
    elif name == "proofs":   # « Il joint ses justificatifs : fiches de paie, loyer, factures. »
        d = night(im, tt, 16)
        yanis(d, 140, FLOOR + 40, 320, "happy", "smile", 0.6)
        envelope(d, 470, 760, 1.5)
        for j, (lab, w, col) in enumerate((("FICHES DE PAIE", "fiches", MINT), ("LOYER", "loyer", GOLD), ("FACTURES", "factures", CORAL))):
            a = tt - T(8, w)
            if a < 0: continue
            fall = ease((a - 0.5) / 0.4); y = 300 + j * 20 + (420 - j * 20) * fall
            if fall < 1:
                d.rounded_rectangle([330, y - 70, 610, y + 70], 10, fill=PAPER, outline=col, width=7)
                d.text((470, y), lab, font=font(34), fill=INK, anchor="mm")
            s("plop", T(8, w)); s("swoosh", T(8, w) + 0.5, key=("in", j))
        tag(im, "SES JUSTIFICATIFS", 400, 180, lt - 0.05, WHITE, INK, 36, -2); s("pop", s0 + 0.05)
    elif name == "send":   # « Et il l'envoie en recommandé. » : guichet de la poste
        d = night(im, tt, 16, 0, "bricks")
        d.rectangle([380, FLOOR - 150, W, FLOOR + 60], fill=(200, 160, 60)); d.rectangle([380, FLOOR - 170, W, FLOOR - 150], fill=(230, 190, 80))
        d.rectangle([400, 300, 700, 360], fill=(230, 190, 80)); d.text((550, 330), "LA POSTE", font=font(30), fill=INK, anchor="mm")
        person(d, 560, FLOOR - 150, 260, (60, 110, 200), "dot", "smile", -0.6, "bob", (40, 30, 30))
        yanis(d, 200, FLOOR + 40, 360, "happy", "smile", 0.6)
        a = lt
        x = 420 + 400 * ease((a - 0.9) / 0.5) if a > 0.9 else 420
        envelope(d, x, FLOOR - 220, 0.9, "RECOMMANDÉ" if a > 0.35 else None)
        if a > 0.35: s("stamp", s0 + 0.35)
        if a > 0.9: s("whoosh", s0 + 0.9)
        tag(im, "EN RECOMMANDÉ", 360, 200, lt - 0.05, LIME, INK, 40, -3)
    # ---------- clip 9 : résultat ----------
    elif name == "result":   # « Résultat : sa dette est réduite. »
        d = night(im, tt, 17)
        jump = 60 * abs(math.sin(min(1, (tt - T(9, "réduite")) / 0.5) * math.pi)) if tt > T(9, "réduite") else 0
        yanis(d, 170, FLOOR + 40 - jump, 380, "happy", "big", 0.6)
        a = tt - T(9, "réduite")
        f = 1 - 0.6 * ease(a / 0.5) if a > 0 else 1
        debt_bar(d, 300, 480, 380, f)
        E.slam_text(im, "RÉSULTAT", 360, 200, lt - 0.02, 80, LIME, -4); s("slam", s0)
        tag(im, "DETTE RÉDUITE", 480, 640, a, MINT, WHITE, 40, -3); s("ding", T(9, "réduite")); s("slide_down", T(9, "réduite")); s("boing", T(9, "réduite") + 0.1)
        if a > 0: d = ImageDraw.Draw(im); E.confetti(d, a * 0.8, 21, 480, 300)
    elif name == "rest":   # « Et le reste, il le rembourse petit à petit. »
        d = night(im, tt, 17)
        yanis(d, 160, FLOOR + 40, 360, "happy", "smile", 0.6)
        E.piggy(d, 500, 640, 1.4, "LE RESTE")
        b = tt - T(9, "petit")
        for j in range(5):   # petites pièces une par une
            a = (b if b > 0 else lt) - j * 0.18
            if a < 0 or a > 0.5: continue
            d = ImageDraw.Draw(im); E.coin(d, 500, 380 + 220 * ease(a / 0.5), 22); s("coin", (T(9, "petit") if b > 0 else s0) + j * 0.18, key=("pc", j))
        tag(im, "PETIT À PETIT", 460, 220, b, GOLD, INK, 44, 3)
        tag(im, "LE RESTE", 460, 220, -1 if b > 0 else lt - 0.05, WHITE, INK, 40, -3)
    # ---------- clip 10 : fin ----------
    elif name == "share":   # « Envoie ça à quelqu'un qui vient de recevoir un courrier de la CAF. »
        d = night(im, tt, 18, 0, "bricks")
        yanis(d, 140, FLOOR + 40, 340, "happy", "smile", 0.6, bob=3 * abs(math.sin(tt * 6)))
        a = tt - T(10, "quelqu'un")
        hx, hy, r = person(d, 590, FLOOR + 40, 320, "pink", "wide", "o", -0.6, "long", (60, 40, 30))
        courrier(d, 590, hy + r * 1.9, 0.4)
        x0, y0, x1, y1 = P.phone(d, 330, 560, 0.5, (40, 60, 90))
        d.rounded_rectangle([x0 + 12, y0 + 40, x1 - 12, y0 + 90], 12, fill=LIME); d.text(((x0 + x1) / 2, y0 + 65), "regarde ça", font=font(16), fill=INK, anchor="mm")
        if a > 0:   # le message part vers l'ami
            px = 330 + 230 * ease(a / 0.6); py = 450 - 140 * math.sin(min(1, a / 0.6) * math.pi)
            if a < 0.7: d.polygon([(px - 30, py + 10), (px + 30, py - 14), (px - 8, py + 24)], fill=WHITE); s("swoosh", T(10, "quelqu'un"))
            else: d.ellipse([hx + r * 0.6, hy - r * 1.4, hx + r * 0.6 + 50, hy - r * 1.4 + 50], fill=RECRED); s("ding", T(10, "quelqu'un") + 0.7)
        E.slam_text(im, "ENVOIE ÇA", 360, 200, lt - 0.02, 76, LIME, -4); s("slam", s0)
    elif name == "ask":   # « Et toi, tu connaissais ces deux recours ? »
        d = night(im, tt, 18, 0, "bricks")
        hx, hy, r = yanis(d, 360, FLOOR + 40, 440, "dot", "big", 0)
        k = back((lt - 0.05) / 0.3)
        if k > 0.1:   # doigt pointé vers le spectateur
            d.ellipse([hx - 40 * k, hy + r * 1.2 - 40 * k, hx + 40 * k, hy + r * 1.2 + 40 * k], fill=(245, 205, 170))
        tag(im, "ET TOI ?", 360, 200, lt - 0.05, LIME, INK, 52, -3); s("pop", s0 + 0.05)
        tag(im, "TU CONNAISSAIS ?", 360, 300, lt - 0.4, WHITE, INK, 36, 3); s("plop", s0 + 0.4)
    elif name == "comment":   # « Dis-le en commentaire, »
        d = night(im, tt, 18, 0, "bricks")
        yanis(d, 170, FLOOR + 40, 360, "happy", "smile", 0.6)
        k = back((lt - 0.05) / 0.3)
        if k > 0.1:   # grande icône commentaire
            cx, cy = 490, 520
            d.rounded_rectangle([cx - 150 * k, cy - 110 * k, cx + 150 * k, cy + 90 * k], int(40 * k), fill=WHITE)
            d.polygon([(cx - 60 * k, cy + 88 * k), (cx - 100 * k, cy + 150 * k), (cx - 10 * k, cy + 88 * k)], fill=WHITE)
            for j in range(3): d.ellipse([cx - 70 + j * 70 - 16 * k, cy - 10 - 16 * k, cx - 70 + j * 70 + 16 * k, cy - 10 + 16 * k], fill=INK)
            s("plop", s0 + 0.05)
        tag(im, "DIS-LE EN COMMENTAIRE", 380, 220, lt - 0.05, GOLD, INK, 32, -2)
    elif name == "sub":   # « et abonne-toi. »
        d = night(im, tt, 18, 0, "bricks")
        E.confetti(d, lt, 11, 360, 120)
        yanis(d, 170, FLOOR + 40, 380, "happy", "big", 0.6, bob=4 * abs(math.sin(tt * 8)))
        k = back((lt - 0.02) / 0.2); pressed = lt > 0.28
        if k > 0.1:
            cx, cy = 490, 520
            d.rounded_rectangle([cx - 170 * k, cy - 60 * k, cx + 170 * k, cy + 60 * k], int(30 * k), fill=(120, 120, 130) if pressed else RECRED)
            d.text((cx, cy), "ABONNÉ ✓" if False else ("ABONNÉ" if pressed else "S'ABONNER"), font=font(int(40 * min(1, k))), fill=WHITE, anchor="mm")
        if pressed: s("click", s0 + 0.28); s("sparkle", s0 + 0.3)
        tag(im, "ABONNE-TOI", 360, 220, lt - 0.05, CORAL, WHITE, 48, -4); s("pop", s0 + 0.05)
        d = ImageDraw.Draw(im); E.hearts(d, 600, 440, lt, 4, 2)
    else:   # loop : « Parce qu'un courrier de la CAF, ce n'est pas toujours le dernier mot. »
        d = night(im, tt, 1, 0.35)
        yanis(d, 180, FLOOR + 40, 380, "happy", "smile", 0.6)
        courrier(d, 500, 580, 1.1)
        a = tt - T(10, "dernier")
        if a > 0:   # une deuxième lettre (la sienne) vient se poser par-dessus
            k = ease(a / 0.4); envelope(d, 500 + 300 * (1 - k), 600, 1.2, "TA LETTRE"); s("whoosh", T(10, "dernier"))
        E.slam_text(im, "UN COURRIER DE LA CAF", 360, 190, lt - 0.02, 42, WHITE, -3); s("slam", s0)
        E.slam_text(im, "PAS LE DERNIER MOT", 360, 290, a, 46, LIME, -2); s("stamp", T(10, "dernier")); s("cine_hit", T(10, "dernier"))
        s("riser", s0)
    return im

# ---------- v3 (D-016) : une action visible par idée, objets en grand ----------
SKIN = (245, 205, 170)

def hand(d, x, y, s=1.0, col=SKIN):   # main vue de face (paume)
    d.rounded_rectangle([x - 60 * s, y - 50 * s, x + 60 * s, y + 90 * s], int(40 * s), fill=col)
    for j in range(4): d.rounded_rectangle([x - 58 * s + j * 30 * s, y - 130 * s + abs(j - 1.5) * 14 * s, x - 34 * s + j * 30 * s, y - 20 * s], int(12 * s), fill=col)
    d.rounded_rectangle([x + 50 * s, y - 10 * s, x + 100 * s, y + 20 * s], int(14 * s), fill=col)

def big_debt(d, cx, base, frac, w=230, hmax=560, col=RECRED, label="DETTE"):   # grande colonne de dette
    d.rounded_rectangle([cx - w / 2, base - hmax, cx + w / 2, base], 24, fill=(50, 50, 66))
    h = hmax * max(0.0, frac)
    if h > 8: d.rounded_rectangle([cx - w / 2, base - h, cx + w / 2, base], 24, fill=col)
    d.text((cx, base + 40), label, font=font(40), fill=WHITE, anchor="mm")

def doc(d, x, y, s, title, col, icon=None):   # grand justificatif dessiné (aucun vrai document)
    w, h = 220 * s, 290 * s
    d.rounded_rectangle([x - w + 10, y - h + 14, x + w + 10, y + h + 14], int(16 * s), fill=(0, 0, 0))
    d.rounded_rectangle([x - w, y - h, x + w, y + h], int(16 * s), fill=PAPER)
    d.rectangle([x - w, y - h, x + w, y - h + 70 * s], fill=col)
    d.text((x, y - h + 35 * s), title, font=font(int(34 * s)), fill=WHITE, anchor="mm")
    for j in range(6): d.line([(x - w + 30 * s, y - h + (120 + j * 44) * s), (x + w - (60 + 40 * (j % 2)) * s, y - h + (120 + j * 44) * s)], fill=(190, 190, 200), width=max(3, int(7 * s)))
    if icon == "house":
        cx, cy = x + w - 90 * s, y + h - 110 * s
        d.polygon([(cx - 60 * s, cy), (cx, cy - 55 * s), (cx + 60 * s, cy)], fill=col); d.rectangle([cx - 45 * s, cy, cx + 45 * s, cy + 60 * s], fill=col)
    elif icon == "bolt":
        cx, cy = x + w - 90 * s, y + h - 110 * s
        d.polygon([(cx + 10 * s, cy - 60 * s), (cx - 35 * s, cy + 5 * s), (cx, cy + 5 * s), (cx - 15 * s, cy + 60 * s), (cx + 35 * s, cy - 10 * s), (cx, cy - 10 * s)], fill=col)
    elif icon == "euro":
        d.text((x + w - 90 * s, y + h - 110 * s), "€", font=font(int(90 * s)), fill=col, anchor="mm")

def scene_v3(V, name, im, lt, dur, tt, s0):
    s, T = V.sfx, V.T
    d = ImageDraw.Draw(im)
    # ---------- clip 0 ----------
    if name == "hook":   # « Un courrier de la CAF te réclame »
        d = night(im, tt, 1, 0.35)
        k = back((lt + 0.12) / 0.3)
        courrier(d, 420, 640, 1.75 * min(1.08, k), 7 * math.sin(tt * 40))
        yanis(d, 130, FLOOR + 60, 360, "wide", "o", 0.7, sweat=True, bob=5 * abs(math.sin(tt * 14)))
        E.slam_text(im, "LA CAF TE RÉCLAME", 360, 170, lt + 0.09, 58, WHITE, -3)
        im = pulse(im, 0.5 * abs(math.sin(lt * 7)))
        V.hook_sounds(); s("heartbeat", 0.05); s("riser", 0.3)
    elif name == "tp":   # « un trop-perçu ? » : gros plan, tampon rouge
        d = night(im, tt, 1, 0.45)
        courrier(d, 360, 640, 2.15, 4 * math.sin(tt * 50))
        E.slam_text(im, "TROP-PERÇU ?", 360, 600, lt - 0.02, 76, RECRED, -10); s("stamp", s0); s("hit", s0)
        im = pulse(im, 0.8 * max(0, 1 - lt / 0.5))
    elif name == "stop":   # « Avant de payer, » : la main tend les billets
        d = night(im, tt, 2, 0.2)
        k = ease(lt / 0.6); x = 160 + 260 * k
        for j in range(3): P.banknote(d, x + j * 14, 600 - j * 18, 2.0, "€", (120, 200, 140), -8)
        hand(d, x - 170, 660, 1.6)
        courrier(d, 600, 420, 0.8)
        tag(im, "AVANT DE PAYER…", 360, 200, lt - 0.05, WHITE, INK, 42, -3); s("pop", s0 + 0.05); s("slide_up", s0 + 0.1)
    elif name == "wait":   # « attends. » : panneau STOP géant, les billets reculent
        d = night(im, tt, 2, 0.25)
        x = 420 - 260 * ease(lt / 0.4)
        for j in range(3): P.banknote(d, x + j * 14, 760 - j * 18, 1.6, "€", (120, 200, 140), -8)
        k = back(lt / 0.25); cx, cy, r = 360, 470, 230 * min(1.05, k)
        if k > 0.1:
            pts = [(cx + r * math.cos(math.pi / 8 + j * math.pi / 4), cy + r * math.sin(math.pi / 8 + j * math.pi / 4)) for j in range(8)]
            d.polygon(pts, fill=RECRED, outline=WHITE); d.line(pts + [pts[0]], fill=WHITE, width=12)
            d.text((cx, cy), "STOP", font=font(int(110 * max(0.2, min(1, k)))), fill=WHITE, anchor="mm")
        s("stamp", s0); s("hit", s0); s("slide_down", s0 + 0.1)
        tag(im, "ATTENDS", 360, 800, lt - 0.15, AMBER, INK, 52, 3)
    elif name == "gift":   # « la lettre. » : enveloppe dorée géante qui s'ouvre
        d = night(im, tt, 3, 0.1)
        rays(im, 360, 560, lt, GOLD, 16, 160, 420); d = ImageDraw.Draw(im)
        up = ease((lt - 0.2) / 0.5)
        if up > 0:
            d.rounded_rectangle([200, 520 - 260 * up, 520, 640], 12, fill=PAPER)
            for j in range(4): d.line([(230, 560 - 260 * up + j * 40), (490, 560 - 260 * up + j * 40)], fill=(190, 190, 200), width=6)
        envelope(d, 360, 640, 2.0)
        tag(im, "TA LETTRE", 360, 870, lt - 0.1, GOLD, INK, 48, -3); s("sparkle", s0); s("ding", s0 + 0.2)
    # ---------- clip 1 ----------
    elif name == "claim":   # « on lui réclame » : le courrier pointe Yanis
        d = night(im, tt, 5, 0.1)
        hx, hy, r = yanis(d, 190, FLOOR + 40, 440, "wide", "o", 0.6, sweat=True)
        courrier(d, 500, 520, 1.4, 5 * math.sin(tt * 30))
        k = ease((lt - 0.1) / 0.3)
        d.polygon([(380 - 40 * k, 560), (420, 530), (420, 590)], fill=RECRED); d.rectangle([420, 548, 470, 572], fill=RECRED)
        tag(im, "ON LUI RÉCLAME", 360, 180, lt - 0.05, WHITE, INK, 40, -3); s("whoosh", s0); s("pop", s0 + 0.1)
    elif name == "money":   # « de l'argent versé en trop. » : grosse pile de pièces qui dépasse la limite
        d = night(im, tt, 5, 0.15)
        y0, step, lim = 880, 52, 8
        n = int(min(12, 1 + lt / 0.09))
        for j in range(n):
            P.chip(d, 360, y0 - j * step, 90, GOLD if j < lim else (255, 120, 110), "€"); s("coin", s0 + j * 0.09, key=("pile", j))
        ly = y0 - lim * step + 26
        d.line([(120, ly), (600, ly)], fill=RECRED, width=10); d.text((600, ly - 28), "LIMITE", font=font(30), fill=RECRED, anchor="rm")
        a = tt - T(1, "trop")
        tag(im, "VERSÉ EN TROP", 360, 180, a, CORAL, WHITE, 48, 3); s("hit", T(1, "trop"))
    elif name == "error":   # « Une erreur » : le bâtiment CAF affiche ERREUR
        d = night(im, tt, 6, 0)
        P.building(d, 360, FLOOR + 30, 480, 430, "CAF", True)
        k = back((lt - 0.05) / 0.3)
        if k > 0.1:
            d.rounded_rectangle([360 - 200 * k, 330 - 60 * k, 360 + 200 * k, 330 + 60 * k], 16, fill=AMBER, outline=INK, width=6)
            if k > 0.6: d.text((360, 330), "ERREUR", font=font(70), fill=INK, anchor="mm")
        s("buzzer", s0); s("glitch", s0 + 0.02)
    elif name == "notme":   # « qui ne vient pas de lui. » : il se désigne et secoue la tête
        d = night(im, tt, 6, 0.1)
        sh = 12 * math.sin(tt * 14)
        hx, hy, r = yanis(d, 360 + sh, FLOOR + 40, 500, "dot", "flat", 0)
        d.ellipse([hx - 30, hy + r * 1.3 - 30, hx + 30, hy + r * 1.3 + 30], fill=SKIN)
        E.cross(d, 360, 240, 70, (lt - 0.1) / 0.3)
        tag(im, "PAS DE LUI", 360, 380, lt - 0.2, WHITE, INK, 44, -3); s("pop", s0 + 0.2); s("buzzer", s0 + 0.1)
    # ---------- clip 2 ----------
    elif name == "answer":   # « et une seule réponse : »
        d = night(im, tt, 7, 0.2)
        x0, y0, x1, y1 = P.phone(d, 360, 590, 1.05, (30, 40, 70))
        d.rounded_rectangle([x0 + 20, y0 + 40, x1 - 20, y0 + 120], 16, fill=(60, 70, 110)); d.text(((x0 + x1) / 2, y0 + 80), "CAF", font=font(40), fill=WHITE, anchor="mm")
        d.text(((x0 + x1) / 2, (y0 + y1) / 2 + 20), "1", font=font(260), fill=WHITE, anchor="mm")
        tag(im, "UNE SEULE RÉPONSE", 360, 180, lt - 0.05, WHITE, INK, 38, -2); s("ui_tick", s0 + 0.05)
    elif name == "pay":   # « il faut rembourser. »
        d = night(im, tt, 7, 0.3)
        courrier(d, 470, 620, 1.6, 6 * math.sin(tt * 40))
        yanis(d, 140, FLOOR + 60, 340, "wide", "o", 0.6, sweat=True)
        E.slam_text(im, "IL FAUT", 360, 200, lt, 76, RECRED, -3)
        E.slam_text(im, "REMBOURSER", 360, 300, lt - 0.1, 76, RECRED, -3); s("buzzer", s0); s("slam", s0)
        im = pulse(im, 0.6 * max(0, 1 - lt / 0.6))
    # ---------- clip 4 ----------
    elif name == "c1":   # « Premier recours : »
        d = night(im, tt, 10, 0, "gallery")
        k = back(lt / 0.3)
        if k > 0.1: d.text((360, 560), "1", font=font(int(480 * min(1.05, k))), fill=LIME, anchor="mm", stroke_width=10, stroke_fill=(10, 8, 16))
        tag(im, "PREMIER RECOURS", 360, 180, lt - 0.05, WHITE, INK, 44, -2); s("whoosh", s0); s("hit", s0 + 0.1)
    elif name == "contest":   # « contester. » : tampon JE CONTESTE sur le courrier
        d = night(im, tt, 10, 0.2)
        courrier(d, 360, 620, 1.9)
        E.slam_text(im, "JE CONTESTE", 360, 620, lt - 0.05, 80, LIME, -14); s("stamp", s0 + 0.05); s("slam", s0 + 0.05)
    elif name == "months":   # « Il a deux mois » : deux grandes pages de calendrier
        d = night(im, tt, 10)
        for j in range(2):
            a = lt - 0.02 - j * 0.15
            if a < 0: continue
            k = back(a / 0.2); x = 200 + j * 320
            if k < 0.1: continue
            d.rounded_rectangle([x - 140 * k, 560 - 170 * k, x + 140 * k, 560 + 170 * k], 20, fill=WHITE); d.rectangle([x - 140 * k, 560 - 170 * k, x + 140 * k, 560 - 90 * k], fill=RECRED)
            if k > 0.6: d.text((x, 600), f"MOIS {j + 1}", font=font(52), fill=INK, anchor="mm")
            s("ui_tick", s0 + 0.02 + j * 0.15, key=("m", j)); s("plop", s0 + 0.02 + j * 0.15, key=("mp", j))
        tag(im, "2 MOIS", 360, 220, lt - 0.05, AMBER, INK, 60, -3)
    elif name == "notif":   # « après la notification » : le chrono démarre à la réception
        d = night(im, tt, 10, 0.1)
        courrier(d, 230, 600, 1.15)
        k = ease(lt / 0.4)
        d.line([(370, 600), (370 + 110 * k, 600)], fill=WHITE, width=14)
        if k > 0.9: d.polygon([(480, 570), (520, 600), (480, 630)], fill=WHITE)
        P.clock(d, 590, 600, 110, 12 + lt * 8)
        tag(im, "APRÈS LA NOTIFICATION", 360, 220, lt - 0.05, WHITE, INK, 36, 2); s("pop", s0 + 0.05); s("tictac", s0 + 0.3)
    elif name == "cra":   # « pour écrire à la » : gros plan de la feuille qui s'écrit
        d = night(im, tt, 11, 0.1, "cafe")
        d.rounded_rectangle([110, 330, 610, 900], 14, fill=PAPER)
        d.text((150, 390), "Madame, Monsieur,", font=font(38), fill=INK, anchor="lm")
        n = int(min(4, lt / 0.2)); fr = (lt / 0.2) % 1
        for j in range(n + 1):
            ww = 400 if j < n else 400 * fr
            d.line([(150, 470 + j * 70), (150 + ww, 470 + j * 70)], fill=(60, 70, 110), width=8)
        pen_hand(d, 150 + 400 * fr, 470 + n * 70, tt * 20)
        if int(lt * 8) != int((lt - 1 / 30) * 8): s("type", tt)
    elif name == "cra2":   # « commission de recours amiable de sa CAF. » : la lettre entre dans la CAF
        d = night(im, tt, 11)
        P.building(d, 360, FLOOR + 30, 520, 420, "CAF", True)
        d.rounded_rectangle([140, 360, 580, 470], 16, fill=ICE, outline=INK, width=5)
        d.text((360, 395), "COMMISSION DE RECOURS", font=font(32), fill=INK, anchor="mm"); d.text((360, 437), "AMIABLE", font=font(36), fill=INK, anchor="mm")
        a = lt - 0.3
        if 0 < a < 0.8:
            envelope(d, 120 + 240 * ease(a / 0.7), 700 - 60 * math.sin(min(1, a / 0.7) * math.pi), 1.1 * (1 - 0.6 * ease(a / 0.7)))
        s("pop", s0 + 0.05); s("whoosh", s0 + 0.3); s("ding", s0 + 1.1)
    # ---------- clip 5 ----------
    elif name == "c2":   # « Deuxième recours : »
        d = night(im, tt, 12, 0, "gallery")
        k = back(lt / 0.3)
        if k > 0.1: d.text((360, 560), "2", font=font(int(480 * min(1.05, k))), fill=ICE, anchor="mm", stroke_width=10, stroke_fill=(10, 8, 16))
        tag(im, "DEUXIÈME RECOURS", 360, 180, lt - 0.05, WHITE, INK, 44, -2); s("whoosh", s0); s("hit", s0 + 0.1)
    elif name == "remise":   # « demander une remise de dette. »
        d = night(im, tt, 12)
        yanis(d, 160, FLOOR + 40, 400, "happy", "smile", 0.6)
        big_debt(d, 500, 820, 1.0, 200, 440)
        bubble(im, "une remise, svp", 300, 280, lt - 0.05, 40, "left"); s("plop", s0 + 0.05)
        a = tt - T(5, "dette")
        tag(im, "REMISE ?", 500, 470, a, MINT, WHITE, 44, 3); s("ding", T(5, "dette"))
    elif name == "article":   # « L'article L553-2 » : la page de l'article, loupe
        d = night(im, tt, 12, 0, "gallery")
        d.rounded_rectangle([110, 340, 610, 900], 14, fill=PAPER)
        d.text((360, 420), "ARTICLE", font=font(44), fill=INK, anchor="mm"); d.text((360, 500), "L553-2", font=font(96), fill=CAFB, anchor="mm")
        for j in range(5): d.line([(160, 590 + j * 56), (560 - 50 * (j % 2), 590 + j * 56)], fill=(190, 190, 200), width=8)
        mx = 260 + 200 * ease(lt / 0.8); my = 500
        d.ellipse([mx - 90, my - 90, mx + 90, my + 90], outline=(80, 60, 40), width=16); d.line([(mx + 64, my + 64), (mx + 150, my + 150)], fill=(80, 60, 40), width=26)
        s("sting", s0); s("swoosh", s0 + 0.1)
    elif name == "law":   # « du code de la sécurité sociale le prévoit : » : le Code s'ouvre
        d = night(im, tt, 12, 0, "gallery")
        op = ease((tt - T(5, "sociale") - 0.1) / 0.4) if tt > T(5, "sociale") + 0.1 else 0
        kb = back(lt / 0.35)
        if kb > 0.1: book(d, 360, 560, 1.65 * min(1.08, kb), "CODE DE LA|SÉCURITÉ|SOCIALE", "L553-2", op)
        s("whoosh", s0)
        if op > 0: s("swoosh", T(5, "sociale") + 0.1); s("shimmer", T(5, "sociale") + 0.2)
        tag(im, "C'EST PRÉVU", 360, 900, tt - T(5, "prévoit"), LIME, INK, 46, 3); s("ding", T(5, "prévoit"))
    elif name == "poor":   # « en cas de précarité, » : portefeuille vide en gros
        d = night(im, tt, 13, 0.2)
        wallet(d, 360, 600, 2.6, True)
        for j in range(4):
            a = (lt * 0.8 + j * 0.25) % 1
            d.ellipse([300 + j * 40 - 9, 520 - a * 260 - 9, 300 + j * 40 + 9, 520 - a * 260 + 9], fill=(150, 150, 160))
        tag(im, "PRÉCARITÉ", 360, 220, lt - 0.05, CORAL, WHITE, 56, -3); s("fly", s0 + 0.05)
    elif name == "reduce":   # « la dette peut être réduite, »
        d = night(im, tt, 13)
        f = 1 - 0.55 * ease((lt - 0.1) / 0.5)
        big_debt(d, 360, 840, f)
        tag(im, "RÉDUITE", 360, 200, tt - T(5, "réduite"), AMBER, INK, 56, -3); s("slide_down", s0 + 0.1); s("pop", s0)
    elif name == "erase":   # « ou même effacée. » : une gomme géante efface ce qui reste
        d = night(im, tt, 13)
        f = 0.45 * (1 - ease((tt - T(5, "effacée")) / 0.6)) if tt > T(5, "effacée") else 0.45
        big_debt(d, 360, 840, f)
        ex, ey = 360 + 40 * math.sin(tt * 18), 840 - 560 * f - 40
        d.rounded_rectangle([ex - 120, ey - 50, ex + 120, ey + 50], 18, fill=(255, 150, 180)); d.rectangle([ex - 120, ey - 50, ex - 40, ey + 50], fill=(80, 120, 200))
        s("scratch", T(5, "effacée"))
        tag(im, "OU MÊME EFFACÉE", 360, 200, tt - T(5, "effacée"), MINT, WHITE, 52, 3); s("sparkle", T(5, "effacée") + 0.3)
    # ---------- clip 6 ----------
    elif name == "fraud":   # « Sauf en cas de fraude »
        d = night(im, tt, 14, 0.2)
        a1 = tt - T(6, "fraude")
        if a1 > -0.4:
            hx, hy, r = person(d, 360, FLOOR + 40, 480, (60, 60, 70), "dot", "flat", 0.2, "short", (20, 20, 24))
            d.rectangle([hx - r, hy - r * 0.35, hx + r, hy + r * 0.05], fill=(20, 20, 24))
            d.ellipse([hx - r * 0.55, hy - r * 0.25, hx - r * 0.15, hy - r * 0.05], fill=WHITE); d.ellipse([hx + r * 0.15, hy - r * 0.25, hx + r * 0.55, hy - r * 0.05], fill=WHITE)
        if a1 > 0:
            tag(im, "FRAUDE", 360, 340, a1, (255, 120, 120), INK, 48, -3); s("buzzer", T(6, "fraude"))
            E.cross(d, 360, 600, 200, (a1 - 0.15) / 0.3)
        E.slam_text(im, "SAUF", 360, 190, lt - 0.02, 96, AMBER, -4); s("slam", s0)
    elif name == "fake":   # « ou de fausse déclaration. » : formulaire FAUX en grand, barré
        d = night(im, tt, 14, 0.2)
        doc(d, 360, 600, 1.1, "DÉCLARATION", (120, 120, 140))
        E.slam_text(im, "FAUX", 360, 640, lt - 0.1, 100, RECRED, -10); s("stamp", s0 + 0.1); s("buzzer", s0 + 0.1)
        E.cross(d, 360, 600, 230, (lt - 0.4) / 0.3)
    elif name == "prove":   # « il faut le demander, »
        d = night(im, tt, 14)
        hx, hy, r = yanis(d, 220, FLOOR + 40, 460, "happy", "big", 0.6)
        hand(d, hx + r * 2.2, hy + r * 0.2 - 20 * abs(math.sin(tt * 8)), 0.9)
        bubble(im, "je demande !", 420, 280, lt - 0.05, 42, "left"); s("plop", s0 + 0.05)
    elif name == "proof2":   # « et le prouver. » : grand dossier PREUVES qui se coche
        d = night(im, tt, 14)
        k = back(lt / 0.3)
        if k > 0.1:
            d.rounded_rectangle([110, 600 - 260 * k, 610, 600 + 260 * k], 20, fill=(240, 200, 110))
            d.rectangle([110, 600 - 260 * k, 330, 600 - 220 * k], fill=(220, 180, 90))
            if k > 0.6:
                d.text((360, 470), "PREUVES", font=font(70), fill=INK, anchor="mm")
                for j in range(3): P.checkbox(d, 220, 590 + j * 90, 30, (lt - 0.2 - j * 0.15) / 0.2); d.line([(280, 590 + j * 90), (540, 590 + j * 90)], fill=(160, 120, 60), width=10)
        s("stamp", s0); s("ding", s0 + 0.3)
    # ---------- clip 8 ----------
    elif name == "proofs":   # « Il joint ses justificatifs : »
        d = night(im, tt, 16)
        yanis(d, 150, FLOOR + 40, 360, "happy", "smile", 0.6)
        envelope(d, 470, 640, 1.6)
        tag(im, "SES JUSTIFICATIFS", 360, 200, lt - 0.05, WHITE, INK, 44, -2); s("pop", s0 + 0.05)
    elif name in ("paie", "loyer", "fact"):   # un grand document par justificatif
        d = night(im, tt, 16, 0.1)
        title, col, icon = {"paie": ("FICHE DE PAIE", MINT, "euro"), "loyer": ("LOYER", GOLD, "house"), "fact": ("FACTURE", CORAL, "bolt")}[name]
        x = 360 + 520 * (1 - ease(lt / 0.25))
        doc(d, x, 600, 1.15, title, col, icon)
        s("swoosh", s0); s("plop", s0 + 0.2)
    elif name == "reco":   # « en recommandé. » : tampon sur l'enveloppe en gros
        d = night(im, tt, 16, 0, "bricks")
        envelope(d, 360, 600, 2.4)
        E.slam_text(im, "RECOMMANDÉ", 360, 690, lt - 0.05, 66, RECRED, -8); s("stamp", s0 + 0.05); s("ding", s0 + 0.4)
    # ---------- clip 9 ----------
    elif name == "result":   # « Résultat : sa dette »
        d = night(im, tt, 17)
        big_debt(d, 360, 860, 1.0, 230, 460)
        E.slam_text(im, "RÉSULTAT", 360, 210, lt - 0.02, 90, LIME, -4); s("slam", s0); s("riser", s0 + 0.1)
    elif name == "reduced":   # « est réduite. » : la dette fond, Yanis saute
        d = night(im, tt, 17)
        f = 1 - 0.6 * ease(lt / 0.5)
        big_debt(d, 470, 860, f, 200, 460)
        jump = 70 * abs(math.sin(min(1, lt / 0.5) * math.pi))
        yanis(d, 170, FLOOR + 40 - jump, 400, "happy", "big", 0.6)
        tag(im, "DETTE RÉDUITE", 360, 200, lt - 0.05, MINT, WHITE, 50, -3); s("ding", s0); s("slide_down", s0); s("boing", s0 + 0.1)
        E.confetti(d, lt * 0.8, 21, 360, 260)
    elif name == "rest":   # « Et le reste, » : le petit morceau restant entouré
        d = night(im, tt, 17)
        big_debt(d, 360, 860, 0.4, 230, 460)
        k = ease(lt / 0.3)
        if k > 0: d.rounded_rectangle([360 - 150, 860 - 184 - 30, 360 + 150, 890], 30, outline=GOLD, width=int(4 + 8 * k))
        tag(im, "LE RESTE", 360, 260, lt - 0.05, WHITE, INK, 52, -3); s("pop", s0 + 0.05)
    elif name == "little":   # « il le rembourse petit à petit. » : grosse tirelire, pièces une par une
        d = night(im, tt, 17)
        E.piggy(d, 360, 680, 2.0, "")
        b = tt - T(9, "petit")
        for j in range(6):
            a = (lt if b < 0 else b) - j * 0.2
            if 0 <= a <= 0.4: E.coin(d, 360, 300 + 220 * ease(a / 0.4), 40); s("coin", (s0 if b < 0 else T(9, "petit")) + j * 0.2, key=("pc", j))
        tag(im, "PETIT À PETIT", 360, 200, b, GOLD, INK, 52, 3)
        tag(im, "IL REMBOURSE", 360, 200, -1 if b > 0 else lt - 0.05, WHITE, INK, 44, -3)
    # ---------- clip 10 ----------
    elif name == "share":   # « Envoie ça » : gros plan du téléphone, le doigt appuie sur Envoyer
        d = night(im, tt, 18, 0, "bricks")
        x0, y0, x1, y1 = P.phone(d, 360, 640, 1.05, (40, 60, 90))
        d.rounded_rectangle([x0 + 20, y0 + 60, x1 - 20, y0 + 150], 18, fill=LIME); d.text(((x0 + x1) / 2, y0 + 105), "regarde ça", font=font(34), fill=INK, anchor="mm")
        pressed = lt > 0.35
        d.rounded_rectangle([x0 + 60, y1 - 150, x1 - 60, y1 - 60], 40, fill=(120, 120, 130) if pressed else CAFB)
        d.text(((x0 + x1) / 2, y1 - 105), "ENVOYÉ" if pressed else "ENVOYER", font=font(34), fill=WHITE, anchor="mm")
        d.ellipse([(x0 + x1) / 2 + 10, y1 - 120 - (0 if pressed else 30), (x0 + x1) / 2 + 90, y1 - 40 - (0 if pressed else 30)], fill=SKIN)
        if pressed: s("click", s0 + 0.35); s("swoosh", s0 + 0.4)
        E.slam_text(im, "ENVOIE ÇA", 360, 170, lt - 0.02, 76, LIME, -4); s("slam", s0)
    elif name == "friend":   # « à quelqu'un qui vient de recevoir un courrier de la CAF. »
        d = night(im, tt, 18, 0, "bricks")
        hx, hy, r = person(d, 260, FLOOR + 40, 440, "pink", "wide", "o", 0.6, "long", (60, 40, 30))
        courrier(d, 500, 560, 1.2, 4 * math.sin(tt * 30))
        if lt > 0.5:
            d.ellipse([hx + r * 0.5, hy - r * 1.6, hx + r * 0.5 + 70, hy - r * 1.6 + 70], fill=RECRED); d.text((hx + r * 0.5 + 35, hy - r * 1.6 + 35), "1", font=font(40), fill=WHITE, anchor="mm")
            s("ding", s0 + 0.5)
        tag(im, "À QUELQU'UN QUI A REÇU ÇA", 360, 200, lt - 0.05, WHITE, INK, 32, -2); s("pop", s0 + 0.05)
    elif name == "ask":   # « Et toi, » : il pointe le spectateur
        d = night(im, tt, 18, 0, "bricks")
        hx, hy, r = yanis(d, 360, FLOOR + 40, 520, "dot", "big", 0)
        k = back(lt / 0.25)
        if k > 0.1: d.ellipse([hx - 50 * k, hy + r * 1.1 - 50 * k, hx + 50 * k, hy + r * 1.1 + 50 * k], fill=SKIN)
        E.slam_text(im, "ET TOI ?", 360, 200, lt - 0.02, 90, LIME, -3); s("slam", s0)
    elif name == "know":   # « tu connaissais ces deux recours ? » : deux portes et des points d'interrogation
        d = night(im, tt, 18, 0, "gallery")
        for j in range(2):
            a = lt - j * 0.15; k = back(a / 0.3) if a > 0 else 0
            if k < 0.1: continue
            x = 200 + j * 320
            d.rounded_rectangle([x - 130 * k, FLOOR - 520 * k, x + 130 * k, FLOOR + 20], 20, fill=(40, 34, 70), outline=(LIME, ICE)[j], width=8)
            d.text((x, FLOOR - 330 * k), str(j + 1), font=font(int(170 * min(1, k))), fill=(LIME, ICE)[j], anchor="mm")
            d.text((x, FLOOR - 560 * k - 10 * math.sin(tt * 6 + j)), "?", font=font(int(90 * min(1, k))), fill=WHITE, anchor="mm")
            s("whoosh", s0 + j * 0.15, key=("kd", j))
        tag(im, "TU CONNAISSAIS ?", 360, 180, lt - 0.05, WHITE, INK, 44, 3)
    elif name == "loop":   # « Parce qu'un courrier de la CAF, » : retour sur l'image du hook
        d = night(im, tt, 1, 0.35)
        courrier(d, 420, 640, 1.75)
        yanis(d, 130, FLOOR + 60, 360, "dot", "flat", 0.7)
        E.slam_text(im, "UN COURRIER DE LA CAF", 360, 180, lt - 0.02, 46, WHITE, -3); s("slam", s0); s("riser", s0)
    elif name == "lastword":   # « ce n'est pas toujours le dernier mot. » : TA LETTRE se pose par-dessus
        d = night(im, tt, 1, 0.3)
        courrier(d, 420, 640, 1.75)
        yanis(d, 130, FLOOR + 60, 360, "happy", "big", 0.7)
        k = ease(lt / 0.35); envelope(d, 420 + 400 * (1 - k), 680, 1.9, "TA LETTRE"); s("whoosh", s0)
        a = tt - T(10, "dernier")
        E.slam_text(im, "PAS LE DERNIER MOT", 360, 200, a, 54, LIME, -2); s("stamp", T(10, "dernier")); s("cine_hit", T(10, "dernier"))
    else:
        return scene_v2(V, name, im, lt, dur, tt, s0)
    return im

# ---------- v4 : moins de coupes. Un plan par phrase ; les idées s'enchaînent DANS le plan (même décor) ----------
PLAN_DEF = [(0, None, 1, "hook"), (0, "Avant", 1, "stop"), (0, "deux", 1, "two"), (0, "fin", 1, "promise"),
            (1, None, 1, "voici"), (1, "courrier", 1, "mail"), (1, "Une", 1, "error"),
            (2, None, 1, "call"), (2, "seule", 1, "answer"),
            (3, None, 1, "secret"), (3, "Et", 1, "write"),
            (4, None, 1, "c1"), (4, "deux", 1, "months"), (4, "pour", 1, "cra"),
            (5, None, 1, "c2"), (5, "L'article", 1, "law"), (5, "précarité", 1, "poor"), (5, "réduite", 1, "reduce"),
            (6, None, 1, "fraud"), (6, "Et", 1, "auto"), (6, "demander", 1, "prove"),
            (7, None, 1, "letter"), (7, "si", 1, "letter2"),
            (8, None, 1, "proofs"), (8, "Et", 1, "send"),
            (9, None, 1, "result"), (9, "reste", 1, "rest"),
            (10, None, 1, "share"), (10, "toi,", 1, "ask"), (10, "Dis-le", 1, "comment"), (10, "Parce", 1, "loop")]

def scene(V, name, im, lt, dur, tt, s0):
    s, T = V.sfx, V.T
    d = ImageDraw.Draw(im)
    if name == "hook":   # courrier géant, puis le tampon TROP-PERÇU s'y écrase
        d = night(im, tt, 1, 0.35)
        k = back((lt + 0.12) / 0.3)
        courrier(d, 420, 640, 1.75 * min(1.08, k), 7 * math.sin(tt * 40))
        yanis(d, 130, FLOOR + 60, 360, "wide", "o", 0.7, sweat=True, bob=5 * abs(math.sin(tt * 14)))
        E.slam_text(im, "LA CAF TE RÉCLAME", 360, 170, lt + 0.09, 58, WHITE, -3)
        a = tt - T(0, "trop-perçu")
        E.slam_text(im, "TROP-PERÇU ?", 420, 640, a, 70, RECRED, -10); s("stamp", T(0, "trop-perçu")); s("hit", T(0, "trop-perçu"))
        im = pulse(im, 0.5 * abs(math.sin(lt * 7)))
        V.hook_sounds(); s("heartbeat", 0.05); s("riser", 0.3)
    elif name == "stop":   # la main tend les billets… STOP géant, les billets reculent
        d = night(im, tt, 2, 0.2)
        a = tt - T(0, "attends")
        x = 160 + 260 * ease(lt / 0.6) if a < 0 else 420 - 220 * ease(a / 0.4)
        for j in range(3): P.banknote(d, x + j * 14, 640 - j * 18, 1.8, "€", (120, 200, 140), -8)
        hand(d, x - 160, 700, 1.5)
        tag(im, "AVANT DE PAYER…", 360, 200, lt - 0.05, WHITE, INK, 42, -3); s("pop", s0 + 0.05); s("slide_up", s0 + 0.1)
        if a > 0:
            k = back(a / 0.25); cx, cy, r = 400, 470, 200 * min(1.05, k)
            if k > 0.1:
                d = ImageDraw.Draw(im)
                pts = [(cx + r * math.cos(math.pi / 8 + j * math.pi / 4), cy + r * math.sin(math.pi / 8 + j * math.pi / 4)) for j in range(8)]
                d.polygon(pts, fill=RECRED); d.line(pts + [pts[0]], fill=WHITE, width=12)
                d.text((cx, cy), "STOP", font=font(int(96 * max(0.2, min(1, k)))), fill=WHITE, anchor="mm")
            s("stamp", T(0, "attends")); s("hit", T(0, "attends"))
            tag(im, "ATTENDS", 360, 820, a - 0.1, AMBER, INK, 50, 3)
    elif name == "promise":   # « À LA FIN » : l'enveloppe grossit puis s'ouvre sur « la lettre »
        d = night(im, tt, 3, 0.1)
        a = tt - T(0, "lettre")
        rays(im, 360, 600, a, GOLD, 16, 160, 420); d = ImageDraw.Draw(im)
        up = ease((a - 0.1) / 0.4) if a > 0 else 0
        if up > 0:
            d.rounded_rectangle([200, 560 - 240 * up, 520, 680], 12, fill=PAPER)
            for j in range(4): d.line([(230, 600 - 240 * up + j * 40), (490, 600 - 240 * up + j * 40)], fill=(190, 190, 200), width=6)
        k = back((lt - 0.05) / 0.4)
        if k > 0.1: envelope(d, 360, 680, (1.3 + 0.7 * ease(a / 0.3) if a > 0 else 1.3) * min(1.05, k), None)
        if a < 0 and k > 0.7: d.text((360, 660), "?", font=font(90), fill=RECRED, anchor="mm")
        tag(im, "À LA FIN", 360, 230, lt - 0.1, LIME, INK, 48, -3); s("whoosh", s0 + 0.05); s("hit", s0 + 0.1)
        tag(im, "TA LETTRE", 360, 900, a, GOLD, INK, 48, 2); s("sparkle", T(0, "lettre")); s("ding", T(0, "lettre") + 0.1)
    elif name == "voici":   # projecteur sur Yanis, puis le soleil se lève derrière lui (un matin)
        a = tt - T(1, "matin")
        if a < 0:
            d = night(im, tt, 4, 0, "bricks")
            g = E.spot_layer(360, 120, 520, 0.5 * ease(lt / 0.3)); im.paste(g, (0, 0), g); d = ImageDraw.Draw(im)
        else:
            d = morning_bg(im, tt, a)
        yanis(d, 360, FLOOR + 40, 440, "happy", "big" if a < 0 else "flat", 0, bob=4 * abs(math.sin(tt * 6)))
        tag(im, "YANIS", 360, 230, lt - 0.1, LIME, INK, 52, -3); s("pop", s0 + 0.1); s("sparkle", s0 + 0.15)
        if a > 0: tag(im, "UN MATIN", 360, 320, a, AMBER, INK, 44, 3); s("chirp", T(1, "matin"))
    elif name == "mail":   # il sort le courrier ; « réclame » : flèche ; « l'argent… en trop » : pièces qui débordent
        d = morning_bg(im, tt, 1.5)
        hx, hy, r = yanis(d, 170, FLOOR + 30, 400, "dot" if tt < T(1, "réclame") else "wide", "o", 0.6)
        k = ease((lt - 0.1) / 0.5)
        cx, cy = 520 - 40 * k, 560 - 80 * k
        courrier(d, cx, cy, 0.6 + 0.6 * k); s("slide_up", s0 + 0.1)
        tag(im, "COURRIER DE LA CAF", 360, 180, lt - 0.05, ICE, INK, 36, -2); s("pop", s0 + 0.05)
        a = tt - T(1, "réclame")
        if a > 0: tag(im, "ON LUI RÉCLAME", 360, 260, a, WHITE, INK, 34, 3); s("whoosh", T(1, "réclame"))
        b = tt - T(1, "l'argent")
        if b > 0:   # pièces qui jaillissent du courrier et s'empilent au-dessus de la ligne
            d = ImageDraw.Draw(im); n = int(min(10, 1 + b / 0.08))
            for j in range(n): P.chip(d, 590, 820 - j * 40, 60, GOLD if j < 6 else (255, 120, 110), "€"); s("coin", T(1, "l'argent") + j * 0.08, key=("pile", j))
            d.line([(510, 820 - 6 * 40 + 20), (680, 820 - 6 * 40 + 20)], fill=RECRED, width=8)
        c = tt - T(1, "trop")
        tag(im, "VERSÉ EN TROP", 520, 340, c, CORAL, WHITE, 40, -3); s("hit", T(1, "trop"))
    elif name == "error":   # ERREUR sur la CAF, puis Yanis secoue la tête
        d = night(im, tt, 6, 0)
        P.building(d, 470, FLOOR + 30, 420, 400, "CAF", True)
        k = back((lt - 0.05) / 0.3)
        if k > 0.1:
            d.rounded_rectangle([470 - 170 * k, 360 - 55 * k, 470 + 170 * k, 360 + 55 * k], 16, fill=AMBER, outline=INK, width=6)
            if k > 0.6: d.text((470, 360), "ERREUR", font=font(60), fill=INK, anchor="mm")
        s("buzzer", s0); s("glitch", s0 + 0.02)
        a = tt - T(1, "vient")
        sh = 12 * math.sin(tt * 14) if a > 0 else 0
        hx, hy, r = yanis(d, 150 + sh, FLOOR + 50, 420, "dot", "flat", 0.4)
        if a > 0:
            E.cross(d, hx, hy - r - 45, 40, a / 0.3)
            tag(im, "PAS DE LUI", 200, 230, a - 0.1, WHITE, INK, 40, -3); s("pop", T(1, "vient") + 0.1)
    elif name == "call":   # il appelle (sonnerie) ; « longue attente » : l'horloge tourne, il s'endort
        d = night(im, tt, 7, 0.15)
        a = tt - T(2, "Longue")
        hx, hy, r = yanis(d, 220, FLOOR + 40, 420, "dot" if a < 0 else "line", "o" if a < 0 else "flat", 0.6)
        x0, y0, x1, y1 = P.phone(d, hx + r + 30, hy + 10, 0.32, (30, 40, 70))
        if a < 0:
            for j in range(3):
                rr = 30 + ((lt * 120 + j * 40) % 120)
                d.arc([x1 + 10 - rr, y0 + 40 - rr, x1 + 10 + rr, y0 + 40 + rr], -50, 50, fill=WHITE, width=5)
            s("ring", s0 + 0.05)
        else:
            k = back(a / 0.3)
            if k > 0.1: P.clock(d, 540, 430, int(130 * min(1.05, k)), 9 + a * 6)
            for j in range(3):
                zx = hx + 60 + j * 34; zy = hy - r - 30 - j * 40 - (a * 20) % 20
                d.text((zx, zy), "z", font=font(30 + j * 8), fill=ICE, anchor="mm")
            if int(a * 3) != int((a - 1 / 30) * 3): s("tictac", tt)
            tag(im, "LONGUE ATTENTE…", 360, 290, a, WHITE, INK, 38, 3)
        tag(im, "IL APPELLE", 360, 200, lt - 0.05, WHITE, INK, 44, -3)
    elif name == "answer":   # grand téléphone « 1 seule réponse », puis IL FAUT REMBOURSER
        d = night(im, tt, 7, 0.2)
        a = tt - T(2, "faut")
        x0, y0, x1, y1 = P.phone(d, 420, 640, 0.95, (30, 40, 70))
        d.rounded_rectangle([x0 + 20, y0 + 40, x1 - 20, y0 + 110], 16, fill=(60, 70, 110)); d.text(((x0 + x1) / 2, y0 + 75), "CAF", font=font(38), fill=WHITE, anchor="mm")
        if a < 0: d.text(((x0 + x1) / 2, (y0 + y1) / 2 + 20), "1", font=font(240), fill=WHITE, anchor="mm")
        else:
            d.rounded_rectangle([x0 + 20, y0 + 180, x1 - 20, y0 + 380], 20, fill=RECRED)
            d.text(((x0 + x1) / 2, y0 + 250), "IL FAUT", font=font(42), fill=WHITE, anchor="mm"); d.text(((x0 + x1) / 2, y0 + 310), "REMBOURSER", font=font(36), fill=WHITE, anchor="mm")
            s("buzzer", T(2, "faut")); s("slam", T(2, "faut"))
            im = pulse(im, 0.6 * max(0, 1 - a / 0.6)); d = ImageDraw.Draw(im)
        yanis(d, 130, FLOOR + 60, 340, "wide" if a > 0 else "dot", "o", 0.6, sweat=a > 0)
        tag(im, "UNE SEULE RÉPONSE", 360, 190, lt - 0.05, WHITE, INK, 36, -2); s("ui_tick", s0 + 0.05)
    elif name == "secret":   # « chut » autour de lui, puis les deux portes apparaissent derrière
        d = night(im, tt, 8, 0.1, "cafe")
        a = tt - T(3, "deux")
        if a > 0:
            for j in range(2):
                k = back((a - j * 0.15) / 0.3) if a - j * 0.15 > 0 else 0
                if k < 0.1: continue
                x = 200 + j * 320
                d.rounded_rectangle([x - 110 * k, 560 - 230 * k, x + 110 * k, 560 + 160 * k], 20, fill=(40, 34, 70), outline=(LIME, ICE)[j], width=8)
                d.text((x, 470), str(j + 1), font=font(int(130 * min(1, k))), fill=(LIME, ICE)[j], anchor="mm")
                s("whoosh", T(3, "deux") + j * 0.15, key=("sd", j))
        for j, (col, hair, x) in enumerate((("blue", "bob", 90), ("green", "short", 630))):
            person(d, x, FLOOR + 60, 300, col, "line", "flat", 1 if j == 0 else -1, hair, (50, 34, 30))
            if a < 0: d.text((x + (40 if j == 0 else -40), FLOOR - 290), "chut", font=font(30), fill=ICE, anchor="mm")
        yanis(d, 360, FLOOR + 60, 360, "dot" if a < 0 else "happy", "o" if a < 0 else "big", 0)
        tag(im, "PERSONNE NE LUI DIT", 360, 200, lt - 0.05, WHITE, INK, 36, -3); s("shimmer", s0 + 0.1)
        if a > 0: tag(im, "2 RECOURS", 360, 830, a, LIME, INK, 44, 3)
    elif name == "c1":   # « 1 » géant, puis tampon JE CONTESTE sur le courrier
        d = night(im, tt, 10, 0, "gallery")
        a = tt - T(4, "contester")
        k = back(lt / 0.3)
        if k > 0.1: d.text((180, 560), "1", font=font(int(380 * min(1.05, k))), fill=LIME, anchor="mm", stroke_width=10, stroke_fill=(10, 8, 16))
        courrier(d, 470, 600, 1.25)
        tag(im, "PREMIER RECOURS", 360, 180, lt - 0.05, WHITE, INK, 44, -2); s("whoosh", s0); s("hit", s0 + 0.1)
        E.slam_text(im, "JE CONTESTE", 470, 600, a, 54, LIME, -14); s("stamp", T(4, "contester")); s("slam", T(4, "contester"))
    elif name == "months":   # deux pages MOIS 1 / MOIS 2, puis le courrier (notification) lance le chrono
        d = night(im, tt, 10)
        a = tt - T(4, "après")
        for j in range(2):
            b = lt - 0.02 - j * 0.15
            if b < 0: continue
            k = back(b / 0.2); x = 230 + j * 260
            if k < 0.1: continue
            d.rounded_rectangle([x - 110 * k, 430 - 130 * k, x + 110 * k, 430 + 130 * k], 18, fill=WHITE); d.rectangle([x - 110 * k, 430 - 130 * k, x + 110 * k, 430 - 70 * k], fill=RECRED)
            if k > 0.6: d.text((x, 460), f"MOIS {j + 1}", font=font(42), fill=INK, anchor="mm")
            s("ui_tick", s0 + 0.02 + j * 0.15, key=("m", j))
        tag(im, "2 MOIS", 360, 210, lt - 0.05, AMBER, INK, 56, -3)
        if a > 0:
            k = ease(a / 0.3); courrier(d, 230, 790, 0.7 * max(0.1, k))
            P.clock(d, 500, 790, 90, 12 + a * 8)
            tag(im, "APRÈS LA NOTIFICATION", 360, 630, a, WHITE, INK, 32, 2); s("pop", T(4, "après")); s("tictac", T(4, "après") + 0.2)
    elif name == "cra":   # il écrit, puis l'enveloppe entre dans la CAF (commission)
        d = night(im, tt, 11)
        a = tt - T(4, "commission")
        P.building(d, 470, FLOOR + 30, 420, 360, "CAF", True)
        hx, hy, r = yanis(d, 150, FLOOR + 50, 380, "happy", "smile", 0.6)
        if a < 0:
            d.rounded_rectangle([hx + 40, hy + 40, hx + 230, hy + 270], 10, fill=PAPER)
            n = int(min(4, lt / 0.15)); fr = (lt / 0.15) % 1
            for j in range(n + 1): d.line([(hx + 60, hy + 80 + j * 40), (hx + 60 + 150 * (1 if j < n else fr), hy + 80 + j * 40)], fill=(60, 70, 110), width=6)
            if int(lt * 8) != int((lt - 1 / 30) * 8): s("type", tt)
            tag(im, "IL ÉCRIT", 360, 200, lt - 0.05, WHITE, INK, 40, -3)
        else:
            d.rounded_rectangle([250, 300, 690, 400], 16, fill=ICE, outline=INK, width=5)
            d.text((470, 330), "COMMISSION DE RECOURS", font=font(28), fill=INK, anchor="mm"); d.text((470, 372), "AMIABLE", font=font(32), fill=INK, anchor="mm")
            if a < 0.8: envelope(d, 220 + 250 * ease(a / 0.7), 640 - 80 * math.sin(min(1, a / 0.7) * math.pi), 0.9 * (1 - 0.6 * ease(a / 0.7)))
            s("pop", T(4, "commission")); s("whoosh", T(4, "commission") + 0.1); s("ding", T(4, "commission") + 0.9)
    elif name == "c2":   # « 2 » géant, puis la remise demandée (bulle + colonne DETTE)
        d = night(im, tt, 12, 0, "gallery")
        a = tt - T(5, "demander")
        k = back(lt / 0.3)
        if a < 0:
            if k > 0.1: d.text((360, 560), "2", font=font(int(420 * min(1.05, k))), fill=ICE, anchor="mm", stroke_width=10, stroke_fill=(10, 8, 16))
        else:
            d.text((600, 330), "2", font=font(150), fill=ICE, anchor="mm", stroke_width=6, stroke_fill=(10, 8, 16))
            yanis(d, 170, FLOOR + 40, 400, "happy", "smile", 0.6)
            big_debt(d, 500, 820, 1.0, 180, 380)
            bubble(im, "une remise, svp", 300, 290, a, 38, "left"); s("plop", T(5, "demander"))
            tag(im, "REMISE ?", 500, 520, tt - T(5, "dette"), MINT, WHITE, 40, 3); s("ding", T(5, "dette"))
        tag(im, "DEUXIÈME RECOURS", 360, 180, lt - 0.05, WHITE, INK, 44, -2); s("whoosh", s0); s("hit", s0 + 0.1)
    elif name == "law":   # le Code arrive, s'ouvre à L553-2, « C'EST PRÉVU »
        d = night(im, tt, 12, 0, "gallery")
        op = ease((tt - T(5, "sociale") - 0.1) / 0.4) if tt > T(5, "sociale") + 0.1 else 0
        kb = back((tt - T(5, "code")) / 0.35) if tt > T(5, "code") else 0
        if kb < 0.1:   # avant « code » : l'étiquette de l'article seule, en grand
            d.text((360, 560), "L553-2", font=font(int(130 * min(1, back(lt / 0.3) + 0.01))), fill=ICE, anchor="mm", stroke_width=6, stroke_fill=(10, 8, 16))
        else: book(d, 360, 580, 1.6 * min(1.08, kb), "CODE DE LA|SÉCURITÉ|SOCIALE", "L553-2", op); s("whoosh", T(5, "code"))
        if op > 0: s("swoosh", T(5, "sociale") + 0.1); s("shimmer", T(5, "sociale") + 0.2)
        tag(im, "ARTICLE L553-2", 360, 200, lt - 0.05, ICE, INK, 44, -3); s("sting", s0 + 0.05)
        tag(im, "C'EST PRÉVU", 360, 920, tt - T(5, "prévoit"), LIME, INK, 46, 3); s("ding", T(5, "prévoit"))
    elif name == "reduce":   # la colonne baisse (réduite), puis la gomme efface le reste
        d = night(im, tt, 13)
        b = tt - T(5, "effacée")
        f = 1 - 0.55 * ease((lt - 0.1) / 0.5)
        if b > 0: f = 0.45 * (1 - ease(b / 0.6))
        big_debt(d, 420, 840, f)
        yanis(d, 130, FLOOR + 60, 320, "wide" if b < 0 else "happy", "big", 0.6)
        tag(im, "RÉDUITE", 420, 200, lt - 0.05, AMBER, INK, 52, -3); s("slide_down", s0 + 0.1)
        if tt > T(5, "même") - 0.05:
            ex, ey = 420 + 40 * math.sin(tt * 18), 840 - 560 * f - 40
            d.rounded_rectangle([ex - 110, ey - 45, ex + 110, ey + 45], 18, fill=(255, 150, 180)); d.rectangle([ex - 110, ey - 45, ex - 40, ey + 45], fill=(80, 120, 200))
        if b > 0: tag(im, "OU MÊME EFFACÉE", 420, 290, b, MINT, WHITE, 44, 3); s("scratch", T(5, "effacée")); s("sparkle", T(5, "effacée") + 0.3)
    elif name == "fraud":   # SAUF ; fraudeur barré ; puis formulaire FAUX barré à côté
        d = night(im, tt, 14, 0.2)
        a1 = tt - T(6, "fraude"); a2 = tt - T(6, "fausse")
        if a1 > -0.3:
            hx, hy, r = person(d, 190, FLOOR + 40, 400, (60, 60, 70), "dot", "flat", 0.4, "short", (20, 20, 24))
            d.rectangle([hx - r, hy - r * 0.35, hx + r, hy + r * 0.05], fill=(20, 20, 24))
            d.ellipse([hx - r * 0.55, hy - r * 0.25, hx - r * 0.15, hy - r * 0.05], fill=WHITE); d.ellipse([hx + r * 0.15, hy - r * 0.25, hx + r * 0.55, hy - r * 0.05], fill=WHITE)
        if a1 > 0:
            tag(im, "FRAUDE", 190, 340, a1, (255, 120, 120), INK, 40, -3); s("buzzer", T(6, "fraude"))
            E.cross(d, 190, FLOOR - 200, 150, (a1 - 0.15) / 0.3)
        if a2 > 0:
            k = back(a2 / 0.3)
            if k > 0.1: doc(d, 520, 620, 0.62 * min(1.05, k), "DÉCLARATION", (120, 120, 140))
            E.slam_text(im, "FAUX", 520, 640, a2 - 0.1, 64, RECRED, -10); s("stamp", T(6, "fausse") + 0.1)
            d = ImageDraw.Draw(im); E.cross(d, 520, 620, 150, (a2 - 0.35) / 0.3)
            tag(im, "FAUSSE DÉCLARATION", 520, 340, a2, (255, 120, 120), INK, 28, 3)
        E.slam_text(im, "SAUF", 360, 190, lt - 0.02, 92, AMBER, -4); s("slam", s0)
    elif name == "prove":   # il lève la main (demander), puis le dossier PREUVES se coche
        d = night(im, tt, 14)
        a = tt - T(6, "prouver")
        hx, hy, r = yanis(d, 170, FLOOR + 40, 420, "happy", "big", 0.6)
        if a < 0: hand(d, hx + r * 2.0, hy + r * 0.2 - 20 * abs(math.sin(tt * 8)), 0.8)
        bubble(im, "je demande !", 340, 290, lt - 0.05, 40, "left"); s("plop", s0 + 0.05)
        if a > 0:
            k = back(a / 0.3); d = ImageDraw.Draw(im)
            if k > 0.1:
                d.rounded_rectangle([340, 640 - 220 * k, 680, 640 + 220 * k], 20, fill=(240, 200, 110)); d.rectangle([340, 640 - 220 * k, 500, 640 - 185 * k], fill=(220, 180, 90))
                if k > 0.6:
                    d.text((510, 520), "PREUVES", font=font(54), fill=INK, anchor="mm")
                    for j in range(3): P.checkbox(d, 410, 610 + j * 80, 26, (a - 0.2 - j * 0.15) / 0.2); d.line([(460, 610 + j * 80), (640, 610 + j * 80)], fill=(160, 120, 60), width=9)
            s("stamp", T(6, "prouver")); s("ding", T(6, "prouver") + 0.3)
            tag(im, "ET LE PROUVER", 510, 900, a, LIME, INK, 38, 3)
    elif name == "proofs":   # chaque justificatif arrive en grand sur son mot, puis tombe dans l'enveloppe
        d = night(im, tt, 16)
        envelope(d, 360, 820, 1.8)
        for j, (w, title, col, icon) in enumerate((("fiches", "FICHE DE PAIE", MINT, "euro"), ("loyer", "LOYER", GOLD, "house"), ("factures", "FACTURE", CORAL, "bolt"))):
            a = tt - T(8, w)
            nxt = T(8, ("loyer", "factures", "Et")[j]) - T(8, w) if j < 2 else 0.5
            if a < 0: continue
            fall = ease((a - nxt + 0.15) / 0.3) if a > nxt - 0.15 else 0
            if fall >= 1: continue
            x = 360 + 420 * (1 - ease(a / 0.2))
            doc(d, x, 500 + 320 * fall, 0.95 * (1 - 0.5 * fall), title, col, icon)
            s("swoosh", T(8, w), key=("pd", j)); s("plop", T(8, w) + nxt, key=("pf", j))
        tag(im, "SES JUSTIFICATIFS", 360, 160, lt - 0.05, WHITE, INK, 40, -2); s("pop", s0 + 0.05)
    elif name == "send":   # guichet de la poste, tampon RECOMMANDÉ sur la grande enveloppe
        d = night(im, tt, 16, 0, "bricks")
        d.rectangle([380, FLOOR - 150, W, FLOOR + 60], fill=(200, 160, 60)); d.rectangle([380, FLOOR - 170, W, FLOOR - 150], fill=(230, 190, 80))
        d.rectangle([400, 300, 700, 360], fill=(230, 190, 80)); d.text((550, 330), "LA POSTE", font=font(30), fill=INK, anchor="mm")
        person(d, 590, FLOOR - 150, 240, (60, 110, 200), "dot", "smile", -0.6, "bob", (40, 30, 30))
        yanis(d, 150, FLOOR + 50, 340, "happy", "smile", 0.6)
        a = tt - T(8, "recommandé")
        envelope(d, 360, 560, 1.4)
        if a > 0: E.slam_text(im, "RECOMMANDÉ", 360, 600, a, 48, RECRED, -8); s("stamp", T(8, "recommandé")); s("ding", T(8, "recommandé") + 0.3)
        tag(im, "IL L'ENVOIE", 360, 200, lt - 0.05, WHITE, INK, 40, -3); s("pop", s0 + 0.05)
    elif name == "result":   # RÉSULTAT, colonne pleine, puis elle fond et Yanis saute
        d = night(im, tt, 17)
        a = tt - T(9, "réduite")
        f = 1 - 0.6 * ease(a / 0.5) if a > 0 else 1
        big_debt(d, 470, 860, f, 200, 460)
        jump = 70 * abs(math.sin(min(1, a / 0.5) * math.pi)) if a > 0 else 0
        yanis(d, 170, FLOOR + 40 - jump, 400, "happy" if a > 0 else "dot", "big" if a > 0 else "flat", 0.6)
        E.slam_text(im, "RÉSULTAT", 360, 200, lt - 0.02, 86, LIME, -4); s("slam", s0)
        if a > 0:
            tag(im, "DETTE RÉDUITE", 470, 300, a, MINT, WHITE, 44, 3); s("ding", T(9, "réduite")); s("slide_down", T(9, "réduite")); s("boing", T(9, "réduite") + 0.1)
            d = ImageDraw.Draw(im); E.confetti(d, a * 0.8, 21, 360, 260)
    elif name == "rest":   # le reste entouré, puis il le verse pièce par pièce dans la tirelire
        d = night(im, tt, 17)
        b = tt - T(9, "rembourse")
        big_debt(d, 200, 860, 0.4 * (1 - 0.8 * ease(b / 1.4)) if b > 0 else 0.4, 170, 460, label="LE RESTE")
        E.piggy(d, 500, 720, 1.5, "")
        if b < 0:
            k = ease(lt / 0.3); d.rounded_rectangle([200 - 110, 860 - 184 - 30, 200 + 110, 890], 30, outline=GOLD, width=int(4 + 8 * k))
        else:
            for j in range(6):
                a = b - j * 0.22
                if 0 <= a <= 0.4: E.coin(d, 200 + 300 * ease(a / 0.4), 640 - 120 * math.sin(min(1, a / 0.4) * math.pi), 30); s("coin", T(9, "rembourse") + j * 0.22 + 0.35, key=("pc", j))
        tag(im, "LE RESTE", 360, 220, lt - 0.05, WHITE, INK, 48, -3); s("pop", s0 + 0.05)
        tag(im, "PETIT À PETIT", 360, 310, tt - T(9, "petit"), GOLD, INK, 44, 3)
    elif name == "share":   # le doigt appuie sur ENVOYER, le message vole vers l'amie qui tient son courrier
        d = night(im, tt, 18, 0, "bricks")
        x0, y0, x1, y1 = P.phone(d, 220, 600, 0.75, (40, 60, 90))
        d.rounded_rectangle([x0 + 14, y0 + 40, x1 - 14, y0 + 110], 16, fill=LIME); d.text(((x0 + x1) / 2, y0 + 75), "regarde ça", font=font(26), fill=INK, anchor="mm")
        pressed = lt > 0.35
        d.rounded_rectangle([x0 + 30, y1 - 110, x1 - 30, y1 - 40], 30, fill=(120, 120, 130) if pressed else CAFB)
        d.text(((x0 + x1) / 2, y1 - 75), "ENVOYÉ" if pressed else "ENVOYER", font=font(26), fill=WHITE, anchor="mm")
        d.ellipse([(x0 + x1) / 2 + 10, y1 - 95 - (0 if pressed else 25), (x0 + x1) / 2 + 70, y1 - 35 - (0 if pressed else 25)], fill=SKIN)
        if pressed: s("click", s0 + 0.35)
        a = tt - T(10, "quelqu'un")
        if a > 0:
            hx, hy, r = person(d, 560, FLOOR + 60, 380, "pink", "wide", "o", -0.6, "long", (60, 40, 30))
            courrier(d, 560, hy + r * 1.9, 0.5)
            if a < 0.6:
                px = 330 + 200 * ease(a / 0.6); py = 450 - 120 * math.sin(min(1, a / 0.6) * math.pi)
                d.polygon([(px - 30, py + 10), (px + 30, py - 14), (px - 8, py + 24)], fill=WHITE); s("swoosh", T(10, "quelqu'un"))
            else: d.ellipse([hx + r * 0.5, hy - r * 1.6, hx + r * 0.5 + 60, hy - r * 1.6 + 60], fill=RECRED); s("ding", T(10, "quelqu'un") + 0.6)
        E.slam_text(im, "ENVOIE ÇA", 360, 170, lt - 0.02, 76, LIME, -4); s("slam", s0)
    elif name == "ask":   # il pointe le spectateur, puis les deux portes « ? » apparaissent
        d = night(im, tt, 18, 0, "bricks")
        a = tt - T(10, "connaissais")
        if a > 0:
            for j in range(2):
                k = back((a - j * 0.12) / 0.3) if a - j * 0.12 > 0 else 0
                if k < 0.1: continue
                x = 130 + j * 460
                d.rounded_rectangle([x - 90 * k, 560 - 220 * k, x + 90 * k, 560 + 180 * k], 18, fill=(40, 34, 70), outline=(LIME, ICE)[j], width=8)
                d.text((x, 520), str(j + 1), font=font(int(110 * min(1, k))), fill=(LIME, ICE)[j], anchor="mm")
                d.text((x, 300 - 8 * math.sin(tt * 6 + j)), "?", font=font(int(80 * min(1, k))), fill=WHITE, anchor="mm")
                s("whoosh", T(10, "connaissais") + j * 0.12, key=("kd", j))
        hx, hy, r = yanis(d, 360, FLOOR + 40, 480, "dot", "big", 0)
        k = back(lt / 0.25)
        if k > 0.1 and a < 0: d.ellipse([hx - 45 * k, hy + r * 1.1 - 45 * k, hx + 45 * k, hy + r * 1.1 + 45 * k], fill=SKIN)
        E.slam_text(im, "ET TOI ?", 360, 180, lt - 0.02, 86, LIME, -3); s("slam", s0)
        if a > 0: tag(im, "TU CONNAISSAIS ?", 360, 290, a, WHITE, INK, 38, 3)
    elif name == "comment":   # bulle commentaire, puis bouton S'ABONNER → ABONNÉ
        d = night(im, tt, 18, 0, "bricks")
        yanis(d, 160, FLOOR + 40, 380, "happy", "big", 0.6, bob=4 * abs(math.sin(tt * 8)))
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
            d = ImageDraw.Draw(im); E.hearts(d, 620, 640, a, 4, 2); E.confetti(d, a, 11, 360, 120)
    elif name == "loop":   # retour sur l'image du hook ; TA LETTRE se pose sur le courrier
        d = night(im, tt, 1, 0.35)
        courrier(d, 420, 640, 1.75)
        a = tt - T(10, "toujours")
        yanis(d, 130, FLOOR + 60, 360, "happy" if a > 0 else "dot", "big" if a > 0 else "flat", 0.7)
        if a > 0: k = ease(a / 0.35); envelope(d, 420 + 400 * (1 - k), 680, 1.9, "TA LETTRE"); s("whoosh", T(10, "toujours"))
        E.slam_text(im, "UN COURRIER DE LA CAF", 360, 170, lt - 0.02, 46, WHITE, -3); s("slam", s0); s("riser", s0)
        b = tt - T(10, "dernier")
        E.slam_text(im, "PAS LE DERNIER MOT", 360, 260, b, 52, LIME, -2); s("stamp", T(10, "dernier")); s("cine_hit", T(10, "dernier"))
    else:
        return scene_v3(V, name, im, lt, dur, tt, s0)
    return im

# ---------- v5 « mature » : personnages adultes, palette sobre, étalonnage cinéma ----------
from PIL import ImageEnhance
# palette sobre (remplace les couleurs vives)
LIME, CORAL, GOLD, AMBER, MINT, RECRED, ICE, VIOLET = (170, 205, 160), (206, 98, 86), (220, 186, 120), (222, 172, 98), (104, 170, 152), (190, 56, 56), (178, 198, 218), (110, 96, 150)
CAFB = (52, 92, 150); INK = (22, 22, 28)
SKINS = {"orange": (196, 140, 104), "pink": (232, 190, 160), "blue": (150, 104, 76), "green": (226, 180, 140)}
SUITS = {"orange": (58, 74, 96), "pink": (120, 70, 80), "blue": (54, 64, 84), "green": (70, 86, 74)}

def adult(d, x, feet, h=300, col="blue", eyes="dot", mouth="smile", look=0.0, hair=None, hair_col=(40, 30, 26),
          glasses=False, sweat=False, tilt=0.0, bob=0.0, dark=False):
    """Personnage adulte : tête proportionnée, veste, chemise, pantalon. Retourne (hx, hy, r) comme person()."""
    key = col if isinstance(col, str) else None
    skin = SKINS.get(key, (214, 166, 128)); suit = SUITS.get(key, tuple(int(v * 0.55) for v in col) if not isinstance(col, str) else (60, 64, 80))
    H_ = h * 1.5; feet = feet + h * 0.32   # cadrage plus serré : plus grand, les pieds descendent vers le bas de l'image
    NOW = E.NOW; ph = (x * 0.013) % 6.283
    bob += -1.5 * math.sin(NOW * 2.0 + ph)
    if eyes in ("dot", "wide", "happy") and (NOW + ph) % 4.1 < 0.12: eyes = "line"
    r = H_ * 0.082
    hip = feet - H_ * 0.46 + bob; sh = feet - H_ * 0.80 + bob
    hx = x + tilt * 0.3 + look * 4; hy = sh - r * 1.25
    sw = H_ * 0.13
    trous = (34, 34, 42)
    for sgn in (-1, 1):   # jambes + chaussures
        d.rounded_rectangle([x + sgn * sw * 0.45 - sw * 0.24, hip - 10, x + sgn * sw * 0.45 + sw * 0.24, feet - 6], int(sw * 0.12), fill=trous)
        d.rounded_rectangle([x + sgn * sw * 0.45 - sw * 0.30 + sgn * 6, feet - 16, x + sgn * sw * 0.45 + sw * 0.30 + sgn * 6, feet + 2], 8, fill=(18, 16, 20))
    # bras
    for sgn in (-1, 1):
        ax = x + sgn * (sw + sw * 0.12)
        d.rounded_rectangle([ax - sw * 0.17, sh + 8, ax + sw * 0.17, hip + H_ * 0.07], int(sw * 0.15), fill=tuple(int(v * 0.85) for v in suit))
        d.ellipse([ax - sw * 0.16, hip + H_ * 0.05, ax + sw * 0.16, hip + H_ * 0.05 + sw * 0.32], fill=skin)
    if hair == "long": d.rounded_rectangle([hx - r * 1.12, hy - r * 0.9, hx + r * 1.12, hy + r * 1.9], int(r * 0.6), fill=hair_col)
    # torse : veste, chemise en V
    d.rounded_rectangle([x - sw, sh, x + sw, hip + H_ * 0.04], int(sw * 0.35), fill=suit)
    d.polygon([(x - sw * 0.32, sh), (x + sw * 0.32, sh), (x, sh + H_ * 0.13)], fill=(236, 232, 224))
    d.line([(x - sw * 0.32, sh), (x - sw * 0.05, sh + H_ * 0.2)], fill=tuple(int(v * 0.7) for v in suit), width=3)
    d.line([(x + sw * 0.32, sh), (x + sw * 0.05, sh + H_ * 0.2)], fill=tuple(int(v * 0.7) for v in suit), width=3)
    # cou + tête (légèrement ovale)
    d.rectangle([hx - r * 0.38, hy + r * 0.6, hx + r * 0.38, sh + 4], fill=tuple(int(v * 0.88) for v in skin))
    d.ellipse([hx - r * 0.86, hy - r, hx + r * 0.86, hy + r * 1.05], fill=skin)
    for sgn in (-1, 1): d.ellipse([hx + sgn * r * 0.86 - r * 0.14, hy - r * 0.05, hx + sgn * r * 0.86 + r * 0.14, hy + r * 0.3], fill=tuple(int(v * 0.92) for v in skin))
    if hair in ("short", "bob", "long", "tuft"):
        d.chord([hx - r * 0.92, hy - r * 1.12, hx + r * 0.92, hy + r * 0.25], 180, 360, fill=hair_col)
        if hair == "bob":
            for sgn in (-1, 1): d.rounded_rectangle([hx + sgn * r * 0.9 - r * 0.22, hy - r * 0.45, hx + sgn * r * 0.9 + r * 0.22, hy + r * 0.75], 8, fill=hair_col)
    ex, ey = r * 0.36, hy + r * 0.05; es = r * 0.09; lx = look * r * 0.1
    ink = (30, 24, 24)
    brow = {"wide": -0.22, "happy": -0.05, "line": 0.0}.get(eyes, 0.0)
    for sgn in (-1, 1):
        cx = hx + sgn * ex + lx
        # sourcils (fins, inclinés selon l'émotion)
        by = ey - r * 0.28 + brow * r
        inner = r * (0.06 if eyes == "wide" else -0.02)
        d.line([(cx - sgn * es * 2.2, by + inner), (cx + sgn * es * 2.2, by - inner * 0.5)], fill=hair_col if hair else ink, width=max(3, int(r * 0.09)))
        if glasses: pass
        if eyes in ("dot", None, "heart"):
            d.ellipse([cx - es * 1.5, ey - es * 0.85, cx + es * 1.5, ey + es * 0.85], fill=(248, 246, 240)); d.ellipse([cx - es * 0.75 + lx * 0.3, ey - es * 0.8, cx + es * 0.75 + lx * 0.3, ey + es * 0.8], fill=ink)
        elif eyes == "wide":
            d.ellipse([cx - es * 1.6, ey - es * 1.15, cx + es * 1.6, ey + es * 1.15], fill=(248, 246, 240)); d.ellipse([cx - es * 0.7, ey - es * 0.7, cx + es * 0.7, ey + es * 0.7], fill=ink)
        elif eyes == "happy": d.arc([cx - es * 1.5, ey - es * 0.9, cx + es * 1.5, ey + es * 1.1], 200, 340, fill=ink, width=max(3, int(es * 0.6)))
        else: d.line([(cx - es * 1.4, ey + 2), (cx + es * 1.4, ey + 2)], fill=ink, width=max(3, int(es * 0.5)))
    d.line([(hx + lx, ey + r * 0.05), (hx + lx - r * 0.08, ey + r * 0.35), (hx + lx + r * 0.04, ey + r * 0.38)], fill=tuple(int(v * 0.75) for v in skin), width=max(2, int(r * 0.06)))   # nez
    my = hy + r * 0.62
    lip = (120, 60, 56)
    if mouth == "smile": d.arc([hx - r * 0.26, my - r * 0.14, hx + r * 0.26, my + r * 0.12], 20, 160, fill=lip, width=max(3, int(r * 0.07)))
    elif mouth == "big": d.chord([hx - r * 0.28, my - r * 0.08, hx + r * 0.28, my + r * 0.2], 0, 180, fill=(90, 30, 34)); d.line([(hx - r * 0.22, my - r * 0.02), (hx + r * 0.22, my - r * 0.02)], fill=WHITE, width=max(2, int(r * 0.05)))
    elif mouth == "o": d.ellipse([hx - r * 0.09, my - r * 0.06, hx + r * 0.09, my + r * 0.12], fill=(90, 30, 34))
    elif mouth == "smirk": d.arc([hx - r * 0.05, my - r * 0.16, hx + r * 0.28, my + r * 0.08], 20, 120, fill=lip, width=max(3, int(r * 0.07)))
    else: d.line([(hx - r * 0.18, my), (hx + r * 0.18, my)], fill=lip, width=max(3, int(r * 0.07)))
    if glasses:
        for sgn in (-1, 1): d.rounded_rectangle([hx + sgn * ex - r * 0.24, ey - r * 0.15, hx + sgn * ex + r * 0.24, ey + r * 0.15], int(r * 0.06), outline=(20, 20, 24), width=max(2, int(r * 0.05)))
        d.line([(hx - ex + r * 0.24, ey), (hx + ex - r * 0.24, ey)], fill=(20, 20, 24), width=max(2, int(r * 0.05)))
    if sweat:
        sx, sy = hx + r * 0.75, hy - r * 0.3
        d.polygon([(sx, sy - r * 0.2), (sx - r * 0.08, sy), (sx + r * 0.08, sy)], fill=(170, 200, 230)); d.ellipse([sx - r * 0.08, sy - r * 0.06, sx + r * 0.08, sy + r * 0.1], fill=(170, 200, 230))
    return hx, hy, r

person = adult
E.LIME = (214, 190, 130)   # mots-clés des sous-titres : or doux au lieu du vert fluo
E.confetti = lambda *a, **k: None   # plus de confettis ni de cœurs (allure adulte)
E.hearts = lambda *a, **k: None
_VIG = Image.new("L", (W, H), 170); _qv = ImageDraw.Draw(_VIG)
for _j in range(40): _qv.ellipse([-260 + _j * 9, -200 + _j * 12, W + 260 - _j * 9, H + 200 - _j * 12], fill=int(170 * (1 - _j / 40) ** 1.6))
_SHADOW = Image.new("RGB", (W, H), (8, 8, 14))
def grade(im):   # étalonnage : couleurs désaturées, contraste doux, vignettage
    im = ImageEnhance.Color(im).enhance(0.72)
    im = ImageEnhance.Contrast(im).enhance(1.06)
    return Image.composite(_SHADOW, im, _VIG.point(lambda v: int(v * 0.55)))
_scene_v4 = scene
def scene(V, name, im, lt, dur, tt, s0):
    return grade(_scene_v4(V, name, im, lt, dur, tt, s0))

V = RB.Video("audio_X13", PLAN_DEF, KEYW, scene, hold=HOLD, bpm=88)
V.recut = False   # v4 : pas de recadrage automatique (moins de coupes)
if __name__ == "__main__":
    V.render(sys.argv[1])
