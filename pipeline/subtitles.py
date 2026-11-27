"""Export synchronized subtitles (SRT + ASS-free plain JSON) from the word timings.
Burned-in captions are drawn by the renderer with the same chunking, so files and video match.

  python -m pipeline.subtitles <prod>   # -> subtitles/<id>.srt and <prod>/captions.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from pipeline.render import Words, caption_chunks

ROOT = Path(__file__).resolve().parent.parent


def ts(t: float) -> str:
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def export(prod: Path) -> Path:
    sb = json.loads((prod / "storyboard.json").read_text())
    cap = sb.get("captions", {})
    words = Words(json.loads((prod / "words.json").read_text())["words"])
    chunks = caption_chunks(words, cap.get("max_words", 3), cap.get("max_chars", 20))
    lines = []
    for i, c in enumerate(chunks, 1):
        lines += [str(i), f"{ts(c['s'])} --> {ts(c['e'])}", c["text"].replace(" ", " "), ""]
    out = ROOT / "subtitles" / f"{prod.name}.srt"
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")
    (prod / "captions.json").write_text(json.dumps(chunks, ensure_ascii=False, indent=0))
    return out


if __name__ == "__main__":
    print(export(Path(sys.argv[1])))
