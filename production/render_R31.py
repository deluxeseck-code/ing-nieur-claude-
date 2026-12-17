"""EXPLIQUÉ n° 31, format SÉRIE : « L'aîné gagne plus. Puis le petit dernier rattrape. » (17/12/2026).
Histoire inventée (Adam, l'aîné ; Noé, le petit dernier). 12 répliques enregistrées (audio_X35), 11 dans la vidéo :
la 12e (le CTA) est retirée depuis le 17/12/2026 à la demande de l'utilisateur (« Enlève le cta ») ; CTA = True la remet.
Adam = Hugo, Noé = Zak, MR SECK = Kev. Voix générées le 17/12/2026 (flow ElevenLabs lHyfnwLIQ58JOIoeoIN3, 839 crédits).
Si une voix change : supprimer audio_X35/_tight/ (cache).

Ce module donne le minutage (V), les personnages, les accessoires et les scènes plein écran montrées dans les cadres
de la maison (la télé, la photo de l'album, la fenêtre). La vidéo est montée par render_R31_maison.py (un seul lieu,
la caméra s'y promène, D-016 à D-022).

Chiffres affichés (sources en légende seulement, jamais sur l'image) :
- Norvège : le salaire baisse avec le rang de naissance (Black, Devereux et Salvanes, QJE 2005) : schéma, sans valeur ;
- États-Unis : l'avance d'études de l'aîné se retrouve dans le salaire (Kantarevic et Mechoulan, JHR 2006) ;
- États-Unis : 20 à 30 minutes de plus par jour avec un parent, à âge égal (Price, JHR 2008) ;
- Europe : hommes nés de 1935 à 1956 ; +13,7 % pour les aînés au premier emploi, écart disparu 10 ans après
  (Bertoni et Brunello, Demography 2016). Les barres « +13,7 % » sont à l'échelle ; les courbes qui se rejoignent
  sont un schéma (le trajet exact d'une année à l'autre n'est pas dessiné d'après l'étude).
Tout est dessiné par code (D-001).
"""
import sys, json, math, random
from PIL import Image, ImageDraw, ImageFilter
from render_R14 import *
import render_R09 as R9
import light_kit as LK

R9.SUITS["adam"] = (52, 82, 128); R9.SKINS["adam"] = (206, 158, 120)
R9.SUITS["noe"] = (200, 112, 70); R9.SKINS["noe"] = (206, 158, 120)
R9.SUITS["pere"] = (92, 96, 108); R9.SKINS["pere"] = (198, 150, 114)
R9.SUITS["mere"] = (140, 76, 98); R9.SKINS["mere"] = (212, 164, 128)
HAIR = (48, 34, 28)

SPK = ["vo", "vo", "adam", "noe", "vo", "vo", "vo", "vo", "noe", "vo", "vo", "vo"]
NAME = {"adam": "ADAM", "noe": "NOÉ", "vo": "MR SECK"}
NCOL = {"adam": (166, 194, 232), "noe": (238, 170, 146), "vo": (214, 190, 130)}
ADC, NOC = CAFB, CORAL          # couleur d'Adam (l'aîné), couleur de Noé (le petit dernier)
GAIN = 0.137                     # +13,7 % (Bertoni et Brunello, 2016)

KEYW = {"petit", "dernier", "riche", "faux", "l'aîné", "dix", "adam", "noé", "parents", "maison", "d'ingénieur", "stable",
        "projet", "lequel", "table", "sourire", "chiffres", "norvège", "rang", "paie", "aucun", "avantage", "pourquoi", "seul",
        "vingt", "trente", "minutes", "lecture", "jeux", "années", "perdu", "européenne", "quatorze", "disparu", "rattrapé",
        "tôt", "souvent", "payés", "risque", "placé", "études", "moins", "moyennes", "départ", "arrivée", "chance", "d'oser",
        "changer", "milieu", "commentaire", "frère", "sœur", "abonne-toi"}
CTA = False   # réplique 12 (« Et toi, tu es l'aîné… abonne-toi. ») : retirée le 17/12/2026 (« Enlève le cta »)
HOLD = {k: 0.12 for k in range(12)}; HOLD.update({0: 0.3, 4: 0.2, 5: 0.25, 7: 0.3, 9: 0.2, 10: 0.35 if CTA else 0.0})

PLAN_DEF = [(0, None, 1, "hook"), (0, "Faux", 1, "faux"), (0, "Mais", 1, "tease"),
            (1, None, 1, "intro"), (1, "Mêmes", 1, "same"),
            (2, None, 1, "adam"), (2, "Un", 2, "adam_job"),
            (3, None, 1, "noe"), (3, "Je", 3, "noe_which"),
            (4, None, 1, "table"), (4, "Les", 1, "smile"),
            (5, None, 1, "numbers"), (5, "En", 2, "norway"), (5, "Aux", 1, "usa"), (5, "Le", 4, "none"),
            (6, None, 1, "why"), (6, "Le", 1, "alone"), (6, "Aux", 1, "minutes"), (6, "Lecture", 1, "read"), (6, "Sur", 1, "years"),
            (7, None, 1, "lost"), (7, "Une", 1, "study"), (7, "À", 1, "gap14"), (7, "Dix", 1, "closed"),
            (8, None, 1, "how"),
            (9, None, 1, "switch"), (9, "Ils", 1, "risk"), (9, "L'aîné", 1, "head_start"), (9, "Et", 3, "stays"),
            (10, None, 1, "avg"), (10, "Ton", 1, "start"), (10, "Ce", 3, "luck"), (10, "C'est", 1, "dare")]
