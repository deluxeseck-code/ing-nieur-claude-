"""Images-tests du format « MR SECK — Le compteur » (feuilleton à suspense).

Formes simples dessinées par code (aucun générateur d'images, décision D-001).
Usage : python3 style_cliffhanger.py SORTIE.png
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import render_S01E01 as R
from PIL import Image, ImageDraw

W, H, INK, font = R.W, R.H, R.INK, R.font
GOLD = (255, 209, 102)

def header(d, who, amount, col=GOLD):
    f = font(26); txt1 = f"COMPTE DE {who} "; w1 = d.textlength(txt1, font=f); w2 = d.textlength(amount, font=f)
    x0 = (W - w1 - w2) / 2 - 18
    d.rounded_rectangle([x0, 40, x0 + w1 + w2 + 36, 86], 22, fill=(20, 20, 28), outline=GOLD, width=3)
    d.text((x0 + 18, 48), txt1, font=f, fill=(245, 245, 245)); d.text((x0 + 18 + w1, 48), amount, font=f, fill=col)

def badge(d, x, y, txt, col=GOLD, size=30):
    f = font(size); w = d.textlength(txt, font=f)
    d.rounded_rectangle([x - w / 2 - 18, y - 26, x + w / 2 + 18, y + 26], 26, fill=(20, 20, 28), outline=col, width=3)
    d.text((x, y), txt, font=f, fill=col, anchor="mm")

def victor(d, x, y):
    d.rounded_rectangle([x - 58, y + 60, x + 58, y + 240], 30, fill=(40, 40, 48), outline=INK, width=4)
    d.polygon([(x - 20, y + 64), (x + 20, y + 64), (x, y + 130)], fill=(240, 240, 240))
    d.ellipse([x - 68, y - 70, x + 68, y + 70], fill=(242, 242, 242), outline=INK, width=4)
    d.rectangle([x - 50, y - 18, x - 4, y + 2], fill=INK); d.rectangle([x + 4, y - 18, x + 50, y + 2], fill=INK)
    d.line([(x - 4, y - 10), (x + 4, y - 10)], fill=INK, width=4)
    d.arc([x - 22, y + 22, x + 26, y + 46], 10, 170, fill=INK, width=4)
    d.ellipse([x + 46, y + 200, x + 74, y + 228], fill=GOLD, outline=INK, width=3)  # montre en or

def caption(d, words, hi):
    f = font(58); txt = " ".join(words); w = d.textlength(txt + " ", font=f); x = (W - w) / 2
    for i, wd in enumerate(words):
        d.text((x, 1130), wd, font=f, fill=GOLD if i == hi else (255, 255, 255), stroke_width=7, stroke_fill=INK)
        x += d.textlength(wd + " ", font=f)

def frame1():
    im = R.ROOM.copy(); d = ImageDraw.Draw(im)
    header(d, "TONTON MAX", "10 000 €")
    f = font(30); t = "ÉPISODE 1 · LE DÎNER"; tw = d.textlength(t, font=f)
    d.rectangle([(W - tw) / 2 - 14, 100, (W + tw) / 2 + 14, 144], fill=(214, 40, 40)); d.text((W / 2, 122), t, font=f, fill=(255, 255, 255), anchor="mm")
    R.person(d, 220, 720, "max", True, 0, "fork"); victor(d, 500, 720); R.table(d)
    badge(d, 220, 600, "10 000 €"); badge(d, 500, 600, "??? €", (200, 200, 210))
    caption(d, ["20 %", "PAR", "MOIS"], 0)
    return im

def frame2():
    im = R.ROOM.copy(); im = Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), 0.45); d = ImageDraw.Draw(im)
    header(d, "TONTON MAX", "2 000 €")
    d.rectangle([90, 300, 630, 860], fill=(246, 243, 234), outline=INK, width=4)
    d.rectangle([90, 300, 630, 360], fill=(36, 52, 92)); d.text((360, 330), "RELEVÉ · VIREMENT REÇU", font=font(28), fill=(255, 255, 255), anchor="mm")
    rows = [("MONTANT", "+ 2 000 €", (30, 120, 60)), ("LIBELLÉ", "« Intérêts du mois »", INK), ("ÉMETTEUR", "KARIM", (200, 30, 30))]
    y = 400
    for k, v, c in rows:
        d.text((120, y), k, font=font(22), fill=(110, 110, 120)); d.text((120, y + 30), v, font=font(40), fill=c); y += 130
    d.ellipse([96, 672, 350, 752], outline=(200, 30, 30), width=6)
    caption(d, ["IL", "VIENT", "DE", "KARIM"], 3)
    return im

def frame3():
    im = R.FINAL.copy(); d = ImageDraw.Draw(im)
    header(d, "TONTON MAX", "2 000 €")
    badge(d, 470, 560, "− 1 500 € ?", (255, 110, 110), 26)
    R.person(d, 360, 640, "max", False, 0, "phone")
    d.rounded_rectangle([110, 300, 610, 420], 18, fill=(250, 250, 250), outline=INK, width=4)
    d.text((360, 335), "RETRAIT BLOQUÉ", font=font(34), fill=(200, 30, 30), anchor="mm")
    d.text((360, 385), "Frais de déblocage : 1 500 €", font=font(26), fill=INK, anchor="mm")
    caption(d, ["VA-T-IL", "PAYER", "?"], 1)
    d.rounded_rectangle([200, 1010, 520, 1066], 28, fill=(214, 40, 40)); d.text((360, 1038), "SUITE À 12 H", font=font(30), fill=(255, 255, 255), anchor="mm")
    return im

if __name__ == "__main__":
    frames = [frame1(), frame2(), frame3()]
    sheet = Image.new("RGB", (W * 3 + 40, H + 20), (12, 12, 16))
    for i, f in enumerate(frames): sheet.paste(f, (10 + i * (W + 10), 10))
    sheet.save(sys.argv[1])
