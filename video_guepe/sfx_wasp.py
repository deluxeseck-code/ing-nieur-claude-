import os, sys
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sfxlib.py')).read())
out = np.zeros(int(SR * 89.65))

def buzz(a, b, vol=.16, f0=230):
    t = tt(b - a); f = f0 + 30*np.sin(2*np.pi*.9*t) + 12*np.sin(2*np.pi*5*t)
    saw = (np.cumsum(f)/SR % 1)*2-1
    add(a, fade(lp(saw, .35) * (0.7+0.3*np.sin(2*np.pi*45*t)), .25, .3), vol)
def scuttle(a, b, vol=.25):
    for x in np.arange(a, b, .045):
        c = hp(rng.standard_normal(int(round(SR*.012))), .5) * env_exp(.012, 300); add(x + rng.uniform(0, .02), c, vol)
def sting():
    a = sweep(3000, 800, .08)*env_exp(.08, 30)*.5; b = hp(rng.standard_normal(int(round(SR*.06))), .5)*env_exp(.06, 50)*.6
    a[:len(b)] += b; return a
def snip(): return hp(rng.standard_normal(int(round(SR*.05))), .6) * env_exp(.05, 70) + sweep(4000, 2500, .05)*env_exp(.05, 60)*.4
def slurp(d=.8):
    t = tt(d); f = 300 + 200*np.sin(2*np.pi*6*t)
    return lp(rng.standard_normal(len(t)), .2) * (0.5+0.5*np.sin(2*np.pi*f*t/40)) * fade(np.ones(len(t)), .05, .2) * 1.4
def chew(d=1.0):
    s = np.zeros(int(round(SR*d)))
    for x in np.arange(0, d-.08, .16):
        c = lp(rng.standard_normal(int(round(SR*.07))), .25) * env_exp(.07, 35) * 1.3; i = int(x*SR); s[i:i+len(c)] += c
    return s
def heartbeat():
    s = np.zeros(int(round(SR*.6))); a = sweep(70, 40, .12)*env_exp(.12, 25); s[:len(a)] += a; i = int(.22*SR); s[i:i+len(a)] += a*.8
    return s * 1.3
def crack():
    s = np.zeros(int(round(SR*.5)))
    for k in range(6):
        c = hp(rng.standard_normal(int(round(SR*.03))), .4) * env_exp(.03, 80) * 1.2; i = int(rng.uniform(0, .45)*SR); s[i:i+len(c)] += c
    return s
def stones():
    s = np.zeros(int(round(SR*1.2)))
    for k in range(7):
        c = lp(rng.standard_normal(int(round(SR*.06))), .3) * env_exp(.06, 50) * 1.4; i = int((k*.14 + rng.uniform(0, .05))*SR); s[i:i+len(c)] += c
    return s
def tick(): return hp(rng.standard_normal(int(round(SR*.02))), .5) * env_exp(.02, 200) * .8
def boom(d=1.2): return sweep(90, 30, d) * env_exp(d, 3) * 1.2 + lp(rng.standard_normal(int(round(SR*d))), .03) * env_exp(d, 4) * 3

for a in [4.7, 8.5, 11.1, 16.4, 19.6, 24.7, 31.3, 35.2, 39.4, 43.6, 51.7, 55.0, 58.8, 62.6, 73.9, 78.0, 85.6]:
    add(a - .12, whoosh(.32, .18), .35)

