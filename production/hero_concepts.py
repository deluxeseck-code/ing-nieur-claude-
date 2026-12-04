"""Pistes de personnage principal (humain, original) — dessinées par code, aucune IA (D-001).

Style : grosse tête (très expressive), contours épais, aplats. draw(d, x, y, s, cfg, expr, pose, tt)
Repères : centre de la tête en (x, y) ; pieds vers y + 400*s.
expr : "joie" | "malice" | "choc" | "neutre"
Usage : python3 hero_concepts.py SORTIE.png  -> planche de comparaison des 3 pistes.
"""
import math, sys
from PIL import Image, ImageDraw, ImageFont

INK, WHITE = (24, 24, 32), (252, 252, 252)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def font(n): return ImageFont.truetype(FONT, n)

CONCEPTS = {
    "A": dict(name="IBOU", sub="le malin du quartier",
              skin=(140, 90, 62), skin_d=(112, 70, 48), hair="hightop", hair_c=(26, 22, 24),
              glasses=None, gap=True, inner=(244, 180, 40), inner_kind="hoodie", jacket=(34, 52, 104),
              tie=None, pants=(52, 56, 70), shoes=(214, 40, 40), watch=(238, 190, 60), extra="pen"),
    "B": dict(name="SAMI", sub="le prof décalé",
              skin=(232, 190, 150), skin_d=(204, 158, 120), hair="curls", hair_c=(92, 56, 34),
              glasses="round", gap=False, inner=(250, 250, 252), inner_kind="shirt", jacket=(46, 120, 110),
              tie=("bow", (214, 40, 40)), pants=(60, 60, 72), shoes=(250, 250, 252), watch=None, extra="notebook"),
    "C": dict(name="AWA", sub="la détective des arnaques",
              skin=(120, 76, 52), skin_d=(96, 58, 40), hair="braids", hair_c=(30, 24, 26),
              glasses=None, gap=False, inner=(250, 250, 252), inner_kind="tee", jacket=(220, 92, 40),
              tie=None, pants=(40, 46, 70), shoes=(250, 250, 252), watch=None, extra="loupe"),
}


def _eye(d, S, ex, ey, expr, look, blink):
    if blink:
        d.arc([ex - S(16), ey - S(8), ex + S(16), ey + S(12)], 200, 340, fill=INK, width=max(2, S(5))); return
    if expr == "malice":
        d.chord([ex - S(16), ey - S(14), ex + S(16), ey + S(18)], 0, 180, fill=WHITE, outline=INK, width=max(2, S(3)))
        d.ellipse([ex - S(7) + look, ey, ex + S(7) + look, ey + S(14)], fill=INK)
        return
    r = S(20) if expr == "choc" else S(16)
    d.ellipse([ex - r, ey - r - S(2), ex + r, ey + r], fill=WHITE, outline=INK, width=max(2, S(3)))
    pr = S(6) if expr == "choc" else S(9)
    d.ellipse([ex - pr + look, ey - pr, ex + pr + look, ey + pr], fill=INK)
    d.ellipse([ex - S(3) + look + S(2), ey - S(6), ex + S(1) + look + S(2), ey - S(2)], fill=WHITE)


