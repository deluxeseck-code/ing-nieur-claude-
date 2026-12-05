"""Rendu natif haute définition pour le style « Crépuscule » (05/12/2026, 1080p validé par l'utilisateur).

Le code des scènes reste écrit en coordonnées logiques 720 × 1280. Ce module fait le rendu en vrai
1080 × 1920 (S = 1,5) : toutes les images sont créées à la taille physique, et chaque tracé (traits,
formes, textes, épaisseurs, polices) est redessiné à l'échelle. Ce n'est pas un agrandissement :
les vecteurs et les polices sont rendus nativement en 1080p.
Échelle réglable par la variable d'environnement MRSECK_SCALE (1 = ancien rendu 720p).
"""
import os
from PIL import Image, ImageDraw, ImageFont

S = float(os.environ.get("MRSECK_SCALE", "1.5"))
def P(v): return int(round(v * S))          # logique → physique
def L(v): return v / S                      # physique → logique
def lw(im): return im.width / S             # largeur logique d'une image
def lh(im): return im.height / S

if S != 1.0 and not getattr(Image, "_mrseck_hires", False):
    Image._mrseck_hires = True
    _new, _paste, _resize, _Draw = Image.new, Image.Image.paste, Image.Image.resize, ImageDraw.Draw

    _RAW = [0]   # fromarray / frombytes créent une image déjà à la taille physique : pas de mise à l'échelle
    def new(mode, size, color=0):
        if _RAW[0]: return _new(mode, size, color)
        return _new(mode, (max(1, P(size[0])), max(1, P(size[1]))), color)
    Image.new = new
    def _raw(fn):
        def w(*a, **k):
            _RAW[0] += 1
            try: return fn(*a, **k)
            finally: _RAW[0] -= 1
        return w
    Image.fromarray, Image.frombytes, Image.frombuffer = _raw(Image.fromarray), _raw(Image.frombytes), _raw(Image.frombuffer)

    _PD = [0]
    def paste(self, im, box=None, mask=None):
        if not _PD[0] and box is not None and not isinstance(box, Image.Image):
            box = tuple(P(v) for v in box)
        _PD[0] += 1
        try: return _paste(self, im, box, mask)
        finally: _PD[0] -= 1
    Image.Image.paste = paste

    _DEPTH = [0]   # Pillow rappelle resize en interne (RGBA) : on ne met à l'échelle qu'au premier niveau
    def resize(self, size, resample=None, box=None, reducing_gap=None):
        if _DEPTH[0]: return _resize(self, size, resample, box, reducing_gap)
        size = (max(1, P(size[0])), max(1, P(size[1])))
        if box is not None: box = tuple(v * S for v in box)
        _DEPTH[0] += 1
        try: return _resize(self, size, resample, box, reducing_gap)
        finally: _DEPTH[0] -= 1
    Image.Image.resize = resize

    _FC = {}
    def _sf(f):
        if f is None or not hasattr(f, "path"): return f
        k = (f.path, f.size)
        if k not in _FC: _FC[k] = ImageFont.truetype(f.path, max(1, int(round(f.size * S))))
        return _FC[k]

    def _sc(xy):   # coordonnées : (x, y), [(x, y), …], [x0, y0, x1, y1] ou liste plate
        if isinstance(xy, (int, float)): return xy * S
        out = []
        for v in xy:
            out.append(tuple(c * S for c in v) if isinstance(v, (tuple, list)) else v * S)
        return type(xy)(out) if isinstance(xy, tuple) else out

    def _w(kw, *names):
        for n in names:
            if kw.get(n) is not None: kw[n] = max(1, int(round(kw[n] * S)))

    class ScaledDraw:
        def __init__(self, im, mode=None): self._d = _Draw(im, mode); self._image = im
        def __getattr__(self, k): return getattr(self._d, k)
        def line(self, xy, fill=None, width=1, joint=None):
            return self._d.line(_sc(xy), fill=fill, width=max(1, int(round(width * S))), joint=joint)
        def _shape(self, name, xy, *a, **kw):
            _w(kw, "width"); return getattr(self._d, name)(_sc(xy), *a, **kw)
        def rectangle(self, xy, **kw): return self._shape("rectangle", xy, **kw)
        def ellipse(self, xy, **kw): return self._shape("ellipse", xy, **kw)
        def polygon(self, xy, **kw): return self._shape("polygon", xy, **kw)
        def point(self, xy, **kw): return self._d.point(_sc(xy), **kw)
        def arc(self, xy, start, end, **kw): return self._shape("arc", xy, start, end, **kw)
        def chord(self, xy, start, end, **kw): return self._shape("chord", xy, start, end, **kw)
        def pieslice(self, xy, start, end, **kw): return self._shape("pieslice", xy, start, end, **kw)
        def rounded_rectangle(self, xy, radius=0, **kw):
            _w(kw, "width"); return self._d.rounded_rectangle(_sc(xy), max(0, int(round(radius * S))), **kw)
        def text(self, xy, text, fill=None, font=None, **kw):
            _w(kw, "stroke_width")
            if "spacing" in kw: kw["spacing"] = kw["spacing"] * S
            return self._d.text(_sc(xy), text, fill=fill, font=_sf(font), **kw)
        def multiline_text(self, xy, text, fill=None, font=None, **kw):
            _w(kw, "stroke_width"); kw["spacing"] = kw.get("spacing", 4) * S
            return self._d.multiline_text(_sc(xy), text, fill=fill, font=_sf(font), **kw)
        def textlength(self, text, font=None, **kw): return font.getlength(text, **kw) if font is not None else self._d.textlength(text, **kw) / S
        def textbbox(self, xy, text, font=None, **kw):
            _w(kw, "stroke_width"); b = self._d.textbbox(_sc(xy), text, font=_sf(font), **kw); return tuple(v / S for v in b)

    ImageDraw.Draw = ScaledDraw
