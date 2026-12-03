"""Maquette animée S01E01 — style 2D plat, sous-titres mot par mot.

Rendu image par image (Pillow) envoyé à ffmpeg. Les visuels sont des formes
simples dessinées par code (aucun générateur d'images). Si les 9 MP3
ElevenLabs sont présents dans AUDIO_DIR (01_*.mp3 … 09_*.mp3), ils sont
calés automatiquement sur la timeline ; sinon la vidéo sort muette.

Usage : python3 render_S01E01.py SORTIE.mp4 [AUDIO_DIR]
"""
import glob, math, os, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageOps

W, H, FPS = 720, 1280, 30
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def font(s): return ImageFont.truetype(FONT, s)

# ---------- Répliques : (rôle, durée, [(mot, début, fin)]) — minutage ElevenLabs ----------
def W_(s):
    out = []
    for tok in s.split("|"):
        w, a, b = tok.rsplit(" ", 2)
        out.append((w, float(a), float(b)))
    return out

CLIPS = [
 ("max", 10.48, W_("L'an .16 .32|dernier, .36 .96|mes 1.04 1.12|actions 1.2 1.44|ont 1.52 1.6|perdu 1.68 2.0|cinquante 2.08 2.4|pour 2.56 2.64|cent. 2.72 3.36|Cette 3.44 3.52|année, 3.6 4.08|elles 4.16 4.24|ont 4.32 4.48|regagné 4.56 5.12|cinquante 5.2 5.44|pour 5.52 5.6|cent. 5.68 6.32|Bilan : 6.36 7.1|je 7.147 7.2|suis 7.24 7.36|revenu 7.44 7.64|à 7.68 7.76|zéro. 7.84 8.32|*rire* 8.4 9.04|J'ai 9.12 9.36|rien 9.48 9.6|perdu ! 9.68 10.3")),
 ("lea", 2.16, W_("Ah .08 .24|bah… .32 .8|c'est .84 1.04|bien 1.08 1.28|alors ! 1.36 2.0")),
 ("seck", 4.8, W_("Stop. 0 .48|Vous 1.52 1.6|avez 1.68 1.84|vu 1.92 2.0|le 2.04 2.08|piège ? 2.16 2.75|Vous 3.097 3.12|avez 3.2 3.52|trois 3.64 3.84|secondes. 3.92 4.8")),
 ("seck", 25.52, W_("Prenons 0 .4|mille .56 .72|euros. .8 1.52|Moins 1.56 1.68|cinquante 1.76 2.0|pour 2.08 2.24|cent : 2.32 2.9|il 2.933 2.96|reste 3.04 3.36|cinq 3.44 3.6|cents. 3.68 4.32|Plus 4.48 4.64|cinquante 4.72 4.96|pour 5.04 5.2|cent 5.28 5.36|de 5.44 5.52|cinq 5.6 5.68|cents : 5.76 6.3|on 6.373 6.4|ajoute 6.48 6.96|deux 7.04 7.12|cent 7.2 7.28|cinquante. 7.36 8.32|Total : 8.56 9.2|sept 9.253 9.36|cent 9.44 9.52|cinquante 9.68 9.92|euros. 10 10.4|Tonton 11.52 11.76|Max 11.84 12.08|a 12.16 12.24|perdu 12.32 12.64|un 12.72 12.88|quart 12.96 13.2|de 13.28 13.36|son 13.44 13.52|argent… 13.6 14.32|et 14.4 14.48|il 14.56 14.64|ne 14.72 14.8|le 14.88 14.96|sait 15 15.2|pas. 15.36 15.6|Pourquoi ? 16.44 17.3|Parce 17.387 17.467|que 17.493 17.52|le 17.6 17.68|deuxième 17.76 18.08|pourcentage 18.16 18.8|s'applique 18.96 19.36|à 19.387 19.413|une 19.44 19.6|somme 19.68 19.92|plus 20 20.08|petite. 20.2 20.96|Après 21.08 21.24|une 21.28 21.44|chute 21.48 21.68|de 21.76 21.84|cinquante 21.92 22.16|pour 22.24 22.32|cent, 22.48 22.88|il 22.96 23.04|faut 23.093 23.2|gagner 23.333 23.6|CENT 23.68 23.76|pour 23.92 24.0|cent 24.08 24.24|pour 24.4 24.48|revenir 24.56 24.88|au 24.92 24.96|départ. 25.04 25.6")),
 ("max", 4.48, W_("Mes .16 .32|actions .4 .72|ont .8 .88|perdu .96 1.28|cinquante 1.36 1.68|pour 1.76 1.92|cent, 2.0 2.48|puis 2.52 2.72|regagné 2.84 3.36|cinquante 3.44 3.76|pour 3.84 4.0|cent. 4.08 4.56")),
 ("lea", 2.32, W_("Donc .16 .4|t'as .56 .72|perdu .8 1.04|un 1.12 1.2|quart, 1.24 1.56|Tonton. 1.6 2.32")),
 ("max", 2.4, W_("*tousse* 0 .9|Qui 1.307 1.36|t'a 1.387 1.44|appris 1.52 1.84|ça ? 1.96 2.4")),
 ("lea", 1.52, W_("Un .24 .4|dauphin. .56 1.52")),
 ("seck", 6.48, W_("Une 0 .24|baisse .28 .72|et .76 .8|une .92 1.04|hausse 1.12 1.36|du 1.44 1.52|même 1.64 1.76|pourcentage 1.84 2.4|ne 2.56 2.64|s'annulent 2.72 3.36|JAMAIS. 3.44 4.2|Identifie 4.653 4.96|le 5.04 5.12|tonton 5.2 5.44|qui 5.52 5.6|doit 5.68 5.76|voir 5.84 6.08|ça. 6.16 6.56")),
]

