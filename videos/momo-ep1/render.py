#!/usr/bin/env python3
"""Rendu de « Le salaire de Momo – Épisode 1 » en MP4 vertical (1080x1920).

Usage : python3 render.py   (depuis n'importe où)
Les voix présentes dans voix/ sont placées automatiquement au début de leur scène.
Pour ajouter une voix manquante : déposer voix/NN_xxx.mp3 avec le bon numéro de scène
(voir la colonne `voice` de SCENES) puis relancer.
"""
import math, os, random, subprocess, json, glob
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
VOIX = os.path.join(HERE, "voix")
OUT = os.path.join(HERE, "salaire-de-momo-ep1.mp4")
W, H, FPS = 1080, 1920, 30
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
YELLOW, WHITE, BLACK = (245, 197, 24), (255, 255, 255), (12, 12, 14)
OUTLINE = (20, 20, 22)

# ---------------------------------------------------------------- texte
_font_cache = {}
def font(size):
    if size not in _font_cache:
        _font_cache[size] = ImageFont.truetype(FONT, size)
    return _font_cache[size]

def text_img(txt, size, fill, stroke=0, stroke_fill=BLACK, squeeze=0.80):
    """Texte rendu puis compressé horizontalement (effet police condensée)."""
    f = font(size)
    l, t, r, b = f.getbbox(txt, stroke_width=stroke)
    im = Image.new("RGBA", (r - l + 4, b - t + 4), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((2 - l, 2 - t), txt, font=f, fill=fill,
                            stroke_width=stroke, stroke_fill=stroke_fill)
    return im.resize((max(1, int(im.width * squeeze)), im.height), Image.LANCZOS)

def pill(label, size, fg, bg, border, pad=(26, 12), radius=None):
    t = text_img(label, size, fg)
    w, h = t.width + pad[0] * 2, t.height + pad[1] * 2
    im = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w + 3, h + 3), radius=radius or h // 2, fill=bg,
                        outline=border, width=4)
    im.alpha_composite(t, (4 + pad[0], 4 + pad[1]))
    return im

# ---------------------------------------------------------------- décors
def blur_bg(draw_fn, seed):
    random.seed(seed)
    im = Image.new("RGB", (W, H))
    draw_fn(im, ImageDraw.Draw(im))
    im = im.filter(ImageFilter.GaussianBlur(14))
    # vignette
    vig = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vig)
    for i in range(60):
        a = int(255 * (i / 60) ** 2)
        vd.rectangle((i * 6, i * 9, W - i * 6, H - i * 9), outline=255 - a)
    vig = vig.filter(ImageFilter.GaussianBlur(60))
    dark = Image.new("RGB", (W, H), (0, 0, 0))
    return Image.composite(im, dark, Image.eval(vig, lambda v: 255 - int(v * 0.55)))

def vgrad(d, top, bot, y0=0, y1=H):
    for y in range(y0, y1):
        k = (y - y0) / max(1, y1 - y0)
        d.line((0, y, W, y), fill=tuple(int(top[i] + (bot[i] - top[i]) * k) for i in range(3)))

def bg_openspace(im, d, night=False):
    vgrad(d, (58, 60, 64) if not night else (14, 16, 22), (30, 31, 34) if not night else (6, 7, 10))
    for row in range(6):  # néons au plafond
        y = 120 + row * 70
        w = 500 - row * 70
        c = (235, 235, 225) if not night else (40, 40, 48)
        d.rectangle((W / 2 - w / 2, y, W / 2 + w / 2, y + 14 - row), fill=c)
    vgrad(d, (70, 72, 76) if not night else (18, 19, 24), (42, 43, 46) if not night else (8, 8, 10), 900, H)
    for row in range(7):  # rangées de bureaux en perspective
        y = 1000 + row * 120
        for k in range(-4, 5):
            x = W / 2 + k * (140 + row * 40)
            c = (95, 98, 104) if not night else (26, 28, 34)
            d.rectangle((x - 60 - row * 12, y, x + 60 + row * 12, y + 50 + row * 8), fill=c)
            d.rectangle((x - 30, y - 50 - row * 6, x + 30, y), fill=(30, 32, 36) if not night else (12, 14, 18))
    if night:
        d.ellipse((W / 2 - 180, 1050, W / 2 + 180, 1250), fill=(120, 105, 60))

def bg_parvis(im, d):
    vgrad(d, (170, 185, 200), (110, 120, 130))
    for i in range(9):  # façades vitrées
        x = i * 130 - 40
        d.rectangle((x, 0, x + 110, 1300), fill=(90 + i * 4, 110 + i * 3, 130 + i * 2))
        for y in range(0, 1300, 90):
            d.line((x, y, x + 110, y), fill=(60, 72, 86), width=6)
    vgrad(d, (150, 156, 162), (90, 94, 98), 1300, H)

