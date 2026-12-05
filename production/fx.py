"""Effets sonores et musique de fond fabriqués par code (synthèse numpy).

Aucun son généré par IA : chaque effet est une formule (sinus, bruit filtré, enveloppes).
build_track(events, total) renvoie un tableau stéréo float32 à 44,1 kHz.
"""
import numpy as np

SR = 44100
rng = np.random.default_rng(7)

def _t(d): return np.arange(int(d * SR)) / SR
def _env(n, a=0.005, r=None):
    e = np.ones(n); na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na)
    if r: nr = min(n, int(r * SR)); e[-nr:] *= np.linspace(1, 0, nr)
    return e
def _lp(x, k):  # passe-bas simple (moyenne glissante)
    k = max(1, int(k)); return np.convolve(x, np.ones(k) / k, mode="same")
def _sweep(f0, f1, d):
    t = _t(d); f = np.geomspace(f0, f1, len(t)); return np.sin(2 * np.pi * np.cumsum(f) / SR)

def whoosh(d=0.32):
    n = int(d * SR); x = rng.standard_normal(n)
    lo, hi = _lp(x, 30), _lp(x, 6)
    mix = np.linspace(0, 1, n) ** 1.5
    y = (lo * (1 - mix) + hi * mix) * np.sin(np.linspace(0, np.pi, n)) ** 2
    return 0.9 * y / (np.abs(y).max() + 1e-9)

def pop():
    d = 0.09; y = _sweep(900, 260, d) * np.exp(-_t(d) * 40)
    return 0.7 * y

def hit():   # coup sourd + claquement (texte d'alerte en rouge)
    d = 0.45; t = _t(d)
    y = np.sin(2 * np.pi * np.cumsum(np.geomspace(120, 45, len(t))) / SR) * np.exp(-t * 9)
    y[:600] += rng.standard_normal(600) * np.linspace(0.6, 0, 600)
    return 0.95 * y

def boom():
    d = 0.9; t = _t(d)
    y = np.sin(2 * np.pi * np.cumsum(np.geomspace(80, 32, len(t))) / SR) * np.exp(-t * 4)
    y += _lp(rng.standard_normal(len(t)), 40) * np.exp(-t * 7) * 0.8
    return y / np.abs(y).max()

def cash():  # « ka-ching » : clic + deux notes de clochette
    d = 0.7; t = _t(d); y = np.zeros(len(t))
    y[:400] = rng.standard_normal(400) * 0.5
    s = int(0.06 * SR)
    for f, a in ((1318.5, 0.5), (1760, 0.45), (2637, 0.2)):
        y[s:] += a * np.sin(2 * np.pi * f * t[: len(t) - s]) * np.exp(-t[: len(t) - s] * 6)
    return 0.8 * y / np.abs(y).max()

def fall():  # sifflet descendant (argent qui part)
    d = 0.8; y = _sweep(1400, 160, d) * _env(int(d * SR), 0.01, 0.2) * 0.45
    return y

def buzzer():
    d = 0.42; t = _t(d); y = np.sign(np.sin(2 * np.pi * 150 * t)) * 0.3 + np.sign(np.sin(2 * np.pi * 151.5 * t)) * 0.3
    return _lp(y, 8) * _env(len(t), 0.005, 0.05)

def ring():
    d = 1.0; t = _t(d)
    y = (np.sin(2 * np.pi * 440 * t) + np.sin(2 * np.pi * 480 * t)) * (np.sin(2 * np.pi * 20 * t) > 0)
    return 0.25 * y * _env(len(t), 0.01, 0.05)

def tick():
    d = 0.03; return rng.standard_normal(int(d * SR)) * np.exp(-_t(d) * 200) * 0.5

def boing():  # ressort comique (gag)
    d = 0.45; t = _t(d); f = 300 + 120 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 3)
    return 0.35 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4)

