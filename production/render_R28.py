"""EXPLIQUÉ n° 28, format SÉRIE : « Payé pour apprendre, avec le brevet : le concours de douanier » (16/12/2026).
Histoire inventée (Yanis, 19 ans, le brevet, pas de bac). 12 répliques (audio_X32) :
Yanis = Zak (« Young & Natural French Male »), MR SECK = Kev.
Voix générées le 16/12/2026 (flow ElevenLabs 7WXkqokEsO7v0BDD9cuN, 748 crédits).
Si une voix change : supprimer audio_X32/_tight/ (cache).
À l'écran, seulement des faits dits ou sourcés (sources dans la légende, pages douane.gouv.fr et service-public F18933) :
  catégorie C ; brevet ou CAP ; pas de limite d'âge ; agent de constatation ; niveau fin de troisième, pas de programme ;
  QCM, cas pratique, entretien, sport (pompes, gainage, 60 m et 2 000 m) ; un an de formation dont environ 14 semaines à La Rochelle ;
  payé comme fonctionnaire stagiaire ; ports, aéroports, frontières, contrôles routiers ; environ 33 000 € brut par an primes comprises ;
  contrôleur puis inspecteur ; aptitude médicale ; inscriptions 2026 du 27 avril au 9 juin.
La carte de France est un contour simplifié (illustration).
Style : D-016 à D-021 (lumineux, hook « freeze »).
Usage : python3 render_R28.py SORTIE.mp4
"""
import sys, json, math, random
from PIL import Image, ImageDraw, ImageFilter
from render_R14 import *
import render_R09 as R9
import light_kit as LK

R9.SUITS["yanis28"] = (70, 112, 168); R9.SKINS["yanis28"] = (150, 104, 74)       # Yanis en civil : sweat bleu
R9.SUITS["yanis_dou"] = (30, 42, 74); R9.SKINS["yanis_dou"] = (150, 104, 74)      # Yanis en uniforme de la douane
NAVY = (30, 42, 74)

SPK = ["vo", "vo", "yanis", "vo", "vo", "vo", "vo", "yanis", "vo", "vo", "vo", "vo"]
NAME = {"yanis": "YANIS", "vo": "MR SECK"}
NCOL = {"yanis": (150, 186, 236), "vo": (214, 190, 130)}

KEYW = {"brevet", "payé", "apprendre", "métier", "personne", "yanis", "dix-neuf", "bac", "diplôme", "douane", "concours", "catégorie",
        "suffit", "cap", "c.a.p", "limite", "d'âge", "constatation", "programme", "troisième", "qcm", "pratique", "entretien", "sport",
        "pompes", "gainage", "courses", "stagiaire", "quatorze", "rochelle", "déjà", "terrain", "uniforme", "ports", "aéroports",
        "frontières", "route", "combien", "trente-trois", "brut", "primes", "contrôleur", "inspecteur", "apte", "physique",
        "inscriptions", "2026", "juin", "surveille", "porte", "préparé", "commentaire", "l'état", "abonne-toi"}
HOLD = {k: 0.12 for k in range(12)}; HOLD.update({0: 0.3, 2: 0.2, 3: 0.2, 4: 0.25, 5: 0.25, 7: 0.15, 8: 0.3, 10: 0.35})

PLAN_DEF = [(0, None, 1, "hook"), (0, "payé", 1, "paid"), (0, "personne", 1, "nobody"),
            (1, None, 1, "yanis"),
            (2, None, 1, "doubt"),
            (3, None, 1, "believes"), (3, "Pourtant,", 1, "douane"), (3, "Catégorie", 1, "catc"), (3, "Et", 2, "noage"),
            (4, None, 1, "agent"), (4, "Pas", 1, "level"), (4, "La", 1, "selection"), (4, "pompes,", 1, "sport"),
            (5, None, 1, "success"), (5, "Un", 1, "map"), (5, "Et", 1, "paid_year"),
            (6, None, 1, "field"), (6, "ports,", 1, "port"), (6, "aéroports,", 1, "airport"), (6, "frontières,", 1, "border"), (6, "contrôles", 1, "road"),
            (7, None, 1, "howmuch"),
            (8, None, 1, "salary"), (8, "Et", 1, "career"), (8, "Il", 2, "medical"),
            (9, None, 1, "signup"), (9, "Alors", 1, "watch"),
            (10, None, 1, "doors"), (10, "Un", 1, "fair"), (10, "Il", 1, "prepared"),
            (11, None, 1, "share"), (11, "dis-moi", 1, "ask"), (11, "Abonne", 1, "loop")]

def _cl(x): return max(0.0, min(1.0, x))
def pop(a, dur=0.25): return 0.0 if a <= 0 else (min(1.0, back(a / dur)) if a < dur else 1.0)

# ---------- personnages ----------
def talk(V, tt, k, rest):
    lt = tt - V.STARTS[k]
    for _, a, b in V.CLIPS[k]["words"]:
        if a - 0.02 <= lt <= b + 0.02: return ("o", "big", "flat", "o")[int(tt * 11) % 4]
    return rest
def cap_hat(d, hx, hy, r):   # casquette de la douane (dessinée)
    d.chord([hx - r * 1.08, hy - r * 1.32, hx + r * 1.08, hy + r * 0.2], 180, 360, fill=NAVY)
    d.rectangle([hx - r * 1.08, hy - r * 0.62, hx + r * 1.08, hy - r * 0.42], fill=GOLD)
    d.polygon([(hx - r * 1.0, hy - r * 0.42), (hx + r * 1.25, hy - r * 0.42), (hx + r * 0.9, hy - r * 0.2), (hx - r * 0.6, hy - r * 0.26)], fill=(16, 22, 40))
    d.ellipse([hx - r * 0.16, hy - r * 1.02, hx + r * 0.16, hy - r * 0.7], fill=GOLD)
def yanis(d, x, feet, h=430, eyes="dot", mouth="smile", look=0.0, dou=False, **kw):
    r = person(d, x, feet, h, "yanis_dou" if dou else "yanis28", eyes, mouth, look, "short", (24, 18, 16), **kw)
    if dou:
        hx, hy, rr = r; cap_hat(d, hx, hy, rr)
        d.rounded_rectangle([hx + rr * 0.5, hy + rr * 2.4, hx + rr * 1.3, hy + rr * 2.8], 4, fill=GOLD)   # écusson
    return r
def Ya(V, tt, k, d, x=360, h=430, eyes="dot", mouth="smile", look=0.0, **kw):
    return yanis(d, x, FLOOR + 170, h, eyes, talk(V, tt, k, mouth) if SPK[k] == "yanis" else mouth, look, **kw)

# ---------- décors clairs ----------
def cloud(d, x, y, s=1.0, col=(250, 252, 255)):
    for dx, dy, r in ((-56, 12, 36), (-14, -10, 48), (36, -2, 42), (76, 14, 30)):
        d.ellipse([x + (dx - r) * s, y + (dy - r) * s, x + (dx + r) * s, y + (dy + r) * s], fill=col)
    d.rounded_rectangle([x - 90 * s, y + 4 * s, x + 104 * s, y + 44 * s], max(1, int(20 * s)), fill=col)
def sky(im, tt, ground=None):
    d = ImageDraw.Draw(im)
    for y in range(0, H, 8): d.rectangle([0, y, W, y + 8], fill=(int(140 + 80 * y / H), int(190 + 44 * y / H), int(236 + 14 * y / H)))
    g = E.glow_layer(lambda q: q.ellipse([520, 68, 680, 228], fill=(255, 240, 200, 110)), 30); im.paste(g, (0, 0), g)
    d = ImageDraw.Draw(im); d.ellipse([548, 96, 652, 200], fill=(255, 238, 186))
    for j, (x0, y0, s, v) in enumerate(((120, 250, 1.0, 14), (520, 420, 0.75, 9))):
        cloud(d, (x0 - tt * v) % (W + 320) - 160, y0, s)
    if ground: d.rectangle([0, ground, W, H], fill=(176, 182, 192)); d.rectangle([0, ground - 6, W, ground + 4], fill=(150, 156, 168))
    return d
