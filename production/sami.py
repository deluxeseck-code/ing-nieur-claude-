"""SAMI — personnage principal de MR SECK (piste B validée par la direction, D-010).

Dessiné entièrement par code (aucune IA, D-001). Fiche de personnage : face / profil / dos,
8 expressions, 6 poses, palette officielle.

draw(d, x, y, s, expr="joie", pose="neutre", tt=0.0, talk=False, view="face")
  - (x, y) = centre de la tête ; pieds vers y + 400*s
  - expr : joie, rire, malice, choc, peur, colere, triste, reflexion, neutre
  - pose : neutre, explique, idee, hanches, carnet, panique, salut
  - view : face, profil, dos
Usage : python3 sami.py SORTIE.png  -> planche de personnage complète.
"""
import math, sys
from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def font(n): return ImageFont.truetype(FONT, max(8, int(n)))

# ---- palette officielle ----
PAL = {
    "Encre (contours)": (24, 24, 32),
    "Peau": (232, 190, 150),
    "Peau ombre": (204, 158, 120),
    "Cheveux": (92, 56, 34),
    "Cheveux reflet": (140, 92, 58),
    "Veste vert canard": (40, 122, 112),
    "Veste ombre": (28, 92, 84),
    "Chemise": (250, 250, 252),
    "Nœud / carnet rouge": (214, 40, 40),
    "Pantalon": (58, 60, 74),
    "Chaussettes jaunes": (246, 190, 40),
    "Baskets": (250, 250, 252),
}
INK = PAL["Encre (contours)"]; SKIN = PAL["Peau"]; SKIN_D = PAL["Peau ombre"]; HAIR = PAL["Cheveux"]; HAIR_L = PAL["Cheveux reflet"]
JK = PAL["Veste vert canard"]; JK_D = PAL["Veste ombre"]; WHITE = PAL["Chemise"]; RED = PAL["Nœud / carnet rouge"]
PANTS = PAL["Pantalon"]; SOCK = PAL["Chaussettes jaunes"]; SHOE = PAL["Baskets"]
MOUTH, TONGUE, BLUSH = (120, 34, 44), (222, 92, 100), (246, 170, 150)
OUTFIT = "prof"
def set_outfit(name):
    """« prof » : veste vert canard + nœud papillon (tenue par défaut).
    « costume » : costume bleu marine, chemise blanche, cravate rouge."""
    global OUTFIT, JK, JK_D, PANTS
    OUTFIT = name
    if name == "costume": JK, JK_D, PANTS = (36, 52, 92), (24, 36, 66), (36, 44, 72)
    else: JK, JK_D, PANTS = PAL["Veste vert canard"], PAL["Veste ombre"], PAL["Pantalon"]


# ======================= TÊTE =======================
def _curl(d, S, cx, cy, r, lw):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=HAIR, outline=INK, width=lw)
    d.arc([cx - r * 0.6, cy - r * 0.6, cx + r * 0.5, cy + r * 0.5], 200, 300, fill=HAIR_L, width=max(1, S(4)))


def _hair_back(d, S, x, y, lw):
    for ang in range(150, 400, 20):
        a = math.radians(ang)
        _curl(d, S, x + S(94) * math.cos(a), y - S(28) + S(94) * math.sin(a), S(31), lw)


def _hair_front(d, S, x, y, lw, tt, idea):
    for k in range(-3, 4):
        _curl(d, S, x + k * S(26), y - S(100) + abs(k) * S(10), S(31), lw)
    # la mèche-antenne : sa signature (elle se dresse quand il a une idée)
    sway = math.sin(tt * 3) * S(6)
    if idea:
        pts = [(x + S(8), y - S(126)), (x + S(14) + sway, y - S(170)), (x + S(2) + sway, y - S(200))]
        d.line(pts, fill=INK, width=max(3, S(14)), joint="curve"); d.line(pts, fill=HAIR, width=max(2, S(8)), joint="curve")
        for k in range(3):  # étincelles
            a = math.radians(-90 + (k - 1) * 40); r0, r1 = S(28), S(44)
            px, py = x + S(2) + sway, y - S(200)
            d.line([(px + r0 * math.cos(a), py + r0 * math.sin(a)), (px + r1 * math.cos(a), py + r1 * math.sin(a))], fill=(246, 190, 40), width=max(2, S(5)))
    else:
        pts = [(x + S(8), y - S(126)), (x + S(30) + sway, y - S(156)), (x + S(52) + sway, y - S(150))]
        d.line(pts, fill=INK, width=max(3, S(14)), joint="curve"); d.line(pts, fill=HAIR, width=max(2, S(8)), joint="curve")


