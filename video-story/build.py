#!/usr/bin/env python3
"""Monte une vidéo « story » verticale à la TikTok à partir de story.json.

Pour chaque plan :
  images/<id>.png|jpg|webp  image (une image de remplacement est générée si elle manque)
  audio/<id>.mp3|wav        voix off du plan (facultatif ; fixe la durée du plan)
Facultatif :
  audio/narration.mp3       une seule piste de voix pour toute la vidéo (les durées des plans sont mises à l'échelle pour s'y caler)
  audio/music.mp3           musique de fond, mixée à bas volume

Usage : python3 build.py [--story story.json] [--out out/video.mp4]
"""
import argparse, json, re, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FONT_NAME = "Inter ExtraBold"
HIGHLIGHT = "&H3B30FF&"   # ASS BGR -> rouge #FF303B
PALETTE = [(58, 28, 92), (92, 44, 120), (30, 34, 80), (120, 70, 40), (70, 40, 110)]


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"Commande échouée : {' '.join(map(str, cmd))}\n{r.stderr[-2000:]}")
    return r.stdout


def duration_of(path):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                      "-of", "csv=p=0", str(path)]).strip())


def find(folder, stem, exts):
    for e in exts:
        p = ROOT / folder / f"{stem}.{e}"
        if p.exists():
            return p
    return None


def placeholder(shot, idx, W, H, dest):
    from PIL import Image, ImageDraw, ImageFont
    c1, c2 = PALETTE[idx % len(PALETTE)], PALETTE[(idx + 2) % len(PALETTE)]
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(c1, c2)))
    font = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 44)
    words, lines, cur = shot["prompt"].split(), [], ""
    for w in words:
        if len(cur) + len(w) > 34:
            lines.append(cur); cur = w
        else:
            cur = f"{cur} {w}".strip()
    lines.append(cur)
    d.text((80, 300), f"PLAN {shot['id']}", font=ImageFont.truetype(
        "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", 90), fill=(255, 255, 255))
    for i, l in enumerate(lines):
        d.text((80, 450 + i * 60), l, font=font, fill=(230, 220, 255))
    img.save(dest)
    return dest


def chunks(text, max_words=4):
    """Découpe la narration en blocs courts ; coupe aussi après la ponctuation."""
    words, out, cur = text.split(), [], []
    for w in words:
        cur.append(w)
        if len(cur) >= max_words or re.search(r"[.,:;!?…]$", w.strip("*")):
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return out