def head(d, x, y, s, c, expr="joie", tt=0.0, talk=False):
    S = lambda v: int(v * s); lw = max(2, S(5))
    hc = c["hair_c"]
    # cheveux arrière
    if c["hair"] == "braids":
        for k in range(-4, 5):
            bx = x + k * S(22); top = y - S(40)
            d.line([(bx, top), (bx + k * S(4), y + S(150))], fill=INK, width=max(3, S(16)))
            d.line([(bx, top), (bx + k * S(4), y + S(150))], fill=hc, width=max(2, S(10)))
            d.ellipse([bx + k * S(4) - S(7), y + S(146), bx + k * S(4) + S(7), y + S(160)], fill=(238, 190, 60), outline=INK)
    if c["hair"] == "curls":
        for ang in range(150, 400, 22):
            a = math.radians(ang); d.ellipse([x + S(92) * math.cos(a) - S(30), y - S(30) + S(92) * math.sin(a) - S(30),
                                              x + S(92) * math.cos(a) + S(30), y - S(30) + S(92) * math.sin(a) + S(30)], fill=hc, outline=INK, width=lw)
    # oreilles + visage
    for side in (-1, 1):
        d.ellipse([x + side * S(92) - S(18), y - S(4), x + side * S(92) + S(18), y + S(40)], fill=c["skin"], outline=INK, width=lw)
    d.rounded_rectangle([x - S(92), y - S(96), x + S(92), y + S(104)], S(80), fill=c["skin"], outline=INK, width=lw)
    # cheveux avant
    if c["hair"] == "hightop":
        d.rounded_rectangle([x - S(80), y - S(178), x + S(80), y - S(56)], S(30), fill=hc, outline=INK, width=lw)
        d.rectangle([x - S(90), y - S(70), x - S(74), y - S(10)], fill=(c["skin_d"]))   # dégradé sur les côtés
        d.rectangle([x + S(74), y - S(70), x + S(90), y - S(10)], fill=(c["skin_d"]))
        d.line([(x - S(60), y - S(60)), (x - S(40), y - S(84))], fill=(70, 64, 66), width=max(1, S(4)))   # trait rasé
        d.line([(x - S(52), y - S(60)), (x - S(32), y - S(84))], fill=(70, 64, 66), width=max(1, S(4)))
    elif c["hair"] == "curls":
        for k in range(-3, 4):
            d.ellipse([x + k * S(26) - S(30), y - S(132) + abs(k) * S(10), x + k * S(26) + S(30), y - S(72) + abs(k) * S(10)], fill=hc, outline=INK, width=lw)
    elif c["hair"] == "braids":
        d.chord([x - S(96), y - S(120), x + S(96), y + S(10)], 180, 360, fill=hc, outline=INK, width=lw)
        for k in range(-3, 4):
            d.line([(x + k * S(24), y - S(116)), (x + k * S(30), y - S(56))], fill=(60, 52, 54), width=max(1, S(3)))
        d.ellipse([x - S(40), y - S(190), x + S(40), y - S(110)], fill=hc, outline=INK, width=lw)   # chignon haut
    # sourcils (très expressifs)
    by = y - S(42)
    if expr == "choc":    L, R = ((-62, -24), (-22, -30)), ((22, -30), (62, -24)); by -= S(14)
    elif expr == "malice": L, R = ((-62, -2), (-22, 6)), ((22, -8), (62, -22))
    else:                 L, R = ((-62, 0), (-22, -8)), ((22, -8), (62, 0))
    for (x0, y0), (x1, y1) in (L, R):
        d.line([(x + S(x0), by + S(y0)), (x + S(x1), by + S(y1))], fill=hc if c["hair"] != "hightop" else INK, width=max(3, S(11)))
    # yeux
    blink = (tt % 3.4) < 0.12
    look = S(4) if expr == "malice" else 0
    for side in (-1, 1): _eye(d, S, x + side * S(40), y - S(6), expr, look, blink)
    if c["glasses"] == "round":
        for side in (-1, 1):
            ex = x + side * S(40); d.ellipse([ex - S(30), y - S(38), ex + S(30), y + S(24)], outline=INK, width=max(2, S(6)))
        d.line([(x - S(10), y - S(12)), (x + S(10), y - S(12))], fill=INK, width=max(2, S(5)))
    # nez + joues
    d.arc([x - S(14), y + S(10), x + S(14), y + S(36)], 20, 160, fill=c["skin_d"], width=max(2, S(5)))
    if expr == "joie":
        for side in (-1, 1): d.ellipse([x + side * S(62) - S(14), y + S(28), x + side * S(62) + S(14), y + S(44)], fill=tuple(min(255, v + 30) for v in c["skin"]))
    # bouche
    my = y + S(56)
    if talk: expr = "joie" if int(tt * 8) % 2 else "neutre"
    if expr == "joie":
        d.chord([x - S(42), my - S(20), x + S(42), my + S(40)], 0, 180, fill=(120, 34, 44), outline=INK, width=lw)
        d.rectangle([x - S(30), my + S(10), x + S(30), my + S(20)], fill=WHITE)
        if c["gap"]: d.line([(x, my + S(10)), (x, my + S(20))], fill=INK, width=max(2, S(4)))
        d.ellipse([x - S(14), my + S(26), x + S(14), my + S(38)], fill=(222, 92, 100))
    elif expr == "malice":
        d.arc([x - S(36), my - S(26), x + S(40), my + S(20)], 15, 120, fill=INK, width=max(3, S(7)))
        d.line([(x + S(30), my - S(2)), (x + S(42), my - S(10))], fill=INK, width=max(2, S(5)))
    elif expr == "choc":
        d.ellipse([x - S(18), my - S(8), x + S(18), my + S(34)], fill=(120, 34, 44), outline=INK, width=lw)
    else:
        d.arc([x - S(30), my - S(20), x + S(30), my + S(10)], 30, 150, fill=INK, width=max(3, S(6)))
    # accessoire de tête
    if c["extra"] == "pen":
        d.line([(x + S(84), y - S(30)), (x + S(120), y - S(70))], fill=INK, width=max(3, S(12)))
        d.line([(x + S(84), y - S(30)), (x + S(120), y - S(70))], fill=(214, 40, 40), width=max(2, S(7)))