def bg_repro(im, d):
    vgrad(d, (190, 190, 175), (120, 120, 110))
    d.rectangle((0, 0, W, 60), fill=(150, 150, 140))
    d.rectangle((W / 2 - 40, 60, W / 2 + 40, 300), fill=(240, 240, 230))
    for s in range(6):  # étagères
        y = 500 + s * 180
        d.rectangle((640, y, W, y + 18), fill=(110, 110, 105))
        for b in range(8):
            d.rectangle((650 + b * 52, y - 120, 690 + b * 52, y), fill=(225, 225, 215) if b % 3 else (200, 170, 120))
    d.rectangle((60, 900, 420, 1450), fill=(205, 205, 200))  # photocopieuse
    vgrad(d, (120, 130, 132), (70, 76, 78), 1450, H)

def bg_kitchen(im, d):
    vgrad(d, (232, 234, 230), (200, 202, 198))
    for i in range(4):
        d.rectangle((640 + i * 110, 0, 730 + i * 110, 1200), fill=(250, 252, 255))
    d.rectangle((0, 1050, 640, 1350), fill=(245, 245, 245))
    d.rectangle((0, 1030, 660, 1060), fill=(210, 210, 210))
    d.rectangle((80, 900, 300, 1030), fill=(70, 70, 75))  # machine à café
    for x in (720, 980):
        d.ellipse((x - 80, 1000, x + 80, 1200), fill=(70, 130, 70))
    vgrad(d, (200, 200, 198), (150, 150, 148), 1350, H)

def bg_boss(im, d):
    vgrad(d, (150, 160, 175), (110, 115, 125), 0, 1250)
    for i in range(14):  # skyline
        x = i * 80
        h = random.randint(300, 800)
        d.rectangle((x, 1250 - h, x + 70, 1250), fill=(120 + i % 3 * 10, 130, 145))
    for x in (0, 360, 720, 1060):
        d.rectangle((x, 0, x + 26, 1250), fill=(60, 45, 35))
    vgrad(d, (90, 70, 55), (40, 32, 26), 1250, H)
    d.rectangle((560, 1180, 1080, 1400), fill=(70, 45, 30))  # bureau

BG_FUNCS = {
    "openspace": lambda im, d: bg_openspace(im, d),
    "night": lambda im, d: bg_openspace(im, d, night=True),
    "parvis": bg_parvis, "repro": bg_repro, "kitchen": bg_kitchen, "boss": bg_boss,
}

# ---------------------------------------------------------------- personnages
CHARS = {
    "momo":     dict(head=(143, 211, 244), skin=(143, 211, 244), shirt=(245, 243, 238), pants=(120, 80, 50),
                     badge=("0 €", (255, 90, 80), (60, 12, 12), (200, 40, 30)), glasses=True, tuft=True,
                     bow=(40, 170, 90), brows="happy", hero=True),
    "sandrine": dict(skin=(242, 201, 160), shirt=(217, 165, 32), inner=(250, 245, 235), pants=(60, 60, 70),
                     hair=(200, 80, 40), hairstyle="bob", badge=("2 700 €", WHITE, (45, 45, 48), (130, 130, 135)),
                     brows="worried"),
    "kevin":    dict(skin=(198, 139, 89), shirt=(28, 28, 30), pants=(50, 60, 90), cap=(20, 20, 22),
                     badge=("3 200 €", WHITE, (45, 45, 48), (130, 130, 135)), brows="smug"),
    "vautrin":  dict(skin=(240, 200, 168), shirt=(123, 30, 58), inner=(245, 240, 235), pants=(40, 20, 28),
                     hair=(50, 35, 30), hairstyle="bun", badge=("11 000 €", WHITE, (18, 90, 45), (50, 200, 100)),
                     brows="angry"),
    "delcourt": dict(skin=(235, 196, 164), shirt=(59, 63, 69), inner=(245, 245, 245), tie=(212, 160, 23),
                     pants=(30, 30, 34), moustache=True, badge=("520 000 €", (255, 215, 90), (50, 38, 10), (212, 160, 23)),
                     brows="angry"),
}

CW, CH = 700, 1500  # toile d'un personnage
HEAD_C, HEAD_R = (350, 300), 175

