#!/usr/bin/env python3
"""
Crée des cartes provisoires pour chaque image manquante référencée par edit.json,
afin de rendre une ANIMATIQUE (timing + textes + chiffres) avant d'avoir les vraies images.

Usage : python3 tools/placeholders.py projects/<slug>/edit.json
Les cartes sont écrites aux chemins attendus, avec le suffixe ".placeholder" mémorisé
dans projects/<slug>/layers/PLACEHOLDERS.txt pour pouvoir les retrouver/supprimer.
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(ROOT, "assets/fonts/montserrat-latin-700-normal.woff")


def main():
    ep = sys.argv[1]
    pdir = os.path.dirname(os.path.abspath(ep))
    edit = json.load(open(ep, encoding="utf-8"))
    titles = {}
    plan = os.path.join(pdir, "image_plan.json")
    if os.path.exists(plan):
        for g in json.load(open(plan, encoding="utf-8"))["groups"]:
            for im in g["images"]:
                titles[im["id"]] = im["title_fr"]
    made = []
    for sc in edit["scenes"]:
        for L in sc.get("layers", []):
            if L.get("type", "image") != "image":
                continue
            p = L["src"] if os.path.isabs(L["src"]) else os.path.join(pdir, L["src"])
            if os.path.exists(p):
                continue
            os.makedirs(os.path.dirname(p), exist_ok=True)
            key = os.path.splitext(os.path.basename(p))[0]
            img_id = key.split("_")[0]
            w, h = 700, 900
            im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            d.rounded_rectangle([6, 6, w - 6, h - 6], 40, fill=(245, 245, 245, 255), outline=(17, 17, 17, 255), width=8)
            f1, f2 = ImageFont.truetype(F, 90), ImageFont.truetype(F, 44)
            d.text((w / 2, 200), img_id, font=f1, fill=(17, 17, 17), anchor="mm")
            words, line, y = titles.get(img_id, key).split(), "", 380
            for wd in words:
                if f2.getlength(line + " " + wd) > w - 80:
                    d.text((w / 2, y), line.strip(), font=f2, fill=(80, 80, 80), anchor="mm"); y += 60; line = ""
                line += " " + wd
            d.text((w / 2, y), line.strip(), font=f2, fill=(80, 80, 80), anchor="mm")
            im.save(p)
            made.append(os.path.relpath(p, pdir))
    if made:
        with open(os.path.join(pdir, "layers", "PLACEHOLDERS.txt"), "a", encoding="utf-8") as f:
            f.write("\n".join(made) + "\n")
    print(f"{len(made)} cartes provisoires créées")


if __name__ == "__main__":
    main()