# ---------- Timeline ----------
GAP = 0.2
EXTRA = {1: 0.8, 2: 3.0}          # après la réplique 2 : gel « STOP » ; après la 3 : compte à rebours
starts, t = [], 0.4
for i, (_, d, _) in enumerate(CLIPS):
    starts.append(t)
    t += d + GAP + EXTRA.get(i, 0)
END_CARD = 2.0
TOTAL = t + END_CARD
FREEZE_START = starts[1] + CLIPS[1][1] + GAP
COUNT_START = starts[2] + CLIPS[2][1] + GAP

COL = {"max": (255, 140, 90), "lea": (94, 234, 212), "seck": (255, 209, 102)}

def speaking(role, tt):
    for i, (r, d, words) in enumerate(CLIPS):
        if r != role: continue
        lt = tt - starts[i]
        if 0 <= lt <= d:
            return any(a <= lt <= b for _, a, b in words)
    return False

def caption(tt):
    for i, (r, d, words) in enumerate(CLIPS):
        lt = tt - starts[i]
        if -0.05 <= lt <= d + 0.15:
            cur = None
            for w, a, b in words:
                if lt >= a: cur = (w, a)
            if cur: return cur[0].rstrip(".,:"), r, lt - cur[1]
    return None

# ---------- Décors (pré-calculés) ----------
def room_bg():
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):  # mur dégradé
        k = y / H
        d.line([(0, y), (W, y)], fill=(int(40 + 18 * k), int(44 + 16 * k), int(88 + 22 * k)))
    # fenêtre et ville la nuit
    d.rectangle([50, 170, 330, 470], fill=(92, 62, 44))
    d.rectangle([64, 184, 316, 456], fill=(30, 26, 70))
    rnd = random.Random(4)
    x = 64
    while x < 316:
        bw = rnd.randint(28, 52); bh = rnd.randint(90, 230)
        d.rectangle([x, 456 - bh, min(x + bw, 316), 456], fill=(22, 20, 48))
        for wy in range(456 - bh + 10, 450, 22):
            for wx in range(x + 6, min(x + bw, 316) - 8, 14):
                if rnd.random() < 0.45: d.rectangle([wx, wy, wx + 6, wy + 9], fill=(255, 205, 110))
        x += bw + 4
    d.line([(190, 184), (190, 456)], fill=(92, 62, 44), width=8)
    # étagère et livres
    d.rectangle([430, 300, 680, 314], fill=(110, 74, 52))
    bx = 446
    for c in [(230, 90, 90), (90, 160, 230), (240, 190, 80), (120, 200, 130), (200, 120, 200), (240, 140, 70)]:
        h_ = rnd.randint(54, 76); d.rectangle([bx, 300 - h_, bx + 26, 300], fill=c); bx += 32
    # cadre
    d.rectangle([470, 380, 640, 500], fill=(92, 62, 44)); d.rectangle([482, 392, 628, 488], fill=(70, 110, 150))
    d.polygon([(500, 480), (550, 420), (600, 480)], fill=(230, 235, 245))
    # sol
    d.rectangle([0, 1000, W, H], fill=(70, 50, 40))
    d.line([(0, 1000), (W, 1000)], fill=(50, 34, 28), width=6)
    # plante
    d.rectangle([600, 900, 660, 1000], fill=(160, 90, 60))
    for a in (-0.6, -0.2, 0.2, 0.6):
        d.ellipse([630 + 60 * math.sin(a) - 22, 820 - 30 * math.cos(a) - 40, 630 + 60 * math.sin(a) + 22, 820 - 30 * math.cos(a) + 40], fill=(70, 160, 100))
    return im