def sting():  # fin à suspense
    d = 2.2; t = _t(d)
    y = sum(np.sin(2 * np.pi * f * t) for f in (110, 116.5, 164.8, 233)) * np.exp(-t * 1.6) * 0.3
    y += boom()[: len(t)] * 0.8 if len(boom()) >= len(t) else np.pad(boom(), (0, len(t) - len(boom())))
    return y / np.abs(y).max()

def riser(d=1.4):
    n = int(d * SR); x = _lp(rng.standard_normal(n), 3) * np.linspace(0, 1, n) ** 2
    return 0.5 * (x + 0.5 * _sweep(200, 1400, d) * np.linspace(0, 1, n) ** 2)

def shatter():  # verre / horloge qui éclate
    d = 0.7; t = _t(d); y = np.zeros(len(t))
    for _ in range(40):
        st = int(rng.uniform(0, 0.35) * SR); f = rng.uniform(2500, 7000); n = int(0.08 * SR)
        seg = np.sin(2 * np.pi * f * _t(0.08)) * np.exp(-_t(0.08) * 60) * rng.uniform(0.2, 0.6)
        y[st:st + n] += seg[: len(y) - st]
    y[:2000] += rng.standard_normal(2000) * np.linspace(0.8, 0, 2000)
    return y / np.abs(y).max()

def stamp():  # coup de tampon
    d = 0.25; t = _t(d)
    y = np.sin(2 * np.pi * np.cumsum(np.geomspace(180, 60, len(t))) / SR) * np.exp(-t * 25)
    y[:500] += rng.standard_normal(500) * np.linspace(1, 0, 500)
    return y / np.abs(y).max()

def coin():  # pièce / jeton qui tinte
    d = 0.35; t = _t(d)
    return (np.sin(2 * np.pi * 2093 * t) * 0.6 + np.sin(2 * np.pi * 3136 * t) * 0.4) * np.exp(-t * 14)

def ding():  # notification
    d = 0.5; t = _t(d)
    return (np.sin(2 * np.pi * 1568 * t) + 0.5 * np.sin(2 * np.pi * 2349 * t)) * np.exp(-t * 7) * 0.6

def type_():  # touche de machine à écrire
    d = 0.04; return _lp(rng.standard_normal(int(d * SR)), 2) * np.exp(-_t(d) * 120)

def swoosh_up():
    d = 0.22; n = int(d * SR); x = _lp(rng.standard_normal(n), 4) * np.sin(np.linspace(0, np.pi, n))
    return 0.6 * x / np.abs(x).max() + 0.25 * _sweep(400, 1600, d) * np.sin(np.linspace(0, np.pi, n))

def click():
    d = 0.05; return rng.standard_normal(int(d * SR)) * np.exp(-_t(d) * 150)

SFX = {"shatter": (shatter, 0.45), "stamp": (stamp, 0.6), "coin": (coin, 0.35), "ding": (ding, 0.4),
       "type": (type_, 0.25), "swoosh": (swoosh_up, 0.28), "click": (click, 0.5),"whoosh": (whoosh, 0.30), "pop": (pop, 0.32), "hit": (hit, 0.55), "boom": (boom, 0.75), "cash": (cash, 0.45),
       "fall": (fall, 0.40), "buzzer": (buzzer, 0.30), "ring": (ring, 0.35), "tick": (tick, 0.25), "boing": (boing, 0.40),
       "sting": (sting, 0.70), "riser": (riser, 0.30), "sparkle": (lambda: sum(np.sin(2*np.pi*f*_t(0.4))*np.exp(-_t(0.4)*9)*np.exp(-((_t(0.4)-o)**2)*900) for f,o in ((2637,0.02),(3136,0.08),(3951,0.14))), 0.25)}

def honk():   # klaxon de petite voiture, deux notes
    d = 0.32; t = _t(d); y = np.zeros(len(t))
    for a, b, f in ((0, 0.13, 392), (0.17, 0.32, 330)):
        m = (t >= a) & (t < b); y[m] = np.sign(np.sin(2 * np.pi * f * t[m])) * 0.5 + np.sin(2 * np.pi * 2 * f * t[m]) * 0.3
    return _lp(y, 3) * 0.7

