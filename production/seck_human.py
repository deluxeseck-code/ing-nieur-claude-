"""MR SECK version humaine, dessinée par code (aucune IA, D-001).

D'après la fiche fournie par la direction : jeune homme fin, cheveux noirs volumineux coiffés
en arrière avec une houppe, sourcils épais, lunettes noires rectangulaires, sourire confiant,
costume bleu ardoise ajusté, chemise blanche, cravate rayée marine et bleu clair, chaussures noires.
Même interface que le dauphin : draw(d, x, y, s, talk, tt, pose) ; pose = None | "point" | "up" | "wave".
Repères : tête centrée vers y - 40, pieds vers y + 305.
"""
import math

INK = (24, 24, 32)
SUIT, SUIT_D, SUIT_L = (92, 122, 166), (66, 92, 132), (118, 148, 190)
SKIN, SKIN_D = (244, 204, 176), (214, 168, 140)
HAIR, HAIR_L = (30, 30, 38), (70, 72, 86)
NAVY, LBLUE, WHITE, SHOE = (28, 44, 92), (120, 172, 230), (250, 250, 252), (22, 22, 26)


def shadow(d, x, y, w):
    d.ellipse([x - w, y - w * 0.16, x + w, y + w * 0.16], fill=(186, 188, 196))


def _arm(d, S, sh, el, hand, w):
    for a, b in ((sh, el), (el, hand)):
        d.line([a, b], fill=INK, width=w + max(2, S(8)))
    d.ellipse([el[0] - w / 2 - S(4), el[1] - w / 2 - S(4), el[0] + w / 2 + S(4), el[1] + w / 2 + S(4)], fill=INK)
    for a, b in ((sh, el), (el, hand)):
        d.line([a, b], fill=SUIT, width=w)
    d.ellipse([el[0] - w / 2, el[1] - w / 2, el[0] + w / 2, el[1] + w / 2], fill=SUIT)
    # manchette blanche + main
    d.ellipse([hand[0] - S(19), hand[1] - S(19), hand[0] + S(19), hand[1] + S(19)], fill=WHITE, outline=INK, width=max(1, S(3)))
    d.ellipse([hand[0] - S(17), hand[1] - S(15), hand[0] + S(17), hand[1] + S(19)], fill=SKIN, outline=INK, width=max(1, S(3)))


