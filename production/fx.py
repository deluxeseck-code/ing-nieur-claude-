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

# ---- ambiance « Lumière noire » (fond noir, pictos lumineux) : sons feutrés et cinématiques ----
def cine_hit():   # impact cinématique grave avec longue traîne
    d = 2.6; t = _t(d)
    y = np.sin(2 * np.pi * np.cumsum(np.geomspace(90, 32, len(t))) / SR) * np.exp(-t * 1.6)
    y = np.tanh(y * 1.8)
    tail = _lp(rng.standard_normal(len(t)), 40) * np.exp(-t * 1.2) * 0.35
    y[:900] += rng.standard_normal(900) * np.linspace(0.7, 0, 900)
    y = y + tail
    return 0.95 * y / (np.abs(y).max() + 1e-9)
def ui_tick():   # petit « tic » de verre (apparition d'un élément)
    t = _t(0.06); y = np.sin(2 * np.pi * 3200 * t) * np.exp(-t * 90) + 0.4 * np.sin(2 * np.pi * 5100 * t) * np.exp(-t * 140)
    return 0.6 * y
def shimmer():   # halo qui s'allume : souffle doux + harmoniques aiguës
    d = 0.7; t = _t(d); env = np.sin(np.linspace(0, np.pi, len(t))) ** 2
    y = _lp(rng.standard_normal(len(t)), 4) * 0.4 * env
    for f in (1760, 2217, 2637, 3520): y += np.sin(2 * np.pi * f * t) * 0.12 * env * np.exp(-t * 3)
    return 0.7 * y / (np.abs(y).max() + 1e-9)
def counter():   # compteur qui défile : rafale de tics qui accélère puis ralentit
    d = 1.6; n = int(d * SR); y = np.zeros(n); k = 0.0
    while k < d - 0.05:
        seg = ui_tick() * 0.6; i = int(k * SR); y[i:i + len(seg)] += seg[: n - i]
        k += 0.11 - 0.07 * np.sin(np.pi * k / d)
    return y
def heartbeat():   # battement de cœur grave (tension)
    out = np.zeros(int(1.0 * SR))
    for a, g in ((0.0, 1.0), (0.24, 0.7)):
        t = _t(0.22); s = np.sin(2 * np.pi * 55 * t) * np.exp(-t * 22) * g
        i = int(a * SR); out[i:i + len(s)] += s
    return 0.9 * out
def piano():   # note de piano feutrée (mise en valeur)
    d = 2.2; t = _t(d); f = 440.0
    y = sum(np.sin(2 * np.pi * f * m * t) * a * np.exp(-t * (1.5 + m)) for m, a in ((1, 1.0), (2, 0.4), (3, 0.15), (4, 0.08)))
    return 0.5 * y * _env(len(t), 0.004)
SFX.update({"cine_hit": (cine_hit, 0.9), "ui_tick": (ui_tick, 0.22), "shimmer": (shimmer, 0.22), "counter": (counter, 0.25),
            "heartbeat": (heartbeat, 0.55), "piano": (piano, 0.25)})

def dark_music(total, bpm=72):
    """Nappe sombre et cinématique : drone en la mineur qui respire + arpèges de piano lointains + pulsation sourde."""
    n = int(total * SR); t = np.arange(n) / SR; beat = 60 / bpm
    chords = [(110.0, 130.8, 164.8), (87.3, 110.0, 130.8), (98.0, 123.5, 146.8), (82.4, 98.0, 123.5)]   # Am, F, G, Em
    y = np.zeros(n); bar = 4 * beat
    for j in range(int(total / bar) + 1):
        a, b = int(j * bar * SR), min(n, int((j + 1) * bar * SR + 0.5 * SR))
        if a >= n: break
        tt = t[a:b] - t[a]; ch = chords[j % 4]
        env = np.minimum(1, tt / 0.8) * np.minimum(1, (tt[-1] - tt + 1e-3) / 0.6)
        pad = sum(np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * f * 2.003 * tt) for f in ch)
        y[a:b] += pad * env * 0.10
        for k, f in enumerate((ch[0] * 4, ch[1] * 4, ch[2] * 4, ch[1] * 4)):   # arpège de piano feutré
            s = int(a + k * beat * SR)
            if s >= n: break
            d = int(1.6 * SR); te = np.arange(min(d, n - s)) / SR
            note = (np.sin(2 * np.pi * f * te) + 0.3 * np.sin(4 * np.pi * f * te)) * np.exp(-te * 2.5) * 0.05
            y[s:s + len(note)] += note
            e = s + int(beat * 0.75 * SR)   # écho
            if e < n: m = min(len(note), n - e); y[e:e + m] += note[:m] * 0.35
        s = a   # pulsation sourde à chaque mesure
        p = np.sin(2 * np.pi * 48 * np.arange(int(0.3 * SR)) / SR) * np.exp(-np.arange(int(0.3 * SR)) / SR * 14) * 0.25
        m = min(len(p), n - s); y[s:s + m] += p[:m]
    air = _lp(rng.standard_normal(n), 60) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.05 * t)) * 0.6
    y += air * 0.06
    return y / (np.abs(y).max() + 1e-9)

