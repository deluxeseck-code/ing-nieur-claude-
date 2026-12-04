"""Vidéo de présentation animée de SAMI (personnage principal, D-010) — sans voix.

Tout est dessiné et sonorisé par code (aucune IA, D-001). Usage : python3 render_sami_intro.py SORTIE.mp4
"""
import math, os, random, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw
import fx, sami

W, H, FPS = 720, 1280, 30
INK, WHITE, RED, GOLD, GREEN = sami.INK, (255, 255, 255), (214, 40, 40), (222, 140, 0), (40, 122, 112)
font = sami.font
def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def back(x):  # rebond en fin d'animation
    x = max(0.0, min(1.0, x)); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

EV, _K = [], set()
def sfx(name, t, key):
    if key in _K: return
    _K.add(key); EV.append((name, t))

# ---------------- fond gris animé ----------------
_BG = None
def bg(tt):
    global _BG
    if _BG is None:
        a = np.zeros((H, W, 3), np.float32) + np.array((214, 216, 222), np.float32)
        yy, xx = np.mgrid[0:H, 0:W]
        r = np.sqrt(((xx - W / 2) / (W * 0.9)) ** 2 + ((yy - H * 0.45) / (H * 0.7)) ** 2)
        a *= (1.06 - 0.16 * np.clip(r, 0, 1))[:, :, None]
        _BG = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    im = _BG.copy(); d = ImageDraw.Draw(im); rnd = random.Random(5)
    for j in range(16):
        x0, sp, ph, kind = rnd.uniform(0, W), rnd.uniform(25, 60), rnd.uniform(0, 99), j % 4
        y = (rnd.uniform(0, H) - sp * tt) % (H + 120) - 60; x = x0 + 30 * math.sin(tt * 0.6 + ph); c = (198, 200, 208); r = 18 + j % 3 * 8
        if kind == 0: d.text((x, y), "€", font=font(r * 2.2), fill=c, anchor="mm")
        elif kind == 1: d.text((x, y), "%", font=font(r * 2), fill=c, anchor="mm")
        elif kind == 2: d.rounded_rectangle([x - r, y - r * 1.3, x + r, y + r * 1.3], 6, outline=c, width=4)
        else:
            q = r * (0.6 + 0.4 * abs(math.sin(tt * 2 + ph)))
            d.line([(x - q, y), (x + q, y)], fill=c, width=4); d.line([(x, y - q), (x, y + q)], fill=c, width=4)
    return im

def sparkles(d, cx, cy, a, spread=160, n=12, seed=1, col=GOLD):
    if not 0 <= a < 0.7: return
    rnd = random.Random(seed)
    for j in range(n):
        ang = rnd.uniform(0, math.tau); r0 = rnd.uniform(0.4, 1) * spread * (0.3 + a * 1.2); q = (1 - a / 0.7) * rnd.uniform(6, 14)
        px, py = cx + math.cos(ang) * r0, cy + math.sin(ang) * r0 * 0.7
        d.line([(px - q, py), (px + q, py)], fill=col, width=3); d.line([(px, py - q), (px, py + q)], fill=col, width=3)

def title(d, txt, y, a, size=64, col=INK, sound=None, t=0.0, key=None):
    if a < 0: return
    if sound: sfx(sound, t, key or txt)
    s = int(size * back(a / 0.35)) if a < 0.35 else size
    while d.textlength(txt, font=font(s)) > W - 80 and s > 16: s -= 2
    d.text((W / 2, y), txt, font=font(max(8, s)), fill=col, anchor="mm", stroke_width=4, stroke_fill=WHITE)

def label(d, txt, x, y, a, col=INK):
    if a < 0: return
    s = 1 if a > 0.25 else back(a / 0.25)
    f = font(int(30 * s) + 1); tw = d.textlength(txt, font=f)
    d.rounded_rectangle([x - tw / 2 - 18, y - 26 * s, x + tw / 2 + 18, y + 26 * s], 18, fill=WHITE, outline=col, width=4)
    d.text((x, y), txt, font=f, fill=col, anchor="mm")