def draw(d, x, y, s, talk, tt, pose=None):
    S = lambda v: int(v * s)
    lw = max(2, S(4))
    shadow(d, x, y + S(312), S(100))
    bob = int(S(5) * math.sin(tt * (7 if talk else 3)))
    yb = y + bob  # le haut du corps bouge, les pieds restent au sol

    # jambes et chaussures
    for side in (-1, 1):
        lx = x + side * S(26)
        d.rounded_rectangle([lx - S(22), yb + S(180), lx + S(22), y + S(296)], S(10), fill=SUIT_D, outline=INK, width=lw)
        d.ellipse([lx - S(30) + side * S(8), y + S(284), lx + S(30) + side * S(8), y + S(314)], fill=SHOE, outline=INK, width=lw)
        d.ellipse([lx - S(12) + side * S(12), y + S(290), lx + S(4) + side * S(12), y + S(298)], fill=(90, 90, 100))

    # bras arrière (main sur la hanche, comme sur la fiche)
    sh_r = (x + S(62), yb + S(64))
    _arm(d, S, sh_r, (x + S(118), yb + S(130)), (x + S(70), yb + S(178)), S(36))

    # veste
    d.rounded_rectangle([x - S(72), yb + S(46), x + S(72), yb + S(214)], S(30), fill=SUIT, outline=INK, width=lw)
    # chemise + cravate rayée
    d.polygon([(x - S(30), yb + S(48)), (x + S(30), yb + S(48)), (x, yb + S(150))], fill=WHITE, outline=INK)
    tie = [(x - S(9), yb + S(56)), (x + S(9), yb + S(56)), (x + S(14), yb + S(132)), (x, yb + S(150)), (x - S(14), yb + S(132))]
    d.polygon(tie, fill=NAVY, outline=INK)
    for k in range(5):
        y0 = yb + S(64 + k * 17)
        d.line([(x - S(10), y0 + S(8)), (x + S(10), y0 - S(2))], fill=LBLUE, width=max(1, S(4)))
    d.polygon([(x - S(10), yb + S(48)), (x + S(10), yb + S(48)), (x + S(7), yb + S(60)), (x - S(7), yb + S(60))], fill=NAVY, outline=INK)
    # revers
    d.line([(x - S(30), yb + S(48)), (x - S(8), yb + S(160))], fill=SUIT_D, width=max(2, S(6)))
    d.line([(x + S(30), yb + S(48)), (x + S(8), yb + S(160))], fill=SUIT_D, width=max(2, S(6)))
    d.polygon([(x - S(30), yb + S(48)), (x - S(46), yb + S(80)), (x - S(26), yb + S(84))], fill=SUIT_L, outline=SUIT_D)
    d.polygon([(x + S(30), yb + S(48)), (x + S(46), yb + S(80)), (x + S(26), yb + S(84))], fill=SUIT_L, outline=SUIT_D)
    d.ellipse([x - S(6), yb + S(164), x + S(6), yb + S(176)], fill=SUIT_D, outline=INK)
    d.line([(x - S(56), yb + S(150)), (x - S(26), yb + S(150))], fill=SUIT_D, width=max(2, S(4)))  # poche

    # bras avant (celui qui gesticule)
    g = math.sin(tt * 4) if talk else 0
    sh_l = (x - S(62), yb + S(64))
    if pose == "point":
        el, hand = (x - S(140), yb + S(54)), (x - S(214), yb + S(30))
    elif pose == "up":
        el, hand = (x - S(124), yb + S(10)), (x - S(140), yb - S(84))
    elif pose == "wave":
        el, hand = (x - S(130), yb + S(30)), (x - S(170) + int(S(20) * math.sin(tt * 7)), yb - S(50))
    else:
        el, hand = (x - S(112), yb + S(124)), (x - S(126), yb + S(170) - int(S(56) * g))
    _arm(d, S, sh_l, el, hand, S(36))
    if pose == "point":  # index tendu vers le côté (main ouverte pour "up")
        fx, fy = hand[0] - S(28), hand[1] - S(4)
        d.line([hand, (fx, fy)], fill=INK, width=max(3, S(13)))
        d.line([hand, (fx, fy)], fill=SKIN, width=max(2, S(8)))

    # cou + tête
    hy = yb - S(40)
    d.rectangle([x - S(16), hy + S(50), x + S(16), yb + S(52)], fill=SKIN_D, outline=INK, width=max(1, S(3)))
    for side in (-1, 1):
        d.ellipse([x + side * S(64) - S(14), hy - S(8), x + side * S(64) + S(14), hy + S(26)], fill=SKIN, outline=INK, width=lw)
    d.rounded_rectangle([x - S(64), hy - S(66), x + S(64), hy + S(72)], S(56), fill=SKIN, outline=INK, width=lw)
    # cheveux : masse coiffée en arrière + houppe
    d.chord([x - S(70), hy - S(96), x + S(70), hy + S(14)], 180, 360, fill=HAIR, outline=INK, width=lw)
    d.rectangle([x - S(68), hy - S(44), x - S(57), hy - S(4)], fill=HAIR)
    d.rectangle([x + S(57), hy - S(44), x + S(68), hy - S(4)], fill=HAIR)
    quiff = [(x - S(62), hy - S(50)), (x - S(56), hy - S(86)), (x - S(30), hy - S(112)), (x + S(6), hy - S(122)),
             (x + S(42), hy - S(114)), (x + S(66), hy - S(92)), (x + S(70), hy - S(60)), (x + S(48), hy - S(74)),
             (x + S(10), hy - S(80)), (x - S(30), hy - S(70))]
    d.polygon(quiff, fill=HAIR, outline=INK, width=lw)
    d.arc([x - S(46), hy - S(116), x + S(56), hy - S(56)], 200, 300, fill=HAIR_L, width=max(1, S(5)))
    d.arc([x - S(20), hy - S(108), x + S(66), hy - S(62)], 215, 320, fill=HAIR_L, width=max(1, S(4)))
    # sourcils épais
    d.line([(x - S(48), hy - S(30)), (x - S(14), hy - S(36))], fill=HAIR, width=max(3, S(10)))
    d.line([(x + S(14), hy - S(36)), (x + S(48), hy - S(30) - (S(4) if talk else 0))], fill=HAIR, width=max(3, S(10)))
    # yeux (clignement) puis lunettes rectangulaires
    blink = (tt % 3.3) < 0.12
    for side in (-1, 1):
        ex = x + side * S(30)
        if blink:
            d.line([(ex - S(9), hy - S(6)), (ex + S(9), hy - S(6))], fill=INK, width=max(2, S(4)))
        else:
            d.ellipse([ex - S(10), hy - S(16), ex + S(10), hy + S(4)], fill=WHITE)
            d.ellipse([ex - S(6), hy - S(12), ex + S(6), hy + S(2)], fill=(70, 46, 30))
            d.ellipse([ex - S(3), hy - S(10), ex + S(1), hy - S(6)], fill=WHITE)
        d.rounded_rectangle([ex - S(26), hy - S(24), ex + S(26), hy + S(12)], S(8), outline=INK, width=max(2, S(7)))
    d.line([(x - S(4), hy - S(10)), (x + S(4), hy - S(10))], fill=INK, width=max(2, S(6)))
    # nez
    d.arc([x - S(10), hy + S(4), x + S(10), hy + S(24)], 20, 160, fill=SKIN_D, width=max(2, S(4)))
    # bouche : sourire confiant bouche fermée / parle
    if talk:
        o = S(6 + 10 * abs(math.sin(tt * 13)))
        d.chord([x - S(22), hy + S(30), x + S(22), hy + S(40) + o], 0, 180, fill=(130, 40, 50), outline=INK, width=max(1, S(3)))
    else:
        d.arc([x - S(26), hy + S(18), x + S(22), hy + S(46)], 20, 150, fill=INK, width=max(2, S(5)))
        d.arc([x + S(14), hy + S(28), x + S(28), hy + S(38)], 200, 330, fill=INK, width=max(1, S(3)))