def ass_time(t):
    h, rem = divmod(t, 3600); m, s = divmod(rem, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def ass_chunk(words):
    toks = []
    for w in words:
        w = w.upper().replace("{", "(").replace("}", ")")
        m = re.match(r"^(\W*)\*(.+?)\*(\W*)$", w)
        toks.append(f"{m.group(1)}{{\\c{HIGHLIGHT}}}{m.group(2)}{{\\c&HFFFFFF&}}{m.group(3)}" if m
                    else w.replace("*", ""))
    if len(toks) > 2:
        half = (len(toks) + 1) // 2
        return " ".join(toks[:half]) + "\\N" + " ".join(toks[half:])
    return " ".join(toks)


def build_ass(shots, starts, W, H, dest):
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{FONT_NAME},78,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,-1,0,0,0,100,100,1,0,1,6,3,2,80,80,{int(H * 0.27)},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    for shot, start in zip(shots, starts):
        parts = chunks(shot["text"])
        weights = [sum(len(w) for w in p) + 2 for p in parts]
        total, t = sum(weights), start + 0.1
        span = shot["_dur"] - 0.2
        for p, wgt in zip(parts, weights):
            d = span * wgt / total
            pop = r"{\fscx70\fscy70\t(0,120,\fscx104\fscy104)\t(120,200,\fscx100\fscy100)}"
            lines.append(f"Dialogue: 0,{ass_time(t)},{ass_time(t + d)},Cap,,0,0,0,,{pop}{ass_chunk(p)}")
            t += d
    dest.write_text(head + "\n".join(lines) + "\n", encoding="utf-8")


def render_clip(img, dur, idx, W, H, fps, dest):
    n = max(1, round(dur * fps))
    zoom = f"1+0.10*on/{n}" if idx % 2 == 0 else f"1.10-0.10*on/{n}"
    vf = (f"scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},"
          f"zoompan=z='{zoom}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={fps},"
          f"format=yuv420p")
    run(["ffmpeg", "-y", "-v", "error", "-i", str(img), "-vf", vf, "-frames:v", str(n),
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", str(dest)])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--story", default=str(ROOT / "story.json"))
    ap.add_argument("--out", default=str(ROOT / "out" / "video.mp4"))
    a = ap.parse_args()

    story = json.loads(Path(a.story).read_text(encoding="utf-8"))
    W, H, fps = story["format"]["width"], story["format"]["height"], story["format"]["fps"]
    shots = story["shots"]
    work = ROOT / "out" / "work"
    shutil.rmtree(work, ignore_errors=True); work.mkdir(parents=True)

    # Durées : audio par plan > piste de narration globale > valeurs de story.json
    per_shot_audio = [find("audio", s["id"], ["mp3", "wav", "m4a"]) for s in shots]
    narration = find("audio", "narration", ["mp3", "wav", "m4a"])
    for s, au in zip(shots, per_shot_audio):
        s["_dur"] = duration_of(au) + 0.25 if au else float(s.get("duration", 3.5))
    if narration and not any(per_shot_audio):
        k = duration_of(narration) / sum(s["_dur"] for s in shots)
        for s in shots:
            s["_dur"] *= k
    shots[-1]["_dur"] += 1.0   # laisse le dernier plan respirer avant la fin

    starts, t = [], 0.0
    for s in shots:
        starts.append(t); t += s["_dur"]
    total = t

    concat = work / "list.txt"
    with concat.open("w") as f:
        for i, s in enumerate(shots):
            img = find("images", s["id"], ["png", "jpg", "jpeg", "webp"]) \
                or placeholder(s, i, W, H, work / f"ph_{s['id']}.png")
            clip = work / f"clip_{s['id']}.mp4"
            print(f"  plan {s['id']}  {s['_dur']:.2f}s  {img.name}")
            render_clip(img, s["_dur"], i, W, H, fps, clip)
            f.write(f"file '{clip}'\n")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat),
         "-c", "copy", str(work / "visual.mp4")])

    # Piste audio
    voice = work / "voice.wav"
    if narration and not any(per_shot_audio):
        run(["ffmpeg", "-y", "-v", "error", "-i", str(narration), "-ar", "44100", "-ac", "2", str(voice)])
    elif any(per_shot_audio):
        inputs, filt = [], []
        for i, (s, au) in enumerate(zip(shots, per_shot_audio)):
            if au:
                inputs += ["-i", str(au)]
                ms = int(starts[i] * 1000)
                filt.append(f"[{len(inputs)//2 - 1}:a]aresample=44100,adelay={ms}|{ms}[a{i}]")
        labels = "".join(f"[a{i}]" for i, au in enumerate(per_shot_audio) if au)
        filt.append(f"{labels}amix=inputs={len(filt)}:normalize=0[out]")
        run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(filt),
             "-map", "[out]", "-ac", "2", str(voice)])
    else:
        run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
             "-t", f"{total:.3f}", str(voice)])

    music = find("audio", "music", ["mp3", "wav", "m4a"])
    audio = voice
    if music:
        audio = work / "mix.wav"
        run(["ffmpeg", "-y", "-v", "error", "-i", str(voice), "-stream_loop", "-1", "-i", str(music),
             "-filter_complex", "[1:a]volume=0.18[m];[0:a][m]amix=inputs=2:duration=first:normalize=0[o]",
             "-map", "[o]", "-t", f"{total:.3f}", str(audio)])

    ass = work / "captions.ass"
    build_ass(shots, starts, W, H, ass)
    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    run(["ffmpeg", "-y", "-v", "error", "-i", str(work / "visual.mp4"), "-i", str(audio),
         "-vf", f"ass={ass}", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
         "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium",
         "-crf", "20", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", "-movflags", "+faststart",
         str(out)])
    print(f"OK -> {out}  ({total:.1f}s)")


if __name__ == "__main__":
    main()