def board_bg():
    im = room_bg(); d = ImageDraw.Draw(im)
    d.rectangle([30, 150, 690, 800], fill=(120, 80, 55))
    d.rectangle([48, 168, 672, 782], fill=(38, 92, 70))
    return im

def final_bg():
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / H
        d.line([(0, y), (W, y)], fill=(int(62 - 20 * k), int(48 - 14 * k), int(105 - 30 * k)))
    return im

# ---------- Personnages (formes simples) ----------
INK = (25, 25, 35)
def table(d):
    d.rectangle([70, 905, 650, 945], fill=(150, 98, 64), outline=INK, width=4)
    d.rectangle([100, 945, 122, 1060], fill=(120, 78, 50)); d.rectangle([598, 945, 620, 1060], fill=(120, 78, 50))
    for px in (230, 490):
        d.ellipse([px - 70, 890, px + 70, 914], fill=(240, 240, 245), outline=INK, width=3)

def person(d, x, y, kind, talk, tt, pose=None):
    body = (224, 123, 57) if kind == "max" else (42, 157, 143)
    bw = 120 if kind == "max" else 96
    d.rounded_rectangle([x - bw // 2, y + 60, x + bw // 2, y + 240], 30, fill=body, outline=INK, width=4)
    if kind == "lea":
        d.ellipse([x - 34, y - 112, x + 34, y - 52], fill=(110, 70, 45), outline=INK, width=4)
    d.ellipse([x - 68, y - 70, x + 68, y + 70], fill=(242, 242, 242), outline=INK, width=4)
    if kind == "lea":
        d.chord([x - 68, y - 70, x + 68, y + 40], 180, 360, fill=(110, 70, 45), outline=INK, width=4)
    # yeux
    for ex in (x - 24, x + 24):
        d.ellipse([ex - 7, y - 10, ex + 7, y + 6], fill=INK)
    if kind == "max":
        d.line([(x - 36, y - 26), (x - 12, y - 30)], fill=INK, width=5)
        d.line([(x + 12, y - 30), (x + 36, y - 26)], fill=INK, width=5)
        d.chord([x - 30, y + 14, x + 30, y + 38], 180, 360, fill=(80, 55, 40))
    # bouche
    if talk and int(tt * 12) % 2 == 0:
        d.ellipse([x - 13, y + 30, x + 13, y + 52], fill=(120, 30, 40), outline=INK, width=3)
    else:
        d.arc([x - 16, y + 26, x + 16, y + 46], 20, 160, fill=INK, width=4)
    if pose == "fork":
        d.line([(x + bw // 2 - 6, y + 110), (x + 100, y + 20)], fill=body, width=22)
        d.line([(x + 100, y + 20), (x + 112, y - 30)], fill=(190, 190, 200), width=6)
        for k in (-8, 0, 8): d.line([(x + 112 + k, y - 30), (x + 114 + k, y - 50)], fill=(190, 190, 200), width=3)
    if pose == "phone":
        d.line([(x - bw // 2 + 6, y + 110), (x - 96, y + 40)], fill=body, width=20)
        d.rounded_rectangle([x - 130, y - 30, x - 70, y + 70], 8, fill=(30, 30, 40), outline=INK, width=3)
        d.rectangle([x - 124, y - 22, x - 76, y + 60], fill=(235, 240, 250))
        dolphin(d, x - 100, y + 30, 0.18, False, 0)

def dolphin(d, x, y, s, talk, tt, pose=None):
    S = lambda v: int(v * s)
    blue, belly = (59, 130, 196), (168, 212, 240)
    # corps : costume
    d.rounded_rectangle([x - S(80), y + S(40), x + S(80), y + S(300)], S(36), fill=(28, 28, 32), outline=INK, width=max(1, S(4)))
    d.polygon([(x - S(34), y + S(44)), (x + S(34), y + S(44)), (x, y + S(150))], fill=(250, 250, 250))
    d.polygon([(x - S(12), y + S(60)), (x + S(12), y + S(60)), (x + S(16), y + S(150)), (x, y + S(170)), (x - S(16), y + S(150))], fill=(214, 40, 40))
    # bras
    if pose == "point":
        d.line([(x - S(70), y + S(90)), (x - S(200), y + S(30))], fill=(28, 28, 32), width=max(2, S(30)))
        d.ellipse([x - S(222), y + S(12), x - S(186), y + S(48)], fill=blue, outline=INK, width=max(1, S(3)))
    elif pose == "board":
        d.line([(x - S(70), y + S(90)), (x - S(170), y - S(40))], fill=(28, 28, 32), width=max(2, S(30)))
        d.ellipse([x - S(190), y - S(64), x - S(154), y - S(28)], fill=blue, outline=INK, width=max(1, S(3)))
    elif pose == "tie":
        for sx in (-1, 1):
            d.line([(x + sx * S(70), y + S(110)), (x + sx * S(16), y + S(70))], fill=(28, 28, 32), width=max(2, S(26)))
        d.ellipse([x - S(30), y + S(50), x + S(30), y + S(86)], fill=blue, outline=INK, width=max(1, S(3)))
    # tête
    d.polygon([(x + S(10), y - S(110)), (x + S(60), y - S(150)), (x + S(48), y - S(90))], fill=blue, outline=INK)
    d.ellipse([x - S(75), y - S(110), x + S(75), y + S(50)], fill=blue, outline=INK, width=max(1, S(4)))
    d.ellipse([x - S(118), y - S(18), x - S(30), y + S(36)], fill=blue, outline=INK, width=max(1, S(4)))
    d.ellipse([x - S(110), y - S(6), x + S(40), y + S(46)], fill=belly)
    d.ellipse([x - S(30), y - S(56), x - S(2), y - S(26)], fill=INK)
    d.ellipse([x - S(22), y - S(52), x - S(12), y - S(42)], fill=(255, 255, 255))
    if talk and int(tt * 12) % 2 == 0:
        d.ellipse([x - S(90), y + S(10), x - S(40), y + S(36)], fill=(120, 30, 40), outline=INK, width=max(1, S(3)))
    else:
        d.arc([x - S(100), y - S(10), x - S(20), y + S(30)], 20, 150, fill=INK, width=max(1, S(4)))

def dining(tt, pose_max=None, pose_lea=None, shake=0):
    im = ROOM.copy(); d = ImageDraw.Draw(im)
    person(d, 230 + shake, 720, "max", speaking("max", tt), tt, pose_max)
    person(d, 490, 730, "lea", speaking("lea", tt), tt, pose_lea)
    table(d)
    return im

def outline_text(d, xy, txt, f, fill, sw=6, anchor="mm"):
    d.text(xy, txt, font=f, fill=fill, stroke_width=sw, stroke_fill=INK, anchor=anchor)

def label(d, txt):
    f = font(30); w = d.textlength(txt, font=f)
    d.rectangle([30, 60, 50 + w, 108], fill=(255, 209, 102)); d.text((40, 66), txt, font=f, fill=INK)

# ---------- Tableau : apparition des lignes selon la voix ----------
B0 = starts[3]
BOARD = [(0.56, "1 000 €"), (3.44, "− 50 %  →  500 €"), (7.04, "+ 50 % de 500  →  + 250 €"),
         (9.25, "Total : 750 €"), (12.72, "Perdu : 250 €  (− 25 %)"), (21.92, "Après − 50 %, il faut + 100 %")]

def board_frame(tt):
    lt = tt - B0
    im = BOARDBG.copy(); d = ImageDraw.Draw(im)
    f = font(33); y = 200
    for k, (at, txt) in enumerate(BOARD):
        if lt >= at:
            col = (255, 230, 120) if k in (3, 5) else (255, 120, 120) if k == 4 else (245, 245, 240)
            d.text((80, y), txt, font=f, fill=col); y += 62
    # barre : 1000 → 500 → 750
    x0, x1, by = 80, 640, 640
    full = x1 - x0
    if lt >= 0.56:
        d.rectangle([x0, by, x1, by + 70], outline=(245, 245, 240), width=3)
        val = 1000
        if lt >= 3.44: val = 1000 - 500 * min(1, (lt - 3.44) / 0.6)
        if lt >= 7.04: val = 500 + 250 * min(1, (lt - 7.04) / 0.6)
        col = (120, 200, 140) if lt >= 7.04 else (230, 90, 90) if lt >= 3.44 else (120, 170, 230)
        d.rectangle([x0 + 3, by + 3, x0 + int(full * val / 1000), by + 67], fill=col)
        d.text((x0, by + 82), f"{int(round(val)):,} €".replace(",", " "), font=font(30), fill=(245, 245, 240))
        if lt >= 12.72:
            d.rectangle([x0 + int(full * 0.75), by + 3, x1 - 3, by + 67], fill=(120, 40, 40))
            d.text((x0 + int(full * 0.75) + 8, by + 18), "− 250", font=font(28), fill=(255, 200, 200))
    dolphin(d, 590, 930, 0.9, speaking("seck", tt), tt, "board")
    return im

def frame(tt):
    if tt < FREEZE_START:  # scène 1
        im = dining(tt, pose_max="fork" if tt < starts[1] else None)
    elif tt < starts[3]:   # gel, MR SECK entre, compte à rebours
        im = ImageOps.grayscale(FROZEN).convert("RGB"); d = ImageDraw.Draw(im)
        if tt < starts[2]:
            k = (tt - FREEZE_START) / 0.25
            if k > 0: outline_text(d, (W // 2, 420), "STOP", font(int(140 * min(1.15, k))), (230, 50, 50), 10)
        else:
            k = min(1, (tt - starts[2]) / 0.6)
            dolphin(d, int(860 - 300 * k), 760, 0.95, speaking("seck", tt), tt, "point")
            if tt >= COUNT_START:
                n = 3 - int(tt - COUNT_START)
                if n >= 1:
                    d.ellipse([W // 2 - 110, 300, W // 2 + 110, 520], fill=(255, 209, 102), outline=INK, width=8)
                    outline_text(d, (W // 2, 410), str(n), font(150), (255, 255, 255), 8)
    elif tt < starts[4] - 0.1:
        im = board_frame(tt)
    elif tt < starts[8] - 0.1:  # reprise
        shake = int(8 * math.sin(tt * 60)) if starts[6] <= tt <= starts[6] + 0.9 else 0
        im = dining(tt, pose_lea="phone" if tt >= starts[7] - 0.1 else None, shake=shake)
        label(ImageDraw.Draw(im), "LA REPRISE")
    else:                       # conclusion
        im = FINAL.copy(); d = ImageDraw.Draw(im)
        tie = starts[8] + 4.0 <= tt <= starts[8] + 5.2
        dolphin(d, W // 2, 760, 1.1, speaking("seck", tt), tt, "tie" if tie else None)
        outline_text(d, (W // 2, 260), "− 50 % puis + 50 %", font(56), (255, 255, 255))
        outline_text(d, (W // 2, 340), "≠ retour à zéro", font(56), (255, 209, 102))
        if tt >= starts[8] + CLIPS[8][1] + GAP:
            outline_text(d, (W // 2, 1110), "MR SECK", font(72), (255, 255, 255), 8)
    d = ImageDraw.Draw(im)
    d.text((W - 24, 40), "MR SECK", font=font(24), fill=(255, 255, 255), anchor="ra")
    c = caption(tt)
    if c:
        w, role, age = c
        size = int(76 * (0.85 + 0.15 * min(1, age / 0.08)))
        outline_text(d, (W // 2, 1140 if tt < starts[8] else 1000), w, font(size), COL[role], 7)
    return im

ROOM, BOARDBG, FINAL = room_bg(), board_bg(), final_bg()
FROZEN = dining(FREEZE_START - 0.01)
FROZEN = Image.blend(FROZEN, Image.new("RGB", (W, H), (0, 0, 0)), 0.25)

def main():
    out = sys.argv[1]; adir = sys.argv[2] if len(sys.argv) > 2 else None
    mp3 = sorted(glob.glob(os.path.join(adir, "0[1-9]_*.mp3"))) if adir else []
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if len(mp3) == 9:
        for m in mp3: cmd += ["-i", m]
        parts = [f"[{i + 1}:a]adelay={int(starts[i] * 1000)}|{int(starts[i] * 1000)}[a{i}]" for i in range(9)]
        cmd += ["-filter_complex", ";".join(parts) + ";" + "".join(f"[a{i}]" for i in range(9)) + "amix=inputs=9:normalize=0[a]",
                "-map", "0:v", "-map", "[a]", "-c:a", "aac", "-b:a", "160k"]
    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-t", f"{TOTAL:.2f}", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(TOTAL * FPS)):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    print(f"{out} — {TOTAL:.1f} s — audio: {'oui' if len(mp3) == 9 else 'non (muet)'}")

if __name__ == "__main__":
    main()
