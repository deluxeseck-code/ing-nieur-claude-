import os, sys
D=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(D,'sfxlib.py')).read()); exec(open(os.path.join(D,'sfxextra.py')).read())
out = np.zeros(int(SR * 71.6))
def trumpet(d=1.2,f0=380):
    t=tt(d); f=f0+260*np.sin(np.pi*t/d)+25*np.sin(2*np.pi*7*t)
    saw=(np.cumsum(f)/SR%1)*2-1; return lp(saw,.35)*fade(np.ones(len(t)),.08,.3)*.5+lp(rng.standard_normal(len(t)),.2)*.08
def stomp(): return sweep(80,35,.35)*env_exp(.35,9)*1.3+lp(rng.standard_normal(int(round(SR*.35))),.04)*env_exp(.35,14)*2
def thunder(d=1.5):
    n=lp(rng.standard_normal(int(round(SR*d))),.04)*4; return n*env_exp(d,2.5)
def crash(d=.9):
    s=np.zeros(int(round(SR*d)))
    for k in range(14):
        c=hp(rng.standard_normal(int(round(SR*.05))),.3)*env_exp(.05,60)*1.3; i=int(rng.uniform(0,d-.06)*SR); s[i:i+len(c)]+=c
    return s+boom(d)*.5
def creak(d=.8): t=tt(d); f=90+40*np.sin(2*np.pi*3*t); return np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*.15*fade(np.ones(len(t)),.05,.2)
def drip(): return sweep(1400,600,.06)*env_exp(.06,50)*.5
def stomps(a,b,step=.45,vol=.4):
    for x in np.arange(a,b,step): add(x, stomp(), vol)
scenes=[4.0,5.9,10.8,14.5,20.6,24.4,31.2,36.0,38.3,47.0,53.5,57.1,63.2,67.9]
for a in scenes: add(a-.12, whoosh(.3,.2), .3)
add(0.0, boom(1.2), .45); add(0.1, trumpet(1.4,420), .55)
for i,x in enumerate([0.05,0.2]): add(x, pop(400+i*150), .5)
stomps(1.0, 3.8, .35, .3)
add(5.1, pop(300), .5); add(5.15, boom(.8), .35)
add(6.0, pop(), .4); add(7.2, pop(800), .35); add(8.4, thunder(1.6), .45); add(8.9, pop(), .4)
add(11.2, rise(150,900,2.2), .3); add(12.4, pop(500), .5); add(12.45, ding(880,.6), .25)
for x in np.arange(13.2, 14.4, .5): add(x, heartbeat(), .35)
for x in np.arange(15.6, 20.5, .8): add(x, drip(), .45)
add(15.7, pop(), .4); add(17.5, pop(), .4); add(17.6, whoosh(.9,.08), .25); add(18.8, pop(700), .35)
add(21.0, pop(), .4); add(21.1, whoosh(.6,.1), .25)
add(23.3, boom(1.0), .5); add(23.35, trumpet(1.0,500), .45); add(23.4, heartbeat(), .4)
stomps(25.0, 30.6, .3, .4); add(24.6, pop(), .4)
for x in [28.0,29.0,30.1]: add(x, pop(700), .35); add(x+.3, whoosh(.3,.3), .3)
add(30.2, squeak(2400,.2), .2)
add(31.5, trumpet(.9,450), .4); add(31.9, creak(.6), .4); add(32.4, crash(.8), .5); add(32.5, stomp(), .5)
add(33.1, crash(1.0), .55); add(33.15, boom(.8), .35); add(34.4, pop(300), .5); add(34.45, buzzer(.3), .2)
add(36.1, boing(.5), .4); add(36.8, pop(), .4)
add(38.4, pop(), .45); add(40.6, ding(1046,1.0), .3); add(40.7, twinkle(), .3); add(41.6, pop(), .4)
add(42.9, pop(), .4)
for i in range(4): add(43.2+i*.35, pop(1400+i*100), .2)
add(45.3, pop(), .4); add(46.0, fall(500,200,.6), .3); stomps(45.8, 47.0, .4, .3)
add(47.1, boom(1.0), .4); add(47.15, pop(300), .45); add(48.3, pop(), .4); add(49.0, pop(800), .35)
add(50.3, trumpet(1.0,520), .45); stomps(50.4, 53.3, .28, .4); add(50.4, pop(300), .45); add(51.0, pop(), .4)
add(53.6, pop(), .4); add(53.7, heartbeat(), .4); add(54.4, heartbeat(), .4); add(55.4, buzzer(.3), .25); add(55.6, pop(), .35)
add(57.2, pop(), .4); stomps(58.3, 59.8, .5, .45); add(58.6, pop(), .4); add(59.0, trumpet(1.4,280), .4)
add(60.8, fall(600,300,.8), .25); add(61.0, pop(), .45); add(61.6, ding(1568,.6), .3); add(61.7, twinkle(), .3)
add(63.4, pop(), .4); add(64.5, pop(), .4); add(64.6, whoosh(1.5,.08), .25); add(66.6, twinkle(), .3)
add(68.0, pop(), .4); add(69.0, boom(1.2), .5); add(69.05, trumpet(1.2,460), .45); add(69.3, pop(300), .45); add(70.0, whoosh(1.3,.1), .25)
save(sys.argv[1])
