"""Automatic quality control of a finished render.

  python -m pipeline.qc <prod>     # -> renders/<id>_qc.md, renders/<id>_qc.json, renders/<id>_contact.png

Checks: container/codec/resolution/fps/audio format, duration vs narration, black frames,
frozen stretches, loudness (I, TP), voice presence, A/V sync (cross-correlation of the final
mix against the single voice take), caption timing sanity, text/elements inside the TikTok
safe area, scene-length rhythm, library assets present, contact sheet for visual review.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from pipeline import render as R

ROOT = Path(__file__).resolve().parent.parent


def probe(path: Path) -> dict:
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)])
    return json.loads(out)


def pcm(path: Path, sr=16000) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768


def run(prod: Path) -> dict:
    vid = ROOT / "renders" / f"{prod.name}.mp4"
    rep: dict = {"file": str(vid.relative_to(ROOT)), "checks": [], "warnings": [], "errors": []}

    def ok(name, cond, detail, level="error"):
        rep["checks"].append({"check": name, "pass": bool(cond), "detail": detail})
        if not cond:
            rep["errors" if level == "error" else "warnings"].append(f"{name}: {detail}")

    info = probe(vid)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    dur = float(info["format"]["duration"])
    fps = eval(v["r_frame_rate"])
    ok("resolution", (v["width"], v["height"]) == (1080, 1920), f"{v['width']}x{v['height']}")
    ok("video_codec", v["codec_name"] == "h264", v["codec_name"])
    ok("pixel_format", v.get("pix_fmt") == "yuv420p", v.get("pix_fmt"))
    ok("fps", abs(fps - 30) < 0.01, f"{fps:.3f}")
    ok("audio_present", a is not None, a["codec_name"] if a else "none")
    if a:
        ok("audio_codec", a["codec_name"] == "aac", f"{a['codec_name']} {a.get('sample_rate')}Hz {a.get('channels')}ch")
    voice_dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                               "csv=p=0", str(prod / "audio" / "voice.mp3")]).decode())
    ok("duration_covers_voice", dur >= voice_dur, f"video {dur:.2f}s / voice {voice_dur:.2f}s")
    ok("duration_tail", dur - voice_dur < 2.0, f"tail {dur - voice_dur:.2f}s", "warning")

    # black frames
    log = subprocess.run(["ffmpeg", "-v", "info", "-i", str(vid), "-vf", "blackdetect=d=0.1:pix_th=0.1", "-an",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    blacks = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", log)
    ok("no_black_frames", not blacks, f"{len(blacks)} black segments {blacks[:3]}")
    # frozen stretches (static picture longer than 3.5 s)
    log = subprocess.run(["ffmpeg", "-v", "info", "-i", str(vid), "-vf", "freezedetect=n=0.0008:d=3.5", "-an",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    freezes = re.findall(r"freeze_duration: ([\d.]+)", log)
    ok("no_long_static_shots", not freezes, f"{len(freezes)} frozen stretches >3.5s {freezes[:3]}", "warning")
    # loudness
    log = subprocess.run(["ffmpeg", "-v", "info", "-i", str(vid), "-af", "ebur128=peak=true", "-vn", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", log)[-1])
    TP = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", log)[-1])
    rep["loudness"] = {"integrated_lufs": I, "true_peak_dbfs": TP}
    ok("loudness_integrated", -16 <= I <= -12, f"{I} LUFS (target -14)")
    ok("true_peak", TP <= -0.5, f"{TP} dBFS (no clipping)")

    # A/V sync + voice presence: correlate final mix with the original take
    mix, voice = pcm(vid), pcm(prod / "audio" / "voice.mp3")
    n = min(len(mix), len(voice), 16000 * 20)
    seg_m, seg_v = mix[:n] - mix[:n].mean(), voice[:n] - voice[:n].mean()
    lags = range(-800, 801, 4)
    corr = [float(np.dot(seg_m[max(0, l):n + min(0, l)], seg_v[max(0, -l):n - max(0, l)])) for l in lags]
    best = list(lags)[int(np.argmax(corr))]
    rep["av_sync_lag_ms"] = best / 16
    ok("voice_sync", abs(best) <= 16 * 20, f"voice offset {best / 16:.1f} ms in final mix")
    words = json.loads((prod / "words.json").read_text())["words"]
    rms_in = np.mean([np.sqrt(np.mean(mix[int(w['s'] * 16000):int(w['e'] * 16000)] ** 2) + 1e-12) for w in words[::5]])
    ok("voice_presence", rms_in > 0.03, f"mean RMS during words {rms_in:.3f}")

    # captions timing sanity
    caps = json.loads((prod / "captions.json").read_text()) if (prod / "captions.json").exists() else []
    bad = [c for c in caps if c["e"] - c["s"] < 0.2]
    overl = sum(1 for a_, b_ in zip(caps, caps[1:]) if a_["e"] > b_["s"] + 1e-3)
    ok("captions_sync", caps and not overl and caps[-1]["e"] <= dur, f"{len(caps)} chunks, {overl} overlaps, {len(bad)} very short")

    # layout: render bboxes at the end of every scene and check safe area
    sb = json.loads((prod / "storyboard.json").read_text())
    rr = R.Renderer(prod, sb, R.Words(words), voice_dur)
    issues = []
    for sc in rr.scenes:
        t = sc["t1"] - 0.05
        for el in sc.get("elements", []):
            st = R.anim_state(el, t)
            if st is None:
                continue
            spr, ax, ay = R.element_sprite(el, t, rr.assets, rr.words)
            if spr is None:
                continue
            x, y, msc = R.position(el, t)
            w, h = spr.width * st["sx"] * msc, spr.height * st["sy"] * msc
            x0, y0 = x + st["dx"] - w * ax, y + st["dy"] - h * ay
            x1, y1 = x0 + w, y0 + h
            is_text = el.get("type") in ("text", "counter", "kinetic")
            lim = (40, 150, 1040, 1480) if is_text else (-10, 100, 1090, 1490)
            if x0 < lim[0] or y0 < lim[1] or x1 > lim[2] or y1 > lim[3]:
                issues.append(f"{sc['id']}:{el.get('type')}:{el.get('text', el.get('asset', el.get('pose', '')))} "
                              f"bbox=({x0:.0f},{y0:.0f},{x1:.0f},{y1:.0f})")
    ok("safe_area_layout", not issues, "; ".join(issues[:6]) or "all elements inside TikTok safe area", "warning")

    # rhythm
    lens = [s["t1"] - s["t0"] for s in rr.scenes]
    rep["scenes"] = {"count": len(lens), "mean_s": round(float(np.mean(lens)), 2), "max_s": round(max(lens), 2)}
    ok("rhythm", max(lens) <= 4.5, f"{len(lens)} scenes, mean {np.mean(lens):.2f}s, max {max(lens):.2f}s", "warning")

    # assets present
    missing = []
    for sc in sb["scenes"]:
        for el in sc.get("elements", []):
            if el.get("type", "image") == "image" and not (ROOT / "assets" / "library" / f"{el['asset']}.png").exists():
                missing.append(el["asset"])
    ok("assets_present", not missing, f"missing {missing}" if missing else "all assets in library")

    # contact sheet (every 2 s)
    sheet = ROOT / "renders" / f"{prod.name}_contact.png"
    times = np.arange(0.5, dur, 2.0)
    thumbs = []
    for t in times:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(vid), "-frames:v", "1",
                              "-vf", "scale=216:384", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        if len(raw) == 216 * 384 * 3:
            thumbs.append((t, Image.frombytes("RGB", (216, 384), raw)))
    cols = 8
    rows = (len(thumbs) + cols - 1) // cols
    im = Image.new("RGB", (cols * 220, rows * 400), (60, 60, 60))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(str(ROOT / "fonts" / "Poppins-SemiBold.ttf"), 16)
    for i, (t, th) in enumerate(thumbs):
        x, y = (i % cols) * 220 + 2, (i // cols) * 400 + 2
        im.paste(th, (x, y))
        d.text((x + 4, y + 386 - 18), f"{t:5.1f}s", fill=(255, 60, 60), font=f)
    im.save(sheet)
    rep["contact_sheet"] = str(sheet.relative_to(ROOT))
    rep["duration_s"] = round(dur, 2)
    rep["status"] = "PASS" if not rep["errors"] else "FAIL"

    (ROOT / "renders" / f"{prod.name}_qc.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False))
    md = [f"# QC — {prod.name}", "", f"**Status : {rep['status']}** — durée {dur:.2f}s", ""]
    md += ["| Check | Résultat | Détail |", "|---|---|---|"]
    md += [f"| {c['check']} | {'✅' if c['pass'] else '⚠️/❌'} | {c['detail']} |" for c in rep["checks"]]
    md += ["", f"Planche contact : `{rep['contact_sheet']}`"]
    (ROOT / "renders" / f"{prod.name}_qc.md").write_text("\n".join(md))
    return rep


if __name__ == "__main__":
    r = run(Path(sys.argv[1]))
    print(json.dumps({k: r[k] for k in ("status", "errors", "warnings", "loudness", "av_sync_lag_ms", "scenes")},
                     indent=1, ensure_ascii=False))
