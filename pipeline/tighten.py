"""Tighten the single voice take: shorter pauses + faster delivery, WITHOUT a new generation.

  python -m pipeline.tighten <prod> [--speed 1.10] [--gap 0.07] [--sentence-gap 0.15]

- Keeps the original take as audio/voice_original.mp3 and words_original.json (first run only).
- Gaps between words longer than the target are shortened, but only where the audio really
  is quiet (RMS check), with 6 ms fades at every splice to avoid clicks.
- Then time-stretches with ffmpeg atempo (pitch preserved).
- Rewrites audio/voice.mp3 and words.json with remapped timestamps, so storyboard word
  anchors, captions and sound design stay in sync.
The "one take per video" rule is respected: this is editing of the same take.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from pathlib import Path

import numpy as np

SR = 44100


def load(path: Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def tighten(prod: Path, speed: float, gap: float, sentence_gap: float) -> dict:
    a = prod / "audio"
    if not (a / "voice_original.mp3").exists():
        shutil.copy(a / "voice.mp3", a / "voice_original.mp3")
        shutil.copy(prod / "words.json", prod / "words_original.json")
    x = load(a / "voice_original.mp3")
    words = json.loads((prod / "words_original.json").read_text())["words"]

    # cut list from ENERGY (Scribe word ends overlap pauses): every quiet run longer than the
    # target is shortened to the target, keeping a little more room after sentence ends.
    hop = int(0.01 * SR)
    rms = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x) - hop, hop)])
    quiet = rms < 0.012                       # ≈ -38 dBFS
    ends = [w["e"] for w in words if w["w"][-1:] in ".?!…:"]
    cuts, i = [], 0
    while i < len(quiet):
        if quiet[i]:
            j = i
            while j < len(quiet) and quiet[j]:
                j += 1
            r0, r1 = i * hop / SR, j * hop / SR
            near_end = any(abs(r0 - e) < 0.35 for e in ends)
            target = sentence_gap if near_end else gap
            if r0 < 0.05:                     # leading silence
                target = 0.03
            if r1 - r0 > target + 0.02:
                cuts.append((r0 + target / 2, r1 - target / 2))
            i = j
        else:
            i += 1
    # splice with short fades
    fade = int(0.006 * SR)
    keep, pos = [], 0.0
    for c0, c1 in cuts:
        keep.append((pos, c0))
        pos = c1
    keep.append((pos, len(x) / SR))
    parts = []
    for s0, s1 in keep:
        seg = x[int(s0 * SR):int(s1 * SR)].copy()
        if len(seg) > 2 * fade:
            ramp = np.linspace(0, 1, fade, dtype=np.float32)
            seg[:fade] *= ramp
            seg[-fade:] *= ramp[::-1]
        parts.append(seg)
    y = np.concatenate(parts)

    def remap(t: float) -> float:
        removed = 0.0
        for c0, c1 in cuts:
            if t >= c1:
                removed += c1 - c0
            elif t > c0:
                removed += t - c0
        return (t - removed) / speed

    tmp = a / "_tight.f32"
    tmp.write_bytes(y.astype(np.float32).tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", str(tmp),
                    "-af", f"atempo={speed}", "-c:a", "libmp3lame", "-b:a", "192k", str(a / "voice.mp3")], check=True)
    tmp.unlink()
    new_words = [dict(w, s=round(remap(w["s"]), 3), e=round(remap(w["e"]), 3)) for w in words]
    (prod / "words.json").write_text(json.dumps({"source": "elevenlabs_scribe_v1+tighten", "words": new_words},
                                                ensure_ascii=False, indent=0))
    orig = len(x) / SR
    new = len(y) / SR / speed
    info = {"original_s": round(orig, 2), "tight_s": round(new, 2), "removed_silence_s": round(sum(c1 - c0 for c0, c1 in cuts), 2),
            "speed": speed, "gap": gap, "sentence_gap": sentence_gap, "cuts": len(cuts),
            "wpm_before": round(len(words) / orig * 60), "wpm_after": round(len(words) / new * 60)}
    take = json.loads((a / "take.json").read_text())
    take["post_processing"] = info
    (a / "take.json").write_text(json.dumps(take, indent=1))
    return info


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("prod")
    ap.add_argument("--speed", type=float, default=1.10)
    ap.add_argument("--gap", type=float, default=0.07)
    ap.add_argument("--sentence-gap", type=float, default=0.15)
    a = ap.parse_args()
    print(json.dumps(tighten(Path(a.prod), a.speed, a.gap, a.sentence_gap), indent=1))
