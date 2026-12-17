"""Caméra « réalisateur » (17/12/2026, 2e essai) : la caméra vit DANS la scène, et on ne change de scène que de temps en temps.

Retour de l'utilisateur sur le 1er essai (camera_rig : pièces côte à côte, la caméra voyage de l'une à l'autre) :
« c'est la caméra qui bouge dans un monde : zoom arrière, avant, tournée, rotation, ainsi de suite ;
mais parfois, si c'est long, on change ».
D'où ce module :
- une séquence = un décor ; tant qu'on y reste, la caméra ne coupe pas : elle avance vers ce dont on parle,
  recule pour révéler, tourne vers l'autre personnage, pivote, suit l'objet qui bouge (boule de neige, coureurs…) ;
  quand le contenu change d'un plan à l'autre, le changement se fait pendant un mouvement rapide (fondu très court) ;
- quand on change de décor, la caméra passe d'une scène à l'autre par un mouvement : zoom avant, zoom arrière,
  rotation, ou panoramique filé (droite, gauche, haut, bas) ;
- flou de bouger réel : plusieurs positions de caméra moyennées à l'intérieur de chaque image (pano, zoom, rotation) ;
- au repos, la caméra reste dans le cadre dessiné (jamais de bord vide) ; pendant un mouvement rapide, le décor est
  prolongé par ses bords (invisible sous le flou).
Les scènes, voix, sous-titres et le mixage restent ceux du moteur (rec_base). Tout est dessiné par code (D-001).
"""
import math, re
import numpy as np
from PIL import Image, ImageDraw
import render_X09 as E
import rec_base as RB
import light_kit as LK
from camera_rig import grade, BAND_COL, smoother, cam_ease   # étalonnage et courbes du 1er essai (sons « cam » déclarés là)

W, H, FPS = RB.W, RB.H, RB.FPS
F = 1.25 * W                  # focale (pour l'effet de « tournée » : légère perspective quand la caméra pivote)
CUTS = ("zoom_in", "zoom_out", "spin_cw", "spin_ccw", "whip_r", "whip_l", "whip_d", "whip_u")


def K(t, x, y, z=1.0, r=0.0):
    """Image clé de caméra : t = fraction du plan (0 → 1) ou mot de la réplique (« mot », « mot#2 », « mot+0.3 ») ;
    x, y = point visé dans le dessin (720 × 1280) ; z = zoom (1 = tout le dessin) ; r = inclinaison en degrés."""
    return (t, x, y, z, r)


def zcover(r):   # zoom minimal pour qu'une image inclinée de r degrés reste dans le dessin
    c, s = abs(math.cos(math.radians(r))), abs(math.sin(math.radians(r)))
    return max((W * c + H * s) / W, (W * s + H * c) / H)