# ---------------- séquences ----------------
EXPRS = [("joie", "JOIE", "pop"), ("rire", "FOU RIRE", "boing"), ("malice", "MALIN", "sparkle"), ("choc", "CHOQUÉ", "hit"),
         ("peur", "PEUR", "buzzer"), ("colere", "COLÈRE", "boom"), ("triste", "TRISTE", "fall"), ("reflexion", "RÉFLEXION", "tick")]
SIGS = [("LA MÈCHE-ANTENNE", "s'allume quand il a une idée", (0, -175), "idee", "choc", "ding"),
        ("LUNETTES RONDES", "il voit les arnaques venir", (0, -5), "neutre", "malice", "pop"),
        ("NŒUD PAPILLON ROUGE", "toujours élégant… presque", (0, 125), "hanches", "joie", "pop"),
        ("LE CARNET ROUGE « € »", "il note TOUT", (2, 190), "carnet", "reflexion", "cash"),
        ("CHAUSSETTES JAUNES", "la touche décalée", (0, 370), "neutre", "rire", "boing")]
POSES = [("explique", "joie"), ("idee", "choc"), ("hanches", "malice"), ("carnet", "reflexion"), ("panique", "peur"), ("salut", "rire")]

T_INTRO, T_TURN, T_EXP, T_SIG, T_POSE, T_END = 0.0, 6.5, 11.5, 20.5, 28.0, 32.5
TOTAL = 37.0

