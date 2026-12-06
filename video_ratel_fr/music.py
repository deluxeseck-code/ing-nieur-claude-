import numpy as np, wave, sys
SR=44100; dur=float(sys.argv[2]); bpm=float(sys.argv[3]) if len(sys.argv)>3 else 112; mood=sys.argv[4] if len(sys.argv)>4 else 'fun'
rng=np.random.default_rng(3); out=np.zeros(int(SR*dur)+SR)
beat=60/bpm
def tt(d): return np.arange(int(round(SR*d)))/SR
def add(t0,s,v):
    i=int(t0*SR)
    if i>=len(out): return
    j=min(len(out),i+len(s)); out[i:j]+=s[:j-i]*v
def mar(f,d=.35): t=tt(d); return (np.sin(2*np.pi*f*t)+.3*np.sin(2*np.pi*f*4*t)*np.exp(-t*30))*np.exp(-t*9)
def pluck(f,d=.4): t=tt(d); s=np.sign(np.sin(2*np.pi*f*t))*.4+np.sin(2*np.pi*f*t)*.6; return s*np.exp(-t*8)
def hat(): t=tt(.05); n=rng.standard_normal(len(t)); n=np.diff(np.concatenate([[0],n])); return n*np.exp(-t*80)*.4
def kick(): t=tt(.25); f=np.linspace(120,45,len(t)); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*14)
def snap(): t=tt(.1); n=rng.standard_normal(len(t)); return n*np.exp(-t*40)*.5
N=lambda m:440*2**((m-69)/12)
if mood=='fun': prog=[[60,64,67],[57,60,64],[53,57,60],[55,59,62]]; bassn=[48,45,41,43]
elif mood=='mystery': prog=[[57,60,64],[53,57,60],[55,58,62],[52,55,59]]; bassn=[45,41,43,40]
else: prog=[[62,65,69],[58,62,65],[60,64,67],[57,60,64]]; bassn=[50,46,48,45]
t=0.0; bar=0
while t<dur:
    ch=prog[bar%4]
    for b in range(4):
        tb=t+b*beat
        add(tb,kick(),.55 if b in (0,2) else 0)
        if b in (1,3): add(tb,snap(),.35)
        for h in range(2): add(tb+h*beat/2,hat(),.25)
        add(tb,pluck(N(bassn[bar%4]),.35),.32 if b!=3 else .2)
        arp=[ch[0],ch[1],ch[2],ch[1]+12 if b%2 else ch[2]]
        for k in range(2): add(tb+k*beat/2,mar(N(arp[(b*2+k)%4]+12)),.22)
    t+=4*beat; bar+=1
out=out[:int(SR*dur)]
fade=np.ones(len(out)); n=int(SR*1.5); fade[-n:]=np.linspace(1,0,n); fade[:int(SR*.3)]=np.linspace(0,1,int(SR*.3)); out*=fade
out=out/np.max(np.abs(out))*.8
w=wave.open(sys.argv[1],'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close(); print('music ok')