if CTA: PLAN_DEF += [(11, None, 1, "askyou"), (11, "Dis-le", 1, "comment"), (11, "Envoie", 1, "share"), (11, "abonne", 1, "loop")]
# mot attendu au début de chaque plan (vérifié au chargement : la recherche par fragment peut tomber sur un autre mot)
FIRST = {"faux": "Faux", "tease": "Mais", "same": "Mêmes", "adam_job": "Un", "noe_which": "Je", "smile": "Les", "norway": "En",
         "usa": "Aux", "none": "Le", "alone": "Le", "minutes": "Aux", "read": "Lecture,", "years": "Sur", "study": "Une", "gap14": "À",
         "closed": "Dix", "risk": "Ils", "head_start": "L'aîné,", "stays": "Et", "start": "Ton", "luck": "Ce", "dare": "C'est",
         "comment": "Dis-le", "share": "Envoie", "loop": "abonne-toi."}


# ---------- personnages ----------
def talk(V, tt, k, rest):
    lt = tt - V.STARTS[k]
    for _, a, b in V.CLIPS[k]["words"]:
        if a - 0.02 <= lt <= b + 0.02: return ("o", "big", "flat", "o")[int(tt * 11) % 4]
    return rest
def adam(d, x, feet, h=450, eyes="dot", mouth="smile", look=0.0, **kw):
    return person(d, x, feet, h, "adam", eyes, mouth, look, "short", HAIR, glasses=True, **kw)
def noe(d, x, feet, h=430, eyes="dot", mouth="smile", look=0.0, **kw):
    return person(d, x, feet, h, "noe", eyes, mouth, look, "tuft", HAIR, **kw)
def pere(d, x, feet, h=400, eyes="dot", mouth="smile", look=0.0, **kw):
    return person(d, x, feet, h, "pere", eyes, mouth, look, "short", (118, 110, 104), glasses=True, **kw)
def mere(d, x, feet, h=390, eyes="dot", mouth="smile", look=0.0, **kw):
    return person(d, x, feet, h, "mere", eyes, mouth, look, "long", (66, 44, 34), **kw)


def baby(d, x, y, s=1.0, t=0.0):   # bébé emmailloté (tête + couverture)
    d.ellipse([x - 62 * s, y - 34 * s, x + 70 * s, y + 40 * s], fill=(176, 206, 230))
    d.ellipse([x - 52 * s, y - 26 * s, x + 56 * s, y + 30 * s], fill=(196, 222, 240))
    hx, hy = x - 52 * s, y - 14 * s
    d.ellipse([hx - 30 * s, hy - 30 * s, hx + 30 * s, hy + 30 * s], fill=(222, 178, 142))
    d.chord([hx - 30 * s, hy - 32 * s, hx + 30 * s, hy + 4 * s], 180, 360, fill=(120, 86, 60))
    blink = (t % 3.3) < 0.12
    for sx in (-10, 10):
        if blink: d.line([(hx + sx * s - 4 * s, hy + 2 * s), (hx + sx * s + 4 * s, hy + 2 * s)], fill=INK, width=max(2, int(3 * s)))
        else: d.arc([hx + sx * s - 5 * s, hy - 3 * s, hx + sx * s + 5 * s, hy + 6 * s], 200, 340, fill=INK, width=max(2, int(3 * s)))
    d.arc([hx - 7 * s, hy + 8 * s, hx + 7 * s, hy + 16 * s], 20, 160, fill=(150, 80, 70), width=max(2, int(3 * s)))


# ---------- petits accessoires ----------
def star(d, x, y, r, col=(240, 200, 90), outline=(150, 110, 40)):
    if r < 2: return
    d.polygon([(x + (r if j % 2 == 0 else r * 0.45) * math.cos(-math.pi / 2 + j * math.pi / 5),
                y + (r if j % 2 == 0 else r * 0.45) * math.sin(-math.pi / 2 + j * math.pi / 5)) for j in range(10)],
              fill=col, outline=outline, width=3 if outline else 0)


def pop_k(a, dur=0.25):   # facteur d'apparition (0 → 1 avec léger dépassement)
    if a <= 0: return 0.0
    return back(a / dur) if a < dur else 1.0


def moneybag(d, x, y, s=1.0, sign="$"):
    d.ellipse([x - 70 * s, y - 40 * s, x + 70 * s, y + 92 * s], fill=(196, 150, 70), outline=(140, 100, 40), width=max(2, int(4 * s)))
    d.polygon([(x - 34 * s, y - 34 * s), (x + 34 * s, y - 34 * s), (x + 20 * s, y - 64 * s), (x - 20 * s, y - 64 * s)], fill=(196, 150, 70))
    d.rounded_rectangle([x - 40 * s, y - 44 * s, x + 40 * s, y - 30 * s], int(6 * s), fill=(140, 100, 40))
    d.text((x, y + 30 * s), sign, font=font(max(8, int(70 * s))), fill=(120, 80, 24), anchor="mm")


