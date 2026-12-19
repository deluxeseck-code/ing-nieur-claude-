"""EXPLIQUÉ n° 32, format SÉRIE : « Ta mère garde ton enfant gratuitement ? Elle pourrait être payée. » (18/12/2026).
Histoire inventée : Sarah (aide-soignante), sa mère Martine (retraitée), Léo (2 ans). 12 répliques (audio_X36) :
MR SECK = Kev, Sarah = Stéphanie, Martine = Loulou. Voix générées le 18/12/2026 (750 crédits ElevenLabs).
Si une voix change : supprimer audio_X36/_tight/ (cache).

Ce module donne le minutage (V), les personnages, les accessoires et les scènes plein écran montrées dans les cadres
de l'appartement (la télé, la fenêtre). La vidéo est montée par render_R32_maison.py (un seul lieu, la caméra s'y
promène, D-016 à D-022). Pas de CTA (consigne du 17/12/2026 : « Enlève le cta »).

Faits affichés (sources en légende seulement, jamais sur l'image ; pages officielles lues le 18/12/2026) :
- CMG : enfant de moins de 6 ans, ou de moins de 12 ans pour un parent isolé ; « vous ou votre conjoint […] devez
  travailler » (service-public.fr F39152) ;
- garde à domicile par un proche : possible, sauf le conjoint (caf.fr) ; la garde doit avoir lieu chez le parent
  (BOFiP BOI-IR-RICI-150-10) ; chez la grand-mère : seulement si elle est assistante maternelle agréée ;
- Pajemploi+ : le salaire est versé par Pajemploi, le parent n'est prélevé que de ce qui reste après le CMG (F39152) ;
- montant : dépend des heures et des ressources (F39152, FAQ de la réforme caf.fr) : aucun montant n'est affiché ;
- crédit d'impôt : 50 % des dépenses restées à charge, case 7DB (impots.gouv.fr ; BOI-IR-RICI-150-20) ;
- retraite : cumul intégral si taux plein et toutes les pensions demandées (F13243) ; nouvelles règles pour les
  départs à partir du 1er janvier 2027 (A18914).
Les barres « aide / reste » sont des schémas (pas de proportion réelle : elle dépend des revenus).
Tout est dessiné par code (D-001).
"""
import sys, json, math, random
from PIL import Image, ImageDraw, ImageFilter
from render_R14 import *
import render_R09 as R9
import light_kit as LK

R9.SUITS["sarah"] = (54, 138, 136); R9.SKINS["sarah"] = (176, 124, 92)
R9.SUITS["martine"] = (150, 88, 116); R9.SKINS["martine"] = (220, 176, 142)
HAIR_S, HAIR_M = (42, 30, 26), (214, 212, 216)

SPK = ["vo", "vo", "sarah", "martine", "vo", "vo", "vo", "vo", "vo", "martine", "vo", "vo"]
NAME = {"sarah": "SARAH", "martine": "MARTINE", "vo": "MR SECK"}
NCOL = {"sarah": (150, 214, 204), "martine": (236, 182, 206), "vo": (214, 190, 130)}
SAC, MAC = (46, 136, 132), (170, 88, 128)     # couleur de Sarah (la fille), couleur de Martine (la grand-mère)
LEOC = (226, 150, 40)                          # couleur de Léo

KEYW = {"gratuitement", "payée", "caf", "moitié", "sarah", "aide-soignante", "martine", "léo", "matins", "payer", "plaisir",
        "aide", "cmg", "six", "douze", "seul", "travailliez", "l'employeuse", "contrat", "domicile", "pajemploi", "salaire",
        "reste", "piège", "chez", "agréée", "combien", "heures", "revenus", "modestes", "crédit", "d'impôt", "7db", "retraite",
        "plein", "2027", "pension", "changent", "vérifie", "tricher", "vraies", "déclarées", "payées", "valeur"}
HOLD = {k: 0.12 for k in range(12)}
HOLD.update({0: 0.3, 1: 0.15, 3: 0.35, 4: 0.3, 5: 0.15, 6: 0.3, 7: 0.35, 8: 0.3, 9: 0.1, 10: 0.3})

