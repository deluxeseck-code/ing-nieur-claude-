#!/usr/bin/env python3
"""
Découpe une planche (turnaround, expressions) en poses individuelles détourées,
en détectant chaque personnage (et non avec une grille fixe : les antennes ou
les queues qui débordent d'une case restent attachées au bon personnage).

Usage :
    python3 tools/split_sheet.py assets/character_refs/joey_expressions.png \
        --names sur_de_lui,complote,fier,faux_gentil,panique,fou_rire \
        --prefix joey --outdir assets/character_refs/poses/cut
Ordre de sortie : lecture (rangées de haut en bas, puis gauche → droite).
Les petits éléments séparés (gouttes, traits de mouvement) sont rattachés au personnage le plus proche.
"""
import argparse, os, sys
from collections import deque
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prep_image import remove_bg


def components(alpha, thr=20, step=2):
    w, h = alpha.size
    a = alpha.load()
    seen = set()
    comps = []
    for y in range(0, h, step):
        for x in range(0, w, step):
            if (x, y) in seen or a[x, y] <= thr:
                continue
            q, box, n = deque([(x, y)]), [x, y, x, y], 0
            seen.add((x, y))
            while q:
                cx, cy = q.popleft()
                n += 1
                box = [min(box[0], cx), min(box[1], cy), max(box[2], cx), max(box[3], cy)]
                for nx, ny in ((cx - step, cy), (cx + step, cy), (cx, cy - step), (cx, cy + step)):
                    if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in seen and a[nx, ny] > thr:
                        seen.add((nx, ny))
                        q.append((nx, ny))
            comps.append({"box": box, "n": n})
    return comps


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sheet")
    ap.add_argument("--names", required=True)
    ap.add_argument("--prefix", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--pad", type=int, default=12)
    a = ap.parse_args()
    names = a.names.split(",")
    im = remove_bg(Image.open(a.sheet))
    comps = components(im.getchannel("A"))
    comps.sort(key=lambda c: -c["n"])
    big, small = comps[:len(names)], comps[len(names):]
    if len(big) < len(names):
        sys.exit(f"Seulement {len(big)} personnages détectés pour {len(names)} noms")
    for s in small:  # rattache gouttes / traits au personnage le plus proche
        sx, sy = (s["box"][0] + s["box"][2]) / 2, (s["box"][1] + s["box"][3]) / 2

        def dist(b):
            bx = max(b["box"][0] - sx, 0, sx - b["box"][2])
            by = max(b["box"][1] - sy, 0, sy - b["box"][3])
            return bx * bx + by * by
        t = min(big, key=dist)
        if dist(t) < 120 ** 2:
            t["box"] = [min(t["box"][0], s["box"][0]), min(t["box"][1], s["box"][1]),
                        max(t["box"][2], s["box"][2]), max(t["box"][3], s["box"][3])]
    # ordre de lecture : rangées (par centre vertical), puis x
    big.sort(key=lambda c: (c["box"][1] + c["box"][3]) / 2)
    rows, cur = [], [big[0]]
    for c in big[1:]:
        prev = cur[-1]
        if (c["box"][1] + c["box"][3]) / 2 - (prev["box"][1] + prev["box"][3]) / 2 < 0.35 * (prev["box"][3] - prev["box"][1]):
            cur.append(c)
        else:
            rows.append(cur)
            cur = [c]
    rows.append(cur)
    ordered = [c for r in rows for c in sorted(r, key=lambda c: c["box"][0])]
    os.makedirs(a.outdir, exist_ok=True)
    others = ordered
    for i, (c, n) in enumerate(zip(ordered, names), 1):
        l, t, r, b = c["box"]
        crop = im.crop((max(0, l - a.pad), max(0, t - a.pad), min(im.width, r + a.pad + 2), min(im.height, b + a.pad + 2))).copy()
        # efface ce qui appartient aux autres personnages dans le rectangle
        px = crop.load()
        ox, oy = max(0, l - a.pad), max(0, t - a.pad)
        for o in others:
            if o is c:
                continue
            ol, ot, orr, ob = o["box"]
            for y in range(max(ot, oy), min(ob + 3, oy + crop.height)):
                for x in range(max(ol, ox), min(orr + 3, ox + crop.width)):
                    if not (l <= x <= r and t <= y <= b):
                        px[x - ox, y - oy] = (0, 0, 0, 0)
        crop = remove_bg(crop)  # trous blancs (entre les jambes) évalués sur CETTE pose
        out = os.path.join(a.outdir, f"{a.prefix}_{i:02d}_{n}_cut.png")
        crop.save(out)
        print(out, crop.size)


if __name__ == "__main__":
    main()