# ==================== D-020 : ambiances réalistes par scène (synthèse, aucun son IA) ====================
def _bp(x, lo, hi):   # passe-bande par FFT
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))

def _room(x, decay=0.25, wet=0.25, seed=3):   # petite réverbération (bruit à décroissance exponentielle)
    r = np.random.default_rng(seed); n = int(decay * SR * 2)
    ir = r.standard_normal(n) * np.exp(-np.arange(n) / SR / decay * 3); ir /= np.abs(ir).sum() / 4
    w = np.fft.irfft(np.fft.rfft(x, len(x) + n) * np.fft.rfft(ir, len(x) + n))[: len(x)]
    return x * (1 - wet) + w * wet

def babble(dur, voices=9, seed=21, f0r=(95, 230)):
    """Brouhaha de salle : plusieurs voix lointaines (buzz glottal filtré en formants, syllabes à 4-6 Hz)."""
    r = np.random.default_rng(seed); n = int(dur * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for v in range(voices):
        f0 = r.uniform(*f0r) * (1 + 0.06 * np.sin(2 * np.pi * r.uniform(0.2, 0.6) * t + r.uniform(0, 6)))
        ph = 2 * np.pi * np.cumsum(f0) / SR; buzz = (ph / (2 * np.pi)) % 1.0 * 2 - 1
        src = buzz * 0.7 + r.standard_normal(n) * 0.15
        form = _bp(src, 250, 900) * 1.0 + _bp(src, 1000, 2600) * 0.45
        env = np.zeros(n); k = r.uniform(0, 2)   # syllabes en phrases, avec silences
        while k < dur:
            ph_len = r.uniform(0.8, 3.0); end = min(dur, k + ph_len)
            while k < end:
                sl = r.uniform(0.12, 0.26); a, b = int(k * SR), min(n, int((k + sl) * SR))
                env[a:b] = np.sin(np.linspace(0, np.pi, b - a)) * r.uniform(0.5, 1.0); k += sl
            k += r.uniform(0.4, 2.5)
        y += form * _lp(env, 300) * r.uniform(0.5, 1.0)
    y = _lp(y, 6)   # distance : on étouffe les aigus
    y = _room(y, 0.5, 0.45, seed)
    return y / (np.abs(y).max() + 1e-9)

def clink(kind="fork", seed=0):
    r = np.random.default_rng(seed)
    parts = {"fork": (2150, 3420, 5230, 7810), "glass": (1820, 2470, 4630), "plate": (980, 1630, 2890, 4100)}[kind]
    dk = {"fork": 38, "glass": 9, "plate": 22}[kind]; d = 0.6 if kind == "glass" else 0.3; tt = _t(d)
    y = sum(np.sin(2 * np.pi * f * r.uniform(0.97, 1.03) * tt) * np.exp(-tt * dk * (1 + j * 0.4)) / (j + 1) for j, f in enumerate(parts))
    y[: int(0.003 * SR)] += r.standard_normal(int(0.003 * SR)) * 0.6
    return y * 0.5

def resto_ambience(total, seed=31):
    """Restaurant : brouhaha, couverts, verres, assiettes, rires lointains."""
    r = np.random.default_rng(seed); n = int(total * SR)
    y = babble(total, 10, seed) * 0.55
    y += _lp(r.standard_normal(n), 80) * 0.05   # souffle de la salle (ventilation)
    k = r.uniform(0.2, 0.8)
    while k < total - 0.7:
        kind = r.choice(["fork", "fork", "fork", "glass", "plate"]); s = clink(kind, int(k * 100)) * r.uniform(0.08, 0.22)
        s = _room(s, 0.4, 0.5, int(k * 10)); i = int(k * SR); m = min(len(s), n - i); y[i:i + m] += s[:m]
        k += r.uniform(0.35, 1.6)
    k = r.uniform(4, 8)
    while k < total - 1.5:   # rire lointain d'une autre table
        s = _lp(laugh(), 5) * 0.08; s = _room(s, 0.5, 0.6); i = int(k * SR); m = min(len(s), n - i); y[i:i + m] += s[:m]
        k += r.uniform(7, 14)
    return y

def home_ambience(total, seed=41):
    """Appartement le soir : silence de pièce, frigo qui ronronne, horloge, voiture qui passe dehors."""
    r = np.random.default_rng(seed); n = int(total * SR); t = np.arange(n) / SR
    y = _lp(r.standard_normal(n), 120) * 0.10
    y += (np.sin(2 * np.pi * 100 * t) + 0.4 * np.sin(2 * np.pi * 200 * t)) * 0.012 * (0.8 + 0.2 * np.sin(2 * np.pi * 0.1 * t))
    k = 0.3
    while k < total - 0.2:   # horloge feutrée
        s = _lp(tick(), 3) * (0.09 if int(k) % 2 else 0.065); i = int(k * SR); m = min(len(s), n - i); y[i:i + m] += s[:m]; k += 1.0
    k = r.uniform(2, 5)
    while k < total - 2:
        s = _lp(carpass(), 8) * 0.25; i = int(k * SR); m = min(len(s), n - i); y[i:i + m] += s[:m]; k += r.uniform(9, 16)
    return y

def card_tap():   # carte bancaire posée sur une table en bois
    tt = _t(0.12); y = rng.standard_normal(len(tt)) * np.exp(-tt * 90)
    y = _bp(y, 900, 6000) * 0.8 + np.sin(2 * np.pi * 320 * tt) * np.exp(-tt * 60) * 0.5
    return _room(y, 0.3, 0.3)
def bill_drop():  # porte-addition en cuir posé : choc mat
    tt = _t(0.25); y = _lp(rng.standard_normal(len(tt)), 12) * np.exp(-tt * 30) * 2.5 + np.sin(2 * np.pi * 140 * tt) * np.exp(-tt * 25) * 0.6
    return _room(y, 0.3, 0.3)
def door():       # porte d'entrée qui se ferme + loquet
    tt = _t(0.6); y = _lp(rng.standard_normal(len(tt)), 25) * np.exp(-tt * 9) * 1.6 + np.sin(2 * np.pi * 75 * tt) * np.exp(-tt * 12) * 0.9
    i = int(0.08 * SR); lt = _t(0.05); y[i:i + len(lt)] += _bp(rng.standard_normal(len(lt)), 2000, 8000) * np.exp(-lt * 80) * 0.6
    return _room(y, 0.4, 0.35)
def keys():       # trousseau de clés
    y = np.zeros(int(0.5 * SR))
    for j in range(6):
        s = clink("fork", 50 + j) * 0.5; i = int(rng.uniform(0, 0.35) * SR); y[i:i + len(s)] += s[: len(y) - i]
    return _bp(y, 2500, 12000)
def switch():     # interrupteur
    tt = _t(0.05); return _bp(rng.standard_normal(len(tt)), 1500, 9000) * np.exp(-tt * 140) * 0.8
def glass_set():  # verre posé
    return clink("glass", 9) * 0.6
SFX.update({"card_tap": (card_tap, 0.55), "bill_drop": (bill_drop, 0.6), "door": (door, 0.55), "keys": (keys, 0.25),
            "switch": (switch, 0.4), "clink": (glass_set, 0.3), "steps": (lambda: np.concatenate([step(), np.zeros(int(0.12 * SR)), step(), np.zeros(int(0.12 * SR)), step()]), 0.3)})

def magasin_bed(total, seed=101):
    """Supermarché : brouhaha clair, bips de caisse, tapis roulant, chariot qui roule, carillon d'annonce lointain."""
    r = np.random.default_rng(seed); n = int(total * SR)
    y = babble(total, 6, seed, (120, 260)) * 0.16 + _lp(r.standard_normal(n), 40) * 0.06
    k = r.uniform(0.3, 1.2)
    while k < total - 0.5:   # bips de lecteur code-barres (souvent par séries)
        for _ in range(int(r.integers(1, 4))):
            i = int(k * SR); m = int(0.09 * SR)
            if i + m < n:
                t = np.arange(m) / SR; y[i:i + m] += np.sin(2 * np.pi * 2900 * t) * _env(m, 0.002, 0.03) * 0.05
            k += r.uniform(0.35, 0.8)
        k += r.uniform(1.0, 3.0)
    k = r.uniform(2, 5)
    while k < total - 2:   # chariot qui roule (grondement + cliquetis)
        m = int(r.uniform(1.2, 2.2) * SR); i = int(k * SR)
        if i + m < n:
            g = _bp(r.standard_normal(m), 80, 900) * np.sin(np.linspace(0, np.pi, m)) * 0.05
            g += _bp(r.standard_normal(m), 2500, 6000) * (np.sin(np.arange(m) / SR * 2 * np.pi * 9) > 0.9) * 0.02
            y[i:i + m] += g
        k += r.uniform(6, 11)
    k = r.uniform(10, 20)
    while k < total - 2:   # carillon d'annonce lointain (deux notes)
        for j, f in enumerate((660, 523)):
            i = int((k + j * 0.35) * SR); m = int(0.6 * SR)
            if i + m < n:
                t = np.arange(m) / SR; y[i:i + m] += _room(np.sin(2 * np.pi * f * t) * np.exp(-t * 5) * 0.025, 0.5, 0.5, j)[:m]
        k += r.uniform(25, 40)
    return y
def scene_bed(total, segments, xf=0.35):
    """segments : [(t0, t1, 'resto'|'home'|'none')] → lit sonore avec fondus enchaînés."""
    n = int(total * SR); y = np.zeros(n); beds = {}
    merged = []
    for t0, t1, kind in sorted(segments):   # fusionne les segments contigus de même ambiance
        if merged and merged[-1][2] == kind and t0 - merged[-1][1] < 0.05: merged[-1] = (merged[-1][0], max(t1, merged[-1][1]), kind)
        else: merged.append((t0, t1, kind))
    for t0, t1, kind in merged:
        if kind == "none": continue
        if kind not in beds: beds[kind] = {"resto": resto_ambience, "home": home_ambience, "cabinet": cabinet_ambience, "street": street_bed, "accueil": accueil_bed, "ecole": ecole_bed, "bureau": bureau_bed, "magasin": magasin_bed}[kind](total)
        a, b = int(max(0, t0 - xf) * SR), int(min(total, t1 + xf) * SR)
        env = np.ones(b - a); f = int(xf * SR)
        if t0 > 0: env[:f] = np.linspace(0, 1, f)
        if t1 < total: env[-f:] *= np.linspace(1, 0, f)
        y[a:b] += beds[kind][a:b] * env
    return y

def underscore(total, segments, bpm=66, kind="dark"):
    """Musique de série discrète : nappe + piano (dark_music) seulement sur les segments demandés, avec fondus."""
    m = (bright_music(total, 84) if kind == "bright" else dark_music(total, bpm)); n = int(total * SR); g = np.zeros(n)
    for t0, t1, lvl in segments:
        a, b = int(t0 * SR), int(min(total, t1) * SR); g[a:b] = lvl
    k = int(0.8 * SR); c = np.cumsum(np.concatenate([np.zeros(k), g])); g = (c[k:] - c[:-k]) / k
    return m * g

def cabinet_ambience(total, seed=51):
    """Cabinet dentaire : souffle de la pièce, aspiration par moments, petits instruments, bip du fauteuil, fraise au loin."""
    r = np.random.default_rng(seed); n = int(total * SR); t = np.arange(n) / SR
    y = _lp(r.standard_normal(n), 90) * 0.08 + np.sin(2 * np.pi * 60 * t) * 0.006
    k = r.uniform(1, 3)
    while k < total - 2:   # aspiration (souffle aigu qui monte et descend)
        d = r.uniform(1.0, 2.6); m = int(d * SR); i = int(k * SR)
        if i + m < n:
            s = _bp(r.standard_normal(m), 1800, 9000) * np.sin(np.linspace(0, np.pi, m)) ** 0.5 * 0.16
            y[i:i + m] += s
        k += r.uniform(4, 9)
    k = r.uniform(0.5, 1.5)
    while k < total - 0.5:   # instruments posés sur le plateau
        s = clink(r.choice(["fork", "plate"]), int(k * 77)) * r.uniform(0.05, 0.12); s = _room(s, 0.25, 0.3, int(k))
        i = int(k * SR); m = min(len(s), n - i); y[i:i + m] += s[:m]; k += r.uniform(0.8, 2.4)
    k = r.uniform(5, 9)
    while k < total - 1:   # fraise lointaine (cabinet voisin)
        d = r.uniform(0.4, 0.9); tt = _t(d); f = 5200 + 300 * np.sin(2 * np.pi * 7 * tt)
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.linspace(0, np.pi, len(tt))) * 0.012
        i = int(k * SR); m = min(len(s), n - i); y[i:i + m] += s[:m]; k += r.uniform(10, 18)
    k = r.uniform(7, 12)
    while k < total - 1:   # bip du fauteuil
        tt = _t(0.09); s = np.sin(2 * np.pi * 1320 * tt) * _env(len(tt), 0.005, 0.03) * 0.05
        i = int(k * SR); y[i:i + len(s)] += s[: n - i]; k += r.uniform(12, 20)
    return y

