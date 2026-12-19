"""EXPLIQUÉ n° 33, format SÉRIE : « Boursier ? Pour la CAF, ça ne suffit pas. » (19/12/2026).
Histoire inventée : Kenza et Rayan, étudiants boursiers en colocation. 11 répliques (audio_X37) :
MR SECK = Kev, Kenza = Léa, Rayan = Zak. Voix générées le 19/12/2026 (816 crédits ElevenLabs).
Si une voix change : supprimer audio_X37/_tight/ (cache).

Ce module donne le minutage (V), les personnages, les accessoires et la page « Mon Compte » montrée dans l'écran
de Kenza (un portail du décor). La vidéo est montée par render_R33_maison.py (un seul lieu, la caméra s'y promène,
D-016 à D-023). Pas de CTA (consigne du 17/12/2026 : « Enlève le cta »).

Faits affichés (sources en légende seulement, jamais sur l'image ; pages officielles lues le 19/12/2026) :
- déclaration du maintien du statut de boursier avant le 22 janvier 2027 ; sans déclaration, enregistrement
  automatique comme non-boursier et aide au logement qui baisse en janvier ; démarche dans l'appli ou sur caf.fr,
  « Mon compte », clic sur l'alerte, statut boursier ou non boursier (communiqué CAF du 1er décembre 2026) ;
- chaque année, de décembre à janvier (communiqué du 9 décembre 2025 ; Caf de la Gironde) ;
- forfait de ressources des étudiants, minoré pour les boursiers (brochure du ministère, § 5.5 ; CCH R. 822-20) ;
- montants 2026 en location : 6 900 € (boursier), 8 600 € (non boursier) (Caf du Lot-et-Garonne, juin 2026).
Aucun montant de perte n'est affiché : il dépend du loyer et de la situation. La page « Mon Compte » est un dessin
générique (pas de logo, pas de copie de l'écran réel). Tout est dessiné par code (D-001).
"""
import math
from PIL import Image, ImageDraw
from render_R14 import *
import render_R09 as R9
import light_kit as LK

R9.SUITS["kenza"] = (204, 148, 56); R9.SKINS["kenza"] = (190, 136, 102)
R9.SUITS["rayan"] = (58, 78, 128); R9.SKINS["rayan"] = (150, 104, 74)
HAIR_K, HAIR_R = (38, 26, 22), (24, 20, 18)

SPK = ["vo", "vo", "rayan", "kenza", "vo", "vo", "vo", "rayan", "kenza", "vo", "vo"]
NAME = {"kenza": "KENZA", "rayan": "RAYAN", "vo": "MR SECK"}
NCOL = {"kenza": (240, 200, 120), "rayan": (150, 176, 230), "vo": (214, 190, 130)}
KAC, RAC = (196, 132, 40), (58, 84, 150)        # couleur de Kenza, couleur de Rayan (étiquettes)
UIB = (38, 92, 158)                             # bleu neutre de la page « Mon Compte » (pas le logo de la CAF)
ALR = (214, 52, 52)                             # rouge de l'alerte

KEYW = {"boursier", "boursiers", "logement", "crous", "caf", "suffit", "22", "janvier", "baisse", "kenza", "rayan",
        "colocation", "alerte", "zappe", "mauvaise", "vrais", "revenus", "forfait", "bas", "haute", "hiver", "confirmer",
        "non-boursier", "haut", "basse", "apl", "als", "2026", "6 900", "8 600", "1 700", "centime", "logement-foyer",
        "règle", "zappé", "ensemble", "l'appli", "caf.fr", "compte", "l'alerte", "statut", "déclaration", "hasard",
        "bourse", "confirmé", "année", "limite"}
HOLD = {k: 0.12 for k in range(11)}
HOLD.update({0: 0.3, 1: 0.15, 3: 0.35, 4: 0.3, 5: 0.2, 6: 0.3, 7: 0.15, 8: 0.4, 9: 0.3})