def _brows(d, S, x, by, expr):
    shapes = {
        "joie": ((-62, 0), (-22, -8), (22, -8), (62, 0)),
        "rire": ((-62, -4), (-22, -12), (22, -12), (62, -4)),
        "malice": ((-62, -2), (-22, 6), (22, -10), (62, -24)),
        "choc": ((-62, -20), (-22, -30), (22, -30), (62, -20)),
        "peur": ((-62, -6), (-22, -22), (22, -22), (62, -6)),
        "colere": ((-62, -14), (-22, 6), (22, 6), (62, -14)),
        "triste": ((-62, 2), (-22, -14), (22, -14), (62, 2)),
        "reflexion": ((-62, 0), (-22, 0), (22, -14), (62, -20)),
        "neutre": ((-62, -2), (-22, -4), (22, -4), (62, -2)),
    }[expr]
    (a, b, c, e) = shapes
    for p, q in ((a, b), (c, e)):
        d.line([(x + S(p[0]), by + S(p[1])), (x + S(q[0]), by + S(q[1]))], fill=HAIR, width=max(3, S(11)))


def _eyes(d, S, x, ey, expr, blink, lw):
    for side in (-1, 1):
        ex = x + side * S(40)
        if blink or expr == "rire":
            d.arc([ex - S(16), ey - S(10), ex + S(16), ey + S(14)], 200, 340, fill=INK, width=max(2, S(5)))
            continue
        if expr == "joie":
            d.chord([ex - S(16), ey - S(14), ex + S(16), ey + S(16)], 180, 360, fill=WHITE, outline=INK, width=max(2, S(3)))
            d.ellipse([ex - S(8), ey - S(12), ex + S(8), ey + S(2)], fill=INK)
            d.ellipse([ex - S(2), ey - S(10), ex + S(3), ey - S(5)], fill=WHITE)
            continue
        if expr == "malice":
            d.chord([ex - S(16), ey - S(14), ex + S(16), ey + S(18)], 0, 180, fill=WHITE, outline=INK, width=max(2, S(3)))
            d.ellipse([ex - S(3), ey, ex + S(11), ey + S(14)], fill=INK); continue
        if expr == "colere":
            d.chord([ex - S(16), ey - S(16), ex + S(16), ey + S(16)], 0 if side < 0 else -20, 200 if side < 0 else 180, fill=WHITE, outline=INK, width=max(2, S(3)))
            d.ellipse([ex - S(6), ey - S(2), ex + S(6), ey + S(10)], fill=INK); continue
        r = {"choc": 21, "peur": 19}.get(expr, 16)
        d.ellipse([ex - S(r), ey - S(r) - S(2), ex + S(r), ey + S(r)], fill=WHITE, outline=INK, width=max(2, S(3)))
        pr = {"choc": 5, "peur": 5}.get(expr, 9)
        lx, ly = {"reflexion": (S(5), -S(8)), "triste": (0, S(4)), "peur": (side * S(-3), 0)}.get(expr, (0, 0))
        d.ellipse([ex - S(pr) + lx, ey - S(pr) + ly, ex + S(pr) + lx, ey + S(pr) + ly], fill=INK)
        d.ellipse([ex + lx - S(1), ey + ly - S(6), ex + lx + S(3), ey + ly - S(2)], fill=WHITE)


