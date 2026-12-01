import os, sys
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sfxlib.py')).read())
out = np.zeros(int(SR * 78.7))

def squeak(f=2600, d=.18):
    t = tt(d); fr = f + 900*np.sin(np.pi*t/d) + 120*np.sin(2*np.pi*35*t)
    return np.sin(2*np.pi*np.cumsum(fr)/SR) * np.sin(np.pi*t/d) * .45
def chew(d=1.0):
    s = np.zeros(int(round(SR*d)))
    for x in np.arange(0, d-.08, .14):
        c = lp(rng.standard_normal(int(round(SR*.06))), .25) * env_exp(.06, 40) * 1.3; i = int(x*SR); s[i:i+len(c)] += c
    return s
def hiss(d=1.0): return hp(rng.standard_normal(int(round(SR*d))), .5) * fade(np.ones(int(round(SR*d))), .1, .3) * .5
def boom(d=1.2): return sweep(90, 30, d) * env_exp(d, 3) * 1.2 + lp(rng.standard_normal(int(round(SR*d))), .03) * env_exp(d, 4) * 3
def heartbeat():
    s = np.zeros(int(round(SR*.6))); a = sweep(70, 40, .12)*env_exp(.12, 25); s[:len(a)] += a; i = int(.22*SR); s[i:i+len(a)] += a*.8
    return s * 1.3
def kernels(d=1.0, rate=.07):
    s = np.zeros(int(round(SR*d)))
    for x in np.arange(0, d-.03, rate):
        c = hp(rng.standard_normal(int(round(SR*.015))), .4) * env_exp(.015, 200) * .9; i = int((x+rng.uniform(0, rate*.6))*SR); s[i:i+len(c)] += c
    return s
def pour(d=1.0):
    t = tt(d); return lp(rng.standard_normal(len(t)), .12) * (0.6+0.4*np.sin(2*np.pi*9*t)) * fade(np.ones(len(t)), .1, .3) * 1.2
def charge(d=1.0):
    t = tt(d); f = np.linspace(200, 900, len(t)); return np.sign(np.sin(2*np.pi*np.cumsum(f)/SR)) * .12 * fade(np.ones(len(t)), .02, .1)
def glitch(d=.8):
    s = np.zeros(int(round(SR*d)))
    for x in np.arange(0, d-.05, .06):
        n = int(round(SR*.04)); f = rng.uniform(200, 2000); c = np.sign(np.sin(2*np.pi*f*tt(.04)[:n])) * .25 * (rng.random() > .3); i = int(x*SR); s[i:i+n] += c
    return s
def scribble(d=.6): return hp(rng.standard_normal(int(round(SR*d))), .3) * (0.5+0.5*np.sign(np.sin(2*np.pi*7*tt(d)))) * .35

for a in [2.8, 5.7, 8.9, 12.3, 15.5, 19.7, 23.3, 27.0, 32.0, 38.6, 46.4, 51.1, 54.7, 62.9, 69.0, 74.7]:
    add(a - .12, whoosh(.32, .18), .35)