PLAN_DEF = [(0, None, 1, "hook"), (0, "Elle", 1, "paid"), (0, "Une", 1, "caf_tax"),
            (1, None, 1, "sarah"), (1, "Trois", 1, "mornings"), (1, "sa", 2, "martine"), (1, "Gratuitement", 1, "free"),
            (2, None, 1, "pay_wish"),
            (3, None, 1, "pleasure"),
            (4, None, 1, "aid"), (4, "C.M.G.", 1, "cmg"), (4, "Il", 1, "age"), (4, "Et", 1, "work"),
            (5, None, 1, "employer"), (5, "Un", 1, "contract"), (5, "puis", 1, "request"), (5, "Chaque", 1, "declare"),
            (6, None, 1, "pajeplus"), (6, "Sarah", 1, "rest"),
            (7, None, 1, "trap"), (7, "Si", 1, "her_house"), (7, "sauf", 1, "agreed"),
            (8, None, 1, "howmuch"), (8, "plus", 1, "slider"), (8, "Et", 2, "tax"), (8, "Case", 1, "box7db"),
            (9, None, 1, "pension_q"),
            (10, None, 1, "fullrate"), (10, "elle", 1, "keeps"), (10, "Pour", 1, "rules2027"), (10, "Vérifie", 1, "check"),
            (11, None, 1, "notcheat"), (11, "Si", 1, "value"), (11, "Et", 2, "end")]
# mot attendu au début de chaque plan (vérifié au chargement : la recherche par fragment peut tomber sur un autre mot)
FIRST = {"paid": "Elle", "caf_tax": "Une", "mornings": "Trois", "martine": "sa", "free": "Gratuitement.", "cmg": "CMG,",
         "age": "Il", "work": "Et", "contract": "Un", "request": "puis", "declare": "Chaque", "rest": "Sarah",
         "her_house": "Si", "agreed": "sauf", "slider": "plus", "tax": "Et", "box7db": "Case",
         "keeps": "elle", "rules2027": "Pour", "check": "Vérifie", "value": "Si", "end": "Et"}
# mots affichés autrement dans les sous-titres (sigles, ponctuation perdue par la synthèse : elle coupe les groupes)
SHOW = {(0, "gratuitement"): "gratuitement?", (4, "ça"): "ça:", (4, "C.M.G.,"): "CMG,", (5, "C.M.G."): "CMG",
        (7, "piège"): "piège:", (8, "Combien"): "Combien?", (8, "Sarah"): "Sarah:", (9, "alors"): "alors?",
        (10, "2027"): "2027:", (11, "tricher"): "tricher:"}


# ---------- personnages ----------
def talk(V, tt, k, rest):
    lt = tt - V.STARTS[k]
    for _, a, b in V.CLIPS[k]["words"]:
        if a - 0.02 <= lt <= b + 0.02: return ("o", "big", "flat", "o")[int(tt * 11) % 4]
    return rest


def sarah(d, x, feet, h=440, eyes="dot", mouth="smile", look=0.0, bag=True, **kw):
    """Sarah, aide-soignante : tunique sarcelle, badge, sac en bandoulière (elle part travailler)."""
    hx, hy, r = person(d, x, feet, h, "sarah", eyes, mouth, look, "long", HAIR_S, **kw)
    sh = feet - 0.88 * h + kw.get("bob", 0.0); sw = 0.195 * h
    bx, by = x + sw * 0.5, sh + 0.2 * h
    d.rounded_rectangle([bx - sw * 0.2, by - sw * 0.13, bx + sw * 0.2, by + sw * 0.13], 4, fill=(250, 250, 246), outline=(30, 90, 90), width=2)
    d.rectangle([bx - sw * 0.03, by - sw * 0.09, bx + sw * 0.03, by + sw * 0.09], fill=(200, 60, 60)); d.rectangle([bx - sw * 0.09, by - sw * 0.03, bx + sw * 0.09, by + sw * 0.03], fill=(200, 60, 60))
    if bag:   # sangle en diagonale + sac sur la hanche
        d.line([(x - sw * 0.75, sh + 4), (x + sw * 0.9, sh + 0.55 * h)], fill=(120, 74, 52), width=max(3, int(h * 0.018)))
        d.rounded_rectangle([x + sw * 0.75, sh + 0.5 * h, x + sw * 1.55, sh + 0.72 * h], int(h * 0.03), fill=(150, 92, 62), outline=(110, 66, 44), width=3)
    return hx, hy, r


def martine(d, x, feet, h=400, eyes="dot", mouth="smile", look=0.0, **kw):
    """Martine, la grand-mère : cardigan prune, cheveux gris en chignon, lunettes."""
    hx, hy, r = person(d, x, feet, h, "martine", eyes, mouth, look, "bob", HAIR_M, glasses=True, **kw)
    d.ellipse([hx - r * 0.42, hy - r * 1.46, hx + r * 0.42, hy - r * 0.78], fill=HAIR_M, outline=(186, 184, 190), width=2)
    sh = feet - 0.88 * h + kw.get("bob", 0.0); sw = 0.195 * h
    for j in range(3): d.ellipse([x - 5, sh + 0.12 * h + j * 0.09 * h - 5, x + 5, sh + 0.12 * h + j * 0.09 * h + 5], fill=(236, 220, 200))   # boutons du gilet
    return hx, hy, r


