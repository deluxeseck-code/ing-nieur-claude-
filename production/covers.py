"""Couvertures 9:16 des vidéos série (16/12/2026), dessinées en code comme les vidéos (aucune IA, D-001).

Usage : python3 covers.py 27|28|29|30|31|32|33   → ../videos/X<n>_couverture.png (720 × 1280)
(31, 32, 33 : faites dans le décor de render_R31_maison / R32_maison / R33_maison ; à refaire avant le rendu si le décor change)
Règles :
- titre court (2 lignes), visage(s) des personnages, un seul visuel clé ;
- tout ce qui compte tient dans la zone 3:4 du centre (y 160 → 1120), car la grille du profil TikTok
  recadre la couverture en 3:4 ;
- rien en bas à gauche de cette zone (TikTok y affiche le nombre de vues) ;
- aucun chiffre qui ne soit pas déjà dans la vidéo, aucune source sur l'image.
"""
import importlib, os, sys
from PIL import Image, ImageDraw, ImageEnhance

NUM = sys.argv[1]
MOD = {"27": "render_R27", "28": "render_R28", "29": "render_R29", "30": "render_R30", "31": "render_R31_maison",
       "32": "render_R32_maison", "33": "render_R33_maison"}[NUM]
NAME = {"27": "X27_couverture.png", "28": "X28_couverture.png", "29": "X29_couverture.png", "30": "X30_couverture.png",
        "31": "X31_couverture.png", "32": "X32_couverture.png", "33": "X33_couverture.png"}[NUM]
M = importlib.import_module(MOD)
from render_R14 import *          # font, tag, bubble, E, W, H, FLOOR, couleurs…
import light_kit as LK
import rec_base as RB

T0 = 1.0                          # instant figé (respiration, nuages)
E.NOW, E.LT, E.POP = T0, 9.0, False
STATIC = 9.0                      # « âge » des éléments animés : tous posés


def grade_cover(im):   # même étalonnage que LK.grade_light, sans la bande sombre des sous-titres
    im = ImageEnhance.Brightness(im).enhance(1.06); im = ImageEnhance.Color(im).enhance(0.96)
    return ImageEnhance.Contrast(im).enhance(1.05)


def brand(im, y=196):
    tag(im, "MR SECK", 360, y, STATIC, GOLD, INK, 24, 0)


def title(im, lines, y0=262, gap=14, maxw=650, rot=-2):
    """Titre en deux lignes : texte géant contouré (même style que les mots « slam » des vidéos)."""
    y = y0
    for txt, col, size in lines:
        while font(size).getlength(txt) > maxw: size -= 2
        E.slam_text(im, txt, 360, y + size * 0.55, STATIC, size, col, rot)
        y += size + gap
    return y


def feet_for(head_top, h):   # adult() : semelles à feet + 0,32 h, haut de la tête vers feet − 1,18 h
    return head_top + 1.18 * h


def check_badge(d, x, y, r=34):
    d.ellipse([x - r, y - r, x + r, y + r], fill=MINT, outline=WHITE, width=5)
    d.line([(x - r * 0.45, y + r * 0.02), (x - r * 0.1, y + r * 0.38), (x + r * 0.5, y - r * 0.35)], fill=WHITE, width=9)


def cover_27(im):
    d = M.openspace(im, T0)
    h = 430
    M.hugo(d, 200, feet_for(660, h), h, "happy", "big", 0.3)
    M.nadia(d, 520, feet_for(670, h), h, "dot", "smile", -0.3)
    # Nadia : dossiers terminés (le travail) ; Hugo : bulle (la parole)
    for j in range(3):
        d.rounded_rectangle([600 - j * 8, 610 - j * 14, 700 - j * 8, 740 - j * 14], 8, fill=(250, 250, 246), outline=(176, 182, 194), width=3)
    check_badge(d, 650, 600, 30)
    im = grade_cover(im)
    im = RB.light_finish(im, T0)
    bubble(im, "BLA BLA !", 150, 560, STATIC, 30, "right")
    tag(im, "HUGO", 200, 905, STATIC, CORAL, WHITE, 34, -3)
    tag(im, "NADIA", 520, 915, STATIC, MINT, WHITE, 34, 3)
    brand(im)
    title(im, [("CHARISME", WHITE, 104), ("OU TRAVAIL ?", GOLD, 92)])
    return im


def cover_28(im):
    d = M.sky(im, T0, 760)
    M.douane_bld(d, 220, 760, 380, 240)
    h = 430
    M.yanis(d, 500, feet_for(630, h), h, "happy", "smile", -0.3, dou=True)
    M.diploma(d, 260, 860, 0.9)
    im = grade_cover(im)
    im = RB.light_finish(im, T0)
    brand(im)
    title(im, [("JUSTE LE BREVET", WHITE, 96), ("PAYÉ POUR APPRENDRE", GOLD, 80)])
    return im


def cover_29(im):
    d = M.sky(im, T0)
    M.plane(d, 230, 560, 0.95)
    h = 430
    M.lea(d, 500, feet_for(640, h), h, "happy", "smile", -0.3, pnc=True)
    im = grade_cover(im)
    im = RB.light_finish(im, T0)
    M.price_tag(im, 200, 820, "? €", STATIC, 0.0, 1.5, GOLD, -8)
    brand(im)
    title(im, [("HÔTESSE DE L'AIR", WHITE, 96), ("COMBIEN ÇA COÛTE ?", GOLD, 84)])
    return im


