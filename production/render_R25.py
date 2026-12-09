"""EXPLIQUÉ n° 25, format SÉRIE : « Trop-perçu de la CAF : regarde la date » (09/12/2026).
Histoire inventée (Karim, une conseillère). 13 répliques ElevenLabs (audio_X29, 1 094 crédits validés) :
Karim = Solan, conseillère = Paula M, MR SECK = Kev.
Sources (légende seulement) : CSS L553-1 ; CCH L823-9 ; CASF L262-45 ; CSS L845-3 ; CE 29/11/2022 n° 450275.
Style : D-016 à D-020 (lumineux, hook « flash », ambiance maison / plateau téléphonique, voix de la conseillère filtrée téléphone).
Usage : python3 render_R25.py SORTIE.mp4
"""
import math, sys, random
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
from render_R14 import *
import render_R09 as R9
import light_kit as LK

R9.SUITS["karim"] = (70, 96, 120); R9.SKINS["karim"] = (176, 122, 88)
R9.SUITS["cons"] = (120, 84, 110); R9.SKINS["cons"] = (226, 186, 152)

SPK = ["vo", "karim", "cons", "karim", "cons", "karim", "cons", "vo", "vo", "vo", "vo", "karim", "vo"]
NAME = {"karim": "KARIM", "cons": "CONSEILLÈRE CAF", "vo": "MR SECK"}
NCOL = {"karim": (110, 150, 200), "cons": (200, 150, 190), "vo": (214, 190, 130)}

KEYW = {"caf", "trop-perçu", "trois", "date.", "courrier", "deux", "mille", "cent", "euros.", "logement.", "quand,", "exactement", "janvier",
        "juin", "2023.", "ans.", "justes,", "caché.", "écrit,", "réflexe.", "général", "versement.", "fraude", "fausse", "cinq", "découverte.",
        "dépassé,", "conteste", "commission", "amiable,", "mois", "remise", "difficile.", "recommandé.", "réponse.", "envoie", "dates",
        "commentaire,", "abonne-toi."}
HOLD = {k: 0.12 for k in range(13)}; HOLD.update({0: 0.25, 6: 0.35, 10: 0.25, 11: 0.3})

PLAN_DEF = [(0, None, 1, "hook"), (0, "Avant", 1, "date"),
            (1, None, 1, "hello"), (1, "J'ai", 1, "amount"),
            (2, None, 1, "apl"),
            (3, None, 1, "when"),
            (4, None, 1, "months"),
            (5, None, 1, "twoyears"), (5, "Et", 1, "honest"),
            (6, None, 1, "ok"), (6, "Faites", 1, "write"),
            (7, None, 1, "reflex"), (7, "Pour", 1, "rule"),
            (8, None, 1, "fraud"),
            (9, None, 1, "contest"),
            (10, None, 1, "remise"),
            (11, None, 1, "sent"), (11, "Maintenant", 1, "wait"),
            (12, None, 1, "share"), (12, "toi,", 1, "askyou"), (12, "Dis-le", 1, "comment"), (12, "abonne", 1, "loop")]

def talk(V, tt, k, rest):
    lt = tt - V.STARTS[k]
    for _, a, b in V.CLIPS[k]["words"]:
        if a - 0.02 <= lt <= b + 0.02: return ("o", "big", "flat", "o")[int(tt * 11) % 4]
    return rest

def karim(d, x, feet, h=440, eyes="dot", mouth="flat", look=0.0, phone=True):
    hx, hy, r = person(d, x, feet, h, "karim", eyes, mouth, look, "short", (24, 18, 16))
    if phone:
        d.rounded_rectangle([hx + r * 0.7, hy - r * 0.5, hx + r * 1.05, hy + r * 0.45], 6, fill=(30, 34, 44))
        d.ellipse([hx + r * 0.95, hy + r * 0.3, hx + r * 1.35, hy + r * 0.7], fill=R9.SKINS["karim"])
    return hx, hy, r