def frame(tt):
    im = bg(tt); d = ImageDraw.Draw(im)
    bob = int(5 * math.sin(tt * 3))
    if tt < T_TURN:  # ---- arrivée ----
        title(d, "MR SECK PRÉSENTE", 150, tt - 0.2, 40, (90, 90, 105), "whoosh", 0.2)
        fall = ease((tt - 0.8) / 0.5); y = -500 + (520 + 500) * fall
        if tt >= 1.3:
            sfx("boing", 1.3, "land"); sq = max(0, 1 - (tt - 1.3) / 0.3)
            y = 520 + int(20 * sq * math.sin((tt - 1.3) * 30))
            for j in range(6):  # poussière à l'atterrissage
                a = tt - 1.3
                if a < 0.5:
                    px = 360 + (j - 2.5) * 50 * (1 + a * 3); r = 18 * (1 - a / 0.5)
                    d.ellipse([px - r, 925 - r * 0.6, px + r, 925 + r * 0.6], fill=(190, 192, 200))
        expr = "choc" if tt < 2.2 else ("joie" if tt < 4 else "rire")
        pose = "panique" if tt < 1.8 else ("salut" if tt >= 2.4 else "neutre")
        sami.draw(d, 360, int(y) + bob * (tt > 2), 1.0, expr, pose, tt)
        a = tt - 2.2
        title(d, "SAMI", 1040, a, 120, RED, "sting", 2.2, "name"); sparkles(d, 360, 1040, a, 220, 16, 3)
        title(d, "LE PROF DÉCALÉ", 1140, tt - 3.0, 44, GREEN, "swoosh", 3.0)
        if tt >= 4.6: sfx("pop", 4.6, "ha")
    elif tt < T_EXP:  # ---- tour du personnage ----
        lt = tt - T_TURN; seq = ["face", "profil", "dos", "face"]; k = min(3, int(lt / 1.2))
        sfx("whoosh", T_TURN + k * 1.2, ("turn", k))
        sq = 1 - 0.25 * max(0, 1 - (lt - k * 1.2) / 0.15)  # petit écrasement pendant la rotation
        tmp = Image.new("RGBA", (W, H), (0, 0, 0, 0)); td = ImageDraw.Draw(tmp)
        sami.draw(td, 360, 470 + bob, 1.0, "joie", "neutre", tt, view=seq[k])
        if sq < 1:
            w2 = int(W * sq); tmp = tmp.resize((w2, H)); base = Image.new("RGBA", (W, H), (0, 0, 0, 0)); base.paste(tmp, ((W - w2) // 2, 0)); tmp = base
        im.paste(tmp, (0, 0), tmp)
        title(d, "SOUS TOUS LES ANGLES", 150, lt - 0.1, 44, INK, "pop", T_TURN + 0.1)
        label(d, ["FACE", "PROFIL", "DOS", "FACE"][k], 360, 1010, lt - k * 1.2, GREEN)
    elif tt < T_SIG:  # ---- 8 expressions ----
        lt = tt - T_EXP; k = min(7, int(lt / 1.1)); e, lab, snd = EXPRS[k]; a = lt - k * 1.1
        sfx(snd, T_EXP + k * 1.1, ("exp", k))
        title(d, "8 EXPRESSIONS", 150, lt - 0.05, 52, INK, None)
        z = 1.55 * (1 + 0.12 * max(0, 1 - a / 0.15))
        jit = int(6 * math.sin(tt * 60)) if e in ("peur", "colere") and a < 0.4 else 0
        sami.head(d, 360 + jit, 560, z, e, tt)
        if e == "choc": sparkles(d, 360, 560, a, 260, 10, k, RED)
        label(d, lab, 360, 900, a, RED if e in ("colere", "choc", "peur") else GREEN)
        for j in range(8):
            cx = 360 + (j - 3.5) * 46; d.ellipse([cx - 9, 1000 - 9, cx + 9, 1000 + 9], fill=GREEN if j == k else (190, 192, 200))
    elif tt < T_POSE:  # ---- signatures ----
        lt = tt - T_SIG; k = min(4, int(lt / 1.5)); name, sub, (ox, oy), pose, e, snd = SIGS[k]; a = lt - k * 1.5
        sfx(snd, T_SIG + k * 1.5 + 0.1, ("sig", k))
        title(d, "SES SIGNATURES", 120, lt - 0.05, 48, INK, None)
        cx, cy = 360, 430
        sami.draw(d, cx, cy + bob, 0.95, e, pose, tt)
        px, py = cx + ox * 0.95, cy + oy * 0.95 + bob
        r = 70 + 10 * math.sin(tt * 8)
        if a > 0.1: d.ellipse([px - r, py - r, px + r, py + r], outline=RED, width=6)
        sparkles(d, px, py, a - 0.1, 120, 10, k)
        label(d, name, 360, 1010, a - 0.15, RED)
        if a > 0.4: d.text((360, 1075), sub, font=font(30), fill=(90, 90, 105), anchor="mm")
    elif tt < T_END:  # ---- montage de poses ----
        lt = tt - T_POSE; k = min(5, int(lt / 0.75)); p, e = POSES[k]; a = lt - k * 0.75
        sfx("swoosh", T_POSE + k * 0.75, ("pose", k))
        off = int((1 - ease(a / 0.15)) * 260) * (1 if k % 2 else -1)
        sami.draw(d, 360 + off, 470 + bob, 1.0, e, p, tt)
        title(d, "EXPRESSIF", 150, lt - 0.05, 56, INK, None)
    else:  # ---- carte de fin ----
        lt = tt - T_END; sfx("sting", T_END, "end")
        sami.draw(d, 360, 430 + bob, 0.9, "joie", "salut", tt)
        title(d, "SAMI", 900, lt - 0.2, 110, RED, "pop", T_END + 0.2); sparkles(d, 360, 900, lt - 0.2, 220, 16, 9)
        title(d, "le nouveau visage de MR SECK", 990, lt - 0.7, 34, INK, "swoosh", T_END + 0.7)
        title(d, "BIENTÔT DANS TES VIDÉOS", 1080, lt - 1.3, 40, GREEN, "ding", T_END + 1.3)
        d.text((360, 1230), "Personnage dessiné par code — aucune IA.", font=font(18), fill=(150, 150, 165), anchor="mm")
    # caméra : légère respiration
    z = 1.02 + 0.015 * math.sin(tt * 0.8)
    cw, ch = W / z, H / z
    return im.resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))

def main():
    out = sys.argv[1]; tmp = out + ".v.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", tmp], stdin=subprocess.PIPE)
    for f in range(int(TOTAL * FPS)): p.stdin.write(frame(f / FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait()
    trk = fx.build_track(EV, TOTAL, music_gain=0.2, bpm=108, melody_gain=0.8)
    wav = out + ".wav"
    with wave.open(wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(fx.SR); w.writeframes((np.clip(trk, -1, 1) * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", tmp, "-i", wav, "-filter_complex", "[1:a]loudnorm=I=-11.5:TP=-1.2:LRA=9[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out], check=True)
    os.remove(tmp); os.remove(wav)
    print(f"{out} — {TOTAL:.1f} s — {len(EV)} effets sonores")

if __name__ == "__main__":
    main()
