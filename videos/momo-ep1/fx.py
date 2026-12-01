#!/usr/bin/env python3
"""Effets « version originale » : animations renforcées + bruitages synthétisés.

Utilisation : fx.run_fx(SC, VOICE, OUT) à la place de render_narrateur.run(...).
Options par scène (dans le dict extra) :
  impact=True      -> flash, lignes de vitesse, tremblement + boum au début du plan
  phone=True       -> sonnerie de téléphone
  sfx=[(t, nom)]   -> bruitages en plus (nom : boom, paper, kaching, drop, ding, click, pop, whoosh)
Les montées/chutes de compteur, les documents et le bouton « S'abonner » déclenchent
automatiquement leurs bruitages et leurs particules.
"""
import math, os, random, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw
import render as r
import render_narrateur as rn

W, H, FPS, SR = r.W, r.H, r.FPS, 44100
DOCS = {"sale", "contract", "postit", "error", "notebook", "screen", "idea", "dcontract", "dcontract14",
        "project", "dc14big", "report", "accounts"}
LOW_CAPTION = DOCS | {"endcard"}

def ease_out_back(k, s=1.70158):
    k = min(1.0, max(0.0, k)) - 1
    return k * k * ((s + 1) * k + s) + 1

def chunk_start(s, lt):
    """Début du sous-titre courant (en temps local) et son texte."""
    t0, txt = s["timed"][0]
    for t, w in s["timed"]:
        if t <= lt + 1e-6:
            t0, txt = t, w
    return t0, txt