def cons(d, x, feet, h=440, eyes="dot", mouth="smile", look=0.0):
    hx, hy, r = person(d, x, feet, h, "cons", eyes, mouth, look, "bob", (110, 60, 40), glasses=True)
    d.arc([hx - r * 1.05, hy - r * 1.3, hx + r * 1.05, hy + r * 0.6], 190, 350, fill=(40, 40, 48), width=max(4, int(r * 0.12)))
    for sgn in (-1, 1): d.rounded_rectangle([hx + sgn * r * 0.95 - r * 0.2, hy - r * 0.2, hx + sgn * r * 0.95 + r * 0.2, hy + r * 0.35], 6, fill=(40, 40, 48))
    d.line([(hx - r * 0.95, hy + r * 0.25), (hx - r * 0.5, hy + r * 0.85)], fill=(40, 40, 48), width=max(3, int(r * 0.07)))
    d.ellipse([hx - r * 0.58, hy + r * 0.77, hx - r * 0.38, hy + r * 0.97], fill=(40, 40, 48))
    return hx, hy, r

# ---------- décors clairs ----------
def flat(im, tt, dim=0.0):   # séjour de Karim, journée
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, FLOOR + 40], fill=(226, 214, 198)); d.rectangle([0, FLOOR + 40, W, H], fill=(178, 150, 124))
    for j in range(0, W, 70): d.line([(j, FLOOR + 40), (j - 50, H)], fill=(162, 136, 112), width=3)
    d.rectangle([440, 140, 670, 380], fill=(200, 224, 242), outline=(244, 240, 232), width=10); d.line([(555, 140), (555, 380)], fill=(244, 240, 232), width=6)
    d.rectangle([60, 180, 220, 300], fill=(240, 236, 226), outline=(170, 140, 110), width=6); d.polygon([(80, 290), (140, 220), (200, 290)], fill=(120, 170, 190))
    d.rounded_rectangle([30, 600, 120, 700], 10, fill=(196, 120, 90)); d.ellipse([20, 520, 130, 620], fill=(110, 160, 100))
    g = E.glow_layer(lambda q: q.rectangle([440, 140, 670, 380], fill=(255, 255, 255, 90)), 40); im.paste(g, (0, 0), g)
    if dim: im.paste(Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), dim * 0.3))
    return ImageDraw.Draw(im)

def plateau(im, tt, dim=0.0):   # plateau téléphonique clair (pas de logo réel)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, FLOOR + 40], fill=(220, 228, 234)); d.rectangle([0, FLOOR + 40, W, H], fill=(160, 166, 174))
    d.rectangle([380, 120, 690, 420], fill=(198, 222, 240)); d.rectangle([380, 120, 690, 420], outline=(160, 170, 182), width=10)
    for j in range(3): d.rounded_rectangle([40 + j * 110, 300, 130 + j * 110, 330], 6, fill=(190, 200, 210))
    g = E.glow_layer(lambda q: q.rectangle([380, 120, 690, 420], fill=(255, 255, 255, 80)), 40); im.paste(g, (0, 0), g)
    if dim: im.paste(Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), dim * 0.3))
    return ImageDraw.Draw(im)

def desk(d, y=800):
    d.rounded_rectangle([0, y, W, y + 36], 10, fill=(236, 232, 224)); d.rectangle([0, y + 30, W, H], fill=(200, 194, 184))
    d.rounded_rectangle([430, y - 200, 650, y - 50], 10, fill=(44, 48, 60)); d.rectangle([525, y - 50, 555, y], fill=(130, 136, 146))
    d.rounded_rectangle([442, y - 188, 638, y - 62], 6, fill=(222, 236, 248))
    for j in range(3): d.rounded_rectangle([458, y - 170 + j * 32, 600 - j * 30, y - 152 + j * 32], 4, fill=(150, 180, 210))
    d.rounded_rectangle([120, y - 14, 340, y + 4], 4, fill=(60, 64, 76))

def letter(d, x, y, k, amount=None, circle=0.0, title="TROP-PERÇU"):
    if k <= 0: return
    w, h = 230 * k, 300 * k
    d.rounded_rectangle([x - w + 8, y - h + 10, x + w + 8, y + h + 10], 14, fill=(170, 170, 176))
    d.rounded_rectangle([x - w, y - h, x + w, y + h], 14, fill=PAPER)
    if k > 0.5:
        d.text((x - w + 30, y - h + 40 * k), "AIDE AU LOGEMENT", font=font(int(20 * k)), fill=(110, 116, 130), anchor="lm")
        d.text((x, y - h + 100 * k), title, font=font(int(44 * k)), fill=RECRED, anchor="mm")
        d.text((x, y - 40 * k), "PÉRIODE : 01/2023 - 06/2023", font=font(int(24 * k)), fill=INK, anchor="mm")
        if circle > 0:
            r = 210 * k
            d.arc([x - r, y - 40 * k - 34 * k, x + r, y - 40 * k + 34 * k], -90, -90 + 360 * min(1, circle), fill=RECRED, width=6)
        for j in range(3): d.line([(x - w + 30, y + (40 + j * 40) * k), (x + w - 50 - 30 * (j % 2), y + (40 + j * 40) * k)], fill=(200, 204, 214), width=6)
        if amount: d.text((x, y + 210 * k), amount, font=font(int(56 * k)), fill=INK, anchor="mm")

