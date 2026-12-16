"""EXPLIQUÉ n° 29, format SÉRIE : « Hôtesse de l'air ou steward : ce que ça coûte avant le premier vol » (16/12/2026).
Histoire inventée (Léa, 20 ans ; le conseiller d'une école inventée). 13 répliques (audio_X33) :
Léa = Léa (« Bubbly and Fresh »), le conseiller = Nicolas, MR SECK = Kev.
Voix générées le 16/12/2026 (flow ElevenLabs atFDYA90xVigyk21MdWz, 781 crédits).
Si une voix change : supprimer audio_X33/_tight/ (cache).
À l'écran, seulement des chiffres dits ou sourcés (sources dans la légende) :
  CCA ; 18 ans ; école agréée par l'aviation civile ; deux examens ; QCM d'au moins 70 questions, 75 % ;
  examens 70 € + 280 € = 350 € ; école « environ 2 000 € » (estimation, selon les cas) ; 5 ans sans voler = CCA plus valable.
  Les 2 300 € du conseiller : prix d'une école inventée, dans la fourchette relevée.
Style : D-016 à D-021 (lumineux, hook « flash », ciel et cabine).
Usage : python3 render_R29.py SORTIE.mp4
"""
import sys, json, math, random
from PIL import Image, ImageDraw, ImageFilter
from render_R14 import *
import render_R09 as R9
import light_kit as LK

R9.SUITS["lea"] = (214, 120, 96); R9.SKINS["lea"] = (196, 140, 104)        # Léa en civil : veste corail
R9.SUITS["lea_pnc"] = (40, 58, 104); R9.SKINS["lea_pnc"] = (196, 140, 104)  # Léa en uniforme (ce qu'elle vise)
R9.SUITS["conseiller"] = (92, 96, 112); R9.SKINS["conseiller"] = (232, 196, 166)

SPK = ["vo", "vo", "conseiller", "lea", "vo", "vo", "vo", "vo", "lea", "vo", "vo", "vo", "vo"]
NAME = {"lea": "LÉA", "conseiller": "LE CONSEILLER", "vo": "MR SECK"}
NCOL = {"lea": (236, 170, 150), "conseiller": (196, 200, 214), "vo": (214, 190, 130)}

KEYW = {"hôtesse", "payer", "euro", "léa", "voler", "formation", "mille", "travail", "certificat", "garantie", "cabine", "cca",
        "dix-huit", "agréée", "examens", "qcm", "soixante-dix", "soixante-quinze", "pratique", "sécurité", "secours", "l'eau", "apte",
        "cinquante", "cpf", "l'alternance", "paient", "différence", "l'anglais", "près", "l'europe", "cinq", "valable", "questions",
        "embauchés", "financée", "décortique", "abonne-toi"}
HOLD = {k: 0.12 for k in range(13)}; HOLD.update({0: 0.3, 3: 0.2, 4: 0.25, 7: 0.3, 9: 0.15, 10: 0.25, 11: 0.35})

PLAN_DEF = [(0, None, 1, "hook"), (0, "payer", 1, "pay"),
            (1, None, 1, "lea"),
            (2, None, 1, "school"),
            (3, None, 1, "shock"),
            (4, None, 1, "nogarantee"),
            (5, None, 1, "cabin_intro"), (5, "certificat", 1, "cca"), (5, "dix-huit", 1, "steps"), (5, "puis", 1, "exams2"),
            (6, None, 1, "qcm"), (6, "pratique", 1, "fire"), (6, "gestes", 1, "firstaid"), (6, "et", 2, "pool"), (6, "aussi", 1, "doctor"),
            (7, None, 1, "exam_fee"), (7, "l'école,", 1, "school_fee"), (7, "Mais", 1, "two_ways"), (7, "Un", 1, "cpf"),
            (7, "Deux", 3, "alternance"), (7, "Certaines", 1, "paid"),
            (8, None, 1, "lea_asks"),
            (9, None, 1, "english"), (9, "Les", 1, "loupe"),
            (10, None, 1, "europe"), (10, "mais", 1, "expire"),
            (11, None, 1, "three_q"), (11, "Est-elle", 1, "checklist"),
            (12, None, 1, "share"), (12, "dis-moi", 1, "ask"), (12, "Abonne", 1, "loop")]

def _cl(x): return max(0.0, min(1.0, x))
def mix(c1, c2, f): return tuple(int(a + (b - a) * f) for a, b in zip(c1, c2))
def pop(a, dur=0.25): return 0.0 if a <= 0 else (min(1.0, back(a / dur)) if a < dur else 1.0)

# ---------- personnages ----------
def talk(V, tt, k, rest):
    lt = tt - V.STARTS[k]
    for _, a, b in V.CLIPS[k]["words"]:
        if a - 0.02 <= lt <= b + 0.02: return ("o", "big", "flat", "o")[int(tt * 11) % 4]
    return rest
def lea(d, x, feet, h=430, eyes="dot", mouth="smile", look=0.0, pnc=False, **kw):
    r = person(d, x, feet, h, "lea_pnc" if pnc else "lea", eyes, mouth, look, "long", (34, 24, 20), **kw)
    if pnc:   # foulard d'uniforme
        hx, hy, rr = r
        d.polygon([(hx - rr * 0.55, hy + rr * 1.2), (hx + rr * 0.55, hy + rr * 1.2), (hx, hy + rr * 1.75)], fill=GOLD, outline=(170, 130, 60))
    return r
def Le(V, tt, k, d, x=360, h=430, eyes="dot", mouth="smile", look=0.0, **kw):
    return lea(d, x, FLOOR + 170, h, eyes, talk(V, tt, k, mouth) if SPK[k] == "lea" else mouth, look, **kw)
def Co(V, tt, k, d, x=360, h=440, eyes="dot", mouth="smile", look=0.0, **kw):
    return person(d, x, FLOOR + 170, h, "conseiller", eyes, talk(V, tt, k, mouth) if SPK[k] == "conseiller" else mouth, look,
                  "short", (110, 104, 98), glasses=True, **kw)

# ---------- décors clairs ----------
def cloud(d, x, y, s=1.0, col=(250, 252, 255)):
    for dx, dy, r in ((-56, 12, 36), (-14, -10, 48), (36, -2, 42), (76, 14, 30)):
        d.ellipse([x + (dx - r) * s, y + (dy - r) * s, x + (dx + r) * s, y + (dy + r) * s], fill=col)
    d.rounded_rectangle([x - 90 * s, y + 4 * s, x + 104 * s, y + 44 * s], max(1, int(20 * s)), fill=col)
def sky(im, tt, ground=False):
    d = ImageDraw.Draw(im)
    for y in range(0, H, 8): d.rectangle([0, y, W, y + 8], fill=(int(140 + 80 * y / H), int(190 + 44 * y / H), int(236 + 14 * y / H)))
    g = E.glow_layer(lambda q: q.ellipse([520, 68, 680, 228], fill=(255, 240, 200, 110)), 30); im.paste(g, (0, 0), g)
    d = ImageDraw.Draw(im); d.ellipse([548, 96, 652, 200], fill=(255, 238, 186))
    for j, (x0, y0, s, v) in enumerate(((120, 250, 1.0, 14), (520, 430, 0.75, 9), (260, 650, 1.15, 18), (600, 790, 0.9, 12))):
        cloud(d, (x0 - tt * v) % (W + 320) - 160, y0, s)
    if ground:
        d.rectangle([0, FLOOR - 70, W, H], fill=(176, 182, 192)); d.rectangle([0, FLOOR - 76, W, FLOOR - 66], fill=(150, 156, 168))
        for x in range(-40, W, 170): d.rectangle([x, FLOOR + 20, x + 96, FLOOR + 32], fill=(246, 230, 150))
    return d