def bright_music(total, bpm=84):
    """Nappe claire et optimiste : accords majeurs doux + petites notes pincées."""
    n = int(total * SR); t = np.arange(n) / SR; beat = 60 / bpm; bar = 4 * beat
    chords = [(130.8, 164.8, 196.0), (110.0, 130.8, 164.8), (87.3, 110.0, 130.8), (98.0, 123.5, 146.8)]   # C, Am, F, G
    y = np.zeros(n)
    for j in range(int(total / bar) + 1):
        a, b = int(j * bar * SR), min(n, int((j + 1) * bar * SR + 0.4 * SR))
        if a >= n: break
        tt = t[a:b] - t[a]; ch = chords[j % 4]
        env = np.minimum(1, tt / 0.6) * np.minimum(1, (tt[-1] - tt + 1e-3) / 0.5)
        y[a:b] += sum(np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * 2.002 * f * tt) for f in ch) * env * 0.08
        for k, f in enumerate((ch[0] * 4, ch[2] * 4, ch[1] * 4, ch[2] * 4, ch[0] * 4, ch[1] * 4, ch[2] * 4, ch[1] * 8)):
            s = int(a + k * beat / 2 * SR)
            if s >= n: break
            te = np.arange(min(int(0.5 * SR), n - s)) / SR
            y[s:s + len(te)] += np.sin(2 * np.pi * f * te) * np.exp(-te * 9) * 0.035
    return y / (np.abs(y).max() + 1e-9)

