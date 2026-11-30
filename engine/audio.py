#!/usr/bin/env python3
"""Original soundtrack for an episode: a minimal, cinematic score and subtle sound design,
synthesized from scratch (no samples, no loops from anywhere: royalty-free by construction),
then mixed with the voice-over when there is one (music ducked under the voice),
loudness-normalized to -14 LUFS.

Usage: python3 engine/audio.py episodes/mj-vs-lebron [--out output/x_audio.wav]
Needs episodes/<ep>/cues.json (written by engine/render.js) and timing.json.
"""
import argparse
import json
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np

SR = 44100
BPM = 92
STEP = 60 / BPM / 4            # one 16th note
BAR = STEP * 16
RNG = np.random.default_rng(2323)


# ------------------------------------------------------------------ dsp helpers
def midi_hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def secs(n):
    return np.arange(n) / SR


def fft_filter(x, lo=None, hi=None):
    """Zero-phase band filter (4th-order-like magnitude response) via FFT."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    H = np.ones_like(f)
    if hi:
        H /= np.sqrt(1 + (f / hi) ** 4)
    if lo:
        H /= np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** 4)
    return np.fft.irfft(X * H, n=len(x))


def pan(sig, p):
    a = (p + 1) * np.pi / 4
    return np.stack([sig * np.cos(a), sig * np.sin(a)])


def place(buf, sig, t, gain=1.0):
    i = int(round(t * SR))
    if sig.ndim == 1:
        sig = pan(sig, 0.0)
    if i < 0:
        sig, i = sig[:, -i:], 0
    if i >= buf.shape[1]:
        return
    n = min(sig.shape[1], buf.shape[1] - i)
    buf[:, i:i + n] += gain * sig[:, :n]


def space(x, wet=0.3):
    """Soft stereo hall: a cloud of decaying reflections (no external IR)."""
    out = x.copy()
    rng = np.random.default_rng(7)
    for k in range(14):
        d = 0.03 + 0.045 * k + rng.random() * 0.02
        g = wet * 0.82 ** k
        n = int(d * SR)
        src = x[(k % 2)] if k % 3 else x[1 - (k % 2)]
        out[k % 2, n:] += g * src[:-n]
    return out


TABLE_N = 4096
_ph = np.arange(TABLE_N) / TABLE_N * 2 * np.pi
SOFT_SAW = sum(np.sin(k * _ph) / k ** 1.5 for k in range(1, 14))
SOFT_SAW /= np.abs(SOFT_SAW).max()


def wt_osc(freq, n, phase=0.0):
    ph = (phase + np.arange(n) * (freq / SR)) % 1.0
    idx = ph * TABLE_N
    i0 = idx.astype(np.int64)
    fr = idx - i0
    return SOFT_SAW[i0 % TABLE_N] * (1 - fr) + SOFT_SAW[(i0 + 1) % TABLE_N] * fr


# ------------------------------------------------------------------ instruments
def felt_piano(freq, length=1.6, vel=1.0):
    """Soft, warm piano-like tone: a few partials with their own decays and a gentle attack."""
    t = secs(int(length * SR))
    att = np.minimum(1, t / 0.006)
    x = np.zeros(len(t))
    for k, (amp, dec) in enumerate(((1.0, 1.1), (0.42, 0.6), (0.16, 0.35), (0.07, 0.22)), start=1):
        x += amp * np.sin(2 * np.pi * freq * k * (1 + 0.0004 * k * k) * t) * np.exp(-t / dec)
    x *= att * vel
    return x * np.clip((length - t) / 0.08, 0, 1)


def soft_kick():
    t = secs(int(0.5 * SR))
    f = 42 + 38 * np.exp(-t / 0.05)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.32) * np.minimum(1, t / 0.004)


SHAKER = fft_filter(RNG.standard_normal(int(0.2 * SR)), lo=6000, hi=12000)
SHAKER /= np.abs(SHAKER).max()


def shaker():
    t = secs(len(SHAKER))
    return SHAKER * np.minimum(1, t / 0.008) * np.exp(-t / 0.035)


def sub(freq, length):
    t = secs(int(length * SR))
    env = np.minimum(1, t / 0.25) * np.clip((length - t) / 0.4, 0, 1)
    return (np.sin(2 * np.pi * freq * t) + 0.25 * np.sin(4 * np.pi * freq * t)) * env


def pad_chord(notes, length, attack=0.9, release=1.2):
    n = int((length + release) * SR)
    t = secs(n)
    env = np.minimum(1, t / attack) * np.clip((length + release - t) / release, 0, 1)
    left = np.zeros(n)
    right = np.zeros(n)
    for m in notes:
        f = midi_hz(m)
        left += wt_osc(f * 2 ** (-5 / 1200), n, RNG.random())
        right += wt_osc(f * 2 ** (5 / 1200), n, RNG.random())
    return np.stack([left, right]) * env / len(notes)


# ------------------------------------------------------------------ score
# Am9 - Fmaj7 - Cmaj7 - Em7, voice-led, with a sub bass under each bar
CHORDS = [[60, 64, 67, 71], [57, 60, 64, 67], [55, 59, 64, 67], [55, 59, 62, 64]]
BASS = [45, 41, 48, 40]
ARP = [0, 2, 1, 3, 2, 1, 3, 2]        # eighth notes


def make_music(dur, t_race, t_verdict, t_question):
    n = int((dur + 1.5) * SR)
    pad_bus = np.zeros((2, n))
    keys = np.zeros((2, n))
    pulse = np.zeros((2, n))
    low = np.zeros((2, n))
    kick = soft_kick()
    grid0 = t_race - np.ceil(t_race / BAR) * BAR          # a bar starts exactly where the chart starts
    for s in range(int((dur - grid0) / STEP) + 1):
        ts = grid0 + s * STEP
        if ts >= dur:
            break
        bar, step = divmod(s, 16)
        ci = bar % 4
        sec = 'intro' if ts < t_race else 'race' if ts < t_verdict else 'verdict' if ts < t_question else 'question'
        chord = CHORDS[0] if sec == 'question' else CHORDS[ci]
        if step == 0 and ts + BAR > 0:
            place(pad_bus, pad_chord(chord, BAR), ts)
            place(low, pan(sub(midi_hz(45 if sec == 'question' else BASS[ci]), BAR + 0.3), 0), ts, 0.9)
        if step % 2 == 0:                                 # eighth-note felt piano
            idx = ARP[(step // 2) % 8]
            play = sec == 'race' or (sec == 'intro' and step % 4 == 0) or (sec == 'verdict' and step % 4 == 0) \
                or (sec == 'question' and step in (0, 6))
            if play:
                note = chord[idx % len(chord)] + 12
                vel = (0.9 if step % 8 == 0 else 0.6) * (0.8 if sec != 'race' else 1.0)
                p = -0.3 if (step // 2) % 2 else 0.3
                place(keys, pan(felt_piano(midi_hz(note), 1.6, vel), p), ts)
        if sec == 'race':
            if step in (0, 8):
                place(pulse, kick, ts, 0.45 if step == 0 else 0.32)
            if step % 2 == 1 or step % 4 == 2:
                place(pulse, pan(shaker(), 0.35), ts, 0.10 if step % 4 == 2 else 0.06)
    t = secs(n)
    pad = np.stack([fft_filter(ch, lo=140, hi=1300) for ch in pad_bus])
    keys = np.stack([fft_filter(ch, hi=3800) for ch in keys])
    swell = np.clip((t - (t_race - 1.5)) / 1.5, 0, 1)        # pad opens as the chart starts
    pad_gain = 0.55 + 0.45 * swell
    low = np.stack([fft_filter(ch, lo=38) for ch in low])
    music = 0.42 * pad * pad_gain + 0.6 * keys + 0.6 * pulse + 0.3 * low
    music = space(music, 0.32)
    fade = np.clip((dur + 1.0 - t) / 2.2, 0, 1)
    return (music * fade)[:, :int(dur * SR)]


# ------------------------------------------------------------------ sound design (subtle)
def air(length, lo=1500, hi=9000):
    t = secs(int(length * SR))
    x = fft_filter(RNG.standard_normal(len(t)), lo=lo, hi=hi)
    return x / (np.abs(x).max() + 1e-9), t


def whoosh(length=0.8):
    x, t = air(length, 600, 7000)
    u = t / length
    env = np.sin(np.pi * u) ** 2.2
    return np.stack([x * env * (1 - 0.5 * u), x * env * (0.5 + 0.5 * u)]) * 0.5


def swell(length=1.6):
    x, t = air(length, 300, 5000)
    u = t / length
    return pan(x * u ** 2 * np.exp(-((u - 0.85) / 0.25) ** 2) * 0.6, 0)


def soft_hit():
    t = secs(int(1.2 * SR))
    f = 48 + 30 * np.exp(-t / 0.06)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.45) * np.minimum(1, t / 0.006)
    x, _ = air(1.2, 2000, 9000)
    return pan(body * 0.9 + x * np.exp(-t / 0.15) * 0.12, 0)


def tick():
    x, t = air(0.04, 3000, 12000)
    return x * np.exp(-t / 0.005) * 0.4


def chime():
    t = secs(int(1.6 * SR))
    out = np.zeros(len(t))
    for ratio, dec, a in ((1, 1.1, 1.0), (2.0, 0.6, 0.35), (3.01, 0.35, 0.15)):
        out += a * np.sin(2 * np.pi * 987.77 * ratio * t) * np.exp(-t / dec)   # B5, in key
    return out * np.minimum(1, t / 0.004) * 0.22


def make_sfx(dur, cues):
    buf = np.zeros((2, int((dur + 2) * SR)))
    for c in cues:
        t, kind = c['t'], c['type']
        if kind == 'swell':
            place(buf, swell(), t, 0.5)
        elif kind == 'soft_hit':
            place(buf, soft_hit(), t - 0.01, 0.75)
        elif kind == 'whoosh':
            place(buf, whoosh(), t - 0.4, 0.55)
        elif kind == 'tick':
            place(buf, pan(tick(), 0.15), t, 0.45)
        elif kind == 'chime':
            place(buf, pan(chime(), 0.2), t, 0.6)
    return space(buf, 0.25)[:, :int(dur * SR)]


# ------------------------------------------------------------------ io + mix
def write_wav(path, x):
    x = np.clip(x / max(1.0, np.abs(x).max() / 0.98), -1, 1)
    pcm = (x.T * 32767).astype('<i2')
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('episode', type=Path)
    ap.add_argument('--out', type=Path)
    args = ap.parse_args()
    ep = args.episode
    cues = json.loads((ep / 'cues.json').read_text())
    timing = json.loads((ep / 'timing.json').read_text())
    dur = cues['duration']
    root = Path(__file__).resolve().parent.parent
    out = args.out or root / 'output' / f'{ep.resolve().name}_audio.wav'
    out.parent.mkdir(parents=True, exist_ok=True)

    music = make_music(dur, cues['tRace'], cues['tVerdict'], cues['tQuestion'])
    sfx = make_sfx(dur, cues['cues'])
    voice = timing.get('voice')
    with tempfile.TemporaryDirectory() as tmp:
        mpath, spath = Path(tmp) / 'music.wav', Path(tmp) / 'sfx.wav'
        peak = max(np.abs(music).max(), np.abs(sfx).max(), 1e-9)
        write_wav(mpath, music / peak * 0.9)
        write_wav(spath, sfx / peak * 0.9)
        cmd = ['ffmpeg', '-y', '-v', 'error', '-i', str(mpath), '-i', str(spath)]
        if voice:
            cmd += ['-i', voice]
            graph = ('[2:a]aresample=44100,aformat=channel_layouts=stereo,apad,asplit=2[v][vsc];'
                     '[0:a]volume=0.6[m];'
                     '[m][vsc]sidechaincompress=threshold=0.02:ratio=8:attack=20:release=400[md];'
                     '[1:a]volume=0.7[s];'
                     '[md][s][v]amix=inputs=3:normalize=0:duration=first,'
                     'loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[out]')
        else:
            graph = ('[0:a]volume=1.0[m];[1:a]volume=0.8[s];'
                     '[m][s]amix=inputs=2:normalize=0:duration=first,'
                     'loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[out]')
        cmd += ['-filter_complex', graph, '-map', '[out]', '-t', f'{dur:.3f}', '-c:a', 'pcm_s16le', str(out)]
        subprocess.run(cmd, check=True)
    print(f'wrote {out} ({dur:.1f}s, voice={"yes" if voice else "no"})')


if __name__ == '__main__':
    main()