def stamp(im, txt, cx, cy, a, col=RECRED, size=64, rot=-12):
    """Tampon : arrive grand et s'écrase en 0,12 s (cadre + texte), puis reste."""
    if a < 0: return
    f = font(size); tw = f.getlength(txt); pw, ph = tw + size * 0.9, size * 1.5
    lay = Image.new("RGBA", (int(pw + 30), int(ph + 30)), (0, 0, 0, 0)); q = ImageDraw.Draw(lay)
    q.rounded_rectangle([15, 15, 15 + pw, 15 + ph], int(size * 0.25), fill=(255, 250, 246, 230), outline=col + (255,), width=max(4, int(size * 0.12)))
    q.text((15 + pw / 2, 15 + ph / 2 + 2), txt, font=f, fill=col + (255,), anchor="mm")
    sc = 2.0 - 1.0 * ease(a / 0.12) if a < 0.12 else 1.0
    lay = lay.rotate(rot, expand=True, resample=Image.BICUBIC)
    lay = lay.resize((max(1, int(lay.width * sc)), max(1, int(lay.height * sc))), Image.BILINEAR)
    if a < 0.12: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * (0.35 + 0.65 * a / 0.12))))
    im.paste(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)), lay)


def diploma(d, x, y, s=1.0):   # diplôme roulé, ruban rouge
    d.rounded_rectangle([x - 110 * s, y - 26 * s, x + 110 * s, y + 26 * s], int(26 * s), fill=(250, 246, 234), outline=(190, 176, 150), width=max(2, int(3 * s)))
    for ex in (-110, 110): d.ellipse([x + ex * s - 14 * s, y - 26 * s, x + ex * s + 14 * s, y + 26 * s], fill=(236, 228, 210), outline=(190, 176, 150), width=max(2, int(3 * s)))
    d.rectangle([x - 14 * s, y - 28 * s, x + 14 * s, y + 28 * s], fill=(196, 56, 56))
    d.polygon([(x - 14 * s, y + 26 * s), (x - 30 * s, y + 66 * s), (x - 4 * s, y + 52 * s)], fill=(176, 44, 44))
    d.polygon([(x + 14 * s, y + 26 * s), (x + 30 * s, y + 66 * s), (x + 4 * s, y + 52 * s)], fill=(176, 44, 44))


def payslip(d, x, y, s=1.0, plus=0.0):   # fiche de paie (aucun montant)
    w, h = 190 * s, 250 * s
    d.rounded_rectangle([x - w / 2 + 8 * s, y - h / 2 + 10 * s, x + w / 2 + 8 * s, y + h / 2 + 10 * s], int(12 * s), fill=(30, 36, 50))
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], int(12 * s), fill=(250, 250, 246))
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y - h / 2 + 50 * s], int(12 * s), fill=MINT); d.rectangle([x - w / 2, y - h / 2 + 30 * s, x + w / 2, y - h / 2 + 50 * s], fill=MINT)
    d.text((x, y - h / 2 + 25 * s), "PAIE", font=font(max(8, int(28 * s))), fill=WHITE, anchor="mm")
    for j in range(5):
        yy = y - h / 2 + 80 * s + j * 30 * s
        d.line([(x - w * 0.36, yy), (x + w * (0.1 if j % 2 else 0.36), yy)], fill=(196, 200, 210), width=max(2, int(6 * s)))
    if plus > 0:
        k = pop_k(plus); r = 34 * s * k
        if r > 2:
            cx, cy = x + w / 2 - 6 * s, y - h / 2 + 4 * s
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(76, 160, 100), outline=WHITE, width=max(2, int(4 * s)))
            d.line([(cx - r * 0.5, cy), (cx + r * 0.5, cy)], fill=WHITE, width=max(3, int(8 * s * k))); d.line([(cx, cy - r * 0.5), (cx, cy + r * 0.5)], fill=WHITE, width=max(3, int(8 * s * k)))


def bulb(im, x, y, a, s=1.0):   # ampoule « idée » qui s'allume
    k = pop_k(a)
    if k < 0.05: return
    if a > 0.1:
        g = E.glow_layer(lambda q: q.ellipse([x - 90 * s, y - 100 * s, x + 90 * s, y + 70 * s], fill=(255, 230, 140, 120)), 26)
        im.paste(g, (0, 0), g) if g.size == im.size else None
    d = ImageDraw.Draw(im); s = s * k
    d.ellipse([x - 52 * s, y - 70 * s, x + 52 * s, y + 30 * s], fill=(255, 226, 120), outline=(200, 160, 60), width=max(2, int(4 * s)))
    d.rounded_rectangle([x - 26 * s, y + 22 * s, x + 26 * s, y + 62 * s], int(8 * s), fill=(150, 156, 170))
    for j in range(3): d.line([(x - 26 * s, y + 32 * s + j * 10 * s), (x + 26 * s, y + 32 * s + j * 10 * s)], fill=(110, 116, 130), width=max(1, int(3 * s)))
    d.line([(x - 16 * s, y + 8 * s), (x, y - 18 * s), (x + 16 * s, y + 8 * s)], fill=(220, 150, 40), width=max(2, int(4 * s)))


def clover(d, x, y, s=1.0):   # trèfle à quatre feuilles
    for ang in (0, 90, 180, 270):
        a = math.radians(ang); cx, cy = x + math.cos(a) * 26 * s, y + math.sin(a) * 26 * s
        d.ellipse([cx - 26 * s, cy - 26 * s, cx + 26 * s, cy + 26 * s], fill=(92, 168, 96))
    d.line([(x, y), (x + 20 * s, y + 70 * s)], fill=(70, 130, 74), width=max(3, int(8 * s)))


