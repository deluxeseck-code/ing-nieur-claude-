# usage: python3 tighten.py in.wav sil.txt words_raw.json tempo out.wav words_out.json
import numpy as np, wave, json, sys
inw, silf, wraw, tempo, outw, wout = sys.argv[1:]; tempo=float(tempo)
w=wave.open(inw); sr=w.getframerate(); a=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32); w.close()
ev=[(l.split(':')[0],float(l.split(':')[1])) for l in open(silf)]
sil=[]; st=None
for k,v in ev:
    if k=='silence_start': st=v
    elif st is not None: sil.append((st,v)); st=None
d=json.load(open(wraw)); real=[x for x in d['words'] if x['text'] not in ('?',':')]
for x in real: x['s']=x['start']/tempo
def before(t):
    p=None
    for x in real:
        if x['s']<t: p=x
    return p
cuts=[]
for s,e in sil:
    if s<0.02: cuts.append((0,e-0.04)); continue
    p=before((s+e)/2); t=p['text'] if p else ''
    keep = 0.34 if t.endswith(('.','?')) else 0.22 if t.endswith((',',':')) else 0.12
    if p is real[-1]: keep=0.5
    if e-s>keep+0.03: cuts.append((s+keep*0.5, e-keep*0.5))
fade=int(0.006*sr); out=[]; pos=0
for c0,c1 in cuts:
    i0,i1=int(c0*sr),int(c1*sr); seg=a[pos:i0].copy()
    if len(seg)>2*fade:
        seg[-fade:]*=np.linspace(1,0,fade)
        if pos>0: seg[:fade]*=np.linspace(0,1,fade)
    out.append(seg); pos=i1
seg=a[pos:].copy(); seg[:fade]*=np.linspace(0,1,fade); out.append(seg)
b=np.concatenate(out).clip(-32768,32767).astype(np.int16)
w=wave.open(outw,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(b.tobytes()); w.close()
def mp(t):
    r=0
    for c0,c1 in cuts:
        if t>=c1: r+=c1-c0
        elif t>c0: r+=t-c0
    return round(t-r,3)
d=json.load(open(wraw)); bad=0
for x in d['words']:
    s0,e0=x['start']/tempo,x['end']/tempo; x['start']=mp(s0); x['end']=mp(e0)
    if x['text'] not in ('?',':') and (e0-s0)-(x['end']-x['start'])>0.08: bad+=1
json.dump(d,open(wout,'w'),ensure_ascii=False)
print('removed %.2fs, audio %.2fs, trimmed words %d'%(sum(b-a_ for a_,b in cuts), len(b)/sr, bad))
