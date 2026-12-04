import os, sys
D=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(D,'sfxlib.py')).read()); exec(open(os.path.join(D,'sfxextra.py')).read())
out = np.zeros(int(SR * 103.2))
def chop():
    a=sweep(300,90,.08)*env_exp(.08,30)*.8; b=hp(rng.standard_normal(int(round(SR*.06))),.3)*env_exp(.06,50)*1.3; a[:len(b)]+=b; return a
def stream(a,b,vol=.1):
    t=tt(b-a); n=hp(lp(rng.standard_normal(len(t)),.25),.05)*(0.7+0.3*np.sin(2*np.pi*.7*t))*1.6; add(a, fade(n,.4,.4), vol)
def hammer():
    a=sweep(900,500,.05)*env_exp(.05,60)*.7; b=hp(rng.standard_normal(int(round(SR*.03))),.4)*env_exp(.03,80); a[:len(b)]+=b; return a
def tick(): return hp(rng.standard_normal(int(round(SR*.02))),.5)*env_exp(.02,200)*.8
def scrape(d=1.0): t=tt(d); return hp(rng.standard_normal(len(t)),.3)*(0.5+0.5*np.sign(np.sin(2*np.pi*12*t)))*fade(np.ones(len(t)),.05,.2)*.35
scenes=[5.6,14.8,28.5,37.2,52.6,67.1,77.8,88.6]
for a in scenes: add(a-.12, whoosh(.3,.2), .3)
stream(5.6,28.5,.1); stream(37.2,40.5,.1); stream(84,101.2,.08)
add(0.05, whoosh(.4,.3), .4)
for i,x in enumerate([0.1,0.25,0.4]): add(x, pop(450+i*150), .5)
add(1.35, chop(), .7); add(1.8, rise(400,900,.6), .25)
for i in range(8): add(2.6+i*.25, pop(900+i*50), .3)
add(5.8, thump(), .5); add(5.9, whoosh(.5,.2), .3); add(6.8, pop(), .4); add(7.0, boing(.4), .25)
add(10.0, pop(), .4); add(14.1, pop(), .45)
add(14.9, pop(), .4); add(15.2, twinkle(), .35)
add(18.3, chop(), .7); add(19.5, squelch(.4), .3); add(20.0, rise(300,800,3.0), .2)
add(23.4, pop(), .4); add(23.5, ding(1318,.5), .25); add(26.2, pop(), .4); add(27.3, pop(500), .45); add(27.4, ding(1568,.5), .3)
add(28.6, pop(), .4)
for i in range(16): add(30.6+i/6, chop()*.5, .35)
add(31.2, pop(400), .5); add(33.2, pop(800), .4); add(34.6, rise(300,1000,2.2), .25)
add(37.6, pop(), .4); add(38.5, boing(.4), .3)
for i in range(6): add(40.6+i*.15, pop(800+i*80), .35)
add(41.3, pop(), .4); add(44.9, pop(), .35); add(45.6, pop(700), .35); add(46.4, pop(900), .35)
for x in np.arange(47.9, 52.4, .22): add(x, hammer(), .35)
add(48.0, pop(), .4); add(51.0, twinkle(), .3)
add(52.7, boing(.45), .35); add(54.8, pop(), .4); add(55.0, ding(880,.4), .2)
add(58.2, pop(), .4); add(58.3, rise(200,600,.6), .2); add(60.0, scrape(1.2), .4); add(60.2, pop(), .35)
for x in np.arange(62.0, 65.3, .6): add(x, plop()*.5, .3)
add(65.5, pop(), .45); add(65.6, ding(1568,.5), .3)
add(67.35, chop(), .75); add(69.0, pop(), .4); add(69.2, fall(600,180,.8), .3); add(69.6, thump(), .4)
for x in np.arange(71.6, 75.4, .5): add(x, tick(), .35)
add(75.6, pop(), .4); add(78.0, pop(), .4); add(80.6, pop(), .35); add(81.0, pop(700), .35); add(81.2, ding(1318,.4), .25); add(83.2, ding(1046,.4), .2)
add(84.0, pop(), .45); add(84.1, twinkle(), .35); add(86.7, boing(.45), .3)
add(91.0, pop(), .4); add(91.3, rise(300,900,2.0), .25); add(93.3, ding(1568,.5), .3)
add(96.5, pop(), .45); add(97.2, pop(800), .4); add(97.3, twinkle(), .35); add(99.8, whoosh(1.4,.1), .3)
save(sys.argv[1])
