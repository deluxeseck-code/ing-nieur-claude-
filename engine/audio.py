#!/usr/bin/env python3
"""Original soundtrack for an episode: music + sound effects synthesized from scratch
(no samples, no loops from anywhere: royalty-free by construction), then mixed with the
voice-over when there is one (music ducked under the voice), loudness-normalized to -14 LUFS.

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
BPM = 96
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


def room(x, wet=0.25):
    """Cheap early-reflection room: a few decaying taps, slightly different per channel."""
    out = x.copy()
    taps = [(0.023, 0.55), (0.037, 0.45), (0.053, 0.38), (0.071, 0.30), (0.097, 0.24), (0.131, 0.17), (0.173, 0.11)]
    for ch in range(out.shape[0]):
        for k, (d, g) in enumerate(taps):
            n = int((d + 0.004 * ch * (k % 2)) * SR)
            out[ch, n:] += wet * g * x[1 - ch if k % 2 else ch, :-n]
    return out


TABLE_N = 4096
_ph = np.arange(TABLE_N) / TABLE_N * 2 * np.pi
SOFT_SAW = sum(np.sin(k * _ph) / k ** 1.3 for k in range(1, 18))
SOFT_SAW /= np.abs(SOFT_SAW).max()


def wt_osc(freq, n, phase=0.0):
    ph = (phase + np.arange(n) * (freq / SR)) % 1.0
    idx = ph * TABLE_N
    i0 = idx.astype(np.int64)
    fr = idx - i0
    return SOFT_SAW[i0 % TABLE_N] * (1 - fr) + SOFT_SAW[(i0 + 1) % TABLE_N] * fr


# ------------------------------------------------------------------ instruments
def kick():
    t = secs(int(0.45 * SR))
    f = 46 + 120 * np.exp(-t / 0.042)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.26)
    click = RNG.standard_normal(len(t)) * np.exp(-t / 0.004) * 0.25
    return np.tanh(1.6 * (body + click))


_NOISE = RNG.standard_normal(int(0.8 * SR))
SNARE_NOISE = fft_filter(_NOISE, lo=900, hi=7000)
SNARE_NOISE /= np.abs(SNARE_NOISE).max()
HAT_NOISE = fft_filter(RNG.standard_normal(int(0.4 * SR)), lo=7000)
HAT_NOISE /= np.abs(HAT_NOISE).max()


def clap():
    t = secs(int(0.35 * SR))
    env = np.exp(-t / 0.12)
    for d in (0.0, 0.011, 0.022):            # three quick hand hits
        env += 0.6 * np.exp(-np.maximum(t - d, 0) / 0.006) * (t >= d)
    tone = 0.35 * np.sin(2 * np.pi * 188 * t) * np.exp(-t / 0.05)
    return SNARE_NOISE[:len(t)] * env * 0.7 + tone


def hat(open_=False):
    t = secs(int((0.25 if open_ else 0.07) * SR))
    return HAT_NOISE[:len(t)] * np.exp(-t / (0.14 if open_ else 0.022))


def pluck(freq, length=0.32):
    t = secs(int(length * SR))
    env = np.minimum(1, t / 0.003) * np.exp(-t / 0.11)
    return (np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(4 * np.pi * freq * t) + 0.12 * np.sin(6 * np.pi * freq * t)) * env


def bass(freq, length):
    t = secs(int(length * SR))
    env = np.minimum(1, t / 0.006) * (0.75 + 0.25 * np.exp(-t / 0.09))
    env *= np.minimum(1, (length - t) / 0.03)
    x = np.sin(2 * np.pi * freq * t) + 0.45 * np.sin(4 * np.pi * freq * t)
    return np.tanh(1.7 * x * env)


def pad_chord(notes, length, attack=0.35, release=0.6):
    n = int((length + release) * SR)
    t = secs(n)
    env = np.minimum(1, t / attack) * np.clip((length + release - t) / release, 0, 1)
    left = np.zeros(n)
    right = np.zeros(n)
    for m in notes:
        f = midi_hz(m)
        left += wt_osc(f * 2 ** (-7 / 1200), n, RNG.random())
        right += wt_osc(f * 2 ** (7 / 1200), n, RNG.random())
    return np.stack([left, right]) * env / len(notes)


# ------------------------------------------------------------------ music
CHORDS = [[57, 60, 64], [57, 60, 65], [55, 60, 64], [55, 59, 62]]     # Am  F  C  G (voice-led)
BASS = [45, 41, 48, 43]
ARP = [0, 2, 1, 3, 2, 1, 3, 2, 0, 2, 1, 3, 2, 3, 1, 2]
KICK = {0, 7, 8, 14}
CLAP = {4, 12}


def make_music(dur, t_race, t_verdict, t_question):
    n = int((dur + 1.0) * SR)
    pad_bus = np.zeros((2, n))
    arp_bus = np.zeros((2, n))
    drum_bus = np.zeros((2, n))
    bass_bus = np.zeros((2, n))
    k, c = kick(), clap()
    h_closed, h_open = hat(), hat(True)
    grid0 = t_race - np.ceil(t_race / BAR) * BAR      # a bar starts exactly on the "drop"
    n_steps = int((dur - grid0) / STEP) + 1
    for s in range(n_steps):
        ts = grid0 + s * STEP
        if ts >= dur:
            break
        bar, step = divmod(s, 16)
        ci = bar % 4
        sec = 'intro' if ts < t_race else 'race' if ts < t_verdict else 'verdict' if ts < t_question else 'question'
        if step == 0 and ts + BAR > 0:
            notes = CHORDS[0] if sec == 'question' else CHORDS[ci]
            place(pad_bus, pad_chord(notes, BAR), ts)
        # arpeggio (one octave up), sparse in the intro, full in the race
        if sec != 'question' and (sec == 'race' or step % 2 == 0):
            tones = CHORDS[ci] + [CHORDS[ci][0] + 12]
            f = midi_hz(tones[ARP[step]] + 12)
            g = 0.55 if sec == 'race' else 0.4
            sig = pluck(f)
            p = -0.35 if step % 2 else 0.35
            place(arp_bus, pan(sig, p), ts, g)
            place(arp_bus, pan(sig, -p), ts + 3 * STEP, g * 0.32)           # dotted-8th echo
            place(arp_bus, pan(sig, p), ts + 6 * STEP, g * 0.12)
        if sec == 'race':
            if step in KICK:
                place(drum_bus, k, ts, 0.95)
            if step in CLAP:
                place(drum_bus, pan(c, 0.05), ts, 0.55)
            if step % 2 == 0:
                place(drum_bus, pan(h_open if step == 6 else h_closed, 0.25), ts, 0.22 if step % 4 else 0.16)
            elif bar % 4 == 3 and step >= 13:
                place(drum_bus, pan(h_closed, 0.25), ts, 0.12)                # little 16th roll
            if step in (0, 7, 8, 14):
                length = {0: 6, 7: 1, 8: 5, 14: 2}[step] * STEP
                note = BASS[ci] + (7 if step == 14 else 0)
                place(bass_bus, bass(midi_hz(note), length), ts, 0.5)
        elif sec == 'verdict':
            if step == 0:
                place(drum_bus, k, ts, 0.7)
                place(bass_bus, bass(midi_hz(BASS[ci]), 12 * STEP), ts, 0.45)
        elif sec == 'question':
            if step in (0, 3):                                             # heartbeat
                place(drum_bus, k, ts, 0.85 if step == 0 else 0.55)
            if step == 0:
                place(bass_bus, bass(midi_hz(45), 14 * STEP), ts, 0.45)
    # filter the pad: dark in the intro, opening up for the race
    dark = np.stack([fft_filter(ch, lo=170, hi=650) for ch in pad_bus])
    bright = np.stack([fft_filter(ch, lo=170, hi=2400) for ch in pad_bus])
    t = secs(n)
    w = np.clip((t - (t_race - 2.0)) / 2.0, 0, 1)
    w = np.where(t > t_verdict, 1 - 0.5 * np.clip((t - t_verdict) / 1.0, 0, 1), w)
    pad = dark * (1 - w) + bright * w
    arp = np.stack([fft_filter(ch, hi=5200) for ch in arp_bus])
    arp_gain = np.where(t < t_race, 0.45 + 0.55 * np.clip((t - (t_race - 3)) / 3, 0, 1), 1.0)
    music = 0.36 * pad + 0.5 * arp * arp_gain + 0.8 * drum_bus + 0.6 * bass_bus
    music = room(music, 0.18)
    # riser into the drop and into the final question
    for t_end, length in ((t_race, 2.4), (t_question, 1.6)):
        place(music, riser(length), t_end - length, 0.35)
    fade = np.clip((dur - t) / 1.6, 0, 1)
    music *= fade
    return music[:, :int(dur * SR)]


def riser(length):
    t = secs(int(length * SR))
    x = RNG.standard_normal(len(t))
    lo, hi = fft_filter(x, hi=700), fft_filter(x, lo=1500, hi=9000)
    k = (t / length) ** 2
    sweep = np.sin(2 * np.pi * np.cumsum(220 + 900 * (t / length) ** 2) / SR) * 0.15
    return pan((lo * (1 - k) + hi * k) * k * 0.6 + sweep * k, 0.0)


# ------------------------------------------------------------------ sound effects
def whoosh(length=0.6, bright=1.0):
    t = secs(int(length * SR))
    x = RNG.standard_normal(len(t))
    a, b = fft_filter(x, hi=500), fft_filter(x, lo=1200 * bright, hi=6000 * bright)
    u = t / length
    env = np.sin(np.pi * u) ** 2
    sig = (a * (1 - u) + b * u) * env
    return np.stack([sig * (1 - 0.6 * u), sig * (0.4 + 0.6 * u)]) * 0.8


def boom(length=1.4):
    t = secs(int(length * SR))
    f = 44 + 40 * np.exp(-t / 0.08)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.5)
    thump = fft_filter(RNG.standard_normal(len(t)), hi=320) * np.exp(-t / 0.09) * 0.8
    return np.tanh(1.4 * (sub + thump))


def ding():
    t = secs(int(1.3 * SR))
    out = np.zeros(len(t))
    for f0, delay, amp in ((1318.5, 0.0, 1.0), (1975.5, 0.07, 0.6)):
        tt = np.maximum(t - delay, 0)
        on = t >= delay
        for ratio, dec, a in ((1, 0.9, 1.0), (2.0, 0.5, 0.45), (2.76, 0.32, 0.3), (4.07, 0.18, 0.18)):
            out += on * amp * a * np.sin(2 * np.pi * f0 * ratio * tt) * np.exp(-tt / dec)
    return out * 0.3


def pop():
    t = secs(int(0.12 * SR))
    f = 520 + 360 * np.minimum(1, t / 0.05)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.045) * 0.55


def tick():
    t = secs(int(0.03 * SR))
    return HAT_NOISE[:len(t)] * np.exp(-t / 0.006) * 0.5


def make_sfx(dur, cues):
    buf = np.zeros((2, int((dur + 2) * SR)))
    for c in cues:
        t, kind = c['t'], c['type']
        if kind == 'hit':
            place(buf, boom(), t, 0.9)
            place(buf, whoosh(0.5, 1.4), t, 0.5)
        elif kind == 'impact':
            place(buf, boom(), t - 0.02, 0.85)
        elif kind == 'whoosh':
            place(buf, whoosh(0.7), t - 0.3, 0.75)
        elif kind == 'swoosh':
            place(buf, whoosh(0.34, 1.3), t - 0.12, 0.42)
        elif kind == 'ding':
            place(buf, pan(ding(), 0.15), t, 0.75)
        elif kind == 'pop':
            place(buf, pan(pop(), -0.1), t, 0.6)
        elif kind == 'tick':
            place(buf, pan(tick(), 0.2), t, 0.5)
    return room(buf, 0.2)[:, :int(dur * SR)]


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
                     '[0:a]volume=0.55[m];'
                     '[m][vsc]sidechaincompress=threshold=0.02:ratio=10:attack=15:release=350[md];'
                     '[1:a]volume=0.7[s];'
                     '[md][s][v]amix=inputs=3:normalize=0:duration=first,'
                     'loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[out]')
        else:
            graph = ('[0:a]volume=1.0[m];[1:a]volume=0.85[s];'
                     '[m][s]amix=inputs=2:normalize=0:duration=first,'
                     'loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[out]')
        cmd += ['-filter_complex', graph, '-map', '[out]', '-t', f'{dur:.3f}', '-c:a', 'pcm_s16le', str(out)]
        subprocess.run(cmd, check=True)
    print(f'wrote {out} ({dur:.1f}s, voice={"yes" if voice else "no"})')


if __name__ == '__main__':
    main()