add(0.05, whoosh(.5, .3), .45)
for i, x in enumerate([0.1, 0.28, 0.46]): add(x, pop(500+i*150), .6)
buzz(1.2, 4.6, .14)
add(6.0, pop(500), .6); add(6.05, ding(1200, .4), .2)
add(7.6, pop(), .6); add(7.7, twinkle(), .35)
add(9.3, whoosh(.5, .1), .45); add(9.35, beep(1600, .08), .3)
add(9.8, whoosh(.35, .4), .5); scuttle(9.8, 10.6, .35)
buzz(11.9, 14.0, .2, 250)
add(13.2, thud() * .5, .4)
add(14.0, sting(), .6); add(14.05, squeak(3200, .15) if 'squeak' in dir() else beep(2500, .1), .3)
add(16.5, pop(), .5)
for x in np.arange(16.6, 19.4, .5): add(x, tick(), .45)
add(18.6, buzzer(.35), .25)
buzz(19.6, 22.0, .12)
add(20.9, beep(1500, .08), .4); add(21.05, beep(1500, .08), .4); add(21.2, beep(2000, .15), .4)
add(22.0, sting(), .7); add(22.0, boom(.8), .3)
add(23.7, pop(700), .5)
for x in np.arange(24.8, 27.4, .35): add(x + rng.uniform(0, .1), squelch(.15), .35)
add(26.0, pop(), .5); add(27.5, ding(1046, .6), .3); add(28.3, pop(), .5)
add(30.0, pschit(.5), .4); add(30.0, zap(.4), .25); add(30.6, pop(600), .5)
add(31.7, pop(), .5)
for x, f in [(32.5, 1046), (32.9, 1318), (33.3, 1568)]: add(x, pop(900), .45); add(x + .02, ding(f, .4), .25)
add(34.2, fall(700, 150, 1.0), .35)
for x in np.arange(36.6, 39.3, .12): add(x, hp(rng.standard_normal(int(round(SR*.04))), .3) * env_exp(.04, 50) * .6, .25)
for k, f in enumerate([523, 659, 784, 659, 523, 659]): add(36.7 + k*.4, ding(f*2, .35), .12)
add(37.6, pop(), .5)
for x in np.arange(37.7, 39.3, .25): add(x, tick(), .35)
buzz(39.4, 43.5, .1)
for x in [40.2, 40.5, 40.8]: add(x, snip(), .55)
add(41.4, slurp(1.2), .5)
add(42.6, pop(), .5); add(42.9, ding(1568, .5), .25); add(42.95, ding(2093, .5), .2)
add(45.7, whoosh(.3, .2), .3)
scuttle(45.8, 51.6, .18)
for x in np.arange(45.8, 51.6, .3): add(x, tick() * .6, .25)
add(48.2, pop(), .5); add(48.4, ding(2600, .25), .25); add(48.6, ding(2600, .25), .2)  # collar bell
add(49.8, pop(500), .45); add(50.4, fall(400, 120, .6), .35)
scuttle(51.8, 53.2, .2)
add(53.5, whoosh(.6, .1), .4); add(54.2, thud() * .4, .3)
add(55.8, squelch(.25), .4); add(55.9, pop(800), .4)
buzz(56.6, 57.5, .15)
add(57.6, stones(), .55)
add(58.8, pop(), .5); add(58.85, whoosh(.2, .4), .3)
add(59.1, crack()[:int(SR*.3)], .5); add(59.4, pop(1200), .5); add(59.45, squeak(3600, .12) if 'squeak' in dir() else beep(3000, .08), .2)
add(60.0, whoosh(.2, .4), .3)
add(61.1, slurp(1.3), .35)
add(63.2, squelch(.4), .5); add(64.7, squelch(.6), .5)
for x in np.arange(65.6, 73.8, .9): add(x, heartbeat(), .35)
for x in np.arange(66.3, 73.8, 1.1): add(x, chew(.9), .35)
add(66.9, pop(), .45); add(69.2, pop(), .5)
for x in [69.9, 70.8, 71.6]: add(x, hp(rng.standard_normal(int(round(SR*.15))), .4) * np.linspace(1, 0, int(round(SR*.15))) * .5, .4)  # pen strike
add(71.3, pop(600), .45)
add(73.9, pop(), .5)
add(75.2, fall(500, 90, 1.4), .35); add(75.3, heartbeat() * .5, .3)
add(76.2, pop(), .45); add(76.4, squelch(.5), .3)
add(78.0, pop(), .4)
for x in np.arange(78.0, 79.5, .25): add(x, tick(), .3)
add(79.6, crack(), .55); add(80.3, crack(), .65); add(80.4, boom(1.0), .35)
add(81.0, rise(300, 1200, .9), .35); add(81.3, twinkle(), .4)
buzz(81.2, 85.6, .18, 260)
add(83.5, whoosh(.6, .3), .4); add(84.4, boing(.5), .4)
add(85.7, whoosh(.4, .3), .4)
for i, x in enumerate([85.7, 85.88]): add(x, pop(500+i*150), .6)
add(86.2, boom(1.4), .3); add(88.3, whoosh(1.2, .1), .3)

out = np.tanh(out * 1.2) * .9
pcm = (out * 32767).astype(np.int16)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok', len(pcm)/SR)
