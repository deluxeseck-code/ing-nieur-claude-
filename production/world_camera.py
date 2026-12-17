"""Caméra dans un lieu unique (17/12/2026, 3e essai « caméra »).

Consigne de l'utilisateur après le 2e essai (une suite de décors reliés par des mouvements) :
« Dans un endroit où tout se passe quasiment, les caméras tournent, des rotations, des zooms arrière, avant,
monte, descend, transit, et ainsi de suite. » Lieu choisi par l'utilisateur : la maison.

Principe :
- un seul grand décor (« le monde », bien plus grand que l'écran) où presque toute l'histoire se passe ;
- la caméra s'y promène sans jamais couper : à chaque plan, elle vise ce dont on parle (images clés calées sur
  les mots de la voix) ; d'un plan au suivant, elle traverse la pièce, monte, descend, recule en chemin pour
  embrasser plus large, et pivote sur les grands trajets ;
- dans un plan, la caméra rejoint chaque cadrage en « burst » secondes, en arrivant sur le mot, puis elle tient
  (comme un cadreur : un mouvement net, puis un temps fixe) ; roll_scale atténue l'inclinaison des images clés ;
- des « portails » dans le décor (la télé, le tableau, la fenêtre) : pour ce qui se passe ailleurs, la caméra
  plonge dedans, puis en ressort. Le contenu d'un portail est une scène 720 × 1280 ordinaire posée dans son cadre ;
  dès que la caméra s'en approche, elle est redessinée à pleine résolution (nette jusqu'au plein écran) ;
- flou de bouger réel : plusieurs positions de caméra moyennées dans chaque image ;
- la 1re image reste la couverture, puis la caméra plonge dans le décor.
Tout est dessiné par code (D-001) ; voix, sous-titres et mixage restent ceux du moteur (rec_base).
"""
import math, re
import numpy as np
from PIL import Image, ImageDraw
import rec_base as RB
import light_kit as LK
from camera_rig import grade, BAND_COL, smoother, cam_ease   # étalonnage, courbes ; sons « cam » déclarés là

W, H, FPS = RB.W, RB.H, RB.FPS


def K(t, x, y, z=1.0, r=0.0):
    """Image clé : t = fraction du plan (0 → 1) ou mot de la réplique (« mot », « mot#2 », « mot+0.3 ») ;
    x, y = point visé (coordonnées du monde, ou de la scène 720 × 1280 si le plan se passe dans un portail) ;
    z = zoom (1 = une largeur d'écran de 720 points) ; r = inclinaison en degrés."""
    return (t, x, y, z, r)


def zfit(r, w, h):
    """Zoom minimal pour qu'un cadre incliné de r degrés tienne dans un rectangle w × h."""
    c, s = abs(math.cos(math.radians(r))), abs(math.sin(math.radians(r)))
    return max((W * c + H * s) / w, (W * s + H * c) / h)


class Portal:
    """Cadre du décor (télé, tableau, fenêtre) qui montre une scène 720 × 1280 réduite à la largeur w."""
    def __init__(self, name, x0, y0, w, feed, overlay=None):
        self.name, self.x0, self.y0, self.w = name, x0, y0, w
        self.s = w / W; self.h = H * self.s
        self.feed = feed                                   # feed(tt) → image 720 × 1280
        self.overlay = overlay or (lambda t: True)         # False quand quelque chose passe devant le cadre

    def rect(self):
        return self.x0, self.y0, self.x0 + self.w, self.y0 + self.h

    def to_world(self, x, y, z):
        return self.x0 + x * self.s, self.y0 + y * self.s, z / self.s