def room(im, tt, dim=0.0):   # chambre de Yanis
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, FLOOR + 40], fill=(222, 232, 226)); d.rectangle([0, FLOOR + 40, W, H], fill=(176, 150, 124))
    for x in range(-40, W + 120, 110): d.line([(x, FLOOR + 40), (x - 60, H)], fill=(162, 136, 112), width=3)
    d.rectangle([0, FLOOR + 30, W, FLOOR + 44], fill=(246, 248, 246))
    d.rectangle([420, 150, 660, 420], fill=(186, 214, 238)); d.rectangle([412, 142, 668, 428], outline=(250, 250, 248), width=12)
    d.line([(540, 150), (540, 420)], fill=(250, 250, 248), width=8)
    d.rectangle([60, 300, 250, 312], fill=(150, 116, 86))
    for j, c in enumerate(((206, 98, 86), (52, 92, 150), (104, 170, 152), (220, 186, 120))): d.rectangle([76 + j * 30, 230, 100 + j * 30, 300], fill=c)
    g = E.glow_layer(lambda q: q.rectangle([420, 150, 660, 420], fill=(255, 255, 255, 60)), 40); im.paste(g, (0, 0), g)
    d = ImageDraw.Draw(im)
    if dim: im.paste(Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), dim * 0.3)); d = ImageDraw.Draw(im)
    return d
def street(im, tt):   # rue de jour
    d = ImageDraw.Draw(im)
    for y in range(0, 560, 8): d.rectangle([0, y, W, y + 8], fill=(int(176 + 40 * y / 560), int(206 + 28 * y / 560), int(236 + 10 * y / 560)))
    for j, (x, w, h, c) in enumerate(((0, 170, 420, (226, 214, 196)), (170, 200, 500, (236, 226, 210)), (370, 160, 380, (214, 204, 190)), (530, 190, 460, (230, 220, 204)))):
        d.rectangle([x, 760 - h, x + w, 760], fill=c)
        for i in range(int(h / 90)):
            for k in range(int(w / 60)): d.rounded_rectangle([x + 16 + k * 60, 760 - h + 24 + i * 90, x + 50 + k * 60, 760 - h + 74 + i * 90], 6, fill=(176, 204, 230))
    d.rectangle([0, 760, W, H], fill=(196, 196, 202)); d.rectangle([0, 760, W, 774], fill=(236, 236, 240))
    return d
def plane(d, x, y, s=1.0, livery=CAFB):   # avion de ligne de profil, nez à droite
    lw = max(1, int(3 * s)); L, R = x - 240 * s, x + 240 * s
    d.polygon([(L + 40 * s, y - 28 * s), (L + 2 * s, y - 120 * s), (L + 52 * s, y - 120 * s), (L + 110 * s, y - 28 * s)], fill=livery)
    d.rounded_rectangle([L, y - 36 * s, R, y + 36 * s], max(1, int(36 * s)), fill=(248, 249, 252), outline=(170, 180, 196), width=lw)
    d.rectangle([L + 40 * s, y + 8 * s, R - 40 * s, y + 16 * s], fill=livery)
    for i in range(15): wx = L + 80 * s + i * 22 * s; d.ellipse([wx - 6 * s, y - 16 * s, wx + 6 * s, y - 2 * s], fill=(84, 112, 152))
    d.polygon([(R - 52 * s, y - 20 * s), (R - 22 * s, y - 20 * s), (R - 8 * s, y - 6 * s), (R - 52 * s, y - 6 * s)], fill=(60, 82, 116))
    d.polygon([(x - 40 * s, y + 18 * s), (x + 60 * s, y + 18 * s), (x - 50 * s, y + 120 * s), (x - 100 * s, y + 120 * s)], fill=(222, 228, 238), outline=(170, 180, 196), width=lw)
    d.rounded_rectangle([x - 50 * s, y + 44 * s, x + 40 * s, y + 76 * s], max(1, int(16 * s)), fill=(150, 160, 178))

# ---------- accessoires ----------
def star(d, x, y, r, col=(240, 200, 90)):
    if r < 2: return
    d.polygon([(x + (r if j % 2 == 0 else r * 0.45) * math.cos(-math.pi / 2 + j * math.pi / 5),
                y + (r if j % 2 == 0 else r * 0.45) * math.sin(-math.pi / 2 + j * math.pi / 5)) for j in range(10)], fill=col, outline=(150, 110, 40), width=2)
def paper(d, x0, y0, x1, y1, r=14):
    d.rounded_rectangle([x0 + 8, y0 + 10, x1 + 8, y1 + 10], r, fill=(30, 36, 50)); d.rounded_rectangle([x0, y0, x1, y1], r, fill=WHITE)
def doc_lines(d, x0, y0, x1, n, gap=40, col=(214, 218, 228)):
    for j in range(n):
        xe = x1 - (j % 3) * 40
        if xe > x0 + 16: d.rounded_rectangle([x0, y0 + j * gap, xe, y0 + j * gap + 14], 7, fill=col)
def stamp(im, txt, x, y, a, col=CORAL, rot=-12, size=44):   # tampon qui s'écrase
    if a < 0: return
    k = 1.0 + 1.3 * (1 - ease(min(1.0, a / 0.15))); f = font(size); tw = f.getlength(txt)
    lay = Image.new("RGBA", (int(tw + 64), int(size * 2.1)), (0, 0, 0, 0)); q = ImageDraw.Draw(lay)
    q.rounded_rectangle([6, 6, lay.width - 6, lay.height - 6], 16, fill=(255, 255, 255, 215), outline=col + (255,), width=7)
    q.text((lay.width / 2, lay.height / 2 + 2), txt, font=f, fill=col + (255,), anchor="mm")
    lay = lay.rotate(rot, expand=True, resample=Image.BICUBIC)
    if k != 1.0: lay = lay.resize((max(1, int(lay.width * k)), max(1, int(lay.height * k))))
    im.paste(lay, (int(x - lay.width / 2), int(y - lay.height / 2)), lay)
def diploma(d, x, y, k=1.0):   # « BREVET » (dessiné, pas un vrai diplôme)
    if k < 0.05: return
    w, h = 300 * k, 210 * k
    d.rounded_rectangle([x - w / 2 + 8, y - h / 2 + 10, x + w / 2 + 8, y + h / 2 + 10], int(12 * k), fill=(30, 36, 50))
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], int(12 * k), fill=(250, 246, 232), outline=(196, 160, 90), width=max(2, int(6 * k)))
    d.text((x, y - 62 * k), "DIPLÔME", font=font(max(8, int(22 * k))), fill=(120, 100, 70), anchor="mm")
    d.text((x, y - 22 * k), "BREVET", font=font(max(8, int(44 * k))), fill=CAFB, anchor="mm")
    doc_lines(d, x - 100 * k, y + 22 * k, x + 100 * k, 2, int(26 * k) or 1, (226, 218, 196))
    d.ellipse([x + 70 * k, y + 40 * k, x + 120 * k, y + 90 * k], fill=CORAL); d.polygon([(x + 80 * k, y + 84 * k), (x + 74 * k, y + 116 * k), (x + 95 * k, y + 104 * k)], fill=CORAL)
def wallet(d, x, y, s=1.0):
    d.rounded_rectangle([x - 110 * s, y - 70 * s, x + 110 * s, y + 70 * s], int(22 * s), fill=(120, 80, 56), outline=(80, 50, 34), width=4)
    d.rounded_rectangle([x - 110 * s, y - 70 * s, x + 110 * s, y - 20 * s], int(22 * s), fill=(146, 100, 70))
    d.rounded_rectangle([x + 40 * s, y - 16 * s, x + 110 * s, y + 24 * s], int(12 * s), fill=(146, 100, 70), outline=(80, 50, 34), width=3)
    d.ellipse([x + 62 * s, y - 6 * s, x + 82 * s, y + 14 * s], fill=GOLD)
def book(d, x, y, col, label="", s=1.0):
    d.rounded_rectangle([x - 90 * s, y - 60 * s, x + 90 * s, y + 60 * s], int(10 * s), fill=col, outline=(40, 44, 56), width=3)
    d.rectangle([x - 90 * s, y + 40 * s, x + 90 * s, y + 60 * s], fill=(246, 244, 236))
    if label: d.text((x, y - 6 * s), label, font=font(max(8, int(26 * s))), fill=WHITE, anchor="mm")