def plane(d, x, y, s=1.0, livery=CAFB):   # avion de ligne vu de profil, nez à droite
    lw = max(1, int(3 * s)); L, R = x - 240 * s, x + 240 * s
    d.polygon([(x - 10 * s, y - 6 * s), (x + 50 * s, y - 6 * s), (x - 20 * s, y - 70 * s), (x - 60 * s, y - 70 * s)], fill=(190, 198, 212))
    d.polygon([(L + 40 * s, y - 28 * s), (L + 2 * s, y - 120 * s), (L + 52 * s, y - 120 * s), (L + 110 * s, y - 28 * s)], fill=livery)
    d.rounded_rectangle([L, y - 36 * s, R, y + 36 * s], max(1, int(36 * s)), fill=(248, 249, 252), outline=(170, 180, 196), width=lw)
    d.rectangle([L + 40 * s, y + 8 * s, R - 40 * s, y + 16 * s], fill=livery)
    for i in range(15):
        wx = L + 80 * s + i * 22 * s
        d.ellipse([wx - 6 * s, y - 16 * s, wx + 6 * s, y - 2 * s], fill=(84, 112, 152))
    d.rounded_rectangle([R - 100 * s, y - 26 * s, R - 76 * s, y + 22 * s], max(1, int(6 * s)), outline=(170, 180, 196), width=lw)
    d.polygon([(R - 52 * s, y - 20 * s), (R - 22 * s, y - 20 * s), (R - 8 * s, y - 6 * s), (R - 52 * s, y - 6 * s)], fill=(60, 82, 116))
    d.polygon([(L + 30 * s, y + 4 * s), (L - 16 * s, y + 22 * s), (L + 70 * s, y + 22 * s), (L + 96 * s, y + 4 * s)], fill=(206, 212, 226))
    d.polygon([(x - 40 * s, y + 18 * s), (x + 60 * s, y + 18 * s), (x - 50 * s, y + 120 * s), (x - 100 * s, y + 120 * s)],
              fill=(222, 228, 238), outline=(170, 180, 196), width=lw)
    d.rounded_rectangle([x - 50 * s, y + 44 * s, x + 40 * s, y + 76 * s], max(1, int(16 * s)), fill=(150, 160, 178))
    d.ellipse([x + 26 * s, y + 44 * s, x + 46 * s, y + 76 * s], fill=(90, 100, 118))
def bedroom(im, tt, plane_u=None, dim=0.0):   # chambre de Léa : grande fenêtre sur le ciel
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, FLOOR + 40], fill=(232, 226, 240)); d.rectangle([0, FLOOR + 40, W, H], fill=(190, 160, 132))
    for x in range(-40, W + 120, 110): d.line([(x, FLOOR + 40), (x - 60, H)], fill=(176, 146, 118), width=3)
    d.rectangle([0, FLOOR + 30, W, FLOOR + 44], fill=(248, 246, 250))
    win = Image.new("RGB", (300, 360)); wd = ImageDraw.Draw(win)
    for y in range(0, 360, 6): wd.rectangle([0, y, 300, y + 6], fill=(int(150 + 60 * y / 360), int(196 + 30 * y / 360), int(238 + 10 * y / 360)))
    cloud(wd, (230 - tt * 10) % 440 - 70, 260, 0.7)
    if plane_u is not None: plane(wd, -110 + 520 * plane_u, 150 - 50 * plane_u, 0.32)
    im.paste(win, (60, 150)); d = ImageDraw.Draw(im)
    d.rectangle([52, 142, 368, 518], outline=(250, 250, 248), width=12)
    d.line([(210, 150), (210, 510)], fill=(250, 250, 248), width=8)
    d.rectangle([570, 420, 712, 432], fill=(170, 130, 96)); plane(d, 640, 392, 0.2, CORAL)
    g = E.glow_layer(lambda q: q.rectangle([60, 150, 360, 510], fill=(255, 255, 255, 60)), 40); im.paste(g, (0, 0), g)
    d = ImageDraw.Draw(im)
    if dim: im.paste(Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), dim * 0.3)); d = ImageDraw.Draw(im)
    return d

VX, VY = 360, 470
def cpt(lx, hy, u):   # perspective de la cabine : lx -1 (gauche) → 1 (droite), hy 0 (sol) → 1 (plafond), u 0 (devant) → 1 (fond)
    f = 1 - (1 - u) ** 2.2
    xl, xr = -80 + (VX - 120 + 80) * f, W + 80 - (W + 80 - VX - 120) * f
    yf, yc = H + 60 - (H + 60 - VY - 160) * f, -60 + (VY - 130 + 60) * f
    return (xl + (xr - xl) * (lx + 1) / 2, yf + (yc - yf) * hy)
def quad(d, a, b, c, e, fill, outline=None):
    d.polygon([a, b, c, e], fill=fill, outline=outline)
def flames(im, x, y, s, tt):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); q = ImageDraw.Draw(lay)
    q.ellipse([x - 150 * s, y - 170 * s, x + 150 * s, y + 40 * s], fill=(255, 150, 60, 70))
    for j, (col, sc) in enumerate((((236, 110, 40), 1.0), ((250, 180, 60), 0.72), ((255, 236, 170), 0.42))):
        pts = [(x - 70 * s * sc, y)]
        for i in range(1, 10):
            px = x - 70 * s * sc + 140 * s * sc * i / 10
            hh = (150 if i % 2 else 90) * s * sc * (0.8 + 0.25 * math.sin(tt * 13 + i * 1.7 + j))
            pts.append((px, y - hh))
        pts.append((x + 70 * s * sc, y))
        q.polygon(pts, fill=col + (240,))
    lay = lay.filter(ImageFilter.GaussianBlur(4)); im.paste(lay, (0, 0), lay)
def cabin(im, tt, smoke=0.0, fire=None):   # cabine d'avion en perspective (sièges bleus, allée)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, H], fill=(226, 228, 236))
    quad(d, cpt(-1, 1, 0), cpt(1, 1, 0), cpt(1, 1, 1), cpt(-1, 1, 1), (246, 246, 250))
    quad(d, cpt(-1, 0, 0), cpt(1, 0, 0), cpt(1, 0, 1), cpt(-1, 0, 1), (156, 164, 182))
    quad(d, cpt(-0.3, 0, 0), cpt(0.3, 0, 0), cpt(0.3, 0, 1), cpt(-0.3, 0, 1), (70, 92, 140))
    for sg in (-1, 1):
        quad(d, cpt(sg, 0, 0), cpt(sg, 0, 1), cpt(sg, 1, 1), cpt(sg, 1, 0), (232, 234, 242))
        for u in (0.12, 0.28, 0.44, 0.6, 0.76):
            quad(d, cpt(sg, 0.63, u - 0.035), cpt(sg, 0.63, u + 0.035), cpt(sg, 0.5, u + 0.035), cpt(sg, 0.5, u - 0.035), (176, 208, 238), (150, 160, 176))
        quad(d, cpt(sg, 0.72, 0), cpt(sg * 0.5, 0.72, 0), cpt(sg * 0.5, 0.72, 1), cpt(sg, 0.72, 1), (214, 218, 228))
        quad(d, cpt(sg * 0.5, 0.92, 0), cpt(sg * 0.5, 0.92, 1), cpt(sg * 0.5, 0.72, 1), cpt(sg * 0.5, 0.72, 0), (250, 250, 252), (200, 204, 214))
    (bx0, by0), (bx1, by1) = cpt(-1, 1, 1), cpt(1, 0, 1)
    d.rectangle([bx0, by0, bx1, by1], fill=(214, 218, 228)); d.rectangle([VX - 44, by0 + 20, VX + 44, by1], fill=(64, 84, 132))
    for u in (0.1, 0.3, 0.5, 0.7):
        a, b = cpt(-0.08, 0.995, u), cpt(0.08, 0.995, u + 0.06); d.rectangle([a[0], min(a[1], b[1]), b[0], max(a[1], b[1]) + 2], fill=(255, 250, 230))
    for i in range(6, -1, -1):
        u = 0.06 + i * 0.13
        for sg in (-1, 1):
            (x0, y0), (x1, y1) = cpt(sg * 0.97, 0.46, u), cpt(sg * 0.3, 0.0, u)
            xa, xb = min(x0, x1), max(x0, x1); r = max(3, int((xb - xa) * 0.12))
            d.rounded_rectangle([xa, y0, xb, y1], r, fill=(52, 92, 150), outline=(36, 66, 112), width=max(1, int(r * 0.3)))
            hy0 = cpt(0, 0.4, u)[1]
            d.rounded_rectangle([xa + (xb - xa) * 0.18, y0 + 2, xb - (xb - xa) * 0.18, hy0], r, fill=(236, 238, 244))
    if fire is not None: flames(im, fire[0], fire[1], fire[2], tt)
    if smoke > 0:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); q = ImageDraw.Draw(lay); r_ = random.Random(3)
        for j in range(24):
            x = r_.uniform(-40, W + 40) + 30 * math.sin(tt * 0.7 + j); y = r_.uniform(60, 760) + 20 * math.sin(tt * 0.5 + j * 2); rr = r_.uniform(70, 170)
            q.ellipse([x - rr, y - rr * 0.7, x + rr, y + rr * 0.7], fill=(118, 122, 132, int(80 * smoke)))
        lay = lay.filter(ImageFilter.GaussianBlur(26)); im.paste(lay, (0, 0), lay)
    return ImageDraw.Draw(im)
