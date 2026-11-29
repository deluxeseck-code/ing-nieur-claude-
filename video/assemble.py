# Assemble plusieurs segments de voix (narrateur / Mister Seck) en une piste + words.json avec locuteur.
# usage: python3 assemble.py OUT_WAV OUT_JSON TEMPO GAP seg1.mp3:words1.json:speaker seg2... 
import sys, json, subprocess, os, wave, numpy as np
out_wav, out_json, tempo, gap = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
segs = sys.argv[5:]
allw, chunks, t0, sr = [], [], 0.0, 44100
for i, s in enumerate(segs):
    mp3, wj, spk = s.split(':')
    f = f'out/asm_{i}.wav'; sil = f'out/asm_{i}.txt'; tw = f'out/asm_{i}_t.wav'; tj = f'out/asm_{i}.json'
    subprocess.run(['ffmpeg','-v','error','-y','-i',mp3,'-af',f'atempo={tempo}','-ac','1','-ar',str(sr),f], check=True)
    r = subprocess.run(['ffmpeg','-i',f,'-af','silencedetect=noise=-50dB:d=0.15','-f','null','-'], capture_output=True, text=True)
    open(sil,'w').write('\n'.join(l for l in __import__('re').findall(r'silence_(?:start|end): [0-9.]+', r.stderr)))
    subprocess.run(['python3','tighten.py',f,sil,wj,str(tempo),tw,tj], check=True)
    w = wave.open(tw); a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16); w.close()
    # trim leading/trailing silence of segment to ~0.05s
    d = json.load(open(tj))['words']
    for x in d:
        x['start'] = round(x['start'] + t0, 3); x['end'] = round(x['end'] + t0, 3); x['speaker'] = spk
    allw += d
    chunks.append(a); t0 += len(a) / sr
    if i < len(segs) - 1:
        chunks.append(np.zeros(int(gap * sr), dtype=np.int16)); t0 += gap
b = np.concatenate(chunks)
w = wave.open(out_wav, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(b.tobytes()); w.close()
json.dump({'words': allw}, open(out_json, 'w'), ensure_ascii=False)
print('total %.2fs, words %d' % (len(b) / sr, len(allw)))
