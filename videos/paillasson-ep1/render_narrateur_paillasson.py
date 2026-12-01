#!/usr/bin/env python3
"""« Le Paillasson », épisode 1 — version avec narrateur, comme les épisodes de Bob.

Le narrateur (voix Piper « fr-gilles », gratuite, générée ici) raconte l'histoire puis laisse
la parole aux personnages, qui gardent leur voix d'origine (videos/separation/paillasson/voix_off.mp3).

Usage : python3 render_narrateur_paillasson.py [chemin/vers/fr-gilles-low.onnx]
"""
import os, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import render_paillasson as p          # personnages, décors, scènes du dialogue
r, rn = p.r, p.rn

MODEL = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "fr-gilles-low.onnx")
NDIR = os.path.join(HERE, "narrateur")
VOICE_SRC = p.VOICE
VOICE_MIX = os.path.join(HERE, "..", "separation", "paillasson", "voix_narrateur_et_dialogues.wav")
OUT = os.path.join(HERE, "le-paillasson-ep1_narrateur.mp4")
TMP = os.environ.get("TMPDIR", "/tmp")
B, BP, BS, V, VG, L, D, A = p.B, p.BP, p.BS, p.V, p.VG, p.L, p.D, p.A
PAIL, SECRET, PDG = p.PAIL, p.SECRET, p.PDG

# ---------------------------------------------------------------- montage : narrateur, puis dialogue d'origine
# ("N", texte, décor, persos, incrustation, humeur, extra)   ou   ("D", début, fin) en secondes dans voix_off.mp3
EDL = [
    ("N", "Voici Bruno. Pour sa femme Vanessa, c'est un paillasson. Il fait la vaisselle, il dit oui à tout. "
          "Mais Bruno cache un secret. Écoutez.", "apart", [B], "title", "happy", PAIL),
    ("D", 0.00, 8.65),
    ("N", "Bruno est aux anges. Mais Vanessa a déjà ses conditions.", "apart", [B, V], None, "happy", PAIL),
    ("D", 8.65, 17.38),
    ("N", "Puis Vanessa prend son téléphone, et baisse la voix.", "apart", [V], None, None, PAIL),
    ("D", 17.38, 25.20),
    ("N", "Bruno a tout entendu. Et pour la première fois, il arrête de sourire.", "kitchen", [B], None, "sad", PAIL),
    ("D", 25.20, 34.40),
    ("N", "Alors Bruno sort du placard un costume qu'il n'a pas mis depuis des années.", "apart", [BS], None, "smug", SECRET),
    ("D", 34.40, 47.05),
    ("N", "À la soirée, Vanessa n'a pas attendu son mari pour s'amuser.", "gala", [VG, L], None, None, SECRET),
    ("D", 47.05, 57.25),
    ("N", "Pendant ce temps, une voiture noire vient chercher Bruno.", "street", [BS], None, "smug", SECRET),
    ("D", 57.25, 74.05),
    ("N", "Ce que Vanessa ne sait pas, c'est qu'elle l'a déjà rencontré. Ce matin. En train de faire la vaisselle.",
          "kitchen", [B], None, "smug", SECRET),
    ("D", 74.05, 85.40),
    ("N", "Ce soir, Vanessa va rencontrer son nouveau patron. Et toi, tu crois qu'elle va le reconnaître ? "
          "Abonne-toi pour la suite.", "lobby", [BP], None, "smug", PDG),
]
PAD = 0.25  # silence autour de chaque intervention du narrateur
SR = 44100

def sh(*cmd):
    subprocess.run(cmd, check=True)

