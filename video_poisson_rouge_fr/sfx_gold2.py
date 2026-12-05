import os, sys
D=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(D,'sfxlib.py')).read()); exec(open(os.path.join(D,'sfxextra.py')).read())
out = np.zeros(int(SR * 85.0))
def splash():
    a=lp(rng.standard_normal(int(round(SR*.5))),.25)*env_exp(.5,8)*2; b=sweep(500,150,.2)*env_exp(.2,15)*.4; a[:len(b)]+=b; return a
def reel(a,b,vol=.3):
    for x in np.arange(a,b,.05): add(x, hp(rng.standard_normal(500),.5)*env_exp(500/SR,300), vol)
def gull():
    t=tt(.5); f=np.linspace(1800,1100,len(t))+200*np.sin(2*np.pi*14*t); return np.sin(2*np.pi*np.cumsum(f)/SR)*fade(np.ones(len(t)),.02,.15)*.3
def gulp(): return sweep(200,600,.08)*env_exp(.08,30)*.6
scenes=[3.18,5.1,7.72,10.14,12.2,14.6,16.2,18.56,20.94,22.3,23.9,25.08,27.58,28.2,29.54,32.22,33.34,36.82,39.84,41.68,43.2,44.22,47.0,50.1,51.75,53.9,56.44,59.88,61.16,63.7,65.68,69.94,71.26,74.36,77.86,80.5]
for a in scenes: add(a-.1, whoosh(.25,.2), .3)
underwater(0,3.2,.1); bubbles(0,3.2,.12); underwater(14.6,33.3,.1); bubbles(14.6,33.3,.1); underwater(39.8,59.9,.12); bubbles(39.8,59.9,.1); underwater(70,84,.1)
add(0.05, whoosh(.35,.3), .4)
for i,x in enumerate([0.08,0.22,0.36]): add(x, pop(450+i*150), .5)
add(1.6, pop(400), .5); add(1.65, thump(), .35)
add(3.4, pop(), .4); add(4.2, pop(800), .4); add(4.3, twinkle(), .3); add(5.3, pop(), .35)
add(7.8, pop(), .4)
for x in np.arange(8.0, 10.0, .4): add(x, gulp(), .2)
add(13.0, whoosh(.4,.2), .3); add(13.9, splash(), .5); add(14.0, pop(), .4); add(14.1, twinkle(), .3)
add(14.7, pop(), .35); reel(16.2, 17.8, .3); add(17.3, pop(), .4); add(18.8, pop(700), .35); add(19.9, pop(400), .45); add(19.95, thump(), .35)
add(21.0, pop(), .4); add(22.0, boing(.35), .3); add(23.9, buzzer(.25), .2); add(24.4, buzzer(.25), .2)
add(27.5, thump(), .5); add(27.55, pop(300), .45); add(28.2, pop(), .4)
for i in range(4): add(28.4+i*.15, pop(600+i*100), .3)
add(29.9, ding(1318,.4), .25); add(32.2, twinkle(), .3)
add(33.4, pop(), .4); add(34.2, rise(300,900,2.2), .25); add(36.9, pop(), .4); add(37.0, fall(500,200,.8), .25)
add(40.0, pop(), .4); add(40.1, rise(300,1200,.8), .3)
add(41.8, boom(.6), .3); add(41.85, pop(300), .45)
for x in [44.4,45.2,46.0]: add(x, gulp(), .45)
add(47.0, suck(1.2), .45); add(48.0, pop(), .4); add(48.3, whoosh(1.5,.08), .3)
add(52.6, fall(500,200,.8), .2)
for i in range(8): add(55.0+i*.25, pop(900+i*40), .25)
add(55.5, pop(), .4); add(57.0, pop(700), .35); add(57.1, np.sin(2*np.pi*3000*tt(.3))*env_exp(.3,10)*.2, .3)
add(59.9, pop(), .4); add(61.4, pop(), .45); add(61.5, buzzer(.3), .25)
for i in range(5): add(63.8+i*.1, pop(800+i*60), .3)
add(65.7, pop(), .4); add(66.5, whoosh(3.0,.08), .2); add(68.6, pop(400), .45); add(68.65, ding(1046,.4), .25)
add(70.1, pop(), .4); add(72.4, gull(), .4); add(72.6, whoosh(.5,.4), .4); add(73.1, splash(), .45)
for i in range(3): add(75.0+i*.2, pop(600+i*100), .3)
add(76.0, pop(), .4); reel(78.6, 80.0, .3); add(80.6, pop(), .4); add(81.2, pop(800), .4); add(81.3, twinkle(), .3); add(82.6, whoosh(1.4,.1), .3)
save(sys.argv[1])