def suction():   # aspiration courte (bruitage)
    m = int(0.9 * SR); return _bp(rng.standard_normal(m), 1800, 9000) * np.sin(np.linspace(0, np.pi, m)) ** 0.4 * 0.7
def autoclave_beep():
    y = np.zeros(int(0.6 * SR))
    for j in range(3):
        tt = _t(0.1); s = np.sin(2 * np.pi * 2000 * tt) * _env(len(tt), 0.004, 0.03) * 0.5; i = int(j * 0.18 * SR); y[i:i + len(s)] += s
    return y
SFX.update({"suction": (suction, 0.35), "autoclave": (autoclave_beep, 0.3)})

def street_bed(total, seed=61):
    """Rue en hiver : rumeur de ville, voitures qui passent, pas sur le trottoir."""
    r = np.random.default_rng(seed); n = int(total * SR)
    y = street_ambience(total, seed) * 0.5
    k = r.uniform(1, 4)
    while k < total - 2:
        s = _lp(carpass(), 4) * 0.35; i = int(k * SR); m = min(len(s), n - i); y[i:i + m] += s[:m]; k += r.uniform(5, 11)
    return y

def accueil_bed(total, seed=71):
    """Accueil de mairie : brouhaha léger, ticket d'attente, papiers, tampon au loin."""
    r = np.random.default_rng(seed); n = int(total * SR)
    y = babble(total, 5, seed) * 0.35 + _lp(r.standard_normal(n), 100) * 0.05
    k = r.uniform(2, 5)
    while k < total - 1:
        tt = _t(0.25); s = (np.sin(2 * np.pi * 880 * tt) * (tt < 0.12) + np.sin(2 * np.pi * 660 * tt) * (tt >= 0.12)) * _env(len(tt), 0.005, 0.05) * 0.06
        s = _room(s, 0.5, 0.5); i = int(k * SR); m = min(len(s), n - i); y[i:i + m] += s[:m]; k += r.uniform(7, 13)
    k = r.uniform(3, 6)
    while k < total - 1:
        s = _room(stamp() * 0.08, 0.4, 0.5); i = int(k * SR); m = min(len(s), n - i); y[i:i + m] += s[:m]; k += r.uniform(6, 12)
    return y

