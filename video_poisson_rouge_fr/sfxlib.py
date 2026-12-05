import numpy as np, wave, sys
SR = 44100
DUR = 89.6
rng = np.random.default_rng(7)
out = np.zeros(int(SR * DUR))

def tt(d): return np.arange(int(round(SR * d))) / SR
def env_exp(d, k): return np.exp(-tt(d) * k)
def lp(x, a):  # one-pole lowpass, a in (0,1) (small = darker); a may be array
    y = np.zeros_like(x); acc = 0.0
    a = np.broadcast_to(a, x.shape)
    for i in range(len(x)):
        acc += a[i] * (x[i] - acc); y[i] = acc
    return y
def hp(x, a): return x - lp(x, a)
def sweep(f0, f1, d):
    f = np.geomspace(f0, f1, int(round(SR*d))); return np.sin(2 * np.pi * np.cumsum(f) / SR)
def add(t0, sig, vol=1.0):
    i = int(t0 * SR); j = min(len(out), i + len(sig))
    if i < len(out): out[i:j] += sig[: j - i] * vol
def fade(sig, a=0.01, b=0.05):
    n = len(sig); e = np.ones(n)
    na, nb = min(int(a * SR), n//2), min(int(b * SR), n//2)
    if na: e[:na] = np.linspace(0, 1, na)
    if nb: e[-nb:] *= np.linspace(1, 0, nb)
    return sig * e

def pop(f=700): d = .09; return sweep(f * 1.6, f * .5, d) * env_exp(d, 40)
def whoosh(d=.4, bright=.25):
    n = rng.standard_normal(int(round(SR*d))); x = np.linspace(0, 1, len(n))
    a = .02 + bright * np.sin(np.pi * x) ** 2
    return lp(n, a) * np.sin(np.pi * x) ** 1.5 * 2.2
def ding(f=1320, d=1.0):
    t = tt(d); return (np.sin(2*np.pi*f*t) + .4*np.sin(2*np.pi*f*2.01*t) + .2*np.sin(2*np.pi*f*3.02*t)) * np.exp(-t*5) * .6
def twinkle():
    s = np.zeros(int(SR*.6))
    for k, f in enumerate([2093, 2637, 3136, 3951]):
        d = ding(f, .3) * .5; i = int(k * .07 * SR); s[i:i+len(d)] += d[:len(s)-i]
    return s
def boing(d=.5):
    t = tt(d); f = 180 + 260 * t / d + 60 * np.sin(2*np.pi*14*t) * np.exp(-t*4)
    return np.sin(2*np.pi*np.cumsum(f)/SR) * np.exp(-t*3.5)
def buzzer(d=.45):
    t = tt(d); return np.sign(np.sin(2*np.pi*140*t)) * .35 * fade(np.ones_like(t), .005, .05)
def beep(f=1000, d=.12): t = tt(d); return np.sin(2*np.pi*f*t) * fade(np.ones_like(t), .005, .03) * .5
def splat():
    d = .35; n = lp(rng.standard_normal(int(round(SR*d))), .15) * env_exp(d, 12) * 2.5
    return n + sweep(160, 50, d) * env_exp(d, 14) * .9
def thud(): d = .4; return sweep(110, 40, d) * env_exp(d, 10) + lp(rng.standard_normal(int(round(SR*d))), .08) * env_exp(d, 20) * 2
def plip(): return sweep(1500, 700, .05) * env_exp(.05, 60) * .6
def bubble(): f = rng.uniform(300, 700); return sweep(f, f*2.2, .04) * env_exp(.04, 50) * .5
def clang():
    t = tt(1.0); return sum(np.sin(2*np.pi*f*t) * a for f, a in [(523, .5), (1347, .35), (2211, .25), (3120, .15)]) * np.exp(-t*4) * .7
def rise(f0=300, f1=1200, d=.8): return sweep(f0, f1, d) * fade(np.ones(int(round(SR*d))), .02, .15) * .35
def fall(f0=700, f1=180, d=.8): return sweep(f0, f1, d) * fade(np.ones(int(round(SR*d))), .02, .2) * .35
def zap(d=.35):
    t = tt(d); saw = ((t*90) % 1) * 2 - 1
    return (saw * .4 + rng.standard_normal(len(t)) * .3) * (rng.random(len(t)//400+1).repeat(400)[:len(t)] > .3) * env_exp(d, 6)
def pschit(d=.45): return hp(rng.standard_normal(int(round(SR*d))), .4) * fade(np.ones(int(round(SR*d))), .01, .25) * .6
def squelch(d=.4):
    t = tt(d); n = lp(rng.standard_normal(len(t)), .06) * 3
    return n * (0.5 + 0.5*np.sin(2*np.pi*18*t)) * env_exp(d, 5)
def loop_flies(a, b, vol=.18):
    t = tt(b - a); f = 210 + 25*np.sin(2*np.pi*1.3*t) + 15*np.sin(2*np.pi*3.1*t)
    saw = (np.cumsum(f)/SR % 1) * 2 - 1
    add(a, fade(lp(saw, .3) * (0.6 + 0.4*np.sin(2*np.pi*7*t)), .3, .4), vol)
def loop_water(a, b, vol=.25):
    n = lp(rng.standard_normal(int(round(SR*(b-a)))), .12)
    add(a, fade(n, .2, .3) * 1.5, vol)
    for x in np.arange(a, b, .11): add(x + rng.uniform(0, .08), plip(), vol * .5)
def loop_sizzle(a, b, v0=.05, v1=.3):
    n = hp(rng.standard_normal(int(round(SR*(b-a)))), .5)
    crackle = (rng.random(len(n)) > .997).astype(float)
    crackle = lp(crackle, .5) * 6
    ramp = np.linspace(v0, v1, len(n))
    add(a, fade((n*.4 + crackle) * ramp, .2, .3), 1)
def loop_bubbles(a, b, vol=.35):
    n = lp(rng.standard_normal(int(round(SR*(b-a)))), .03) * 2
    add(a, fade(n, .3, .3), vol * .5)
    for x in np.arange(a, b, .09): add(x + rng.uniform(0, .07), bubble(), vol)