def cover_30(im):
    d = M.home(im, T0, pic=False)
    h = 390
    M.maxime(d, 190, feet_for(790, h), h, "wide", "o", 0.2)
    M.samir(d, 530, feet_for(790, h), h, "happy", "smile", -0.2)
    im = grade_cover(im)
    im = RB.light_finish(im, T0)
    M.res_card(im, 190, 660, "MAXIME", M.MXC, STATIC, "VERSÉ : 96 000 $", "208 371 $")
    M.res_card(im, 530, 660, "SAMIR", M.SMC, STATIC, "VERSÉ : 72 000 $", "243 994 $")
    tag(im, "À 55 ANS", 360, 528, STATIC, WHITE, INK, 30, -2)
    brand(im)
    title(im, [("IL A MIS PLUS", WHITE, 100), ("ET IL A MOINS", GOLD, 100)], y0=250)
    return im


def cover_31(im):   # la famille à table, dans le séjour de la vidéo ; l'argent sur la table, entre les deux frères
    t = 0.3                                   # avant la 1re étiquette du hook
    z, cx, cy = 0.86, 2100, 1000; w, h = W / z, H / z; x0, y0 = cx - w / 2, cy - h / 2
    world = M.draw_world(t, (0, 0, M.WW, M.WH))
    E.NOW, E.LT, E.POP = T0, 9.0, False
    im = world.crop((round(x0), round(y0), round(x0 + w), round(y0 + h))).resize((W, H), Image.LANCZOS)
    sx, sy = (lambda x: (x - x0) * z), (lambda y: (y - y0) * z)
    d = ImageDraw.Draw(im)
    M.R.moneybag(d, sx(2100), sy(1150), 0.9)
    im = grade_cover(im)
    im = RB.light_finish(im, T0)
    tag(im, "L'AÎNÉ", sx(M.ADAM_X), sy(915), STATIC, M.ADC, WHITE, 34, -3)
    tag(im, "LE PETIT DERNIER", min(sx(M.NOE_X), 540), sy(922), STATIC, M.NOC, WHITE, 30, 3)
    brand(im)
    title(im, [("QUI FINIT", WHITE, 104), ("LE PLUS RICHE ?", GOLD, 96)])
    return im


def cover_32(im):   # Martine dans son fauteuil, Léo sur le tapis (la scène du hook) ; la pièce entre les deux
    t = 0.3                                   # avant la 1re étiquette du hook
    z, cx, cy = 0.9, 2728, 1122; w, h = W / z, H / z; x0, y0 = cx - w / 2, cy - h / 2   # Sarah juste hors champ à gauche
    world = M.draw_world(t, (0, 0, M.WW, M.WH))
    E.NOW, E.LT, E.POP = T0, 9.0, False
    im = world.crop((round(x0), round(y0), round(x0 + w), round(y0 + h))).resize((W, H), Image.LANCZOS)
    sx, sy = (lambda x: (x - x0) * z), (lambda y: (y - y0) * z)
    d = ImageDraw.Draw(im)
    M.coin(d, sx(2712), sy(1180), 54)
    im = grade_cover(im)
    im = RB.light_finish(im, T0)
    tag(im, "ELLE POURRAIT ÊTRE PAYÉE", 360, 548, STATIC, GOLD, INK, 36, -2)
    brand(im)
    title(im, [("TA MÈRE GARDE", WHITE, 100), ("TON ENFANT ?", WHITE, 100)])
    return im


def cover_33(im):   # Rayan sur le canapé, l'alerte de la CAF sur son téléphone (la scène du hook, avant le figement)
    t = 0.2                                   # avant le figement (0,28 s) : la pièce est en couleur, aucune étiquette
    z, cx, cy = 1.35, 2330, 1066; w, h = W / z, H / z; x0, y0 = cx - w / 2, cy - h / 2   # le planning reste au-dessus du titre
    co = M.callouts; M.callouts = lambda im, tt: None   # la bulle est reposée plus bas, sous le titre
    world = M.draw_world(t, (0, 0, M.WW, M.WH)); M.callouts = co
    E.NOW, E.LT, E.POP = T0, 9.0, False
    im = world.crop((round(x0), round(y0), round(x0 + w), round(y0 + h))).resize((W, H), Image.LANCZOS)
    sx, sy = (lambda x: (x - x0) * z), (lambda y: (y - y0) * z)
    M.R.big_phone(im, 200, 706, 1.5, 1.0, "alert", "Rayan", 1.0, frm=(sx(M.RPHONE[0]), sy(M.RPHONE[1] - 40)))
    im = grade_cover(im)
    im = RB.light_finish(im, T0)
    tag(im, "AVANT LE 22 JANVIER", 430, 1046, STATIC, M.R.ALR, WHITE, 32, -2)   # pas en bas à gauche (nombre de vues)
    brand(im)
    title(im, [("BOURSIER ?", WHITE, 112), ("RÉPONDS À LA CAF", GOLD, 84)])
    return im


if __name__ == "__main__":
    im = Image.new("RGB", (W, H), (0, 0, 0))
    im = {"27": cover_27, "28": cover_28, "29": cover_29, "30": cover_30, "31": cover_31, "32": cover_32, "33": cover_33}[NUM](im)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "videos", NAME)
    im.save(out); print(out)