def carpass():   # voiture qui passe (souffle qui monte et descend)
    d = 1.2; n = int(d * SR); x = _lp(rng.standard_normal(n), 10)
    env = np.exp(-((np.linspace(-1, 1, n)) ** 2) * 6)
    return 0.8 * x / np.abs(x).max() * env + 0.25 * _sweep(140, 90, d) * env

def chirp():   # oiseau
    y = np.zeros(int(0.45 * SR))
    for k in range(3):
        d = 0.07; seg = _sweep(3200, 4600, d) * np.sin(np.linspace(0, np.pi, int(d * SR))); a = int(k * 0.13 * SR)
        y[a:a + len(seg)] += seg
    return y * 0.5

def step():   # pas feutré
    d = 0.08; t = _t(d)
    return (np.sin(2 * np.pi * 90 * t) * 0.7 + _lp(rng.standard_normal(len(t)), 6) * 0.5) * np.exp(-t * 60)

def jingle():   # grelots de fête
    d = 0.7; y = np.zeros(int(d * SR))
    for k in range(7):
        a = int(k * 0.08 * SR); dd = 0.25; t = _t(dd)
        seg = sum(np.sin(2 * np.pi * f * t) for f in (2960, 3730, 4400)) * np.exp(-t * 25) * 0.25
        y[a:a + len(seg)] += seg[: len(y) - a]
    return y

def slide_up():   # sifflet à coulisse (saut comique)
    d = 0.35; return _sweep(500, 1500, d) * np.sin(np.linspace(0, np.pi, int(d * SR))) * 0.6

def slide_down():
    d = 0.45; return _sweep(1400, 350, d) * np.sin(np.linspace(0, np.pi, int(d * SR))) * 0.6

def wind():   # vent du désert (gag du buisson qui roule)
    d = 2.2; n = int(d * SR); x = _lp(rng.standard_normal(n), 40)
    return x / np.abs(x).max() * np.sin(np.linspace(0, np.pi, n)) * 0.9

def plop():   # bulle de réaction
    d = 0.12; return _sweep(300, 900, d) * np.exp(-_t(d) * 25)

SFX.update({"honk": (honk, 0.35), "carpass": (carpass, 0.22), "chirp": (chirp, 0.18), "step": (step, 0.35), "jingle": (jingle, 0.3),
            "slide_up": (slide_up, 0.35), "slide_down": (slide_down, 0.35), "wind": (wind, 0.35), "plop": (plop, 0.35)})

def fly():   # mouche qui bourdonne
    d = 1.4; t = _t(d); f = 210 + 25 * np.sin(2 * np.pi * 3 * t)
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (0.5 + 0.5 * np.sin(2 * np.pi * 11 * t))
    return _lp(x, 4) * np.sin(np.linspace(0, np.pi, len(t))) * 0.5

def yawn():   # bâillement (glissando grave)
    d = 0.9; t = _t(d); f = np.interp(t, [0, 0.3, 0.9], [180, 260, 120])
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.linspace(0, np.pi, len(t))) * 0.5 * (1 + 0.3 * np.sin(2 * np.pi * 6 * t))

SFX.update({"fly": (fly, 0.22), "yawn": (yawn, 0.35)})

def laugh():   # petits rires « ha-ha-ha » (voyelle synthétique, trois syllabes qui descendent)
    out = []
    for j, f0 in enumerate((260, 240, 220, 205)):
        d = 0.13; t = _t(d)
        src = np.sign(np.sin(2 * np.pi * f0 * t)) * 0.5 + 0.5 * np.sin(2 * np.pi * f0 * 2 * t)
        y = _lp(src, 6) * np.sin(np.linspace(0, np.pi, len(t))) ** 0.7
        y += 0.15 * rng.standard_normal(len(t)) * np.exp(-t * 40)
        out += [y, np.zeros(int(0.05 * SR))]
    y = np.concatenate(out); return 0.55 * y / (np.abs(y).max() + 1e-9)