def door(d, x, base, label, k, col, open_=0.0):
    if k < 0.05: return
    w, h = 180 * k, 320 * k
    d.rounded_rectangle([x - w / 2 - 12 * k, base - h - 12 * k, x + w / 2 + 12 * k, base], int(18 * k), fill=(90, 96, 110))
    if open_ > 0:
        d.rounded_rectangle([x - w / 2, base - h, x + w / 2, base], int(14 * k), fill=(255, 244, 200))
        g = 1 - open_ * 0.7; d.polygon([(x - w / 2, base - h), (x - w / 2 + w * g, base - h + 20 * k * open_), (x - w / 2 + w * g, base - 20 * k * open_), (x - w / 2, base)], fill=col)
    else:
        d.rounded_rectangle([x - w / 2, base - h, x + w / 2, base], int(14 * k), fill=col)
        d.ellipse([x + w / 2 - 34 * k, base - h / 2 - 10 * k, x + w / 2 - 14 * k, base - h / 2 + 10 * k], fill=GOLD)
    f = font(max(8, int(24 * k))); tw = f.getlength(label)
    d.rounded_rectangle([x - tw / 2 - 14, base - h - 70 * k, x + tw / 2 + 14, base - h - 24 * k], 10, fill=WHITE); d.text((x, base - h - 47 * k), label, font=f, fill=INK, anchor="mm")
def qmark(im, x, y, a, col, size=150):
    k = pop(a, 0.3)
    if k < 0.05: return
    ImageDraw.Draw(im).text((x, y), "?", font=font(max(8, int(size * k))), fill=col, anchor="mm", stroke_width=8, stroke_fill=(20, 24, 34))
def tricolore(d, x, y, t, s=1.0):   # drapeau français qui flotte
    d.line([(x, y), (x, y + 300 * s)], fill=(110, 116, 130), width=max(2, int(8 * s)))
    for j, c in enumerate(((52, 82, 160), WHITE, (214, 60, 60))):
        pts = []
        for i in range(7):
            u = i / 6; xx = x + 40 * s * j + 40 * s * u; wv = 6 * s * math.sin(t * 4 + (j + u) * 2.2)
            pts.append((xx, y + 6 * s + wv))
        bot = [(px, py + 90 * s) for px, py in reversed(pts)]
        d.polygon(pts + bot, fill=c)
def douane_bld(d, x, base, w=440, h=330):   # bâtiment « DOUANE » (dessiné)
    d.rectangle([x - w / 2 + 10, base - h + 10, x + w / 2 + 10, base + 10], fill=(30, 36, 50))
    d.rectangle([x - w / 2, base - h, x + w / 2, base], fill=(238, 232, 220), outline=(190, 176, 150), width=4)
    d.rectangle([x - w / 2 - 16, base - h - 64, x + w / 2 + 16, base - h], fill=NAVY)
    d.text((x, base - h - 32), "DOUANE", font=font(40), fill=WHITE, anchor="mm")
    for j in range(4):
        for i in range(2):
            wx = x - w / 2 + 60 + j * (w - 120) / 3; wy = base - h + 40 + i * 110
            d.rounded_rectangle([wx - 30, wy, wx + 30, wy + 70], 8, fill=(176, 208, 238), outline=(150, 160, 176), width=3)
    d.rounded_rectangle([x - 50, base - 124, x + 50, base], 10, fill=(90, 70, 56))
    d.rectangle([x - w / 2 - 20, base - 14, x + w / 2 + 20, base], fill=(200, 196, 188))
def walker(d, x, feet, h, col, hair, seed, tt):   # passant pressé, tête baissée sur son téléphone
    r = person(d, x, feet, h, col, "line", "flat", 0.3, hair, (40, 30, 26), bob=5 * abs(math.sin(tt * 7 + seed)))
    hx, hy, rr = r; d.rounded_rectangle([hx + rr * 0.6, hy + rr * 1.3, hx + rr * 1.2, hy + rr * 2.1], 4, fill=(30, 30, 40))
    return r
def card(im, x, y, head, val, col, a, w=290, hh=140):
    if a < 0: return
    d = ImageDraw.Draw(im); k = pop(a)
    if k < 0.05: return
    ww, h2 = w * k, hh * k; x0, y0, x1, y1 = x - ww / 2, y - h2 / 2, x + ww / 2, y + h2 / 2
    d.rounded_rectangle([x0 + 6, y0 + 8, x1 + 6, y1 + 8], int(20 * k), fill=(30, 36, 50)); d.rounded_rectangle([x0, y0, x1, y1], int(20 * k), fill=WHITE)
    d.rounded_rectangle([x0, y0, x1, y0 + 46 * k], int(20 * k), fill=col); d.rectangle([x0, y0 + 26 * k, x1, y0 + 46 * k], fill=col)
    d.text((x, y0 + 23 * k), head, font=font(max(8, int(24 * k))), fill=WHITE, anchor="mm")
    sz = max(8, int(48 * k))
    while sz > 10 and d.textlength(val, font=font(sz)) > ww - 26: sz -= 2
    d.text((x, y0 + 46 * k + (h2 - 46 * k) / 2), val, font=font(sz), fill=INK, anchor="mm")
def icon_tile(d, x, y, k, kind, label):   # épreuves de sélection
    if k < 0.05: return
    r = 100 * k
    d.rounded_rectangle([x - r + 6, y - r + 8, x + r + 6, y + r + 8], int(26 * k), fill=(30, 36, 50))
    d.rounded_rectangle([x - r, y - r, x + r, y + r], int(26 * k), fill=WHITE)
    c = (60, 70, 96)
    if kind == "qcm":
        for i in range(3):
            for j in range(3): d.ellipse([x - 50 * k + j * 36 * k, y - 56 * k + i * 32 * k, x - 30 * k + j * 36 * k, y - 36 * k + i * 32 * k], fill=CAFB if j == (i * 2) % 3 else WHITE, outline=(150, 156, 170), width=2)
    elif kind == "cas":
        d.rounded_rectangle([x - 40 * k, y - 66 * k, x + 34 * k, y + 20 * k], int(6 * k), fill=(240, 244, 250), outline=c, width=3)
        for j in range(3): d.line([(x - 28 * k, y - 46 * k + j * 20 * k), (x + 20 * k, y - 46 * k + j * 20 * k)], fill=(170, 176, 190), width=3)
        d.line([(x + 20 * k, y + 6 * k), (x + 56 * k, y - 40 * k)], fill=GOLD, width=max(2, int(10 * k)))
    elif kind == "entretien":
        d.rounded_rectangle([x - 70 * k, y - 4 * k, x + 70 * k, y + 14 * k], int(4 * k), fill=(150, 116, 86))
        for j in range(3):
            px = x - 46 * k + j * 46 * k; d.ellipse([px - 14 * k, y - 62 * k, px + 14 * k, y - 34 * k], fill=(214, 170, 136)); d.rounded_rectangle([px - 18 * k, y - 32 * k, px + 18 * k, y - 4 * k], int(8 * k), fill=(54, 64, 84))
    else:   # sport : chaussure de course
        d.polygon([(x - 60 * k, y + 10 * k), (x - 50 * k, y - 40 * k), (x - 10 * k, y - 40 * k), (x + 10 * k, y - 10 * k), (x + 60 * k, y), (x + 62 * k, y + 14 * k)], fill=CORAL)
        d.rectangle([x - 62 * k, y + 14 * k, x + 64 * k, y + 26 * k], fill=WHITE, outline=c)
        for j in range(3): d.line([(x - 40 * k + j * 12 * k, y - 34 * k), (x - 30 * k + j * 12 * k, y - 22 * k)], fill=WHITE, width=3)
    d.text((x, y + 64 * k), label, font=font(max(8, int(24 * k))), fill=INK, anchor="mm")
def pictogram(d, x, y, kind, k, tt):   # pompes / gainage (pictogrammes)
    if k < 0.05: return
    d.ellipse([x - 110 * k, y - 110 * k, x + 110 * k, y + 110 * k], fill=(52, 92, 150))
    c = WHITE; lw = max(2, int(12 * k))
    if kind == "pompes":
        up = 0.5 + 0.5 * math.sin(tt * 5); by = y + 10 * k - 18 * k * up
        d.line([(x - 70 * k, y + 50 * k), (x + 40 * k, by)], fill=c, width=lw); d.ellipse([x + 44 * k, by - 30 * k, x + 76 * k, by + 2 * k], fill=c)
        d.line([(x + 30 * k, by + 4 * k), (x + 30 * k, y + 52 * k)], fill=c, width=lw)
    else:
        d.line([(x - 76 * k, y + 40 * k), (x + 40 * k, y + 8 * k)], fill=c, width=lw); d.ellipse([x + 44 * k, y - 22 * k, x + 76 * k, y + 10 * k], fill=c)
        d.line([(x + 34 * k, y + 10 * k), (x + 20 * k, y + 52 * k)], fill=c, width=lw); d.line([(x + 20 * k, y + 52 * k), (x + 56 * k, y + 52 * k)], fill=c, width=lw)
    d.line([(x - 90 * k, y + 56 * k), (x + 90 * k, y + 56 * k)], fill=(150, 186, 236), width=max(2, int(4 * k)))