def _glasses(d, S, x, y):
    for side in (-1, 1):
        ex = x + side * S(40)
        d.ellipse([ex - S(31), y - S(38), ex + S(31), y + S(24)], outline=INK, width=max(2, S(6)))
        d.arc([ex - S(22), y - S(30), ex + S(4), y - S(4)], 200, 260, fill=WHITE, width=max(1, S(3)))
    d.arc([x - S(12), y - S(20), x + S(12), y - S(4)], 200, 340, fill=INK, width=max(2, S(5)))
    for side in (-1, 1):
        d.line([(x + side * S(71), y - S(10)), (x + side * S(92), y - S(14))], fill=INK, width=max(2, S(5)))


def _mouth(d, S, x, my, expr, lw):
    if expr in ("joie", "rire"):
        h = 48 if expr == "rire" else 38
        d.chord([x - S(44), my - S(22), x + S(44), my + S(h)], 0, 180, fill=MOUTH, outline=INK, width=lw)
        d.rectangle([x - S(32), my + S(2), x + S(32), my + S(12)], fill=WHITE)
        d.ellipse([x - S(16), my + S(h - 18), x + S(16), my + S(h - 4)], fill=TONGUE)
    elif expr == "malice":
        d.arc([x - S(36), my - S(26), x + S(40), my + S(20)], 15, 120, fill=INK, width=max(3, S(7)))
        d.line([(x + S(30), my - S(2)), (x + S(42), my - S(10))], fill=INK, width=max(2, S(5)))
    elif expr == "choc":
        d.ellipse([x - S(20), my - S(8), x + S(20), my + S(38)], fill=MOUTH, outline=INK, width=lw)
    elif expr == "peur":
        pts = [(x - S(34) + k * S(17), my + S(8) + (S(8) if k % 2 else 0)) for k in range(5)]
        d.rounded_rectangle([x - S(38), my - S(6), x + S(38), my + S(24)], S(10), fill=WHITE, outline=INK, width=lw)
        d.line(pts, fill=INK, width=max(2, S(4)))
    elif expr == "colere":
        d.rounded_rectangle([x - S(32), my, x + S(32), my + S(22)], S(8), fill=WHITE, outline=INK, width=lw)
        d.line([(x - S(30), my + S(11)), (x + S(30), my + S(11))], fill=INK, width=max(1, S(3)))
    elif expr == "triste":
        d.arc([x - S(30), my + S(4), x + S(30), my + S(40)], 200, 340, fill=INK, width=max(3, S(6)))
    elif expr == "reflexion":
        d.line([(x - S(16), my + S(12)), (x + S(22), my + S(4))], fill=INK, width=max(3, S(6)))
    else:
        d.arc([x - S(30), my - S(20), x + S(30), my + S(10)], 30, 150, fill=INK, width=max(3, S(6)))


def head(d, x, y, s, expr="joie", tt=0.0, talk=False, idea=False):
    S = lambda v: int(v * s); lw = max(2, S(5))
    if talk: expr = expr if int(tt * 8) % 2 else "neutre"
    _hair_back(d, S, x, y, lw)
    for side in (-1, 1):
        d.ellipse([x + side * S(92) - S(18), y - S(4), x + side * S(92) + S(18), y + S(40)], fill=SKIN, outline=INK, width=lw)
    d.rounded_rectangle([x - S(92), y - S(96), x + S(92), y + S(104)], S(80), fill=SKIN, outline=INK, width=lw)
    _hair_front(d, S, x, y, lw, tt, idea or expr == "joie" and False)
    _brows(d, S, x, y - S(42), expr)
    _eyes(d, S, x, y - S(6), expr, (tt % 3.4) < 0.12, lw)
    _glasses(d, S, x, y)
    d.arc([x - S(14), y + S(10), x + S(14), y + S(36)], 20, 160, fill=SKIN_D, width=max(2, S(5)))
    # taches de rousseur : petit détail mémorable
    for side in (-1, 1):
        for k in range(3):
            fx = x + side * S(56 + (k % 2) * 10); fy = y + S(30 + k * 7)
            d.ellipse([fx - S(2), fy - S(2), fx + S(2), fy + S(2)], fill=SKIN_D)
    if expr in ("joie", "rire", "malice"):
        for side in (-1, 1): d.ellipse([x + side * S(64) - S(15), y + S(38), x + side * S(64) + S(15), y + S(52)], fill=BLUSH)
    _mouth(d, S, x, y + S(58), expr, lw)
    # petits signes graphiques d'émotion
    if expr == "peur":   # goutte de sueur
        d.polygon([(x + S(104), y - S(70)), (x + S(92), y - S(44)), (x + S(116), y - S(44))], fill=(140, 200, 250), outline=INK)
        d.ellipse([x + S(92), y - S(56), x + S(116), y - S(32)], fill=(140, 200, 250), outline=INK)
    if expr == "colere":  # veine
        cx, cy = x + S(70), y - S(80)
        for a in (0, 90, 180, 270):
            r = math.radians(a + 45)
            d.arc([cx + S(10) * math.cos(r) - S(10), cy + S(10) * math.sin(r) - S(10), cx + S(10) * math.cos(r) + S(10), cy + S(10) * math.sin(r) + S(10)], a + 90, a + 270, fill=RED, width=max(2, S(5)))
    if expr == "triste":  # larme
        d.ellipse([x - S(48), y + S(20), x - S(36), y + S(38)], fill=(140, 200, 250), outline=INK)
    if expr == "rire":
        for k in (-1, 1): d.text((x + k * S(132), y - S(20)), "ha", font=font(S(24)), fill=INK, anchor="mm")


