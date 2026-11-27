"""Sound design + final mux.

  python -m pipeline.audio <prod>      # -> build/mix.wav and renders/<id>.mp4 (needs video_silent.mp4)

Layers (the voice-over is the single ElevenLabs take, untouched except gain):
  1. voice   : audio/voice.mp3, padded to the video length
  2. music   : storyboard.music.file at gain_db, faded, side-chain ducked under the voice
  3. sfx     : every scene's "sfx" list, placed at its word timestamp, per-cue gain
Then loudness-normalised to -14 LUFS integrated / -1.5 dBTP (TikTok/Reels standard).
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from pipeline.render import Words, build_timeline, resolve_time

ROOT = Path(__file__).resolve().parent.parent
SFX_DIR = ROOT / "assets" / "sfx"
SFX_BASE_DB = -2.0   # after per-file normalisation (assets/sfx/levels.json, ~-24 LUFS)
LEVELS = json.loads((SFX_DIR / "levels.json").read_text()) if (SFX_DIR / "levels.json").exists() else {}


def probe_duration(p: Path) -> float:
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", str(p)]).decode().strip())


def cues(prod: Path) -> tuple[list[dict], float]:
    sb = json.loads((prod / "storyboard.json").read_text())
    words = Words(json.loads((prod / "words.json").read_text())["words"])
    voice_dur = probe_duration(prod / "audio" / "voice.mp3")
    scenes = build_timeline(sb, words, voice_dur)
    out = []
    for sc in scenes:
        for c in sc.get("sfx", []):
            t = resolve_time(c.get("at"), words, sc["t0"], sc["t0"])
            f = SFX_DIR / f"{c['name']}.mp3"
            if not f.exists():
                raise FileNotFoundError(f"missing sfx {f}")
            out.append({"file": str(f), "t": max(0.0, t), "gain": c.get("gain", 0.0) * 0.5 + SFX_BASE_DB + LEVELS.get(c["name"], {}).get("norm_gain_db", -8.0),
                        "name": c["name"], "scene": sc.get("id")})
    return out, scenes[-1]["t1"]


def mix(prod: Path) -> Path:
    sb = json.loads((prod / "storyboard.json").read_text())
    cue_list, total = cues(prod)
    music = sb.get("music")
    inputs = ["-i", str(prod / "audio" / "voice.mp3")]
    filters = [f"[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,apad=whole_dur={total:.3f},asplit=2[voice][vsc]"]
    mixins = ["[voice]"]
    idx = 1
    if music:
        inputs += ["-stream_loop", "-1", "-i", str(ROOT / music["file"])]
        g = music.get("gain_db", -27)
        filters.append(f"[{idx}:a]aresample=48000,atrim=0:{total:.3f},volume={g}dB,"
                       f"afade=t=in:d=0.6,afade=t=out:st={max(0, total - 1.5):.3f}:d=1.5[mus]")
        if music.get("duck", True):
            filters.append("[mus][vsc]sidechaincompress=threshold=0.02:ratio=4:attack=15:release=350:makeup=1[musd]")
            mixins.append("[musd]")
        else:
            filters.append("[vsc]anullsink")
            mixins.append("[mus]")
        idx += 1
    else:
        filters.append("[vsc]anullsink")
    for k, c in enumerate(cue_list):
        inputs += ["-i", c["file"]]
        ms = int(round(c["t"] * 1000))
        filters.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,volume={c['gain']}dB,"
                       f"adelay={ms}|{ms}[s{k}]")
        mixins.append(f"[s{k}]")
        idx += 1
    filters.append(f"{''.join(mixins)}amix=inputs={len(mixins)}:normalize=0:duration=first,"
                   f"atrim=0:{total:.3f},loudnorm=I=-14:TP=-1.5:LRA=11[out]")
    out = prod / "build" / "mix.wav"
    out.parent.mkdir(exist_ok=True)
    fc = prod / "build" / "filter_complex.txt"
    fc.write_text(";\n".join(filters))
    cmd = ["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex_script", str(fc), "-map", "[out]",
           "-ar", "48000", "-c:a", "pcm_s16le", str(out)]
    subprocess.run(cmd, check=True)
    (prod / "build" / "sfx_cues.json").write_text(json.dumps(cue_list, indent=1))
    return out


def mux(prod: Path) -> Path:
    video = prod / "video_silent.mp4"
    audio = prod / "build" / "mix.wav"
    out_dir = ROOT / "renders"
    out_dir.mkdir(exist_ok=True)
    out = out_dir / f"{prod.name}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-i", str(audio),
                    "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-ar", "48000", "-movflags", "+faststart", "-shortest", str(out)], check=True)
    return out


if __name__ == "__main__":
    prod = Path(sys.argv[1])
    print(mix(prod))
    print(mux(prod))
