"""Resserre les voix off : coupe les silences entre les mots et accélère légèrement.

À partir des minutages mot par mot d'ElevenLabs :
- supprime le silence avant le premier mot et après le dernier ;
- ramène chaque pause entre deux mots supérieure à MAXP à MAXP ;
- accélère de TEMPO (sans changer la hauteur de la voix).
Les minutages des mots sont recalculés pour rester synchrones avec les sous-titres.
Les fichiers produits vont dans AUDIO_DIR/_tight/ (cache, non versionné).
"""
import os, subprocess

MAXP, TEMPO, PAD = 0.10, 1.06, 0.04

def tighten(clips, adir):
    out_dir = os.path.join(adir, "_tight"); os.makedirs(out_dir, exist_ok=True)
    res = []
    for c in clips:
        ws = c["words"]
        segs, cur = [], [max(0.0, ws[0][1] - PAD), ws[0][2]]
        for (_, a, b), (_, _, pb) in zip(ws[1:], ws[:-1]):
            if a - cur[1] > MAXP:
                segs.append((cur[0], cur[1] + MAXP / 2)); cur = [a - MAXP / 2, b]
            else:
                cur[1] = b
        segs.append((cur[0], min(c["dur"], cur[1] + 0.12)))
        # nouveau minutage des mots
        def remap(t):
            acc = 0.0
            for s0, s1 in segs:
                if t <= s1: return (acc + max(0.0, t - s0)) / TEMPO
                acc += s1 - s0
            return acc / TEMPO
        new_words = [(w, remap(a), remap(b)) for w, a, b in ws]
        dur = sum(s1 - s0 for s0, s1 in segs) / TEMPO
        name = c["file"].replace("/", "_").replace(".mp3", ".wav")
        dst = os.path.join(out_dir, name)
        src = os.path.join(adir, c["file"])
        if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(__file__):
            f = "".join(f"[0:a]atrim={s0:.3f}:{s1:.3f},asetpts=PTS-STARTPTS[s{k}];" for k, (s0, s1) in enumerate(segs))
            f += "".join(f"[s{k}]" for k in range(len(segs))) + f"concat=n={len(segs)}:v=0:a=1,atempo={TEMPO}[o]"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-filter_complex", f, "-map", "[o]", "-ar", "44100", dst], check=True)
        res.append(dict(c, file=os.path.join("_tight", name), dur=dur, words=new_words))
    return res