def toddler(d, x, base, s=1.0, t=0.0, mood="happy", look=0.0, arms=0.0, block=True):
    """Léo, 2 ans, assis par terre (vu de face) : grosse tête, salopette, baskets. base = sol ; arms 0 → 1 : bras levés."""
    skin, hair, shirt, denim = (224, 178, 142), (112, 76, 50), (246, 196, 84), (78, 116, 170)
    w = lambda v: max(2, int(v * s))
    for sg in (-1, 1):   # jambes en V, vers nous
        d.line([(x + sg * 20 * s, base - 34 * s), (x + sg * 66 * s, base - 12 * s)], fill=denim, width=w(36))
        d.ellipse([x + sg * 66 * s - 20 * s, base - 30 * s, x + sg * 66 * s + 20 * s, base + 4 * s], fill=(250, 250, 250), outline=(200, 70, 60), width=w(4))
    d.rounded_rectangle([x - 50 * s, base - 122 * s, x + 50 * s, base - 22 * s], int(32 * s), fill=shirt)
    for j in range(3): d.line([(x - 46 * s, base - 108 * s + j * 22 * s), (x + 46 * s, base - 108 * s + j * 22 * s)], fill=(236, 172, 70), width=w(5))
    d.rounded_rectangle([x - 36 * s, base - 88 * s, x + 36 * s, base - 22 * s], int(14 * s), fill=denim)
    for sg in (-1, 1): d.line([(x + sg * 30 * s, base - 86 * s), (x + sg * 36 * s, base - 120 * s)], fill=denim, width=w(9))
    d.rounded_rectangle([x - 14 * s, base - 74 * s, x + 14 * s, base - 54 * s], int(5 * s), fill=(64, 98, 150))
    # bras : au repos, les mains tiennent un cube devant ; arms → 1 : bras levés (joie)
    lift = arms
    hands = []
    for sg in (-1, 1):
        sx, sy = x + sg * 44 * s, base - 110 * s
        hx_, hy_ = x + sg * (24 + 34 * lift) * s, base - (58 + 100 * lift) * s + 3 * s * math.sin(t * 5 + sg)
        d.line([(sx, sy), (hx_, hy_)], fill=shirt, width=w(24))
        d.ellipse([hx_ - 13 * s, hy_ - 13 * s, hx_ + 13 * s, hy_ + 13 * s], fill=skin); hands.append((hx_, hy_))
    if block and lift < 0.4:
        cx, cy = (hands[0][0] + hands[1][0]) / 2, (hands[0][1] + hands[1][1]) / 2 - 6 * s
        d.rectangle([cx - 17 * s, cy - 17 * s, cx + 17 * s, cy + 17 * s], fill=(214, 70, 70), outline=(160, 44, 44), width=w(3))
        d.text((cx, cy), "A", font=font(max(8, int(22 * s))), fill=WHITE, anchor="mm")
    # tête
    bob = 2.5 * s * math.sin(t * 3.1)
    hx, hy, r = x + look * 5 * s, base - 170 * s + bob, 54 * s
    for sg in (-1, 1): d.ellipse([hx + sg * r * 0.95 - 10 * s, hy - 8 * s, hx + sg * r * 0.95 + 10 * s, hy + 14 * s], fill=skin)
    d.ellipse([hx - r, hy - r * 0.95, hx + r, hy + r * 0.98], fill=skin)
    d.chord([hx - r * 0.98, hy - r * 1.0, hx + r * 0.98, hy + r * 0.05], 180, 360, fill=hair)
    d.ellipse([hx - 12 * s, hy - r * 1.18, hx + 14 * s, hy - r * 0.8], fill=hair)   # mèche
    ex, ey, es = r * 0.38, hy + r * 0.12, 8.5 * s
    blink = (t % 3.7) < 0.13
    for sg in (-1, 1):
        cx = hx + sg * ex + look * 3 * s
        if blink or mood == "sleep": d.line([(cx - es, ey + 2 * s), (cx + es, ey + 2 * s)], fill=INK, width=w(4))
        else:
            d.ellipse([cx - es, ey - es * 1.15, cx + es, ey + es * 1.15], fill=(250, 250, 248))
            d.ellipse([cx - es * 0.62 + look * 2 * s, ey - es * 0.75, cx + es * 0.62 + look * 2 * s, ey + es * 0.75], fill=INK)
            d.ellipse([cx - es * 0.25 + look * 2 * s, ey - es * 0.6, cx + es * 0.1 + look * 2 * s, ey - es * 0.25], fill=WHITE)
        d.ellipse([cx - 12 * s, ey + 14 * s, cx + 12 * s, ey + 26 * s], fill=(240, 150, 140))   # joues
    my = hy + r * 0.56
    if mood == "laugh": d.chord([hx - 14 * s, my - 8 * s, hx + 14 * s, my + 14 * s], 0, 180, fill=(140, 50, 50))
    elif mood == "o": d.ellipse([hx - 6 * s, my - 6 * s, hx + 6 * s, my + 8 * s], fill=(140, 50, 50))
    else: d.arc([hx - 13 * s, my - 10 * s, hx + 13 * s, my + 8 * s], 20, 160, fill=(150, 70, 60), width=w(4))
    return hx, hy, r