def body(d, x, y, s, c, pose=None, tt=0.0):
    S = lambda v: int(v * s); lw = max(2, S(5))
    top = y + S(110)
    d.ellipse([x - S(80), y + S(390), x + S(80), y + S(414)], fill=(186, 188, 196))
    for side in (-1, 1):  # jambes + chaussures
        lx = x + side * S(26)
        d.rounded_rectangle([lx - S(22), top + S(150), lx + S(22), y + S(386)], S(10), fill=c["pants"], outline=INK, width=lw)
        d.rounded_rectangle([lx - S(30) + side * S(8), y + S(376), lx + S(30) + side * S(8), y + S(402)], S(12), fill=c["shoes"], outline=INK, width=lw)
        d.line([(lx - S(24) + side * S(8), y + S(394)), (lx + S(24) + side * S(8), y + S(394))], fill=WHITE, width=max(1, S(4)))
    # torse
    d.rounded_rectangle([x - S(66), top, x + S(66), top + S(170)], S(30), fill=c["inner"], outline=INK, width=lw)
    if c["inner_kind"] == "hoodie":
        for side in (-1, 1): d.line([(x + side * S(14), top + S(8)), (x + side * S(16), top + S(70))], fill=INK, width=max(1, S(4)))
        d.rounded_rectangle([x - S(36), top + S(100), x + S(36), top + S(140)], S(10), outline=(200, 140, 20), width=max(1, S(4)))
    if c["jacket"]:
        for side in (-1, 1):
            pts = [(x + side * S(66), top + S(6)), (x + side * S(24), top + S(6)), (x + side * S(10), top + S(170)), (x + side * S(66), top + S(170))]
            d.polygon(pts, fill=c["jacket"], outline=INK)
            d.line([(x + side * S(24), top + S(6)), (x + side * S(40), top + S(60)), (x + side * S(16), top + S(80))], fill=INK, width=max(1, S(4)))
    if c["tie"] and c["tie"][0] == "bow":
        col = c["tie"][1]
        d.polygon([(x, top + S(14)), (x - S(26), top + S(2)), (x - S(26), top + S(30))], fill=col, outline=INK)
        d.polygon([(x, top + S(14)), (x + S(26), top + S(2)), (x + S(26), top + S(30))], fill=col, outline=INK)
        d.ellipse([x - S(7), top + S(8), x + S(7), top + S(22)], fill=col, outline=INK)
    if c["inner_kind"] == "tee":
        d.text((x, top + S(100)), "?", font=font(max(10, S(60))), fill=c["jacket"], anchor="mm")
    # bras
    arm_c = c["jacket"] or c["inner"]
    g = math.sin(tt * 4)
    if pose == "point": hands = [(x - S(190), top + S(10)), (x + S(100), top + S(150))]
    elif pose == "up":  hands = [(x - S(120), top - S(110)), (x + S(100), top + S(150))]
    else:               hands = [(x - S(104), top + S(150) - int(S(10) * g)), (x + S(104), top + S(150))]
    for side, (hx, hy) in zip((-1, 1), hands):
        sx = x + side * S(56)
        d.line([(sx, top + S(30)), (hx, hy)], fill=INK, width=max(4, S(40)))
        d.line([(sx, top + S(30)), (hx, hy)], fill=arm_c, width=max(3, S(32)))
        d.ellipse([hx - S(20), hy - S(20), hx + S(20), hy + S(20)], fill=c["skin"], outline=INK, width=max(1, S(4)))
        if side == -1 and c["watch"]:
            wx, wy = hx + (sx - hx) * 0.18, hy + (top + S(30) - hy) * 0.18
            d.rounded_rectangle([wx - S(16), wy - S(12), wx + S(16), wy + S(12)], S(4), fill=c["watch"], outline=INK, width=max(1, S(3)))
            d.rectangle([wx - S(10), wy - S(6), wx + S(10), wy + S(2)], fill=(150, 200, 150))
        if side == 1 and c["extra"] == "notebook":
            d.rounded_rectangle([hx - S(10), hy - S(56), hx + S(46), hy + S(16)], S(6), fill=(214, 40, 40), outline=INK, width=lw)
            d.text((hx + S(18), hy - S(20)), "€", font=font(max(10, S(30))), fill=WHITE, anchor="mm")
        if side == 1 and c["extra"] == "loupe":
            d.line([(hx, hy), (hx + S(30), hy - S(50))], fill=INK, width=max(3, S(12)))
            d.ellipse([hx + S(10), hy - S(110), hx + S(70), hy - S(50)], fill=(200, 230, 250), outline=INK, width=max(3, S(9)))