# Fragments cherchés dans les mots enregistrés (sans tenir compte des majuscules ; « nth » = n-ième mot qui contient
# le fragment). Attention : « six » est aussi dans « vingt-six », « que » dans « Chaque ».
PLAN_DEF = [(0, None, 1, "hook"), (0, "Le", 1, "crous"), (0, "mais", 1, "notenough"), (0, "Sans", 1, "deadline"),
            (1, None, 1, "duo"), (1, "Tous", 1, "both"), (1, "décembre", 1, "alert"),
            (2, None, 1, "rayan_says"),
            (3, None, 1, "kenza_says"),
            (4, None, 1, "zap"), (4, "Mauvaise", 1, "badidea"), (4, "Pour", 1, "realinc"), (4, "elle", 1, "forfait"),
            (4, "Et", 1, "lower"), (4, "Plus", 2, "seesaw"),
            (5, None, 1, "winter"), (5, "Sans", 1, "noanswer"), (5, "forfait", 1, "flip"), (5, "Que", 2, "aplals"),
            (6, None, 1, "amounts"), (6, "six", 2, "bar1"), (6, "huit", 1, "bar2"), (6, "C'est", 1, "gap"),
            (6, "sans", 2, "nocent"), (6, "logement-foyer", 1, "foyer"),
            (7, None, 1, "rayan_shock"),
            (8, None, 1, "together"),
            (9, None, 1, "app"), (9, "tu", 1, "clickalert"), (9, "et", 1, "status"), (9, "Boursier", 1, "yes"),
            (9, "Non-boursier", 1, "honest"),
            (10, None, 1, "crous_end"), (10, "L'aide", 1, "caf_end"), (10, "Et", 1, "confirmed"), (10, "Chaque", 1, "end")]
# mot attendu au début de chaque plan, après les corrections de sous-titres ci-dessous (vérifié au chargement)
FIRST = {"crous": "Le", "notenough": "mais", "deadline": "Sans", "both": "Tous", "alert": "décembre,",
         "zap": "Rayan", "badidea": "Mauvaise", "realinc": "Pour", "forfait": "elle", "lower": "Et", "seesaw": "Plus",
         "noanswer": "Sans", "flip": "forfait", "aplals": "Que", "bar1": "6 900", "bar2": "8 600", "gap": "C'est",
         "nocent": "sans", "foyer": "logement-foyer,", "clickalert": "tu", "status": "et", "yes": "Boursier",
         "honest": "Non-boursier", "caf_end": "L'aide", "confirmed": "Et", "end": "Chaque"}
# ponctuation perdue par la synthèse (elle coupe les groupes de sous-titres) et sigles
SHOW = {(0, "logement"): "logement?", (2, "bourse"): "bourse!", (3, "sûr"): "sûr?", (4, "revenus"): "revenus:",
        (5, "non-boursier"): "non-boursier:", (5, "l'A.P.L."): "l'APL", (5, "l'A.L.S."): "l'ALS.",
        (6, "location"): "location:", (7, "plus"): "plus?", (7, "alerte"): "alerte?", (9, "sinon"): "sinon:"}
# nombres dits en lettres, montrés en chiffres (plusieurs mots → un seul)
MERGE = [(0, ("vingt-deux",), "22"), (6, ("deux", "mille", "vingt-six,"), "2026,"), (6, ("six", "mille", "neuf", "cents"), "6 900"),
         (6, ("huit", "mille", "six", "cents"), "8 600"), (6, ("mille", "sept", "cents"), "1 700"),
         (7, ("Mille", "sept", "cents"), "1 700"), (9, ("caf", "point", "fr,"), "caf.fr,")]


# ---------- personnages ----------
def talk(V, tt, k, rest):
    lt = tt - V.STARTS[k]
    for _, a, b in V.CLIPS[k]["words"]:
        if a - 0.02 <= lt <= b + 0.02: return ("o", "big", "flat", "o")[int(tt * 11) % 4]
    return rest


