#!/usr/bin/env python3
"""
Prépare une image générée (fond blanc) pour l'animation :
  1. retire le fond blanc connecté aux bords (le blanc INTÉRIEUR — yeux, ventre — est conservé),
  2. adoucit le contour,
  3. recadre au plus juste (+ marge),
  4. enregistre un PNG transparent.

Usage :
    python3 tools/prep_image.py generated_images/<slug>/IMG_01.png [-o projects/<slug>/layers/oggy_01.png]
    python3 tools/prep_image.py generated_images/<slug>/*.png --outdir projects/<slug>/layers
Options : --tol 28 (tolérance du blanc), --pad 12, --keep-shadow (garde l'ombre grise au sol)
"""
import argparse, os
from collections import deque
from PIL import Image, ImageFilter


def remove_bg(im, tol=28, keep_shadow=False, holes=True):
    im = im.convert("RGBA")
    w, h = im.size
    px = im.load()
    thr = 255 - tol

    def is_bg(p):
        r, g, b, a = p
        if a < 10:
            return True
        if r >= thr and g >= thr and b >= thr:
            return True
        if not keep_shadow:  # ombre portée grise très claire et neutre
            m = max(r, g, b)
            return m >= 200 and m - min(r, g, b) < 12
        return False

    seen = bytearray(w * h)
    q = deque()
    for x in range(w):
        q.append((x, 0)); q.append((x, h - 1))
    for y in range(h):
        q.append((0, y)); q.append((w - 1, y))
    mask = Image.new("L", (w, h), 255)
    mp = mask.load()
    while q:
        x, y = q.popleft()
        i = y * w + x
        if seen[i]:
            continue
        seen[i] = 1
        if not is_bg(px[x, y]):
            continue
        mp[x, y] = 0
        if x > 0: q.append((x - 1, y))
        if x < w - 1: q.append((x + 1, y))
        if y > 0: q.append((x, y - 1))
        if y < h - 1: q.append((x, y + 1))
    # Trous fermés (ex. blanc entre les jambes) : composantes blanches non reliées au bord,
    # dont le centre est dans la moitié basse du sujet. Les yeux/dents (en haut) sont conservés.
    if holes:
        ys = [y for y in range(h) if any(mp[x, y] for x in range(0, w, 4))]
        top, bot = (min(ys), max(ys)) if ys else (0, h)
        limit = top + (bot - top) * 0.55
        for sy in range(h):
            for sx in range(w):
                i = sy * w + sx
                if seen[i] or not is_bg(px[sx, sy]):
                    continue
                comp, q2 = [], deque([(sx, sy)])
                seen[i] = 1
                while q2:
                    x, y = q2.popleft()
                    comp.append((x, y))
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < w and 0 <= ny < h:
                            j = ny * w + nx
                            if not seen[j] and is_bg(px[nx, ny]):
                                seen[j] = 1
                                q2.append((nx, ny))
                cy = sum(c[1] for c in comp) / len(comp)
                if cy > limit and len(comp) > 30:
                    for x, y in comp:
                        mp[x, y] = 0
    mask = mask.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    im.putalpha(mask)
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs", nargs="+")
    ap.add_argument("-o", "--out")
    ap.add_argument("--outdir")
    ap.add_argument("--tol", type=int, default=28)
    ap.add_argument("--pad", type=int, default=12)
    ap.add_argument("--keep-shadow", action="store_true")
    ap.add_argument("--no-holes", action="store_true", help="ne pas retirer les trous blancs fermés")
    a = ap.parse_args()
    for src in a.inputs:
        im = remove_bg(Image.open(src), a.tol, a.keep_shadow, not a.no_holes)
        bbox = im.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox()
        if bbox:
            l, t, r, b = bbox
            im = im.crop((max(0, l - a.pad), max(0, t - a.pad), min(im.width, r + a.pad), min(im.height, b + a.pad)))
        out = a.out if (a.out and len(a.inputs) == 1) else os.path.join(
            a.outdir or os.path.dirname(src), os.path.splitext(os.path.basename(src))[0] + "_cut.png")
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        im.save(out)
        print(f"{src} -> {out}  {im.size}")


if __name__ == "__main__":
    main()