def head_profile(d, x, y, s, tt=0.0):
    S = lambda v: int(v * s); lw = max(2, S(5))
    for ang in range(120, 330, 22):
        a = math.radians(ang); _curl(d, S, x + S(10) + S(92) * math.cos(a), y - S(28) + S(92) * math.sin(a), S(31), lw)
    d.rounded_rectangle([x - S(84), y - S(96), x + S(80), y + S(104)], S(80), fill=SKIN, outline=INK, width=lw)
    d.polygon([(x - S(78), y + S(4)), (x - S(110), y + S(30)), (x - S(76), y + S(36))], fill=SKIN, outline=INK)  # nez
    d.ellipse([x + S(4), y - S(4), x + S(40), y + S(44)], fill=SKIN, outline=INK, width=lw)  # oreille
    for k in range(4): _curl(d, S, x - S(50) + k * S(32), y - S(104) + (abs(k - 1)) * S(6), S(30), lw)
    _curl(d, S, x + S(64), y - S(60), S(30), lw)
    d.line([(x - S(74), y - S(42)), (x - S(40), y - S(48))], fill=HAIR, width=max(3, S(11)))
    d.ellipse([x - S(66), y - S(22), x - S(40), y + S(4)], fill=WHITE, outline=INK, width=max(1, S(3)))
    d.ellipse([x - S(66), y - S(16), x - S(52), y - S(2)], fill=INK)
    d.ellipse([x - S(82), y - S(38), x - S(26), y + S(20)], outline=INK, width=max(2, S(6)))
    d.line([(x - S(26), y - S(12)), (x + S(14), y - S(8))], fill=INK, width=max(2, S(5)))
    d.arc([x - S(80), y + S(50), x - S(30), y + S(80)], 40, 140, fill=INK, width=max(3, S(6)))
    pts = [(x - S(20), y - S(126)), (x + S(4), y - S(156)), (x + S(26), y - S(150))]
    d.line(pts, fill=INK, width=max(3, S(14)), joint="curve"); d.line(pts, fill=HAIR, width=max(2, S(8)), joint="curve")


def head_back(d, x, y, s):
    S = lambda v: int(v * s); lw = max(2, S(5))
    for side in (-1, 1):
        d.ellipse([x + side * S(92) - S(18), y - S(4), x + side * S(92) + S(18), y + S(40)], fill=SKIN, outline=INK, width=lw)
    d.rounded_rectangle([x - S(92), y - S(96), x + S(92), y + S(104)], S(80), fill=SKIN, outline=INK, width=lw)
    for row in range(5):
        n = 6 - abs(row - 2)
        for k in range(n):
            _curl(d, S, x + (k - (n - 1) / 2) * S(36), y - S(110) + row * S(36), S(32), lw)
    for side in (-1, 1):
        d.line([(x + side * S(70), y - S(10)), (x + side * S(94), y - S(14))], fill=INK, width=max(2, S(5)))
    pts = [(x + S(8), y - S(140)), (x + S(30), y - S(170)), (x + S(52), y - S(164))]
    d.line(pts, fill=INK, width=max(3, S(14)), joint="curve"); d.line(pts, fill=HAIR, width=max(2, S(8)), joint="curve")


