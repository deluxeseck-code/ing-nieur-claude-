#!/usr/bin/env python3
"""
Transcription locale (faster-whisper) d'une voix off ou d'une vidéo de référence.

Produit, à côté de la sortie choisie :
  - <out>.words.json : segments + horodatage mot par mot
  - <out>.srt        : sous-titres découpés pour TikTok (≤ 2 lignes, ≤ 32 caractères/ligne,
                       0,6 s minimum, coupure sur la ponctuation)
  - <out>.txt        : transcription brute horodatée

Usage :
    HF_HUB_DISABLE_XET=1 python3 tools/transcribe.py voiceovers/<slug>.wav -o projects/<slug>/08_subtitles
            [--model small|medium] [--script projects/<slug>/03_voiceover.txt]

--script : si fourni, les mots reconnus sont remplacés par l'orthographe exacte du
script (alignement séquentiel) — les sous-titres gardent les timings de ta voix
mais le texte exact que tu as lu (accents, chiffres, noms propres).
"""
import argparse, difflib, json, os, re, subprocess, sys, tempfile, wave

MAX_LINE = 32
MAX_LINES = 2
MIN_DUR = 0.6


def load_audio(path):
    import numpy as np
    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False).name
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-ac", "1", "-ar", "16000", tmp], check=True)
    w = wave.open(tmp)
    a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    os.remove(tmp)
    return a


def ts(t):
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s % 1) * 1000)):03d}".replace(",1000", ",999")


def norm(w):
    return re.sub(r"[^\wà-ÿ]", "", w.lower())


def align_to_script(words, script_text):
    """Remplace le texte des mots reconnus par les mots du script, en gardant les timings."""
    sw = script_text.split()
    a = [norm(w["w"]) for w in words]
    b = [norm(w) for w in sw]
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    out = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            for k in range(i2 - i1):
                out.append({"w": sw[j1 + k], "s": words[i1 + k]["s"], "e": words[i1 + k]["e"]})
        elif j2 > j1:  # replace / insert : on répartit le temps disponible
            s = words[i1]["s"] if i1 < len(words) else (out[-1]["e"] if out else 0)
            e = words[i2 - 1]["e"] if i2 > i1 else (words[i1]["s"] if i1 < len(words) else s + 0.3 * (j2 - j1))
            step = max(0.05, (e - s) / (j2 - j1))
            for k in range(j2 - j1):
                out.append({"w": sw[j1 + k], "s": s + k * step, "e": s + (k + 1) * step})
    return out


def chunk(words):
    cues, cur = [], []

    def text_of(ws):
        return " ".join(w["w"].strip() for w in ws)

    for w in words:
        cand = cur + [w]
        if cur and len(text_of(cand)) > MAX_LINE * MAX_LINES:
            cues.append(cur)
            cur = [w]
            continue
        cur = cand
        if re.search(r"[.!?…:]$", w["w"].strip()) or (re.search(r"[,;]$", w["w"].strip()) and len(text_of(cur)) > 22):
            cues.append(cur)
            cur = []
    if cur:
        cues.append(cur)
    # ne jamais finir un sous-titre sur un petit mot (de, la, des, un, à…) : il passe au suivant
    SMALL = {"de", "des", "du", "la", "le", "les", "un", "une", "à", "au", "aux", "et", "en", "d'", "l'", "qu'", "que", "qui", "pour", "sur", "dans", "par", "ce", "son", "sa", "ses", "il", "on", "te"}
    for i in range(len(cues) - 1):
        while len(cues[i]) > 1 and cues[i][-1]["w"].strip().lower().strip(",") in SMALL and not re.search(r"[.,!?…:;]$", cues[i][-1]["w"].strip()):
            cues[i + 1].insert(0, cues[i].pop())
    out = []
    for c in cues:
        s, e = c[0]["s"], c[-1]["e"]
        if e - s < MIN_DUR:
            e = s + MIN_DUR
        txt = text_of(c)
        if len(txt) > MAX_LINE:  # coupe en 2 lignes équilibrées
            ws = txt.split()
            best = min(range(1, len(ws)), key=lambda k: abs(len(" ".join(ws[:k])) - len(" ".join(ws[k:]))), default=1)
            txt = " ".join(ws[:best]) + "\n" + " ".join(ws[best:])
        out.append((s, e, txt))
    for i in range(len(out) - 1):  # pas de chevauchement
        if out[i][1] > out[i + 1][0]:
            out[i] = (out[i][0], out[i + 1][0], out[i][2])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio")
    ap.add_argument("-o", "--out", required=True, help="chemin sans extension")
    ap.add_argument("--model", default="small")
    ap.add_argument("--script")
    args = ap.parse_args()
    from faster_whisper import WhisperModel
    m = WhisperModel(args.model, device="cpu", compute_type="int8")
    segs, info = m.transcribe(load_audio(args.audio), language="fr", word_timestamps=True)
    segs = list(segs)
    words = [{"w": w.word.strip(), "s": w.start, "e": w.end} for s in segs for w in s.words]
    if args.script:
        txt = open(args.script, encoding="utf-8").read()
        txt = re.sub(r"\[.*?\]", " ", txt)  # retire d'éventuelles balises
        words = align_to_script(words, txt)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    json.dump({"language": info.language, "duration": info.duration,
               "segments": [{"start": s.start, "end": s.end, "text": s.text.strip()} for s in segs],
               "words": words}, open(args.out + ".words.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open(args.out + ".txt", "w", encoding="utf-8") as f:
        for s in segs:
            f.write(f"[{s.start:7.2f} - {s.end:7.2f}] {s.text.strip()}\n")
    with open(args.out + ".srt", "w", encoding="utf-8") as f:
        for i, (s, e, t) in enumerate(chunk(words), 1):
            f.write(f"{i}\n{ts(s)} --> {ts(e)}\n{t}\n\n")
    print(f"OK  durée={info.duration:.2f}s  mots={len(words)}  ->  {args.out}.srt / .words.json / .txt")


if __name__ == "__main__":
    main()
