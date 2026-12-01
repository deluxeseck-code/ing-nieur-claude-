import numpy as np, wave, sys
SR = 44100
DUR = 92.0
rng = np.random.default_rng(7)
out = np.zeros(int(SR * DUR))

def tt(d): return np.arange(int(SR * d)) / SR
def env_exp(d, k): return np.exp(-tt(d) * k)
def lp(x, a):  # one-pole lowpass, a in (0,1) (small = darker); a may be array
    y = np.zeros_like(x); acc = 0.0
    a = np.broadcast_to(a, x.shape)
    for i in range(len(x)):
        acc += a[i] * (x[i] - acc); y[i] = acc
    return y
def hp(x, a): return x - lp(x, a)
def sweep(f0, f1, d):
    f = np.geomspace(f0, f1, int(SR * d)); return np.sin(2 * np.pi * np.cumsum(f) / SR)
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
    n = rng.standard_normal(int(SR * d)); x = np.linspace(0, 1, len(n))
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
    d = .35; n = lp(rng.standard_normal(int(SR*d)), .15) * env_exp(d, 12) * 2.5
    return n + sweep(160, 50, d) * env_exp(d, 14) * .9
def thud(): d = .4; return sweep(110, 40, d) * env_exp(d, 10) + lp(rng.standard_normal(int(SR*d)), .08) * env_exp(d, 20) * 2
def plip(): return sweep(1500, 700, .05) * env_exp(.05, 60) * .6
def bubble(): f = rng.uniform(300, 700); return sweep(f, f*2.2, .04) * env_exp(.04, 50) * .5
def clang():
    t = tt(1.0); return sum(np.sin(2*np.pi*f*t) * a for f, a in [(523, .5), (1347, .35), (2211, .25), (3120, .15)]) * np.exp(-t*4) * .7