# ---------- petits accessoires ----------
def pop_k(a, dur=0.25):   # facteur d'apparition (0 → 1 avec léger dépassement)
    if a <= 0: return 0.0
    return back(a / dur) if a < dur else 1.0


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


def txt(d, s, x, y, size, col=WHITE, anchor="mm"):
    d.text((x, y), s, font=font(size), fill=col, anchor=anchor, stroke_width=max(2, size // 10), stroke_fill=(16, 18, 28))


def check_mark(d, x, y, r, p=1.0, col=MINT):   # pastille verte cochée (p : 0 → 1, le trait se dessine)
    if p <= 0: return
    k = pop_k(p * 0.25); rr = r * k
    d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=col, outline=WHITE, width=max(2, int(r * 0.12)))
    q = min(1.0, p * 1.6)
    pts = [(x - r * 0.45, y + r * 0.02), (x - r * 0.1, y + r * 0.38), (x + r * 0.5, y - r * 0.35)]
    if q < 0.4: pts = [pts[0], (pts[0][0] + (pts[1][0] - pts[0][0]) * q / 0.4, pts[0][1] + (pts[1][1] - pts[0][1]) * q / 0.4)]
    else: u = (q - 0.4) / 0.6; pts = [pts[0], pts[1], (pts[1][0] + (pts[2][0] - pts[1][0]) * u, pts[1][1] + (pts[2][1] - pts[1][1]) * u)]
    d.line(pts, fill=WHITE, width=max(3, int(r * 0.28)), joint="curve")


def heart(d, x, y, s=1.0, col=(232, 84, 104)):
    d.ellipse([x - 40 * s, y - 34 * s, x + 2 * s, y + 8 * s], fill=col); d.ellipse([x - 2 * s, y - 34 * s, x + 40 * s, y + 8 * s], fill=col)
    d.polygon([(x - 38 * s, y - 4 * s), (x + 38 * s, y - 4 * s), (x, y + 44 * s)], fill=col)


def wallet(d, x, y, s=1.0, open_=1.0):   # porte-monnaie vide (« je peux pas ») : ouvert, rien dedans
    d.rounded_rectangle([x - 70 * s, y - 34 * s, x + 70 * s, y + 46 * s], int(14 * s), fill=(150, 96, 66), outline=(104, 64, 42), width=max(2, int(4 * s)))
    lip = 34 * s * open_
    d.rounded_rectangle([x - 62 * s, y - 34 * s - lip, x + 62 * s, y - 20 * s], int(10 * s), fill=(176, 116, 82), outline=(104, 64, 42), width=max(2, int(3 * s)))
    d.rectangle([x - 54 * s, y - 24 * s, x + 54 * s, y - 14 * s], fill=(70, 40, 30))
    for j in range(3):   # trois petits points de poussière qui s'envolent
        a = (E.NOW * 1.3 + j * 0.33) % 1.0
        d.ellipse([x - 20 * s + j * 20 * s - 4 * s, y - 40 * s - a * 70 * s - 4 * s, x - 20 * s + j * 20 * s + 4 * s, y - 40 * s - a * 70 * s + 4 * s], fill=(200, 190, 176))


def paper(d, x, y, s, title, col, lines=5, sign=0.0, rot_shadow=True):
    """Feuille (contrat, lettre, formulaire) : bandeau de titre, lignes ; sign 0 → 1 : la signature se trace en bas."""
    w, h = 170 * s, 230 * s
    if rot_shadow: d.rounded_rectangle([x - w + 8 * s, y - h + 10 * s, x + w + 8 * s, y + h + 10 * s], int(12 * s), fill=(60, 50, 44))
    d.rounded_rectangle([x - w, y - h, x + w, y + h], int(12 * s), fill=(252, 250, 244))
    d.rounded_rectangle([x - w, y - h, x + w, y - h + 70 * s], int(12 * s), fill=col); d.rectangle([x - w, y - h + 40 * s, x + w, y - h + 70 * s], fill=col)
    f = 30
    while font(int(f * s)).getlength(title) > 2 * w - 30 * s and f > 12: f -= 2
    d.text((x, y - h + 36 * s), title, font=font(max(8, int(f * s))), fill=WHITE, anchor="mm")
    for j in range(lines):
        yy = y - h + (104 + j * 34) * s
        d.line([(x - w + 26 * s, yy), (x + w - (26 + 50 * (j % 2)) * s, yy)], fill=(196, 198, 206), width=max(2, int(6 * s)))
    yl = y + h - 50 * s
    d.line([(x + 10 * s, yl), (x + w - 24 * s, yl)], fill=(150, 150, 160), width=max(2, int(3 * s)))
    if sign > 0:   # paraphe qui se trace
        pts = [(x + 20 * s + i * 6 * s, yl - 16 * s - 14 * s * math.sin(i * 0.9) - (8 * s if i % 5 == 0 else 0)) for i in range(int(22 * min(1.0, sign)) + 1)]
        if len(pts) > 1: d.line(pts, fill=(40, 60, 140), width=max(2, int(4 * s)), joint="curve")
    return x - w, y - h, x + w, y + h


def laptop(d, x, base, s=1.0, screen=None):   # ordinateur portable ouvert, posé sur la table ; screen(d, x0, y0, x1, y1)
    w, h = 190 * s, 150 * s
    d.polygon([(x - w - 18 * s, base), (x + w + 18 * s, base), (x + w, base - 16 * s), (x - w, base - 16 * s)], fill=(176, 180, 190))
    x0, y0, x1, y1 = x - w + 12 * s, base - 16 * s - 2 * h, x + w - 12 * s, base - 22 * s
    d.rounded_rectangle([x0 - 12 * s, y0 - 12 * s, x1 + 12 * s, y1 + 6 * s], int(12 * s), fill=(60, 64, 76))
    d.rectangle([x0, y0, x1, y1], fill=(236, 240, 248))
    if screen: screen(d, x0, y0, x1, y1)
    return x0, y0, x1, y1


def phone_flat(d, x, y, s=1.0, screen=None):   # téléphone debout (vu de face), écran dessiné par screen(d, x0, y0, x1, y1)
    w, h = 64 * s, 128 * s
    d.rounded_rectangle([x - w, y - h, x + w, y + h], int(18 * s), fill=(36, 38, 48))
    x0, y0, x1, y1 = x - w + 8 * s, y - h + 18 * s, x + w - 8 * s, y + h - 14 * s
    d.rectangle([x0, y0, x1, y1], fill=(240, 242, 248))
    if screen: screen(d, x0, y0, x1, y1)
    return x0, y0, x1, y1


def warn_sign(d, x, y, s=1.0):   # panneau « attention »
    d.polygon([(x, y - 92 * s), (x + 100 * s, y + 70 * s), (x - 100 * s, y + 70 * s)], fill=(250, 200, 50), outline=(30, 26, 24))
    d.polygon([(x, y - 66 * s), (x + 76 * s, y + 56 * s), (x - 76 * s, y + 56 * s)], outline=(30, 26, 24), fill=(250, 200, 50))
    d.rounded_rectangle([x - 9 * s, y - 34 * s, x + 9 * s, y + 20 * s], int(6 * s), fill=(30, 26, 24))
    d.ellipse([x - 10 * s, y + 30 * s, x + 10 * s, y + 50 * s], fill=(30, 26, 24))


def magnifier(d, x, y, s=1.0):
    d.line([(x + 40 * s, y + 40 * s), (x + 96 * s, y + 96 * s)], fill=(110, 76, 50), width=max(4, int(22 * s)))
    d.ellipse([x - 62 * s, y - 62 * s, x + 62 * s, y + 62 * s], fill=(214, 236, 248), outline=(60, 64, 76), width=max(3, int(12 * s)))
    d.arc([x - 40 * s, y - 40 * s, x + 20 * s, y + 20 * s], 190, 260, fill=WHITE, width=max(2, int(8 * s)))


def mini_clock(d, x, y, r, hours=9.0):
    d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE, outline=(60, 64, 76), width=max(3, int(r * 0.12)))
    for j in range(12):
        a = j * math.pi / 6; d.line([(x + math.sin(a) * r * 0.78, y - math.cos(a) * r * 0.78), (x + math.sin(a) * r * 0.9, y - math.cos(a) * r * 0.9)], fill=(60, 64, 76), width=max(2, int(r * 0.05)))
    ah, am = hours / 12 * 2 * math.pi, (hours % 1) * 2 * math.pi
    d.line([(x, y), (x + math.sin(ah) * r * 0.5, y - math.cos(ah) * r * 0.5)], fill=INK, width=max(3, int(r * 0.1)))
    d.line([(x, y), (x + math.sin(am) * r * 0.75, y - math.cos(am) * r * 0.75)], fill=INK, width=max(2, int(r * 0.07)))


