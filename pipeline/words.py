"""Word-level timing from the single voice-over take.

  python -m pipeline.words fetch <prod> <words_download_url>   # ElevenLabs Scribe words.json
  python -m pipeline.words local <prod>                        # fallback: local Whisper + energy alignment
  python -m pipeline.words show  <prod>                        # indexed list for storyboard authoring

Output: <prod>/words.json = {"source": ..., "words": [{"i", "w", "s", "e"}]}
Cleaning: drops ElevenLabs audio tags ([curious]...), merges stand-alone punctuation
into the previous word, joins thousands groups ("24" "000" -> "24 000") and "7" "%".
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

PUNCT_ONLY = re.compile(r"^[«»\"“”'’.,;:!?…%)\]]+,?$")


def clean(raw: list[dict]) -> list[dict]:
    out: list[dict] = []
    pending_open = ""
    for w in raw:
        t = w.get("text", w.get("w", "")).strip()
        if not t or w.get("type", "word") not in ("word",):
            continue
        if re.fullmatch(r"\[[^\]]*\]", t):        # audio tag, not spoken
            continue
        s, e = float(w.get("start", w.get("s"))), float(w.get("end", w.get("e")))
        if t in ("«", "“", "(") :
            pending_open = t + " " if t == "«" else t
            continue
        if out and (PUNCT_ONLY.match(t)):
            sep = " " if t[0] in "»?!:;%" else ""
            out[-1]["w"] += sep + t
            out[-1]["e"] = max(out[-1]["e"], e) if t[0] not in "?!" else out[-1]["e"]
            continue
        if out and re.fullmatch(r"\d{3}[.,…]?", t) and re.fullmatch(r"\d{1,3}( \d{3})*", out[-1]["w"]):
            out[-1]["w"] += " " + t
            out[-1]["e"] = e
            continue
        out.append({"w": pending_open + t, "s": round(s, 3), "e": round(e, 3)})
        pending_open = ""
    for i, w in enumerate(out):
        w["i"] = i
    return out


def fetch(prod: Path, url: str) -> None:
    raw = json.loads(urllib.request.urlopen(url, timeout=60).read())
    words = raw.get("words", raw) if isinstance(raw, dict) else raw
    (prod / "audio" / "scribe_raw.json").write_text(json.dumps(raw, ensure_ascii=False))
    save(prod, clean(words), "elevenlabs_scribe_v1")


def save(prod: Path, words: list[dict], source: str) -> None:
    (prod / "words.json").write_text(json.dumps({"source": source, "words": words}, ensure_ascii=False, indent=0))
    print(f"{len(words)} words -> {prod / 'words.json'}")


def show(prod: Path) -> None:
    words = json.loads((prod / "words.json").read_text())["words"]
    line = []
    for w in words:
        line.append(f"{w['i']}:{w['w']}@{w['s']:.2f}")
        if w["w"][-1:] in ".?!…" or len(line) >= 12:
            print("  ".join(line))
            line = []
    if line:
        print("  ".join(line))


def local(prod: Path, whisper_dir: str) -> None:
    """Fallback when Scribe is unavailable: distribute the script's words over the voiced
    regions of the audio proportionally to their character length (good to ~0.1-0.2s)."""
    import numpy as np
    script = json.loads((prod / "script.json").read_text())
    text = re.sub(r"\[[^\]]*\]", " ", script["tts_text"])
    toks = text.split()
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(prod / "audio" / "voice.mp3"), "-ac", "1",
                          "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768
    hop = 160
    e = np.array([np.sqrt(np.mean(x[i:i + 400] ** 2)) for i in range(0, len(x) - 400, hop)])
    voiced = e > max(0.015, np.percentile(e, 30))
    tv = np.where(voiced)[0] * hop / 16000
    weights = np.array([len(t) + 2 for t in toks], dtype=float)
    cum = np.concatenate([[0], np.cumsum(weights)]) / weights.sum()
    out = []
    for i, t in enumerate(toks):
        a = tv[min(len(tv) - 1, int(cum[i] * (len(tv) - 1)))]
        b = tv[min(len(tv) - 1, int(cum[i + 1] * (len(tv) - 1)))]
        out.append({"text": t, "start": float(a), "end": float(b), "type": "word"})
    save(prod, clean(out), "local_energy_alignment")


if __name__ == "__main__":
    cmd, prod = sys.argv[1], Path(sys.argv[2])
    if cmd == "fetch":
        fetch(prod, sys.argv[3])
    elif cmd == "show":
        show(prod)
    elif cmd == "local":
        local(prod, sys.argv[3] if len(sys.argv) > 3 else "")
    else:
        raise SystemExit(__doc__)