def calendar(d, x, y, s, top, big, col=RECRED):
    d.rounded_rectangle([x - 90 * s, y - 90 * s, x + 90 * s, y + 90 * s], int(14 * s), fill=WHITE, outline=(170, 176, 186), width=3)
    d.rounded_rectangle([x - 90 * s, y - 90 * s, x + 90 * s, y - 40 * s], int(14 * s), fill=col)
    d.text((x, y - 65 * s), top, font=font(int(24 * s)), fill=WHITE, anchor="mm")
    d.text((x, y + 25 * s), big, font=font(int(48 * s)), fill=INK, anchor="mm")

def hourglass(d, x, y, s, k):
    d.rectangle([x - 70 * s, y - 130 * s, x + 70 * s, y - 116 * s], fill=(150, 110, 70)); d.rectangle([x - 70 * s, y + 116 * s, x + 70 * s, y + 130 * s], fill=(150, 110, 70))
    d.polygon([(x - 56 * s, y - 116 * s), (x + 56 * s, y - 116 * s), (x + 8 * s, y), (x + 56 * s, y + 116 * s), (x - 56 * s, y + 116 * s), (x - 8 * s, y)], fill=(230, 240, 248), outline=(150, 160, 176))
    top = 1 - k
    d.polygon([(x - 56 * s * top, y - 116 * s * top + 0), (x + 56 * s * top, y - 116 * s * top), (x, y)], fill=(230, 190, 110))
    d.polygon([(x - 56 * s, y + 116 * s), (x + 56 * s, y + 116 * s), (x + 56 * s * (1 - k * 0.6), y + 116 * s - 90 * s * k), (x - 56 * s * (1 - k * 0.6), y + 116 * s - 90 * s * k)], fill=(230, 190, 110))

def big_num(im, txt, x, y, a, size=110, col=GOLD):
    if a < 0: return
    d = ImageDraw.Draw(im); k = back(a / 0.25) if a < 0.25 else 1.0
    if k > 0.1: d.text((x + 5, y + 7), txt, font=font(int(size * k)), fill=(0, 0, 0), anchor="mm"); d.text((x, y), txt, font=font(int(size * k)), fill=col, anchor="mm", stroke_width=5, stroke_fill=(12, 10, 16))

def K(V, tt, k, d, x=360, h=470, eyes="dot", mouth="flat", look=0.0, phone=True):
    return karim(d, x, FLOOR + 170, h, eyes, talk(V, tt, k, mouth) if SPK[k] == "karim" else mouth, look, phone)
def C(V, tt, k, d, x=230, h=450, eyes="dot", mouth="smile", look=0.3):
    return cons(d, x, FLOOR + 150, h, eyes, talk(V, tt, k, mouth) if SPK[k] == "cons" else mouth, look)

