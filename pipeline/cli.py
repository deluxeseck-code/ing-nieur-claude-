"""Main entry point of the production machine.

  python -m pipeline.cli status                       # environment + library + history overview
  python -m pipeline.cli topics                       # ranked editorial candidates
  python -m pipeline.cli new <slug>                   # create productions/<date>_<slug>/ skeleton
  python -m pipeline.cli words <prod> <scribe_words_url>   # word timings from the single voice take
  python -m pipeline.cli plan <prod>                  # assets/poses missing for the storyboard
  python -m pipeline.cli finish <prod>                # render -> subtitles -> sound design -> export -> QC
  python -m pipeline.cli preview <prod> t1 t2 ...     # still frames for quick visual checks

The creative and generative steps (topic research, script, the ONE ElevenLabs voice take,
Scribe alignment, image generation) are driven by Claude Code through the ElevenLabs MCP
connector: see .claude/skills/produire-video/SKILL.md (slash command /produire-video).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def finish(prod: Path) -> None:
    from pipeline import assets, audio, qc, render, subtitles
    t0 = time.time()
    need = assets.needed(prod)
    have = {p.stem for p in (ROOT / "assets" / "library").glob("*.png")}
    if need - have:
        raise SystemExit(f"missing assets: {sorted(need - have)} (run plan, generate, ingest)")
    take = json.loads((prod / "audio" / "take.json").read_text())
    assert take.get("takes") == 1, "rule violated: exactly one voice take per video"
    print("[1/5] render video ...", flush=True)
    render.render(prod, workers=os.cpu_count() or 4)
    print(f"      done in {time.time() - t0:.0f}s")
    print("[2/5] subtitles ...", subtitles.export(prod))
    print("[3/5] sound design mix ...", audio.mix(prod))
    print("[4/5] export ...", out := audio.mux(prod))
    print("[5/5] quality control ...")
    rep = qc.run(prod)
    print(json.dumps({k: rep[k] for k in ("status", "errors", "warnings", "loudness", "av_sync_lag_ms", "scenes")},
                     indent=1, ensure_ascii=False))
    print(f"FINAL: {out}  ({time.time() - t0:.0f}s total)")


def new(slug: str) -> Path:
    p = ROOT / "productions" / f"{date.today().isoformat()}_{slug}"
    (p / "audio").mkdir(parents=True, exist_ok=True)
    tpl = ROOT / "storyboards" / "build_storyboard_template.py"
    if tpl.exists() and not (p / "build_storyboard.py").exists():
        (p / "build_storyboard.py").write_text(tpl.read_text())
    print(p)
    return p


def status() -> None:
    lib = sorted(p.stem for p in (ROOT / "assets" / "library").glob("*.png"))
    poses = sorted(p.stem for p in (ROOT / "character" / "poses").glob("*.png"))
    hist = json.loads((ROOT / "productions" / "history.json").read_text()) if (ROOT / "productions" / "history.json").exists() else []
    print(f"poses Malo ({len(poses)}): {', '.join(poses)}")
    for d in sorted((ROOT / "character").iterdir()):
        if d.is_dir() and (d / "poses.json").exists():
            print(f"secondary {d.name}: {', '.join(sorted(p.stem for p in (d / 'poses').glob('*.png')))}")
    print(f"library ({len(lib)}): {', '.join(lib)}")
    print(f"sfx: {', '.join(sorted(p.stem for p in (ROOT / 'assets' / 'sfx').glob('*.mp3')))}")
    print(f"productions done: {len(hist)} -> {[h['slug'] for h in hist]}")
    for tool in ("ffmpeg", "ffprobe"):
        print(f"{tool}: {'ok' if subprocess.run(['which', tool], capture_output=True).returncode == 0 else 'MISSING'}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "finish":
        finish(Path(args[0]))
    elif cmd == "new":
        new(args[0])
    elif cmd == "status":
        status()
    elif cmd == "topics":
        subprocess.run([sys.executable, "-m", "pipeline.topics", "rank"])
    elif cmd == "words":
        subprocess.run([sys.executable, "-m", "pipeline.words", "fetch", *args], check=True)
        subprocess.run([sys.executable, "-m", "pipeline.words", "show", args[0]])
    elif cmd == "plan":
        subprocess.run([sys.executable, "-m", "pipeline.assets", "plan", *args])
    elif cmd == "preview":
        subprocess.run([sys.executable, "-m", "pipeline.render", args[0], "--still", *args[1:]])
    else:
        raise SystemExit(__doc__)