# ======================= CORPS =======================
def _limb(d, a, b, w, col, S):
    d.line([a, b], fill=INK, width=w + max(2, S(8))); d.line([a, b], fill=col, width=w)


def _hand(d, S, hx, hy, open_=False):
    if open_:
        for k in range(4):
            a = math.radians(-150 + k * 35)
            _limb(d, (hx, hy), (hx + S(26) * math.cos(a), hy + S(26) * math.sin(a)), max(2, S(8)), SKIN, S)
    d.ellipse([hx - S(20), hy - S(20), hx + S(20), hy + S(20)], fill=SKIN, outline=INK, width=max(1, S(4)))


def _notebook(d, S, hx, hy):
    d.rounded_rectangle([hx - S(8), hy - S(62), hx + S(52), hy + S(14)], S(6), fill=RED, outline=INK, width=max(2, S(5)))
    d.line([(hx + S(4), hy - S(62)), (hx + S(4), hy + S(14))], fill=(150, 20, 20), width=max(1, S(4)))
    d.text((hx + S(24), hy - S(24)), "€", font=font(S(32)), fill=WHITE, anchor="mm")


POSES = {   # (main gauche écran, main droite écran, main ouverte G, main ouverte D, accessoire)
    "neutre":   ((-104, 150), (104, 150), False, False, None),
    "explique": ((-196, 10), (104, 150), True, False, None),
    "idee":     ((-112, -120), (104, 150), True, False, "idea"),
    "hanches":  ((-58, 110), (58, 110), False, False, "hips"),
    "carnet":   ((-30, 100), (40, 110), False, False, "book"),
    "panique":  ((-150, -110), (150, -110), True, True, None),
    "salut":    ((-150, -60), (104, 150), True, False, "wave"),
}