def die(d, x, y, s=1.0, n=5):   # dé
    d.rounded_rectangle([x - 40 * s, y - 40 * s, x + 40 * s, y + 40 * s], int(12 * s), fill=WHITE, outline=(150, 156, 170), width=max(2, int(4 * s)))
    pips = {5: ((-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)), 3: ((-1, -1), (0, 0), (1, 1)), 6: ((-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1))}[n]
    for px, py in pips: d.ellipse([x + px * 20 * s - 7 * s, y + py * 20 * s - 7 * s, x + px * 20 * s + 7 * s, y + py * 20 * s + 7 * s], fill=INK)


def grad_cap(d, x, y, s=1.0):   # toque de diplômé
    d.polygon([(x - 70 * s, y), (x, y - 30 * s), (x + 70 * s, y), (x, y + 30 * s)], fill=(34, 36, 46))
    d.rounded_rectangle([x - 40 * s, y + 6 * s, x + 40 * s, y + 40 * s], int(8 * s), fill=(44, 46, 58))
    d.line([(x, y), (x + 50 * s, y + 10 * s), (x + 50 * s, y + 46 * s)], fill=GOLD, width=max(2, int(4 * s)))
    d.ellipse([x + 42 * s, y + 42 * s, x + 58 * s, y + 58 * s], fill=GOLD)


# ---------- écrans de la télé (720 × 1280 ; rien d'important entre y = 880 et 1060 : nom et sous-titres) ----------
def tv_bg(im):
    d = ImageDraw.Draw(im)
    for y in range(0, H, 8): d.rectangle([0, y, W, y + 8], fill=(int(44 + 26 * y / H), int(56 + 26 * y / H), int(86 + 30 * y / H)))
    for x in range(0, W, 90): d.line([(x, 0), (x, H)], fill=(58, 72, 104), width=1)
    for y in range(0, H, 90): d.line([(0, y), (W, y)], fill=(58, 72, 104), width=1)
    return d


def txt(d, s, x, y, size, col=WHITE, anchor="mm"):
    d.text((x, y), s, font=font(size), fill=col, anchor=anchor, stroke_width=max(2, size // 10), stroke_fill=(16, 18, 28))


def flag_no(d, cx, cy, w):   # drapeau de la Norvège (dessiné)
    h = w * 16 / 22; x0, y0 = cx - w / 2, cy - h / 2; u = w / 22
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(186, 12, 47))
    d.rectangle([x0 + 6 * u, y0, x0 + 10 * u, y0 + h], fill=WHITE); d.rectangle([x0, y0 + 6 * u, x0 + w, y0 + 10 * u], fill=WHITE)
    d.rectangle([x0 + 7 * u, y0, x0 + 9 * u, y0 + h], fill=(0, 32, 91)); d.rectangle([x0, y0 + 7 * u, x0 + w, y0 + 9 * u], fill=(0, 32, 91))
    d.rectangle([x0, y0, x0 + w, y0 + h], outline=WHITE, width=4)


def flag_us(d, cx, cy, w):   # drapeau des États-Unis (simplifié)
    h = w * 10 / 19; x0, y0 = cx - w / 2, cy - h / 2; sh = h / 13
    for i in range(13): d.rectangle([x0, y0 + i * sh, x0 + w, y0 + (i + 1) * sh], fill=(178, 34, 52) if i % 2 == 0 else WHITE)
    cw, ch = w * 0.4, sh * 7; d.rectangle([x0, y0, x0 + cw, y0 + ch], fill=(60, 59, 110))
    for i in range(4):
        for j in range(5):
            px, py = x0 + cw * (j + 0.5) / 5, y0 + ch * (i + 0.5) / 4; r = w * 0.014
            d.ellipse([px - r, py - r, px + r, py + r], fill=WHITE)
    d.rectangle([x0, y0, x0 + w, y0 + h], outline=WHITE, width=4)


def flag_eu(d, cx, cy, w):   # cercle de douze étoiles (Europe)
    h = w * 2 / 3; x0, y0 = cx - w / 2, cy - h / 2
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(0, 51, 153), outline=WHITE, width=4)
    R = h / 3
    for j in range(12):
        a = j * math.pi / 6; star(d, cx + math.sin(a) * R, cy - math.cos(a) * R, h / 16, (255, 204, 0), None)


def man_icon(d, x, y, s=1.0, col=(196, 208, 228)):
    d.ellipse([x - 18 * s, y - 52 * s, x + 18 * s, y - 16 * s], fill=col)
    d.rounded_rectangle([x - 32 * s, y - 10 * s, x + 32 * s, y + 46 * s], int(22 * s), fill=col)


def bar(d, x, base, w, hgt, col, k=1.0):
    if k <= 0.01: return
    top = base - hgt * ease(k)
    d.rounded_rectangle([x - w / 2, top, x + w / 2, base], 12, fill=col)
    d.rectangle([x - w / 2, max(top, base - 14), x + w / 2, base], fill=col)


def tv_numbers(V, im, tt):   # « Et les chiffres donnent raison à la famille. »
    d = tv_bg(im); T = V.T
    a = tt - V.STARTS[5]
    for j, hh in enumerate((150, 230, 300)): bar(d, 250 + j * 110, 720, 80, hh, (120, 156, 206) if j < 2 else GOLD, (a - 0.1 - j * 0.1) / 0.35)
    d.line([(190, 722), (540, 722)], fill=WHITE, width=5)
    E.slam_text(im, "LES CHIFFRES", 360, 330, tt - T(5, "chiffres") + 0.05, 84, WHITE, -2)
    tag(im, "DONNENT RAISON À LA FAMILLE", 360, 820, tt - T(5, "raison"), GOLD, INK, 28, 2)


