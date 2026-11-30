#!/usr/bin/env python3
"""Build timing.json (word-level timings) for an episode.

Three ways to get the timings, from best to roughest:

  --words FILE   word timestamps from a transcription of the real voice-over
                 (ElevenLabs Scribe export, Whisper JSON, ...): a list of
                 {"text", "start", "end"} objects, or {"words": [...]}.
  --audio FILE   the real voice-over without transcript: paragraphs are synced
                 on the pauses (ffmpeg silencedetect), words spread inside.
  (nothing)      no voice yet: timings are estimated from the text at a
                 sports-narration pace, so the animation can be previewed.

Usage:
  python3 engine/timing.py episodes/mj-vs-lebron [--words words.json | --audio voiceover.mp3]
"""
import argparse
import difflib
import json
import re
import subprocess
import sys
from pathlib import Path

PACE_SYLLABLES_PER_SEC = 5.6
LEAD_IN = 0.30
OUTRO_HOLD = 3.2
PAUSES = {",": 0.13, ":": 0.18, ";": 0.18, "—": 0.16, ".": 0.28, "!": 0.28, "?": 0.34, "…": 0.40}
PARAGRAPH_EXTRA = 0.20

ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen " \
       "sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def num_words(n: int) -> str:
    if n < 20:
        return ONES[n]
    if n < 100:
        return TENS[n // 10] + ("" if n % 10 == 0 else " " + ONES[n % 10])
    if n < 1000:
        rest = n % 100
        return ONES[n // 100] + " hundred" + ("" if rest == 0 else " " + num_words(rest))
    rest = n % 1000
    return num_words(n // 1000) + " thousand" + ("" if rest == 0 else " " + num_words(rest))


def syllables_in_word(w: str) -> int:
    w = w.lower()
    if not w:
        return 0
    groups = re.findall(r"[aeiouy]+", w)
    n = len(groups)
    if w.endswith("e") and not w.endswith(("le", "ee")) and n > 1:
        n -= 1
    return max(1, n)


def spoken_syllables(token: str) -> int:
    """Rough syllable count of a script token as it will be spoken."""
    core = re.sub(r"[^\w'’-]", "", token)
    if not core:
        return 0
    total = 0
    for part in re.split(r"[-–]", core):
        if not part:
            continue
        digits = part.replace(",", "")
        m = re.fullmatch(r"(\d+)(st|nd|rd|th)?", digits)
        if m:
            total += sum(syllables_in_word(x) for x in num_words(int(m.group(1))).split())
            continue
        if part.isupper() and 1 < len(part) <= 3 and part not in ("AND",):
            total += len(part)  # acronyms: MVP, MJ, NBA
            continue
        total += syllables_in_word(part)
    return total


def norm(token: str) -> str:
    return re.sub(r"[^a-z0-9]", "", token.lower().replace("’", "'"))


def parse_script(path: Path):
    text = path.read_text(encoding="utf-8")
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    segments, words = [], []
    for si, para in enumerate(paragraphs):
        clean = re.sub(r"\[[^\]]*\]\s*", "", para)          # drop audio tags like [excited]
        clean = clean.replace("—", " — ").replace("…", "… ")
        tokens = [t for t in clean.split() if t]
        merged = []
        for t in tokens:                                       # glue lone dashes to the previous word
            if t == "—" and merged:
                merged[-1] += "—"
            else:
                merged.append(t)
        seg = {"i": si, "text": re.sub(r"\s+", " ", re.sub(r"\[[^\]]*\]\s*", "", para)).strip()}
        segments.append(seg)
        for t in merged:
            words.append({"i": len(words), "seg": si, "text": t, "norm": norm(t)})
    return segments, words


def trailing_pause(token: str) -> float:
    for ch in ("…", "?", "!", ".", "—", ":", ";", ","):
        if token.endswith(ch):
            return PAUSES[ch]
    return 0.0


def estimate(segments, words):
    t = LEAD_IN
    for w in words:
        dur = max(0.14, spoken_syllables(w["text"]) / PACE_SYLLABLES_PER_SEC)
        w["start"], w["end"] = round(t, 3), round(t + dur, 3)
        t += dur + trailing_pause(w["text"])
        last_of_seg = w["i"] + 1 == len(words) or words[w["i"] + 1]["seg"] != w["seg"]
        if last_of_seg:
            t += PARAGRAPH_EXTRA
    return t


def spread(words, start, end):
    """Distribute words of one paragraph inside [start, end] by syllables + punctuation."""
    weights = [max(0.16, spoken_syllables(w["text"]) / PACE_SYLLABLES_PER_SEC) for w in words]
    gaps = [trailing_pause(w["text"]) for w in words]
    gaps[-1] = 0.0
    total = sum(weights) + sum(gaps)
    scale = (end - start) / total if total > 0 else 1.0
    t = start
    for w, d, g in zip(words, weights, gaps):
        w["start"], w["end"] = round(t, 3), round(t + d * scale, 3)
        t += (d + g) * scale


def from_words_file(words, path: Path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        data = data.get("words") or data.get("segments") or []
    tx = [d for d in data if d.get("type", "word") == "word" and str(d.get("text", "")).strip()]
    tx_norm = [norm(d["text"]) for d in tx]
    sc_norm = [w["norm"] for w in words]
    sm = difflib.SequenceMatcher(a=sc_norm, b=tx_norm, autojunk=False)
    matched = {}
    for a, b, size in sm.get_matching_blocks():
        for k in range(size):
            matched[a + k] = tx[b + k]
    if len(matched) < 0.5 * len(words):
        sys.exit(f"Only {len(matched)}/{len(words)} script words found in the transcript - is it the right file?")
    for i, w in enumerate(words):
        if i in matched:
            w["start"], w["end"] = float(matched[i]["start"]), float(matched[i]["end"])
    # interpolate unmatched words between matched neighbours
    known = [i for i, w in enumerate(words) if "start" in w]
    for i, w in enumerate(words):
        if "start" in w:
            continue
        prev = max([k for k in known if k < i], default=None)
        nxt = min([k for k in known if k > i], default=None)
        t0 = words[prev]["end"] if prev is not None else 0.0
        t1 = words[nxt]["start"] if nxt is not None else t0 + 0.35 * (i - (prev or 0))
        span = (nxt - prev) if (prev is not None and nxt is not None) else 1
        frac = (i - prev) / span if prev is not None and nxt is not None else 0.5
        w["start"] = round(t0 + (t1 - t0) * frac, 3)
        w["end"] = round(w["start"] + 0.25, 3)
    return max(w["end"] for w in words)


def audio_duration(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())


def from_audio(segments, words, path: Path):
    dur = audio_duration(path)
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "silencedetect=noise=-35dB:d=0.25",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    silences = list(zip(starts, ends + [dur] * (len(starts) - len(ends))))
    speech_start = silences[0][1] if silences and silences[0][0] < 0.05 else 0.0
    speech_end = silences[-1][0] if silences and silences[-1][1] >= dur - 0.05 else dur
    inner = [s for s in silences if s[0] > speech_start + 0.1 and s[1] < speech_end - 0.1]
    need = len(segments) - 1
    if len(inner) < need:
        sys.exit(f"Found {len(inner)} pauses but need {need} paragraph breaks: record a short pause between paragraphs.")
    breaks = sorted(sorted(inner, key=lambda s: s[1] - s[0], reverse=True)[:need])
    bounds = [speech_start] + [b for s in breaks for b in s] + [speech_end]
    for si in range(len(segments)):
        seg_words = [w for w in words if w["seg"] == si]
        spread(seg_words, bounds[2 * si], bounds[2 * si + 1])
    return dur


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("episode", type=Path)
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--words", type=Path, help="word timestamps JSON of the real voice-over")
    g.add_argument("--audio", type=Path, help="voice-over audio (paragraph sync on pauses)")
    ap.add_argument("--voice", type=Path, help="voice-over audio to mix (defaults to --audio)")
    args = ap.parse_args()

    segments, words = parse_script(args.episode / "script.txt")
    if args.words:
        end, source = from_words_file(words, args.words), "words"
    elif args.audio:
        end, source = from_audio(segments, words, args.audio), "audio"
    else:
        end, source = estimate(segments, words), "estimate"

    for s in segments:
        sw = [w for w in words if w["seg"] == s["i"]]
        s["start"], s["end"] = sw[0]["start"], sw[-1]["end"]
    voice = args.voice or args.audio
    last_word = max(w["end"] for w in words)
    duration = max(last_word + OUTRO_HOLD, (audio_duration(voice) + 0.6) if voice else 0, end)
    out = {
        "source": source,
        "voice": str(voice.resolve()) if voice else None,
        "duration": round(duration, 3),
        "segments": segments,
        "words": words,
    }
    dest = args.episode / "timing.json"
    dest.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{dest}: {len(segments)} paragraphs, {len(words)} words, source={source}, duration={duration:.1f}s")


if __name__ == "__main__":
    main()