def body(d, x, y, s, pose="neutre", tt=0.0, view="face", walk=None):
    S = lambda v: int(v * s); lw = max(2, S(5))
    top = y + S(110)
    d.ellipse([x - S(84), y + S(392), x + S(84), y + S(416)], fill=(186, 188, 196))
    # jambes, chaussettes jaunes (signature), baskets
    legs = (-1, 1) if view != "profil" else (0,)
    for side in legs:
        lx = x + side * S(26)
        lift = 0
        if walk is not None:   # marche : jambes qui alternent
            sw = math.sin(walk * math.tau) * side; lx += int(S(18) * sw); lift = int(S(14) * max(0, sw))
        d.rounded_rectangle([lx - S(22), top + S(150), lx + S(22), y + S(362) - lift], S(10), fill=PANTS, outline=INK, width=lw)
        d.rectangle([lx - S(18), y + S(360) - lift, lx + S(18), y + S(380) - lift], fill=SOCK, outline=INK, width=max(1, S(3)))
        d.line([(lx - S(16), y + S(370) - lift), (lx + S(16), y + S(370) - lift)], fill=RED, width=max(1, S(3)))
        dx = (-S(16) if view == "profil" else side * S(8))
        d.rounded_rectangle([lx - S(32) + dx, y + S(374) - lift, lx + S(32) + dx, y + S(402) - lift], S(12), fill=SHOE, outline=INK, width=lw)
        d.line([(lx - S(26) + dx, y + S(392) - lift), (lx + S(26) + dx, y + S(392) - lift)], fill=RED, width=max(1, S(4)))
    P = POSES[pose]
    arm_pts = []
    if view == "face":
        sh = [(x - S(56), top + S(30)), (x + S(56), top + S(30))]
        hands = [(x + S(P[0][0]), top + S(P[0][1])), (x + S(P[1][0]), top + S(P[1][1]))]
        if pose == "salut": hands[0] = (hands[0][0] + int(S(18) * math.sin(tt * 7)), hands[0][1])
        if pose == "neutre": hands[0] = (hands[0][0], hands[0][1] - int(S(8) * math.sin(tt * 4)))
        # bras derrière le torse pour "hanches" (coudes sortis)
        if P[4] == "hips":
            for side, (hx, hy) in zip((-1, 1), hands):
                el = (x + side * S(124), top + S(70))
                _limb(d, sh[0 if side < 0 else 1], el, S(32), JK, S); _limb(d, el, (hx, hy), S(32), JK, S)
                _hand(d, S, hx, hy)
        else:
            arm_pts = list(zip(sh, hands))
    # torse : chemise + veste vert canard
    w = 66 if view != "profil" else 46
    d.rounded_rectangle([x - S(w), top, x + S(w), top + S(170)], S(30), fill=WHITE if view != "dos" else JK, outline=INK, width=lw)
    if view == "face":
        for side in (-1, 1):
            pts = [(x + side * S(66), top + S(6)), (x + side * S(24), top + S(6)), (x + side * S(12), top + S(170)), (x + side * S(66), top + S(170))]
            d.polygon(pts, fill=JK, outline=INK)
            d.line([(x + side * S(24), top + S(6)), (x + side * S(42), top + S(60)), (x + side * S(16), top + S(84))], fill=JK_D, width=max(2, S(5)))
        d.rectangle([x + S(30), top + S(50), x + S(56), top + S(56)], fill=JK_D)               # poche
        d.line([(x + S(36), top + S(36)), (x + S(36), top + S(54))], fill=(246, 190, 40), width=max(2, S(5)))  # stylo jaune
        if OUTFIT == "costume":   # cravate rouge
            d.polygon([(x - S(10), top + S(4)), (x + S(10), top + S(4)), (x + S(6), top + S(20)), (x - S(6), top + S(20))], fill=RED, outline=INK)
            d.polygon([(x - S(6), top + S(20)), (x + S(6), top + S(20)), (x + S(14), top + S(118)), (x, top + S(134)), (x - S(14), top + S(118))], fill=RED, outline=INK)
        else:   # nœud papillon rouge
            d.polygon([(x, top + S(14)), (x - S(28), top + S(0)), (x - S(28), top + S(30))], fill=RED, outline=INK)
            d.polygon([(x, top + S(14)), (x + S(28), top + S(0)), (x + S(28), top + S(30))], fill=RED, outline=INK)
            d.ellipse([x - S(8), top + S(6), x + S(8), top + S(22)], fill=RED, outline=INK)
            for k in range(3): d.ellipse([x - S(3), top + S(50 + k * 34), x + S(3), top + S(56 + k * 34)], fill=INK)
    elif view == "profil":
        d.polygon([(x - S(46), top + S(10)), (x - S(20), top + S(6)), (x - S(30), top + S(170)), (x - S(46), top + S(170))], fill=WHITE)
        d.rounded_rectangle([x - S(30), top, x + S(w), top + S(170)], S(26), fill=JK, outline=INK, width=lw)
        d.polygon([(x - S(46), top + S(14)), (x - S(66), top + S(0)), (x - S(62), top + S(26))], fill=RED, outline=INK)
        _limb(d, (x, top + S(30)), (x - S(20), top + S(150)), S(32), JK, S); _hand(d, S, x - S(20), top + S(150))
    else:  # dos
        d.line([(x, top + S(100)), (x, top + S(170))], fill=JK_D, width=max(2, S(5)))
        d.line([(x - S(60), top + S(6)), (x + S(60), top + S(6))], fill=JK_D, width=max(2, S(6)))
        for side in (-1, 1):
            _limb(d, (x + side * S(56), top + S(30)), (x + side * S(104), top + S(150)), S(32), JK, S)
            _hand(d, S, x + side * S(104), top + S(150))
    for k, ((sx, sy), (hx, hy)) in enumerate(arm_pts):
        _limb(d, (sx, sy), (hx, hy), S(32), JK, S)
        d.line([(hx + (sx - hx) * 0.12, hy + (sy - hy) * 0.12 - S(2)), (hx + (sx - hx) * 0.12, hy + (sy - hy) * 0.12 + S(2))], fill=WHITE, width=max(2, S(28)))
        _hand(d, S, hx, hy, P[2] if k == 0 else P[3])
    if view == "face" and P[4] == "book": _notebook(d, S, x - S(20), top + S(100))
    elif view == "face" and pose in ("neutre", "explique", "idee", "salut"): _notebook(d, S, x + S(108), top + S(156))