def bar(d, x, base, w, hgt, col, k=1.0):
    if k <= 0.01: return
    top = base - hgt * ease(k)
    d.rounded_rectangle([x - w / 2, top, x + w / 2, base], 12, fill=col)
    d.rectangle([x - w / 2, max(top, base - 14), x + w / 2, base], fill=col)


# ---------- écrans de la télé (720 × 1280 ; rien d'important entre y = 880 et 1060 : nom et sous-titres) ----------
def tv_bg(im):
    d = ImageDraw.Draw(im)
    for y in range(0, H, 8): d.rectangle([0, y, W, y + 8], fill=(int(44 + 26 * y / H), int(56 + 26 * y / H), int(86 + 30 * y / H)))
    for x in range(0, W, 90): d.line([(x, 0), (x, H)], fill=(58, 72, 104), width=1)
    for y in range(0, H, 90): d.line([(0, y), (W, y)], fill=(58, 72, 104), width=1)
    return d


def tv_aid(V, im, tt):   # « Pourtant, une aide existe pour ça. »
    d = tv_bg(im); T = V.T
    a = tt - T(4, "aide") + 0.1
    k = pop_k(a, 0.3)
    if k > 0.05:   # une maison, un enfant dedans, une pièce dorée
        cx, cy, s = 360, 530, k
        d.polygon([(cx - 170 * s, cy - 40 * s), (cx, cy - 190 * s), (cx + 170 * s, cy - 40 * s)], fill=(236, 120, 96))
        d.rectangle([cx - 135 * s, cy - 40 * s, cx + 135 * s, cy + 150 * s], fill=(250, 240, 224))
        d.ellipse([cx - 44 * s, cy - 10 * s, cx + 44 * s, cy + 78 * s], fill=(224, 178, 142))
        d.chord([cx - 44 * s, cy - 12 * s, cx + 44 * s, cy + 40 * s], 180, 360, fill=(112, 76, 50))
        for sg in (-1, 1): d.ellipse([cx + sg * 16 * s - 6 * s, cy + 26 * s, cx + sg * 16 * s + 6 * s, cy + 38 * s], fill=INK)
        d.arc([cx - 14 * s, cy + 40 * s, cx + 14 * s, cy + 60 * s], 20, 160, fill=(150, 70, 60), width=max(2, int(4 * s)))
        d.rounded_rectangle([cx - 60 * s, cy + 80 * s, cx + 60 * s, cy + 150 * s], int(20 * s), fill=(246, 196, 84))
    b = tt - T(4, "existe")
    kb = pop_k(b)
    if kb > 0.05:
        cx, cy, r = 540, 650, 66 * kb
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD, outline=(160, 120, 40), width=6)
        d.text((cx, cy + 2), "€", font=font(max(8, int(80 * kb))), fill=(120, 84, 24), anchor="mm")
    E.slam_text(im, "UNE AIDE", 360, 190, a - 0.05, 92, WHITE, -3)
    tag(im, "EXISTE", 360, 300, b, GOLD, INK, 44, 2)
    tag(im, "POUR LA GARDE", 360, 770, tt - T(4, "ça"), (70, 84, 118), WHITE, 34, -2)


