"""Objective voice-casting metrics: speech rate, pitch variability (anti-monotony),
pause ratio, loudness, plus intelligibility via local Whisper (sherpa-onnx).
Usage: python -m pipeline.voice_metrics file1.mp3 file2.mp3 ... [--ref "text"]
"""
import argparse, subprocess, numpy as np, os, difflib, re

def load(path, sr=16000):
    raw = subprocess.run(["ffmpeg","-v","error","-i",path,"-ac","1","-ar",str(sr),"-f","s16le","-"],capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32)/32768, sr

def f0_track(x, sr, fmin=70, fmax=350, hop=0.01, win=0.04):
    n=int(win*sr); h=int(hop*sr); f0=[]
    for i in range(0, len(x)-n, h):
        fr=x[i:i+n]*np.hanning(n)
        if np.sqrt(np.mean(fr**2)) < 0.02: f0.append(0); continue
        ac=np.correlate(fr,fr,'full')[n-1:]
        lo,hi=int(sr/fmax),int(sr/fmin)
        k=lo+np.argmax(ac[lo:hi])
        f0.append(sr/k if ac[k] > 0.35*ac[0] else 0)
    return np.array(f0)

def norm(t): return re.sub(r"[^a-zàâçéèêëîïôûùüÿœ' ]"," ",t.lower()).split()

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("files",nargs="+"); ap.add_argument("--ref",default=None)
    ap.add_argument("--whisper",default=os.environ.get("WHISPER_DIR",""))
    a=ap.parse_args()
    rec=None
    if a.whisper and os.path.isdir(a.whisper):
        import sherpa_onnx
        d=a.whisper
        rec=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=f"{d}/turbo-encoder.int8.onnx",decoder=f"{d}/turbo-decoder.int8.onnx",tokens=f"{d}/turbo-tokens.txt",language="fr",num_threads=4)
    for f in a.files:
        x,sr=load(f); dur=len(x)/sr
        fr=int(0.02*sr); e=np.array([np.sqrt(np.mean(x[i:i+fr]**2)) for i in range(0,len(x)-fr,fr)])
        voiced=(e>0.02).mean()
        f0=f0_track(x,sr); v=f0[f0>0]
        semis=12*np.log2(v/np.median(v)) if len(v) else np.array([0])
        out=f"{os.path.basename(f):14s} dur={dur:5.2f}s speech_ratio={voiced:.2f} f0_med={np.median(v) if len(v) else 0:5.1f}Hz pitch_sd={semis.std():4.2f}st range90={np.percentile(semis,95)-np.percentile(semis,5):4.1f}st"
        if rec:
            s=rec.create_stream(); s.accept_waveform(sr,x); rec.decode_stream(s); txt=s.result.text
            wpm=len(txt.split())/dur*60
            out+=f" wpm={wpm:5.0f}"
            if a.ref:
                sm=difflib.SequenceMatcher(None,norm(a.ref),norm(txt)); out+=f" intelligibility={sm.ratio():.2f}"
            out+=f"\n    -> {txt}"
        print(out)

if __name__=="__main__": main()
