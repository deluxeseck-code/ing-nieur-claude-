import os, sys
D=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(D,'sfxlib.py')).read()); exec(open(os.path.join(D,'sfxextra.py')).read())
out = np.zeros(int(SR * 131.0))
import json as _j
_K=_j.load(open('/tmp/claude-0/-home-user-ing-nieur-claude-/98f32f5d-d9e2-5338-97da-3662b97727f2/scratchpad/v7fr/align.json'))['knots']
def M(t):
    for i in range(1,len(_K)):
        if t<=_K[i][0]:
            a,b=_K[i-1],_K[i]; f=(t-a[0])/max(1e-6,b[0]-a[0]); return a[1]+(b[1]-a[1])*f
    return _K[-1][1]
_add=add
def add(t0,sig,vol=1.0): _add(M(t0),sig,vol)
def scuttle(a, b, vol=.25):
    for x in np.arange(a, b, .04):
        c = hp(rng.standard_normal(int(round(SR*.01))), .5) * env_exp(.01, 300); add(x + rng.uniform(0, .015), c, vol)
def click(): return hp(rng.standard_normal(int(round(SR*.015))), .3) * env_exp(.015, 150) * 1.2
def sting():
    a = sweep(3000, 800, .08)*env_exp(.08, 30)*.5; b = hp(rng.standard_normal(int(round(SR*.06))), .5)*env_exp(.06, 50)*.6; a[:len(b)] += b; return a
def tick(): return hp(rng.standard_normal(int(round(SR*.02))), .5) * env_exp(.02, 200) * .8
def buzzfly(a, b, vol=.12):
    t = tt(b-a); f = 220 + 40*np.sin(2*np.pi*1.7*t); saw = (np.cumsum(f)/SR % 1)*2-1; add(a, fade(lp(saw,.3),.2,.3), vol)
def beebuzz(a, b, vol=.15):
    t = tt(b-a); f = 180 + 20*np.sin(2*np.pi*3*t); saw = (np.cumsum(f)/SR % 1)*2-1; add(a, fade(lp(saw,.25)*(0.7+0.3*np.sin(2*np.pi*30*t)),.1,.2), vol)
scenes=[3.6,10.1,15.0,18.0,22.6,32.4,36.8,43.2,49.1,56.0,63.1,73.7,77.5,90.3,105.6,109.0,114.4,122.8,129.8,135.3,146.8]
for a in scenes: add(a-.12, whoosh(.32,.18), .3)
add(0.05, whoosh(.5,.3), .45)
for i,x in enumerate([0.1,0.25,0.4]): add(x, pop(500+i*150), .6)
scuttle(0.3, 1.5, .3)
add(3.7, pop(), .45); crickets(3.6, 6.6, .06)
add(6.6, click(), .8); add(6.62, beep(4000,.03), .2)
scuttle(7.3, 8.9, .45); add(7.3, whoosh(.6,.3), .35); add(7.35, squeak(3200,.12), .15)
add(10.4, pop(), .45); add(11.6, pop(800), .45); add(13.0, pop(1000), .45)
add(15.0, boom(1.4), .4); add(15.3, pop(300), .5)
for x in [15.4, 16.0]: add(x, heartbeat(), .45)
add(18.0, whoosh(.3,.3), .35); add(19.3, thump(), .5); add(19.35, pop(400), .5); add(20.4, pop(1200), .25)
add(22.7, pop(), .45)
for i,x in enumerate([22.8,22.95]): add(x, pop(600+i*120), .4)
scuttle(24.0, 25.2, .3)
add(27.8, pop(700), .45); add(28.9, pop(900), .45); buzzfly(28.9, 31.5, .1); add(29.6, pop(1100), .45); add(30.6, pop(500), .45)
add(32.6, pop(), .5); add(32.7, ding(1318,.8), .3); add(34.2, pop(), .45); add(34.3, twinkle(), .3)
add(37.0, pop(), .4); add(38.9, buzzer(.4), .3); add(38.9, thump(), .4)
add(39.7, whoosh(.3,.3), .3); add(39.8, pop(), .45); add(41.3, ding(1046,.6), .25)
add(43.4, pop(600), .4); add(43.5, pop(800), .4); add(44.4, thump(), .5); add(44.45, buzzer(.3), .25); add(45.8, pop(), .45)
for i in range(15): add(50.7 + i/7, pop(700+i*30), .25)
add(52.6, pop(), .5); add(52.7, ding(1568,.5), .25)
for i,x in enumerate([56.1,56.6,57.2]): add(x, pop(500+i*200), .45); add(x+.05, rise(300+i*100,600+i*200,.4), .2)
add(57.8, pop(), .45); add(59.6, twinkle(), .3)
add(64.5, whoosh(.5,.3), .4)
scuttle(64.3, 66.8, .4); scuttle(68.0, 70.4, .4); scuttle(70.4, 72.0, .35)
for x in [68.2,68.7,69.2,69.7]: add(x, whoosh(.18,.4), .25)
add(71.6, whoosh(.3,.2), .3); add(72.3, boing(.45), .35)
add(73.9, buzzer(.3), .25); add(75.6, pop(), .45); add(75.7, ding(2093,.3), .25)
crickets(77.5, 90.0, .06)
scuttle(79.6, 81.8, .15); add(83.3, pop(), .4); add(83.3, beep(1500,.08), .3); scuttle(83.2, 84.5, .3)
add(86.9, beep(1500,.08), .4); add(87.05, beep(1500,.08), .4); add(87.2, beep(2000,.15), .4)
add(88.5, whoosh(.3,.4), .45); add(88.6, sting(), .7); add(88.65, boom(.6), .3)
add(93.9, pop(), .5); add(94.7, pop(800), .4)
for x in np.arange(98.6, 100.6, .35): add(x, plop()*.5, .3)
add(99.4, pop(), .4); add(101.0, sting(), .6); add(102.0, fall(800,300,.5), .3); add(103.6, pop(), .45); add(103.7, ding(1568,.5), .25)
add(106.5, boom(1.0), .35); add(106.6, pop(300), .45)
add(110.3, pop(), .45); add(112.2, boing(.45), .35)
add(114.6, pop(), .45); add(115.5, ding(880,.5), .2); add(117.6, pop(), .4); buzzfly(117.6, 119.6, .1)
scuttle(119.9, 121.4, .35); add(120.6, pop(), .4)
add(123.3, pop(), .45); add(124.0, sting(), .5); add(124.05, squeak(2600,.15), .2)
add(126.1, pop(), .45); add(126.8, pop(700), .4); beebuzz(127.9, 129.6, .12); add(128.4, pop(), .4)
add(129.9, pop(400), .45); add(129.95, buzzer(.3), .2); add(131.4, pop(), .45); add(131.5, ding(1318,.5), .25); add(132.8, pop(900), .35)
add(135.4, pop(), .45); add(135.5, boom(.8), .25)
for x in [136.6,137.9,139.7,141.6]: add(x, pop(700), .4); add(x+.25, buzzer(.2), .2)
add(143.9, pop(), .45); add(144.3, ding(1568,.6), .3); add(144.4, twinkle(), .3)
crickets(146.8, 154.0, .06)
add(148.9, whoosh(.3,.2), .3); add(149.4, thump(), .5)
add(150.6, pop(), .5); add(150.7, twinkle(), .35); add(152.6, whoosh(1.5,.1), .3)
save(sys.argv[1])
