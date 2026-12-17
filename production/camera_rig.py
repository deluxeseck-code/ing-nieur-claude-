"""Caméra qui voyage dans un monde continu (17/12/2026), idée de l'utilisateur : « au lieu de pousser l'image, la caméra bouge ».

Avant : chaque idée était un tableau séparé, et on coupait d'un tableau à l'autre avec un à-coup de zoom.
Ici : chaque tableau devient une pièce posée dans un grand monde (une grille de pièces séparées par des murs,
comme une maison en coupe). La caméra ne coupe jamais : elle se déplace de pièce en pièce (travelling à droite,
descente, montée), avec :
- un départ et une arrivée en douceur (petite anticipation, léger dépassement puis la caméra se pose) ;
- un léger recul pendant le trajet (on voit un instant les murs et les pièces voisines : le monde existe) ;
- du flou de bouger proportionnel à la vitesse ;
- un pilier au premier plan qui passe plus vite que le décor (parallaxe : c'est ce qui donne la profondeur) ;
- une légère inclinaison pendant le trajet (caméra tenue, pas une diapositive qui glisse).
Quand deux plans de suite montrent le même décor, la caméra ne voyage pas : elle recadre (s'approche, s'écarte).
Pendant les plans : lente avancée et léger flottement, comme une caméra à l'épaule.

Les scènes, les voix, les sous-titres et le mixage restent ceux du moteur (rec_base). Tout est dessiné par code (D-001).
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance
import render_X09 as E
import rec_base as RB
import light_kit as LK
import fx

W, H, FPS = RB.W, RB.H, RB.FPS
G = 64                          # épaisseur des murs entre les pièces
PX, PY = W + G, H + G           # pas de la grille du monde
WALL = (52, 54, 68)             # structure (murs, dalles)
WALL_EDGE = (78, 82, 100)       # arête éclairée du mur, au bord de chaque pièce
DIRS = {"R": (1, 0), "L": (-1, 0), "D": (0, 1), "U": (0, -1)}

# sons des déplacements : souffle long et doux pour un trajet, plus court et plus bas pour un recadrage
fx.SFX.setdefault("cam", (lambda: fx.whoosh(0.42), 0.22))
fx.SFX.setdefault("cam_s", (lambda: fx.whoosh(0.30), 0.10))


def grade(im):   # étalonnage clair de LK.grade_light, sans la bande sombre (posée une fois sur l'image finale)
    im = ImageEnhance.Brightness(im).enhance(1.06); im = ImageEnhance.Color(im).enhance(0.96)
    return ImageEnhance.Contrast(im).enhance(1.05)


BAND_COL = grade(Image.new("RGB", (8, 8), (30, 38, 50))).getpixel((0, 0))


def smoother(u):
    u = min(1.0, max(0.0, u)); return u * u * u * (u * (6 * u - 15) + 10)


def cam_ease(u, ant=0.02, over=0.035):
    """Progression de la caméra : petite anticipation, arrivée à 82 % du temps, léger dépassement, puis elle se pose."""
    p = smoother(u / 0.82)
    if u < 0.22: p -= ant * math.sin(math.pi * u / 0.22) ** 2
    if u > 0.55: p += over * math.sin(math.pi * min(1.0, (u - 0.55) / 0.45)) ** 2
    return p


def box_blur(a, L, axis):   # flou de bouger : moyenne glissante de longueur L le long d'un axe (sommes cumulées)
    L = int(round(L))
    if L < 2: return a
    n = a.shape[axis]; pad = [(0, 0)] * a.ndim; pad[axis] = (L // 2, L - L // 2)
    c = np.cumsum(np.pad(a, pad, mode="edge"), axis=axis, dtype=np.float32)
    z = list(c.shape); z[axis] = 1
    c = np.concatenate([np.zeros(z, np.float32), c], axis=axis)
    return (c[:, L:L + n] - c[:, :n]) / L if axis == 1 else (c[L:L + n] - c[:n]) / L


def _profile(n, a, b, L):   # couverture (0 → 1) d'une bande [a, b] floutée sur une longueur L, échantillonnée sur n pixels
    L = max(1.5, L); xs = np.arange(n, dtype=np.float32) + 0.5
    return np.clip((np.minimum(xs + L / 2, b) - np.maximum(xs - L / 2, a)) / L, 0.0, 1.0)


class Rig:
    """shots : liste de (direction depuis la pièce précédente, (noms des plans…)), dans l'ordre des plans de V.
    framing : {nom du plan: dict(dx=, dy=, z=, z0=, ramp=)} — cadrage de repos dans la pièce (décalage, zoom)."""

    def __init__(self, V, scene_raw, shots, framing=None, cover=None, cover_hold=0.12, cover_move=0.36,
                 travel=0.55, reframe=0.45, dip=0.15, roll=1.6, parallax=1.8, shutter=0.55):
        self.V, self.scene_raw, self.framing = V, scene_raw, framing or {}
        self.dip, self.roll, self.parallax, self.shutter = dip, roll, parallax, shutter
        flat = [n for _, ns in shots for n in ns]
        assert flat == [p[1] for p in V.PLANS], "SHOTS ne suit pas les plans de la vidéo"
        self.cover = Image.open(cover).convert("RGB") if cover else None
        assert self.cover is None or self.cover.size == (W, H)
        cell, used = (0, 0), {}
        if self.cover is not None: used[cell] = "cover"
        self.shot_cell, self.shot_plans, self.plan_shot = [], [], []
        for si, (dr, ns) in enumerate(shots):
            if si or self.cover is not None: cell = (cell[0] + DIRS[dr][0], cell[1] + DIRS[dr][1])
            assert cell not in used, f"deux pièces au même endroit : {cell}"
            used[cell] = si; self.shot_cell.append(cell)
            self.shot_plans.append(list(range(len(self.plan_shot), len(self.plan_shot) + len(ns))))
            self.plan_shot += [si] * len(ns)
        self.used = used
        P = V.PLANS; self.moves = []
        if self.cover is not None:
            self.moves.append(dict(j=0, kind="travel", t0=cover_hold, D=cover_move, a=None, b=0, dir=shots[0][0]))
        for j in range(1, len(P)):
            same = self.plan_shot[j] == self.plan_shot[j - 1]
            D = min(reframe if same else travel, 0.42 * min(P[j - 1][3] - P[j - 1][0], P[j][3] - P[j][0]))
            self.moves.append(dict(j=j, kind="reframe" if same else "travel", t0=P[j][0] - 0.55 * D, D=D, a=j - 1, b=j,
                                   dir=None if same else shots[self.plan_shot[j]][0]))

    # --- où est la caméra ---
    def center(self, cell): return cell[0] * PX + W / 2, cell[1] * PY + H / 2

    def traj(self, j, t):
        """Cadrage « au repos » du plan j à l'instant t (prolongé hors du plan) : lente avancée, léger glissement, flottement."""
        if j is None: return (*self.center((0, 0)), 1.0)
        s0, name, k, e = self.V.PLANS[j]; dur = max(0.3, e - s0)
        f = self.framing.get(name, {}); u = min(1.0, max(0.0, (t - s0) / dur))
        z = f.get("z", 1.05)
        if "z0" in f: z = f["z0"] + (z - f["z0"]) * smoother((t - s0) / f.get("ramp", 1.5))
        else: z *= 1 + 0.03 * u
        dx = f.get("dx", 0.0) + (1 if j % 2 == 0 else -1) * 12 * (u - 0.5); dy = f.get("dy", 0.0)
        dx += 3 * math.sin(t * 1.1) + 2 * math.sin(t * 2.7 + 1); dy += 3 * math.sin(t * 1.6 + 2) + 1.5 * math.sin(t * 3.3)
        mx, my = max(0.0, (W - W / z) / 2 - 1), max(0.0, (H - H / z) / 2 - 1)   # rester dans la pièce
        cx, cy = self.center(self.shot_cell[self.plan_shot[j]])
        return cx + max(-mx, min(mx, dx)), cy + max(-my, min(my, dy)), z

    def cam(self, t):
        for m in self.moves:
            if m["t0"] <= t < m["t0"] + m["D"]:
                u = (t - m["t0"]) / m["D"]; tr = m["kind"] == "travel"
                p = cam_ease(u, 0.02, 0.035) if tr else cam_ease(u, 0.0, 0.02)
                ax, ay, az = self.traj(m["a"], t); bx, by, bz = self.traj(m["b"], t)
                q = min(1.0, max(0.0, p))
                z = math.exp(math.log(az) + (math.log(bz) - math.log(az)) * q)
                w = math.sin(math.pi * min(1.0, u / 0.9)) ** 2
                vert = tr and m["dir"] in ("U", "D")
                z *= 1 - (self.dip * (0.85 if vert else 1.0) if tr else 0.025) * w
                th = 0.0
                if tr: th = (self.roll * 0.6 * (1 if m["j"] % 2 else -1) if vert else -DIRS[m["dir"]][0] * self.roll) * w
                return ax + (bx - ax) * p, ay + (by - ay) * p, z, th, m
        if self.cover is not None and t < self.moves[0]["t0"]: return (*self.traj(None, t), 0.0, None)
        return (*self.traj(self.V.plan_at(t), t), 0.0, None)

    # --- ce qu'il y a dans chaque pièce ---
    def tile(self, cell, t):
        who = self.used.get(cell)
        if who is None: return None
        if who == "cover": return self.cover
        js = self.shot_plans[who]; j = js[0]
        for jj in js:
            if t >= self.V.PLANS[jj][0]: j = jj
        s0, name, k, e = self.V.PLANS[j]; lt = t - s0
        E.NOW, E.LT, E.POP = t, lt, False          # personnages déjà là : pas d'apparition en « pop »
        return grade(self.scene_raw(self.V, name, Image.new("RGB", (W, H), (0, 0, 0)), lt, e - s0, t, s0))

    def world(self, cx, cy, z, th, t):
        ct, st = math.cos(math.radians(th)), math.sin(math.radians(th))
        pts = [(cx + ct * (sx - W / 2) / z - st * (sy - H / 2) / z, cy + st * (sx - W / 2) / z + ct * (sy - H / 2) / z)
               for sx, sy in ((0, 0), (W, 0), (0, H), (W, H))]
        x0 = math.floor(min(p[0] for p in pts)) - 2; x1 = math.ceil(max(p[0] for p in pts)) + 2
        y0 = math.floor(min(p[1] for p in pts)) - 2; y1 = math.ceil(max(p[1] for p in pts)) + 2
        cv = Image.new("RGB", (x1 - x0, y1 - y0), WALL); d = ImageDraw.Draw(cv)
        for gx in range(math.floor(x0 / PX), math.floor(x1 / PX) + 1):
            for gy in range(math.floor(y0 / PY), math.floor(y1 / PY) + 1):
                tx, ty = gx * PX - x0, gy * PY - y0
                if tx >= cv.width or ty >= cv.height or tx + W <= 0 or ty + H <= 0: continue
                im = self.tile((gx, gy), t)
                if im is None: continue
                d.rectangle([tx - 5, ty - 5, tx + W + 4, ty + H + 4], outline=WALL_EDGE, width=4)
                cv.paste(im, (tx, ty))
        a, b, d_, e = ct / z, -st / z, st / z, ct / z
        return cv.transform((W, H), Image.AFFINE, (a, b, cx - x0 - a * W / 2 - b * H / 2, d_, e, cy - y0 - d_ * W / 2 - e * H / 2),
                            resample=Image.BILINEAR)

    def foreground(self, arr, m, cx, cy, z, vx, vy):
        """Pilier (trajet horizontal) ou dalle (trajet vertical) au premier plan, plus proche que le décor : il défile plus vite."""
        A = (0, 0) if m["a"] is None else self.shot_cell[self.plan_shot[m["a"]]]
        B = self.shot_cell[self.plan_shot[m["b"]]]; P = self.parallax
        hor = A[1] == B[1]; n = W if hor else H
        seam = (max(A[0], B[0]) * PX - G / 2) if hor else (max(A[1], B[1]) * PY - G / 2)
        s = n / 2 + (seam - (cx if hor else cy)) * z * P; half = (52 if hor else 46) * z * P
        L = abs(vx if hor else vy) * P * self.shutter
        al = _profile(n, s - half, s + half, L)
        if al.max() < 0.003: return arr
        k = np.clip((np.arange(n) + 0.5 - (s - half)) / (2 * half), 0, 1)[:, None]
        col = np.array((70, 74, 92), np.float32) * (1 - k) + np.array((24, 25, 33), np.float32) * k   # arête éclairée → ombre
        col = box_blur(col[None], L, 1)[0] if L >= 2 else col
        if hor: return arr * (1 - al[None, :, None]) + col[None, :, :] * al[None, :, None]
        return arr * (1 - al[:, None, None]) + col[:, None, :] * al[:, None, None]

    # --- image finale ---
    def frame(self, tt):
        V = self.V
        if self.cover is not None and tt < self.moves[0]["t0"]: return self.cover.copy()   # 1re image = couverture
        cx, cy, z, th, m = self.cam(tt)
        nx, ny, nz, _, _ = self.cam(tt + 1 / FPS)
        vx, vy = (nx - cx) * z, (ny - cy) * z                      # vitesse à l'écran (pixels par image)
        im = self.world(cx, cy, z, th, tt)
        arr = None
        Lx, Ly = abs(vx) * self.shutter, abs(vy) * self.shutter
        if Lx >= 2 or Ly >= 2:
            arr = np.asarray(im, np.float32)
            if Lx >= 2: arr = box_blur(arr, Lx, 1)
            if Ly >= 2: arr = box_blur(arr, Ly, 0)
        if m is not None:
            if m["kind"] == "travel":
                if arr is None: arr = np.asarray(im, np.float32)
                arr = self.foreground(arr, m, cx, cy, z, vx, vy)
                V.sfx("cam", m["t0"] + 0.41 * m["D"] - 0.21, key=("cam", m["j"]))
            else:
                V.sfx("cam_s", m["t0"] + 0.41 * m["D"] - 0.15, key=("cam", m["j"]))
        if arr is not None: im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
        raw = im.copy() if self.cover is not None and m is self.moves[0] else None
        im.paste(Image.new("RGB", (W, H), BAND_COL), (0, 0), LK._BAND)
        im = RB.light_finish(im, tt)
        if raw is not None:   # sortie de la couverture : le bandeau et la finition arrivent en douceur
            im = Image.blend(raw, im, smoother((tt - m["t0"]) / 0.25))
        V.subtitle(ImageDraw.Draw(im), tt)
        return im

    def install(self):   # remplace la caméra « coupe + à-coup » du moteur par celle-ci
        self.V.frame = self.frame
        return self.V


def planche(rig, times, out, cols=6, sc=0.32):   # planche contact d'images choisies (vérification)
    ims = [rig.frame(t) for t in times]
    w, h = int(W * sc), int(H * sc); rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * w, rows * (h + 26)), (20, 20, 24)); d = ImageDraw.Draw(sheet)
    for i, (t, im) in enumerate(zip(times, ims)):
        x, y = (i % cols) * w, (i // cols) * (h + 26)
        sheet.paste(im.resize((w, h), Image.LANCZOS), (x, y + 26)); d.text((x + 6, y + 4), "%.2f s" % t, font=E.font(18), fill=(240, 240, 240))
    sheet.save(out)