def tictac():   # horloge : tic (aigu) + tac (grave)
    a = np.sin(2 * np.pi * 2400 * _t(0.03)) * np.exp(-_t(0.03) * 160)
    b = np.sin(2 * np.pi * 1500 * _t(0.03)) * np.exp(-_t(0.03) * 160)
    return 0.6 * np.concatenate([a, np.zeros(int(0.47 * SR)), b, np.zeros(int(0.1 * SR))])

SFX.update({"laugh": (laugh, 0.3), "tictac": (tictac, 0.3)})

# ---- sons d'accroche (hook) : impact grave, glitch, scratch de disque, bip REC ----
def bassdrop():   # impact grave qui descend + souffle (le « drop » d'ouverture)
    d = 1.3; t = _t(d)
    y = np.sin(2 * np.pi * np.cumsum(np.geomspace(150, 28, len(t))) / SR) * np.exp(-t * 2.6)
    y = np.tanh(y * 2.4)                                              # saturation : plus de punch
    y[:1500] += rng.standard_normal(1500) * np.linspace(0.9, 0, 1500)  # claque d'attaque
    y += _lp(rng.standard_normal(len(t)), 12) * 0.25 * np.exp(-t * 5)
    return 0.95 * y / (np.abs(y).max() + 1e-9)
def glitch():   # rafales numériques hachées
    d = 0.32; n = int(d * SR); y = np.zeros(n); r = np.random.default_rng(11)
    for j in range(7):
        a = r.integers(0, n - 2000); m = r.integers(600, 2000); f = r.uniform(300, 2400)
        seg = np.sign(np.sin(2 * np.pi * f * _t(m / SR))) * 0.6 + r.standard_normal(m) * 0.4
        y[a:a + m] += seg[: len(y[a:a + m])] * r.uniform(0.5, 1)
    y = np.round(y * 6) / 6                                           # « bitcrush »
    return 0.7 * y / (np.abs(y).max() + 1e-9)
def scratch():   # scratch de disque (aller-retour)
    d = 0.36; t = _t(d); f = 300 + 900 * np.abs(np.sin(2 * np.pi * 2.8 * t))
    y = (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + _lp(rng.standard_normal(len(t)), 3) * 0.5) * np.sin(np.linspace(0, np.pi, len(t)))
    return 0.75 * y / (np.abs(y).max() + 1e-9)
def recbeep():   # bip caméra REC
    t = _t(0.16); y = np.sin(2 * np.pi * 1760 * t) * _env(len(t), 0.002, 0.03)
    return 0.5 * y
def slam():   # texte qui s'écrase : coup + petit souffle
    d = 0.3; t = _t(d)
    y = np.sin(2 * np.pi * np.cumsum(np.geomspace(220, 60, len(t))) / SR) * np.exp(-t * 16)
    y[:800] += rng.standard_normal(800) * np.linspace(0.8, 0, 800)
    return 0.9 * y / (np.abs(y).max() + 1e-9)
SFX.update({"bassdrop": (bassdrop, 0.95), "glitch": (glitch, 0.45), "scratch": (scratch, 0.45), "recbeep": (recbeep, 0.35), "slam": (slam, 0.6)})

def street_ambience(total, seed=5):
    """Ambiance de rue douce : rumeur lointaine de la ville."""
    r = np.random.default_rng(seed); n = int(total * SR); t = np.arange(n) / SR
    x = _lp(r.standard_normal(n), 50) - _lp(r.standard_normal(n), 200)
    x *= 0.7 + 0.3 * np.sin(2 * np.pi * 0.09 * t)
    return 0.5 * x / (np.abs(x).max() + 1e-9)