def track(im, tt):   # stade : ciel, tribune, piste
    d = ImageDraw.Draw(im)
    for y in range(0, 440, 8): d.rectangle([0, y, W, y + 8], fill=(int(172 + 50 * y / 440), int(206 + 28 * y / 440), int(238 + 8 * y / 440)))
    d.rectangle([0, 430, W, 540], fill=(120, 130, 150)); r = random.Random(5)
    for j in range(90):
        x, y = r.randint(0, W), r.randint(444, 528); c = r.choice([(236, 200, 120), (200, 110, 100), (120, 170, 210), (240, 240, 240), (110, 170, 140)])
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=c)
    d.rectangle([0, 540, W, H], fill=(204, 112, 90))
    for y in (640, 760, 900): d.line([(0, y), (W, y)], fill=(250, 244, 236), width=6)
    return d
# carte de France simplifiée (contour approximatif, illustration)
FR = [(2.55, 51.08), (1.85, 50.95), (1.6, 50.7), (1.4, 50.1), (0.1, 49.5), (-0.36, 49.3), (-1.1, 49.35), (-1.26, 49.67), (-1.94, 49.72), (-1.6, 49.2),
      (-1.5, 48.64), (-2.0, 48.65), (-2.75, 48.52), (-3.45, 48.82), (-4.0, 48.72), (-4.77, 48.35), (-4.3, 48.15), (-4.73, 48.04), (-4.35, 47.8),
      (-3.37, 47.75), (-3.1, 47.5), (-2.2, 47.27), (-2.0, 46.8), (-1.78, 46.5), (-1.15, 46.16), (-1.06, 45.57), (-1.25, 45.0), (-1.17, 44.66),
      (-1.3, 44.0), (-1.56, 43.48), (-1.78, 43.36), (-1.4, 43.05), (-0.5, 42.8), (0.7, 42.7), (1.7, 42.5), (2.5, 42.35), (3.17, 42.43),
      (3.05, 42.7), (3.05, 42.9), (3.2, 43.2), (3.7, 43.4), (4.0, 43.55), (4.43, 43.45), (4.85, 43.33), (5.37, 43.3), (5.93, 43.12),
      (6.13, 43.1), (6.64, 43.27), (7.0, 43.55), (7.27, 43.7), (7.5, 43.78), (7.6, 44.1), (7.0, 44.25), (6.75, 44.9), (7.0, 45.3),
      (7.04, 45.92), (6.8, 46.4), (6.1, 46.25), (6.4, 46.55), (6.9, 47.0), (7.0, 47.45), (7.59, 47.56), (7.55, 48.1), (7.8, 48.58),
      (8.23, 48.97), (7.05, 49.1), (6.37, 49.47), (5.8, 49.55), (5.45, 49.5), (4.85, 49.8), (4.85, 50.15), (4.25, 49.95), (3.7, 50.3),
      (3.3, 50.5), (2.85, 50.75)]
CORSE = [(9.4, 43.0), (9.56, 42.1), (9.25, 41.4), (8.6, 41.7), (8.55, 42.4), (9.0, 42.7)]
def fxy(lon, lat): return (112 + (lon + 5) * 34.4, 220 + (51.2 - lat) * 50)
LA_ROCHELLE = fxy(-1.15, 46.16)
def france(d):
    d.polygon([(x + 8, y + 10) for x, y in map(lambda p: fxy(*p), FR)], fill=(30, 36, 50))
    d.polygon([fxy(*p) for p in FR], fill=(236, 240, 246), outline=(150, 160, 176))
    d.polygon([fxy(*p) for p in CORSE], fill=(236, 240, 246), outline=(150, 160, 176))
def pin(d, x, y, k, col=CORAL):
    if k < 0.05: return
    d.ellipse([x - 26 * k, y - 76 * k, x + 26 * k, y - 24 * k], fill=col); d.polygon([(x - 22 * k, y - 44 * k), (x + 22 * k, y - 44 * k), (x, y)], fill=col)
    d.ellipse([x - 10 * k, y - 60 * k, x + 10 * k, y - 40 * k], fill=WHITE)
def ship(d, x, y, tt):   # porte-conteneurs
    b = 4 * math.sin(tt * 1.6)
    d.polygon([(x - 240, y - 40 + b), (x + 220, y - 40 + b), (x + 190, y + 30 + b), (x - 220, y + 30 + b)], fill=(150, 50, 50))
    d.rectangle([x - 236, y - 40 + b, x + 216, y - 26 + b], fill=(240, 240, 240))
    cols = ((52, 92, 150), (220, 186, 120), (104, 170, 152), (206, 98, 86), (120, 130, 150))
    for i in range(3):
        for j in range(8): d.rectangle([x - 200 + j * 46, y - 80 - i * 38 + b, x - 158 + j * 46, y - 44 - i * 38 + b], fill=cols[(i * 3 + j) % 5], outline=(60, 66, 80))
    d.rectangle([x + 170, y - 160 + b, x + 214, y - 40 + b], fill=(240, 240, 244)); d.rectangle([x + 176, y - 150 + b, x + 208, y - 136 + b], fill=(84, 112, 152))
def crane(d, x, base):   # portique de quai
    c = (236, 170, 60)
    for dx in (-60, 60): d.rectangle([x + dx - 8, base - 420, x + dx + 8, base], fill=c)
    d.rectangle([x - 200, base - 440, x + 120, base - 410], fill=c); d.line([(x - 60, base - 410), (x + 60, base - 300)], fill=c, width=8)
    d.line([(x - 150, base - 410), (x - 150, base - 300)], fill=(60, 60, 70), width=4); d.rectangle([x - 176, base - 300, x - 124, base - 270], fill=(52, 92, 150))
def tower(d, x, base):   # tour de contrôle
    d.polygon([(x - 26, base), (x + 26, base), (x + 16, base - 300), (x - 16, base - 300)], fill=(226, 228, 236), outline=(170, 176, 190))
    d.polygon([(x - 70, base - 300), (x + 70, base - 300), (x + 56, base - 380), (x - 56, base - 380)], fill=(84, 112, 152), outline=(60, 66, 80))
    d.rectangle([x - 76, base - 392, x + 76, base - 376], fill=(226, 228, 236))
def barrier(d, x, y, up):   # barrière rouge et blanche
    d.rectangle([x - 16, y - 20, x + 16, y + 120], fill=(110, 116, 130))
    a = math.radians(-70 * up); L = 420
    for j in range(7):
        x0 = x + math.cos(a) * L * j / 7; y0 = y + math.sin(a) * L * j / 7; x1 = x + math.cos(a) * L * (j + 1) / 7; y1 = y + math.sin(a) * L * (j + 1) / 7
        d.line([(x0, y0), (x1, y1)], fill=RECRED if j % 2 == 0 else WHITE, width=22)
def booth(d, x, base):
    d.rectangle([x - 110, base - 260, x + 110, base], fill=(238, 232, 220), outline=(190, 176, 150), width=4)
    d.rectangle([x - 124, base - 300, x + 124, base - 256], fill=NAVY); d.text((x, base - 278), "DOUANE", font=font(30), fill=WHITE, anchor="mm")
    d.rounded_rectangle([x - 80, base - 220, x + 80, base - 120], 8, fill=(176, 208, 238), outline=(150, 160, 176), width=3)
def car(d, x, base, col=(206, 98, 86)):
    d.rounded_rectangle([x - 150, base - 90, x + 150, base - 30], 24, fill=col)
    d.polygon([(x - 90, base - 90), (x - 60, base - 140), (x + 60, base - 140), (x + 100, base - 90)], fill=col)
    d.polygon([(x - 76, base - 92), (x - 52, base - 130), (x - 4, base - 130), (x - 4, base - 92)], fill=(176, 208, 238))
    d.polygon([(x + 6, base - 92), (x + 6, base - 130), (x + 54, base - 130), (x + 84, base - 92)], fill=(176, 208, 238))
    for dx in (-90, 90): d.ellipse([x + dx - 34, base - 64, x + dx + 34, base + 4], fill=(40, 40, 48)); d.ellipse([x + dx - 14, base - 44, x + dx + 14, base - 16], fill=(170, 176, 190))
def cone(d, x, base, s=1.0):
    d.polygon([(x - 26 * s, base), (x + 26 * s, base), (x + 8 * s, base - 70 * s), (x - 8 * s, base - 70 * s)], fill=(240, 130, 40))
    d.rectangle([x - 18 * s, base - 40 * s, x + 18 * s, base - 28 * s], fill=WHITE); d.rectangle([x - 34 * s, base - 4 * s, x + 34 * s, base + 4 * s], fill=(200, 100, 30))
