"""Moteur commun du format « REC » (05/12/2026) : minutage, plans, sous-titres, caméra, hook, mixage.

Chaque vidéo (render_R01…R04) fournit : dossier audio, plans, mots-clés, fonction de scène.
Boîte à outils graphique : render_X09 (personnages capsule, décors de nuit, néons, étiquettes…).
Règles : hook visuel ET sonore dès la 1re image (D-012), pas de HUD, pas de barre de progression,
pas d'écran de fin, fin sur l'appel à l'action. Tout est dessiné par code (aucune IA, D-001).
"""
import json, math, os, random, subprocess, sys, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageOps
import render_X09 as E
import tighten, fx

W, H, FPS = E.W, E.H, E.FPS
HERE = os.path.dirname(os.path.abspath(__file__))

_yy, _xx = np.mgrid[0:H, 0:W]
LVIG = (1 - 0.22 * np.clip(((_xx - W / 2) / (W * 0.8)) ** 2 + ((_yy - H / 2) / (H * 0.75)) ** 2, 0, 1) ** 1.5)[..., None].astype(np.float32)
def light_finish(im, tt):   # D-019 : vignettage léger + halo lumineux sur les zones claires
    hi = im.point(lambda v: max(0, v - 150) * 2).filter(ImageFilter.GaussianBlur(22))
    im = ImageChops.screen(im, hi.point(lambda v: int(v * 0.55)))
    a = np.asarray(im, np.float32) * LVIG + E.GRAIN[int(tt * 24) % 6] * 0.6
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

