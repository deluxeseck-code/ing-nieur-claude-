import os, sys
D=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(D,'sfxlib.py')).read()); exec(open(os.path.join(D,'sfxextra.py')).read())
out = np.zeros(int(SR * 80.5))
def bell(): t=tt(1.2); return sum(np.sin(2*np.pi*f*t)*a for f,a in [(880,.5),(2210,.3),(3520,.15)])*np.exp(-t*3)*.6
def hiss(d=.8): return hp(rng.standard_normal(int(round(SR*d))),.5)*fade(np.ones(int(round(SR*d))),.05,.3)*.5
def punch():
    a=sweep(160,50,.2)*env_exp(.2,14)*1.2; b=lp(rng.standard_normal(int(round(SR*.08))),.3)*env_exp(.08,40)*1.5; a[:len(b)]+=b; return a
def crowd(d=1.5): t=tt(d); return lp(rng.standard_normal(len(t)),.08)*fade(np.ones(len(t)),.2,.5)*1.8
def shake(d=.6): return hp(rng.standard_normal(int(round(SR*d))),.3)*(0.5+0.5*np.sign(np.sin(2*np.pi*14*tt(d))))*.4
def tick(): return hp(rng.standard_normal(int(round(SR*.02))),.5)*env_exp(.02,200)*.8
def click(): return hp(rng.standard_normal(int(round(SR*.03))),.4)*env_exp(.03,100)*1.2
scenes=[4.0,5.7,8.8,9.56,10.2,11.1,13.32,15.88,17.4,20.38,23.24,24.4,26.2,26.9,28.52,29.56,31.84,35.26,36.1,37.76,40.08,41.56,44.44,45.64,47.1,48.98,51.44,52.32,53.38,55.14,56.74,58.74,60.1,62.4,66.26,68.6,71.44,72.24,74.34,76.14]
for a in scenes: add(a-.1, whoosh(.22,.2), .28)
add(0.05, bell(), .5)
for i,x in enumerate([0.1,0.25,0.4]): add(x, pop(450+i*150), .45)
add(1.4, punch(), .6); add(1.5, crowd(1.5), .3)
add(4.05, pop(), .35); add(7.0, pop(500), .4); add(7.05, thump(), .3)
add(8.9, whoosh(.4,.2), .25); add(9.6, pop(), .4); add(10.3, pop(1000), .3)
add(11.4, hiss(1.2), .45); add(12.3, pop(), .4)
add(13.8, hiss(1.0), .5); add(13.85, heartbeat(), .4); add(14.6, pop(), .4)
add(15.9, pop(), .4); add(16.2, rise(200,600,.6), .25)
add(17.5, chomp(), .6); add(17.6, shake(2.6), .45); add(19.1, pop(), .35)
add(22.3, punch()*.6, .5); add(22.35, zap(.4), .3)
add(23.3, boom(.8), .35); add(23.35, pop(300), .4)
add(24.5, fall(500,200,1.2), .3); add(26.25, fall(400,120,.6), .3)
add(26.95, thump(), .6); add(27.0, punch()*.5, .4)
add(28.55, bell(), .55); add(28.6, crowd(1.0), .3); add(28.7, boom(.8), .3)
for x in np.arange(29.6,30.9,.25): add(x, tick(), .4)
add(30.9, pop(1200), .45); add(30.95, boing(.4), .3)
add(32.0, shake(1.0), .4); add(33.6, chomp(), .5); add(34.0, chomp(), .5); add(33.7, ding(1568,.5), .25)
add(35.3, boing(.45), .3); add(36.2, buzzer(.25), .2); add(36.8, buzzer(.25), .2)
add(38.6, pop(), .4); add(38.65, ding(1046,.7), .3); add(40.1, pop(), .4)
for x in [44.6,44.9,45.2]: add(x, click(), .6)
add(46.2, pop(), .35); add(47.15, boom(.8), .35); add(47.2, fall(500,150,.8), .3)
add(49.0, pop(), .4); add(51.5, whoosh(.4,.3), .3); add(51.9, buzzer(.3), .25); add(52.4, click(), .5)
add(53.8, punch(), .7); add(53.85, pop(300), .45); add(53.9, crowd(.8), .25)
add(55.2, pop(), .4); add(55.3, rise(300,700,.8), .2)
for x in np.arange(56.9,58.6,.25): add(x, hp(rng.standard_normal(1500),.3)*env_exp(1500/SR,30)*.5, .3)
for i in range(10): add(58.8+i*.1, pop(1400-i*60), .2)
for i in range(6): add(60.4+i/3, thump()*.5, .35); add(60.45+i/3, ding(800+i*120,.2), .15)
add(62.9, pop(), .35); add(63.7, pop(700), .35); add(64.4, pop(500), .35)
for i in range(4): add(66.4+i*.2, pop(600+i*120), .35)
add(68.8, pop(), .4); add(69.0, chomp(), .4); add(71.5, hiss(.6), .4)
add(72.9, thump(), .5); add(72.95, buzzer(.3), .2)
add(74.4, pop(), .4); add(76.2, pop(), .4); add(76.6, ding(1046,1.0), .3); add(76.7, twinkle(), .3); add(76.8, chomp(), .4); add(78.5, whoosh(1.4,.1), .3)
save(sys.argv[1])