def tv_cmg(V, im, tt):   # la fiche du CMG se remplit : sigle, nom complet, puis les conditions (âge, travail)
    d = tv_bg(im); T = V.T
    a = tt - T(4, "CMG") + 0.06
    k = pop_k(a, 0.3)
    if k > 0.05:
        d.rounded_rectangle([60, 70, 660, 420], 34, fill=(250, 246, 236), outline=GOLD, width=6)
        f = font(max(8, int(170 * k)))
        d.text((360, 190), "CMG", font=f, fill=(46, 66, 120), anchor="mm")
    for j, line in enumerate(("COMPLÉMENT DE LIBRE CHOIX", "DU MODE DE GARDE")):
        b = tt - T(4, "complément") - j * 0.25
        if b > 0:
            kk = min(1.0, b / 0.2); d.text((360, 318 + j * 46), line, font=font(34), fill=tuple(int(250 + (v - 250) * kk) for v in (60, 64, 80)), anchor="mm")
    # conditions (cases à cocher)
    rows = [("ENFANT DE MOINS DE 6 ANS", "six", "ans,", 540), ("UN TRAVAIL", "toi", "travailliez.", 760)]
    for txt_, w0, w1, y in rows:
        b = tt - T(4, w0) + 0.05
        if b <= 0: continue
        kk = pop_k(b)
        d.rounded_rectangle([60, y - 58 * kk, 660, y + 58 * kk], 24, fill=(250, 246, 236))
        P.checkbox(d, 118, y, 30 * kk, (tt - T(4, w1)) / 0.3)
        f = 38
        while font(f).getlength(txt_) > 470: f -= 2
        d.text((160, y), txt_, font=font(max(8, int(f * kk))), fill=INK, anchor="lm")
    b = tt - T(4, "douze")
    if b > 0:
        kk = pop_k(b); d.rounded_rectangle([120, 618, 660, 676], 18, fill=(255, 228, 160))
        d.text((390, 647), "OU 12 ANS SI TU L'ÉLÈVES SEUL", font=font(max(8, int(27 * kk))), fill=INK, anchor="mm")
    b = tt - T(4, "toi")
    if b > 0:
        kk = pop_k(b); d.rounded_rectangle([120, 838, 660, 896], 18, fill=(255, 228, 160))
        d.text((390, 867), "TOI OU TON CONJOINT", font=font(max(8, int(30 * kk))), fill=INK, anchor="mm")