def hoodie(d, x, feet, h, col, pocket=True, phones=False):
    """Sweat à capuche par-dessus le buste de person() : on cache le col en V, capuche autour du cou, cordons, poche."""
    H_ = h * 1.5; fp = feet + h * 0.32; sh = fp - H_ * 0.80; hip = fp - H_ * 0.46; sw = H_ * 0.13
    dark = tuple(int(v * 0.78) for v in col)
    d.polygon([(x - sw * 0.34, sh - 1), (x + sw * 0.34, sh - 1), (x, sh + H_ * 0.135)], fill=col)
    d.chord([x - sw * 0.62, sh - H_ * 0.075, x + sw * 0.62, sh + H_ * 0.075], 0, 180, fill=dark)
    d.chord([x - sw * 0.40, sh - H_ * 0.05, x + sw * 0.40, sh + H_ * 0.03], 0, 180, fill=tuple(int(v * 0.62) for v in col))
    for sg in (-1, 1):
        x0 = x + sg * sw * 0.16
        d.line([(x0, sh + H_ * 0.03), (x0 + sg * 3, sh + H_ * 0.15)], fill=(244, 240, 232), width=max(2, int(h * 0.008)))
        d.ellipse([x0 + sg * 3 - 4, sh + H_ * 0.15 - 2, x0 + sg * 3 + 4, sh + H_ * 0.15 + 8], fill=(244, 240, 232))
    if pocket:
        d.rounded_rectangle([x - sw * 0.55, hip - H_ * 0.11, x + sw * 0.55, hip - H_ * 0.015], int(sw * 0.18), fill=dark)
    if phones:   # casque autour du cou (Rayan)
        d.arc([x - sw * 0.62, sh - H_ * 0.11, x + sw * 0.62, sh + H_ * 0.07], 200, 340, fill=(30, 30, 36), width=max(4, int(h * 0.02)))
        for sg in (-1, 1):
            d.rounded_rectangle([x + sg * sw * 0.6 - h * 0.03, sh - H_ * 0.04, x + sg * sw * 0.6 + h * 0.03, sh + H_ * 0.035], int(h * 0.02), fill=(40, 40, 48))
    return sh, hip, sw


def kenza(d, x, feet, h=400, eyes="dot", mouth="smile", look=0.0, **kw):
    """Kenza, 20 ans : longs cheveux bruns, sweat moutarde."""
    hx, hy, r = person(d, x, feet, h, "kenza", eyes, mouth, look, "long", HAIR_K, **kw)
    hoodie(d, x, feet + kw.get("bob", 0.0), h, R9.SUITS["kenza"])
    for sg in (-1, 1): d.ellipse([hx + sg * r * 0.9 - 5, hy + r * 0.32, hx + sg * r * 0.9 + 5, hy + r * 0.48], fill=GOLD)   # boucles d'oreilles
    return hx, hy, r


def rayan(d, x, feet, h=400, eyes="dot", mouth="smile", look=0.0, **kw):
    """Rayan, 20 ans : cheveux courts, sweat bleu marine, casque autour du cou."""
    hx, hy, r = person(d, x, feet, h, "rayan", eyes, mouth, look, "short", HAIR_R, **kw)
    hoodie(d, x, feet + kw.get("bob", 0.0), h, R9.SUITS["rayan"], phones=True)
    d.chord([hx - r * 0.95, hy - r * 1.22, hx + r * 0.95, hy - r * 0.2], 180, 360, fill=HAIR_R)   # cheveux un peu plus fournis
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


def warn_tri(d, x, y, s=1.0, col=WHITE, ink=ALR):   # petit triangle « attention »
    d.polygon([(x, y - 22 * s), (x + 25 * s, y + 20 * s), (x - 25 * s, y + 20 * s)], fill=col)
    d.rounded_rectangle([x - 3 * s, y - 9 * s, x + 3 * s, y + 8 * s], int(2 * s) + 1, fill=ink)
    d.ellipse([x - 3.5 * s, y + 11 * s, x + 3.5 * s, y + 18 * s], fill=ink)


