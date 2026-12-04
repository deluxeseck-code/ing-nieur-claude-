import os, sys
D=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(D,'sfxlib.py')).read()); exec(open(os.path.join(D,'sfxextra.py')).read())
out = np.zeros(int(SR * 97.6))
def crac(): return hp(rng.standard_normal(int(round(SR*.07))),.35)*env_exp(.07,50)*1.6+sweep(500,150,.07)*env_exp(.07,40)*.5
def poof(d=1.0): t=tt(d); return lp(rng.standard_normal(len(t)),np.linspace(.15,.02,len(t)))*np.sin(np.pi*t/d)**.5*2.2
def gull():
    t=tt(.5); f=np.linspace(1800,1100,len(t))+200*np.sin(2*np.pi*14*t); return np.sin(2*np.pi*np.cumsum(f)/SR)*fade(np.ones(len(t)),.02,.15)*.3
def waves(a,b,vol=.15):
    t=tt(b-a); n=lp(rng.standard_normal(len(t)),.06)*(0.5+0.5*np.sin(2*np.pi*.25*t))*2.5; add(a, fade(n,.4,.4), vol)
def grind(d=1.5):
    s=np.zeros(int(round(SR*d)))
    for x in np.arange(0,d-.05,.05): c=lp(rng.standard_normal(int(round(SR*.04))),.3)*env_exp(.04,40); i=int(x*SR); s[i:i+len(c)]+=c
    return s*.9
def pour(d=1.0): t=tt(d); return lp(rng.standard_normal(len(t)),.12)*(0.6+0.4*np.sin(2*np.pi*9*t))*fade(np.ones(len(t)),.1,.3)*1.2
scenes=[4.5,11.4,21.7,30.4,38.9,49.8,63.3,69.6,77.3,82.8,89.2]
for a in scenes: add(a-.12, whoosh(.3,.2), .3)
underwater(0,4.5,.12); bubbles(0,4.5,.15); underwater(11.4,38.9,.12); bubbles(11.4,36,.12); underwater(49.8,77.3,.12); bubbles(49.8,74.5,.12)
waves(4.5,11.4,.16); waves(74.5,82.8,.16); waves(89.2,97.4,.14)
add(0.05, whoosh(.4,.3), .4)
for i,x in enumerate([0.1,0.25,0.4]): add(x, pop(450+i*150), .5)
add(1.0, poof(1.2), .5)
add(5.1, pop(), .4); add(6.0, gull(), .35); add(9.5, twinkle(), .35)
add(11.7, whoosh(.6,.15), .3)
for i,x in enumerate([15.6,16.2,16.8]): add(x, pop(600+i*150), .4)
add(17.6, pop(500), .4); add(17.8, squeak(2200,.25), .2); add(20.5, pop(), .45)
add(21.8, boing(.4), .3)
for x in np.arange(24.8, 28.1, .35): add(x, crac(), .6)
add(28.1, pop(300), .45); add(28.15, thump(), .35)
add(30.5, boing(.45), .35); add(32.5, pop(), .4); add(33.0, pop(800), .35)
add(35.0, chomp(), .4); add(36.1, pop(), .4); add(37.8, chomp(), .5); add(37.9, crac(), .4)
add(41.0, pop(), .45); add(41.1, grind(3.5), .45); add(44.6, pop(), .35); add(46.0, pop(800), .35)
for p in [52.9,57.5,60.9,62.2]: add(p, poof(1.1), .6); add(p+.05, plop(), .35)
add(54.6, pop(400), .5); add(54.65, boing(.4), .3); add(60.9, pop(), .4)
for x in np.arange(61.1, 63.2, .5): add(x, hp(rng.standard_normal(800),.5)*env_exp(800/SR,200), .35)
add(63.4, pop(), .45); add(66.7, pop(), .4); add(66.8, pour(1.8), .45); add(68.0, ding(1318,.5), .3)
add(69.7, pop(500), .4); add(70.4, pop(), .4); add(73.3, pop(), .4); add(73.5, ding(1046,.4), .2); add(74.6, pop(), .4)
add(77.4, pop(), .4)
for x in np.arange(78.5, 80.5, .3): add(x, crac()*.6, .4)
add(80.5, pop(), .4); add(81.8, ding(1568,.5), .3)
add(82.9, pop(500), .45); add(83.0, pop(), .4); add(86.2, pop(), .45); add(86.3, twinkle(), .3)
add(91.9, pop(), .4)
for i in range(8): add(92.8+i*.05, pop(1200+i*60), .2)
add(93.6, pop(), .45); add(93.7, boing(.4), .3); add(95.8, whoosh(1.4,.1), .3)
save(sys.argv[1])