def ecole_bed(total, seed=81):
    """Classe de maternelle : petites voix d'enfants au loin, salle qui résonne, crayons et cubes posés, chaise qui frotte."""
    r = np.random.default_rng(seed); n = int(total * SR)
    y = babble(total, 7, seed, (260, 420)) * 0.32 + _lp(r.standard_normal(n), 110) * 0.05
    k = r.uniform(0.6, 1.6)
    while k < total - 0.5:   # crayons / cubes en bois posés sur la table
        s = clink(r.choice(["fork", "plate"]), int(k * 91)) * r.uniform(0.03, 0.07); s = _lp(s, 3); s = _room(s, 0.4, 0.4, int(k))
        i = int(k * SR); m = min(len(s), n - i); y[i:i + m] += s[:m]; k += r.uniform(1.2, 3.5)
    k = r.uniform(3, 6)
    while k < total - 1:   # chaise qui frotte au sol
        m = int(r.uniform(0.25, 0.5) * SR); i = int(k * SR)
        if i + m < n: y[i:i + m] += _bp(r.standard_normal(m), 300, 1400) * np.sin(np.linspace(0, np.pi, m)) * 0.05
        k += r.uniform(6, 12)
    return y

def water_run(d=0.9, seed=5):   # robinet : bruit filtré avec gargouillis
    r = np.random.default_rng(seed); n = int(d * SR); t = np.arange(n) / SR
    y = _bp(r.standard_normal(n), 600, 5000) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 7 * t + r.uniform(0, 3))))
    return _room(y * _env(n, 0.06, 0.25), 0.3, 0.3)
