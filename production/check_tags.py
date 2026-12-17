"""Contrôle des étiquettes d'une vidéo « maison » (world_camera), sans rendu ni IA.

Pendant chaque repos de caméra (entre deux trajets), le contrôle dessine le décor toutes les `pas` secondes, repère
chaque étiquette dessinée (tag, slam_text, bubble, stamp), la place à l'écran avec le cadrage du moment et signale :
- une étiquette coupée par le bord de l'image ;
- une étiquette sous les sous-titres (bas au-delà de y = 925) ;
- une étiquette trop haute, sous les onglets du haut de TikTok (haut au-dessus de y = 140).
Les étiquettes qui sortent du cadre pendant un mouvement ou s'effacent en fin de plan apparaissent sur 1 à 3 échantillons :
c'est normal. Un défaut qui dure plus de 0,3 s est à corriger.

Usage (depuis production/) : python3 check_tags.py [module] [pas]     ex. : python3 check_tags.py render_R31_maison 0.1
Module prévu : render_R31_maison (il doit fournir V, RIG, PORTALS, overlays, draw_world, R, E, WW, WH)."""
import sys, os, importlib
sys.path.insert(0, os.getcwd())
mod = sys.argv[1] if len(sys.argv) > 1 else "render_R31_maison"
step = float(sys.argv[2]) if len(sys.argv) > 2 else 0.1
sys.argv = [sys.argv[0], "--none"]
import numpy as np
from PIL import ImageChops
M = importlib.import_module(mod)
R, E, V, RIG, W, H = M.R, M.E, M.V, M.RIG, M.W, M.H
REC = []; STATE = dict(depth=0, portal=None, plan=None, on=False)


def wrap(fn):   # enregistre l'étendue dessinée (différence avant/après) de chaque étiquette
    def g(im, txt, cx, cy, *a, **k):
        if not STATE["on"] or STATE["depth"] > 0: return fn(im, txt, cx, cy, *a, **k)
        bx = (int(max(0, cx - 620)), int(max(0, cy - 320)), int(min(im.width, cx + 620)), int(min(im.height, cy + 320)))
        before = im.crop(bx); STATE["depth"] += 1
        try: r = fn(im, txt, cx, cy, *a, **k)
        finally: STATE["depth"] -= 1
        bb = ImageChops.difference(before.convert("RGB"), im.crop(bx).convert("RGB")).convert("L").point(lambda v: 255 if v > 24 else 0).getbbox()
        if bb: REC.append(dict(txt=str(txt), box=(bx[0] + bb[0], bx[1] + bb[1], bx[0] + bb[2], bx[1] + bb[3]),
                               portal=STATE["portal"] if im.size == (W, H) else None, plan=STATE["plan"]))
        return r
    return g


M.tag = R.tag = E.tag = wrap(E.tag)
E.slam_text, E.bubble = wrap(E.slam_text), wrap(E.bubble)
if hasattr(R, "stamp"): R.stamp = wrap(R.stamp)
for p in M.PORTALS:
    def pf(tt, f=p.feed, name=p.name):
        old = STATE["portal"]; STATE["portal"] = name
        try: return f(tt)
        finally: STATE["portal"] = old
    p.feed = pf
_ov = M.overlays
def ov(im, name, *a, **k):
    old = STATE["plan"]; STATE["plan"] = name
    try: return _ov(im, name, *a, **k)
    finally: STATE["plan"] = old
M.overlays = ov

M.draw_world(1.0, (0, 0, M.WW, M.WH))   # décor fixe mis en cache avant d'enregistrer
PORT = {p.name: p for p in M.PORTALS}
issues = {}
for j, (s0, name, k, e) in enumerate(V.PLANS):
    tin = s0 if j == 0 else RIG.moves[j - 1]["t0"] + RIG.moves[j - 1]["D"]
    if j == 0 and RIG.cover is not None: tin = RIG.cs + RIG.cDb
    tout = RIG.moves[j]["t0"] if j < len(RIG.moves) else e
    for t in list(np.arange(tin + 0.04, tout - 0.02, step)) + [tout - 0.03]:
        if hasattr(M, "_CACHE"): M._CACHE.clear()
        RIG.pimg = {}; REC.clear(); STATE["on"] = True
        M.draw_world(float(t), (0, 0, M.WW, M.WH)); STATE["on"] = False
        Mh = RIG.homography(*RIG.cam(float(t))); Minv = np.linalg.inv(Mh); p_in = RIG.inside([Mh])
        for r in REC:
            x0, y0, x1, y1 = r["box"]
            if r["portal"]:
                p = PORT[r["portal"]]
                if p_in is not None and p_in.name != p.name: continue
                x0, y0, x1, y1 = p.x0 + x0 * p.s, p.y0 + y0 * p.s, p.x0 + x1 * p.s, p.y0 + y1 * p.s
            elif p_in is not None: continue   # dans un portail, le séjour n'est pas visible
            q = Minv @ np.array([[x0, x1, x1, x0], [y0, y0, y1, y1], [1, 1, 1, 1]], float); q = q[:2] / q[2]
            sx0, sx1, sy0, sy1 = q[0].min(), q[0].max(), q[1].min(), q[1].max()
            if sx1 < 0 or sx0 > W or sy1 < 0 or sy0 > H: continue
            why = []
            if sx0 < -1 or sx1 > W + 1 or sy0 < -1 or sy1 > H + 1:
                vis = (min(sx1, W) - max(sx0, 0)) * (min(sy1, H) - max(sy0, 0)) / max(1, (sx1 - sx0) * (sy1 - sy0))
                why.append(f"COUPÉE ({vis:.0%} visible)")
            if sy1 > 925 and sy0 < 1130: why.append(f"sous-titres (bas {sy1:.0f})")
            if sy0 < 140: why.append(f"trop haut (haut {sy0:.0f})")
            if not why: continue
            key = (name, r["txt"], why[0].split()[0], r["plan"] is not None and r["plan"] != name)
            issues.setdefault(key, []).append((float(t), ", ".join(why), (round(sx0), round(sy0), round(sx1), round(sy1))))
for (name, txt, _, fading), v in issues.items():
    m = v[len(v) // 2]
    print(f"{name:11s} {txt[:34]!r:36s} {'(plan précédent, en fondu) ' if fading else ''}{v[0][0]:.2f}–{v[-1][0]:.2f} s"
          f" ({len(v)} éch.) : {m[1]}  écran {m[2]}")
long = [v for (n, t, w, f), v in issues.items() if len(v) * step > 0.3 + 1e-6]
print(f"fin : {len(issues)} cas, dont {len(long)} de plus de 0,3 s")