def house_icon(d, cx, cy, s=1.0, col=MINT):
    d.polygon([(cx - 80 * s, cy - 10 * s), (cx, cy - 80 * s), (cx + 80 * s, cy - 10 * s)], fill=col)
    d.rectangle([cx - 60 * s, cy - 10 * s, cx + 60 * s, cy + 70 * s], fill=col); d.rectangle([cx - 18 * s, cy + 20 * s, cx + 18 * s, cy + 70 * s], fill=WHITE)


def coin(d, x, y, r, k=1.0):
    r = r * k
    if r < 3: return
    d.ellipse([x - r, y - r, x + r, y + r], fill=GOLD, outline=(160, 120, 40), width=max(2, int(r * 0.1)))
    d.text((x, y + 2), "€", font=font(max(8, int(r * 1.2))), fill=(120, 84, 24), anchor="mm")


def phone_body(d, x, y, s=1.0, tilt=False):
    """Téléphone vu de face (centre x, y) ; renvoie le cadre de l'écran."""
    w, h = 64 * s, 128 * s
    d.rounded_rectangle([x - w, y - h, x + w, y + h], int(18 * s), fill=(30, 32, 40))
    x0, y0, x1, y1 = x - w + 7 * s, y - h + 16 * s, x + w - 7 * s, y + h - 12 * s
    d.rectangle([x0, y0, x1, y1], fill=(244, 245, 249))
    d.rounded_rectangle([x - 18 * s, y - h + 6 * s, x + 18 * s, y - h + 11 * s], int(2 * s) + 1, fill=(60, 62, 72))
    return x0, y0, x1, y1


def phone_ui(d, box, state="alert", who="", p=1.0):
    """Écran « Mon Compte » générique dans un téléphone. state : 'home' (sans alerte), 'alert' (bandeau rouge),
    'done' (bandeau vert « statut confirmé »), 'gone' (le bandeau a été balayé : big_phone dessine la glissade)."""
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y0 + h * 0.17], fill=UIB)
    d.text(((x0 + x1) / 2, y0 + h * 0.085), "MON COMPTE", font=font(max(8, int(w * 0.13))), fill=WHITE, anchor="mm")
    if who: d.text((x0 + w * 0.08, y0 + h * 0.235), "Bonjour " + who, font=font(max(8, int(w * 0.095))), fill=INK, anchor="lm")
    for j in range(3):   # tuiles grises de la page
        yy = y0 + h * (0.58 + j * 0.13)
        d.rounded_rectangle([x0 + w * 0.08, yy, x1 - w * 0.08, yy + h * 0.1], int(w * 0.04), fill=(226, 230, 238))
    if state in ("home", "gone"): return
    bx0, by0, bx1, by1 = x0 + w * 0.05, y0 + h * 0.3, x1 - w * 0.05, y0 + h * 0.52
    d.rounded_rectangle([bx0, by0, bx1, by1], int(w * 0.05), fill=(40, 150, 96) if state == "done" else ALR)
    cy = (by0 + by1) / 2
    if state == "done":
        d.text(((bx0 + bx1) / 2, cy - h * 0.04), "STATUT", font=font(max(8, int(w * 0.14))), fill=WHITE, anchor="mm")
        d.text(((bx0 + bx1) / 2, cy + h * 0.05), "CONFIRMÉ", font=font(max(8, int(w * 0.14))), fill=WHITE, anchor="mm")
    else:
        warn_tri(d, bx0 + w * 0.14, cy - h * 0.035, w / 270)
        d.text((bx0 + w * 0.255, cy - h * 0.035), "ALERTE", font=font(max(8, int(w * 0.15))), fill=WHITE, anchor="lm")
        d.text(((bx0 + bx1) / 2, cy + h * 0.06), "TON STATUT ?", font=font(max(8, int(w * 0.11))), fill=WHITE, anchor="mm")