def creak(d=0.6):   # barrière qui pivote
    t = _t(d); f = 180 + 80 * np.sin(2 * np.pi * 1.3 * t)
    y = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5
    return _bp(y, 300, 2500) * _env(len(t), 0.03, 0.2)
def paper(d=0.35, seed=9):   # feuille posée / froissée
    r = np.random.default_rng(seed); n = int(d * SR)
    return _bp(r.standard_normal(n), 2000, 9000) * np.abs(np.sin(np.linspace(0, np.pi * 3, n))) * _env(n, 0.01, 0.1)
SFX.update({"water": (water_run, 0.35), "creak": (creak, 0.25), "paper": (paper, 0.35)})

def bureau_bed(total, seed=91):
    """Open space / salle de réunion : clim, voix lointaines, clavier par rafales, chaise, gobelet posé."""
    r = np.random.default_rng(seed); n = int(total * SR)
    y = babble(total, 4, seed) * 0.2 + _lp(r.standard_normal(n), 60) * 0.07
    k = r.uniform(0.5, 2)
    while k < total - 1:   # rafales de frappe au clavier, assourdies
        m = int(r.uniform(0.6, 1.6) * SR); i = int(k * SR); kk = 0.0
        while kk < m / SR and i + int(kk * SR) + 800 < n:
            j = i + int(kk * SR); y[j:j + 800] += _bp(r.standard_normal(800), 1500, 6000) * np.exp(-np.arange(800) / 120) * r.uniform(0.02, 0.05)
            kk += r.uniform(0.07, 0.16)
        k += r.uniform(3, 7)
    k = r.uniform(4, 8)
    while k < total - 1:   # gobelet / tasse posée
        s = _room(clink("plate", int(k * 31)) * 0.05, 0.4, 0.4, int(k)); i = int(k * SR); m = min(len(s), n - i); y[i:i + m] += s[:m]; k += r.uniform(8, 15)
    return y