TV = {"aid": tv_aid, "cmg": tv_cmg}


# ---------- la vue par la fenêtre : la rue le matin, la maison de Martine en face ----------
HOUSE = (360, 700)        # maison de Martine : centre, pied de façade (coordonnées de la scène 720 × 1280)
STREET = 760


def street(V, im, tt, live=True):
    d = ImageDraw.Draw(im)
    for y in range(0, STREET, 6):   # ciel du matin
        k = y / STREET; d.rectangle([0, y, W, y + 6], fill=tuple(int(a + (b - a) * k) for a, b in zip((150, 196, 236), (252, 230, 200))))
    g = E.glow_layer(lambda q: q.ellipse([470, 150, 760, 440], fill=(255, 240, 190, 150)), 40); im.paste(g, (0, 0), g)
    d = ImageDraw.Draw(im); d.ellipse([570, 250, 650, 330], fill=(255, 244, 200))
    r = random.Random(5)
    for j in range(9):   # immeubles du fond, dans la brume
        x = j * 86 - 20; hh = r.randint(180, 330)
        d.rectangle([x, STREET - hh, x + 80, STREET], fill=(196, 196, 214))
        for wy in range(STREET - hh + 18, STREET - 30, 34):
            for wx in (x + 12, x + 46): d.rectangle([wx, wy, wx + 20, wy + 18], fill=(214, 216, 232))
    # la maison de Martine (en face) : façade crème, toit rouge, porte verte, jardinet
    cx, base = HOUSE; w, h = 300, 220
    d.rectangle([cx - w / 2, base - h, cx + w / 2, base], fill=(246, 232, 206), outline=(196, 176, 150), width=3)
    d.polygon([(cx - w / 2 - 34, base - h + 4), (cx, base - h - 150), (cx + w / 2 + 34, base - h + 4)], fill=(196, 84, 64))
    d.rectangle([cx + 70, base - h - 120, cx + 104, base - h - 50], fill=(160, 70, 54))
    d.rounded_rectangle([cx - 36, base - 120, cx + 36, base], 8, fill=(70, 130, 96)); d.ellipse([cx + 18, base - 66, cx + 28, base - 56], fill=GOLD)
    for sx in (-1, 1):
        d.rectangle([cx + sx * 100 - 36, base - h + 50, cx + sx * 100 + 36, base - h + 120], fill=(206, 228, 246), outline=WHITE, width=5)
        d.line([(cx + sx * 100, base - h + 50), (cx + sx * 100, base - h + 120)], fill=WHITE, width=4)
    for x in range(int(cx - w / 2 - 30), int(cx + w / 2 + 40), 22): d.rectangle([x, base - 40, x + 10, base], fill=WHITE)
    d.rectangle([cx - w / 2 - 30, base - 34, cx + w / 2 + 40, base - 28], fill=WHITE)
    for tx in (70, 650):   # arbres
        d.rectangle([tx - 10, STREET - 120, tx + 10, STREET], fill=(120, 86, 60)); d.ellipse([tx - 70, STREET - 280, tx + 70, STREET - 100], fill=(96, 156, 96))
    d.rectangle([0, STREET, W, STREET + 40], fill=(214, 206, 196)); d.rectangle([0, STREET + 40, W, H], fill=(96, 98, 110))   # trottoir, rue
    for j in range(7): d.rectangle([150 + j * 64, STREET + 120, 186 + j * 64, STREET + 330], fill=(236, 236, 240))         # passage piéton
    d.rectangle([0, STREET + 40, W, STREET + 48], fill=(176, 170, 162))
    if not live: return im
    # Martine emmène Léo chez elle (« Si Léo va chez sa grand-mère ») : petits personnages qui traversent
    E.NOW = tt
    a0, a1 = V.T(7, "Si") - 0.1, V.T(7, "grand-mère,") + 0.45
    u = min(1.0, max(0.0, (tt - a0) / (a1 - a0))); u = u * u * (3 - 2 * u)
    if tt > a0 - 0.5:
        x0, y0, x1, y1 = 120, 1200, cx - 70, base - 8
        mx, my = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
        sc = 0.55 + 0.45 * u   # ils s'éloignent : plus petits vers la maison
        walking = 0 < u < 1
        person(d, mx, my - 0.32 * 150 * (1.3 - 0.3 * u) * sc, 150 * sc, "martine", "dot", "smile", 0.6, "bob", HAIR_M, bob=6 * abs(math.sin(tt * 9)) if walking else 0.0)
        toddler(d, mx + 66 * sc, my + 4, 0.42 * sc, tt, "happy", 0.6, 0.0, block=False)
    return im