def big_phone(im, x, y, s, k, state, who="", p=1.0, frm=None):
    """Téléphone agrandi (bulle) près d'un personnage, avec un trait vers le petit téléphone qu'il tient (frm).
    state 'gone' : le bandeau rouge glisse hors de l'écran (p : 0 → 1), comme balayé par le pouce. Renvoie l'écran."""
    if k <= 0.02: return None
    d = ImageDraw.Draw(im)
    if frm is not None and k > 0.5:
        d.line([frm, (x, y + 60 * s)], fill=(255, 255, 255), width=4)
    ss = s * k
    d.rounded_rectangle([x - 72 * ss, y - 138 * ss, x + 72 * ss, y + 138 * ss], int(24 * ss), fill=WHITE)
    box = phone_body(d, x, y, ss)
    if k <= 0.6: return box
    phone_ui(d, box, state, who, p)
    if state == "gone" and p < 1:
        x0, y0, x1, y1 = box; sw_, sh_ = int(x1 - x0), int(y1 - y0)
        al = Image.new("RGB", (sw_, sh_), (244, 245, 249)); phone_ui(ImageDraw.Draw(al), (0, 0, sw_, sh_), "alert", who)
        off = int(sw_ * 1.05 * ease(max(0.0, p))); b0, b1 = int(sh_ * 0.3) - 1, int(sh_ * 0.52) + 2
        if off < sw_: im.paste(al.crop((0, b0, sw_ - off, b1)), (int(x0) + off, int(y0) + b0))
    return box


def arrow(d, x0, y0, x1, y1, col=WHITE, w=10):
    d.line([(x0, y0), (x1, y1)], fill=col, width=w)
    ang = math.atan2(y1 - y0, x1 - x0); L = w * 2.6
    d.polygon([(x1 + math.cos(ang) * L * 0.6, y1 + math.sin(ang) * L * 0.6), (x1 + math.cos(ang + 2.3) * L, y1 + math.sin(ang + 2.3) * L), (x1 + math.cos(ang - 2.3) * L, y1 + math.sin(ang - 2.3) * L)], fill=col)


def cursor(d, x, y, s=1.0):   # flèche de souris
    pts = [(0, 0), (0, 46), (12, 35), (21, 56), (30, 52), (21, 32), (37, 32)]
    d.polygon([(x + px * s, y + py * s) for px, py in pts], fill=WHITE, outline=INK)
    d.line([(x + px * s, y + py * s) for px, py in pts + [pts[0]]], fill=INK, width=max(2, int(3 * s)))


# ---------- la page « Mon Compte » dans l'écran de Kenza (scène 720 × 1280) ----------
# Rien d'important sous y = 870 (nom et sous-titres) ni au-dessus de y = 130 (boutons de TikTok) quand on est dedans.
def mon_bg(d):
    d.rectangle([0, 0, W, H], fill=(244, 246, 250))
    d.rectangle([0, 0, W, 96], fill=(222, 226, 234))
    d.rounded_rectangle([40, 26, 680, 76], 25, fill=WHITE)
    d.rounded_rectangle([62, 40, 80, 62], 4, fill=(120, 126, 140)); d.arc([62, 30, 80, 50], 180, 360, fill=(120, 126, 140), width=4)
    d.text((100, 51), "caf.fr", font=font(28), fill=(80, 86, 100), anchor="lm")
    d.rectangle([0, 96, W, 236], fill=UIB)
    d.text((48, 150), "MON COMPTE", font=font(54), fill=WHITE, anchor="lm")
    d.text((48, 204), "Bonjour Rayan", font=font(28), fill=(206, 222, 244), anchor="lm")
    d.ellipse([600, 128, 672, 200], fill=(206, 222, 244)); d.ellipse([622, 140, 650, 168], fill=UIB); d.chord([610, 166, 662, 214], 180, 360, fill=UIB)