def scene_raw(V, name, im, lt, dur, tt, s0):
    s, T = V.sfx, V.T
    d = ImageDraw.Draw(im)
    if name == "hook":   # MR SECK : « La CAF te réclame un trop-perçu d'il y a trois ans ? »
        d = flat(im, tt); V.hook_sounds()
        K(V, tt, 0, d, 560, 440, "dot", "o", -0.5, phone=False)
        letter(d, 250, 520, 0.72 * back((lt - 0.02) / 0.3)); s("paper", s0 + 0.02)
        tag(im, "IL Y A 3 ANS", 250, 150, tt - T(0, "trois"), CORAL, WHITE, 38, -3); s("ui_tick", T(0, "trois"))
    elif name == "date":   # « Avant de payer, regarde la date. »
        d = flat(im, tt, 0.1)
        letter(d, 360, 520, 0.9, None, (tt - T(0, "date.")) / 0.5); s("swoosh", T(0, "date."))
        E.slam_text(im, "REGARDE LA DATE", 360, 140, tt - T(0, "regarde"), 58, GOLD, -3); s("slam", T(0, "regarde"))
    elif name == "hello":   # Karim : « Bonjour madame. »
        d = flat(im, tt); K(V, tt, 1, d, 360, 470, "dot", "smile", 0.2); s("ring", s0 - 0.3)
    elif name == "amount":   # « J'ai reçu un courrier : vous me réclamez deux mille cent euros. »
        d = flat(im, tt); K(V, tt, 1, d, 520, 450, "dot", "flat", -0.3)
        letter(d, 220, 520, 0.6, "2 100 €"); s("paper", s0 + 0.05)
        tag(im, "2 100 €", 220, 150, tt - T(1, "mille"), WHITE, INK, 44, -3); s("coin", T(1, "mille"))
    elif name == "apl":   # Conseillère : « Oui monsieur, c'est un trop-perçu d'aide au logement. »
        d = plateau(im, tt); C(V, tt, 2, d); desk(d)
        tag(im, "AIDE AU LOGEMENT", 360, 150, tt - T(2, "logement."), MINT, WHITE, 36, -2); s("type", s0 + 0.2)
    elif name == "when":   # Karim : « Il date de quand, exactement ? »
        d = flat(im, tt); K(V, tt, 3, d, 360, 480, "dot", "flat", 0.0)
        E.slam_text(im, "DE QUAND ?", 360, 170, tt - T(3, "quand,"), 72, GOLD, -3); s("pop", T(3, "quand,"))
    elif name == "months":   # Conseillère : « De janvier à juin 2023. »
        d = plateau(im, tt); C(V, tt, 4, d, 180, 430); desk(d)
        a = tt - T(4, "janvier")
        if a > 0: calendar(d, 470, 230, 0.8 * min(1, back(a / 0.3)), "JANV.", "2023"); s("ui_tick", T(4, "janvier"))
        b = tt - T(4, "juin")
        if b > 0: calendar(d, 620, 230, 0.8 * min(1, back(b / 0.3)), "JUIN", "2023"); s("ui_tick", T(4, "juin"), key="j2")
    elif name == "twoyears":   # Karim : « Donc versé il y a plus de deux ans. »
        d = flat(im, tt, 0.1); K(V, tt, 5, d, 560, 440, "dot", "flat", -0.4)
        calendar(d, 170, 300, 0.85, "2023", "VERSÉ", (120, 124, 140))
        a = ease(max(0, min(1, (lt - 0.1) / 0.6)))
        d.line([(260, 300), (260 + 120 * a, 300)], fill=INK, width=8)
        if a > 0.95: d.polygon([(380, 286), (400, 300), (380, 314)], fill=INK)
        b = tt - T(5, "deux")
        if b > 0: calendar(d, 170, 560, 0.85 * min(1, back(b / 0.3)), "2026", "AUJ.", CAFB); s("stamp", T(5, "deux"))
        tag(im, "+ DE 2 ANS", 360, 150, b, CORAL, WHITE, 40, -3)
    elif name == "honest":   # « Et mes déclarations étaient justes, je n'ai rien caché. »
        d = flat(im, tt); K(V, tt, 5, d, 360, 470, "dot", "flat", 0.0)
        tag(im, "DÉCLARATIONS JUSTES", 360, 150, tt - T(5, "justes,"), MINT, WHITE, 34, -2); s("ding", T(5, "justes,"))
        tag(im, "RIEN CACHÉ", 360, 250, tt - T(5, "caché."), WHITE, INK, 34, 2)
    elif name == "ok":   # Conseillère : « Je comprends. »
        d = plateau(im, tt); C(V, tt, 6, d, 300, 470, "dot", "smile", 0.0); desk(d)
    elif name == "write":   # « Faites votre demande par écrit, elle sera étudiée. »
        d = plateau(im, tt); C(V, tt, 6, d, 230, 450); desk(d)
        E.slam_text(im, "PAR ÉCRIT", 360, 160, tt - T(6, "écrit,"), 70, GOLD, -3); s("slam", T(6, "écrit,"))
    elif name == "reflex":   # MR SECK : « Karim a eu le bon réflexe. »
        d = LK.stage(im, tt, 360)
        karim(d, 360, FLOOR + 170, 470, "happy", "smile", 0.0, phone=False)
        tag(im, "LE BON RÉFLEXE", 360, 160, tt - T(7, "réflexe."), MINT, WHITE, 40, -3); s("sparkle", T(7, "réflexe."))
    elif name == "rule":   # « Pour la plupart des aides de la CAF, un trop-perçu se réclame en général dans les deux ans après le versement. »
        d = LK.stage(im, tt, 360)
        hourglass(d, 360, 520, 1.4, ease(max(0, min(1, (lt - 0.1) / max(0.5, dur - 0.4)))))
        big_num(im, "2 ANS", 360, 230, tt - T(7, "deux"), 110, GOLD); s("stamp", T(7, "deux"))
        tag(im, "EN GÉNÉRAL", 360, 110, tt - T(7, "général"), WHITE, INK, 30, -2)
        tag(im, "APRÈS LE VERSEMENT", 360, 760, tt - T(7, "versement."), CAFB, WHITE, 32, 2); s("ui_tick", T(7, "versement."))
    elif name == "fraud":   # « Sauf en cas de fraude ou de fausse déclaration : là, le délai passe à cinq ans, à partir de la découverte. »
        d = LK.stage(im, tt, 360)
        tag(im, "SAUF FRAUDE", 360, 200, tt - T(8, "fraude"), CORAL, WHITE, 40, -3); s("sting", T(8, "fraude"))
        tag(im, "OU FAUSSE DÉCLARATION", 360, 300, tt - T(8, "fausse"), WHITE, INK, 32, 2)
        big_num(im, "5 ANS", 360, 520, tt - T(8, "cinq"), 120, CORAL); s("stamp", T(8, "cinq"))
        tag(im, "À PARTIR DE LA DÉCOUVERTE", 360, 720, tt - T(8, "découverte."), WHITE, INK, 28, -2)
    elif name == "contest":   # « Si le délai est dépassé, conteste par écrit, devant la commission de recours amiable, dans les deux mois après le courrier. »
        d = flat(im, tt, 0.1)
        letter(d, 360, 520, 0.85 * back((tt - T(9, "conteste")) / 0.3), None, 0, "CONTESTATION"); s("paper", T(9, "conteste"))
        tag(im, "DÉLAI DÉPASSÉ ?", 360, 130, tt - T(9, "dépassé,"), CORAL, WHITE, 36, -3)
        tag(im, "COMMISSION DE RECOURS AMIABLE", 360, 860, tt - T(9, "commission"), CAFB, WHITE, 26, 2); s("ui_tick", T(9, "commission"))
        tag(im, "2 MOIS", 590, 230, tt - T(9, "mois"), GOLD, INK, 40, 4); s("pop", T(9, "mois"))
    elif name == "remise":   # « Et si la dette est récente, tu peux toujours demander une remise si ta situation est difficile. »
        d = flat(im, tt, 0.1)
        letter(d, 360, 520, 0.8, None, 0, "DEMANDE DE REMISE")
        tag(im, "DETTE RÉCENTE ?", 360, 130, tt - T(10, "récente,"), WHITE, INK, 36, -3)
        tag(im, "SITUATION DIFFICILE", 360, 860, tt - T(10, "difficile."), MINT, WHITE, 30, 2); s("ding", T(10, "remise"))
    elif name == "sent":   # Karim : « Lettre envoyée en recommandé. »
        d = flat(im, tt); K(V, tt, 11, d, 540, 450, "dot", "smile", -0.4, phone=False)
        letter(d, 220, 560, 0.56, None, 0, "CONTESTATION")
        a = tt - T(11, "recommandé.")
        if a > 0:
            k = back(min(1, a / 0.25)); rot = Image.new("RGBA", (360, 120), (0, 0, 0, 0)); q = ImageDraw.Draw(rot)
            q.rounded_rectangle([6, 6, 354, 114], 14, outline=(200, 50, 60, 230), width=8); q.text((180, 60), "RECOMMANDÉ", font=font(40), fill=(200, 50, 60, 230), anchor="mm")
            rot = rot.rotate(12, expand=True).resize((int(rot.width * k * 0.9) or 1, int(rot.height * k * 0.9) or 1))
            im.paste(rot, (220 - rot.width // 2, 560 - rot.height // 2), rot); s("stamp", T(11, "recommandé."))
    elif name == "wait":   # « Maintenant, on attend la réponse. »
        d = flat(im, tt); K(V, tt, 11, d, 360, 470, "dot", "smile", 0.3, phone=False)
        tag(im, "ON ATTEND LA RÉPONSE", 360, 160, tt - T(11, "réponse."), WHITE, INK, 34, -2); s("tick", T(11, "réponse."))
    elif name == "share":   # MR SECK : « Envoie ça à quelqu'un qui vient de recevoir un courrier de la CAF. »
        d = flat(im, tt, 0.1)
        x0, y0, x1, y1 = P.phone(d, 220, 580, 0.7, (40, 60, 90))
        d.rounded_rectangle([x0 + 14, y0 + 40, x1 - 14, y0 + 110], 16, fill=GOLD); d.text(((x0 + x1) / 2, y0 + 75), "pour toi", font=font(26), fill=INK, anchor="mm")
        pressed = lt > 0.35
        d.rounded_rectangle([x0 + 30, y1 - 110, x1 - 30, y1 - 40], 30, fill=(120, 120, 130) if pressed else CAFB)
        d.text(((x0 + x1) / 2, y1 - 75), "ENVOYÉ" if pressed else "ENVOYER", font=font(26), fill=WHITE, anchor="mm")
        if pressed: s("click", s0 + 0.35)
        karim(d, 560, FLOOR + 170, 420, "dot", "smile", -0.5, phone=False)
        E.slam_text(im, "ENVOIE ÇA", 360, 180, lt - 0.02, 72, GOLD, -4); s("slam", s0)
    elif name == "askyou":   # « Et toi, tu regardes toujours les dates ? »
        d = LK.stage(im, tt, 360)
        letter(d, 360, 560, 0.7, None, 1.0)
        E.slam_text(im, "ET TOI ?", 360, 150, lt - 0.02, 84, GOLD, -3); s("slam", s0)
        tag(im, "TU REGARDES LES DATES ?", 360, 260, tt - T(12, "dates"), WHITE, INK, 30, 3)
    elif name == "comment":   # « Dis-le en commentaire, »
        d = flat(im, tt, 0.05)
        karim(d, 160, FLOOR + 170, 420, "happy", "smile", 0.6, phone=False)
        k = back((lt - 0.05) / 0.3)
        if k > 0.1:
            cx, cy = 490, 440
            d.rounded_rectangle([cx - 140 * k, cy - 100 * k, cx + 140 * k, cy + 80 * k], int(40 * k), fill=WHITE, outline=(150, 156, 164), width=3)
            d.polygon([(cx - 60 * k, cy + 78 * k), (cx - 100 * k, cy + 140 * k), (cx - 10 * k, cy + 78 * k)], fill=WHITE)
            for j in range(3): d.ellipse([cx - 70 + j * 70 - 15 * k, cy - 10 - 15 * k, cx - 70 + j * 70 + 15 * k, cy - 10 + 15 * k], fill=INK)
            s("plop", s0 + 0.05)
        tag(im, "DIS-LE EN COMMENTAIRE", 360, 200, lt - 0.05, GOLD, INK, 32, -2)
    else:   # loop : « et abonne-toi. » → retour au courrier du hook, la date entourée
        d = flat(im, tt)
        karim(d, 560, FLOOR + 170, 440, "dot", "smile", -0.5, phone=False)
        letter(d, 250, 560, 0.62, None, 1.0)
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

V = SerieVideo("audio_X29", PLAN_DEF, KEYW, scene, hold=HOLD, end=1.3, bpm=86)
V.recut = False
V.light = True; V.hook_style = "flash"
_HOME = {"hook", "date", "hello", "amount", "when", "twoyears", "honest", "contest", "remise", "sent", "wait", "share", "comment", "loop"}
_OFF = {"apl", "months", "ok", "write"}
V.bed = [(a, b, "home" if nm in _HOME else "bureau" if nm in _OFF else "none") for a, nm, k, b in V.PLANS]; V.bed_gain = 0.45   # D-020
V.score = [(0.0, V.TOTAL, 0.8)]; V.score_kind = "bright"; V.score_gain = 0.2
V.clip_fx = {k: "highpass=f=350,lowpass=f=3400,aecho=0.8:0.4:12:0.06" for k in (2, 4, 6)}   # voix de la conseillère au téléphone
V.clip_fx.update({k: "aecho=0.8:0.5:18|32:0.08|0.05" for k in (1, 3, 5, 11)})            # pièce de Karim
if __name__ == "__main__":
    V.render(sys.argv[1])
