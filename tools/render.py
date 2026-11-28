#!/usr/bin/env python3
"""
OG GANG — moteur de rendu vidéo explicative 9:16.

Lit un fichier edit.json (voir tools/EDIT_FORMAT.md), compose chaque image avec
Pillow, l'envoie à FFmpeg, puis mixe la voix off (+ musique/SFX optionnels) et
incruste les sous-titres SRT dans la zone de sécurité TikTok.

Usage :
    python3 tools/render.py projects/<slug>/edit.json [-o exports/<slug>.mp4]
            [--preview]        # 540x960, 15 fps : rendu rapide de contrôle
            [--frames 0,3.5]   # exporte seulement des PNG à ces instants (s)
"""
import argparse, json, math, os, re, subprocess, sys
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = {
    600: os.path.join(ROOT, "assets/fonts/montserrat-latin-600-normal.woff"),
    700: os.path.join(ROOT, "assets/fonts/montserrat-latin-700-normal.woff"),
    800: os.path.join(ROOT, "assets/fonts/montserrat-latin-800-normal.woff"),
}
FALLBACK_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# Palette à intention (voir visual_style/color_palette.md)
PALETTE = {
    "ink": (17, 17, 17), "black": (17, 17, 17), "white": (255, 255, 255),
    "gain": (22, 178, 45), "green": (22, 178, 45),
    "loss": (224, 27, 45), "red": (224, 27, 45),
    "focus": (255, 196, 0), "yellow": (255, 196, 0),
    "info": (40, 110, 230), "blue": (40, 110, 230),
    "muted": (140, 140, 140), "grey": (140, 140, 140),
    "paper": (255, 255, 255),
}

# Base de conception : 1080x1920. Tout est exprimé dans ce repère.
BASE_W, BASE_H = 1080, 1920
SUB_Y = 1330          # centre vertical des sous-titres (au-dessus de l'UI TikTok)
SUB_MAX_W = 860       # largeur max (évite la colonne d'icônes à droite)


def color(c, alpha=255):
    if isinstance(c, (list, tuple)):
        return tuple(c[:3]) + (alpha,)
    if isinstance(c, str) and c.startswith("#"):
        c = c.lstrip("#")
        return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + (alpha,)
    return PALETTE.get(c, PALETTE["ink"]) + (alpha,)


@lru_cache(maxsize=64)
def font(size, weight=700):
    path = FONTS.get(weight, FONTS[700])
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.truetype(FALLBACK_FONT, size)


# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out(t):
    return 1 - (1 - t) ** 3


def ease_in_out(t):
    return 3 * t * t - 2 * t * t * t


def back_out(t, s=1.9):
    t -= 1
    return t * t * ((s + 1) * t + s) + 1


def bounce_out(t):
    n, d = 7.5625, 2.75
    if t < 1 / d:
        return n * t * t
    if t < 2 / d:
        t -= 1.5 / d
        return n * t * t + 0.75
    if t < 2.5 / d:
        t -= 2.25 / d
        return n * t * t + 0.9375
    t -= 2.625 / d
    return n * t * t + 0.984375