def mon_home(d, alert_k=1.0, press=0.0):
    for j, lab in enumerate(("MES PAIEMENTS", "MES DÉMARCHES", "MES DOCUMENTS")):   # tuiles
        y = 600 + j * 112
        d.rounded_rectangle([48, y, 672, y + 92], 20, fill=WHITE, outline=(214, 218, 228), width=3)
        d.text((86, y + 46), lab, font=font(30), fill=(110, 116, 130), anchor="lm")
        d.text((640, y + 46), "›", font=font(44), fill=(170, 176, 190), anchor="mm")
    if alert_k <= 0: return
    s = 1.0 - 0.04 * press
    x0, y0, x1, y1 = 360 - 312 * s, 330, 360 + 312 * s, 330 + 220 * s
    d.rounded_rectangle([x0, y0, x1, y1], 26, fill=tuple(int(v * (1 - 0.12 * press)) for v in ALR))
    warn_tri(d, x0 + 70, y0 + 78, 1.6)
    d.text((x0 + 130, y0 + 70), "ALERTE", font=font(54), fill=WHITE, anchor="lm")
    d.text((x0 + 44, y0 + 140), "Confirme ton statut", font=font(32), fill=WHITE, anchor="lm")
    d.text((x0 + 44, y0 + 182), "d'étudiant boursier", font=font(32), fill=WHITE, anchor="lm")


def mon_form(d, choice_k=0.0, honest_k=0.0, sent_k=0.0):
    d.text((360, 300), "TON STATUT", font=font(50), fill=INK, anchor="mm")
    d.text((360, 352), "D'ÉTUDIANT", font=font(30), fill=(110, 116, 130), anchor="mm")
    for j, lab in enumerate(("BOURSIER", "NON BOURSIER")):
        y = 420 + j * 170
        sel = j == 0 and choice_k > 0
        hon = j == 1 and honest_k > 0
        out = MINT if sel else ((214, 170, 60) if hon else (206, 210, 222))
        d.rounded_rectangle([48, y, 672, y + 140], 26, fill=WHITE, outline=out, width=8 if (sel or hon) else 4)
        d.ellipse([88, y + 42, 144, y + 98], outline=(150, 156, 170), width=5)
        if sel:
            k = pop_k(choice_k, 0.2); r = 18 * k
            d.ellipse([116 - r, y + 70 - r, 116 + r, y + 70 + r], fill=MINT)
        d.text((178, y + 70), lab, font=font(46), fill=INK, anchor="lm")
    bx0, by0, bx1, by1 = 150, 776, 570, 856
    col = tuple(int(UIB[i] + ((40, 150, 96)[i] - UIB[i]) * min(1.0, sent_k * 3)) for i in range(3))
    d.rounded_rectangle([bx0, by0, bx1, by1], 40, fill=col)
    d.text((360, 816), "ENREGISTRÉ" if sent_k > 0 else "VALIDER", font=font(40), fill=WHITE, anchor="mm")