add(0.05, whoosh(.5, .3), .45)
for i, x in enumerate([0.1, 0.28, 0.46]): add(x, pop(500+i*150), .6)
for x in [0.8, 1.3, 1.9, 2.4]: add(x, squeak(3300, .1), .25)
add(3.5, pop(), .5); add(3.6, pop(900), .45)
for x in np.arange(3.7, 5.6, .35): add(x + rng.uniform(0, .1), squeak(3400 + rng.uniform(-300, 300), .09), .25)
add(5.0, twinkle(), .3)
add(6.5, whoosh(.6, .15), .35); add(7.3, squeak(3600, .15), .4)
for i in range(4): add(5.9 + i*.3, pop(1400 + i*100), .2)
add(7.9, rise(400, 900, .6), .2)
add(8.9, pop(), .5); add(9.7, pop(500), .6); add(9.75, fall(600, 300, .5), .3)
add(10.9, chew(.9), .55); add(10.9, boom(.6), .2)
add(12.4, twinkle(), .3)
for i in range(5): add(12.5 + i*.3, pop(1400 + i*80), .2)
add(14.1, pop(), .5); add(14.4, buzzer(.4), .3)
add(16.3, buzzer(.3), .25); add(17.2, pop(), .5); add(17.0, fall(800, 200, 1.6), .25)
add(19.0, pop(), .5); add(19.05, beep(700, .3), .25)
add(19.8, pop(), .55); add(20.5, boing(.4), .4)
add(21.3, whoosh(.5, .15), .3); add(21.8, squeak(3500, .12), .3)
add(22.0, hiss(.6) * .5, .3); add(22.6, pop(), .5)
for x in np.arange(23.3, 24.5, .15): add(x, lp(rng.standard_normal(1500), .4) * env_exp(1500/SR, 40) * .9, .4)
add(24.5, beep(1500, .1), .45); add(24.65, beep(1500, .1), .45); add(24.5, whoosh(.25, .3), .35)
add(25.5, pop(), .45); add(25.6, hiss(1.2), .45)
add(27.1, hiss(1.0), .35); add(28.3, buzzer(.35), .3)
add(28.9, boom(.6), .35); add(28.95, chew(.9), .55)
add(29.9, pop(), .45); add(30.1, charge(1.2), .5); add(31.4, ding(1568, .6), .3)
add(32.0, pop(), .55)
for i, x in enumerate(np.arange(34.3, 35.0, .125)): add(x, pop(800 + i*60), .35)
add(34.3, pop(500), .5)
add(36.4, pop(), .45); add(36.6, pour(1.4), .4)
add(37.5, pop(), .5); add(37.6, whoosh(.2, .4), .3)
add(38.7, pop(600), .45); add(38.9, clang()[:int(SR*.4)], .25); add(39.0, buzzer(.25), .2)
add(39.8, beep(1300, .1), .4); add(40.3, beep(1300, .1), .4); add(41.0, beep(1300, .1), .4)
add(42.1, chew(1.1), .5)
for i in range(4): add(42.1 + i*.25, squeak(3800, .06), .2)
add(42.7, pop(), .45); add(42.9, pour(1.2), .35)
add(44.6, pop(), .55); add(45.1, pop(400), .4); add(45.6, ding(1318, .6), .3)
add(46.4, boom(1.4), .4); add(46.8, pop(300), .5); add(46.5, heartbeat(), .5)
add(47.4, whoosh(.3, .2), .3); add(48.0, pop(), .5); add(49.0, boing(.45), .35); add(49.3, squeak(2600, .15), .35); add(50.4, pop(800), .5)
add(52.0, pop(), .5); add(52.6, kernels(2.0, .12), .5)
add(54.8, boom(.9), .3)
for x in np.arange(55.9, 58.3, .2): add(x, squeak(2200 + rng.uniform(-300, 300), .08), .25)
add(56.4, pop(), .5)
for x in np.arange(57.0, 59.5, .4): add(x, whoosh(.18, .4), .25)
add(59.3, kernels(.8, .05), .4)
for i in range(4): add(60.6 + i*.55, chew(.4), .5); add(60.6 + i*.55, squeak(3600, .05), .15)
add(61.9, pop(), .5); add(62.0, ding(2093, .25), .25); add(62.1, ding(2637, .25), .2)
add(63.8, pop(), .5); add(64.9, buzzer(.4), .3)
add(66.9, pop(700), .45); add(67.9, glitch(1.0), .5); add(68.3, zap(.5), .3)
add(69.3, pop(), .45)
add(71.0, rise(300, 900, 1.2), .3); add(71.6, kernels(.6, .06), .35)
add(73.4, pop(), .5); add(73.9, boom(.8), .3)
add(74.8, whoosh(.4, .3), .4)
for i, x in enumerate([74.8, 74.98]): add(x, pop(500+i*150), .6)
add(75.4, heartbeat(), .3); add(77.2, whoosh(1.2, .1), .3)

out = np.tanh(out * 1.2) * .9
pcm = (out * 32767).astype(np.int16)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok', len(pcm)/SR)
