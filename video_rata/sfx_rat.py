import os, sys
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sfxlib.py')).read())

def squeak(f=2600, d=.18):
    t = tt(d); fr = f + 900*np.sin(np.pi*t/d) + 120*np.sin(2*np.pi*35*t)
    return np.sin(2*np.pi*np.cumsum(fr)/SR) * np.sin(np.pi*t/d) * .45
def growl(d=.9):
    t = tt(d); f = 70 + 10*np.sin(2*np.pi*3*t)
    saw = (np.cumsum(f)/SR % 1)*2-1
    n = lp(rng.standard_normal(len(t)), .05)*2
    return lp(saw*.7 + n*.5, .08) * (0.6+0.4*np.sin(2*np.pi*11*t)) * fade(np.ones(len(t)), .1, .3) * 2.2
def boom(d=1.4):
    return sweep(90, 30, d) * env_exp(d, 3) * 1.2 + lp(rng.standard_normal(int(round(SR*d))), .03) * env_exp(d, 4) * 3
def thunder(d=1.5):
    n = lp(rng.standard_normal(int(round(SR*d))), .04) * 4
    return n * (env_exp(d, 2.5) * (0.5 + 0.5*(rng.random(int(round(SR*d))//2000+1).repeat(2000)[:int(round(SR*d))])))
def heartbeat():
    s = np.zeros(int(SR*.6)); a = sweep(70, 40, .12)*env_exp(.12, 25); s[:len(a)] += a; i = int(.22*SR); s[i:i+len(a)] += a*.8
    return s * 1.3
def gnaw(d=.8):
    s = np.zeros(int(round(SR*d)))
    for x in np.arange(0, d-.05, .07):
        c = hp(rng.standard_normal(int(round(SR*.03))), .3) * env_exp(.03, 120) * .9; i = int(x*SR); s[i:i+len(c)] += c
    return s
def tick(): return hp(rng.standard_normal(int(round(SR*.02))), .5) * env_exp(.02, 200) * .8
def stinger(d=1.6):
    t = tt(d); return (np.sin(2*np.pi*110*t) + np.sin(2*np.pi*116.5*t) + .6*np.sin(2*np.pi*233*t)) * np.exp(-t*1.8) * .35 + boom(d)*.6
def slash(): return hp(rng.standard_normal(int(round(SR*.25))), .35) * np.linspace(1, 0, int(SR*.25))**2 * .9
def crunch(d=.5):
    s = np.zeros(int(round(SR*d)))
    for k in range(9):
        c = lp(rng.standard_normal(int(round(SR*.04))), .3) * env_exp(.04, 60) * 1.4; i = int(rng.uniform(0, d-.05)*SR); s[i:i+len(c)] += c
    return s
def footsteps(a, b, step=.17, vol=.3):
    for x in np.arange(a, b, step): add(x, lp(rng.standard_normal(1500), .2) * env_exp(1500/SR, 60) * 1.5, vol)

for a in [5.2, 8.3, 11.0, 14.5, 18.8, 23.4, 26.9, 30.4, 32.5, 36.0, 41.8, 44.7, 51.4, 60.3, 67.3, 71.3, 75.9, 81.4, 85.4]:
    add(a - .12, whoosh(.32, .18), .35)

# A title
add(0.2, whoosh(.5, .3), .45); add(0.4, growl(.6), .35); add(0.7, squeak(), .5)
add(1.0, pop(500), .7); add(1.0, boom(.8), .25)
for i, x in enumerate([2.2, 2.38, 2.56]): add(x, pop(550+i*150), .6)
add(3.3, growl(.8), .3); add(4.2, squeak(2900), .45)
# B/C
add(5.4, squeak(), .4); add(6.6, boing(.45), .4); add(7.4, rise(250, 700, .7), .4); add(7.5, pop(400), .6)
add(9.6, buzzer(.5), .35); add(9.8, pop(), .5)
for k in range(3): add(10.0 + k*.25, squeak(3200, .1), .35)
# D tree
add(11.1, rise(200, 600, 1.0), .25)
for i in range(6): add(11.4 + i*.06, pop(500 + i*60), .35)
add(12.2, pop(), .6); add(12.6, pop(900), .6); add(13.4, ding(1318, .8), .3)
# E enemies
add(15.0, growl(1.0), .4); add(15.5, squeak(2400, .25), .4)
add(16.8, zap(.5), .45); add(16.8, boom(1.0), .4); add(16.9, pop(), .5); add(17.3, pop(800), .5)
# F cute
add(19.9, twinkle(), .45)
for i in range(5): add(20.0 + i*.25, pop(1400 + i*100), .2)
add(21.2, pop(), .5); add(21.3, beep(1800, .1), .35); add(22.0, beep(2000, .1), .35)
# G
add(23.5, pop(), .55)
for k in range(5): add(23.6 + k*.12, lp(rng.standard_normal(1800), .4) * env_exp(1800/SR, 40) * .9, .4)  # sniff
add(25.1, pop(700), .55); add(25.3, boing(.4), .3)
# H monster
add(26.9, heartbeat(), .5); add(27.6, heartbeat(), .55); add(27.4, growl(1.2), .5)
add(28.7, thunder(1.6), .55); add(28.7, stinger(1.8), .45); add(29.2, thunder(1.0), .3)
# I x10
add(30.5, pop(500), .7); add(30.55, ding(880, .6), .3)
add(31.6, squeak(3000, .15), .4)
# J jaw
add(32.9, pop(), .6); add(34.1, pop(800), .5); add(34.6, rise(200, 1400, 1.2), .4); add(35.8, ding(1760, .6), .3)
add(35.0, gnaw(1.0), .45)
# K gnawing
add(37.5, pop(600), .6); add(37.9, gnaw(.9), .6); add(38.0, crunch(.8), .4)
add(38.8, pop(800), .6); add(39.1, gnaw(.9), .6); add(39.2, clang()[:int(SR*.5)], .25)
add(40.2, pop(500), .6); add(40.6, gnaw(1.0), .6); add(40.8, clang(), .2)
# L brain
add(41.9, boing(.5), .4); add(43.7, pop(700), .5); add(43.9, pop(900), .5); add(43.8, twinkle(), .3)
# M curious mouse
add(44.9, twinkle(), .35); add(45.0, squeak(2800), .4)
add(48.2, pop(450), .55); add(48.3, clang()[:int(SR*.4)], .2)
footsteps(49.4, 50.4, .12, .2)
for k in range(6): add(49.6 + k*.15, lp(rng.standard_normal(1800), .4) * env_exp(1800/SR, 40) * .9, .45)
add(50.5, squeak(3000, .12), .35)
# N neophobia
footsteps(51.4, 51.9, .1, .3); add(51.5, squeak(1800, .2), .25)
add(52.4, beep(1500, .1), .45); add(52.55, beep(1500, .1), .45); add(52.4, whoosh(.25, .3), .35)
add(54.6, pop(), .55); add(54.6, ding(660, .9), .2)
add(56.8, pop(), .5); add(58.0, pop(900), .5); add(58.3, pop(500), .5); add(58.4, buzzer(.3), .2)
# O weeks
for x in np.arange(60.3, 67.3, .5): add(x, tick(), .5)
add(62.5, pop(), .55)
for x in [63.3, 64.3, 65.3]: add(x, whoosh(.2, .4), .4); add(x + .05, pop(1000), .35)
add(65.6, whoosh(.9, .08), .3)
# P horrible
add(67.3, heartbeat(), .5); add(67.9, heartbeat(), .55)
add(68.4, stinger(2.0), .55); add(68.4, pop(300), .5); add(69.0, growl(1.6), .5)
# Q chase
footsteps(71.3, 75.9, .14, .3); footsteps(71.37, 75.9, .14, .2)
for x in [71.6, 72.6, 73.7, 74.8]: add(x, squeak(3100, .14), .45)
add(72.2, pop(), .5); add(74.7, pop(800), .5); add(73.0, growl(.8), .35)
# R muricide
for x in np.arange(75.9, 81.4, .9): add(x, heartbeat(), .5)
add(76.9, pop(600), .5); add(76.9, stinger(1.4), .3); add(78.8, pop(), .5)
add(79.7, growl(1.6), .45); add(80.5, whoosh(.4, .2), .35); add(80.6, squeak(3400, .3), .4)
# S kill
add(81.5, slash(), .7); add(81.5, boom(1.0), .5); add(81.52, squeak(3800, .12), .3)
add(82.0, crunch(.6), .6); add(82.6, crunch(.6), .6); add(83.2, crunch(.5), .5)
add(83.8, growl(.6), .3)
# T end
add(85.5, whoosh(.4, .3), .4)
for i, x in enumerate([85.5, 85.68, 85.86]): add(x, pop(500+i*150), .6)
add(86.2, stinger(2.0), .3); add(88.3, whoosh(1.2, .1), .3)

out = np.tanh(out * 1.2) * .9
pcm = (out * 32767).astype(np.int16)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok', len(pcm)/SR)