def mon_page(V, im, tt, plan, marks=True):
    """La page, selon le plan : accueil avec l'alerte, clic, formulaire du statut, choix, envoi.
    marks=False : la page seule, sans les étiquettes d'explication (l'écran vu de loin, après l'explication)."""
    d = ImageDraw.Draw(im); T = V.T
    mon_bg(d)
    a_form = T(9, "et") - 0.05
    if tt < a_form:
        click = T(9, "l'alerte") + 0.05
        press = max(0.0, 1.0 - abs(tt - click) / 0.12) if tt > click - 0.12 else 0.0
        mon_home(d, 1.0, press)
        c0 = T(9, "tu") - 0.1
        if tt > c0:   # la souris va sur l'alerte
            u = ease((tt - c0) / max(0.2, click - c0))
            if tt > click:   # onde du clic
                r = 30 + 160 * min(1.0, (tt - click) / 0.35); al = max(0.0, 1.0 - (tt - click) / 0.35)
                if al > 0: d.ellipse([430 - r, 450 - r, 430 + r, 450 + r], outline=(255, 255, 255), width=max(1, int(8 * al)))
            cursor(d, 640 + (430 - 640) * u, 860 + (450 - 860) * u, 1.3)
        if tt < T(9, "tu") - 0.1: tag(im, "L'APPLI OU CAF.FR", 360, 284, tt - T(9, "l'appli") - 0.1, GOLD, INK, 34, -2)
        return
    u = (tt - a_form) / 0.3
    choice = tt - T(9, "Boursier")
    honest = tt - T(9, "Non-boursier")
    sent = tt - (T(9, "hasard.") + 0.1)
    form = Image.new("RGB", (W, H)); fd = ImageDraw.Draw(form); mon_bg(fd)
    mon_form(fd, max(0.0, choice), max(0.0, honest), max(0.0, sent) / 0.3 if sent > 0 else 0.0)
    if u < 1:   # le formulaire glisse depuis la droite
        p = ease(u); off = int(W * (1 - p))
        home = Image.new("RGB", (W, H)); hd = ImageDraw.Draw(home); mon_bg(hd); mon_home(hd, 1.0, 0.0)
        if off > 0: im.paste(home.crop((W - off, 236, W, H)), (0, 236))
        if off < W: im.paste(form.crop((0, 236, W - off, H)), (off, 236))
    else:
        im.paste(form)
    d = ImageDraw.Draw(im)
    if choice > 0: check_mark(d, 610, 490, 36, choice / 0.35)
    if honest > 0 and marks:
        tag(im, "SI TU NE L'ES PLUS", 470, 760, honest, (214, 170, 60), INK, 30, 3)
    dec = tt - T(9, "déclaration,")
    if dec > 0 and marks: stamp(im, "UNE DÉCLARATION", 360, 236 + 120, dec, (40, 110, 180), 44, -6)
    if sent > 0.1: check_mark(d, 610, 816, 30, (sent - 0.1) / 0.3)


# ---------- assemblage ----------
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


def scene(V, name, im, lt, dur, tt, s0):   # pas de scène plein écran hors du décor : tout se passe dans la colocation
    return LK.grade_light(im)


V = SerieVideo("audio_X37", PLAN_DEF, KEYW, scene, hold=HOLD, end=1.2, bpm=86)
V.recut = False
V.light = True
for _k, _c in enumerate(V.CLIPS):   # sous-titres : ponctuation, sigles, nombres en chiffres
    _ws = [list(w) for w in _c["words"]]
    for _w in _ws:
        if (_k, _w[0]) in SHOW: _w[0] = SHOW[(_k, _w[0])]
    for k_, seq, rep in MERGE:
        if k_ != _k: continue
        for _i in range(len(_ws) - len(seq) + 1):
            if tuple(w[0] for w in _ws[_i:_i + len(seq)]) == seq:
                _ws[_i] = [rep, _ws[_i][1], _ws[_i + len(seq) - 1][2]]; del _ws[_i + 1:_i + len(seq)]; break
        else: raise KeyError((k_, seq))
    _c["words"] = [tuple(w) for w in _ws]
for _j, (_s0, _n, _k, _e) in enumerate(V.PLANS):   # chaque plan commence bien sur le mot prévu
    if _n in FIRST:
        _w = min(V.CLIPS[_k]["words"], key=lambda w: abs(V.STARTS[_k] + w[1] - 0.05 - _s0))
        assert _w[0] == FIRST[_n], (_n, _w[0], FIRST[_n])

if __name__ == "__main__":
    print(f"{V.TOTAL:.2f} s")
    for s0, n, k, e in V.PLANS: print(f"{s0:6.2f} {e:6.2f} {e - s0:5.2f}  {n}")
    for k in range(V.NS): print(k, round(V.STARTS[k], 2), " ".join(f"{w}@{V.STARTS[k] + a:.2f}" for w, a, b in V.CLIPS[k]["words"]))