MOIS = ("JAN", "FÉV", "MARS", "AVR", "MAI", "JUIN", "JUIL", "AOÛT", "SEPT", "OCT", "NOV", "DÉC")
def months(d, x0, y0, hl, p):   # douze mois, avril à juin surlignés
    for j, m in enumerate(MOIS):
        x = x0 + (j % 6) * 96; y = y0 + (j // 6) * 110; on = j in hl and p > (j - 3) * 0.2
        d.rounded_rectangle([x, y, x + 86, y + 92], 12, fill=MINT if on else WHITE, outline=(170, 176, 188), width=3)
        d.text((x + 43, y + 46), m, font=font(22), fill=WHITE if on else (110, 116, 130), anchor="mm")
def sub_button(im, lt, s, s0, cy=560):
    b = lt - 0.05
    if b <= 0: return
    kb = back(b / 0.2) if b < 0.2 else 1.0; pressed = b > 0.35; cx = 360
    if kb > 0.1:
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([cx - 160 * kb, cy - 50 * kb, cx + 160 * kb, cy + 50 * kb], int(26 * kb), fill=(120, 120, 130) if pressed else RECRED)
        d.text((cx, cy), "ABONNÉ" if pressed else "S'ABONNER", font=font(int(36 * min(1, kb))), fill=WHITE, anchor="mm")
    if pressed: s("click", s0 + 0.4); s("sparkle", s0 + 0.42)

def scene_raw(V, name, im, lt, dur, tt, s0):
    s, T = V.sfx, V.T
    d = ImageDraw.Draw(im)
    if name in ("hook", "loop"):   # Yanis et son brevet devant la douane
        d = sky(im, tt, 760)
        douane_bld(d, 250, 760, 420, 300); tricolore(d, 520, 260, tt, 0.8)
        hx, hy, r = Ya(V, tt, 0 if name == "hook" else 11, d, 520, 420, "happy", "smile", -0.3)
        diploma(d, 420, 720, 0.6)
        if name == "hook":
            V.hook_sounds()
            tag(im, "JUSTE LE BREVET", 360, 150, lt + 0.25, GOLD, INK, 38, -3)
        else:
            tag(im, "ABONNE-TOI", 360, 140, lt, GOLD, INK, 36, -3); sub_button(im, lt, s, s0, 300)
    elif name == "paid":   # « …tu peux être payé pour apprendre un métier. »
        d = LK.stage(im, tt, 360)
        book(d, 220, 560, CAFB, "MÉTIER", 1.2); wallet(d, 500, 600, 1.1)
        a = tt - T(0, "payé")
        for j in range(5):
            b = a - j * 0.14
            if 0 < b < 0.8: w = ease(min(1.0, b / 0.75)); P.banknote(d, 500 + 20 * j - 10, 180 + 380 * w, 0.5, "€", (170, 214, 170), rot=15 - 30 * w)
        s("cash", T(0, "payé") + 0.4); s("bill_drop", T(0, "payé"))
        E.slam_text(im, "PAYÉ", 360, 170, a, 90, MINT, -3); s("slam", T(0, "payé"))
        tag(im, "POUR APPRENDRE", 360, 300, tt - T(0, "apprendre"), WHITE, INK, 34, 2)
    elif name == "nobody":   # « Et presque personne n'y pense. »
        d = street(im, tt)
        douane_bld(d, 360, 760, 360, 260)
        for j, (x0, col, hair) in enumerate(((60, (120, 130, 150), "short"), (300, (200, 120, 100), "long"), (560, (104, 150, 120), "bob"))):
            x = (x0 + lt * 140 * (1 if j % 2 == 0 else -1)) % (W + 160) - 80
            walker(d, x, FLOOR + 170, 380, col, hair, j, tt)
        tag(im, "PRESQUE PERSONNE", 360, 150, tt - T(0, "personne"), WHITE, INK, 34, -2)
        tag(im, "N'Y PENSE", 360, 245, tt - T(0, "pense."), CORAL, WHITE, 34, 2); s("steps", s0 + 0.05); s("sting", T(0, "pense."))
    elif name == "yanis":   # « Voici Yanis. Dix-neuf ans, le brevet, pas de bac. »
        d = room(im, tt); Ya(V, tt, 1, d, 360, 440, "dot", "smile", 0.0)
        tag(im, "YANIS", 360, 150, tt - T(1, "Yanis."), CAFB, WHITE, 38, -3); s("ui_tick", T(1, "Yanis."))
        tag(im, "19 ANS", 360, 240, tt - T(1, "Dix-neuf"), WHITE, INK, 32, 2); s("pop", T(1, "Dix-neuf"))
        tag(im, "LE BREVET", 170, 470, tt - T(1, "brevet,"), MINT, WHITE, 30, -3); s("ding", T(1, "brevet,"))
        a = tt - T(1, "bac.")
        tag(im, "BAC", 560, 470, a, CORAL, WHITE, 36, 3)
        if a > 0.15: E.cross(d, 560, 470, 58, (a - 0.15) / 0.2); s("buzzer", T(1, "bac.") + 0.15)
    elif name == "doubt":   # Yanis : « Sans diplôme, personne ne va me prendre. »
        d = room(im, tt, 0.25)
        hx, hy, r = Ya(V, tt, 2, d, 250, 440, "line", "flat", 0.3)
        for j, (cx, cy, rr) in enumerate(((hx + 70, hy - 110, 14), (hx + 110, hy - 160, 20))): d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=WHITE)
        d.ellipse([340, 170, 680, 430], fill=WHITE, outline=(190, 196, 206), width=3)
        for j, x in enumerate((430, 590)):
            door(d, x, 400, "", 0.55, (150, 156, 170))
            d.arc([x - 20, 290, x + 20, 330], 180, 360, fill=(110, 116, 130), width=6); d.rounded_rectangle([x - 26, 310, x + 26, 350], 6, fill=GOLD)
        s("keys", s0 + 0.3)
        tag(im, "SANS DIPLÔME", 360, 110, tt - T(2, "diplôme,"), CORAL, WHITE, 32, -2)
    elif name == "believes":   # « C'est ce qu'il croit. »
        d = room(im, tt, 0.1); Ya(V, tt, 3, d, 250, 440, "dot", "flat", 0.3)
        d.ellipse([340, 190, 680, 430], fill=WHITE, outline=(190, 196, 206), width=3)
        d.text((510, 310), "PERSONNE NE", font=font(28), fill=INK, anchor="mm"); d.text((510, 350), "VA ME PRENDRE", font=font(28), fill=INK, anchor="mm")
        a = tt - T(3, "croit.")
        if a > 0: E.cross(d, 510, 320, 120, a / 0.25); s("scratch", T(3, "croit."))
        tag(im, "C'EST CE QU'IL CROIT", 360, 140, lt - 0.02, WHITE, INK, 32, -2)
    elif name == "douane":   # « Pourtant, chaque année, la douane recrute par concours. »
        d = sky(im, tt, 760)
        douane_bld(d, 300, 760, 460, 330); tricolore(d, 580, 300, tt, 0.8)
        tag(im, "CHAQUE ANNÉE", 360, 150, tt - T(3, "chaque"), GOLD, INK, 34, -3); s("ding", T(3, "chaque"))
        tag(im, "RECRUTE PAR CONCOURS", 360, 245, tt - T(3, "concours."), CAFB, WHITE, 32, 2); s("stamp", T(3, "concours."))
    elif name == "catc":   # « Catégorie C. Le brevet suffit, ou un C.A.P. »
        d = LK.stage(im, tt, 360)
        a = tt - T(3, "Catégorie"); k = pop(a, 0.3)
        if k > 0.05:
            d.ellipse([360 - 120 * k, 330 - 120 * k, 360 + 120 * k, 330 + 120 * k], fill=GOLD, outline=(170, 130, 60), width=6)
            d.text((360, 330), "C", font=font(max(8, int(150 * k))), fill=INK, anchor="mm")
        s("boom", T(3, "Catégorie"))
        tag(im, "CATÉGORIE C", 360, 140, a, WHITE, INK, 34, -2)
        diploma(d, 230, 640, pop(tt - T(3, "suffit,"), 0.3)); s("paper", T(3, "suffit,"))
        tag(im, "LE BREVET SUFFIT", 230, 790, tt - T(3, "suffit,"), MINT, WHITE, 26, -2)
        b = tt - T(3, "C.A.P."); kb = pop(b, 0.3)
        if kb > 0.05:
            paper(d, 500 - 110 * kb, 640 - 80 * kb, 500 + 110 * kb, 640 + 80 * kb, 12)
            d.text((500, 640), "CAP", font=font(max(8, int(56 * kb))), fill=CAFB, anchor="mm")
        tag(im, "OU UN CAP", 500, 790, b, WHITE, INK, 26, 2); s("ui_tick", T(3, "C.A.P."))
    elif name == "noage":   # « Et il n'y a pas de limite d'âge. »
        d = LK.stage(im, tt, 360)
        for j, (age, x) in enumerate((("18", 160), ("30", 300), ("45", 440), ("60", 580))):
            k = pop(lt - 0.05 - j * 0.08)
            if k > 0.05:
                d.ellipse([x - 56 * k, 470 - 56 * k, x + 56 * k, 470 + 56 * k], fill=WHITE, outline=(170, 176, 188), width=4)
                d.text((x, 462), age, font=font(max(8, int(40 * k))), fill=INK, anchor="mm"); d.text((x, 498), "ANS", font=font(max(8, int(16 * k))), fill=(110, 116, 130), anchor="mm")
        a = tt - T(3, "limite")
        tag(im, "LIMITE D'ÂGE", 360, 300, a, WHITE, INK, 36, -2)
        if a > 0.2: E.cross(d, 360, 300, 60, (a - 0.2) / 0.25); s("stamp", T(3, "limite") + 0.2)
        tag(im, "PAS DE LIMITE D'ÂGE", 360, 640, tt - T(3, "d'âge."), MINT, WHITE, 34, 2); s("ding", T(3, "d'âge."))
    elif name == "agent":   # « Le métier s'appelle agent de constatation des douanes. »
        d = sky(im, tt, 760); douane_bld(d, 200, 760, 300, 260)
        Ya(V, tt, 4, d, 500, 440, "happy", "smile", -0.2, dou=True)
        tag(im, "AGENT DE CONSTATATION", 360, 140, tt - T(4, "constatation"), NAVY, WHITE, 32, -2); s("ding", T(4, "constatation"))
        tag(im, "DES DOUANES", 360, 232, tt - T(4, "douanes."), WHITE, INK, 30, 2)
    elif name == "level":   # « Pas de programme à apprendre par cœur : c'est le niveau de fin de troisième. »
        d = LK.stage(im, tt, 360)
        for j, c in enumerate(((52, 92, 150), (206, 98, 86), (104, 170, 152))): book(d, 230, 620 - j * 110, c, "", 1.0)
        a = tt - T(4, "programme")
        tag(im, "PAR CŒUR", 230, 330, a, WHITE, INK, 30, -2)
        if a > 0.3: E.cross(d, 230, 500, 120, (a - 0.3) / 0.25); s("scratch", T(4, "programme") + 0.3)
        b = tt - T(4, "niveau"); k = pop(b, 0.3)
        if k > 0.05:
            paper(d, 520 - 130 * k, 520 - 170 * k, 520 + 130 * k, 520 + 170 * k)
            d.text((520, 520 - 110 * k), "NIVEAU", font=font(max(8, int(26 * k))), fill=(110, 116, 130), anchor="mm")
            d.text((520, 520 - 50 * k), "FIN DE", font=font(max(8, int(34 * k))), fill=CAFB, anchor="mm")
            d.text((520, 520 + 4 * k), "TROISIÈME", font=font(max(8, int(34 * k))), fill=CAFB, anchor="mm")
            doc_lines(d, 520 - 90 * k, 520 + 60 * k, 520 + 90 * k, 2, 34)
        s("paper", T(4, "niveau"))
        tag(im, "PAS DE PROGRAMME", 360, 150, tt - T(4, "Pas"), GOLD, INK, 34, -2)
    elif name == "selection":   # « La sélection : un QCM, un cas pratique, un entretien, et du sport »
        d = LK.stage(im, tt, 360)
        tag(im, "LA SÉLECTION", 360, 140, lt + 0.05, WHITE, INK, 36, -2)
        for j, (kind, lab, frag, x, y) in enumerate((("qcm", "QCM", "QCM,", 220, 350), ("cas", "CAS PRATIQUE", "cas", 500, 350),
                                                     ("entretien", "ENTRETIEN", "entretien,", 220, 640), ("sport", "SPORT", "sport", 500, 640))):
            icon_tile(d, x, y, pop(tt - T(4, frag), 0.3), kind, lab); s("pop", T(4, frag), key=("sel", j))
    elif name == "sport":   # « …pompes, gainage et deux courses. »
        d = track(im, tt)
        pictogram(d, 200, 300, "pompes", pop(tt - T(4, "pompes,"), 0.3), tt); tag(im, "POMPES", 200, 440, tt - T(4, "pompes,"), WHITE, INK, 28, -2)
        pictogram(d, 520, 300, "gainage", pop(tt - T(4, "gainage"), 0.3), tt); tag(im, "GAINAGE", 520, 440, tt - T(4, "gainage"), WHITE, INK, 28, 2)
        s("hit", T(4, "pompes,")); s("hit", T(4, "gainage"))
        a = tt - T(4, "courses.")
        if a > -0.3:
            u = _cl((a + 0.3) / 1.2); Ya(V, tt, 4, d, 120 + 420 * ease(u), 380, "happy", "big", 0.5, bob=7 * abs(math.sin(tt * 11)))
        tag(im, "60 M ET 2 000 M", 360, 530, a, CORAL, WHITE, 32, -2); s("whoosh", T(4, "courses."))
    elif name == "success":   # « Si tu réussis, tu es nommé stagiaire. »
        d = LK.stage(im, tt, 360)
        paper(d, 110, 190, 610, 640, 18); d.text((360, 240), "RÉSULTATS", font=font(32), fill=CAFB, anchor="mm")
        for j in range(5):
            y = 310 + j * 62; me = j == 2
            d.rounded_rectangle([150, y - 22, 570, y + 22], 12, fill=(255, 244, 200) if me and lt > 0.3 else (240, 244, 250))
            if me: d.text((180, y), "YANIS", font=font(26), fill=INK, anchor="lm")
            else: d.rounded_rectangle([180, y - 7, 380 - j * 20, y + 7], 7, fill=(206, 212, 224))
        stamp(im, "ADMIS", 470, 434, tt - T(5, "réussis,") - 0.2, (40, 140, 100), -10, 36); s("stamp", T(5, "réussis,") + 0.2)
        tag(im, "NOMMÉ STAGIAIRE", 360, 720, tt - T(5, "stagiaire."), GOLD, INK, 34, 2); s("ding", T(5, "stagiaire."))
    elif name == "map":   # « Un an de formation, dont environ quatorze semaines à l'école des douanes de La Rochelle. »
        d = LK.stage(im, tt, 360)
        france(d); x, y = LA_ROCHELLE
        a = tt - T(5, "Rochelle."); pin(d, x, y, pop(tt - T(5, "l'école"), 0.3)); s("plop", T(5, "l'école"))
        tag(im, "LA ROCHELLE", x + 40, y + 50, a, CORAL, WHITE, 28, -3); s("ui_tick", T(5, "Rochelle."))
        tag(im, "1 AN DE FORMATION", 360, 140, tt - T(5, "formation,"), WHITE, INK, 32, -2)
        card(im, 520, 800, "ÉCOLE DES DOUANES", "14 SEMAINES", NAVY, tt - T(5, "quatorze"), 330, 120); s("pop", T(5, "quatorze"))
    elif name == "paid_year":   # « Et pendant cette année, tu es déjà payé, comme fonctionnaire stagiaire. »
        d = LK.office(im, tt, table=False)
        Ya(V, tt, 5, d, 190, 430, "happy", "smile", 0.4, dou=True)
        paper(d, 360, 240, 640, 620); d.text((500, 284), "FICHE DE PAIE", font=font(26), fill=CAFB, anchor="mm")
        d.text((500, 330), "FONCTIONNAIRE", font=font(22), fill=(110, 116, 130), anchor="mm"); d.text((500, 360), "STAGIAIRE", font=font(22), fill=(110, 116, 130), anchor="mm")
        doc_lines(d, 400, 410, 600, 4, 40)
        a = tt - T(5, "payé,")
        E.slam_text(im, "DÉJÀ PAYÉ", 360, 150, a, 76, MINT, -3); s("slam", T(5, "payé,")); s("cash", T(5, "payé,") + 0.15)
        tag(im, "COMME FONCTIONNAIRE STAGIAIRE", 360, 700, tt - T(5, "fonctionnaire"), WHITE, INK, 26, 2)
    elif name == "field":   # « Ensuite, c'est le terrain, en uniforme »
        d = sky(im, tt, 760)
        Ya(V, tt, 6, d, 360, 450, "happy", "smile", 0.0, dou=True)
        tag(im, "LE TERRAIN", 360, 150, tt - T(6, "terrain,"), GOLD, INK, 36, -3); s("whoosh", T(6, "terrain,"))
        tag(im, "EN UNIFORME", 360, 245, tt - T(6, "uniforme"), NAVY, WHITE, 32, 2); s("ding", T(6, "uniforme"))
    elif name == "port":   # « les ports »
        d = sky(im, tt)
        for y in range(640, H, 8): d.rectangle([0, y, W, y + 8], fill=(int(70 + 30 * (y - 640) / 640), int(130 + 20 * (y - 640) / 640), int(180 - 10 * (y - 640) / 640)))
        d.rectangle([0, 760, W, H], fill=(170, 176, 186)); crane(d, 560, 760)
        ship(d, 300 - 30 * lt, 650, tt)
        Ya(V, tt, 6, d, 170, 360, "dot", "smile", 0.4, dou=True)
        tag(im, "LES PORTS", 360, 150, lt, CAFB, WHITE, 38, -3); s("water", s0)
    elif name == "airport":   # « les aéroports »
        d = sky(im, tt, 760); tower(d, 600, 760)
        plane(d, 180 + 120 * lt, 560 - 60 * lt, 0.85)
        Ya(V, tt, 6, d, 470, 360, "dot", "smile", -0.3, dou=True)
        tag(im, "LES AÉROPORTS", 360, 150, lt, CAFB, WHITE, 38, -3); s("fly", s0)
    elif name == "border":   # « les frontières »
        d = sky(im, tt, 700)
        d.polygon([(250, 700), (470, 700), (720, H), (0, H)], fill=(120, 126, 140))
        for j in range(6): y = 720 + j * 70; d.rectangle([352 - j * 4, y, 368 + j * 4, y + 34], fill=(246, 230, 150))
        booth(d, 600, 700)
        barrier(d, 470, 640, 0.0)
        d.rounded_rectangle([60, 300, 260, 420], 10, fill=(52, 82, 160)); d.text((160, 380), "FRANCE", font=font(34), fill=WHITE, anchor="mm")
        for j in range(12): a_ = -math.pi / 2 + j * math.pi / 6; star(d, 160 + 30 * math.cos(a_), 336 + 22 * math.sin(a_), 6)
        d.rectangle([156, 420, 164, 700], fill=(110, 116, 130))
        tag(im, "LES FRONTIÈRES", 360, 150, lt, CAFB, WHITE, 38, -3); s("creak", s0)
    elif name == "road":   # « les contrôles sur la route »
        d = sky(im, tt, 640)
        d.polygon([(260, 640), (460, 640), (720, H), (0, H)], fill=(120, 126, 140))
        for j in range(5): y = 660 + j * 80; d.rectangle([354 - j * 5, y, 366 + j * 5, y + 40], fill=(246, 246, 246))
        for j, (x, y, sc) in enumerate(((300, 720, 0.7), (250, 800, 0.85), (190, 900, 1.0))): cone(d, x, y, sc)
        car(d, 470, 800 + 4 * math.sin(tt * 3))
        Ya(V, tt, 6, d, 150, 360, "dot", "smile", 0.5, dou=True)
        tag(im, "CONTRÔLES SUR LA ROUTE", 360, 150, tt - T(6, "contrôles"), CAFB, WHITE, 32, -3); s("carpass", s0)
    elif name == "howmuch":   # Yanis : « Et ça paie combien ? »
        d = room(im, tt)
        hx, hy, r = Ya(V, tt, 7, d, 300, 440, "wide", "o", 0.3)
        qmark(im, 530, 330, lt - 0.05, GOLD, 170); s("boing", s0 + 0.05)
        tag(im, "ÇA PAIE COMBIEN ?", 360, 150, tt - T(7, "combien"), WHITE, INK, 34, -2)
    elif name == "salary":   # « …environ trente-trois mille euros brut par an, primes comprises. »
        d = LK.stage(im, tt, 360)
        tag(im, "DÉBUT DE CARRIÈRE", 360, 150, lt + 0.05, WHITE, INK, 34, -2)
        card(im, 360, 420, "LA DOUANE ANNONCE", "ENVIRON 33 000 €", NAVY, tt - T(8, "trente-trois"), 560, 190); s("cash", T(8, "mille"))
        tag(im, "BRUT PAR AN", 250, 620, tt - T(8, "brut"), GOLD, INK, 30, -2); s("ui_tick", T(8, "brut"))
        tag(im, "PRIMES COMPRISES", 470, 700, tt - T(8, "primes"), MINT, WHITE, 30, 2); s("ui_tick", T(8, "primes"))
    elif name == "career":   # « Et tu peux monter ensuite : contrôleur, puis inspecteur. »
        d = LK.stage(im, tt, 360)
        steps = (("AGENT", "Et"), ("CONTRÔLEUR", "contrôleur,"), ("INSPECTEUR", "inspecteur."))
        for j, (lab, frag) in enumerate(steps):
            a = tt - T(8, frag); x0 = 90 + j * 190; y0 = 800 - j * 120
            d.rectangle([x0, y0, x0 + 190, FLOOR + 170], fill=(236, 238, 244) if a > 0 or j == 0 else (120, 130, 150), outline=(170, 176, 188), width=3)
            if a > 0 or j == 0: d.text((x0 + 95, y0 + 60), lab, font=font(22), fill=INK, anchor="mm")
            s("step", T(8, frag), key=("st", j))
        pos = hop = 0.0
        for j in (1, 2):
            p = ease(_cl((tt - T(8, steps[j][1])) / 0.35)); pos += p; hop += 70 * math.sin(math.pi * p)
        # adult() pose les semelles à feet + 0.32 h : on compense pour que Yanis soit debout sur la marche
        yanis(d, 185 + pos * 190, 800 - 120 * pos - hop - 0.32 * 200, 200, "happy", "smile", 0.3, dou=True)
        tag(im, "TU PEUX MONTER", 360, 150, tt - T(8, "monter"), GOLD, INK, 34, -2)
    elif name == "medical":   # « Il faut aussi être déclaré apte par un médecin : c'est un métier physique. »
        d = LK.office(im, tt, table=False)
        Ya(V, tt, 8, d, 180, 420, "dot", "smile", 0.5)
        hx, hy, r = doctor(d, 540, FLOOR + 170, 440, "dot", "smile", -0.5)
        d.arc([hx - r * 1.2, hy + r * 1.3, hx + r * 1.2, hy + r * 3.4], 200, 340, fill=(60, 66, 80), width=6)
        paper(d, 260, 230, 460, 470)
        d.text((360, 272), "APTITUDE", font=font(24), fill=CAFB, anchor="mm"); d.text((360, 302), "MÉDICALE", font=font(24), fill=CAFB, anchor="mm")
        doc_lines(d, 290, 336, 430, 3, 30)
        stamp(im, "APTE", 360, 400, tt - T(8, "apte"), (40, 140, 100), -10, 44); s("stamp", T(8, "apte"))
        tag(im, "MÉTIER PHYSIQUE", 360, 140, tt - T(8, "physique."), CORAL, WHITE, 34, -2)
    elif name == "signup":   # « Les inscriptions ouvrent une fois par an. En 2026, c'était d'avril à juin. »
        d = LK.stage(im, tt, 360)
        tag(im, "INSCRIPTIONS", 360, 140, lt + 0.05, WHITE, INK, 36, -2)
        tag(im, "UNE FOIS PAR AN", 360, 236, tt - T(9, "fois"), GOLD, INK, 30, 2); s("ui_tick", T(9, "fois"))
        a = tt - T(9, "2026,")
        if a > 0:
            d.text((360, 350), "2026", font=font(46), fill=WHITE, anchor="mm", stroke_width=5, stroke_fill=(20, 24, 34))
            months(d, 80, 400, (3, 4, 5), _cl((tt - T(9, "d'avril")) / 0.6) * 1.0 + 0.6 if tt > T(9, "d'avril") else 0.0)
            s("swoosh", T(9, "2026,")); s("ding", T(9, "juin."))
        tag(im, "DU 27 AVRIL AU 9 JUIN", 360, 680, tt - T(9, "juin."), MINT, WHITE, 30, -2)
    elif name == "watch":   # « Alors surveille le site de la douane. »
        d = LK.stage(im, tt, 360)
        d.rounded_rectangle([80, 260, 640, 640], 18, fill=(40, 44, 56)); d.rounded_rectangle([96, 276, 624, 624], 10, fill=(240, 244, 250))
        d.rounded_rectangle([96, 276, 624, 326], 10, fill=(214, 220, 232)); d.rounded_rectangle([150, 288, 520, 314], 13, fill=WHITE)
        d.rectangle([96, 326, 624, 390], fill=NAVY); d.text((360, 358), "DOUANE", font=font(30), fill=WHITE, anchor="mm")
        d.text((130, 430), "CONCOURS", font=font(30), fill=INK, anchor="lm"); doc_lines(d, 130, 470, 590, 3, 38)
        d.polygon([(40, 700), (680, 700), (700, 720), (20, 720)], fill=(150, 156, 170))
        a = tt - T(9, "surveille"); k = pop(a, 0.3)
        if k > 0.05:
            bx, by = 560, 240; d.ellipse([bx - 50 * k, by - 50 * k, bx + 50 * k, by + 50 * k], fill=GOLD)
            d.chord([bx - 26 * k, by - 30 * k, bx + 26 * k, by + 30 * k], 180, 360, fill=WHITE); d.rectangle([bx - 26 * k, by, bx + 26 * k, by + 14 * k], fill=WHITE)
            d.ellipse([bx - 8 * k, by + 14 * k, bx + 8 * k, by + 28 * k], fill=WHITE); d.ellipse([bx + 22 * k, by - 46 * k, bx + 46 * k, by - 22 * k], fill=RECRED)
        s("ring", T(9, "surveille"))
        tag(im, "SURVEILLE LE SITE", 360, 150, a, CAFB, WHITE, 34, -2)
    elif name == "doors":   # « Le diplôme n'est pas la seule porte. »
        d = LK.stage(im, tt, 360)
        a = tt - T(10, "seule")
        door(d, 220, 760, "DIPLÔME", 1.0, (150, 156, 170)); door(d, 500, 760, "CONCOURS", pop(a, 0.3), MINT, _cl((a - 0.2) / 0.5))
        if a > 0.3:
            g = E.glow_layer(lambda q: q.rectangle([410, 440, 590, 760], fill=(255, 240, 190, 120)), 40); im.paste(g, (0, 0), g); d = ImageDraw.Draw(im)
        s("door", T(10, "seule") + 0.2)
        tag(im, "PAS LA SEULE PORTE", 360, 160, tt - T(10, "porte."), GOLD, INK, 34, -2)
    elif name == "fair":   # « Un concours ne regarde pas d'où tu viens. »
        d = LK.stage(im, tt, 360)
        for j, (x, col, hair, hc) in enumerate(((120, (206, 98, 86), "long", (70, 44, 34)), (280, (104, 150, 120), "bob", (30, 22, 22)),
                                                (440, "yanis28", "short", (24, 18, 16)), (600, (150, 120, 170), "short", (120, 96, 60)))):
            person(d, x, FLOOR + 170, 360, col, "dot", "smile", 0.0, hair, hc)
        tag(im, "UN CONCOURS", 360, 150, lt + 0.05, WHITE, INK, 34, -2)
        tag(im, "NE REGARDE PAS D'OÙ TU VIENS", 360, 250, tt - T(10, "d'où"), CAFB, WHITE, 28, 2); s("ui_tick", T(10, "d'où"))
    elif name == "prepared":   # « Il regarde si tu t'es préparé. »
        d = room(im, tt)
        Ya(V, tt, 10, d, 200, 430, "happy", "smile", 0.4)
        paper(d, 370, 240, 680, 640, 18); d.text((525, 290), "PRÉPARATION", font=font(24), fill=CAFB, anchor="mm")
        for j, (lab, dt) in enumerate((("QCM", 0.1), ("CAS PRATIQUE", 0.3), ("ENTRETIEN", 0.5), ("SPORT", 0.7))):
            y = 360 + j * 70; P.checkbox(d, 410, y, 20, (lt - dt) / 0.25); d.rounded_rectangle([390, y - 20, 430, y + 20], 6, outline=(150, 156, 170), width=3)
            d.text((450, y), lab, font=font(24), fill=INK, anchor="lm"); s("ui_tick", s0 + dt + 0.1, key=("pr", j))
        tag(im, "SI TU T'ES PRÉPARÉ", 360, 150, tt - T(10, "préparé."), MINT, WHITE, 34, -2); s("ding", T(10, "préparé."))
    elif name == "share":   # « Envoie ça à quelqu'un qui pense qu'il n'a pas de diplôme. »
        d = room(im, tt, 0.1)
        x0, y0, x1, y1 = P.phone(d, 220, 600, 0.7, (40, 60, 90))
        d.rounded_rectangle([x0 + 14, y0 + 40, x1 - 14, y0 + 110], 16, fill=GOLD); d.text(((x0 + x1) / 2, y0 + 75), "pour toi", font=font(24), fill=INK, anchor="mm")
        pressed = lt > 0.35
        d.rounded_rectangle([x0 + 30, y1 - 110, x1 - 30, y1 - 40], 30, fill=(120, 120, 130) if pressed else CAFB)
        d.text(((x0 + x1) / 2, y1 - 75), "ENVOYÉ" if pressed else "ENVOYER", font=font(26), fill=WHITE, anchor="mm")
        if pressed: s("click", s0 + 0.35)
        Ya(V, tt, 11, d, 540, 430, "happy", "smile", -0.5)
        E.slam_text(im, "ENVOIE ÇA", 360, 170, lt - 0.02, 72, GOLD, -4); s("slam", s0)
        tag(im, "À QUELQU'UN QUI PENSE", 360, 286, tt - T(11, "pense"), WHITE, INK, 28, 2)
        tag(im, "QU'IL N'A PAS DE DIPLÔME", 360, 370, tt - T(11, "diplôme."), CORAL, WHITE, 28, -2)
    elif name == "ask":   # « Et dis-moi en commentaire quel métier de l'État tu veux que je t'explique. »
        d = room(im, tt, 0.05); Ya(V, tt, 11, d, 150, 420, "happy", "smile", 0.6)
        k = back((lt - 0.05) / 0.3) if lt < 0.35 else 1.0
        if k > 0.1:
            cx, cy, kk = 470, 470, min(1.0, k)
            d.rounded_rectangle([cx - 210 * k, cy - 110 * k, cx + 210 * k, cy + 90 * k], int(40 * k), fill=WHITE, outline=(150, 156, 164), width=3)
            d.polygon([(cx - 80 * k, cy + 88 * k), (cx - 130 * k, cy + 150 * k), (cx - 20 * k, cy + 88 * k)], fill=WHITE)
            d.text((cx, cy - 46 * k), "QUEL MÉTIER", font=font(max(8, int(34 * kk))), fill=INK, anchor="mm")
            d.text((cx, cy + 6 * k), "DE L'ÉTAT ?", font=font(max(8, int(34 * kk))), fill=CAFB, anchor="mm")
            s("plop", s0 + 0.05)
        tag(im, "DIS-MOI EN COMMENTAIRE", 360, 190, lt - 0.05, GOLD, INK, 32, -2)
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