class World:
    def __init__(self, V, size, draw, portals, cams, spaces=None, cover=None, cover_hold=0.1, shutter=0.5,
                 zmax=1.8, pzmax=1.5, moves=None, post=None, burst=None, roll_scale=1.0):
        self.V = V; self.WW, self.WH = size
        self.draw, self.post = draw, post                  # draw(tt, vue) → image du monde ; post(image, tt) → image
        self.portals = {p.name: p for p in portals}
        self.cams, self.spaces = cams, spaces or {}
        for name in self.spaces.values(): assert name in self.portals, name
        for p in V.PLANS: assert p[1] in cams, "pas de cadrage pour le plan " + p[1]
        self.zmax, self.pzmax, self.shutter = zmax, pzmax, shutter
        # burst : dans un plan, la caméra rejoint chaque image clé en « burst » secondes (puis se tient), au lieu de glisser
        # sans arrêt d'une image clé à l'autre ; roll_scale : atténue l'inclinaison des images clés (pas celle des trajets)
        self.burst, self.roll_scale = burst, roll_scale
        self.cover = Image.open(cover).convert("RGB") if cover else None
        self.cover_hold = cover_hold
        self.cs, self.cDa, self.cDb = cover_hold + 0.18, 0.18, 0.32   # plongée de la couverture dans le décor
        if self.cover is not None: V.sfx("cam", self.cs - 0.21, key=("cam", "couverture"))
        self._kf, self.pimg = {}, {}
        self._build_moves(moves or {})

    # ---------- cadrage au repos de chaque plan ----------
    def _time(self, j, spec):
        s0, name, k, e = self.V.PLANS[j]
        if isinstance(spec, (int, float)): return s0 + spec * (e - s0)
        m = re.match(r"^(.*?)([+-]\d+(?:\.\d+)?)?$", spec); spec, off = m.group(1), float(m.group(2) or 0)
        nth = 1
        if "#" in spec: spec, n = spec.split("#"); nth = int(n)
        return self.V.T(k, spec, nth) + off

    def keys(self, j):
        if j not in self._kf:
            spec = self.cams[self.V.PLANS[j][1]]
            self._kf[j] = spec if callable(spec) else sorted(((self._time(j, t),) + tuple(v) for t, *v in spec), key=lambda q: q[0])
        return self._kf[j]

    @staticmethod
    def clamp(x, y, z, r, w, h, zmax):
        z = min(zmax, max(z, zfit(r, w, h) * 1.003))
        c, s = abs(math.cos(math.radians(r))), abs(math.sin(math.radians(r)))
        hw, hh = (W * c + H * s) / (2 * z), (W * s + H * c) / (2 * z)
        return min(max(x, hw), w - hw), min(max(y, hh), h - hh), z

    def rest(self, j, t):
        """Cadrage du plan j à l'instant t, en coordonnées du monde : (x, y, zoom, inclinaison)."""
        s0, name, k, e = self.V.PLANS[j]
        ks = self.keys(j)
        if callable(ks): x, y, z, r = ks(t, s0, e - s0)
        elif t <= ks[0][0]: x, y, z, r = ks[0][1:]
        elif t >= ks[-1][0]: x, y, z, r = ks[-1][1:]
        else:
            i = max(i for i in range(len(ks)) if ks[i][0] <= t); a, b = ks[i], ks[i + 1]
            md = b[0] - a[0] if not self.burst else min(b[0] - a[0], self.burst)   # la caméra rejoint le cadre sur le mot, puis tient
            u = smoother((t - (b[0] - md)) / max(1e-3, md))
            x, y, r = (a[n] + (b[n] - a[n]) * u for n in (1, 2, 4)); z = math.exp(math.log(a[3]) + (math.log(b[3]) - math.log(a[3])) * u)
        if not callable(ks): r *= self.roll_scale
        # caméra tenue à la main (amplitude constante à l'écran)
        x += (3 * math.sin(t * 1.1) + 2 * math.sin(t * 2.7 + 1)) / z
        y += (3 * math.sin(t * 1.6 + 2) + 1.5 * math.sin(t * 3.3)) / z
        r += 0.3 * math.sin(t * 0.9 + 0.5)
        p = self.portals.get(self.spaces.get(name))
        if p is None:
            x, y, z = self.clamp(x, y, z, r, self.WW, self.WH, self.zmax)
            return x, y, z, r
        x, y, z = self.clamp(x, y, z, r, W, H, self.pzmax)   # dans un portail : jamais au-delà de son cadre
        return (*p.to_world(x, y, z), r)

    # ---------- trajets entre deux plans ----------
    def _build_moves(self, over):
        P = self.V.PLANS; n = len(P); prop = [None] * n
        for j in range(1, n):
            s = P[j][0]; a, b = self.rest(j - 1, s), self.rest(j, s)
            dpx = math.hypot(b[0] - a[0], b[1] - a[1]) * min(a[2], b[2])   # distance vue à l'écran
            dz = abs(math.log(b[2] / a[2]))
            o = over.get(P[j][1], {})
            D = o.get("D", 0.34 + dpx / 2200 + 0.22 * dz)
            prop[j] = dict(a=j - 1, b=j, s=s, dpx=dpx, dz=dz, D=min(1.05, max(0.3, D)), shift=o.get("shift", 0.0),
                           hop=o.get("hop", 0.42 * min(1.0, dpx / 1500)), roll=o.get("roll"))
        for _ in range(8):   # chaque plan garde un moment de repos : 0,45 D(entrée) + 0,55 D(sortie) ≤ 85 % du plan
            for j in range(n):
                d = P[j][3] - P[j][0]
                if j == 0 and self.cover is not None: d -= self.cs + self.cDb
                tin = 0.45 * prop[j]["D"] if j >= 1 else 0.0
                tout = 0.55 * prop[j + 1]["D"] if j + 1 < n else 0.0
                lim = 0.85 * max(0.2, d)
                if tin + tout > lim:
                    f = lim / (tin + tout)
                    if j >= 1: prop[j]["D"] *= f
                    if j + 1 < n: prop[j + 1]["D"] *= f
        self.moves, sign = [], 1
        for j in range(1, n):
            m = prop[j]; m["t0"] = m["s"] - 0.55 * m["D"] + m["shift"]   # shift : départ retardé (> 0) ou avancé (< 0)
            if m["roll"] is None:   # les grands trajets pivotent (alternativement dans un sens puis dans l'autre)
                m["roll"] = sign * min(6.0, 2.0 + m["dpx"] / 350) if (m["dpx"] > 450 or m["dz"] > 0.7) else 0.0
                if m["roll"]: sign = -sign
            self.moves.append(m)
            if m["dpx"] > 300 or m["dz"] > 0.45:   # souffle sur les grands trajets, au moment le plus rapide
                self.V.sfx("cam_s", m["t0"] + 0.41 * m["D"] - 0.15, key=("cam", j))

    def move_at(self, t):
        for m in self.moves:
            if m["t0"] <= t < m["t0"] + m["D"]: return m
        return None

    def cam(self, t):
        m = self.move_at(t)
        if m is None:
            x, y, z, r = self.rest(self.V.plan_at(t), t)
        else:
            u = (t - m["t0"]) / m["D"]; p = cam_ease(u, 0.0, 0.02); q = min(1.0, max(0.0, p))
            a, b = self.rest(m["a"], t), self.rest(m["b"], t)
            bump = math.sin(math.pi * min(1.0, max(0.0, u)))
            x, y = a[0] + (b[0] - a[0]) * p, a[1] + (b[1] - a[1]) * p
            z = math.exp(math.log(a[2]) + (math.log(b[2]) - math.log(a[2])) * q - m["hop"] * bump)   # recule en chemin
            r = a[3] + (b[3] - a[3]) * p + m["roll"] * bump
            x, y, z = self.clamp(x, y, z, r, self.WW, self.WH, 99.0)
        if self.cover is not None and t < self.cs + self.cDb:   # en sortant de la couverture, on arrive de plus loin
            kb = (1 - min(1.0, max(0.0, (t - self.cs) / self.cDb))) ** 2
            x, y, z = self.clamp(x, y, z / (1 + 0.33 * kb), r, self.WW, self.WH, 99.0)
        return x, y, z, r

    # ---------- géométrie ----------
    @staticmethod
    def homography(cx, cy, z, r):   # écran → monde
        cr, sr = math.cos(math.radians(r)), math.sin(math.radians(r))
        A = np.array([[cr / z, -sr / z, cx], [sr / z, cr / z, cy], [0, 0, 1]])
        C = np.array([[1, 0, -W / 2], [0, 1, -H / 2], [0, 0, 1]])
        return A @ C

    @staticmethod
    def corners(M):
        P = M @ np.array([[0, W, 0, W], [0, 0, H, H], [1, 1, 1, 1]], float)
        return P[:2] / P[2]

    @staticmethod
    def visible(rect, view, margin=40):
        x0, y0, x1, y1 = rect; a, b, c, d = view
        return not (x1 < a - margin or x0 > c + margin or y1 < b - margin or y0 > d + margin)

    def portal_image(self, name, tt):   # contenu d'un portail pour cette image (calculé une seule fois)
        if name not in self.pimg: self.pimg[name] = self.portals[name].feed(tt)
        return self.pimg[name]

    def inside(self, Ms):   # la caméra ne voit que l'intérieur d'un portail (toutes les positions de l'image)
        for p in self.portals.values():
            x0, y0, x1, y1 = p.rect()
            if all((lambda c: c[0].min() >= x0 + 1 and c[0].max() <= x1 - 1 and c[1].min() >= y0 + 1 and c[1].max() <= y1 - 1)(self.corners(M)) for M in Ms):
                return p
        return None

    def _portal_layer(self, M, p, pim):
        """Le contenu du portail redessiné à l'écran à partir de l'image 720 × 1280 (net), ou None s'il est trop petit."""
        Minv = np.linalg.inv(M)
        x0, y0, x1, y1 = p.rect()
        q = Minv @ np.array([[x0, x1, x1, x0], [y0, y0, y1, y1], [1.0, 1.0, 1.0, 1.0]]); q = q[:2] / q[2]
        if q[0].max() < 0 or q[0].min() > W or q[1].max() < 0 or q[1].min() > H: return None, None
        eff = math.hypot(q[0][1] - q[0][0], q[1][1] - q[1][0]) / W   # taille à l'écran / taille d'origine
        if eff < 0.42: return None, None                              # assez petit : la version du décor suffit
        f = min(1.0, eff * 1.5)
        src = pim if f > 0.98 else pim.resize((max(8, round(W * f)), max(8, round(H * f))), Image.BILINEAR, reducing_gap=1.5)
        sx, sy = src.width / p.w, src.height / p.h
        S = np.array([[sx, 0, -x0 * sx], [0, sy, -y0 * sy], [0, 0, 1]])
        Mp = S @ M; Mp = Mp / Mp[2, 2]
        lay = src.transform((W, H), Image.PERSPECTIVE, tuple(Mp.ravel()[:8]), resample=Image.BILINEAR)
        return lay, [(float(a), float(b)) for a, b in zip(q[0], q[1])]

    # ---------- image ----------
    def _cover_zoom(self, tt):   # la couverture grossit vite (flou de bouger), juste avant d'entrer dans le décor
        lo_c = self.cs - self.cDa; h = self.shutter / 2 / FPS
        lo, hi = tt - h, min(tt + h, self.cs - 1e-4)
        acc, n = None, 6
        for i in range(n):
            t = lo + (hi - lo) * i / (n - 1); k = min(1.0, max(0.0, (t - lo_c) / self.cDa)) ** 2
            M = self.homography(W / 2, H / 2, 1 + 0.8 * k, 0.0)
            a = np.asarray(self.cover.transform((W, H), Image.PERSPECTIVE, tuple(M.ravel()[:8]), resample=Image.BILINEAR), np.float32)
            acc = a if acc is None else acc + a
        return Image.fromarray(np.clip(acc / n + 0.5, 0, 255).astype(np.uint8))

    def frame(self, tt):
        if self.cover is not None:
            if tt < self.cover_hold: return self.cover.copy()   # 1re image = couverture
            if tt < self.cs: return self._finish(self._cover_zoom(tt), tt)
        h = self.shutter / 2 / FPS; lo, hi = tt - h, tt + h
        if self.cover is not None: lo = max(lo, self.cs)
        c0, c1 = self.cam(lo), self.cam(hi)
        M0, M1 = self.homography(*c0), self.homography(*c1)
        disp = float(np.abs(self.corners(M0) - self.corners(M1)).max()) * max(c0[2], c1[2])
        n = int(min(12, max(1, math.ceil(disp / 3))))
        cams = [self.cam(tt)] if n == 1 else [self.cam(lo + (hi - lo) * i / (n - 1)) for i in range(n)]
        Ms = [self.homography(*c) for c in cams]
        self.pimg = {}
        rs = Image.BICUBIC if n == 1 else Image.BILINEAR
        p_in = self.inside(Ms)
        src = None
        if p_in is None:   # seule la partie vue du décor est transformée ; réduite d'abord quand la caméra recule (pas d'escalier)
            pts = np.concatenate([self.corners(M) for M in Ms], axis=1)
            bx0, by0 = max(0, int(pts[0].min()) - 4), max(0, int(pts[1].min()) - 4)
            bx1, by1 = min(self.WW, int(math.ceil(pts[0].max())) + 4), min(self.WH, int(math.ceil(pts[1].max())) + 4)
            world = self.draw(tt, (bx0, by0, bx1, by1))
            src = world.crop((bx0, by0, bx1, by1))
            f = min(1.0, min(c[2] for c in cams) * 1.25)
            if f < 0.97:
                src = src.resize((max(2, round(src.width * f)), max(2, round(src.height * f))), Image.BILINEAR, reducing_gap=2.0)
            else: f = 1.0
            Soff = np.array([[f, 0, -bx0 * f], [0, f, -by0 * f], [0, 0, 1.0]])
        acc = None
        for M in Ms:
            if p_in is not None:   # plein écran dans un portail : seulement son contenu, à pleine résolution
                lay, _ = self._portal_layer(M, p_in, self.portal_image(p_in.name, tt)); im = lay
            else:
                im = src.transform((W, H), Image.PERSPECTIVE, tuple((Soff @ M).ravel()[:8]), resample=rs)
                for name, pim in self.pimg.items():
                    if not self.portals[name].overlay(tt): continue
                    lay, poly = self._portal_layer(M, self.portals[name], pim)
                    if lay is not None:
                        mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).polygon(poly, fill=255)
                        im.paste(lay, (0, 0), mask)
            if n == 1: break
            a = np.asarray(im, np.float32); acc = a if acc is None else acc + a
        if acc is not None: im = Image.fromarray(np.clip(acc / n + 0.5, 0, 255).astype(np.uint8))
        return self._finish(grade(im), tt)

    def _finish(self, im, tt):
        first = self.cover is not None and tt < self.cover_hold + 0.3
        raw = im.copy() if first else None
        im.paste(Image.new("RGB", (W, H), BAND_COL), (0, 0), LK._BAND)
        im = RB.light_finish(im, tt)
        if first: im = Image.blend(raw, im, smoother((tt - self.cover_hold) / 0.3))
        if self.post is not None: im = self.post(im, tt)
        self.V.subtitle(ImageDraw.Draw(im), tt)
        return im

    def install(self):
        self.V.frame = self.frame
        return self.V