def draw(d, x, y, s, expr="joie", pose="neutre", tt=0.0, talk=False, view="face", walk=None):
    body(d, x, y, s, pose, tt, view, walk)
    if view == "face": head(d, x, y, s, expr, tt, talk, idea=(pose == "idee"))
    elif view == "profil": head_profile(d, x, y, s, tt)
    else: head_back(d, x, y, s)


# ======================= PLANCHE =======================
EXPRS = [("joie", "joie"), ("rire", "fou rire"), ("malice", "malin"), ("choc", "choqué"),
         ("peur", "peur"), ("colere", "colère"), ("triste", "triste"), ("reflexion", "réflexion")]
POSE_LIST = [("explique", "explique", "joie"), ("idee", "a une idée", "choc"), ("hanches", "sûr de lui", "malice"),
             ("carnet", "lit son carnet", "reflexion"), ("panique", "panique", "peur"), ("salut", "salue", "rire")]


def sheet(out):
    W, H = 1800, 2040
    im = Image.new("RGB", (W, H), (214, 216, 222)); d = ImageDraw.Draw(im)
    d.text((W / 2, 50), "SAMI — FICHE DE PERSONNAGE · MR SECK", font=font(48), fill=INK, anchor="mm")
    d.text((W / 2, 100), "Le prof décalé : explique l'argent comme un show. Dessiné par code, sans IA.", font=font(26), fill=(90, 90, 105), anchor="mm")

    def panel(x0, y0, x1, y1, title):
        d.rounded_rectangle([x0, y0, x1, y1], 24, fill=(234, 235, 240), outline=INK, width=3)
        d.text((x0 + 24, y0 + 30), title, font=font(28), fill=INK, anchor="lm")

    panel(30, 140, 1100, 770, "1 · FACE · PROFIL · DOS")
    for k, v in enumerate(("face", "profil", "dos")):
        draw(d, 210 + k * 340, 345, 0.92, "joie", "neutre", 0.5, view=v)
    panel(1130, 140, 1770, 770, "2 · PALETTE OFFICIELLE")
    for k, (name, col) in enumerate(PAL.items()):
        yy = 200 + k * 46
        d.rounded_rectangle([1160, yy, 1230, yy + 36], 8, fill=col, outline=INK, width=2)
        d.text((1250, yy + 18), f"{name}  #{col[0]:02X}{col[1]:02X}{col[2]:02X}", font=font(22), fill=INK, anchor="lm")

    panel(30, 800, 1770, 1260, "3 · HUIT EXPRESSIONS")
    for k, (e, lab) in enumerate(EXPRS):
        hx = 140 + k * 216
        head(d, hx, 1030, 0.78, e, 0.5)
        d.text((hx, 1215), lab, font=font(24), fill=INK, anchor="mm")

    panel(30, 1290, 1770, 1900, "4 · SIX POSES")
    for k, (p, lab, e) in enumerate(POSE_LIST):
        px = 180 + k * 288
        draw(d, px, 1490, 0.72, e, p, 0.3 + k * 0.7)
        d.text((px, 1860), lab, font=font(24), fill=INK, anchor="mm")

    d.text((W / 2, 1945), "Signatures : mèche-antenne qui se dresse quand il a une idée · lunettes rondes · nœud papillon rouge", font=font(24), fill=INK, anchor="mm")
    d.text((W / 2, 1985), "carnet rouge « € » · chaussettes jaunes · taches de rousseur · stylo jaune dans la poche", font=font(24), fill=INK, anchor="mm")
    im.save(out)


if __name__ == "__main__":
    sheet(sys.argv[1] if len(sys.argv) > 1 else "sami.png")