def rise(f0=300, f1=1200, d=.8): return sweep(f0, f1, d) * fade(np.ones(int(SR*d)), .02, .15) * .35
def fall(f0=700, f1=180, d=.8): return sweep(f0, f1, d) * fade(np.ones(int(SR*d)), .02, .2) * .35
def zap(d=.35):
    t = tt(d); saw = ((t*90) % 1) * 2 - 1
    return (saw * .4 + rng.standard_normal(len(t)) * .3) * (rng.random(len(t)//400+1).repeat(400)[:len(t)] > .3) * env_exp(d, 6)
def pschit(d=.45): return hp(rng.standard_normal(int(SR*d)), .4) * fade(np.ones(int(SR*d)), .01, .25) * .6
def squelch(d=.4):
    t = tt(d); n = lp(rng.standard_normal(len(t)), .06) * 3
    return n * (0.5 + 0.5*np.sin(2*np.pi*18*t)) * env_exp(d, 5)
def loop_flies(a, b, vol=.18):
    t = tt(b - a); f = 210 + 25*np.sin(2*np.pi*1.3*t) + 15*np.sin(2*np.pi*3.1*t)
    saw = (np.cumsum(f)/SR % 1) * 2 - 1
    add(a, fade(lp(saw, .3) * (0.6 + 0.4*np.sin(2*np.pi*7*t)), .3, .4), vol)
def loop_water(a, b, vol=.25):
    n = lp(rng.standard_normal(int(SR*(b-a))), .12)
    add(a, fade(n, .2, .3) * 1.5, vol)
    for x in np.arange(a, b, .11): add(x + rng.uniform(0, .08), plip(), vol * .5)
def loop_sizzle(a, b, v0=.05, v1=.3):
    n = hp(rng.standard_normal(int(SR*(b-a))), .5)
    crackle = (rng.random(len(n)) > .997).astype(float)
    crackle = lp(crackle, .5) * 6
    ramp = np.linspace(v0, v1, len(n))
    add(a, fade((n*.4 + crackle) * ramp, .2, .3), 1)
def loop_bubbles(a, b, vol=.35):
    n = lp(rng.standard_normal(int(SR*(b-a))), .03) * 2
    add(a, fade(n, .3, .3), vol * .5)
    for x in np.arange(a, b, .09): add(x + rng.uniform(0, .07), bubble(), vol)

# ---- scene transitions ----
for a in [4.4, 7.4, 10.7, 14.5, 16.9, 21.6, 27.7, 32.6, 37.3, 42.6, 46.3, 48.7, 52.9, 56.9, 60.8, 64.7, 68.5, 72.5, 78.5, 86.4]:
    add(a - .12, whoosh(.32, .18), .35)

# ---- events ----
add(0.05, whoosh(.5, .3), .5)
for i, x in enumerate([0.1, 0.28, 0.46]): add(x, pop(500 + i*150), .7)
loop_water(0.3, 4.4)
add(1.2, twinkle(), .25)
add(4.6, pop(), .7)
add(6.6, whoosh(.25, .3), .3); add(7.1, splat(), .7)
for x, f in [(8.2, 600), (8.9, 750), (9.6, 900)]: add(x, pop(f), .7); add(x+.02, ding(f*2, .4), .2)
add(10.2, twinkle(), .35)
loop_water(10.7, 14.5, .2)
add(12.4, whoosh(.4, .25), .45)
add(15.6, pop(), .6); add(15.7, clang(), .35)
loop_flies(16.9, 21.6)
add(18.6, fall(500, 300, .6), .3)
add(19.3, boing(.4), .4); add(20.4, whoosh(.3, .2), .3)
add(20.8, whoosh(.6, .35), .5)
for x in np.arange(20.8, 21.35, .11): add(x, lp(rng.standard_normal(2500), .05) * env_exp(2500/SR, 30) * 3, .4)  # wing flaps
add(21.35, thud(), .7)
add(21.7, squelch(.6), .6); loop_flies(21.6, 27.7, .12)
add(24.4, splat(), .55); add(25.1, squelch(.4), .4)
add(26.3, pop(800), .6)
add(28.3, twinkle(), .35); add(29.4, pop(), .6)
for k in range(4): add(30.8 + k*.25, plip(), .6)
add(32.7, pop(500), .6); add(33.8, whoosh(.4, .25), .4); add(34.0, fall(600, 200, 1.0), .25)
for k in range(3): add(35.8 + k*.25, beep(1300, .12), .45)
add(37.4, fall(500, 250, 1.2), .3)
add(40.2, whoosh(.3, .3), .3); add(40.3, ding(1568, 1.0), .35); add(40.4, twinkle(), .3)
add(41.3, pop(900), .6)
add(42.7, boing(.5), .45)
add(44.2, buzzer(), .3); add(45.1, buzzer(), .3)
add(46.3, beep(1500, .08), .4); add(46.45, beep(1500, .08), .4); add(46.6, beep(2000, .15), .4)
add(47.5, rise(300, 1100, .9), .35)
loop_sizzle(48.7, 52.9)
add(51.6, pschit(.6), .25)
for k in range(6): add(53.3 + k*.3, plip(), .5)
add(55.5, pschit(.8), .2); add(56.0, whoosh(.8, .15), .4)
add(57.6, plip(), .4)
add(58.6, pop(), .6); add(58.7, ding(2093, .8), .2); add(58.75, twinkle(), .25)
loop_flies(59.5, 60.8, .15)
add(60.9, boing(.5), .45)
add(63.1, whoosh(.5, .35), .5); add(63.4, pop(500), .5)
loop_bubbles(64.7, 72.5)
add(66.9, whoosh(.4, .3), .45); add(67.3, zap(), .4)
for i in range(5):
    x = 68.7 + i*.75; add(x, whoosh(.25, .3), .2); add(x + .55, splat()[:int(SR*.15)], .3); add(x + .6, pschit(.6), .18)
add(74.1, pop(), .5); add(74.7, twinkle(), .4)
add(75.4, whoosh(.4, .25), .4)
add(76.6, pop(700), .5)
for i in range(5): add(77.6 + i*.15, pop(1000 + i*120), .5)
for k in range(4): add(78.7 + k*.3, squelch(.18), .35)
add(79.8, pop(400), .4)
add(82.2, splat(), .55)
for i in range(4): add(83.4 + i*.18, pschit(.2), .3); add(83.42 + i*.18, pop(1100), .35)
add(83.8, twinkle(), .4)
add(86.5, pop(), .6); add(86.7, pschit(.35), .4)
add(87.0, ding(1318, 1.4), .4); add(87.05, ding(1976, 1.4), .25); add(87.2, twinkle(), .35)
add(90.2, whoosh(1.2, .1), .3)

out = np.tanh(out * 1.2) * .9
pcm = (out * 32767).astype(np.int16)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok', len(pcm) / SR)