class Director:
    def __init__(self, V, scene_raw, seqs, cams, cover=None, cover_hold=0.1, shutter=0.5, zmax=1.42, roll_scale=1.0):
        self.V, self.scene_raw, self.cams, self.shutter, self.zmax = V, scene_raw, cams, shutter, zmax
        self.roll_scale = roll_scale   # atténue l'inclinaison des cadrages (pas les rotations des changements de scène)
        flat = [n for _, ns in seqs for n in ns]
        assert flat == [p[1] for p in V.PLANS], "les séquences ne suivent pas les plans de la vidéo"
        for ty, _ in seqs: assert ty in CUTS, ty
        self.cover = Image.open(cover).convert("RGB") if cover else None
        self.cover_hold = cover_hold
        self.plan_seq = [si for si, (_, ns) in enumerate(seqs) for _ in ns]
        P = V.PLANS; self.bounds = []
        if self.cover is not None:
            self.bounds.append(dict(kind="cut", type=seqs[0][0], a=None, b=0, s=cover_hold + 0.18, Da=0.18, Db=0.32))
        for j in range(1, len(P)):
            da, db = P[j - 1][3] - P[j - 1][0], P[j][3] - P[j][0]
            if self.plan_seq[j] != self.plan_seq[j - 1]:
                self.bounds.append(dict(kind="cut", type=seqs[self.plan_seq[j]][0], a=j - 1, b=j, s=P[j][0],
                                        Da=min(0.2, 0.3 * da), Db=min(0.32, 0.35 * db)))
            else:
                D = min(0.5, 0.42 * min(da, db))
                self.bounds.append(dict(kind="move", a=j - 1, b=j, s=P[j][0], t0=P[j][0] - 0.55 * D, D=D))
        for b in self.bounds:
            b["lo"], b["hi"] = (b["s"] - b["Da"], b["s"] + b["Db"]) if b["kind"] == "cut" else (b["t0"], b["t0"] + b["D"])
        self._kf = {}

    # ---------- trajectoire de la caméra dans un plan ----------
    def _time(self, j, spec):
        s0, name, k, e = self.V.PLANS[j]
        if isinstance(spec, (int, float)): return s0 + spec * (e - s0)
        m = re.match(r"^(.*?)([+-]\d+(?:\.\d+)?)?$", spec); spec, off = m.group(1), float(m.group(2) or 0)
        nth = 1
        if "#" in spec: spec, n = spec.split("#"); nth = int(n)
        return self.V.T(k, spec, nth) + off

    def keys(self, j):
        if j not in self._kf:
            spec = self.cams.get(self.V.PLANS[j][1], [K(0.0, W / 2, H / 2, 1.05), K(1.0, W / 2, H / 2, 1.1)])
            self._kf[j] = spec if callable(spec) else sorted(((self._time(j, t),) + tuple(v) for t, *v in spec), key=lambda q: q[0])
        return self._kf[j]

    def path(self, j, t):
        """Cadrage au repos du plan j à l'instant t (prolongé avant et après le plan), caméra tenue à la main, sans bord vide."""
        if j is None: return W / 2, H / 2, 1.0, 0.0
        ks = self.keys(j)
        if callable(ks):
            s0, name, k, e = self.V.PLANS[j]; x, y, z, r = ks(t, s0, e - s0)
        elif t <= ks[0][0]: x, y, z, r = ks[0][1:]
        elif t >= ks[-1][0]: x, y, z, r = ks[-1][1:]
        else:
            i = max(i for i in range(len(ks)) if ks[i][0] <= t); a, b = ks[i], ks[i + 1]
            u = smoother((t - a[0]) / max(1e-3, b[0] - a[0]))
            x, y, r = (a[n] + (b[n] - a[n]) * u for n in (1, 2, 4)); z = math.exp(math.log(a[3]) + (math.log(b[3]) - math.log(a[3])) * u)
        x += 3 * math.sin(t * 1.1) + 2 * math.sin(t * 2.7 + 1); y += 3 * math.sin(t * 1.6 + 2) + 1.5 * math.sin(t * 3.3)
        r = r * self.roll_scale + 0.3 * math.sin(t * 0.9 + 0.5)
        z = min(self.zmax, max(z, zcover(r) * 1.003))
        c, s = abs(math.cos(math.radians(r))), abs(math.sin(math.radians(r)))
        hw, hh = (W * c + H * s) / (2 * z), (W * s + H * c) / (2 * z)
        return min(max(x, hw), W - hw), min(max(y, hh), H - hh), z, r

    # ---------- caméra à l'instant t (mouvements entre plans, changements de scène) ----------
    def bound_at(self, t):
        for b in self.bounds:
            if b["lo"] <= t < b["hi"]: return b
        return None

    def ctx(self, t):   # quelle scène on filme à l'instant t : (frontière en cours, côté)
        b = self.bound_at(t)
        if b is None: return None, None
        return b, ("A" if t < b["s"] else "B") if b["kind"] == "cut" else None

    def cam(self, t, b, side):
        if b is None:
            j = None if (self.cover is not None and t < self.bounds[0]["s"]) else self.V.plan_at(t)
            return (*self.path(j, t), 0.0)
        if b["kind"] == "move":
            u = min(1.0, max(0.0, (t - b["t0"]) / b["D"])); p = cam_ease(u, 0.0, 0.02); q = min(1.0, max(0.0, p))
            ax, ay, az, ar = self.path(b["a"], t); bx, by, bz, br = self.path(b["b"], t)
            return (ax + (bx - ax) * p, ay + (by - ay) * p, math.exp(math.log(az) + (math.log(bz) - math.log(az)) * q),
                    ar + (br - ar) * p, 0.0)
        if side == "A":
            x, y, z, r = self.path(b["a"], t); k = min(1.0, max(0.0, (t - b["lo"]) / b["Da"])) ** 2; sg = 1
        else:
            x, y, z, r = self.path(b["b"], t); k = (1 - min(1.0, max(0.0, (t - b["s"]) / b["Db"]))) ** 2; sg = -1
        ty = b["type"]; ze, re, dx, dy, yaw = 1.0, 0.0, 0.0, 0.0, 0.0
        if ty == "zoom_in": ze = 1 + 0.8 * k if side == "A" else 1 / (1 + 0.33 * k)
        elif ty == "zoom_out": ze = 1 / (1 + 0.33 * k) if side == "A" else 1 + 0.4 * k
        elif ty in ("spin_cw", "spin_ccw"): re = (22 if ty == "spin_cw" else -22) * k * sg; ze = 1 + 0.25 * k
        elif ty in ("whip_r", "whip_l"):
            d = 1 if ty == "whip_r" else -1; dx = -d * 0.42 * W * k * sg; yaw = d * 7 * k
        else:
            d = 1 if ty == "whip_d" else -1; dy = -d * 0.32 * H * k * sg
        z, r = z * ze, r + re
        cr, sr = math.cos(math.radians(r)), math.sin(math.radians(r))
        return x - (cr * dx - sr * dy) / z, y - (sr * dx + cr * dy) / z, z, r, yaw

    def homography(self, cx, cy, z, r, yaw, pl=0, pt=0):   # écran → dessin (avec marge pl, pt)
        cr, sr = math.cos(math.radians(r)), math.sin(math.radians(r)); cy_, sy_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        A = np.array([[cr / z, -sr / z, cx + pl], [sr / z, cr / z, cy + pt], [0, 0, 1]])
        Hy = np.array([[cy_, 0, F * sy_], [0, 1, 0], [-sy_ / F, 0, cy_]])
        C = np.array([[1, 0, -W / 2], [0, 1, -H / 2], [0, 0, 1]])
        M = A @ Hy @ C
        return M / M[2, 2]

    @staticmethod
    def corners(M):
        P = M @ np.array([[0, W, 0, W], [0, 0, H, H], [1, 1, 1, 1]], float)
        return P[:2] / P[2]

    # ---------- ce que filme la caméra ----------
    def tile(self, j, t):
        if j is None: return self.cover
        s0, name, k, e = self.V.PLANS[j]; lt = t - s0
        E.NOW, E.LT, E.POP = t, lt, False          # personnages déjà là : pas d'apparition en « pop »
        return grade(self.scene_raw(self.V, name, Image.new("RGB", (W, H), (0, 0, 0)), lt, e - s0, t, s0))

    def content(self, t, b, side):
        if b is None:
            return self.tile(None if (self.cover is not None and t < self.bounds[0]["s"]) else self.V.plan_at(t), t)
        if b["kind"] == "cut": return self.tile(b["a"] if side == "A" else b["b"], t)
        w = smoother((t - (b["s"] - 0.07)) / 0.14)   # fondu très court, au moment où la caméra va le plus vite
        if w <= 0: return self.tile(b["a"], t)
        if w >= 1: return self.tile(b["b"], t)
        return Image.blend(self.tile(b["a"], t), self.tile(b["b"], t), w)

    def frame(self, tt):
        V = self.V
        if self.cover is not None and tt < self.cover_hold: return self.cover.copy()   # 1re image = couverture
        b, side = self.ctx(tt)
        if b is not None:
            if b["kind"] == "cut": V.sfx("cam", b["s"] - 0.21, key=("cam", b["b"]))
            else: V.sfx("cam_s", b["s"] - 0.15, key=("cam", b["b"]))
        h = self.shutter / 2 / FPS
        lo, hi = tt - h, tt + h
        if b is not None and b["kind"] == "cut":   # le flou ne traverse pas la coupe
            lo, hi = (lo, min(hi, b["s"] - 1e-4)) if side == "A" else (max(lo, b["s"]), hi)
        c0, c1 = self.cam(lo, b, side), self.cam(hi, b, side)
        disp = float(np.abs(self.corners(self.homography(*c0)) - self.corners(self.homography(*c1))).max()) * max(c0[2], c1[2])
        n = int(min(12, max(1, math.ceil(disp / 3))))
        cams = [self.cam(tt, b, side)] if n == 1 else [self.cam(lo + (hi - lo) * i / (n - 1), b, side) for i in range(n)]
        # marge : le dessin est prolongé par ses bords seulement si la caméra en sort
        pts = np.concatenate([self.corners(self.homography(*c)) for c in cams], axis=1)
        pl, pt = int(max(0, math.ceil(-pts[0].min()) + 2)), int(max(0, math.ceil(-pts[1].min()) + 2))
        pr, pb = int(max(0, math.ceil(pts[0].max() - W) + 2)), int(max(0, math.ceil(pts[1].max() - H) + 2))
        src = self.content(tt, b, side)
        if pl or pt or pr or pb:
            pl, pt, pr, pb = (min(v, 1400) for v in (pl, pt, pr, pb))
            src = Image.fromarray(np.pad(np.asarray(src), ((pt, pb), (pl, pr), (0, 0)), mode="edge"))
        acc = None
        for c in cams:
            M = self.homography(*c, pl, pt)
            im = src.transform((W, H), Image.PERSPECTIVE, tuple(M.ravel()[:8]), resample=Image.BICUBIC if n == 1 else Image.BILINEAR)
            if n == 1: break
            a = np.asarray(im, np.float32); acc = a if acc is None else acc + a
        if acc is not None: im = Image.fromarray(np.clip(acc / n + 0.5, 0, 255).astype(np.uint8))
        first = self.cover is not None and b is self.bounds[0]
        raw = im.copy() if first else None
        im.paste(Image.new("RGB", (W, H), BAND_COL), (0, 0), LK._BAND)
        im = RB.light_finish(im, tt)
        if first: im = Image.blend(raw, im, smoother((tt - self.cover_hold) / 0.3))
        V.subtitle(ImageDraw.Draw(im), tt)
        return im

    def install(self):
        self.V.frame = self.frame
        return self.V
