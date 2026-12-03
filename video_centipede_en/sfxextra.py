def squeak(f=2600, d=.18):
    t = tt(d); fr = f + 900*np.sin(np.pi*t/d) + 120*np.sin(2*np.pi*35*t)
    return np.sin(2*np.pi*np.cumsum(fr)/SR) * np.sin(np.pi*t/d) * .45
def boom(d=1.2): return sweep(90, 30, d) * env_exp(d, 3) * 1.2 + lp(rng.standard_normal(int(round(SR*d))), .03) * env_exp(d, 4) * 3
def plop(): a = sweep(400, 120, .12) * env_exp(.12, 25); return a * .9
def chew(d=1.0):
    s = np.zeros(int(round(SR*d)))
    for x in np.arange(0, d-.08, .14):
        c = lp(rng.standard_normal(int(round(SR*.06))), .25) * env_exp(.06, 40) * 1.3; i = int(x*SR); s[i:i+len(c)] += c
    return s
def crickets(a, b, vol=.08):
    for x in np.arange(a, b, .9):
        for k in range(3): add(x + k*.07, np.sin(2*np.pi*4200*tt(.04)) * env_exp(.04, 30) * .5, vol)
def footsteps(a, b, step=.3, vol=.3):
    for x in np.arange(a, b, step): add(x, lp(rng.standard_normal(2200), .1) * env_exp(2200/SR, 40) * 2, vol)
def thump(): return sweep(140, 50, .2) * env_exp(.2, 15) * 1.1
def pumpsnd(d=.4): return lp(rng.standard_normal(int(round(SR*d))), .2) * np.sin(np.pi*tt(d)/d) * 1.2
def stretch(d=1.0): t = tt(d); return np.sin(2*np.pi*np.cumsum(np.linspace(120, 260, len(t)) + 20*np.sin(2*np.pi*7*t))/SR) * .3 * fade(np.ones(len(t)), .05, .2)
def machine(a, b, vol=.15):
    t = tt(b - a); s = (np.sign(np.sin(2*np.pi*4*t)) * .3 + lp(rng.standard_normal(len(t)), .05) * 1.5) * (0.6 + 0.4*np.sin(2*np.pi*2*t))
    add(a, fade(s, .2, .3), vol)
    for x in np.arange(a, b, .5): add(x, clang()[:int(SR*.15)] * .5, vol)
def bubbles(a, b, vol=.2):
    for x in np.arange(a, b, .25): f = rng.uniform(300, 700); add(x + rng.uniform(0, .2), sweep(f, f*2.2, .05) * env_exp(.05, 40) * .5, vol)
def underwater(a, b, vol=.12):
    n = lp(rng.standard_normal(int(round(SR*(b-a)))), .015) * 3; add(a, fade(n, .5, .5), vol)
def suck(d=.8): t = tt(d); return lp(rng.standard_normal(len(t)), np.linspace(.02, .2, len(t))) * np.sin(np.pi*t/d) * 1.6
def blow(d=.8): t = tt(d); return lp(rng.standard_normal(len(t)), np.linspace(.2, .02, len(t))) * np.sin(np.pi*t/d) * 1.6
def chomp(): return lp(rng.standard_normal(int(round(SR*.08))), .3) * env_exp(.08, 30) * 1.4 + sweep(300, 100, .08) * env_exp(.08, 30) * .5
def beepback(a, b, vol=.35):
    for x in np.arange(a, b, .5): add(x, beep(1000, .2), vol)
def heartbeat():
    s = np.zeros(int(round(SR*.6))); a = sweep(70, 40, .12)*env_exp(.12, 25); s[:len(a)] += a; i = int(.22*SR); s[i:i+len(a)] += a*.8
    return s * 1.3
def save(path):
    global out
    o = np.tanh(out * 1.2) * .9
    pcm = (o * 32767).astype(np.int16)
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    print('ok', len(pcm)/SR)