def tv_norway(V, im, tt):   # « En Norvège, le salaire baisse à chaque rang de naissance. »
    d = tv_bg(im); T = V.T
    k = pop_k(tt - T(5, "Norvège,") + 0.1)
    if k > 0.05: flag_no(d, 360, 170, 160 * k)
    tag(im, "NORVÈGE", 360, 275, tt - T(5, "Norvège,"), WHITE, INK, 32, -2)
    d = ImageDraw.Draw(im)
    txt(d, "SALAIRE MOYEN", 92, 362, 26, (214, 222, 240), "lm"); txt(d, "(schéma)", 330, 362, 20, (170, 182, 206), "lm")
    base = 760; t0 = T(5, "salaire") - 0.1
    for j in range(4):
        col = ADC if j == 0 else (NOC if j == 3 else (130, 154, 196))
        bar(d, 170 + j * 127, base, 100, 330 * (1 - 0.07 * j), col, (tt - t0 - j * 0.18) / 0.3)
        if tt > t0 + j * 0.18: txt(d, ("1ER", "2E", "3E", "4E")[j], 170 + j * 127, base + 34, 28)
    d.line([(100, base + 2), (620, base + 2)], fill=WHITE, width=5)
    if tt > t0: txt(d, "RANG DE NAISSANCE", 360, base + 82, 26, (214, 222, 240))
    a = tt - T(5, "baisse")
    if a > 0:
        p = ease(a / 0.45); x0, y0, x1, y1 = 150, base - 330 - 34, 596, base - 330 * 0.79 - 26
        arrow(d, x0, y0, x0 + (x1 - x0) * p, y0 + (y1 - y0) * p, CORAL, 12)
    tag(im, "IL BAISSE", 590, 318, tt - T(5, "baisse") - 0.2, CORAL, WHITE, 30, 3)


def tv_usa(V, im, tt):   # « Aux États-Unis, l'avance d'études de l'aîné se retrouve dans sa paie. »
    d = tv_bg(im); T = V.T
    k = pop_k(tt - T(5, "États-Unis,", 1) + 0.1)
    if k > 0.05: flag_us(d, 360, 190, 180 * k)
    tag(im, "ÉTATS-UNIS", 360, 300, tt - T(5, "États-Unis,"), WHITE, INK, 32, 2)
    d = ImageDraw.Draw(im)
    a = tt - T(5, "l'avance")
    k = pop_k(a)
    if k > 0.05: diploma(d, 190, 590, 0.95 * k)
    tag(im, "SES ÉTUDES", 190, 480, a, ADC, WHITE, 28, -3)
    tag(im, "L'AÎNÉ", 190, 690, tt - T(5, "l'aîné", 1), WHITE, INK, 26, 2)
    b = tt - T(5, "retrouve")
    if b > 0: p = ease(b / 0.35); arrow(d, 320, 590, 320 + 100 * p, 590, GOLD, 12)
    c = tt - T(5, "paie.") + 0.15
    if c > 0:
        k = pop_k(c); payslip(d, 540, 590, 0.9 * k, plus=c - 0.2)
    tag(im, "DANS SA PAIE", 540, 410, tt - T(5, "paie."), MINT, WHITE, 28, 3)


def tv_study(V, im, tt):   # « Une étude européenne a comparé des hommes nés entre les années trente et cinquante. »
    d = tv_bg(im); T = V.T
    k = pop_k(tt - T(7, "européenne") + 0.1)
    if k > 0.05: flag_eu(d, 360, 200, 190 * k)
    tag(im, "ÉTUDE EUROPÉENNE", 360, 322, tt - T(7, "européenne"), WHITE, INK, 30, -2)
    d = ImageDraw.Draw(im); a = tt - T(7, "hommes") + 0.1
    for i in range(3):
        for j in range(5):
            kk = pop_k(a - (i * 5 + j) * 0.04, 0.2)
            if kk > 0.05: man_icon(d, 140 + j * 110, 470 + i * 118, kk)
    tag(im, "HOMMES NÉS ENTRE 1935 ET 1956", 360, 820, tt - T(7, "trente"), GOLD, INK, 28, 2)


def gap_bars(d, im, tt, k_bars, k_tag, base=740):
    hc = 300; ha = hc * (1 + GAIN)   # à l'échelle : +13,7 %
    bar(d, 230, base, 150, ha, ADC, k_bars); bar(d, 490, base, 150, hc, NOC, k_bars - 0.15)
    d.line([(110, base + 2), (610, base + 2)], fill=WHITE, width=5)
    if k_bars > 0: txt(d, "AÎNÉS", 230, base + 36, 30, (196, 214, 246))
    if k_bars > 0.15: txt(d, "CADETS", 490, base + 36, 30, (246, 196, 186))
    if k_tag > 0:
        p = ease(min(1.0, k_tag / 0.3))
        d.line([(320, base - ha), (320 + 250 * p, base - ha)], fill=GOLD, width=4)
        if p > 0.95:
            d.line([(560, base - ha), (560, base - hc)], fill=GOLD, width=6)
            d.line([(548, base - hc), (572, base - hc)], fill=GOLD, width=6)
    return base - ha, base - hc