def pool(im, tt):   # piscine : mur carrelé, lignes d'eau, reflets
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 420], fill=(228, 238, 244))
    for x in range(0, W, 48): d.line([(x, 0), (x, 420)], fill=(206, 222, 232), width=2)
    for y in range(0, 420, 48): d.line([(0, y), (W, y)], fill=(206, 222, 232), width=2)
    d.rectangle([0, 400, W, 444], fill=(244, 246, 250))
    for y in range(444, H, 8): d.rectangle([0, y, W, y + 8], fill=(int(80 + 30 * (y - 444) / 840), int(176 - 40 * (y - 444) / 840), int(216 - 24 * (y - 444) / 840)))
    for j in range(13):
        y = 470 + j * 36; ph = tt * 2 + j
        d.line([(x, y + 6 * math.sin(ph + x * 0.03)) for x in range(0, W + 20, 20)], fill=(150, 214, 236), width=3)
    for y in (560, 800):
        for x in range(0, W, 28): d.ellipse([x, y - 8, x + 20, y + 8], fill=RECRED if (x // 28) % 2 else WHITE)
    return d
def school_bld(d, x, base, w=440, h=340):   # école de formation (inventée)
    d.rectangle([x - w / 2 + 10, base - h + 10, x + w / 2 + 10, base + 10], fill=(30, 36, 50))
    d.rectangle([x - w / 2, base - h, x + w / 2, base], fill=(240, 232, 214), outline=(190, 172, 140), width=4)
    d.rectangle([x - w / 2 - 16, base - h - 62, x + w / 2 + 16, base - h], fill=CAFB)
    d.text((x, base - h - 31), "ÉCOLE", font=font(36), fill=WHITE, anchor="mm")
    for j in range(4):
        for i in range(2):
            wx = x - w / 2 + 60 + j * (w - 120) / 3; wy = base - h + 40 + i * 110
            d.rounded_rectangle([wx - 30, wy, wx + 30, wy + 70], 10, fill=(176, 208, 238), outline=(150, 160, 176), width=3)
    d.rounded_rectangle([x - 46, base - 120, x + 46, base], 12, fill=(120, 90, 70))
    plane(d, x, base - 152, 0.16, CORAL)

# ---------- accessoires ----------
def star(d, x, y, r, col=(240, 200, 90)):
    if r < 2: return
    d.polygon([(x + (r if j % 2 == 0 else r * 0.45) * math.cos(-math.pi / 2 + j * math.pi / 5),
                y + (r if j % 2 == 0 else r * 0.45) * math.sin(-math.pi / 2 + j * math.pi / 5)) for j in range(10)], fill=col, outline=(150, 110, 40), width=2)
def card(im, x, y, head, val, col, a, w=290):   # compteur : bandeau de couleur + montant
    if a < 0: return
    d = ImageDraw.Draw(im); k = back(a / 0.25) if a < 0.25 else 1.0
    if k < 0.05: return
    ww, hh = w * k, 140 * k; x0, y0, x1, y1 = x - ww / 2, y - hh / 2, x + ww / 2, y + hh / 2
    d.rounded_rectangle([x0 + 6, y0 + 8, x1 + 6, y1 + 8], int(20 * k), fill=(30, 36, 50))
    d.rounded_rectangle([x0, y0, x1, y1], int(20 * k), fill=WHITE)
    d.rounded_rectangle([x0, y0, x1, y0 + 46 * k], int(20 * k), fill=col); d.rectangle([x0, y0 + 26 * k, x1, y0 + 46 * k], fill=col)
    d.text((x, y0 + 23 * k), head, font=font(max(8, int(24 * k))), fill=WHITE, anchor="mm")
    sz = max(8, int(48 * k))
    while sz > 10 and d.textlength(val, font=font(sz)) > ww - 26: sz -= 2
    d.text((x, y0 + 94 * k), val, font=font(sz), fill=INK, anchor="mm")
def price_tag(im, x, y, txt, a, tt, s=1.0, col=GOLD, rot=-6):   # étiquette de prix qui se balance
    if a < 0: return
    k = pop(a)
    if k < 0.05: return
    f = font(max(8, int(46 * s))); tw = f.getlength(txt); w, h = tw + 110 * s, 96 * s
    lay = Image.new("RGBA", (int(w + 40), int(h + 40)), (0, 0, 0, 0)); q = ImageDraw.Draw(lay); x0, y0 = 20, 20
    q.polygon([(x0 + 4, y0 + h / 2 + 6), (x0 + 44 * s, y0 + 6), (x0 + w + 4, y0 + 6), (x0 + w + 4, y0 + h + 6), (x0 + 44 * s, y0 + h + 6)], fill=(30, 36, 50, 200))
    q.polygon([(x0, y0 + h / 2), (x0 + 40 * s, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0 + 40 * s, y0 + h)], fill=col + (255,), outline=(130, 96, 40, 255))
    q.ellipse([x0 + 20 * s, y0 + h / 2 - 9 * s, x0 + 38 * s, y0 + h / 2 + 9 * s], fill=(30, 36, 50, 255))
    q.text((x0 + 40 * s + (w - 40 * s) / 2, y0 + h / 2 + 2), txt, font=f, fill=INK + (255,), anchor="mm")
    lay = lay.rotate(rot + 4 * math.sin(tt * 2.4), expand=True, resample=Image.BICUBIC)
    if k != 1.0: lay = lay.resize((max(1, int(lay.width * k)), max(1, int(lay.height * k))))
    im.paste(lay, (int(x - lay.width / 2), int(y - lay.height / 2)), lay)
def stamp(im, txt, x, y, a, col=CORAL, rot=-12, size=44):   # tampon qui s'écrase
    if a < 0: return
    k = 1.0 + 1.3 * (1 - ease(min(1.0, a / 0.15))); f = font(size); tw = f.getlength(txt)
    lay = Image.new("RGBA", (int(tw + 64), int(size * 2.1)), (0, 0, 0, 0)); q = ImageDraw.Draw(lay)
    q.rounded_rectangle([6, 6, lay.width - 6, lay.height - 6], 16, fill=(255, 255, 255, 215), outline=col + (255,), width=7)
    q.text((lay.width / 2, lay.height / 2 + 2), txt, font=f, fill=col + (255,), anchor="mm")
    lay = lay.rotate(rot, expand=True, resample=Image.BICUBIC)
    if k != 1.0: lay = lay.resize((max(1, int(lay.width * k)), max(1, int(lay.height * k))))
    im.paste(lay, (int(x - lay.width / 2), int(y - lay.height / 2)), lay)
def paper(d, x0, y0, x1, y1, r=14):
    d.rounded_rectangle([x0 + 8, y0 + 10, x1 + 8, y1 + 10], r, fill=(30, 36, 50)); d.rounded_rectangle([x0, y0, x1, y1], r, fill=WHITE)
def cca_card(d, x, y, k=1.0, grey=0.0):   # carte « CCA » dessinée (pas un vrai document)
    if k < 0.05: return
    col = mix(CAFB, (150, 152, 160), grey); w, h = 440 * k, 270 * k; x0, y0, x1, y1 = x - w / 2, y - h / 2, x + w / 2, y + h / 2
    d.rounded_rectangle([x0 + 8, y0 + 10, x1 + 8, y1 + 10], int(26 * k), fill=(30, 36, 50))
    d.rounded_rectangle([x0, y0, x1, y1], int(26 * k), fill=mix(WHITE, (226, 226, 230), grey))
    d.rounded_rectangle([x0, y0, x1, y0 + 74 * k], int(26 * k), fill=col); d.rectangle([x0, y0 + 44 * k, x1, y0 + 74 * k], fill=col)
    d.text((x0 + 30 * k, y0 + 38 * k), "CCA", font=font(max(8, int(46 * k))), fill=WHITE, anchor="lm")
    plane(d, x1 - 80 * k, y0 + 40 * k, 0.12 * k, mix(GOLD, (200, 200, 206), grey))
    d.rounded_rectangle([x0 + 30 * k, y0 + 100 * k, x0 + 140 * k, y1 - 30 * k], int(12 * k), fill=mix((214, 226, 240), (210, 210, 214), grey))
    d.ellipse([x0 + 62 * k, y0 + 116 * k, x0 + 108 * k, y0 + 162 * k], fill=mix((196, 140, 104), (170, 170, 176), grey))
    d.chord([x0 + 46 * k, y0 + 166 * k, x0 + 124 * k, y0 + 240 * k], 180, 360, fill=mix((40, 58, 104), (140, 140, 148), grey))
    for j, ww in enumerate((0.9, 0.7, 0.8)):
        d.rounded_rectangle([x0 + 170 * k, y0 + (112 + j * 42) * k, x0 + (170 + 230 * ww) * k, y0 + (130 + j * 42) * k], int(8 * k), fill=mix((206, 212, 224), (214, 214, 218), grey))
def wallet(d, x, y, s=1.0):
    d.rounded_rectangle([x - 110 * s, y - 70 * s, x + 110 * s, y + 70 * s], int(22 * s), fill=(120, 80, 56), outline=(80, 50, 34), width=4)
    d.rounded_rectangle([x - 110 * s, y - 70 * s, x + 110 * s, y - 20 * s], int(22 * s), fill=(146, 100, 70))
    d.rounded_rectangle([x + 40 * s, y - 16 * s, x + 110 * s, y + 24 * s], int(12 * s), fill=(146, 100, 70), outline=(80, 50, 34), width=3)
    d.ellipse([x + 62 * s, y - 6 * s, x + 82 * s, y + 14 * s], fill=GOLD)
def extinguisher(d, x, y, s=1.0):
    d.rounded_rectangle([x - 24 * s, y - 60 * s, x + 24 * s, y + 80 * s], int(20 * s), fill=(214, 52, 46), outline=(140, 30, 30), width=3)
    d.rectangle([x - 10 * s, y - 80 * s, x + 10 * s, y - 60 * s], fill=(60, 60, 70))
    d.line([(x + 8 * s, y - 76 * s), (x + 50 * s, y - 100 * s)], fill=(40, 40, 50), width=max(2, int(9 * s)))
    d.rounded_rectangle([x - 17 * s, y - 20 * s, x + 17 * s, y + 14 * s], 4, fill=WHITE)
    return (x + 50 * s, y - 100 * s)
def swimmer(d, x, y, tt, r=40):   # Léa qui nage, gilet de sauvetage
    a = math.sin(tt * 6)
    d.line([(x + r * 0.9, y + r * 0.7), (x + r * 2.3, y + r * 0.3 - 40 * a)], fill=(196, 140, 104), width=int(r * 0.42))
    d.line([(x - r * 0.9, y + r * 0.7), (x - r * 2.1, y + r * 0.4 + 40 * a)], fill=(196, 140, 104), width=int(r * 0.42))
    d.ellipse([x - r * 1.55, y + r * 0.35, x + r * 1.55, y + r * 1.45], fill=(244, 196, 60), outline=(200, 150, 40), width=4)
    d.ellipse([x - r, y - r, x + r, y + r], fill=(196, 140, 104))
    d.chord([x - r * 1.06, y - r * 1.12, x + r * 1.06, y + r * 0.45], 180, 360, fill=(34, 24, 20))
    for sg in (-1, 1): d.ellipse([x + sg * r * 0.42 - 5, y + r * 0.1 - 5, x + sg * r * 0.42 + 5, y + r * 0.1 + 5], fill=INK)
    d.arc([x - r * 0.3, y + r * 0.2, x + r * 0.3, y + r * 0.6], 20, 160, fill=INK, width=3)
    for j in range(5):
        ph = tt * 5 + j * 1.3; d.ellipse([x + r * 2.4 + 18 * math.cos(ph) - 6, y + r * 0.2 + 12 * math.sin(ph) - 6,
                                          x + r * 2.4 + 18 * math.cos(ph) + 6, y + r * 0.2 + 12 * math.sin(ph) + 6], fill=(236, 248, 252))
def raft(d, x, y, tt):   # canot de sauvetage
    b = 6 * math.sin(tt * 2)
    d.ellipse([x - 140, y - 50 + b, x + 140, y + 60 + b], fill=(236, 150, 50), outline=(170, 96, 30), width=5)
    d.ellipse([x - 104, y - 24 + b, x + 104, y + 34 + b], fill=(250, 196, 90))
    for j in range(7): d.arc([x - 140 + j * 40, y + 20 + b, x - 110 + j * 40, y + 50 + b], 0, 180, fill=WHITE, width=3)
def firstaid(d, x, y, s=1.0):   # trousse de secours (croix blanche sur vert)
    d.rounded_rectangle([x - 40 * s, y - 104 * s, x + 40 * s, y - 64 * s], int(14 * s), outline=(30, 100, 60), width=max(2, int(11 * s)))
    d.rounded_rectangle([x - 120 * s, y - 74 * s, x + 128 * s, y + 92 * s], int(24 * s), fill=(30, 36, 50))
    d.rounded_rectangle([x - 128 * s, y - 80 * s, x + 120 * s, y + 84 * s], int(24 * s), fill=(56, 150, 96), outline=(30, 100, 60), width=4)
    d.rectangle([x - 18 * s, y - 50 * s, x + 18 * s, y + 56 * s], fill=WHITE); d.rectangle([x - 54 * s, y - 14 * s, x + 54 * s, y + 22 * s], fill=WHITE)
def heart(d, x, y, r, col=CORAL):
    if r < 2: return
    d.ellipse([x - r, y - r * 0.6, x, y + r * 0.35], fill=col); d.ellipse([x, y - r * 0.6, x + r, y + r * 0.35], fill=col)
    d.polygon([(x - r * 0.98, y), (x + r * 0.98, y), (x, y + r * 1.05)], fill=col)
def qcm_sheet(d, x0, y0, w, n_done):
    paper(d, x0, y0, x0 + w, y0 + 520)
    d.text((x0 + 30, y0 + 44), "QCM", font=font(44), fill=CAFB, anchor="lm")
    d.text((x0 + w - 30, y0 + 46), "EXAMEN THÉORIQUE", font=font(20), fill=(120, 126, 140), anchor="rm")
    d.line([(x0 + 24, y0 + 84), (x0 + w - 24, y0 + 84)], fill=(214, 218, 228), width=3)
    for i in range(8):
        y = y0 + 128 + i * 50
        d.text((x0 + 44, y), "%d" % (i + 1), font=font(22), fill=(120, 126, 140), anchor="mm")
        for j, L in enumerate("ABCD"):
            cx = x0 + 120 + j * 82; on = i < n_done and j == (i * 7 + 3) % 4
            d.ellipse([cx - 16, y - 16, cx + 16, y + 16], fill=CAFB if on else WHITE, outline=(150, 156, 170), width=3)
            d.text((cx, y), L, font=font(16), fill=WHITE if on else (120, 126, 140), anchor="mm")
        if i < n_done: d.line([(x0 + 450, y - 2), (x0 + 462, y + 10), (x0 + 486, y - 14)], fill=MINT, width=6)
def gauge(d, x0, y, w, p, mark=0.75):   # jauge « 75 % »
    d.rounded_rectangle([x0, y, x0 + w, y + 46], 23, fill=(226, 230, 238), outline=(170, 176, 188), width=3)
    if p > 0.01: d.rounded_rectangle([x0, y, x0 + max(46, w * mark * p), y + 46], 23, fill=MINT)
    mx = x0 + w * mark; d.line([(mx, y - 14), (mx, y + 60)], fill=GOLD, width=7)
    d.text((mx, y - 34), "75 %", font=font(28), fill=WHITE, anchor="mm", stroke_width=4, stroke_fill=(20, 24, 34))
def doc_lines(d, x0, y0, x1, n, gap=40, col=(214, 218, 228)):
    for j in range(n):
        xe = x1 - (j % 3) * 40
        if xe > x0 + 16: d.rounded_rectangle([x0, y0 + j * gap, xe, y0 + j * gap + 14], 7, fill=col)
def contract(d, x, y, sign_p):   # contrat d'alternance (dessiné, pas un vrai modèle)
    paper(d, x - 180, y - 240, x + 180, y + 240)
    d.text((x, y - 196), "CONTRAT", font=font(34), fill=CAFB, anchor="mm"); d.text((x, y - 154), "D'ALTERNANCE", font=font(28), fill=CAFB, anchor="mm")
    doc_lines(d, x - 140, y - 100, x + 140, 5)
    d.line([(x - 140, y + 170), (x + 140, y + 170)], fill=(150, 156, 170), width=3)
    if sign_p > 0:
        pts = [(x - 120 + 240 * u, y + 150 - 22 * math.sin(u * 19) * (1 - u * 0.5)) for u in [sign_p * i / 40 for i in range(41)]]
        d.line(pts, fill=(40, 60, 120), width=5)
        px, py = pts[-1]; d.line([(px, py), (px + 60, py - 90)], fill=(60, 60, 70), width=12); d.polygon([(px - 4, py + 2), (px + 8, py - 18), (px + 2, py - 20)], fill=GOLD)
def cv_paper(d, x, y):
    paper(d, x - 190, y - 240, x + 190, y + 240)
    d.ellipse([x - 160, y - 210, x - 90, y - 140], fill=(196, 140, 104)); d.text((x - 60, y - 176), "CV", font=font(44), fill=CAFB, anchor="lm")
    for j, (lab, yy) in enumerate((("FORMATION", y - 90), ("EXPÉRIENCE", y + 10), ("LANGUES", y + 110))):
        d.text((x - 160, yy), lab, font=font(22), fill=(110, 116, 130), anchor="lm")
        doc_lines(d, x - 160, yy + 26, x + 150, 1 if j == 2 else 2, 30)
    d.rounded_rectangle([x - 160, y + 150, x + 20, y + 192], 20, fill=(232, 238, 248)); d.text((x - 70, y + 171), "ANGLAIS", font=font(22), fill=CAFB, anchor="mm")
def loupe(im, x, y, r=96):   # loupe sur « ANGLAIS »
    d = ImageDraw.Draw(im)
    d.line([(x + r * 0.7, y + r * 0.7), (x + r * 1.6, y + r * 1.6)], fill=(90, 70, 50), width=26)
    d.ellipse([x - r, y - r, x + r, y + r], fill=(236, 244, 252))
    d.rounded_rectangle([x - r * 0.9, y - 30, x + r * 0.9, y + 30], 28, fill=(214, 228, 248)); d.text((x, y), "ANGLAIS", font=font(34), fill=CAFB, anchor="mm")
    d.ellipse([x - r, y - r, x + r, y + r], outline=(60, 66, 80), width=14)
def stars_ring(d, cx, cy, R, n, r=24):
    for j in range(n):
        a = -math.pi / 2 + j * 2 * math.pi / 12; star(d, cx + R * math.cos(a), cy + R * math.sin(a), r)
def years_bar(d, x0, y, w, p):   # cinq cases « 1 AN » … « 5 ANS »
    cw = w / 5
    for j in range(5):
        x = x0 + j * cw; q = _cl(p * 5 - j)
        d.rounded_rectangle([x + 5, y, x + cw - 5, y + 72], 14, fill=WHITE, outline=(170, 176, 188), width=3)
        if q > 0.02: d.rounded_rectangle([x + 5, y, x + 5 + (cw - 10) * q, y + 72], 14, fill=CORAL)
        d.text((x + cw / 2, y + 36), "%d AN%s" % (j + 1, "S" if j else ""), font=font(22), fill=WHITE if q > 0.6 else INK, anchor="mm")
def clipboard(d, x0, y0, x1, y1):
    d.rounded_rectangle([x0 + 8, y0 + 10, x1 + 8, y1 + 10], 24, fill=(30, 36, 50))
    d.rounded_rectangle([x0, y0, x1, y1], 24, fill=(176, 128, 86)); d.rounded_rectangle([x0 + 22, y0 + 46, x1 - 22, y1 - 22], 12, fill=WHITE)
    d.rounded_rectangle([(x0 + x1) / 2 - 86, y0 - 22, (x0 + x1) / 2 + 86, y0 + 42], 14, fill=(150, 156, 170))
def door(d, x, base, num, k, col):
    if k < 0.05: return
    w, h = 170 * k, 300 * k
    d.rounded_rectangle([x - w / 2 - 12 * k, base - h - 12 * k, x + w / 2 + 12 * k, base], int(18 * k), fill=(90, 96, 110))
    d.rounded_rectangle([x - w / 2, base - h, x + w / 2, base], int(14 * k), fill=col)
    d.ellipse([x + w / 2 - 34 * k, base - h / 2 - 10 * k, x + w / 2 - 14 * k, base - h / 2 + 10 * k], fill=GOLD)
    d.ellipse([x - 44 * k, base - h + 30 * k, x + 44 * k, base - h + 118 * k], fill=WHITE)
    d.text((x, base - h + 74 * k), num, font=font(max(8, int(60 * k))), fill=INK, anchor="mm")
def paper_plane(d, x, y, s=1.0):
    d.polygon([(x + 64 * s, y), (x - 54 * s, y - 36 * s), (x - 20 * s, y + 4 * s)], fill=WHITE, outline=(150, 156, 170))
    d.polygon([(x + 64 * s, y), (x - 20 * s, y + 4 * s), (x - 36 * s, y + 36 * s)], fill=(214, 220, 232), outline=(150, 156, 170))
def qmark(im, x, y, a, col, size=150):
    k = pop(a, 0.3)
    if k < 0.05: return
    d = ImageDraw.Draw(im); d.text((x, y), "?", font=font(max(8, int(size * k))), fill=col, anchor="mm", stroke_width=8, stroke_fill=(20, 24, 34))
def sub_button(im, lt, s, s0):   # « abonne-toi » : S'ABONNER → ABONNÉ
    b = lt - 0.05
    if b <= 0: return
    kb = back(b / 0.2) if b < 0.2 else 1.0; pressed = b > 0.35; cx, cy = 360, 560
    if kb > 0.1:
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([cx - 160 * kb, cy - 50 * kb, cx + 160 * kb, cy + 50 * kb], int(26 * kb), fill=(120, 120, 130) if pressed else RECRED)
        d.text((cx, cy), "ABONNÉ" if pressed else "S'ABONNER", font=font(int(36 * min(1, kb))), fill=WHITE, anchor="mm")
    if pressed: s("click", s0 + 0.4); s("sparkle", s0 + 0.42)

def scene_raw(V, name, im, lt, dur, tt, s0):
    s, T = V.sfx, V.T
    d = ImageDraw.Draw(im)
    if name in ("hook", "loop"):   # avion dans le ciel : le rêve
        d = sky(im, tt); u = _cl(lt / max(1.0, dur))
        if name == "hook":
            V.hook_sounds(); s("fly", s0 + 0.15)
            plane(d, 170 + 230 * u, 380 - 50 * u, 1.0)
            Le(V, tt, 0, d, 560, 420, "happy", "smile", -0.3, pnc=True)
            tag(im, "HÔTESSE DE L'AIR", 360, 150, lt + 0.25, CAFB, WHITE, 38, -3)
        else:
            plane(d, 150 + 260 * u, 360 - 40 * u, 0.9)
            Le(V, tt, 12, d, 560, 400, "happy", "smile", -0.3, pnc=True)
            tag(im, "ABONNE-TOI", 360, 150, lt, GOLD, INK, 36, -3)
            sub_button(im, lt, s, s0)
    elif name == "pay":   # « …il faut souvent payer avant de gagner le moindre euro. »
        d = LK.stage(im, tt, 360)
        Le(V, tt, 0, d, 190, 420, "wide", "o", 0.4)
        a = tt - T(0, "payer"); wallet(d, 470, 660, 1.2)
        for j in range(5):
            b = a - 0.05 - j * 0.15
            if 0 < b < 0.9: w = ease(min(1.0, b / 0.85)); P.banknote(d, 470 + 300 * w, 620 - 300 * w, 0.5, "€", (170, 214, 170), rot=-20 * w)
        E.slam_text(im, "PAYER AVANT", 360, 190, a, 68, CORAL, -3); s("slam", T(0, "payer")); s("cash", T(0, "payer") + 0.15)
        card(im, 470, 420, "GAGNÉ", "0 €", MINT, tt - T(0, "gagner")); s("sting", T(0, "euro."))
    elif name == "lea":   # « Voici Léa. Vingt ans, elle veut voler. »
        a = tt - T(1, "voler.") + 0.25
        d = bedroom(im, tt, _cl(a / 1.5) if a > 0 else None)
        Le(V, tt, 1, d, 480, 430, "happy" if a > 0 else "dot", "smile", -0.45)
        tag(im, "LÉA", 480, 160, tt - T(1, "Léa."), CORAL, WHITE, 38, -3); s("ui_tick", T(1, "Léa."))
        tag(im, "20 ANS", 480, 250, tt - T(1, "Vingt"), WHITE, INK, 32, 2); s("pop", T(1, "Vingt"))
        tag(im, "ELLE VEUT VOLER", 220, 610, tt - T(1, "voler."), CAFB, WHITE, 28, -2); s("fly", T(1, "voler."))
    elif name in ("school", "shock"):   # le conseiller : « deux mille trois cents euros » ; Léa : « Avant même d'avoir un travail ? »
        d = LK.office(im, tt, table=False, dim=0.06 if name == "shock" else 0.0)
        d.rectangle([586, 190, 704, 780], fill=(30, 36, 50)); d.rectangle([580, 184, 698, 774], fill=WHITE)
        d.rectangle([580, 184, 698, 250], fill=CAFB); plane(d, 639, 330, 0.18, CORAL)
        for j, wd in enumerate(("HÔTESSE", "STEWARD")): d.text((639, 420 + j * 40), wd, font=font(20), fill=INK, anchor="mm")
        d.rectangle([636, 774, 642, 900], fill=(150, 156, 170))
        if name == "school":
            Co(V, tt, 2, d, 450, 440, "dot", "smile", -0.4)
            Le(V, tt, 2, d, 150, 420, "dot", "smile", 0.5)
            d.rounded_rectangle([300, 760, 560, 796], 10, fill=(176, 140, 108)); d.rectangle([316, 796, 544, 1100], fill=(236, 238, 244))
            d.rounded_rectangle([340, 728, 430, 762], 6, fill=CAFB); d.rounded_rectangle([348, 734, 422, 756], 4, fill=WHITE)
            tag(im, "LA FORMATION", 360, 150, tt - T(2, "formation,"), WHITE, INK, 32, -2); s("paper", T(2, "formation,"))
            price_tag(im, 380, 300, "2 300 €", tt - T(2, "deux"), tt); s("cash", T(2, "deux")); s("sting", T(2, "euros."))
        else:
            Le(V, tt, 3, d, 330, 520, "wide", "o", 0.0)
            price_tag(im, 330, 170, "2 300 €", lt + 0.3, tt, 1.15, rot=4)
            tag(im, "AVANT MÊME D'AVOIR UN TRAVAIL ?", 330, 330, tt - T(3, "Avant"), CORAL, WHITE, 26, -2); s("boing", T(3, "Avant"))
    elif name == "nogarantee":   # « Oui. Et même avec le certificat, l'embauche n'est pas garantie. »
        d = LK.stage(im, tt, 360)
        E.slam_text(im, "OUI.", 360, 160, lt - 0.02, 80, GOLD, -3); s("slam", s0)
        a = tt - T(4, "certificat,"); k = pop(a)
        if k > 0.05:
            paper(d, 200 - 130 * k, 450 - 170 * k, 200 + 130 * k, 450 + 170 * k)
            d.text((200, 450 - 120 * k), "CERTIFICAT", font=font(max(8, int(28 * k))), fill=CAFB, anchor="mm")
            star(d, 200, 450, 44 * k); doc_lines(d, 200 - 90 * k, 450 + 70 * k, 200 + 90 * k, 2, 34)
        s("paper", T(4, "certificat,"))
        b = tt - T(4, "l'embauche"); kb = pop(b)
        if kb > 0.05:
            arrow(d, 340, 450, 340 + 60 * kb, 450, WHITE, 10)
            paper(d, 530 - 120 * kb, 450 - 170 * kb, 530 + 120 * kb, 450 + 170 * kb)
            d.text((530, 450 - 120 * kb), "EMBAUCHE", font=font(max(8, int(28 * kb))), fill=INK, anchor="mm")
            d.text((530, 470), "?", font=font(max(8, int(140 * kb))), fill=(150, 156, 170), anchor="mm")
        s("swoosh", T(4, "l'embauche"))
        stamp(im, "PAS GARANTIE", 470, 560, tt - T(4, "garantie."), CORAL, -12, 34); s("stamp", T(4, "garantie."))
    elif name == "cabin_intro":   # « Pour travailler en cabine dans une compagnie européenne… »
        d = cabin(im, tt)
        Le(V, tt, 5, d, 360, 440, "happy", "smile", 0.0, pnc=True, bob=4 * abs(math.sin(tt * 4)))
        tag(im, "EN CABINE", 360, 140, tt - T(5, "cabine"), CAFB, WHITE, 36, -3); s("ding", T(5, "cabine"))
        tag(im, "COMPAGNIE EUROPÉENNE", 360, 236, tt - T(5, "européenne,"), WHITE, INK, 30, 2); s("ui_tick", T(5, "européenne,"))
    elif name == "cca":   # « …il faut un certificat : le CCA. »
        d = LK.stage(im, tt, 360)
        tag(im, "IL FAUT UN CERTIFICAT", 360, 150, lt + 0.1, WHITE, INK, 32, -2); s("paper", s0)
        a = tt - T(5, "CCA."); cca_card(d, 360, 470, pop(a, 0.3)); s("ding", T(5, "CCA."))
        tag(im, "OBLIGATOIRE", 360, 700, a - 0.25, CORAL, WHITE, 34, 2); s("stamp", T(5, "CCA.") + 0.25)
    elif name == "steps":   # « Il faut avoir dix-huit ans, suivre une formation dans une école agréée par l'aviation civile… »
        d = LK.stage(im, tt, 360)
        paper(d, 70, 190, 650, 580, 22)
        d.text((360, 240), "POUR LE CCA", font=font(30), fill=CAFB, anchor="mm")
        rows = (("18 ANS MINIMUM", T(5, "dix-huit") - 0.1, T(5, "ans,") + 0.15, ""),
                ("ÉCOLE AGRÉÉE", T(5, "formation") - 0.1, T(5, "agréée") + 0.2, "PAR L'AVIATION CIVILE"))
        for j, (txt, ta, tc, sub) in enumerate(rows):
            y = 340 + j * 160; a = tt - ta
            if a > 0:
                k = pop(a); d.rounded_rectangle([110, y - 50 * k, 610, y + 50 * k], 18, fill=(240, 244, 250))
                P.checkbox(d, 160, y, 28, (tt - tc) / 0.3); d.rounded_rectangle([132, y - 28, 188, y + 28], 8, outline=(150, 156, 170), width=3)
                d.text((210, y - (12 if sub else 0)), txt, font=font(32), fill=INK, anchor="lm")
                if sub and tt > T(5, "l'aviation"): d.text((210, y + 30), sub, font=font(20), fill=(110, 116, 130), anchor="lm")
                s("ui_tick", ta + 0.1, key=("row", j)); s("ding", tc + 0.1, key=("chk", j))
        b = tt - T(5, "dix-huit")
        if b > 0:
            k = pop(b); d.ellipse([560 - 50 * k, 330 - 50 * k, 560 + 50 * k, 330 + 50 * k], fill=GOLD)
            d.text((560, 330), "18", font=font(max(8, int(40 * k))), fill=INK, anchor="mm")
    elif name == "exams2":   # « …puis réussir deux examens. »
        d = LK.stage(im, tt, 360)
        tag(im, "RÉUSSIR", 360, 150, tt - T(5, "réussir"), WHITE, INK, 34, -2)
        a = tt - T(5, "deux")
        for j, (lab, x) in enumerate((("THÉORIQUE", 220), ("PRATIQUE", 500))):
            k = pop(a - j * 0.12)
            if k > 0.05:
                paper(d, x - 120 * k, 470 - 160 * k, x + 120 * k, 470 + 160 * k)
                d.text((x, 470 - 112 * k), "EXAMEN", font=font(max(8, int(26 * k))), fill=(110, 116, 130), anchor="mm")
                d.text((x, 470 - 76 * k), lab, font=font(max(8, int(26 * k))), fill=CAFB, anchor="mm")
                doc_lines(d, x - 80 * k, 470 - 20 * k, x + 80 * k, 4, 40)
        s("paper", T(5, "deux")); s("paper", T(5, "deux") + 0.12)
        E.slam_text(im, "2 EXAMENS", 360, 720, tt - T(5, "examens."), 72, GOLD, -3); s("slam", T(5, "examens."))
    elif name == "qcm":   # « Un QCM d'au moins soixante-dix questions, avec soixante-quinze pour cent de bonnes réponses. »
        d = LK.stage(im, tt, 360)
        n = int(_cl((tt - T(6, "QCM")) / max(0.5, T(6, "réponses.") - T(6, "QCM"))) * 8)
        qcm_sheet(d, 110, 130, 500, n)
        for j in range(n): s("tick", T(6, "QCM") + j * (T(6, "réponses.") - T(6, "QCM")) / 8, key=("q", j))
        tag(im, "AU MOINS 70 QUESTIONS", 360, 690, tt - T(6, "soixante-dix"), CAFB, WHITE, 30, -2); s("pop", T(6, "soixante-dix"))
        g = tt - T(6, "soixante-quinze")
        if g > 0: gauge(d, 110, 800, 500, _cl(g / 0.6)); s("riser", T(6, "soixante-quinze"))
    elif name == "fire":   # « Et une épreuve pratique : le matériel de sécurité… » (feu en cabine, à l'entraînement)
        sm = 0.35 + 0.55 * _cl(lt / 1.2); a = tt - T(6, "matériel")
        FX, FY = 500, 740
        d = cabin(im, tt, sm * 0.8, fire=(FX, FY, max(0.45, 1.1 - 0.6 * _cl(a / 1.2))))
        hx, hy, r = Le(V, tt, 6, d, 170, 430, "wide", "flat", 0.5, pnc=True)
        nx, ny = extinguisher(d, hx + 90, hy + 200, 1.0)
        if a > 0:
            r_ = random.Random(int(tt * 30))
            for j in range(26):
                f = r_.random(); px = nx + (FX - nx) * f + r_.uniform(-18, 18) * f * 3; py = ny + (FY - 60 - ny) * f + r_.uniform(-14, 14) * f * 3
                rr = 6 + 14 * f; d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=(246, 248, 252))
            s("wind", T(6, "matériel"))
        tag(im, "ÉPREUVE PRATIQUE", 360, 140, tt - T(6, "pratique"), CORAL, WHITE, 34, -3); s("sting", T(6, "pratique"))
        tag(im, "MATÉRIEL DE SÉCURITÉ", 360, 236, tt - T(6, "sécurité,"), WHITE, INK, 30, 2)
    elif name == "firstaid":   # « …les gestes de secours… »
        d = LK.stage(im, tt, 360)
        firstaid(d, 230, 520, pop(lt + 0.1))
        b = (tt * 1.3) % 1.0; hr = 70 * (1 + 0.12 * max(0.0, 1 - b / 0.25))
        heart(d, 510, 440, hr)
        pts = []
        for i in range(60):
            x = 390 + i * 4.4; ph = (i / 60 - (tt * 0.9) % 1.0) % 1.0
            y = 640 - (70 if abs(ph - 0.5) < 0.02 else (-30 if abs(ph - 0.53) < 0.02 else 0))
            pts.append((x, y))
        d.line(pts, fill=MINT, width=6); s("heartbeat", s0 + 0.05)
        tag(im, "GESTES DE SECOURS", 360, 150, tt - T(6, "secours,"), MINT, WHITE, 34, -2); s("ding", T(6, "secours,"))
    elif name == "pool":   # « …et une épreuve dans l'eau. »
        d = pool(im, tt)
        raft(d, 560, 640, tt)
        u = _cl(lt / max(1.0, dur)); swimmer(d, 150 + 220 * ease(u), 660 + 6 * math.sin(tt * 3), tt)
        s("water", s0 + 0.05)
        tag(im, "ÉPREUVE DANS L'EAU", 360, 160, tt - T(6, "l'eau."), CAFB, WHITE, 34, -2); s("ui_tick", T(6, "l'eau."))
    elif name == "doctor":   # « Il faut aussi être déclaré apte par un médecin agréé. »
        d = LK.office(im, tt, table=False)
        Le(V, tt, 6, d, 180, 420, "dot", "smile", 0.5)
        hx, hy, r = doctor(d, 540, FLOOR + 170, 440, "dot", "smile", -0.5)
        d.arc([hx - r * 1.2, hy + r * 1.3, hx + r * 1.2, hy + r * 3.4], 200, 340, fill=(60, 66, 80), width=6)
        paper(d, 260, 230, 460, 470)
        d.text((360, 272), "APTITUDE", font=font(24), fill=CAFB, anchor="mm"); d.text((360, 302), "MÉDICALE", font=font(24), fill=CAFB, anchor="mm")
        doc_lines(d, 290, 336, 430, 3, 30)
        stamp(im, "APTE", 360, 400, tt - T(6, "apte"), (40, 140, 100), -10, 44); s("stamp", T(6, "apte"))
        tag(im, "MÉDECIN AGRÉÉ", 360, 140, tt - T(6, "agréé."), WHITE, INK, 34, -2)
    elif name == "exam_fee":   # « Les examens coûtent trois cent cinquante euros. »
        d = LK.stage(im, tt, 360)
        tag(im, "LES EXAMENS", 360, 140, lt + 0.05, WHITE, INK, 34, -2); s("paper", s0)
        paper(d, 120, 240, 600, 700, 18)
        for j, (lab, val) in enumerate((("THÉORIQUE", "70 €"), ("PRATIQUE", "280 €"))):
            if lt > 0.15 + j * 0.25:
                y = 320 + j * 90; d.text((160, y), lab, font=font(30), fill=(90, 96, 110), anchor="lm"); d.text((560, y), val, font=font(34), fill=INK, anchor="rm")
                s("type", s0 + 0.15 + j * 0.25, key=("fee", j))
        d.line([(150, 500), (570, 500)], fill=(190, 196, 206), width=4)
        a = tt - T(7, "cinquante")
        if a > 0:
            k = pop(a); d.text((160, 590), "TOTAL", font=font(34), fill=CAFB, anchor="lm")
            d.text((560, 590), "350 €", font=font(max(8, int(64 * k))), fill=CORAL, anchor="rm")
        s("cash", T(7, "cinquante"))
    elif name == "school_fee":   # « L'école, souvent autour de deux mille euros, selon les cas. »
        d = sky(im, tt, ground=True)
        school_bld(d, 300, FLOOR - 70, 420, 330)
        Le(V, tt, 7, d, 590, 380, "dot", "smile", -0.4)
        price_tag(im, 360, 220, "ENVIRON 2 000 €", tt - T(7, "mille"), tt, 0.9); s("cash", T(7, "mille"))
        tag(im, "SELON LES CAS", 360, 330, tt - T(7, "cas."), WHITE, INK, 30, 2); s("ui_tick", T(7, "cas."))
    elif name == "two_ways":   # « Mais il y a deux façons de ne pas tout payer toi-même. »
        d = LK.stage(im, tt, 360)
        a = tt - T(7, "deux", 2)
        door(d, 220, 800, "1", pop(a), MINT); door(d, 500, 800, "2", pop(a - 0.15), GOLD)
        s("door", T(7, "deux", 2)); s("door", T(7, "deux", 2) + 0.15)
        E.slam_text(im, "2 FAÇONS", 360, 170, tt - T(7, "façons"), 76, GOLD, -3); s("slam", T(7, "façons"))
        tag(im, "DE NE PAS TOUT PAYER", 360, 290, tt - T(7, "payer"), WHITE, INK, 30, 2)
    elif name == "cpf":   # « Un : le CPF, ton compte formation, peut en financer une partie. »
        d = LK.stage(im, tt, 360)
        x0, y0, x1, y1 = P.phone(d, 230, 540, 0.72, (236, 242, 250))
        d.rounded_rectangle([x0, y0, x1, y0 + 70], 20, fill=CAFB); d.text(((x0 + x1) / 2, y0 + 36), "COMPTE", font=font(20), fill=WHITE, anchor="mm")
        d.text(((x0 + x1) / 2, y0 + 130), "CPF", font=font(56), fill=CAFB, anchor="mm")
        d.text(((x0 + x1) / 2, y0 + 190), "FORMATION", font=font(20), fill=(110, 116, 130), anchor="mm")
        p = _cl((tt - T(7, "financer")) / 0.8)
        d.rounded_rectangle([x0 + 20, y0 + 250, x1 - 20, y0 + 290], 20, fill=(214, 220, 232))
        if p > 0.02: d.rounded_rectangle([x0 + 20, y0 + 250, x0 + 20 + max(40, (x1 - x0 - 40) * 0.45 * p), y0 + 290], 20, fill=MINT)
        Le(V, tt, 7, d, 540, 420, "happy", "smile", -0.4)
        tag(im, "1 · LE CPF", 360, 140, tt - T(7, "CPF,"), MINT, WHITE, 36, -3); s("pop", T(7, "CPF,"))
        tag(im, "TON COMPTE FORMATION", 360, 236, tt - T(7, "compte"), WHITE, INK, 28, 2)
        tag(im, "UNE PARTIE", 540, 340, tt - T(7, "partie."), GOLD, INK, 30, -2); s("ui_tick", T(7, "partie."))
    elif name == "alternance":   # « Deux : l'alternance. »
        d = LK.office(im, tt, table=False)
        Le(V, tt, 7, d, 170, 420, "happy", "smile", 0.5)
        contract(d, 470, 520, _cl((tt - T(7, "l'alternance.") - 0.2) / 0.7)); s("type", T(7, "l'alternance.") + 0.2)
        tag(im, "2 · L'ALTERNANCE", 360, 140, tt - T(7, "l'alternance."), GOLD, INK, 36, -3); s("pop", T(7, "l'alternance."))
    elif name == "paid":   # « Certaines compagnies forment au métier et paient pendant la formation. »
        d = sky(im, tt, ground=True)
        plane(d, 300, 560, 0.85)
        for x in (190, 390): d.line([(x, 620), (x, 730)], fill=(80, 86, 100), width=8); d.ellipse([x - 22, 716, x + 22, 760], fill=(50, 54, 64))
        Le(V, tt, 7, d, 590, 400, "happy", "big", -0.4, pnc=True)
        a = tt - T(7, "paient")
        for j in range(4):
            b = a - j * 0.18
            if 0 < b < 0.8: w = ease(min(1.0, b / 0.75)); P.banknote(d, 410 + 160 * w, 520 + 60 * w - 120 * math.sin(math.pi * w), 0.5, "€", (170, 214, 170), rot=10 * w)
        tag(im, "CERTAINES COMPAGNIES", 360, 140, tt - T(7, "compagnies"), WHITE, INK, 30, -2)
        tag(im, "PAYÉ PENDANT LA FORMATION", 360, 236, a, MINT, WHITE, 30, 2); s("cash", T(7, "paient") + 0.3)
    elif name == "lea_asks":   # Léa : « Et ce qui fait la différence, c'est quoi ? »
        d = bedroom(im, tt)
        hx, hy, r = Le(V, tt, 8, d, 420, 440, "dot", "smile", -0.2)
        for j, (dx, dy, c) in enumerate(((-150, -150, GOLD), (0, -210, MINT), (150, -150, CORAL))):
            qmark(im, hx + dx, hy + dy, tt - T(8, "différence,") - j * 0.12, c, 90)
        s("pop", T(8, "différence,")); s("pop", T(8, "quoi"))
        tag(im, "LA DIFFÉRENCE ?", 360, 150, tt - T(8, "différence,"), WHITE, INK, 34, -2)
    elif name == "english":   # « De plus en plus, c'est l'anglais. »
        d = cabin(im, tt)
        Le(V, tt, 9, d, 220, 430, "happy", "big", 0.4, pnc=True)
        tag(im, "DE PLUS EN PLUS", 360, 130, lt + 0.05, WHITE, INK, 30, -2)
        E.slam_text(im, "L'ANGLAIS", 360, 240, tt - T(9, "l'anglais."), 80, GOLD, -3); s("slam", T(9, "l'anglais."))
        bubble(im, "Hello! Welcome aboard.", 480, 420, tt - T(9, "l'anglais.") - 0.2, 26, "left"); s("plop", T(9, "l'anglais.") + 0.2)
    elif name == "loupe":   # « Les compagnies le regardent de très près. »
        d = LK.stage(im, tt, 360)
        cv_paper(d, 330, 500)
        a = tt - T(9, "regardent")
        if a > 0:
            w = ease(_cl(a / 0.5)); loupe(im, 560 - 300 * w, 520 + 151 * w, 96 + 20 * w)
        s("swoosh", T(9, "regardent"))
        tag(im, "LES COMPAGNIES", 360, 140, lt + 0.05, WHITE, INK, 32, -2)
        tag(im, "DE TRÈS PRÈS", 360, 830, tt - T(9, "près."), CORAL, WHITE, 34, 2); s("ui_tick", T(9, "près."))
    elif name == "europe":   # « Et attention : le certificat est reconnu dans toute l'Europe… »
        d = LK.stage(im, tt, 360)
        tag(im, "ATTENTION", 360, 120, tt - T(10, "attention"), CORAL, WHITE, 38, -3); s("sting", T(10, "attention"))
        cca_card(d, 360, 480, 0.82)
        t0, t1 = T(10, "reconnu"), T(10, "l'Europe,") + 0.2
        n = int(12 * _cl((tt - t0) / max(0.3, t1 - t0))) if tt > t0 else 0
        stars_ring(d, 360, 480, 270, n)
        for j in range(0, n, 3): s("ui_tick", t0 + j * (t1 - t0) / 12, key=("st", j))
        tag(im, "RECONNU DANS TOUTE L'EUROPE", 360, 830, tt - T(10, "l'Europe,"), CAFB, WHITE, 28, 2); s("sparkle", T(10, "l'Europe,"))
    elif name == "expire":   # « …mais si tu ne voles pas pendant cinq ans, il n'est plus valable. »
        d = LK.stage(im, tt, 360)
        p = _cl((tt - T(10, "voles")) / max(0.4, T(10, "ans,") + 0.2 - T(10, "voles")))
        cca_card(d, 360, 390, 0.82, grey=p)
        d.text((360, 610), "SANS VOLER", font=font(28), fill=WHITE, anchor="mm", stroke_width=4, stroke_fill=(20, 24, 34))
        years_bar(d, 70, 650, 580, p)
        if 0 < p < 1: s("tictac", T(10, "voles"))
        tag(im, "5 ANS SANS VOLER", 360, 140, tt - T(10, "cinq"), CORAL, WHITE, 34, -2)
        stamp(im, "PLUS VALABLE", 360, 400, tt - T(10, "valable."), RECRED, -12, 44); s("stamp", T(10, "valable."))
    elif name == "three_q":   # « Avant de payer une école, pose trois questions. »
        d = LK.stage(im, tt, 360)
        Le(V, tt, 11, d, 170, 420, "dot", "smile", 0.5)
        E.slam_text(im, "AVANT DE PAYER", 360, 160, lt - 0.02, 64, CORAL, -3); s("slam", s0)
        for j, (x, c) in enumerate(((360, GOLD), (480, MINT), (600, CORAL))):
            qmark(im, x, 470, tt - T(11, "trois") - j * 0.12, c, 150); s("pop", T(11, "trois") + j * 0.12, key=("qm", j))
        tag(im, "3 QUESTIONS", 480, 660, tt - T(11, "questions."), WHITE, INK, 34, 2)
    elif name == "checklist":   # les trois questions
        d = LK.stage(im, tt, 360)
        clipboard(d, 50, 170, 670, 800)
        rows = (("AGRÉÉE PAR L'AVIATION CIVILE ?", "Est-elle", "civile"), ("COMBIEN D'ÉLÈVES EMBAUCHÉS ?", "Combien", "embauchés"),
                ("UNE VERSION FINANCÉE ?", "existe-t-il", "financée"))
        for j, (txt, fa, fc) in enumerate(rows):
            a = tt - T(11, fa)
            if a > 0:
                y = 320 + j * 160; k = pop(a)
                d.ellipse([92, y - 30, 152, y + 30], fill=(GOLD, MINT, CORAL)[j]); d.text((122, y), str(j + 1), font=font(32), fill=INK, anchor="mm")
                f = font(max(8, int(27 * k))); d.text((176, y), txt, font=f, fill=INK, anchor="lm")
                P.checkbox(d, 610, y + 44, 22, (tt - T(11, fc) - 0.3) / 0.3); d.rounded_rectangle([588, y + 22, 632, y + 66], 7, outline=(150, 156, 170), width=3)
                s("ui_tick", T(11, fa), key=("cl", j)); s("ding", T(11, fc) + 0.35, key=("ck", j))
    elif name == "share":   # « Envoie ça à quelqu'un qui rêve de voler. »
        d = bedroom(im, tt, dim=0.1)
        x0, y0, x1, y1 = P.phone(d, 220, 600, 0.7, (40, 60, 90))
        d.rounded_rectangle([x0 + 14, y0 + 40, x1 - 14, y0 + 110], 16, fill=GOLD); d.text(((x0 + x1) / 2, y0 + 75), "pour toi", font=font(24), fill=INK, anchor="mm")
        pressed = lt > 0.35
        d.rounded_rectangle([x0 + 30, y1 - 110, x1 - 30, y1 - 40], 30, fill=(120, 120, 130) if pressed else CAFB)
        d.text(((x0 + x1) / 2, y1 - 75), "ENVOYÉ" if pressed else "ENVOYER", font=font(26), fill=WHITE, anchor="mm")
        if pressed:
            s("click", s0 + 0.35); s("fly", s0 + 0.4)
            w = _cl((lt - 0.4) / 1.2); paper_plane(d, 300 + 400 * w, 470 - 90 * w - 50 * math.sin(math.pi * w), 1.0)
        Le(V, tt, 12, d, 540, 430, "happy", "smile", -0.5)
        E.slam_text(im, "ENVOIE ÇA", 360, 170, lt - 0.02, 72, GOLD, -4); s("slam", s0)
        tag(im, "À QUELQU'UN QUI RÊVE DE VOLER", 360, 292, tt - T(12, "rêve"), WHITE, INK, 26, 2)
    elif name == "ask":   # « Et dis-moi quel métier tu veux que je décortique. »
        d = bedroom(im, tt, dim=0.05); Le(V, tt, 12, d, 150, 420, "happy", "smile", 0.6)
        k = back((lt - 0.05) / 0.3) if lt < 0.35 else 1.0
        if k > 0.1:
            cx, cy, kk = 470, 470, min(1.0, k)
            d.rounded_rectangle([cx - 200 * k, cy - 110 * k, cx + 200 * k, cy + 90 * k], int(40 * k), fill=WHITE, outline=(150, 156, 164), width=3)
            d.polygon([(cx - 80 * k, cy + 88 * k), (cx - 130 * k, cy + 150 * k), (cx - 20 * k, cy + 88 * k)], fill=WHITE)
            d.text((cx, cy - 42 * k), "QUEL MÉTIER ?", font=font(max(8, int(36 * kk))), fill=INK, anchor="mm")
            d.text((cx, cy + 22 * k), "______", font=font(max(8, int(42 * kk))), fill=CAFB, anchor="mm")
            s("plop", s0 + 0.05)
        tag(im, "DIS-MOI EN COMMENTAIRE", 360, 190, lt - 0.05, GOLD, INK, 32, -2)
        tag(im, "JE LE DÉCORTIQUE", 470, 680, tt - T(12, "décortique."), WHITE, INK, 28, 2)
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

V = SerieVideo("audio_X33", PLAN_DEF, KEYW, scene, hold=HOLD, end=1.3, bpm=92)
V.recut = False
V.light = True; V.hook_style = "flash"
_BED = {"lea": "home", "lea_asks": "home", "share": "home", "ask": "home", "school": "accueil", "shock": "accueil",
        "qcm": "ecole", "exams2": "ecole", "doctor": "cabinet", "alternance": "bureau"}
V.bed = [(a, b, _BED.get(nm, "none")) for a, nm, k, b in V.PLANS]; V.bed_gain = 0.45   # D-020
V.score = [(0.0, V.TOTAL, 0.8)]; V.score_kind = "bright"; V.score_gain = 0.2
V.clip_fx = {k: "aecho=0.8:0.5:22|40:0.10|0.06" for k in (2, 3, 8)}   # école / chambre
PROVISOIRE = [c["file"] for c in json.load(open("audio_X33/clips.json")) if c.get("provisoire")]
if __name__ == "__main__":
    if PROVISOIRE: print("ATTENTION : voix provisoires (silence) :", ", ".join(PROVISOIRE))
    V.render(sys.argv[1])