def music(total, bpm=104):
    """Fond rythmé discret : grosse caisse, charleston, basse en mineur."""
    n = int(total * SR); y = np.zeros(n); beat = 60 / bpm
    kick = np.sin(2 * np.pi * np.cumsum(np.geomspace(110, 45, int(0.18 * SR))) / SR) * np.exp(-_t(0.18) * 22)
    hat = np.diff(rng.standard_normal(int(0.04 * SR) + 1)) * np.exp(-_t(0.04) * 90) * 0.25
    notes = [55.0, 43.65, 49.0, 41.2]  # La, Fa, Sol, Mi (graves)
    k = 0
    while k * beat < total:
        s = int(k * beat * SR)
        if s + len(kick) < n: y[s:s + len(kick)] += kick * 0.8
        h = int((k + 0.5) * beat * SR)
        if h + len(hat) < n: y[h:h + len(hat)] += hat
        if k % 4 == 0:
            f = notes[(k // 4) % 4]; d = 4 * beat; tt = _t(d); m = min(len(tt), n - s)
            b = (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * 2 * f * tt)) * 0.22
            pulse = 0.6 + 0.4 * np.abs(np.sin(np.pi * tt / beat))
            y[s:s + m] += (b * pulse)[:m]
        k += 1
    return y

def ambience(total, seed=11):
    """Ambiance de salle de casino : brouhaha lointain, machines qui jinglent, jetons qui tintent."""
    r = np.random.default_rng(seed); n = int(total * SR); t = np.arange(n) / SR
    crowd = _lp(r.standard_normal(n), 18) - _lp(r.standard_normal(n), 60)
    crowd *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.13 * t) * np.sin(2 * np.pi * 0.07 * t + 1)
    y = 0.5 * crowd / (np.abs(crowd).max() + 1e-9)
    k = r.uniform(0.5, 2.0)
    while k < total - 1:
        i = int(k * SR)
        if r.random() < 0.55:   # jingle de machine : 3-4 notes montantes
            base = r.choice([784, 880, 988, 1047])
            for j, m in enumerate([1, 1.25, 1.5, 2][: r.integers(3, 5)]):
                d = 0.12; tt = _t(d); seg = np.sin(2 * np.pi * base * m * tt) * np.exp(-tt * 18) * 0.18
                a = i + int(j * 0.09 * SR); y[a:a + len(seg)] += seg[: max(0, n - a)]
        else:                   # jetons qui tintent
            for j in range(r.integers(2, 5)):
                d = 0.15; tt = _t(d); seg = np.sin(2 * np.pi * r.uniform(2400, 3600) * tt) * np.exp(-tt * 30) * 0.12
                a = i + int(j * r.uniform(0.04, 0.09) * SR); y[a:a + len(seg)] += seg[: max(0, n - a)]
        k += r.uniform(1.5, 3.5)
    return y

def melody(total, bpm):
    """Petite mélodie pincée (pentatonique) par-dessus la rythmique."""
    n = int(total * SR); y = np.zeros(n); e = 30 / bpm
    notes = [440, 523.3, 587.3, 659.3, 784, 659.3, 587.3, 523.3, 440, 392, 440, 523.3, 659.3, 587.3, 523.3, 392]
    k = 0
    while k * e < total:
        if k % 16 not in (7, 15):
            f = notes[k % 16]; d = 0.22; tt = _t(d)
            seg = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt)) * np.exp(-tt * 14) * 0.12
            a = int(k * e * SR); y[a:a + len(seg)] += seg[: max(0, n - a)]
        k += 1
    return y

AMB = 'casino'
def build_track(events, total, music_gain=0.16, bpm=104, ambience_gain=0.0, melody_gain=0.0):
    n = int((total + 3) * SR); y = np.zeros(n)
    cache = {}
    for name, t in events:
        if name not in cache: f, g = SFX[name]; cache[name] = f() * g
        s = cache[name]; i = max(0, int(t * SR)); m = min(len(s), n - i)
        if m > 0: y[i:i + m] += s[:m]
    y[: int(total * SR)] += music(total, bpm) * music_gain
    if ambience_gain: y[: int(total * SR)] += (street_ambience(total) if AMB == 'rue' else ambience(total)) * ambience_gain
    if melody_gain: y[: int(total * SR)] += melody(total, bpm) * melody_gain
    y = y[: int(total * SR)]
    y /= max(1.0, np.abs(y).max() / 0.9)
    return np.stack([y, y], 1).astype(np.float32)
