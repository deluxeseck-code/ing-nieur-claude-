#!/usr/bin/env python3
"""Piste d'effets sonores synthétisés (0 crédit), calée sur les événements visuels de l'épisode.
Usage : python3 outils/sfx.py evenements.json sortie.wav
Événements produits par `node render.js sfx` : whoosh (changement de plan), pop (apparition),
impact (chiffre / texte 3D), compteur (tic-tac montant + « ka-ching »), caisse, tick, ding, pieces, montee, hook.
"""
import json, sys, wave
import numpy as np

SR = 44100
rng = np.random.default_rng(7)


def env(n, a, r):
    """enveloppe attaque/relâchement exponentiel (en échantillons)"""
    t = np.arange(n)
    e = np.minimum(1, t / max(1, a)) * np.exp(-np.maximum(0, t - a) / max(1, r))
    return e


def lowpass(x, k):
    """filtre passe-bas 1er ordre ; k peut varier dans le temps (0..1)"""
    y = np.zeros_like(x); acc = 0.0
    k = np.broadcast_to(k, x.shape)
    for i in range(len(x)):
        acc += k[i] * (x[i] - acc); y[i] = acc
    return y


def sine_sweep(f0, f1, dur, curve=1.0):
    n = int(dur * SR); t = np.linspace(0, 1, n)
    f = f0 + (f1 - f0) * t ** curve
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def whoosh(dur=0.42, gain=0.5):
    n = int(dur * SR); t = np.linspace(0, 1, n)
    noise = rng.standard_normal(n)
    k = 0.02 + 0.25 * np.sin(np.pi * t) ** 2          # balayage du filtre
    x = lowpass(noise, k) - lowpass(noise, k * 0.15)
    e = np.sin(np.pi * t) ** 1.5
    return gain * x * e / (np.abs(x).max() + 1e-9)


def pop(gain=0.35):
    s = sine_sweep(1100, 380, 0.07, 0.6) * env(int(0.07 * SR), 40, 600)
    return gain * s


def impact(gain=0.9, dur=0.7):
    n = int(dur * SR)
    sub = sine_sweep(95, 38, dur, 0.5) * env(n, 30, int(0.22 * SR))
    burst = lowpass(rng.standard_normal(n), 0.12) * env(n, 5, int(0.03 * SR)) * 2.5
    return gain * (sub + burst) / 1.8


def tick(f=2200, gain=0.25):
    n = int(0.018 * SR)
    return gain * np.sin(2 * np.pi * f * np.arange(n) / SR) * env(n, 10, 120)


def bell(f, dur=0.7, gain=0.4):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + 0.45 * np.sin(2 * np.pi * f * 2.76 * t) + 0.25 * np.sin(2 * np.pi * f * 5.4 * t)
    return gain * s * env(n, 20, int(0.18 * SR)) / 1.7


def caisse(gain=0.55):
    a = tick(3200, 0.5)
    b = bell(2093, 0.8, 1.0); c = bell(2637, 0.8, 1.0)
    out = np.zeros(int(0.9 * SR)); out[:len(a)] += a
    o = int(0.04 * SR); out[o:o + len(b)] += b * 0.6
    o = int(0.11 * SR); out[o:o + len(c)] += c[:len(out) - o] * 0.7
    return gain * out


def pieces(gain=0.3):
    out = np.zeros(int(0.9 * SR))
    for i in range(7):
        o = int((i * 0.1 + rng.uniform(0, 0.04)) * SR)
        b = bell(rng.uniform(3000, 4200), 0.25, 1.0)
        out[o:o + len(b)] += b[:len(out) - o]
    return gain * out


def montee(gain=0.18, dur=0.45):
    n = int(dur * SR)
    return gain * sine_sweep(320, 980, dur, 1.4) * np.sin(np.pi * np.linspace(0, 1, n))


def compteur(t0, t1):
    """tic-tac qui accélère et monte, puis ka-ching ; renvoie (décalage, signal)"""
    dur = max(0.2, t1 - t0)
    out = np.zeros(int((dur + 1.0) * SR))
    t = 0.0
    while t < dur:
        u = t / dur
        k = tick(1300 + 1400 * u, 0.16 + 0.1 * u)
        o = int(t * SR); out[o:o + len(k)] += k
        t += 0.085 - 0.045 * u
    c = caisse(0.6); o = int(dur * SR); out[o:o + len(c)] += c[:len(out) - o]
    return out


def hook():
    a = impact(0.7, 1.0)
    sh = bell(1046, 1.0, 0.25) + bell(1568, 1.0, 0.18)
    out = np.zeros(int(1.0 * SR)); out[:len(a)] += a; out[:len(sh)] += sh
    return out


def main():
    data = json.load(open(sys.argv[1])); total = data['total']
    out = np.zeros(int((total + 2) * SR))

    def put(t, sig, pre=0.0):
        o = int(max(0, t - pre) * SR); end = min(len(out), o + len(sig))
        if end > o: out[o:end] += sig[:end - o]

    last = {}
    for e in data['events']:
        k, t = e['k'], e['t']
        if t < 0 or t > total: continue
        gap = {'pop': 0.14, 'tick': 0.08, 'impact': 0.25, 'whoosh': 0.3}.get(k, 0.1)
        if k in last and t - last[k] < gap: continue
        last[k] = t
        if k == 'whoosh': put(t, whoosh(), pre=0.24)
        elif k == 'whoosh_court': put(t, whoosh(0.25, 0.3), pre=0.12)
        elif k == 'pop': put(t, pop())
        elif k == 'impact': put(t, impact(0.55, 0.5))
        elif k == 'tick': put(t, tick(2600, 0.3))
        elif k == 'caisse': put(t, caisse())
        elif k == 'ding': put(t, bell(1568, 0.6, 0.35))
        elif k == 'pieces': put(t, pieces())
        elif k == 'montee': put(t, montee())
        elif k == 'compteur': put(t, compteur(t, e.get('t1', t + 1)))
        elif k == 'hook': put(t, hook())
    out = out[:int(total * SR)]
    ref = np.percentile(np.abs(out[np.abs(out) > 1e-4]), 99) if np.any(np.abs(out) > 1e-4) else 1.0
    out = np.tanh(out / (ref + 1e-9) * 0.6) * 0.7          # limiteur doux : les petits effets restent audibles face au hook
    pcm = (np.clip(out, -1, 1) * 32767).astype(np.int16)
    w = wave.open(sys.argv[2], 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes()); w.close()
    print(f"sfx : {len(data['events'])} événements, {total:.1f} s")


if __name__ == '__main__':
    main()