class Video:
    def __init__(self, adir, plan_def, keyw, scene, hold=None, lead=0.45, gap=0.15, end=0.8, maxp=0.08, tempo=1.09,
                 hook_names=("hook",), bpm=88, n_clips=None):
        self.ADIR = os.path.join(HERE, adir)
        tighten.MAXP, tighten.TEMPO = maxp, tempo
        clips = json.load(open(os.path.join(self.ADIR, "clips.json")))[:n_clips]   # n_clips : seulement les n premières répliques
        self.CLIPS = tighten.tighten(clips, self.ADIR)
        for c in self.CLIPS: c["words"] = [w for w in c["words"] if w[0].strip(".,:;?!…«» ")]
        hold = hold or {}
        self.STARTS, t = [], lead
        for k, c in enumerate(self.CLIPS): self.STARTS.append(t); t += c["dur"] + gap + hold.get(k, 0)
        self.TOTAL = t - gap + end; self.NS = len(self.CLIPS)
        self.KEYW, self.scene_fn, self.hook_names, self.bpm = keyw, scene, hook_names, bpm
        self.EV, self._K = [], set()
        self.PLANS = []
        for k, frag, nth, sc in plan_def:
            s = (self.STARTS[k] + (self.at(k, frag, nth) - 0.05 if frag else 0.0)) if (frag or k) else 0.0
            self.PLANS.append([max(0.0, s), sc, k])
        for j in range(len(self.PLANS)): self.PLANS[j].append(self.PLANS[j + 1][0] if j + 1 < len(self.PLANS) else self.TOTAL)

    # --- minutage ---
    def at(self, k, frag, nth=1):
        n = 0
        for w, a, b in self.CLIPS[k]["words"]:
            if frag.lower() in w.lower():
                n += 1
                if n == nth: return a
        raise KeyError((k, frag, nth))
    def T(self, k, frag, nth=1): return self.STARTS[k] + self.at(k, frag, nth)
    def speaking(self, tt):
        for k in range(self.NS):
            lt = tt - self.STARTS[k]
            if any(a - 0.02 <= lt <= b + 0.02 for _, a, b in self.CLIPS[k]["words"]): return True
        return False
    def plan_at(self, tt):
        for j in range(len(self.PLANS) - 1, -1, -1):
            if tt >= self.PLANS[j][0]: return j
        return 0
    def sfx(self, name, t, key=None):
        key = key or (name, round(t, 2))
        if key in self._K: return
        self._K.add(key); self.EV.append((name, max(0.0, t)))

    # --- sous-titres ---
    def subtitle(self, d, tt, y=1010):
        font, ease = E.font, E.ease
        for k in range(self.NS):
            lt = tt - self.STARTS[k]; ws = self.CLIPS[k]["words"]
            if lt < ws[0][1] - 0.02 or lt > ws[-1][2] + 0.35: continue
            cur = max(j for j, (w, a, b) in enumerate(ws) if lt >= a - 0.02)
            g = next(g for g in E.groups(ws) if cur in g); words = [ws[j][0].strip(".,:;…!?«» ").upper() for j in g]
            size = 66
            while d.textlength(" ".join(words), font=font(size)) > W - 80: size -= 2
            fn = font(size); sp = size * 0.4
            tw = sum(d.textlength(w, font=fn) for w in words) + sp * (len(words) - 1); x = (W - tw) / 2
            for j, w in zip(g, words):
                pop = 1 + 0.08 * (1 - ease((lt - ws[j][1]) / 0.12)) if j == cur else 1.0
                col = E.LIME if w.lower().strip("…") in self.KEYW else E.WHITE
                if lt < ws[j][1] - 0.02: col = tuple(int(v * 0.6) for v in col)
                f = font(size * pop); cx = x + d.textlength(w, font=fn) / 2
                d.text((cx + 3, y + 5), w, font=f, fill=(0, 0, 0), anchor="mm")
                d.text((cx, y), w, font=f, fill=col, anchor="mm", stroke_width=3, stroke_fill=(10, 8, 16))
                x += d.textlength(w, font=fn) + sp
            return

    # --- image ---
    def frame(self, tt):
        ease = E.ease
        j = self.plan_at(tt); s0, name, k, e = self.PLANS[j]; lt = tt - s0; dur = e - s0
        hook = name in self.hook_names
        E.NOW, E.LT, E.POP = tt, lt, not hook
        im = Image.new("RGB", (W, H), (0, 0, 0))
        im = self.scene_fn(self, name, im, lt, dur, tt, s0)
        if j > 0: self.sfx("click", s0, key=("cut", j))
        z = 1.04 + 0.035 * lt / max(1.0, dur) + 0.06 * max(0.0, 1 - lt / 0.2)
        shx = 5 * math.sin(tt * 1.1) + 3 * math.sin(tt * 2.7 + 1); shy = 4 * math.sin(tt * 1.6 + 2) + 2 * math.sin(tt * 3.3)
        if getattr(self, "recut", True) and dur > 3.2 and lt > dur / 2 and not hook:   # plan long : recadrage serré au milieu (effet de coupe)
            m = lt - dur / 2; z += 0.10 + 0.06 * max(0.0, 1 - m / 0.2); shy -= 60; self.sfx("click", s0 + dur / 2, key=("recut", s0))
        if tt < 0.6:
            z += 0.16 * (1 - ease(tt / 0.6)); r_ = random.Random(int(tt * 100)); shx, shy = r_.randint(-18, 18), r_.randint(-18, 18)
        if 0.32 < tt < 0.5:
            r_ = random.Random(int(tt * 100) + 1); shx += r_.randint(-14, 14); shy += r_.randint(-14, 14)
        cw, ch = W / z, H / z
        cx = min(max(W / 2 + shx, cw / 2), W - cw / 2); cy = min(max(H / 2 + shy, ch / 2), H - ch / 2)
        im = im.resize((W, H), Image.BILINEAR, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
        if hook: im = self.hook_fx(im, lt, tt)
        im = E.finish(im, tt) if not getattr(self, "light", False) else light_finish(im, tt); d = ImageDraw.Draw(im)
        self.subtitle(d, tt)
        return im

    # --- hook : plusieurs styles (D-019), « glitch » = l'ancien, gardé pour les vidéos déjà faites ---
    hook_style = "glitch"
    def hook_fx(self, im, lt, tt):
        st = self.hook_style
        if st == "glitch":
            if lt < 0.2: im = E.glitch(im, 7 * (1 - lt / 0.2) + 2, int(tt * 30))
            elif 0.32 < lt < 0.46: im = E.glitch(im, 10, int(tt * 30) + 7)
            return E.red_flash(im, 0.15 * max(0.0, 1 - lt / 0.12) + 0.3 * max(0.0, 1 - abs(lt - 0.36) / 0.08))
        if st == "flash":   # éclair de lumière blanche chaude qui retombe, puis halo
            k = max(0.0, 1 - lt / 0.35)
            if k > 0: im = Image.blend(im, Image.new("RGB", (W, H), (255, 246, 228)), 0.85 * k * k)
            return im
        if st == "iris":   # la lumière s'ouvre depuis le centre (projecteur qui s'allume)
            if lt < 0.5:
                r = 60 + 900 * E.ease(lt / 0.5); m = Image.new("L", (W, H), 0)
                ImageDraw.Draw(m).ellipse([W / 2 - r, H * 0.42 - r, W / 2 + r, H * 0.42 + r], fill=255)
                im = Image.composite(im, Image.new("RGB", (W, H), (6, 6, 10)), m.filter(ImageFilter.GaussianBlur(40)))
            return im
        if st == "whip":   # filé horizontal (panoramique rapide) qui se pose
            if lt < 0.3:
                k = 1 - lt / 0.3; off = int(260 * k * k)
                im = ImageChops.offset(im, off, 0).filter(ImageFilter.BoxBlur(int(14 * k) + 1)) if off else im
            return im
        if st == "freeze":   # arrêt sur image désaturé avec flash, puis la couleur revient
            if lt < 0.45:
                k = 1 - lt / 0.45; g = ImageOps.grayscale(im).convert("RGB")
                im = Image.blend(im, g, k)
                if lt < 0.08: im = Image.blend(im, Image.new("RGB", (W, H), (255, 255, 255)), 0.7)
            return im
        return im
    HOOK_SOUNDS = {
        "glitch": [("bassdrop", 0.0), ("glitch", 0.0), ("recbeep", 0.02), ("slam", 0.32), ("glitch", 0.32), ("whoosh", 0.25)],
        "flash": [("cine_hit", 0.0), ("shimmer", 0.05), ("whoosh", 0.2)],
        "iris": [("riser", 0.0), ("boom", 0.4), ("shimmer", 0.45)],
        "whip": [("whoosh", 0.0), ("slam", 0.28), ("swoosh", 0.05)],
        "freeze": [("scratch", 0.0), ("cine_hit", 0.02), ("tick", 0.3)],
    }
    def hook_sounds(self):   # impact sonore du hook (avant la voix), assorti au style visuel
        for j, (n, t) in enumerate(self.HOOK_SOUNDS.get(self.hook_style, self.HOOK_SOUNDS["glitch"])):
            self.sfx(n, t, key=("hook", j))

    def render(self, out):
        tmp = out + ".video.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23", "-maxrate", "6M", "-bufsize", "12M", "-t", f"{self.TOTAL:.2f}", tmp],
                             stdin=subprocess.PIPE)
        for f in range(int(self.TOTAL * FPS)): p.stdin.write(self.frame(f / FPS).tobytes())
        p.stdin.close(); p.wait()
        fx.AMB = 'casino'
        real = getattr(self, "bed", None)   # D-020 : ambiance réaliste par scène (pas de beat, pas de casino)
        if real:
            trk = fx.build_track(self.EV, self.TOTAL, music_gain=0.0, bpm=self.bpm, ambience_gain=0.0, melody_gain=0.0)
            n = trk.shape[0]; extra = fx.scene_bed(self.TOTAL, real) * getattr(self, "bed_gain", 0.5)
            if getattr(self, "score", None): extra = extra + fx.underscore(self.TOTAL, self.score, kind=getattr(self, "score_kind", "dark")) * getattr(self, "score_gain", 0.35)
            trk = trk + np.stack([extra[:n], extra[:n]], 1).astype(np.float32); trk /= max(1.0, float(np.abs(trk).max()) / 0.95)
        else:
            trk = fx.build_track(self.EV, self.TOTAL, music_gain=0.12, bpm=self.bpm, ambience_gain=0.04, melody_gain=0.35)
        sfxwav = out + ".sfx.wav"
        with wave.open(sfxwav, "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(fx.SR); w.writeframes((np.clip(trk, -1, 1) * 32767).astype("<i2").tobytes())
        files = [os.path.join(self.ADIR, c["file"]) for c in self.CLIPS]
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", tmp] + sum((["-i", f] for f in files), []) + ["-i", sfxwav]
        n = len(files); S = self.STARTS
        cfx = getattr(self, "clip_fx", {})   # D-020 : acoustique de la pièce par réplique (resto, salon…)
        parts = [f"[{k + 1}:a]aresample=44100,{cfx[k] + ',' if k in cfx else ''}pan=stereo|c0=c0|c1=c0,adelay={int(S[k] * 1000)}|{int(S[k] * 1000)}[a{k}]" for k in range(n)]
        fc = ";".join(parts) + ";" + "".join(f"[a{k}]" for k in range(n)) + f"amix=inputs={n}:normalize=0,highpass=f=80,acompressor=threshold=-24dB:ratio=3.5:attack=4:release=80:makeup=5,equalizer=f=3000:t=q:w=1.2:g=4,equalizer=f=200:t=q:w=1:g=2,equalizer=f=7500:t=q:w=1.5:g=-2,apad[vo];"
        fc += f"[{n + 1}:a]volume=0.4[fx];[vo][fx]amix=inputs=2:normalize=0,loudnorm=I=-13:TP=-1.2:LRA=9,aresample=44100[a]"
        subprocess.run(cmd + ["-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                              "-movflags", "+faststart", "-t", f"{self.TOTAL:.2f}", out], check=True)
        os.remove(tmp); os.remove(sfxwav)
        print(f"{out} — {self.TOTAL:.1f} s — {len(self.PLANS)} plans — {len(self.EV)} effets sonores")