V = SerieVideo("audio_X32", PLAN_DEF, KEYW, scene, hold=HOLD, end=1.3, bpm=90)
V.recut = False
V.light = True; V.hook_style = "freeze"
_BED = {"yanis": "home", "doubt": "home", "believes": "home", "prepared": "home", "share": "home", "ask": "home",
        "nobody": "street", "douane": "street", "agent": "street", "field": "street", "road": "street", "border": "street",
        "level": "ecole", "selection": "ecole", "success": "ecole", "map": "ecole",
        "paid_year": "bureau", "howmuch": "bureau", "medical": "cabinet"}
V.bed = [(a, b, _BED.get(nm, "none")) for a, nm, k, b in V.PLANS]; V.bed_gain = 0.45   # D-020
V.score = [(0.0, V.TOTAL, 0.8)]; V.score_kind = "bright"; V.score_gain = 0.2
V.clip_fx = {k: "aecho=0.8:0.5:22|40:0.10|0.06" for k in (2, 7)}   # Yanis dans sa chambre / au bureau
PROVISOIRE = [c["file"] for c in json.load(open("audio_X32/clips.json")) if c.get("provisoire")]
if __name__ == "__main__":
    if PROVISOIRE: print("ATTENTION : voix provisoires (silence) :", ", ".join(PROVISOIRE))
    V.render(sys.argv[1])