def tv_gap14(V, im, tt):   # « À leur premier emploi, les aînés gagnaient en moyenne près de quatorze pour cent de plus que leurs cadets. »
    d = tv_bg(im); T = V.T
    tag(im, "1ER EMPLOI", 360, 200, tt - T(7, "premier", 1), WHITE, INK, 34, -2)
    d = ImageDraw.Draw(im)
    ya, yc = gap_bars(d, im, tt, (tt - T(7, "gagnaient") + 0.1) / 0.45, tt - T(7, "quatorze"))
    tag(im, "+13,7 %", 590, ya - 60, tt - T(7, "quatorze"), GOLD, INK, 40, 3)
    tag(im, "EN MOYENNE", 360, 300, tt - T(7, "moyenne", 1), (70, 84, 118), WHITE, 26, 2)


def tv_closed(V, im, tt):   # « Dix ans plus tard, l'écart avait disparu. »
    d = tv_bg(im); T = V.T
    tag(im, "10 ANS PLUS TARD", 360, 200, tt - T(7, "Dix") + 0.05, WHITE, INK, 34, -2)
    d = ImageDraw.Draw(im)
    x0, x1, base = 110, 600, 760
    ya0, yc0, y1 = 470, 470 + 300 * GAIN / (1 + GAIN) * 1.9, 350   # départ : l'écart du 1er emploi ; arrivée : la même hauteur
    d.line([(x0, base + 2), (x1 + 10, base + 2)], fill=WHITE, width=5); d.line([(x0, 300), (x0, base + 2)], fill=WHITE, width=5)
    txt(d, "1ER EMPLOI", x0, base + 36, 24, (214, 222, 240), "lm"); txt(d, "+10 ANS", x1, base + 36, 24, (214, 222, 240), "rm")
    txt(d, "(schéma)", 355, base + 36, 22, (170, 182, 206))
    p = min(1.0, max(0.0, (tt - T(7, "Dix")) / max(0.6, T(7, "disparu.") - T(7, "Dix"))))
    for (yA, col, lab) in ((ya0, ADC, "AÎNÉS"), (yc0, NOC, "CADETS")):
        pts = [(x0 + (x1 - x0) * u / 40, yA + (y1 - yA) * E.ease(u / 40)) for u in range(0, int(40 * p) + 1)]
        if len(pts) > 1: d.line(pts, fill=col, width=10, joint="curve")
        d.ellipse([x0 - 10, yA - 10, x0 + 10, yA + 10], fill=col)
        txt(d, lab, x0 + 24, yA + (34 if lab == "CADETS" else -34), 24, (196, 214, 246) if lab == "AÎNÉS" else (246, 196, 186), "lm")
    a = tt - T(7, "disparu.")
    if a > 0:
        r = 22 * pop_k(a); d.ellipse([x1 - r, y1 - r, x1 + r, y1 + r], fill=GOLD, outline=WHITE, width=4)
    tag(im, "ÉCART DISPARU", 430, 292, a, GOLD, INK, 36, 3)


TV = {"numbers": tv_numbers, "norway": tv_norway, "usa": tv_usa, "study": tv_study, "gap14": tv_gap14, "closed": tv_closed}


# ---------- la photo de l'album (« Le premier enfant a eu ses parents pour lui tout seul. ») ----------
def album_photo(V, im, tt, tags=True):
    d = ImageDraw.Draw(im)
    for y in range(0, H, 8): d.rectangle([0, y, W, y + 8], fill=(int(240 - 14 * y / H), int(224 - 20 * y / H), int(200 - 22 * y / H)))
    d.rectangle([0, 900, W, H], fill=(198, 160, 124))
    for x in range(-200, W + 300, 100): d.line([(x, 900), (x - 160, H)], fill=(184, 146, 112), width=3)
    d.rectangle([420, 150, 650, 450], fill=(206, 226, 240)); d.rectangle([412, 142, 658, 458], outline=(250, 248, 242), width=12)
    d.line([(535, 150), (535, 450)], fill=(250, 248, 242), width=8)
    g = E.glow_layer(lambda q: q.rectangle([420, 150, 650, 450], fill=(255, 255, 255, 80)), 40); im.paste(g, (0, 0), g)
    d = ImageDraw.Draw(im); E.NOW = tt
    mm = person(d, 250, 770, 390, "mere", "happy", "smile", 0.7, "long", (66, 44, 34))
    person(d, 500, 760, 410, "pere", "happy", "smile", -0.8, "short", (52, 38, 30), glasses=True)   # jeune papa : cheveux encore foncés
    bx, by = 300, mm[1] + mm[2] * 4.0
    baby(d, bx, by, 1.4, tt)
    for sx in (-1, 1): d.ellipse([bx + sx * 80 - 24, by + 16, bx + sx * 80 + 24, by + 52], fill=R9.SKINS["mere"])   # mains qui portent
    lay = Image.new("RGB", (W, H), (255, 228, 184)); im.paste(Image.blend(im, lay, 0.12))   # teinte de vieille photo
    if tags:
        a = tt - V.T(6, "premier")
        tag(im, "LE 1ER ENFANT", 270, 740, a, ADC, WHITE, 32, -3)
        tag(im, "RIEN QUE POUR LUI", 360, 210, tt - V.T(6, "seul."), GOLD, INK, 34, 2)
    return im