# ---------------------------------------------------------------- animation state
def anim_state(layer, t, scene_dur):
    """Retourne (visible, alpha, scale, dx, dy, rot) pour un calque au temps t (relatif scène)."""
    t_in = layer.get("in", 0.0)
    t_out = layer.get("out", None)
    if t_out is None:
        t_out = scene_dur
    if t < t_in or t > t_out + 1e-6:
        return None
    alpha, scale, dx, dy, rot = 1.0, 1.0, 0.0, 0.0, 0.0
    d_in = layer.get("enter_dur", 0.3)
    p = clamp((t - t_in) / d_in) if d_in > 0 else 1.0
    enter = layer.get("enter", "pop")
    off = layer.get("enter_offset", 420)
    if enter == "pop":
        scale = back_out(p) if p < 1 else 1.0
        alpha = clamp(p * 3)
    elif enter == "fade":
        alpha = ease_out(p)
    elif enter in ("slide_left", "slide_right", "slide_up", "slide_down"):
        e = ease_out(p)
        sx = {"slide_left": off, "slide_right": -off}.get(enter, 0)
        sy = {"slide_up": off, "slide_down": -off}.get(enter, 0)
        dx += sx * (1 - e)
        dy += sy * (1 - e)
        alpha = clamp(p * 2.5)
    elif enter == "drop":
        dy -= off * (1 - bounce_out(p))
        alpha = clamp(p * 4)
    elif enter == "grow":
        scale = ease_out(p)
    # enter == "none" -> apparition sèche

    exit_ = layer.get("exit")
    d_out = layer.get("exit_dur", 0.25)
    if exit_ and t > t_out - d_out:
        q = clamp((t - (t_out - d_out)) / d_out)
        if exit_ == "fade":
            alpha *= 1 - q
        elif exit_ == "pop":
            scale *= 1 - ease_in_out(q)
        elif exit_ in ("slide_left", "slide_right", "slide_up", "slide_down"):
            sx = {"slide_left": -off, "slide_right": off}.get(exit_, 0)
            sy = {"slide_up": -off, "slide_down": off}.get(exit_, 0)
            dx += sx * ease_in_out(q)
            dy += sy * ease_in_out(q)
            alpha *= 1 - q * 0.5

    # Mouvement continu : déplacement linéaire sur la durée de vie (marche, glissé)
    mv = layer.get("move")
    if mv:
        m0, m1 = mv.get("from", t_in), mv.get("to", t_out)
        k = ease_in_out(clamp((t - m0) / max(1e-3, m1 - m0)))
        dx += mv.get("dx", 0) * k
        dy += mv.get("dy", 0) * k
    life = t - t_in
    if layer.get("bob"):  # respiration / idle
        dy += math.sin(life * 2 * math.pi * 0.8) * layer.get("bob_amp", 6)
    if layer.get("wiggle"):  # réaction comique : balancement
        rot += math.sin(life * 2 * math.pi * layer.get("wiggle_hz", 3)) * layer.get("wiggle_deg", 4)
    if layer.get("shake"):  # choc : tremblement bref
        sd = layer.get("shake_dur", 0.4)
        if life < sd:
            amp = layer.get("shake_amp", 10) * (1 - life / sd)
            dx += math.sin(life * 90) * amp
    if layer.get("hop"):  # saut
        hp = layer.get("hop_period", 0.6)
        dy -= abs(math.sin(life * math.pi / hp)) * layer.get("hop_amp", 40)
    if layer.get("pulse"):  # mise en évidence
        scale *= 1 + 0.06 * (0.5 + 0.5 * math.sin(life * 2 * math.pi * 1.5))
    rot += layer.get("rotate", 0)
    return alpha, scale, dx, dy, rot


# ---------------------------------------------------------------- calques
_img_cache = {}


def load_image(path, height=None, width=None, flip=False):
    key = (path, height, width, flip)
    if key in _img_cache:
        return _img_cache[key]
    im = Image.open(path).convert("RGBA")
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if height or width:
        r = (height / im.height) if height else (width / im.width)
        im = im.resize((max(1, round(im.width * r)), max(1, round(im.height * r))), Image.LANCZOS)
    _img_cache[key] = im
    return im


def paste_transformed(canvas, im, cx, cy, alpha, scale, rot, anchor="center"):
    if alpha <= 0.01 or scale <= 0.01:
        return
    if abs(scale - 1) > 1e-3:
        im = im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))), Image.BILINEAR)
    if abs(rot) > 0.05:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 0.999:
        a = im.getchannel("A").point(lambda v: int(v * alpha))
        im = im.copy()
        im.putalpha(a)
    if anchor == "bottom":  # pieds au sol : y = ligne de sol
        x, y = round(cx - im.width / 2), round(cy - im.height)
    else:
        x, y = round(cx - im.width / 2), round(cy - im.height / 2)
    canvas.alpha_composite(im, (x, y)) if x >= 0 and y >= 0 and x + im.width <= canvas.width and y + im.height <= canvas.height \
        else canvas.paste(im, (x, y), im)