def probe(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", path]).decode())

def make_narration():
    os.makedirs(NDIR, exist_ok=True)
    files = []
    for i, e in enumerate(x for x in EDL if x[0] == "N"):
        raw = os.path.join(TMP, f"narr_{i:02d}_raw.wav")
        out = os.path.join(NDIR, f"{i:02d}.wav")
        subprocess.run(["piper", "-m", MODEL, "-f", raw, "--length-scale", "1.05", "--sentence-silence", "0.3"],
                       input=e[1].encode(), check=True, stderr=subprocess.DEVNULL)
        # même niveau que les dialogues séparés, voix un peu plus présente
        sh("ffmpeg", "-y", "-v", "error", "-i", raw, "-af",
           f"highpass=f=70,equalizer=f=180:t=q:w=1:g=2,loudnorm=I=-24:TP=-2,aresample={SR},"
           f"apad=pad_dur={PAD},adelay={int(PAD * 1000)}:all=1", "-ac", "2", out)
        files.append(out)
    return files

def build():
    narr = make_narration()
    parts, timeline, t, ni = [], [], 0.0, 0
    for e in EDL:
        if e[0] == "N":
            f = narr[ni]; ni += 1
            d = probe(f)
            timeline.append(dict(kind="N", start=t, dur=d, e=e)); parts.append(f); t += d
        else:
            a, b = e[1], e[2]
            seg = os.path.join(TMP, f"dlg_{a:05.2f}.wav")
            sh("ffmpeg", "-y", "-v", "error", "-i", VOICE_SRC, "-ss", f"{a}", "-to", f"{b}",
               "-af", f"aresample={SR},afade=t=in:d=0.03,afade=t=out:st={b - a - 0.05:.2f}:d=0.05", "-ac", "2", seg)
            timeline.append(dict(kind="D", start=t, a=a, b=b)); parts.append(seg); t += b - a
    lst = os.path.join(TMP, "narr_concat.txt")
    with open(lst, "w") as fh:
        fh.writelines(f"file '{x}'\n" for x in parts)
    # 4 s de silence à la fin pour l'écran de fin
    sh("ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-af", "apad=pad_dur=4",
       "-c:a", "pcm_s16le", VOICE_MIX)
    return timeline, t

def words_chunks(text, n=3):
    w = [x.strip(",.") for x in text.replace(" ?", "?").split()]
    w = [x for x in w if x]
    out = []
    for i in range(0, len(w), n):
        chunk = w[i:i + n]
        k = max(range(len(chunk)), key=lambda j: len(chunk[j].strip("?")))  # mot le plus long en jaune
        chunk[k] = "*" + chunk[k] + "*"
        out.append(" ".join(chunk).upper())
    return out

def remap_scenes(timeline, total_end):
    src = [row if len(row) > 7 else row + ({},) for row in p.SC[:-1]]   # sans l'écran de fin
    src_end = 85.8
    SC = []
    for seg in timeline:
        if seg["kind"] == "N":
            _, text, bg, chars, ov, mood, extra = seg["e"]
            chunks = words_chunks(text)
            span = seg["dur"] - 2 * PAD
            lens = [len(c) for c in chunks]; acc = 0; timed = []
            for c, l in zip(chunks, lens):
                timed.append((round(PAD + span * acc / sum(lens), 2), c)); acc += l
            SC.append((seg["start"], bg, chars, ov, None, mood, timed, dict(extra)))
            continue
        a, b, off = seg["a"], seg["b"], seg["start"]
        for i, row in enumerate(src):
            s = row[0]; e = src[i + 1][0] if i + 1 < len(src) else src_end
            lo, hi = max(s, a), min(e, b)
            if hi - lo < 0.05:
                continue
            caps = [(s + ct, w) for ct, w in row[6]]
            before = [c for c in caps if c[0] <= lo + 1e-6]
            inside = [c for c in caps if lo + 1e-6 < c[0] < hi]
            timed = ([(0.0, before[-1][1])] if before else []) + [(round(ct - lo, 2), w) for ct, w in inside]
            if not timed:
                timed = [(0.0, " ")]
            ov = row[3] if s >= a else None            # pas de titre répété sur un plan coupé
            if ov == "title":
                ov = None
            SC.append((off + lo - a, row[1], row[2], ov, row[4], row[5], timed, dict(row[7])))
    SC.append((total_end + 0.3, "gala", [], "endcard", None, None, [(0, " ")], dict(PDG)))
    return SC

if __name__ == "__main__":
    timeline, end = build()
    SC = remap_scenes(timeline, end)
    print(f"{len(SC)} plans, voix {end:.1f} s")
    rn.run(SC, VOICE_MIX, OUT)
    # volume final au niveau TikTok
    tmp = OUT + ".tmp.mp4"
    sh("ffmpeg", "-y", "-v", "error", "-i", OUT, "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=9",
       "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", tmp)
    os.replace(tmp, OUT)
    print("OK ->", OUT)