# ---------- la vue par la fenêtre : la ville au crépuscule, les emplois (toits de plus en plus hauts) ----------
# Bâtiments (x0, x1, toit, enseigne) : Noé commence sur le plus bas (B1), saute sur B3 puis B4 ; Adam reste sur B2.
BLD = [(16, 176, 720, "1ER POSTE"), (196, 352, 520, "1ER POSTE"), (372, 506, 620, "2E POSTE"), (586, 704, 520, "3E POSTE")]
STREET = 900
HS = 175                                   # taille des deux frères dans la vue
CAREER = ("switch", "risk", "head_start", "stays", "start")


def noe_path(V, tt):   # position de Noé dans la vue : (x, toit, en l'air ?) ; deux sauts calés sur la voix
    j1, j2 = V.T(9, "tôt") - 0.2, V.T(9, "risque.") - 0.35
    p1, p2, p3 = (96, BLD[0][2]), (440, BLD[2][2]), (646, BLD[3][2])
    def hop(a, b, u, hgt):
        u = min(1.0, max(0.0, u)); return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - hgt * math.sin(math.pi * u)
    if tt < j1: return p1[0], p1[1], False
    if tt < j1 + 0.55: return (*hop(p1, p2, (tt - j1) / 0.55, 170), True)
    if tt < j2: return p2[0], p2[1], False
    if tt < j2 + 0.6: return (*hop(p2, p3, (tt - j2) / 0.6, 210), True)
    return p3[0], p3[1], False


def career(V, im, tt, plan=None):
    d = ImageDraw.Draw(im)
    for y in range(0, STREET, 6):   # ciel du soir
        k = y / STREET
        d.rectangle([0, y, W, y + 6], fill=tuple(int(a + (b - a) * k) for a, b in zip((56, 68, 122), (246, 176, 124))))
    g = E.glow_layer(lambda q: q.ellipse([380, 700, 760, 1000], fill=(255, 214, 150, 160)), 50); im.paste(g, (0, 0), g)
    d = ImageDraw.Draw(im)
    r = random.Random(4)
    for j in range(16):   # ville lointaine, dans la brume du soir (fenêtres allumées : des familles)
        x = j * 50 - 10; hh = r.randint(120, 300)
        d.rectangle([x, STREET - 40 - hh, x + 46, STREET], fill=(176, 138, 160))
        for wy in range(int(STREET - 40 - hh + 14), STREET - 50, 26):
            for wx in (x + 8, x + 26):
                if r.random() < 0.4: d.rectangle([wx, wy, wx + 10, wy + 12], fill=(255, 226, 176))
    d.rectangle([0, STREET, W, H], fill=(64, 60, 78)); d.rectangle([0, STREET - 8, W, STREET + 8], fill=(150, 140, 150))   # rue
    for x in range(0, W, 120): d.rectangle([x + 20, STREET + 90, x + 80, STREET + 102], fill=(230, 220, 190))
    for j, (x0, x1, top, sign) in enumerate(BLD):   # les quatre emplois : bâtiments nets, toit, enseigne
        col = ((70, 76, 112), (44, 60, 104), (66, 70, 112), (60, 72, 118))[j]
        d.rectangle([x0, top, x1, STREET], fill=col, outline=(30, 34, 54), width=3)
        d.rectangle([x0 - 8, top - 14, x1 + 8, top + 2], fill=(34, 38, 60))
        rr = random.Random(10 + j)
        for wy in range(top + 74, STREET - 30, 46):
            for wx in range(x0 + 16, x1 - 26, 36):
                d.rectangle([wx, wy, wx + 20, wy + 26], fill=(255, 220, 140) if rr.random() < 0.65 else (40, 46, 74))
        sw = font(19).getlength(sign) / 2 + 10; cx = (x0 + x1) / 2
        d.rounded_rectangle([cx - sw, top + 16, cx + sw, top + 54], 8, fill=(250, 246, 236))
        d.text((cx, top + 35), sign, font=font(19), fill=ADC if j == 1 else NOC, anchor="mm")
    if plan == "start" or (plan is None and tt >= V.T(10, "point")):   # la ligne de départ, dans la rue
        a = tt - V.T(10, "point")
        p = ease(a / 0.4) if a > 0 else 0.0
        for i in range(int(18 * p) + 1 if p > 0 else 0):
            for jj in range(2): d.rectangle([i * 40, STREET + 14 + jj * 20, i * 40 + 20, STREET + 34 + jj * 20], fill=WHITE if (i + jj) % 2 else INK)
    if tt < V.PLANS[[q[1] for q in V.PLANS].index("switch")][0] - 0.05: return im
    # les deux frères (petits), sur les toits
    E.NOW = tt
    ax, atop = 262, BLD[1][2]
    d.rounded_rectangle([ax + 44, atop - 70, ax + 124, atop - 62], 3, fill=(150, 116, 90))   # bureau d'Adam, sur son toit
    d.rectangle([ax + 50, atop - 62, ax + 57, atop - 14], fill=(130, 100, 80)); d.rectangle([ax + 111, atop - 62, ax + 118, atop - 14], fill=(130, 100, 80))
    d.rounded_rectangle([ax + 62, atop - 108, ax + 104, atop - 72], 4, fill=(40, 44, 60))
    adam(d, ax, atop - 14 - 0.32 * HS, HS, "dot", "smile", 0.5)
    nx, ny, air = noe_path(V, tt)
    noe(d, nx, ny - 14 - 0.32 * HS, HS * 0.96, "happy" if air else "dot", "o" if air else "smile", 0.6)
    return im