def text_image(txt, size, weight, fill, stroke=0, stroke_fill="white", max_w=None, align="center", spacing=8):
    f = font(size, weight)
    lines = wrap(txt, f, max_w) if max_w else txt.split("\n")
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    boxes = [d.textbbox((0, 0), ln, font=f, stroke_width=stroke) for ln in lines]
    lh = max(b[3] - b[1] for b in boxes) if boxes else size
    w = max(b[2] - b[0] for b in boxes) if boxes else 1
    h = lh * len(lines) + spacing * (len(lines) - 1)
    im = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    y = 4
    for ln, b in zip(lines, boxes):
        lw = b[2] - b[0]
        x = 4 + {"center": (w - lw) / 2, "left": 0, "right": w - lw}[align]
        d.text((x - b[0], y - b[1]), ln, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
        y += lh + spacing
    return im


def wrap(txt, f, max_w):
    out = []
    for para in txt.split("\n"):
        words, cur = [w for w in para.split(" ") if w], ""
        for w in words:
            test = (cur + " " + w).strip()
            if f.getlength(test) <= max_w or not cur:
                cur = test
            else:
                out.append(cur)
                cur = w
        out.append(cur)
    return out


def draw_arrow(canvas, p0, p1, prog, col, width):
    if prog <= 0:
        return
    x0, y0 = p0
    x1, y1 = x0 + (p1[0] - x0) * prog, y0 + (p1[1] - y0) * prog
    d = ImageDraw.Draw(canvas)
    ang = math.atan2(y1 - y0, x1 - x0)
    head = width * 2.6
    bx, by = x1 - math.cos(ang) * head * 0.8, y1 - math.sin(ang) * head * 0.8
    d.line([(x0, y0), (bx, by)], fill=col, width=width)
    left = (x1 - head * math.cos(ang - 0.5), y1 - head * math.sin(ang - 0.5))
    right = (x1 - head * math.cos(ang + 0.5), y1 - head * math.sin(ang + 0.5))
    d.polygon([(x1, y1), left, right], fill=col)


def render_layer(canvas, L, t, scene_dur, project_dir):
    st = anim_state(L, t, scene_dur)
    if st is None:
        return
    alpha, scale, dx, dy, rot = st
    x, y = L.get("x", BASE_W / 2) + dx, L.get("y", BASE_H / 2) + dy
    kind = L.get("type", "image")
    anchor = L.get("anchor", "center")
    if kind == "image":
        src = L["src"] if os.path.isabs(L["src"]) else os.path.join(project_dir, L["src"])
        im = load_image(src, L.get("h"), L.get("w"), L.get("flip", False))
        paste_transformed(canvas, im, x, y, alpha, scale, rot, anchor)
    elif kind in ("text", "counter"):
        if kind == "counter":
            p = ease_out(clamp((t - L.get("in", 0)) / L.get("count_dur", 0.8)))
            v = L.get("from", 0) + (L["to"] - L.get("from", 0)) * p
            num = f"{v:,.{L.get('decimals', 0)}f}".replace(",", L.get("thousands", " "))
            txt = f"{L.get('prefix', '')}{num}{L.get('suffix', '')}"
        else:
            txt = L["text"]
            if L.get("reveal") == "words":  # apparition mot par mot (mécanique de la référence)
                words = txt.split(" ")
                n = 1 + int((t - L.get("in", 0)) / L.get("word_dur", 0.18))
                txt = " ".join(words[:max(1, min(n, len(words)))])
        im = text_image(txt, L.get("size", 64), L.get("weight", 700), color(L.get("color", "ink")),
                        L.get("stroke", 0), color(L.get("stroke_color", "white")), L.get("max_w", 900),
                        L.get("align", "center"))
        paste_transformed(canvas, im, x, y, alpha, scale, rot)
    elif kind == "arrow":
        p = ease_out(clamp((t - L.get("in", 0)) / L.get("enter_dur", 0.35)))
        a = (L["from"][0] + dx, L["from"][1] + dy)
        b = (L["to"][0] + dx, L["to"][1] + dy)
        draw_arrow(canvas, a, b, p, color(L.get("color", "loss"), int(255 * alpha)), L.get("width", 16))
    elif kind == "box":  # cadre « Société », « Gouvernement »…
        w, h = L.get("w", 220), L.get("h", 220)
        im = Image.new("RGBA", (w + 10, h + 10), (0, 0, 0, 0))
        ImageDraw.Draw(im).rectangle([5, 5, w + 4, h + 4], outline=color(L.get("color", "ink")),
                                     width=L.get("border", 7), fill=color(L.get("fill", "white")))
        paste_transformed(canvas, im, x, y, alpha, scale, rot)
        if L.get("label"):
            lab = text_image(L["label"], L.get("label_size", 46), 700, color("ink"))
            paste_transformed(canvas, lab, x, y - h / 2 - 40, alpha, scale, 0)
    elif kind == "circle":  # entourer un élément
        r = L.get("r", 120)
        p = ease_out(clamp((t - L.get("in", 0)) / L.get("enter_dur", 0.4)))
        d = ImageDraw.Draw(canvas)
        d.arc([x - r, y - r * 0.8, x + r, y + r * 0.8], -90, -90 + 360 * p,
              fill=color(L.get("color", "loss"), int(255 * alpha)), width=L.get("width", 10))
    elif kind == "cross":  # barrer (erreur / annulé)
        s = L.get("size", 200)
        p = ease_out(clamp((t - L.get("in", 0)) / L.get("enter_dur", 0.3)))
        d = ImageDraw.Draw(canvas)
        c = color(L.get("color", "loss"), int(255 * alpha))
        w = L.get("width", 18)
        d.line([(x - s / 2, y - s / 2), (x - s / 2 + s * min(1, p * 2), y - s / 2 + s * min(1, p * 2))], fill=c, width=w)
        if p > 0.5:
            q = (p - 0.5) * 2
            d.line([(x + s / 2, y - s / 2), (x + s / 2 - s * q, y - s / 2 + s * q)], fill=c, width=w)


# ---------------------------------------------------------------- sous-titres
def parse_srt(path):
    if not path or not os.path.exists(path):
        return []
    blocks = re.split(r"\n\s*\n", open(path, encoding="utf-8").read().strip())
    out = []
    for b in blocks:
        lines = b.strip().splitlines()
        if len(lines) < 2:
            continue
        m = re.match(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)", lines[1])
        if not m:
            continue
        g = list(map(int, m.groups()))
        s = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
        e = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
        out.append((s, e, " ".join(lines[2:])))
    return out


def draw_subtitle(canvas, subs, t, style):
    for s, e, txt in subs:
        if s <= t < e:
            im = text_image(txt, style.get("size", 58), 800, color(style.get("color", "ink")),
                            stroke=style.get("stroke", 7), stroke_fill=color("white"), max_w=SUB_MAX_W)
            # léger pop à l'apparition
            p = clamp((t - s) / 0.12)
            paste_transformed(canvas, im, BASE_W / 2, style.get("y", SUB_Y), 1.0, 0.92 + 0.08 * p, 0)
            return


# ---------------------------------------------------------------- caméra
def apply_camera(frame, cam, t, dur):
    if not cam:
        return frame
    z0, z1 = cam.get("zoom_from", 1.0), cam.get("zoom_to", 1.0)
    p = ease_in_out(clamp(t / max(dur, 1e-3)))
    z = z0 + (z1 - z0) * p
    fx0, fy0 = cam.get("focus_from", cam.get("focus", [BASE_W / 2, BASE_H / 2]))
    fx1, fy1 = cam.get("focus_to", [fx0, fy0])
    fx, fy = fx0 + (fx1 - fx0) * p, fy0 + (fy1 - fy0) * p
    if abs(z - 1) < 1e-3 and (fx, fy) == (BASE_W / 2, BASE_H / 2):
        return frame
    w, h = BASE_W / z, BASE_H / z
    l = clamp(fx - w / 2, 0, BASE_W - w)
    tp = clamp(fy - h / 2, 0, BASE_H - h)
    return frame.crop((round(l), round(tp), round(l + w), round(tp + h))).resize((BASE_W, BASE_H), Image.BILINEAR)


# ---------------------------------------------------------------- principal
def probe_duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    return float(r.stdout.strip())


def frame_at(edit, t, project_dir, subs):
    bg = color(edit.get("background", "white"))
    canvas = Image.new("RGBA", (BASE_W, BASE_H), bg)
    scenes = edit["scenes"]
    cur = None
    for i, sc in enumerate(scenes):
        if sc["start"] <= t < sc["end"]:
            cur = (i, sc)
            break
    if cur:
        i, sc = cur
        dur = sc["end"] - sc["start"]
        lt = t - sc["start"]
        for L in sc.get("layers", []):
            render_layer(canvas, L, lt, dur, project_dir)
        canvas = apply_camera(canvas, sc.get("camera"), lt, dur)
        # transition : fondu blanc court au début de la scène
        tr = sc.get("transition_in", "cut")
        if tr in ("fade", "white") and lt < sc.get("transition_dur", 0.18):
            k = 1 - lt / sc.get("transition_dur", 0.18)
            veil = Image.new("RGBA", canvas.size, (255, 255, 255, int(255 * k)))
            canvas = Image.alpha_composite(canvas, veil)
    if edit.get("subtitles_burn", True):
        draw_subtitle(canvas, subs, t, edit.get("subtitle_style", {}))
    return canvas.convert("RGB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("edit")
    ap.add_argument("-o", "--out")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--frames", help="liste de temps en secondes, ex: 0,2.5,10")
    args = ap.parse_args()

    edit = json.load(open(args.edit, encoding="utf-8"))
    pdir = os.path.dirname(os.path.abspath(args.edit))
    rel = lambda p: p if (not p or os.path.isabs(p)) else os.path.join(pdir, p)
    audio = rel(edit.get("audio"))
    if audio and not os.path.exists(audio):
        print(f"[!] audio introuvable : {audio} — rendu muet", file=sys.stderr)
        audio = None
    subs = parse_srt(rel(edit.get("subtitles")))
    dur = edit.get("duration") or (probe_duration(audio) if audio else max(s["end"] for s in edit["scenes"]))
    fps = 15 if args.preview else edit.get("fps", 30)
    ow, oh = (540, 960) if args.preview else (BASE_W, BASE_H)

    if args.frames:
        outdir = args.out or os.path.join(pdir, "frames_check")
        os.makedirs(outdir, exist_ok=True)
        for ts in [float(x) for x in args.frames.split(",")]:
            frame_at(edit, ts, pdir, subs).resize((ow, oh)).save(os.path.join(outdir, f"t_{ts:07.2f}.png"))
        print("frames ->", outdir)
        return

    out = args.out or os.path.join(ROOT, "exports", os.path.basename(pdir) + (".preview" if args.preview else "") + ".mp4")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    silent = out + ".video.mp4"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{ow}x{oh}",
                            "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                            "-pix_fmt", "yuv420p", "-movflags", "+faststart", silent], stdin=subprocess.PIPE)
    n = int(math.ceil(dur * fps))
    for k in range(n):
        f = frame_at(edit, k / fps, pdir, subs)
        if (ow, oh) != (BASE_W, BASE_H):
            f = f.resize((ow, oh), Image.BILINEAR)
        enc.stdin.write(f.tobytes())
        if k % (fps * 5) == 0:
            print(f"\r{k / fps:6.1f}s / {dur:.1f}s", end="", file=sys.stderr, flush=True)
    enc.stdin.close()
    enc.wait()
    print(file=sys.stderr)

    # ---- audio : voix + musique (ducking) + SFX
    inputs, filters, mix = ["-i", silent], [], []
    idx = 1
    if audio:
        inputs += ["-i", audio]
        filters.append(f"[{idx}:a]aresample=48000,loudnorm=I=-14:TP=-1.5:LRA=11[voice]")
        idx += 1
        mix.append("[voice]")
    music = rel(edit.get("music", {}).get("src")) if edit.get("music") else None
    if music and os.path.exists(music):
        inputs += ["-stream_loop", "-1", "-i", music]
        g = edit["music"].get("gain_db", -24)
        filters.append(f"[{idx}:a]aresample=48000,volume={g}dB,atrim=0:{dur}[mus]")
        if audio:  # la musique baisse automatiquement quand la voix parle
            filters[0] = filters[0].replace("[voice]", "[voice0]")
            filters.append("[voice0]asplit=2[voice][vkey]")
            filters.append("[mus][vkey]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=300[musd]")
            mix.append("[musd]")
        else:
            mix.append("[mus]")
        idx += 1
    for j, sfx in enumerate(edit.get("sfx", [])):
        p = rel(sfx["src"])
        if not os.path.exists(p):
            continue
        inputs += ["-i", p]
        ms = int(sfx["t"] * 1000)
        filters.append(f"[{idx}:a]aresample=48000,volume={sfx.get('gain_db', -14)}dB,adelay={ms}|{ms}[s{j}]")
        mix.append(f"[s{j}]")
        idx += 1
    if mix:
        fc = ";".join(filters + [f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration={'first' if audio else 'longest'},alimiter=limit=0.95,apad[aout]"])
        # la voix doit être la 1re entrée de amix pour que duration=first suive la voix
        cmd = ["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", fc, "-map", "0:v", "-map", "[aout]",
               "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.3f}", "-movflags", "+faststart", out]
        subprocess.run(cmd, check=True)
        os.remove(silent)
    else:
        os.replace(silent, out)
    print("OK ->", out)


if __name__ == "__main__":
    main()