# ---- D-023 (19/12/2026) : sons fabriqués pour la vidéo 33. Chaque catégorie garde un sens (Danger, Calcul, Succès),
# les gestes des personnages gardent des sons réels (feutre, effaceur, pouce sur l'écran). ----
def alarm_short():   # Danger : alarme courte, trois bips de réveil (pas une sirène)
    y = np.zeros(int(0.62 * SR)); tt = _t(0.12); n = len(tt)
    for k in range(3):
        s = (np.sign(np.sin(2 * np.pi * 988 * tt)) * 0.5 + np.sin(2 * np.pi * 1976 * tt) * 0.3) * _env(n, 0.004, 0.02)
        i = int(k * 0.2 * SR); y[i:i + n] += _lp(s, 3)
    return 0.6 * y
def calc():   # Calcul : quatre touches de calculatrice en plastique, puis le bip du résultat
    y = np.zeros(int(0.75 * SR)); tk = _t(0.025); n = len(tk)
    for k, a in enumerate((0.0, 0.09, 0.17, 0.27)):
        s = _bp(rng.standard_normal(n), 1800, 5000) * np.exp(-tk * 260) * 0.7
        s += np.sin(2 * np.pi * (2600 + 180 * k) * tk) * np.exp(-tk * 300) * 0.25
        i = int(a * SR); y[i:i + n] += s
    tb = _t(0.16); b = np.sin(2 * np.pi * 2730 * tb) * _env(len(tb), 0.003, 0.03) * 0.45
    i = int(0.42 * SR); y[i:i + len(tb)] += b
    return y
def notif_ok():   # Succès : notification positive, deux notes douces qui montent (do, sol)
    t = _t(0.6); y = np.zeros(len(t))
    for a, f in ((0.0, 1046.5), (0.11, 1568.0)):
        i = int(a * SR); u = t[: len(t) - i]
        y[i:] += (np.sin(2 * np.pi * f * u) + 0.3 * np.sin(2 * np.pi * 2 * f * u)) * np.exp(-u * 9) * _env(len(u), 0.004)
    return 0.5 * y
def low_tone():   # Danger : son grave qui descend (l'aide qui baisse), avec une octave pour les petits haut-parleurs
    t = _t(0.9); e = _env(len(t), 0.02, 0.35)
    y = np.sin(2 * np.pi * np.cumsum(np.geomspace(98, 55, len(t))) / SR) * e
    y += 0.45 * np.sin(2 * np.pi * np.cumsum(np.geomspace(196, 110, len(t))) / SR) * e
    return 0.8 * np.tanh(1.4 * y)
def marker():   # geste réel : feutre qui crisse (petits traits)
    t = _t(0.32); n = len(t); x = _bp(rng.standard_normal(n), 2500, 7000)
    m = _lp((np.sin(2 * np.pi * 11 * t) > -0.2).astype(float), 200)
    return 0.35 * x * m * _env(n, 0.01, 0.05)
def erase():   # geste réel : on efface le tableau blanc (frottement)
    t = _t(0.5); n = len(t); x = _bp(rng.standard_normal(n), 600, 3500)
    return 0.4 * x * (0.55 + 0.45 * np.sin(2 * np.pi * 7 * t)) * np.sin(np.linspace(0, np.pi, n))
def swipe():   # geste réel : pouce qui glisse sur l'écran
    t = _t(0.14); n = len(t); x = _bp(rng.standard_normal(n), 3000, 9000)
    return 0.3 * x * np.sin(np.linspace(0, np.pi, n)) ** 2
SFX.update({"alarm_short": (alarm_short, 0.3), "calc": (calc, 0.35), "notif_ok": (notif_ok, 0.4), "low_tone": (low_tone, 0.6),
            "marker": (marker, 0.25), "erase": (erase, 0.25), "swipe": (swipe, 0.3)})