def fading_tag(im, txt, cx, cy, a, f, *args):   # étiquette à l'opacité f (0 → 1)
    if a < 0 or f <= 0: return
    if f >= 1: tag(im, txt, cx, cy, a, *args); return
    box = (int(max(0, cx - 300)), int(max(0, cy - 120)), int(min(im.width, cx + 300)), int(min(im.height, cy + 120)))
    before = im.crop(box); tag(im, txt, cx, cy, a, *args)
    im.paste(Image.blend(before, im.crop(box), f), box[:2])


def career_tags(V, im, plan, tt, s0):
    T = V.T
    if plan == "switch":   # « plus tôt » s'efface quand la caméra suit Noé vers son 2e poste
        fading_tag(im, "PLUS TÔT", 110, 480, tt - T(9, "tôt"), 1.0 - (tt - T(9, "payés.") + 0.5) / 0.25, WHITE, INK, 30, -3)
        tag(im, "PLUS SOUVENT", 440, 300, tt - T(9, "souvent,"), WHITE, INK, 30, 2)
        tag(im, "MIEUX PAYÉ", 470, 210, tt - T(9, "payés."), MINT, WHITE, 34, -2)
    elif plan == "risk":   # sous le saut : « moins peur » sur l'immeuble de Noé, « le risque » dans le vide
        tag(im, "MOINS PEUR", 440, 700, tt - T(9, "moins"), GOLD, INK, 32, -2)
        tag(im, "LE RISQUE", (BLD[2][1] + BLD[3][0]) / 2 + 14, 790, tt - T(9, "peur"), CORAL, WHITE, 30, 3)
    elif plan == "head_start":
        a = tt - T(9, "études.")
        if a > 0: grad_cap(ImageDraw.Draw(im), 264, 238, 0.85 * pop_k(a))
        tag(im, "MIEUX PLACÉ", 440, 210, tt - T(9, "placé"), ADC, WHITE, 32, -2)
        tag(im, "GRÂCE AUX ÉTUDES", 426, 285, a, WHITE, INK, 28, 2)
    elif plan == "stays":
        tag(im, "IL BOUGE MOINS", 290, 188, tt - T(9, "bouge"), WHITE, INK, 32, -2)
    elif plan == "start":
        fading_tag(im, "POINT DE DÉPART", 360, 830, tt - T(10, "point"), 1.0 - (tt - T(10, "pas") + 0.32) / 0.3, WHITE, INK, 32, -2)   # s'efface quand la caméra commence à monter
        a = tt - T(10, "pas")   # « pas une arrivée » : la flèche monte dès « pas »
        if a > 0:
            p = ease(a / 0.4); arrow(ImageDraw.Draw(im), 560, 470, 560, 470 - 230 * p, GOLD, 12)
        tag(im, "PAS UNE ARRIVÉE", 470, 184, a, GOLD, INK, 34, 3)


# ---------- assemblage des scènes plein écran (pour les cadres de la maison) ----------
def scene_raw(V, name, im, lt, dur, tt, s0):
    E.NOW = tt
    if name in TV: TV[name](V, im, tt)
    elif name == "alone": album_photo(V, im, tt)
    elif name in CAREER: career(V, im, tt, name); career_tags(V, im, name, tt, s0)
    return im


class SerieVideo(RB.Video):
    def subtitle(self, d, tt, y=1010):
        for k in range(self.NS):
            lt = tt - self.STARTS[k]; ws = self.CLIPS[k]["words"]
            if ws[0][1] - 0.02 <= lt <= ws[-1][2] + 0.35:
                who = SPK[k]; txt_ = NAME[who]; f = font(26); tw = d.textlength(txt_, font=f)
                d.rounded_rectangle([W / 2 - tw / 2 - 18, y - 92, W / 2 + tw / 2 + 18, y - 52], 14, fill=NCOL[who])
                d.text((W / 2, y - 72), txt_, font=f, fill=(16, 14, 18), anchor="mm")
                break
        super().subtitle(d, tt, y)


def scene(V, name, im, lt, dur, tt, s0):
    return LK.grade_light(scene_raw(V, name, im, lt, dur, tt, s0))


V = SerieVideo("audio_X35", PLAN_DEF, KEYW, scene, hold=HOLD, end=1.3 if CTA else 1.2, bpm=86, n_clips=None if CTA else 11)
V.recut = False
V.light = True
for _j, (_s0, _n, _k, _e) in enumerate(V.PLANS):   # chaque plan commence bien sur le mot prévu
    if _n in FIRST:
        _w = min(V.CLIPS[_k]["words"], key=lambda w: abs(V.STARTS[_k] + w[1] - 0.05 - _s0))
        assert _w[0] == FIRST[_n], (_n, _w[0], FIRST[_n])
# « Pourquoi ? » : le plan commence juste après « avantage. » (dans le silence), pour laisser à la caméra le temps d'arriver
_j = [p[1] for p in V.PLANS].index("why"); _end5 = V.STARTS[5] + V.CLIPS[5]["words"][-1][2]
V.PLANS[_j][0] = _end5 + 0.12; V.PLANS[_j - 1][3] = V.PLANS[_j][0]
PROVISOIRE = [c["file"] for c in json.load(open("audio_X35/clips.json")) if c.get("provisoire")]

if __name__ == "__main__":
    print(f"{V.TOTAL:.2f} s")
    for s0, n, k, e in V.PLANS: print(f"{s0:6.2f} {e:6.2f} {e - s0:5.2f}  {n}")