def draw(d, x, y, s, c, expr="joie", pose=None, tt=0.0, talk=False):
    body(d, x, y, s, c, pose, tt); head(d, x, y, s, c, expr, tt, talk)


def sheet(out):
    W, H = 1500, 1180
    im = Image.new("RGB", (W, H), (214, 216, 222)); d = ImageDraw.Draw(im)
    d.text((W / 2, 40), "MR SECK — PISTES DE PERSONNAGE PRINCIPAL (à choisir)", font=font(34), fill=INK, anchor="mm")
    for k, (key, c) in enumerate(CONCEPTS.items()):
        cx = 250 + k * 500
        d.rounded_rectangle([cx - 235, 80, cx + 235, H - 20], 26, fill=(232, 233, 238), outline=INK, width=3)
        d.text((cx, 118), f"PISTE {key} · {c['name']}", font=font(34), fill=INK, anchor="mm")
        d.text((cx, 156), c["sub"], font=font(22), fill=(90, 90, 105), anchor="mm")
        draw(d, cx, 380, 0.95, c, "joie", "up" if k == 1 else ("point" if k == 2 else None), 0.5)
        for j, e in enumerate(("malice", "choc", "neutre")):
            hx = cx - 150 + j * 150
            head(d, hx, 960, 0.6, c, e, 0.5)
            d.text((hx, 1110), {"malice": "malin", "choc": "choqué", "neutre": "calme"}[e], font=font(20), fill=(90, 90, 105), anchor="mm")
    im.save(out)


if __name__ == "__main__":
    sheet(sys.argv[1] if len(sys.argv) > 1 else "pistes.png")