def draw_char(name, mouth_open=False, mood=None, blink=False):
    c = CHARS[name]
    im = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    o, lw = OUTLINE, 11
    # jambes
    for x in (255, 395):
        d.rounded_rectangle((x, 1080, x + 70, CH), radius=20, fill=c["pants"], outline=o, width=lw)
    # bras
    for x in (95, 525):
        d.rounded_rectangle((x, 520, x + 80, 1060), radius=36, fill=c["shirt"], outline=o, width=lw)
        d.ellipse((x + 4, 1030, x + 76, 1110), fill=c.get("head", c["skin"]), outline=o, width=lw)
    # torse
    d.rounded_rectangle((150, 470, 550, 1130), radius=70, fill=c["shirt"], outline=o, width=lw)
    if "inner" in c:
        d.polygon([(290, 480), (410, 480), (380, 1120), (320, 1120)], fill=c["inner"], outline=o)
        d.line((290, 480, 330, 1120), fill=o, width=6); d.line((410, 480, 370, 1120), fill=o, width=6)
    if "tie" in c:
        d.polygon([(335, 490), (365, 490), (380, 820), (350, 870), (320, 820)], fill=c["tie"], outline=o)
    for (sx_, sy_, sr_) in c.get("stains", []):  # taches
        d.ellipse((sx_ - sr_, sy_ - sr_, sx_ + sr_, sy_ + sr_), fill=(150, 110, 60))
    if name == "kevin":  # capuche + poche
        d.rounded_rectangle((230, 820, 470, 960), radius=30, outline=(60, 60, 64), width=8)
        d.line((310, 480, 300, 640), fill=WHITE, width=8); d.line((390, 480, 400, 640), fill=WHITE, width=8)
    # cou
    d.rectangle((315, 440, 385, 500), fill=c.get("skin"), outline=o, width=lw)
    if c.get("bow"):
        d.polygon([(350, 505), (285, 470), (285, 545)], fill=c["bow"], outline=o)
        d.polygon([(350, 505), (415, 470), (415, 545)], fill=c["bow"], outline=o)
        d.ellipse((335, 490, 365, 520), fill=c["bow"], outline=o, width=5)
    # cheveux arrière
    hx, hy = HEAD_C
    if c.get("hairstyle") == "bob":
        d.rounded_rectangle((hx - 200, hy - 190, hx + 200, hy + 150), radius=110, fill=c["hair"], outline=o, width=lw)
    if c.get("hairstyle") == "bun":
        d.ellipse((hx - 70, hy - 280, hx + 70, hy - 150), fill=c["hair"], outline=o, width=lw)
    # oreilles + tête
    for ex in (hx - HEAD_R - 10, hx + HEAD_R - 40):
        d.ellipse((ex, hy - 30, ex + 50, hy + 50), fill=c.get("head", c["skin"]), outline=o, width=lw)
    d.ellipse((hx - HEAD_R, hy - HEAD_R, hx + HEAD_R, hy + HEAD_R), fill=c.get("head", c["skin"]), outline=o, width=lw)
    # cheveux avant
    if c.get("hairstyle") == "bob":
        d.chord((hx - HEAD_R, hy - HEAD_R, hx + HEAD_R, hy + HEAD_R - 40), 180, 360, fill=c["hair"], outline=o, width=lw)
    if c.get("hairstyle") == "bun":
        d.chord((hx - HEAD_R, hy - HEAD_R, hx + HEAD_R, hy + 20), 190, 350, fill=c["hair"], outline=o, width=lw)
    if c.get("hairstyle") == "short":
        d.chord((hx - HEAD_R, hy - HEAD_R - 6, hx + HEAD_R, hy + 10), 180, 360, fill=c["hair"], outline=o, width=lw)
    if c.get("tuft"):
        d.polygon([(hx - 10, hy - HEAD_R + 6), (hx + 30, hy - HEAD_R - 70), (hx + 40, hy - HEAD_R + 10)],
                  fill=(60, 120, 170), outline=o)
    if c.get("cap"):
        d.chord((hx - HEAD_R - 5, hy - HEAD_R - 10, hx + HEAD_R + 5, hy + 40), 180, 360, fill=c["cap"], outline=o, width=lw)
        d.rounded_rectangle((hx - HEAD_R - 60, hy - 90, hx - HEAD_R + 60, hy - 55), radius=14, fill=c["cap"], outline=o, width=6)
    # yeux
    mood = mood or c["brows"]
    ey = hy - 10
    for sx in (-1, 1):
        ex = hx + sx * 70
        if blink:
            d.line((ex - 34, ey, ex + 34, ey), fill=o, width=9)
        else:
            d.ellipse((ex - 38, ey - 38, ex + 38, ey + 38), fill=WHITE, outline=o, width=7)
            d.ellipse((ex - 16, ey - 14, ex + 16, ey + 18), fill=(35, 25, 20))
            d.ellipse((ex - 6, ey - 8, ex + 4, ey + 2), fill=WHITE)
        if c.get("glasses"):
            d.ellipse((ex - 58, ey - 58, ex + 58, ey + 58), outline=o, width=9)
        # sourcils
        by = ey - 66
        if mood == "angry":
            d.line((ex - 40 * sx, by - 14, ex + 36 * sx, by + 14), fill=o, width=13)
        elif mood == "worried" or mood == "sad":
            d.line((ex - 36 * sx, by + 12, ex + 36 * sx, by - 10), fill=o, width=11)
        elif mood == "smug":
            d.line((ex - 36, by + (8 if sx < 0 else -6), ex + 36, by + (8 if sx < 0 else -6)), fill=o, width=11)
        else:
            d.arc((ex - 40, by - 16, ex + 40, by + 24), 200, 340, fill=o, width=11)
    if c.get("glasses"):
        d.line((hx - 12, ey, hx + 12, ey), fill=o, width=9)
    # joues momo
    if c.get("hero") and not c.get("beard"):
        for sx in (-1, 1):
            d.ellipse((hx + sx * 110 - 28, hy + 50, hx + sx * 110 + 28, hy + 84), fill=(240, 150, 160))
    # moustache
    my = hy + 85
    if c.get("beard"):  # barbe de trois jours
        d.chord((hx - HEAD_R + 8, hy - HEAD_R + 8, hx + HEAD_R - 8, hy + HEAD_R - 8), 22, 158, fill=c["beard"])
        for _ in range(60):
            bx, by2 = hx + random.randint(-120, 120), hy + random.randint(80, 160)
            d.ellipse((bx - 4, by2 - 4, bx + 4, by2 + 4), fill=(40, 60, 80))
    if c.get("moustache"):
        d.polygon([(hx - 70, my - 6), (hx, my - 22), (hx + 70, my - 6), (hx + 40, my + 4), (hx, my - 6), (hx - 40, my + 4)],
                  fill=(40, 30, 25))
    # bouche
    mouth_y = my + 18
    if mouth_open:
        d.ellipse((hx - 34, mouth_y - 20, hx + 34, mouth_y + 34), fill=(90, 25, 30), outline=o, width=7)
        d.ellipse((hx - 18, mouth_y + 12, hx + 18, mouth_y + 30), fill=(220, 90, 100))
    elif mood == "happy":
        d.chord((hx - 70, mouth_y - 50, hx + 70, mouth_y + 40), 10, 170, fill=(90, 25, 30), outline=o, width=7)
        d.rectangle((hx - 30, mouth_y - 6, hx - 4, mouth_y + 22), fill=WHITE, outline=o, width=4)
        d.rectangle((hx + 4, mouth_y - 6, hx + 30, mouth_y + 22), fill=WHITE, outline=o, width=4)
    elif mood == "sad":
        d.arc((hx - 50, mouth_y, hx + 50, mouth_y + 60), 200, 340, fill=o, width=9)
    elif mood == "smug":
        d.arc((hx - 50, mouth_y - 40, hx + 60, mouth_y + 20), 20, 120, fill=o, width=9)
    else:
        d.line((hx - 36, mouth_y + 4, hx + 36, mouth_y + 4), fill=o, width=9)
    # ombre douce
    sh = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    sh.paste((0, 0, 0, 110), mask=im.split()[3])
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    out = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    out.alpha_composite(sh, (10, 18)); out.alpha_composite(im)
    return out