# ---------------------------------------------------------------- sprites d'effets
def _coin(size=54):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((2, 2, size - 3, size - 3), fill=(245, 190, 40), outline=(150, 100, 10), width=4)
    t = r.text_img("€", int(size * 0.62), (150, 100, 10)); im.alpha_composite(t, ((size - t.width) // 2, (size - t.height) // 2))
    return im
def _shard(size=46):
    t = r.text_img("€", size, (255, 70, 60), stroke=4, stroke_fill=(60, 0, 0)); return t
COIN, SHARD = _coin(), _shard()

def _speedlines(alpha):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rnd = random.Random(7); cx, cy = W / 2, H * 0.42
    for i in range(70):
        a = rnd.random() * 2 * math.pi; r0 = rnd.uniform(420, 620); r1 = r0 + rnd.uniform(400, 900)
        wdt = rnd.randint(3, 9)
        d.line((cx + r0 * math.cos(a), cy + r0 * math.sin(a), cx + r1 * math.cos(a), cy + r1 * math.sin(a)),
               fill=(255, 255, 255, alpha), width=wdt)
    return im
SPEED = {a: _speedlines(a) for a in (60, 120, 190)}

def _bubble(ch):
    im = Image.new("RGBA", (130, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((6, 6, 124, 124), fill=(255, 255, 255), outline=(20, 20, 22), width=8)
    t = r.text_img(ch, 86, (220, 40, 40) if ch == "!" else (30, 60, 160))
    im.alpha_composite(t, ((130 - t.width) // 2, (130 - t.height) // 2 - 2)); return im
BUBBLE = {c: _bubble(c) for c in "!?"}

def badge_motion(s, name, lt):
    ov = s.get("badges", {}).get(name)
    if not ov or ov.get("t1", 0) <= ov.get("t0", 0):
        return 0, 0.0
    t0, t1 = ov["t0"], ov["t1"]
    if t0 - 0.05 <= lt <= t1 + 0.35:
        return (1 if ov["b"] > ov["a"] else -1), (lt - t0)
    return 0, 0.0

# ---------------------------------------------------------------- image
def render_frame(s, lt, gt):
    p = lt / s["dur"]
    bg = r.get_bg(s["bg"])
    z = 1.0 + 0.06 * p
    cw, chh = int(W / z), int(H / z)
    frame = bg.crop(((W - cw) // 2, (H - chh) // 2, (W - cw) // 2 + cw, (H - chh) // 2 + chh)).resize((W, H), Image.BILINEAR).convert("RGBA")
    chars, n = s["chars"], len(s["chars"])
    speaking = s.get("speaker")
    t_chunk, txt = chunk_start(s, lt)
    shake = 0.0
    if s.get("impact"):
        shake = max(shake, 22 * math.exp(-lt / 0.18))
    particles = []
    for i, name in enumerate(chars):
        if n == 1:
            scale = 1.12 + 0.03 * p; cx = W / 2; top = 430
        else:
            scale = {2: 0.64, 3: 0.55}.get(n, 0.46)
            cx = W * (i + 1) / (n + 1); top = {2: 560, 3: 700}.get(n, 820)
        # entrée : glisse depuis le côté (ou le bas en plan seul) avec rebond
        k = ease_out_back(lt / 0.42)
        if n == 1:
            dy_in = (1 - k) * 420; dx_in = 0
        else:
            dx_in = (1 - k) * (-700 if i % 2 == 0 else 700); dy_in = 0
        talk = speaking == name and lt < s["dur"] - 0.2
        breathe = 1 + 0.012 * math.sin(gt * 3 + i)
        bob = 7 * math.sin(gt * 17) if talk else 0
        sc = scale * breathe * (1 + (0.015 * math.sin(gt * 17) if talk else 0))
        mouth = bool(talk and int(gt * 9) % 2 == 0)
        blink = (int(gt * 10) + i * 7) % 38 == 0
        mood = s.get("mood") if name == "momo" else None
        sp = r.char_sprite(name, mouth, mood, blink, round(sc, 2))
        x = int(cx - sp.width / 2 + dx_in); y = int(top - (r.HEAD_C[1] - r.HEAD_R) * sc + dy_in + bob)
        frame.alpha_composite(sp, (x, y))
        # pastille : pulse quand le compteur bouge, tremble quand il chute
        lbl, fg, bgc, border = r.badge_for(s, name, lt)
        bsize = 58 if n == 1 else (40 if n <= 3 else 32)
        b = r._ov_cache.setdefault(("badge", lbl, fg, bsize), r.pill(lbl, bsize, fg, bgc, border))
        direction, dt = badge_motion(s, name, lt)
        bx = cx + dx_in; by = y + (r.HEAD_C[1] - r.HEAD_R - 40) * sc - b.height / 2
        if direction:
            puls = 1 + 0.16 * abs(math.sin(dt * 14))
            b = b.resize((int(b.width * puls), int(b.height * puls)), Image.BILINEAR)
            if direction < 0:
                bx += 10 * math.sin(gt * 70); shake = max(shake, 9)
            glow = Image.new("RGBA", (b.width + 60, b.height + 60), (0, 0, 0, 0))
            ImageDraw.Draw(glow).rounded_rectangle((0, 0, glow.width - 1, glow.height - 1), radius=glow.height // 2,
                                                   fill=(80, 255, 140, 70) if direction > 0 else (255, 60, 60, 80))
            frame.alpha_composite(glow, (int(bx - glow.width / 2), int(by - glow.height / 2)))
        frame.alpha_composite(b, (int(bx - b.width / 2), int(by - b.height / 2)))
        ov = s.get("badges", {}).get(name)
        if ov and ov.get("t1", 0) > ov.get("t0", 0):
            particles.append((bx, by, 1 if ov["b"] > ov["a"] else -1, ov["t0"], ov["t1"], i))
        # bulle « ! » / « ? » quand le personnage s'exclame ou questionne
        if talk and ("!" in txt or "?" in txt):
            ch = "?" if "?" in txt else "!"
            kb = ease_out_back((lt - t_chunk) / 0.25)
            bub = BUBBLE[ch].resize((max(1, int(130 * kb)), max(1, int(130 * kb))), Image.BILINEAR)
            frame.alpha_composite(bub, (int(cx + sp.width * 0.28 - bub.width / 2 + dx_in), int(y + 60 * sc)))
    # particules : pièces qui jaillissent (montée) ou éclats rouges qui tombent (chute)
    for (bx, by, direction, t0, t1, i) in particles:
        rnd = random.Random(int(s["start"] * 100) + i)
        N = 26
        for j in range(N):
            tb = t0 + (t1 - t0) * j / N
            age = lt - tb
            if age < 0 or age > 1.2:
                continue
            vx = rnd.uniform(-420, 420); vy = rnd.uniform(-1100, -600) if direction > 0 else rnd.uniform(80, 350)
            g = 2200 if direction > 0 else 1600
            py0 = by if direction > 0 else by + 60   # les éclats partent sous la pastille
            px = bx + vx * age; py = py0 + vy * age + 0.5 * g * age * age
            spr = COIN if direction > 0 else SHARD
            frame.alpha_composite(spr, (int(px - spr.width / 2), int(py - spr.height / 2)))
    # incrustation : tombe du haut avec rebond
    ovk = s.get("overlay")
    if ovk:
        if ovk not in r._ov_cache:
            r._ov_cache[ovk] = r.overlay_img(ovk)
        im, oy = r._ov_cache[ovk]
        if ovk == "subscribe" and lt > s["dur"] * 0.55:
            im = r._ov_cache.setdefault("subscribed", (r.pill("ABONNÉ ✓", 64, r.WHITE, (70, 70, 74), (70, 70, 74)), 1320))[0]
        k = ease_out_back(lt / 0.45)
        dy = -(1 - k) * 700
        if ovk == "subscribe":
            sc2 = 1 + 0.08 * math.sin(gt * 10)
            im = im.resize((int(im.width * sc2), int(im.height * sc2)), Image.BILINEAR)
        ox = (W - im.width) // 2 if ovk != "box" else 640
        frame.alpha_composite(im, (ox, int(oy + dy)))
        if ovk in DOCS and 0.3 < lt < 0.6:
            shake = max(shake, 6)
    # lignes de vitesse sur les chocs
    if s.get("impact") and lt < 0.7:
        a = 190 if lt < 0.2 else (120 if lt < 0.45 else 60)
        frame.alpha_composite(SPEED[a])
    # caméra : zoom « punch » à chaque nouveau sous-titre + tremblement
    punch = 0.035 * math.exp(-(lt - t_chunk) / 0.12)
    if punch > 0.002 or shake > 0.5:
        zz = 1 + punch + (0.02 if shake > 0.5 else 0)
        dx = shake * math.sin(gt * 61); dy = shake * math.cos(gt * 47)
        cw, chh = W / zz, H / zz
        x0 = (W - cw) / 2 + dx; y0 = (H - chh) / 2 + dy
        frame = frame.crop((int(x0), int(y0), int(x0 + cw), int(y0 + chh))).resize((W, H), Image.BILINEAR)
    # flash au changement de plan (fort sur les chocs)
    fl = (200 if s.get("impact") else 70) * max(0.0, 1 - lt / 0.14)
    if fl > 1:
        frame.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(fl))))
    # bandeau
    bval = s.get("banner", "0 €")
    if r.BANNER is None or r.BANNER_VAL[0] != bval:
        r.BANNER_VAL[0] = bval
        a1 = r.text_img(r.BANNER_TEXT, 44, r.WHITE)
        b1 = r.text_img(bval, 44, (255, 70, 60) if bval.startswith(("0 ", "-")) else (70, 220, 120))
        r.BANNER = Image.new("RGBA", (a1.width + b1.width + 70, max(a1.height, b1.height) + 34), (0, 0, 0, 0))
        d = ImageDraw.Draw(r.BANNER)
        d.rounded_rectangle((0, 0, r.BANNER.width - 1, r.BANNER.height - 1), radius=r.BANNER.height // 2,
                            fill=(15, 15, 17, 235), outline=(212, 160, 23), width=4)
        r.BANNER.alpha_composite(a1, (35, 17)); r.BANNER.alpha_composite(b1, (35 + a1.width, 17))
    if ovk not in ("sale", "contract", "endcard"):
        frame.alpha_composite(r.BANNER, ((W - r.BANNER.width) // 2, 150))
    # sous-titre qui « pop »
    words = txt.split()
    if words:
        key = " ".join(words)
        if key not in r._cap_cache:
            r._cap_cache[key] = r.caption_img(words)
        cap = r._cap_cache[key]
        kc = (lt - t_chunk) / 0.11
        if kc < 1:
            f = 1.28 - 0.28 * ease_out_back(kc, 2.5)
            f = min(f, (W - 30) / cap.width)
            cap = cap.resize((max(1, int(cap.width * f)), max(1, int(cap.height * f))), Image.BILINEAR)
        cy = 1500 if ovk in LOW_CAPTION else 1020
        frame.alpha_composite(cap, ((W - cap.width) // 2, int(cy - (cap.height - r._cap_cache[key].height) / 2)))
    return frame.convert("RGB")

# ---------------------------------------------------------------- bruitages (synthèse)
def _t(d): return np.arange(int(d * SR)) / SR
def _env(n, a=0.005, rel=None):
    e = np.ones(n); na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na)
    if rel: nr = min(n, int(rel * SR)); e[-nr:] *= np.linspace(1, 0, nr)
    return e
def _noise(d, seed=0): return np.random.default_rng(seed).standard_normal(int(d * SR))
def _band(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))

def sfx_whoosh():
    d = 0.32; t = _t(d); x = _noise(d, 1)
    x = _band(x, 600, 5000) * np.sin(np.pi * t / d) ** 2
    return 0.55 * x / (np.abs(x).max() + 1e-9)
def sfx_pop():
    t = _t(0.07); f = 900 - 5000 * t
    return 0.35 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.02)
def sfx_kaching():
    t = _t(0.9)
    bell = sum(np.sin(2 * np.pi * fr * t) * np.exp(-t / dc) for fr, dc in ((1568, .35), (2093, .3), (3136, .18)))
    click = _band(_noise(0.9, 2), 2000, 9000) * np.exp(-t / 0.01)
    return 0.45 * (bell / 3 + 0.6 * click)
def sfx_coin(seed):
    t = _t(0.12); fr = 2400 + 900 * random.Random(seed).random()
    return 0.18 * np.sin(2 * np.pi * fr * t) * np.exp(-t / 0.04)
def sfx_drop():
    d = 0.75; t = _t(d); f = 950 * (150 / 950) ** (t / d)
    return 0.4 * np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(len(t), rel=0.1)
def sfx_boom():
    t = _t(1.0)
    low = np.sin(2 * np.pi * (48 + 40 * np.exp(-t / 0.05)) * t) * np.exp(-t / 0.35)
    hit = _band(_noise(1.0, 3), 40, 900) * np.exp(-t / 0.06)
    return 0.8 * (low + 0.5 * hit / (np.abs(hit).max() + 1e-9))
def sfx_paper():
    d = 0.4; t = _t(d); x = _band(_noise(d, 4), 1500, 8000)
    flutter = 0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 23 * t))
    return 0.3 * x / (np.abs(x).max() + 1e-9) * flutter * np.sin(np.pi * t / d)
def sfx_click():
    t = _t(0.05); return 0.4 * (np.sin(2 * np.pi * 3200 * t) * np.exp(-t / 0.006))
def sfx_ding():
    t = _t(0.8); return 0.35 * (np.sin(2 * np.pi * 1320 * t) + 0.4 * np.sin(2 * np.pi * 2640 * t)) * np.exp(-t / 0.25)
def sfx_phone():
    out = np.zeros(int(2.0 * SR))
    for st in (0.0, 1.0):
        t = _t(0.7); tone = (np.sin(2 * np.pi * 440 * t) + np.sin(2 * np.pi * 480 * t)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 20 * t)))
        i = int(st * SR); out[i:i + len(t)] += 0.16 * tone * _env(len(t), rel=0.05)
    return out
def sfx_riser(d=2.2):
    t = _t(d); f = 200 * (1400 / 200) ** (t / d)
    x = 0.12 * np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.12 * _band(_noise(d, 5), 2000, 7000) * (t / d)
    return x * (t / d) ** 1.5

SFX = dict(whoosh=sfx_whoosh, pop=sfx_pop, kaching=sfx_kaching, drop=sfx_drop, boom=sfx_boom,
           paper=sfx_paper, click=sfx_click, ding=sfx_ding, phone=sfx_phone)

def music_bed(total):
    """Nappe grave + pulsation légère (90 bpm) pour donner du rythme."""
    t = _t(total)
    pad = (0.05 * np.sin(2 * np.pi * 55 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.25 * t))
           + 0.03 * np.sin(2 * np.pi * 82.4 * t) + 0.02 * np.sin(2 * np.pi * 110 * t + np.sin(2 * np.pi * 0.5 * t)))
    beat = np.zeros_like(t); kt = _t(0.25)
    kick = np.sin(2 * np.pi * (50 + 60 * np.exp(-kt / 0.03)) * kt) * np.exp(-kt / 0.09) * 0.12
    hat = _band(_noise(0.05, 9), 6000, 12000) * np.exp(-_t(0.05) / 0.01) * 0.02
    step = 60 / 90
    for k in range(int(total / step)):
        i = int(k * step * SR); beat[i:i + len(kick)] += kick[:len(beat) - i]
        j = int((k + 0.5) * step * SR); beat[j:j + len(hat)] += hat[:max(0, len(beat) - j)]
    return pad + beat

def build_bed(scenes, total, path):
    n = int(total * SR) + SR
    mix = music_bed(n / SR)[:n] * 0.9
    def add(t, clip, gain=1.0):
        i = int(max(0, t) * SR)
        if i >= n: return
        m = min(len(clip), n - i); mix[i:i + m] += gain * clip[:m]
    for k, s in enumerate(scenes):
        st = s["start"]
        if k > 0:
            if s.get("overlay") == "endcard":
                add(st - 2.2, sfx_riser()); add(st, sfx_boom(), 0.9)
            else:
                add(st - 0.12, sfx_whoosh())
        for t, _ in s.get("timed", [])[1:]:
            add(st + t, sfx_pop(), 0.5)
        if s.get("impact"): add(st, sfx_boom())
        if s.get("phone"): add(st + 0.2, sfx_phone())
        if s.get("overlay") in DOCS: add(st + 0.15, sfx_paper())
        if s.get("overlay") == "subscribe":
            add(st + 0.5, sfx_click()); add(st + s["dur"] * 0.55, sfx_ding())
        for name, ov in s.get("badges", {}).items():
            if ov.get("t1", 0) > ov.get("t0", 0) and name in s.get("chars", []):
                if ov["b"] > ov["a"]:
                    add(st + ov["t0"], sfx_kaching())
                    for j in range(10):
                        add(st + ov["t0"] + (ov["t1"] - ov["t0"]) * j / 10, sfx_coin(j))
                else:
                    add(st + ov["t0"], sfx_drop()); add(st + ov["t1"], sfx_boom(), 0.7)
        for t, name in s.get("sfx", []):
            add(st + t, SFX[name]())
    mix = np.tanh(mix * 1.2) * 0.85
    stereo = np.stack([mix, mix], axis=1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(stereo, -1, 1) * 32767).astype(np.int16).tobytes())

# ---------------------------------------------------------------- rendu complet
def run_fx(SC, VOICE, OUT):
    total, scenes = rn.build_scenes(SC, VOICE)
    tmp = os.environ.get("TMPDIR", "/tmp")
    bed = os.path.join(tmp, "fx_bed.wav")
    build_bed(scenes, total, bed)
    nframes = int(total * FPS)
    print(f"Durée {total:.1f} s, {nframes} images, {len(scenes)} plans (version effets)")
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", VOICE, "-i", bed, "-filter_complex",
                           rn.voice_filter(SC) + "[2:a]volume=0.55[m];"
                           "[v][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]",
                           "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", OUT],
                          stdin=subprocess.PIPE)
    si = 0
    for f in range(nframes):
        gt = f / FPS
        while si + 1 < len(scenes) and gt >= scenes[si + 1]["start"]:
            si += 1
        s = scenes[si]
        ff.stdin.write(render_frame(s, gt - s["start"], gt).tobytes())
        if f % 600 == 0:
            print(f"  {f}/{nframes}", flush=True)
    ff.stdin.close(); ff.wait()
    print("OK ->", OUT)
