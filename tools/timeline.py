#!/usr/bin/env python3
"""
Timeline par mots déclencheurs.

- Sans enregistrement : estime le timing de chaque mot de 03_voiceover.txt (≈180 mots/min,
  pauses sur la ponctuation et les paragraphes).
- Avec enregistrement : lit 08_subtitles.words.json (produit par tools/transcribe.py --script),
  donc les VRAIS temps de ta voix.

Utilisé par les scripts build_edit.py des projets :
    from timeline import Timeline
    tl = Timeline(project_dir)          # choisit automatiquement réel > estimé
    t0 = tl.at("Joey promet")           # début du 1er mot de la séquence
    tl.write_srt(path)                  # sous-titres (provisoires si estimés)
"""
import json, os, re, sys, unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

WPM = 180


def norm(w):
    w = unicodedata.normalize("NFC", w.lower())
    return re.sub(r"[^\w]", "", w)


def estimate(text, wpm=WPM):
    paras = [p for p in re.split(r"\n\s*\n", text.strip()) if p.strip()]
    toks = []
    for pi, p in enumerate(paras):
        ws = p.split()
        for k, w in enumerate(ws):
            toks.append((w, pi, k == len(ws) - 1))
    raw = []
    for w, pi, last in toks:
        letters = len(re.sub(r"[^\w]", "", w))
        d = 0.12 + 0.045 * letters
        pause = 0.0
        if re.search(r"[.?!]$", w): pause = 0.35
        elif w.endswith("…"): pause = 0.55
        elif re.search(r"[:;]$", w): pause = 0.25
        elif w.endswith(","): pause = 0.12
        if last: pause += 0.3
        raw.append((w, d, pause))
    speak = sum(d for _, d, _ in raw)
    target = len(raw) / wpm * 60 - sum(p for *_, p in raw) * 0.5
    k = max(0.6, target / speak) if speak else 1
    t, out = 0.3, []
    for w, d, p in raw:
        out.append({"w": w, "s": round(t, 3), "e": round(t + d * k, 3)})
        t += d * k + p
    return out


class Timeline:
    def __init__(self, project_dir, force_estimate=False):
        self.dir = project_dir
        real = os.path.join(project_dir, "08_subtitles.words.json")
        self.text = open(os.path.join(project_dir, "03_voiceover.txt"), encoding="utf-8").read()
        if os.path.exists(real) and not force_estimate:
            self.words = json.load(open(real, encoding="utf-8"))["words"]
            self.real = True
        else:
            self.words = estimate(self.text)
            self.real = False
        self.n = [norm(w["w"]) for w in self.words]
        self.cursor = 0

    def _find(self, phrase, from_idx):
        target = [norm(x) for x in phrase.split() if norm(x)]
        for i in range(from_idx, len(self.n) - len(target) + 1):
            if self.n[i:i + len(target)] == target:
                return i, i + len(target) - 1
        return None

    def at(self, phrase, end=False, advance=True):
        """Temps (s) du début (ou de la fin) de la 1re occurrence de `phrase` après le curseur."""
        r = self._find(phrase, self.cursor)
        if r is None:
            r = self._find(phrase, 0)
            if r is None:
                raise KeyError(f"Déclencheur introuvable dans la voix off : « {phrase} »")
        if advance:
            self.cursor = r[0]
        return self.words[r[1]]["e"] if end else self.words[r[0]]["s"]

    @property
    def duration(self):
        return self.words[-1]["e"] + 0.8

    def write_srt(self, path, display_map=None):
        """display_map : [(texte dit, texte affiché)], ex. ("cinquante pour cent", "50 %").
        Les chiffres sont écrits en lettres pour la lecture mais affichés en chiffres."""
        from transcribe import chunk, ts, MAX_LINE
        with open(path, "w", encoding="utf-8") as f:
            for i, (s, e, t) in enumerate(chunk(self.words), 1):
                t = t.replace("\n", " ")
                for a, b in (display_map or []):
                    t = re.sub(r"(?i)(?<!\w)" + re.escape(a) + r"(?!\w)", b, t)
                if len(t) > MAX_LINE:
                    ws = [w for w in t.split(" ") if w]
                    k = min(range(1, len(ws)), key=lambda j: abs(len(" ".join(ws[:j])) - len(" ".join(ws[j:]))), default=1)
                    t = " ".join(ws[:k]) + "\n" + " ".join(ws[k:])
                f.write(f"{i}\n{ts(s)} --> {ts(e)}\n{t}\n\n")


if __name__ == "__main__":
    tl = Timeline(sys.argv[1])
    print("source :", "voix réelle" if tl.real else "ESTIMATION", f"durée ≈ {tl.duration:.1f}s, {len(tl.words)} mots")