_char_cache = {}
def char_sprite(name, mouth, mood, blink, scale):
    key = (name, mouth, mood, blink, round(scale, 3))
    if key not in _char_cache:
        base_key = (name, mouth, mood, blink)
        if base_key not in _char_cache:
            _char_cache[base_key] = draw_char(name, mouth, mood, blink)
        b = _char_cache[base_key]
        _char_cache[key] = b.resize((int(CW * scale), int(CH * scale)), Image.BILINEAR)
    return _char_cache[key]

# ---------------------------------------------------------------- incrustations
def card(lines, w=820, bg=(250, 250, 248), border=(40, 40, 42), rot=0):
    hs = [l[0].height for l in lines]
    h = sum(hs) + 40 * (len(lines) + 1)
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, w + 20, h + 20), radius=18, fill=bg, outline=border, width=14)
    y = 60
    for t, _ in lines:
        im.alpha_composite(t, (20 + (w - t.width) // 2, y)); y += t.height + 40
    return im.rotate(rot, expand=True, resample=Image.BICUBIC) if rot else im

def overlay_img(kind):
    if kind == "title":
        a = pill("L'ALTERNANT", 40, WHITE, (190, 30, 35), (190, 30, 35), radius=8)
        b = text_img("ÉPISODE 1", 120, WHITE, stroke=6)
        im = Image.new("RGBA", (max(a.width, b.width), a.height + b.height + 10), (0, 0, 0, 0))
        im.alpha_composite(a, ((im.width - a.width) // 2, 0)); im.alpha_composite(b, ((im.width - b.width) // 2, a.height + 10))
        return im, 1300
    if kind == "error":
        return card([(text_img("⚠ RELIEUSE", 70, (40, 40, 40)), 0), (text_img("EN PANNE", 110, (200, 30, 30)), 0)],
                    w=700, bg=(225, 235, 225)), 420
    if kind == "notebook":
        return card([(text_img("MES IDÉES", 60, (40, 60, 140)), 0),
                     (text_img("Appli qui rappelle", 64, (40, 40, 40), squeeze=0.75), 0),
                     (text_img("d'arroser les plantes", 64, (40, 40, 40), squeeze=0.75), 0)],
                    w=760, bg=(250, 246, 220), border=(120, 100, 60), rot=-4), 380
    if kind == "box":
        im = Image.new("RGBA", (360, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((10, 10, 350, 410), radius=16, fill=(180, 25, 30), outline=OUTLINE, width=12)
        d.rectangle((90, 70, 270, 92), fill=OUTLINE)
        t = text_img("IDÉES", 64, WHITE); im.alpha_composite(t, ((360 - t.width) // 2, 170))
        return im, 1250
    if kind == "sale":
        return card([(text_img("✓ VENTE CONCLUE", 70, (30, 140, 60)), 0),
                     (text_img("APPLICATION « ARROSE-MOI »", 50, (50, 50, 50)), 0),
                     (text_img("IDÉE DE : MOMO (ALTERNANT)", 46, (190, 30, 35)), 0),
                     (text_img("4 500 000 €", 140, (20, 20, 20)), 0)], w=880), 420
    if kind == "contract":
        return card([(text_img("CONTRAT D'ALTERNANCE", 66, (30, 30, 30)), 0),
                     (text_img("Article 12", 50, (110, 110, 110)), 0),
                     (text_img("TOUTE IDÉE APPARTIENT", 56, (190, 30, 35)), 0),
                     (text_img("À L'ENTREPRISE · À VIE", 56, (190, 30, 35)), 0),
                     (text_img("signé : Momo", 46, (40, 70, 160)), 0)], w=840, rot=3), 330
    if kind == "postit":
        return card([(text_img("MERCI POUR", 80, (40, 40, 40)), 0), (text_img("LE CAFÉ.", 80, (40, 40, 40)), 0),
                     (text_img("JE REVIENS. – M.", 70, (40, 60, 140)), 0)],
                    w=640, bg=(255, 236, 110), border=(200, 170, 40), rot=-6), 420
    if kind == "letter":
        return card([(text_img("✉ LETTRE RECOMMANDÉE", 60, (30, 30, 30)), 0),
                     (text_img("À l'attention de M. Delcourt", 46, (90, 90, 90)), 0)], w=820, rot=-2), 300
    if kind == "subscribe":
        return pill("S'ABONNER", 64, WHITE, (230, 50, 70), (230, 50, 70)), 1320
    return None, 0

# ---------------------------------------------------------------- scénario
# voice : numéro de fichier voix/NN_*.mp3 ; speaker : personnage qui parle (bouche animée)
SCENES = [
    dict(bg="openspace", chars=["momo"], overlay="title", cap="*TON* SALAIRE… TU LE CONNAIS.", voice=1),
    dict(bg="openspace", chars=["momo"], cap="*MOMO*, LUI, GAGNE 0 €.", voice=2, dur=2.3),
    dict(bg="boss", chars=["delcourt"], cap="ET SON PATRON EST RICHE… *GRÂCE À LUI*.", dur=2.9),
    dict(bg="parvis", chars=["kevin", "momo", "sandrine"], cap="MOMO ARRIVE *LE PREMIER*. COMME CHAQUE MATIN.", voice=3),
    dict(bg="parvis", chars=["momo"], cap="BELLE JOURNÉE *POUR* TRAVAILLER !", voice=4, speaker="momo"),
    dict(bg="openspace", chars=["sandrine", "momo", "kevin"], cap="ICI, ON NE *PARLE* PAS AUX ALTERNANTS.", voice=5),
    dict(bg="openspace", chars=["kevin"], cap="IL EST *PAYÉ* À SOURIRE, LUI ?", voice=6, speaker="kevin"),
    dict(bg="openspace", chars=["vautrin"], cap="*MOMO* ! TOUT RELIÉ, CLASSÉ, POUR DANS *15 MINUTES*.", voice=7, speaker="vautrin"),
    dict(bg="openspace", chars=["momo"], cap="AVEC *PLAISIR*, C'EST LARGEMENT ASSEZ !", voice=8, speaker="momo"),
    dict(bg="repro", chars=[], overlay="error", cap="LA RELIEUSE TOMBE EN *PANNE* À LA PREMIÈRE PAGE.", voice=9),
    dict(bg="repro", chars=["momo"], cap="ALORS MOMO RELIE TOUT… *À LA MAIN*.", fast=True),
    dict(bg="repro", chars=["sandrine"], cap="POURQUOI TU *RESTES* ICI, MOMO ?", voice=10, speaker="sandrine"),
    dict(bg="repro", chars=["momo"], cap="PARCE QU'*UN JOUR*, JE SERAI EMBAUCHÉ.", voice=11, speaker="momo"),
    dict(bg="kitchen", chars=["momo"], cap="À MIDI PILE, IL CONNAÎT LE CAFÉ *DE CHACUN*.", voice=12),
    dict(bg="kitchen", chars=["momo"], cap="KEVIN : SANS SUCRE, *AVEC* MOUSSE !", voice=13, speaker="momo"),
    dict(bg="kitchen", chars=["kevin"], cap="ET TOI, TU *BOIS* QUOI ?", voice=14, speaker="kevin"),
    dict(bg="kitchen", chars=["momo"], cap="L'EAU DU *ROBINET* !", voice=15, speaker="momo"),
    dict(bg="night", chars=["momo"], cap="LE SOIR, MOMO NE *RENTRE* PAS CHEZ LUI.", voice=16, dur=2.6),
    dict(bg="night", chars=[], overlay="notebook", cap="IL NOTE SES *IDÉES*. MÊME LES PLUS BÊTES.", dur=2.8),
    dict(bg="night", chars=["momo"], mood="worried", cap="BON… C'EST SÛREMENT *NUL*.", voice=17, speaker="momo"),
    dict(bg="parvis", chars=["momo"], overlay="box", cap="IL LA GLISSE QUAND MÊME *DANS LA BOÎTE*.", voice=18),
    dict(bg="boss", chars=["momo", "delcourt"], cap="VENDUE ? À *COMBIEN* ?", voice=19, speaker="delcourt"),
    dict(bg="boss", chars=[], overlay="sale", cap="L'IDÉE DE MOMO VIENT D'ÊTRE VENDUE *4,5 MILLIONS*.", voice=20),
    dict(bg="boss", chars=["momo"], cap="MONSIEUR… C'EST *MON* IDÉE !", voice=21, speaker="momo"),
    dict(bg="boss", chars=["delcourt"], cap="TU N'AS PAS *LU* TON CONTRAT ?", voice=22, speaker="delcourt"),
    dict(bg="boss", chars=[], overlay="contract", cap="ARTICLE 12… TOUTE IDÉE APPARTIENT À L'ENTREPRISE… *À VIE*.", voice=23),
    dict(bg="boss", chars=["momo"], mood="sad", cap="J'AI SIGNÉ ÇA… *SANS LIRE*.", voice=24, speaker="momo"),
    dict(bg="openspace", chars=[], overlay="postit", cap="LE LENDEMAIN, MOMO *DISPARAÎT*. MERCI POUR LE CAFÉ, *JE REVIENS*.", voice=25),
    dict(bg="boss", chars=["delcourt"], overlay="letter", cap="ET CE MATIN-LÀ, UNE LETTRE ARRIVE… *À SON PATRON*.", voice=26),
    dict(bg="parvis", chars=["momo"], overlay="subscribe", cap="ABONNE-TOI *POUR LA SUITE*.", voice=27, speaker="momo"),
]

def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", path],
                       capture_output=True, text=True)
    return float(json.loads(r.stdout)["format"]["duration"])

def voice_file(n):
    hits = sorted(glob.glob(os.path.join(VOIX, f"{n:02d}_*.mp3")))
    return hits[0] if hits else None

def plan():
    t = 0.0
    for s in SCENES:
        words = [w for w in s["cap"].replace("*", "").split()]
        s["vfile"] = voice_file(s["voice"]) if s.get("voice") else None
        auto = max(1.6, 0.36 * len(words) + 0.6)
        if s["vfile"]:
            vd = probe(s["vfile"])
            s["vdur"] = vd
            auto = vd + 0.3
        s["dur"] = s.get("dur") or auto
        if s["vfile"] and s["dur"] < s["vdur"]:
            s["vdur_overflow"] = True  # la voix déborde sur la scène suivante (voulu pour 2/3)
        s["start"] = t
        t += s["dur"]
        # sous-titres par paquets de 2-3 mots
        raw = s["cap"].split()
        chunks, cur = [], []
        for w in raw:
            cur.append(w)
            if len(cur) == 3 or (len(cur) == 2 and len(" ".join(cur)) > 16) or w.endswith((".", "!", "?", "…", ",")):
                chunks.append(cur); cur = []
        if cur: chunks.append(cur)
        s["chunks"] = chunks
    return t

# ---------------------------------------------------------------- rendu image
_bg_cache = {}
def get_bg(name):
    if name not in _bg_cache:
        _bg_cache[name] = blur_bg(BG_FUNCS[name], hash(name) % 1000)
    return _bg_cache[name]

def caption_img(words):
    parts = []
    for w in words:
        hl = "*" in w
        parts.append(text_img(w.replace("*", ""), 92, YELLOW if hl else WHITE, stroke=7))
    gap = 22
    width = sum(p.width for p in parts) + gap * (len(parts) - 1)
    hgt = max(p.height for p in parts)
    im = Image.new("RGBA", (width, hgt), (0, 0, 0, 0))
    x = 0
    for p in parts:
        im.alpha_composite(p, (x, hgt - p.height)); x += p.width + gap
    if im.width > W - 80:
        k = (W - 80) / im.width
        im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    return im

_cap_cache, _ov_cache = {}, {}
BANNER = None
BANNER_VAL = [None]
BANNER_TEXT = "SALAIRE DE MOMO "

BADGE_STYLES = {
    "red": ((255, 90, 80), (60, 12, 12), (200, 40, 30)),
    "grey": (WHITE, (45, 45, 48), (130, 130, 135)),
    "green": (WHITE, (18, 90, 45), (50, 200, 100)),
    "gold": ((255, 215, 90), (50, 38, 10), (212, 160, 23)),
}
def fmt_eur(v):
    return f"{int(round(v)):,}".replace(",", " ") + " €"
def badge_for(s, name, lt):
    ov = s.get("badges", {}).get(name)
    if ov is None:
        return CHARS[name]["badge"]
    a, b = ov["a"], ov.get("b", ov["a"])
    t0, t1 = ov.get("t0", 0.0), ov.get("t1", 0.0)
    k = 1.0 if t1 <= t0 else min(1.0, max(0.0, (lt - t0) / (t1 - t0)))
    k = 1 - (1 - k) ** 2
    v = a + (b - a) * k
    st = ov.get("style") or ("red" if v < 1 else "grey" if v < 5000 else "green" if v < 100000 else "gold")
    return (fmt_eur(v),) + BADGE_STYLES[st]

def render_frame(s, lt, gt):
    global BANNER
    p = lt / s["dur"]
    # fond avec zoom lent
    bg = get_bg(s["bg"])
    z = 1.0 + 0.06 * p
    cw, ch = int(W / z), int(H / z)
    frame = bg.crop(((W - cw) // 2, (H - ch) // 2, (W - cw) // 2 + cw, (H - ch) // 2 + ch)).resize((W, H), Image.BILINEAR).convert("RGBA")
    # pop-in sur les 0.15 premières secondes
    pop = min(1.0, lt / 0.15)
    chars = s["chars"]
    speaking = s.get("speaker")
    talk = speaking and lt < s.get("vdur", s["dur"] - 0.3)
    n = len(chars)
    for i, name in enumerate(chars):
        if n == 1:
            scale = 1.12 + 0.03 * p; cx = W / 2; top = 430
        else:
            scale = {2: 0.64, 3: 0.55}.get(n, 0.46)
            cx = W * (i + 1) / (n + 1); top = {2: 560, 3: 700}.get(n, 820)
        breathe = 1 + 0.012 * math.sin(gt * 3 + i)
        sc = scale * (0.92 + 0.08 * pop) * breathe
        mouth = bool(talk and name == speaking and int(gt * 9) % 2 == 0)
        blink = (int(gt * 10) + i * 7) % 38 == 0
        mood = s.get("mood") if CHARS[name].get("hero") else None
        sp = char_sprite(name, mouth, mood, blink, round(sc, 2))
        if s.get("fast") and CHARS[name].get("hero"):
            cx += 18 * math.sin(gt * 40)
        x = int(cx - sp.width / 2); y = int(top - (HEAD_C[1] - HEAD_R) * sc)
        frame.alpha_composite(sp, (x, y))
        # pastille salaire au-dessus de la tête
        lbl, fg, bgc, border = badge_for(s, name, lt)
        bsize = 58 if n == 1 else (40 if n <= 3 else 32)
        b = _ov_cache.setdefault(("badge", lbl, fg, bsize), pill(lbl, bsize, fg, bgc, border))
        frame.alpha_composite(b, (int(cx - b.width / 2), int(y + (HEAD_C[1] - HEAD_R - 40) * sc - b.height)))
    # incrustation
    if s.get("overlay"):
        ov = s["overlay"]
        if ov not in _ov_cache:
            _ov_cache[ov] = overlay_img(ov)
        im, oy = _ov_cache[ov]
        k = min(1.0, lt / 0.25)
        k = 1 - (1 - k) ** 3
        sc = 0.6 + 0.4 * k
        if ov == "subscribe" and lt > s["dur"] * 0.55:
            im = _ov_cache.setdefault("subscribed", (pill("ABONNÉ ✓", 64, WHITE, (70, 70, 74), (70, 70, 74)), 1320))[0]
        im2 = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BILINEAR)
        ox = (W - im2.width) // 2 if ov != "box" else 640
        frame.alpha_composite(im2, (ox, int(oy + (im.height - im2.height) / 2)))
    # bandeau fixe
    bval = s.get("banner", "0 €")
    if BANNER is None or BANNER_VAL[0] != bval:
        BANNER_VAL[0] = bval
        a = text_img(BANNER_TEXT, 44, WHITE)
        b = text_img(bval, 44, (255, 70, 60) if (bval.startswith("0 ") or s.get("banner_red")) else (70, 220, 120))
        BANNER = Image.new("RGBA", (a.width + b.width + 70, max(a.height, b.height) + 34), (0, 0, 0, 0))
        d = ImageDraw.Draw(BANNER)
        d.rounded_rectangle((0, 0, BANNER.width - 1, BANNER.height - 1), radius=BANNER.height // 2,
                            fill=(15, 15, 17, 235), outline=(212, 160, 23), width=4)
        BANNER.alpha_composite(a, (35, 17)); BANNER.alpha_composite(b, (35 + a.width, 17))
    if s.get("overlay") not in ("sale", "contract", "endcard"):
        frame.alpha_composite(BANNER, ((W - BANNER.width) // 2, 150))
    # sous-titres
    if s.get("timed"):
        cur = [w for t, w in s["timed"] if t <= lt + 1e-6]
        words = (cur[-1] if cur else s["timed"][0][1]).split()
        if not words:
            return frame.convert("RGB")
        key = " ".join(words)
        if key not in _cap_cache:
            _cap_cache[key] = caption_img(words)
        cap = _cap_cache[key]
        cy = 1020 if not s.get("overlay") in ("sale", "contract", "postit", "error", "notebook", "endcard", "screen", "idea", "dcontract", "dcontract14", "project") else 1500
        frame.alpha_composite(cap, ((W - cap.width) // 2, cy))
        return frame.convert("RGB")
    chunks = s["chunks"]
    span = s.get("vdur", s["dur"]) if s.get("vfile") else s["dur"]
    span = min(span, s["dur"])
    total_chars = sum(len(" ".join(c)) for c in chunks)
    acc, idx = 0, len(chunks) - 1
    for j, c in enumerate(chunks):
        acc += len(" ".join(c))
        if lt < span * acc / total_chars:
            idx = j; break
    key = " ".join(chunks[idx])
    if key not in _cap_cache:
        _cap_cache[key] = caption_img(chunks[idx])
    cap = _cap_cache[key]
    cy = 1020 if not s.get("overlay") in ("sale", "contract", "postit", "error", "notebook") else 1450
    frame.alpha_composite(cap, ((W - cap.width) // 2, cy))
    return frame.convert("RGB")

# ---------------------------------------------------------------- audio
def build_audio(total, path):
    inputs, filters, labels = [], [], []
    k = 0
    for s in SCENES:
        if s.get("vfile"):
            inputs += ["-i", s["vfile"]]
            ms = int(s["start"] * 1000)
            filters.append(f"[{k}:a]aresample=44100,adelay={ms}|{ms},volume=1.6[v{k}]")
            labels.append(f"[v{k}]"); k += 1
    # nappe musicale tendue (synthèse) + whoosh à chaque changement de plan
    music = (f"aevalsrc='0.05*sin(2*PI*55*t)*(0.6+0.4*sin(2*PI*0.25*t))+0.03*sin(2*PI*82.4*t)"
             f"+0.02*sin(2*PI*110*t+sin(2*PI*0.5*t))|0.05*sin(2*PI*55*t)*(0.6+0.4*sin(2*PI*0.25*t))"
             f"+0.03*sin(2*PI*82.4*t)+0.02*sin(2*PI*110.5*t)':s=44100:d={total:.2f}[mus]")
    filters.append(music); labels.append("[mus]")
    cuts = [s["start"] for s in SCENES[1:]]
    whoosh = ("anoisesrc=d=0.25:c=pink:a=0.25:r=44100,afade=t=in:d=0.08,afade=t=out:st=0.08:d=0.17,"
              "highpass=f=900,aformat=channel_layouts=stereo[wn];[wn]asplit=" + str(len(cuts)) +
              "".join(f"[w{i}]" for i in range(len(cuts))))
    filters.append(whoosh)
    for i, c in enumerate(cuts):
        ms = int(c * 1000) - 80
        filters.append(f"[w{i}]adelay={max(0, ms)}|{max(0, ms)}[wd{i}]"); labels.append(f"[wd{i}]")
    filters.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0,alimiter=limit=0.9,atrim=0:{total:.2f}[out]")
    cmd = ["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", ";".join(filters),
                                                      "-map", "[out]", "-c:a", "pcm_s16le", path]
    subprocess.run(cmd, check=True)

def main():
    total = plan()
    nframes = int(total * FPS)
    print(f"Durée : {total:.1f} s, {nframes} images ; voix présentes : "
          f"{sum(1 for s in SCENES if s.get('vfile'))}/{sum(1 for s in SCENES if s.get('voice'))}")
    tmp = os.environ.get("TMPDIR", "/tmp")
    wav = os.path.join(tmp, "momo_audio.wav")
    build_audio(total, wav)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT],
                          stdin=subprocess.PIPE)
    si = 0
    for f in range(nframes):
        gt = f / FPS
        while si + 1 < len(SCENES) and gt >= SCENES[si + 1]["start"]:
            si += 1
        s = SCENES[si]
        ff.stdin.write(render_frame(s, gt - s["start"], gt).tobytes())
        if f % 300 == 0:
            print(f"  {f}/{nframes}", flush=True)
    ff.stdin.close(); ff.wait()
    print("OK ->", OUT)

if __name__ == "__main__":
    main()