def win_tags(V, im, tt, plan):   # étiquettes posées sur la vue (coordonnées de la scène)
    T = V.T; d = ImageDraw.Draw(im); cx, base = HOUSE
    tag(im, "CHEZ MARTINE", cx, base - 420, tt - T(7, "grand-mère,"), MAC, WHITE, 36, -3)
    a = tt - T(7, "d'aide…")
    fx = 1.0 if plan != "agreed" else max(0.0, 1.0 - (tt - T(7, "sauf")) / 0.3)   # la croix s'efface sur « sauf »
    if a > 0 and fx > 0:
        lay = im.copy(); q = ImageDraw.Draw(lay)
        E.cross(q, cx, base - 120, 190, a / 0.18)
        stamp(lay, "PAS D'AIDE", cx, base - 250, a - 0.12, RECRED, 50, -10)
        im.paste(Image.blend(im, lay, fx))
    if plan == "agreed":
        b = tt - T(7, "assistante")
        kb = pop_k(b)
        if kb > 0.05:
            x0, x1, y0, y1 = 70, 650, 230, 400   # sous « SAUF » ; rien au-dessus de y 140 à l'écran (la vue ne monte pas plus haut que la scène)
            d = ImageDraw.Draw(im)
            d.rounded_rectangle([360 - (360 - x0) * kb, y0, 360 + (x1 - 360) * kb, y1], 30, fill=(250, 248, 240), outline=MINT, width=7)
            d.text((390, 282), "ASSISTANTE MATERNELLE", font=font(max(8, int(34 * kb))), fill=INK, anchor="mm")
            d.text((390, 348), "AGRÉÉE", font=font(max(8, int(52 * kb))), fill=(40, 130, 90), anchor="mm")
            check_mark(d, 118, 316, 44, (tt - T(7, "agréée.")) / 0.35)
        tag(im, "SAUF", 360, 172, tt - T(7, "sauf"), WHITE, INK, 34, -3)


# ---------- assemblage des scènes plein écran (pour les cadres de l'appartement) ----------
def scene_raw(V, name, im, lt, dur, tt, s0):
    E.NOW = tt
    if name in TV: TV[name](V, im, tt)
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


V = SerieVideo("audio_X36", PLAN_DEF, KEYW, scene, hold=HOLD, end=1.2, bpm=86)
V.recut = False
V.light = True
# sous-titres : sigles et ponctuation (« CMG », « 7DB ») ; « sept » + « D.B. » ne font plus qu'un mot
for _k, _c in enumerate(V.CLIPS):
    _ws = [list(w) for w in _c["words"]]
    for _w in _ws:
        if (_k, _w[0]) in SHOW: _w[0] = SHOW[(_k, _w[0])]
    for _i in range(len(_ws) - 1):
        if _ws[_i][0] == "sept" and _ws[_i + 1][0] == "D.B.": _ws[_i] = ["7DB.", _ws[_i][1], _ws[_i + 1][2]]; del _ws[_i + 1]; break
    _c["words"] = [tuple(w) for w in _ws]
for _j, (_s0, _n, _k, _e) in enumerate(V.PLANS):   # chaque plan commence bien sur le mot prévu
    if _n in FIRST:
        _w = min(V.CLIPS[_k]["words"], key=lambda w: abs(V.STARTS[_k] + w[1] - 0.05 - _s0))
        assert _w[0] == FIRST[_n], (_n, _w[0], FIRST[_n])

if __name__ == "__main__":
    print(f"{V.TOTAL:.2f} s")
    for s0, n, k, e in V.PLANS: print(f"{s0:6.2f} {e:6.2f} {e - s0:5.2f}  {n}")
    for k in range(V.NS): print(k, round(V.STARTS[k], 2), " ".join(f"{w}@{V.STARTS[k] + a:.2f}" for w, a, b in V.CLIPS[k]["words"]))
