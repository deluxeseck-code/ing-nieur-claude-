"""Storyboard -> 1080x1920 H.264 video (silent; audio is muxed by pipeline.audio).

Every visual element is an independent layer whose timing is anchored on the
narration's word timestamps, so the edit follows the voice-over, never the
other way round.

  python -m pipeline.render productions/<id> [--preview] [--workers 4] [--start s --end s]

See storyboards/SCHEMA.md for the storyboard format.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
from dataclasses import dataclass
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "fonts"
W, H, FPS = 1080, 1920, 30
BG = (255, 255, 255)

# ----------------------------------------------------------------- layout ---
GROUND_Y = 1230          # feet line of characters / objects
CAPTION_Y = 1415         # caption block centre
SAFE = dict(left=60, right=1020, top=170, bottom=1480)   # TikTok-safe area

PALETTE = {
    "ink": (20, 20, 24), "green": (22, 163, 74), "red": (220, 38, 38),
    "teal": (16, 160, 148), "orange": (255, 122, 26), "grey": (120, 120, 128),
    "blue": (37, 99, 235), "yellow": (250, 204, 21), "white": (255, 255, 255),
}
TEXT_STYLES = {
    "label":   dict(font="SemiBold", size=56, color="ink"),
    "small":   dict(font="Medium", size=40, color="grey"),
    "title":   dict(font="Bold", size=78, color="ink"),
    "big":     dict(font="ExtraBold", size=120, color="ink"),
    "money":   dict(font="ExtraBold", size=110, color="green"),
    "loss":    dict(font="ExtraBold", size=110, color="red"),
    "accent":  dict(font="ExtraBold", size=96, color="teal"),
    "kinetic": dict(font="SemiBold", size=60, color="ink"),
    "note":    dict(font="Medium", size=30, color="grey"),
}


# ----------------------------------------------------------------- easing ---
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def ease_out_cubic(t): return 1 - (1 - t) ** 3
def ease_in_cubic(t): return t ** 3
def ease_in_out(t): return 0.5 - 0.5 * math.cos(math.pi * t)


def ease_out_back(t, s=1.9):
    t -= 1
    return t * t * ((s + 1) * t + s) + 1


def ease_out_elastic(t):
    if t in (0, 1):
        return t
    return 2 ** (-10 * t) * math.sin((t * 10 - 0.75) * (2 * math.pi) / 3) + 1


def ease_out_bounce(t):
    n, d = 7.5625, 2.75
    if t < 1 / d: return n * t * t
    if t < 2 / d: t -= 1.5 / d; return n * t * t + 0.75
    if t < 2.5 / d: t -= 2.25 / d; return n * t * t + 0.9375
    t -= 2.625 / d; return n * t * t + 0.984375


# ------------------------------------------------------------------ fonts ---
@lru_cache(maxsize=64)
def font(weight: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / f"Poppins-{weight}.ttf"), size)


def color(c):
    if isinstance(c, str):
        if c.startswith("#"):
            return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
        return PALETTE[c]
    return tuple(c)


def wrap(text: str, f: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if f.getlength(trial) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


@lru_cache(maxsize=512)
def text_sprite(text: str, weight: str, size: int, rgb: tuple, max_w: int = 900,
                stroke: int = 0, stroke_rgb: tuple = (255, 255, 255), align: str = "center",
                highlight: tuple = ()) -> Image.Image:
    """Render (possibly multi-line) text to an RGBA sprite. highlight: words to colour teal."""
    f = font(weight, size)
    lines = wrap(text, f, max_w)
    asc, desc = f.getmetrics()
    lh = int((asc + desc) * 1.08)
    widths = [f.getlength(l) for l in lines]
    w = int(max(widths) + stroke * 2 + 8)
    h = int(lh * len(lines) + stroke * 2 + 8)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    hl = {x.lower().strip(".,!?…:;«»") for x in highlight}
    for i, line in enumerate(lines):
        x = (w - widths[i]) / 2 if align == "center" else stroke + 4
        y = stroke + 4 + i * lh
        for word in line.split(" "):
            c = PALETTE["teal"] if word.lower().strip(".,!?…:;«»") in hl else rgb
            d.text((x, y), word, font=f, fill=c + (255,), stroke_width=stroke,
                   stroke_fill=stroke_rgb + (255,))
            x += f.getlength(word + " ")
    return im


# ----------------------------------------------------------------- assets ---
class Assets:
    def __init__(self):
        self.poses = json.loads((ROOT / "character" / "poses.json").read_text())
        self._cache: dict = {}

    def load(self, kind: str, name: str) -> tuple[Image.Image, dict]:
        key = (kind, name)
        if key not in self._cache:
            if kind == "pose":
                meta = self.poses["poses"][name]
                im = Image.open(ROOT / "character" / "poses" / f"{name}.png").convert("RGBA")
            elif kind == "character":   # secondary characters: character/<char>/<pose>.png
                char, pose = name.split("/")
                meta_all = json.loads((ROOT / "character" / char / "poses.json").read_text())
                meta = dict(meta_all["poses"][pose])
                meta["ref_face_w"] = meta_all.get("ref_face_w", 310)
                meta["ref_height"] = meta_all.get("ref_height", 700)
                im = Image.open(ROOT / "character" / char / "poses" / f"{pose}.png").convert("RGBA")
            else:
                p = ROOT / "assets" / "library" / f"{name}.png"
                if not p.exists():
                    raise FileNotFoundError(f"missing asset: {p}")
                im = Image.open(p).convert("RGBA")
                meta = {}
            self._cache[key] = (im, meta)
        return self._cache[key]

    @lru_cache(maxsize=2048)
    def scaled(self, kind: str, name: str, height: int, flip: bool = False) -> Image.Image:
        im, _ = self.load(kind, name)
        r = height / im.height
        out = im.resize((max(1, round(im.width * r)), max(1, height)), Image.LANCZOS)
        return out.transpose(Image.FLIP_LEFT_RIGHT) if flip else out


# ------------------------------------------------------------- timeline ---
@dataclass
class Words:
    items: list

    def t(self, idx: int, edge: str = "s") -> float:
        idx = max(0, min(idx, len(self.items) - 1))
        return self.items[idx][edge]


def resolve_time(spec, words: Words, scene_t0: float, default: float) -> float:
    """spec may be: None, {'word':i}, {'word':i,'offset':x}, {'t':x} (scene-relative), number (scene-relative)."""
    if spec is None:
        return default
    if isinstance(spec, (int, float)):
        return scene_t0 + spec
    if "word" in spec:
        return words.t(spec["word"], spec.get("edge", "s")) + spec.get("offset", 0.0)
    if "abs" in spec:
        return spec["abs"]
    return scene_t0 + spec.get("t", 0.0)


def build_timeline(sb: dict, words: Words, audio_dur: float) -> list[dict]:
    scenes = sb["scenes"]
    lead = sb.get("lead", 0.08)
    for i, sc in enumerate(scenes):
        sc["t0"] = 0.0 if i == 0 else max(0.0, words.t(sc["from_word"]) - lead)
    for i, sc in enumerate(scenes):
        sc["t1"] = scenes[i + 1]["t0"] if i + 1 < len(scenes) else audio_dur + sb.get("tail", 0.7)
    for sc in scenes:
        for el in sc.get("elements", []):
            el["_t_in"] = resolve_time(el.get("at"), words, sc["t0"], sc["t0"])
            el["_t_out"] = resolve_time(el.get("until"), words, sc["t0"], sc["t1"])
            if "poses" in el:
                for p in el["poses"]:
                    p["_t"] = resolve_time(p.get("at"), words, sc["t0"], sc["t0"])
            for mv in el.get("moves", []):
                mv["_t"] = resolve_time(mv.get("at"), words, sc["t0"], sc["t0"])
            for em in el.get("emph", []):
                em["_t"] = resolve_time(em.get("at"), words, sc["t0"], sc["t0"])
            if el.get("type") == "counter":
                el["_c_t0"] = el["_t_in"]
        for pu in sc.get("camera", {}).get("punch", []):
            pu["_t"] = resolve_time(pu.get("at"), words, sc["t0"], sc["t0"])
    return scenes


# -------------------------------------------------------------- animation ---
ENTER_DUR = {"pop": 0.32, "fade": 0.25, "slide_left": 0.35, "slide_right": 0.35, "slide_up": 0.35,
             "slide_down": 0.35, "drop": 0.55, "grow_up": 0.45, "zoom": 0.3, "spin": 0.45,
             "stretch": 0.35, "none": 0.0, "typewriter": 0.0}
EXIT_DUR = {"pop": 0.22, "fade": 0.2, "slide_left": 0.3, "slide_right": 0.3, "slide_up": 0.3,
            "slide_down": 0.3, "shrink": 0.22, "none": 0.0}


def anim_state(el: dict, t: float) -> dict | None:
    """Return transform dict {dx,dy,sx,sy,rot,alpha} or None if invisible."""
    t_in, t_out = el["_t_in"], el["_t_out"]
    enter, exit_ = el.get("enter", "pop"), el.get("exit", "none")
    ed = el.get("enter_dur", ENTER_DUR.get(enter, 0.3))
    xd = el.get("exit_dur", EXIT_DUR.get(exit_, 0.2))
    if t < t_in or t >= t_out:
        return None
    st = dict(dx=0.0, dy=0.0, sx=1.0, sy=1.0, rot=0.0, alpha=1.0)
    # --- enter
    if ed > 0 and t < t_in + ed:
        p = clamp((t - t_in) / ed)
        if enter == "pop":
            s = ease_out_back(p, 2.2); st["sx"] = st["sy"] = max(0.0, s)
        elif enter == "fade":
            st["alpha"] = ease_out_cubic(p)
        elif enter == "slide_left":     # comes from the right, moves left
            st["dx"] = (1 - ease_out_cubic(p)) * 700; st["alpha"] = clamp(p * 3)
        elif enter == "slide_right":
            st["dx"] = -(1 - ease_out_cubic(p)) * 700; st["alpha"] = clamp(p * 3)
        elif enter == "slide_up":
            st["dy"] = (1 - ease_out_cubic(p)) * 500; st["alpha"] = clamp(p * 3)
        elif enter == "slide_down":
            st["dy"] = -(1 - ease_out_cubic(p)) * 500; st["alpha"] = clamp(p * 3)
        elif enter == "drop":
            st["dy"] = -(1 - ease_out_bounce(p)) * 700
        elif enter == "grow_up":
            st["sy"] = ease_out_back(p, 1.4); st["sx"] = 1.0
        elif enter == "zoom":
            s = 1.6 - 0.6 * ease_out_cubic(p); st["sx"] = st["sy"] = s; st["alpha"] = clamp(p * 2.5)
        elif enter == "spin":
            st["rot"] = (1 - ease_out_cubic(p)) * -300; s = ease_out_back(p); st["sx"] = st["sy"] = s
        elif enter == "stretch":
            st["sx"] = ease_out_elastic(p); st["sy"] = 2 - st["sx"] if p > 0.15 else p
    # --- exit
    if xd > 0 and t > t_out - xd:
        p = clamp((t - (t_out - xd)) / xd)
        if exit_ in ("pop", "shrink"):
            s = 1 - ease_in_cubic(p); st["sx"] *= s; st["sy"] *= s
        elif exit_ == "fade":
            st["alpha"] *= 1 - p
        elif exit_ == "slide_left":
            st["dx"] -= ease_in_cubic(p) * 800
        elif exit_ == "slide_right":
            st["dx"] += ease_in_cubic(p) * 800
        elif exit_ == "slide_up":
            st["dy"] -= ease_in_cubic(p) * 600
        elif exit_ == "slide_down":
            st["dy"] += ease_in_cubic(p) * 600
    # --- loops
    lt = t - t_in
    loop = el.get("loop")
    if loop == "idle":          # gentle breathing, anchored at the feet
        b = math.sin(lt * 2 * math.pi / 2.6 + el.get("_phase", 0))
        st["sy"] *= 1 + 0.012 * b; st["sx"] *= 1 - 0.006 * b
    elif loop == "float":
        st["dy"] += math.sin(lt * 2 * math.pi / 2.2) * 10
    elif loop == "bob":
        st["dy"] -= abs(math.sin(lt * math.pi * 2.2)) * 14
    elif loop == "wiggle":
        st["rot"] += math.sin(lt * 2 * math.pi * 1.3) * 4
    elif loop == "pulse":
        s = 1 + 0.04 * math.sin(lt * 2 * math.pi * 1.6); st["sx"] *= s; st["sy"] *= s
    elif loop == "shake":
        st["dx"] += math.sin(lt * 70) * 6
    elif loop == "spin":
        st["rot"] += lt * el.get("spin_speed", 90)
    elif loop == "spin_ccw":
        st["rot"] -= lt * el.get("spin_speed", 120)
    elif loop == "walk":        # walking bounce + slight sway
        st["dy"] -= abs(math.sin(lt * math.pi * 3.2)) * 16
        st["rot"] += math.sin(lt * math.pi * 3.2) * 2.5
    # --- emphasis one-shots
    for em in el.get("emph", []):
        d = em.get("dur", 0.45); p = (t - em["_t"]) / d
        if 0 <= p <= 1:
            k = em.get("type", "pulse")
            if k == "pulse":
                s = 1 + 0.18 * math.sin(math.pi * p); st["sx"] *= s; st["sy"] *= s
            elif k == "shake":
                st["dx"] += math.sin(p * 40) * 14 * (1 - p)
            elif k == "jump":
                st["dy"] -= math.sin(math.pi * p) * 70
            elif k == "squash":
                s = math.sin(math.pi * p); st["sy"] *= 1 - 0.15 * s; st["sx"] *= 1 + 0.12 * s
            elif k == "spin":
                st["rot"] += 360 * ease_in_out(p)
            elif k == "tilt":
                st["rot"] += math.sin(math.pi * p) * 12
    return st


def position(el: dict, t: float) -> tuple[float, float, float]:
    """Returns x, y and an extra scale factor driven by 'moves' (each move may set to=[x,y] and/or scale)."""
    x, y = el.get("x", W / 2), el.get("y", GROUND_Y)
    sc = 1.0
    for mv in el.get("moves", []):
        d = mv.get("dur", 0.5)
        p = clamp((t - mv["_t"]) / d) if d > 0 else (1.0 if t >= mv["_t"] else 0.0)
        e = {"linear": lambda q: q, "back": ease_out_back}.get(mv.get("ease", ""), ease_in_out)(p)
        if "to" in mv:
            tx, ty = mv["to"]
            x, y = x + (tx - x) * e, y + (ty - y) * e
        if "scale" in mv:
            sc = sc + (mv["scale"] - sc) * e
    return x, y, sc


# ----------------------------------------------------------- element draw ---
def current_pose(el, t):
    pose, t_change = el.get("pose", "neutral"), el["_t_in"]
    for p in el.get("poses", []):
        if t >= p["_t"]:
            pose, t_change = p["pose"], p["_t"]
    return pose, t_change


def element_sprite(el: dict, t: float, assets: Assets, words: Words):
    """Return (sprite, anchor_x_frac, anchor_y_frac) for the element at time t."""
    typ = el.get("type", "image")
    if typ in ("character", "secondary"):
        pose, tc = current_pose(el, t)
        kind = "pose" if typ == "character" else "character"
        name = pose if typ == "character" else f"{el['char']}/{pose}"
        _, meta = assets.load(kind, name)
        # normalise by face width so every pose has the same head size
        base_h = el.get("h", 470)
        ref_face = assets.poses.get("ref_face_w", 310) if typ == "character" else meta.get("ref_face_w", 310)
        ref_h = assets.poses.get("ref_height", 700) if typ == "character" else meta.get("ref_height", 700)
        ref_face = ref_face * el.get("face_scale", 1.0)
        im0, _ = assets.load(kind, name)
        k = (ref_face / meta.get("face_w", ref_face)) * meta.get("scale", 1.0)
        h = int(round(base_h * (im0.height / ref_h) * k))
        spr = assets.scaled(kind, name, max(8, h), el.get("flip", False))
        ax = meta.get("anchor_x", 0.5)
        if el.get("flip"):
            ax = 1 - ax
        # pose-change squash/pop
        el["_pose_pop"] = clamp((t - tc) / 0.22) if tc > el["_t_in"] else 1.0
        return spr, ax, 1.0
    if typ == "image":
        spr = assets.scaled("asset", el["asset"], int(el.get("h", 300)), el.get("flip", False))
        return spr, 0.5, (1.0 if el.get("anchor", "bottom") == "bottom" else 0.5)
    if typ in ("text", "counter", "kinetic"):
        style = dict(TEXT_STYLES.get(el.get("style", "label")))
        for k in ("font", "size", "color"):
            if k in el:
                style[k] = el[k]
        if typ == "text":
            txt = el["text"]
        elif typ == "counter":
            d = el.get("dur", 1.0)
            p = ease_out_cubic(clamp((t - el["_c_t0"]) / d))
            v = el.get("from", 0) + (el["to"] - el.get("from", 0)) * p
            dec = el.get("decimals", 0)
            num = f"{v:,.{dec}f}".replace(",", " ").replace(".", ",") if dec else f"{round(v):,}".replace(",", " ")
            txt = f"{el.get('prefix', '')}{num}{el.get('suffix', '')}"
        else:   # kinetic: reveal narration words as they are spoken
            toks = el.get("tokens")
            i0, i1 = el["words"]
            shown = []
            for j, idx in enumerate(range(i0, i1 + 1)):
                if t >= words.t(idx) - 0.03:
                    shown.append(toks[j] if toks and j < len(toks) else words.items[idx]["w"])
            txt = " ".join(shown) if shown else ""
            if not txt:
                return None, 0.5, 0.5
        spr = text_sprite(txt, style["font"], int(style["size"]), color(style["color"]),
                          int(el.get("max_w", 900)), int(el.get("stroke", 0)),
                          color(el.get("stroke_color", "white")), el.get("align", "center"),
                          tuple(el.get("highlight", [])))
        ay = 0.0 if typ == "kinetic" else 0.5   # kinetic grows downward from its top
        return spr, 0.5, ay
    if typ == "shape":
        return shape_sprite(el, t), 0.5, el.get("anchor_y", 0.5)
    raise ValueError(f"unknown element type {typ}")


def shape_sprite(el, t):
    kind = el.get("shape", "box")
    lw = el.get("line", 8)
    c = color(el.get("color", "ink")) + (255,)
    if kind in ("box", "card"):
        w, h = el.get("w", 220), el.get("h", 220)
        im = Image.new("RGBA", (w + lw * 2, h + lw * 2), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        fill = color(el["fill"]) + (255,) if "fill" in el else None
        d.rounded_rectangle((lw, lw, w + lw, h + lw), radius=el.get("radius", 18), outline=c, width=lw, fill=fill)
        return im
    if kind == "bar":   # vertical bar growing from the bottom
        w, hmax = el.get("w", 120), el.get("h", 400)
        g = el.get("grow", 0.8)
        p = ease_out_cubic(clamp((t - el["_t_in"]) / g))
        h = max(2, int(hmax * p))
        im = Image.new("RGBA", (w + lw * 2, hmax + lw * 2), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((lw, hmax - h + lw, w + lw, hmax + lw), radius=12,
                            fill=color(el.get("fill", "teal")) + (255,), outline=c, width=lw)
        return im
    if kind == "arrow":  # hand-drawn style arrow pointing down by default; rotate with 'angle'
        L, wd = el.get("length", 160), el.get("width", 70)
        im = Image.new("RGBA", (wd + 20, L + 20), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        cx = (wd + 20) / 2
        shaft = wd * 0.38
        pts = [(cx - shaft / 2, 10), (cx + shaft / 2, 10), (cx + shaft / 2, L * 0.55), (cx + wd / 2, L * 0.55),
               (cx, L + 10), (cx - wd / 2, L * 0.55), (cx - shaft / 2, L * 0.55)]
        d.polygon(pts, fill=color(el.get("fill", "red")) + (255,), outline=c, width=5)
        return im.rotate(el.get("angle", 0), expand=True, resample=Image.BICUBIC)
    if kind == "line":
        L = el.get("length", 600)
        im = Image.new("RGBA", (L, lw + 4), (0, 0, 0, 0))
        ImageDraw.Draw(im).rounded_rectangle((0, 2, L, lw + 2), radius=lw // 2, fill=c)
        return im
    if kind == "cross":  # big red X (strike)
        s = el.get("size", 260)
        im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        cc = color(el.get("color", "red")) + (255,)
        d.line((20, 20, s - 20, s - 20), fill=cc, width=lw * 2)
        d.line((s - 20, 20, 20, s - 20), fill=cc, width=lw * 2)
        return im
    raise ValueError(kind)


def transform(spr: Image.Image, st: dict) -> Image.Image:
    sx, sy, rot, a = st["sx"], st["sy"], st["rot"], st["alpha"]
    if sx <= 0.01 or sy <= 0.01 or a <= 0.01:
        return None
    if abs(sx - 1) > 0.004 or abs(sy - 1) > 0.004:
        spr = spr.resize((max(1, int(spr.width * sx)), max(1, int(spr.height * sy))), Image.BILINEAR)
    if abs(rot) > 0.2:
        spr = spr.rotate(-rot, expand=True, resample=Image.BICUBIC)
    if a < 0.995:
        spr = spr.copy()
        spr.putalpha(spr.getchannel("A").point(lambda v: int(v * a)))
    return spr


# ------------------------------------------------------------ captions -----
def caption_chunks(words: Words, max_words=3, max_chars=20) -> list[dict]:
    out, cur = [], []
    for i, w in enumerate(words.items):
        cur.append(i)
        text = " ".join(words.items[j]["w"] for j in cur)
        end_punct = w["w"][-1:] in ".?!…,:;"
        nxt_gap = (words.items[i + 1]["s"] - w["e"]) if i + 1 < len(words.items) else 9
        if len(cur) >= max_words or len(text) >= max_chars or end_punct or nxt_gap > 0.35:
            out.append({"idx": cur, "s": words.items[cur[0]]["s"], "e": w["e"], "text": text})
            cur = []
    if cur:
        out.append({"idx": cur, "s": words.items[cur[0]]["s"], "e": words.items[cur[-1]]["e"],
                    "text": " ".join(words.items[j]["w"] for j in cur)})
    # extend each chunk until next one starts (no flicker), max +0.5s
    for a, b in zip(out, out[1:]):
        a["e"] = min(b["s"], a["e"] + 0.5)
    return out


def draw_caption(frame: Image.Image, chunks: list, t: float, words: Words, cfg: dict, hidden: list):
    for (h0, h1) in hidden:
        if h0 <= t < h1:
            return
    for ch in chunks:
        if ch["s"] - 0.02 <= t < ch["e"]:
            # active word = last word already started
            active = max([j for j in ch["idx"] if words.items[j]["s"] <= t + 0.02] or [ch["idx"][0]])
            f = font("Bold", cfg.get("size", 64))
            toks = [words.items[j]["w"] for j in ch["idx"]]
            space = f.getlength(" ")
            widths = [f.getlength(x) for x in toks]
            total = sum(widths) + space * (len(toks) - 1)
            x = W / 2 - total / 2
            y = cfg.get("y", CAPTION_Y) - f.getmetrics()[0] / 2 - 6
            # pop-in of the chunk
            p = clamp((t - ch["s"]) / 0.12)
            d = ImageDraw.Draw(frame)
            keyset = cfg.get("keywords_idx", set())
            for j, tok, wd in zip(ch["idx"], toks, widths):
                is_key = j in keyset
                col = PALETTE["teal"] if (j == active or is_key) else PALETTE["ink"]
                dy = (1 - ease_out_back(p)) * 18
                d.text((x, y + dy), tok, font=f, fill=col, stroke_width=6, stroke_fill=(255, 255, 255))
                x += wd + space
            return


# --------------------------------------------------------------- frame -----
class Renderer:
    def __init__(self, prod: Path, sb: dict, words: Words, audio_dur: float):
        self.prod, self.sb, self.words = prod, sb, words
        self.assets = Assets()
        self.scenes = build_timeline(sb, words, audio_dur)
        self.duration = self.scenes[-1]["t1"]
        cap = sb.get("captions", {})
        self.caption_cfg = dict(cap)
        self.caption_cfg["keywords_idx"] = set(cap.get("keywords_idx", []))
        self.chunks = caption_chunks(words, cap.get("max_words", 3), cap.get("max_chars", 20)) if cap.get("enabled", True) else []
        self.hidden = [(sc["t0"], sc["t1"]) for sc in self.scenes if sc.get("captions") is False]
        for sc in self.scenes:
            for k, el in enumerate(sc.get("elements", [])):
                el.setdefault("_phase", k * 1.7)

    # ---- full-scene backgrounds (format "full_scene": one illustration per shot) ----
    def background(self, sc: dict, t: float) -> Image.Image | None:
        bg = sc.get("background")
        if not bg:
            return None
        if not hasattr(self, "_bg_cache"):
            self._bg_cache = {}
        Q = 1.25                               # keep extra pixels so zooms stay sharp
        if "video" in bg:                      # animated shot: pick the frame for this time
            fdir = video_frames_dir(self.prod, bg["video"])
            n = len(list(fdir.glob("*.jpg")))
            k = min(n, max(1, int((t - sc["t0"]) * bg.get("rate", 1.0) * FPS) + 1 + int(bg.get("start", 0) * FPS)))
            key = f"{bg['video']}#{k}"
            if key not in self._bg_cache:
                for kk in [x for x in self._bg_cache if x.startswith(bg["video"] + "#")]:
                    del self._bg_cache[kk]
                self._bg_cache[key] = Image.open(fdir / f"{k:05d}.jpg").convert("RGB")
        else:
            key = bg["image"]
        if key not in self._bg_cache:
            im = Image.open(self.prod / key).convert("RGB")
            r = max(W / im.width, H / im.height) * Q
            self._bg_cache[key] = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
        im = self._bg_cache[key]
        kb = bg.get("kenburns", {"zoom": [1.0, 1.06]})
        p = clamp((t - sc["t0"]) / max(0.01, sc["t1"] - sc["t0"]))
        e = ease_in_out(p) if kb.get("ease", "inout") == "inout" else p
        z0, z1 = kb.get("zoom", [1.0, 1.06])
        z = max(1.0, z0 + (z1 - z0) * e)
        (px0, py0), (px1, py1) = kb.get("pan", [[0, 0], [0, 0]])
        fx, fy = kb.get("focus", [0.5, 0.5])        # focal point (fraction of image)
        cw, ch = min(W * Q / z, im.width), min(H * Q / z, im.height)
        cx = fx * im.width + (px0 + (px1 - px0) * e) * Q
        cy = fy * im.height + (py0 + (py1 - py0) * e) * Q
        cx = min(max(cx, cw / 2), im.width - cw / 2)
        cy = min(max(cy, ch / 2), im.height - ch / 2)
        # punch-in on cut (very short) for energy, like the reference's hard cuts
        return im.resize((W, H), Image.BICUBIC, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))

    def draw_title(self, canvas: Image.Image, t: float):
        ti = self.sb.get("title")
        if not ti or t >= ti.get("until", 4.0):
            return
        y = ti.get("y", 200)
        for k, line in enumerate(ti["lines"]):
            p = clamp((t - k * 0.08) / 0.25)
            if p <= 0:
                continue
            spr = text_sprite(line["text"], ti.get("font", "BlackItalic"), int(ti.get("size", 96)), color(line.get("color", "#FFD60A")),
                              1000, int(ti.get("stroke", 9)), (0, 0, 0))
            sc_ = ease_out_back(p, 2.0)
            if sc_ != 1:
                spr = spr.resize((max(1, int(spr.width * sc_)), max(1, int(spr.height * sc_))), Image.BILINEAR)
            canvas.paste(spr, (int(W / 2 - spr.width / 2), int(y - spr.height / 2)), spr)
            y += int(ti.get("size", 96) * 1.12)

    def draw_word_caption(self, canvas: Image.Image, t: float):
        cfg = self.caption_cfg
        items = self.words.items
        cur = None
        for i, w in enumerate(items):
            nxt = items[i + 1]["s"] if i + 1 < len(items) else w["e"] + 0.4
            if w["s"] - 0.02 <= t < max(nxt, w["e"]):
                cur = (i, w)
                break
        if cur is None:
            return
        i, w = cur
        txt = w["w"].upper() if cfg.get("upper", True) else w["w"]
        txt = txt.strip("«»\u00a0 ")
        p = clamp((t - w["s"]) / 0.09)
        col = color(cfg.get("color", "#FFE14D"))
        if i in cfg.get("keywords_idx", set()):
            col = color(cfg.get("key_color", "#7CFF6B"))
        spr = text_sprite(txt, cfg.get("font", "BlackItalic"), int(cfg.get("size", 88)), col, 1000,
                          int(cfg.get("stroke", 8)), (0, 0, 0))
        s_ = 0.82 + 0.18 * ease_out_back(p, 2.4)
        spr = spr.resize((max(1, int(spr.width * s_)), max(1, int(spr.height * s_))), Image.BILINEAR)
        y = cfg.get("y", 1180)
        canvas.paste(spr, (int(W / 2 - spr.width / 2), int(y - spr.height / 2)), spr)

    def scene_at(self, t):
        for sc in self.scenes:
            if sc["t0"] <= t < sc["t1"]:
                return sc
        return self.scenes[-1]

    def frame(self, t: float) -> Image.Image:
        sc = self.scene_at(t)
        canvas = self.background(sc, t) or Image.new("RGB", (W, H), BG)
        # scene transition offset
        trans = sc.get("transition", "cut")
        st_t = t - sc["t0"]
        gdx = gdy = 0.0
        gscale = 1.0
        if trans == "slide_right" and st_t < 0.22:
            gdx = -(1 - ease_out_cubic(st_t / 0.22)) * 380
        elif trans == "slide" and st_t < 0.22:
            gdx = (1 - ease_out_cubic(st_t / 0.22)) * 380
        elif trans == "zoom" and st_t < 0.25:
            gscale = 1.12 - 0.12 * ease_out_cubic(st_t / 0.25)
        elif trans == "rise" and st_t < 0.25:
            gdy = (1 - ease_out_cubic(st_t / 0.25)) * 160

        layers = sorted(enumerate(sc.get("elements", [])), key=lambda e: (e[1].get("z", 0), e[0]))
        for _, el in layers:
            st = anim_state(el, t)
            if st is None:
                continue
            got = element_sprite(el, t, self.assets, self.words)
            spr, ax, ay = got
            if spr is None:
                continue
            if el.get("type") in ("character", "secondary"):
                pp = el.get("_pose_pop", 1.0)
                if pp < 1.0:   # little squash & stretch when pose changes
                    s = math.sin(math.pi * pp)
                    st["sy"] *= 1 + 0.07 * s
                    st["sx"] *= 1 - 0.05 * s
            x, y, msc = position(el, t)
            if msc != 1.0:
                st["sx"] *= msc
                st["sy"] *= msc
            spr2 = transform(spr, st)
            if spr2 is None:
                continue
            x += st["dx"] + gdx
            y += st["dy"] + gdy
            # anchor: keep anchor point fixed even when scaled/rotated
            px = int(round(x - spr2.width * ax))
            py = int(round(y - spr2.height * ay))
            canvas.paste(spr2, (px, py), spr2)

        # camera: slow push + punches
        cam = sc.get("camera", self.sb.get("camera_default", {}))
        z0, z1 = cam.get("zoom", [1.0, 1.0])
        sp = clamp(st_t / max(0.01, sc["t1"] - sc["t0"]))
        z = (z0 + (z1 - z0) * ease_in_out(sp)) * gscale
        for pu in cam.get("punch", []):
            d = pu.get("dur", 0.35)
            q = (t - pu["_t"]) / d
            if 0 <= q <= 1:
                z *= 1 + pu.get("amount", 0.06) * math.sin(math.pi * q) ** 0.6
            elif q > 1 and pu.get("hold"):
                z *= 1 + pu.get("amount", 0.06) * 0.5
        if abs(z - 1) > 0.002:
            cx, cy = cam.get("center", [W / 2, 860])
            cw, chh = W / z, H / z
            box = (cx - cw * (cx / W), cy - chh * (cy / H), cx + cw * (1 - cx / W), cy + chh * (1 - cy / H))
            canvas = canvas.resize((W, H), Image.BICUBIC, box=box)

        if self.caption_cfg.get("mode") == "word":
            if not any(h0 <= t < h1 for h0, h1 in self.hidden):
                self.draw_word_caption(canvas, t)
        elif self.chunks:
            draw_caption(canvas, self.chunks, t, self.words, self.caption_cfg, self.hidden)
        self.draw_title(canvas, t)
        if self.sb.get("footnote") and t >= self.sb["footnote"].get("from", 0) and t < self.sb["footnote"].get("to", 1e9):
            fn = self.sb["footnote"]
            spr = text_sprite(fn["text"], "Medium", fn.get("size", 28), PALETTE["grey"], fn.get("max_w", 1010))
            canvas.paste(spr, (int(W / 2 - spr.width / 2), int(fn.get("y", 1300))), spr)
        return canvas


def video_frames_dir(prod: Path, video: str) -> Path:
    return prod / "build" / ("frames_" + Path(video).stem)


def prepare_videos(prod: Path, sb: dict) -> None:
    """Extract animated-shot videos to 30 fps JPEG frames covering 1.25x the canvas (once)."""
    for sc in sb["scenes"]:
        v = sc.get("background", {}).get("video")
        if not v:
            continue
        d = video_frames_dir(prod, v)
        if d.exists() and any(d.iterdir()):
            continue
        d.mkdir(parents=True, exist_ok=True)
        cw, ch = int(W * 1.25), int(H * 1.25)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(prod / v), "-vf",
                        f"fps={FPS},scale={cw}:{ch}:force_original_aspect_ratio=increase:flags=lanczos,crop={cw}:{ch}",
                        "-q:v", "2", str(d / "%05d.jpg")], check=True)


# -------------------------------------------------------------- workers ----
_R: Renderer | None = None


def _init(prod, sb, words, dur):
    global _R
    _R = Renderer(Path(prod), sb, Words(words), dur)


def _render_chunk(args):
    k, f0, f1, out = args
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
           "-pix_fmt", "yuv420p", "-profile:v", "high", "-g", "60", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(f0, f1):
        p.stdin.write(_R.frame(f / FPS).tobytes())
    p.stdin.close()
    p.wait()
    return out


def render(prod: Path, workers: int = 4, t_start: float = 0, t_end: float | None = None,
           out_name: str = "video_silent.mp4") -> Path:
    sb = json.loads((prod / "storyboard.json").read_text())
    words = json.loads((prod / "words.json").read_text())["words"]
    audio_dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
         str(prod / "audio" / "voice.mp3")]).decode().strip())
    prepare_videos(prod, sb)
    r = Renderer(prod, json.loads(json.dumps(sb)), Words(words), audio_dur)
    total = int(math.ceil((t_end or r.duration) * FPS))
    first = int(t_start * FPS)
    tmp = prod / "build"
    tmp.mkdir(exist_ok=True)
    n = max(1, workers)
    step = math.ceil((total - first) / n)
    jobs = [(k, first + k * step, min(total, first + (k + 1) * step), str(tmp / f"seg_{k:02d}.mp4"))
            for k in range(n) if first + k * step < total]
    with Pool(len(jobs), initializer=_init, initargs=(str(prod), sb, words, audio_dur)) as pool:
        segs = pool.map(_render_chunk, jobs)
    lst = tmp / "segs.txt"
    lst.write_text("".join(f"file '{Path(s).name}'\n" for s in segs))
    out = prod / out_name
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-c", "copy", str(out)], check=True)
    meta = {"duration": r.duration, "frames": total - first,
            "scenes": [{"id": s.get("id"), "t0": round(s["t0"], 3), "t1": round(s["t1"], 3)} for s in r.scenes]}
    (prod / "build" / "timeline.json").write_text(json.dumps(meta, indent=1))
    return out


def still(prod: Path, t: float, out: Path):
    sb = json.loads((prod / "storyboard.json").read_text())
    words = json.loads((prod / "words.json").read_text())["words"]
    prepare_videos(prod, sb)
    r = Renderer(prod, sb, Words(words), words[-1]["e"])
    r.frame(t).save(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("prod")
    ap.add_argument("--workers", type=int, default=os.cpu_count() or 4)
    ap.add_argument("--start", type=float, default=0)
    ap.add_argument("--end", type=float, default=None)
    ap.add_argument("--still", type=float, nargs="*", help="render still frames at these times")
    a = ap.parse_args()
    prod = Path(a.prod)
    if a.still:
        (prod / "build").mkdir(exist_ok=True)
        for t in a.still:
            still(prod, t, prod / "build" / f"still_{t:06.2f}.png")
            print(prod / "build" / f"still_{t:06.2f}.png")
        sys.exit()
    print(render(prod, a.workers, a.start, a.end))
