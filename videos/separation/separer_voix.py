#!/usr/bin/env python3
"""Sépare la voix off de la musique d'une vidéo (sans IA, numpy + ffmpeg).

Méthode : la voix est au centre (mono), la musique est en partie en stéréo et
plutôt stable dans le temps. Dans le spectrogramme du canal central :
  fond_musique = max(alpha * |côté|, percentile bas glissant dans le temps)
puis masque de Wiener lissé -> voix ; reste -> musique.

Usage : python3 separer_voix.py video.mp4 dossier_sortie
"""
import sys, os, subprocess
import numpy as np

SR, N, HOP = 44100, 2048, 512

def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "2", "-ar", str(SR),
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).astype(np.float64)

def stft(x):
    win = np.hanning(N)
    pad = np.concatenate([np.zeros(N), x, np.zeros(N)])
    n = 1 + (len(pad) - N) // HOP
    idx = np.arange(N)[None, :] + HOP * np.arange(n)[:, None]
    return np.fft.rfft(pad[idx] * win, axis=1)

def istft(X, length):
    win = np.hanning(N)
    frames = np.fft.irfft(X, n=N, axis=1) * win
    out = np.zeros(HOP * (len(X) - 1) + N)
    norm = np.zeros_like(out)
    for i, f in enumerate(frames):
        out[i * HOP:i * HOP + N] += f
        norm[i * HOP:i * HOP + N] += win ** 2
    out /= np.maximum(norm, 1e-8)
    return out[N:N + length]

def sliding_percentile(mag, q=20, span=120):
    """Percentile bas par fréquence sur une fenêtre glissante (~1.4 s de part et d'autre)."""
    T = mag.shape[0]
    out = np.empty_like(mag)
    step = 20
    for t0 in range(0, T, step):
        a, b = max(0, t0 - span), min(T, t0 + span)
        out[t0:t0 + step] = np.percentile(mag[a:b], q, axis=0)
    return out

def smooth(m, k_t=5, k_f=3):
    from numpy.lib.stride_tricks import sliding_window_view as sw
    p = np.pad(m, ((k_t // 2, k_t // 2), (k_f // 2, k_f // 2)), mode="edge")
    return sw(p, (k_t, k_f)).mean(axis=(-1, -2))

def write(path, y):
    y = np.clip(y, -1, 1).astype(np.float32)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                    "-c:a", "pcm_s16le", path], input=y.tobytes(), check=True)

def main(src, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    x = load(src)
    mid, side = x.mean(axis=1), (x[:, 0] - x[:, 1]) / 2
    M, S = stft(mid), stft(side)
    mag, smag = np.abs(M), np.abs(S)
    freqs = np.fft.rfftfreq(N, 1 / SR)
    # rapport centre/côté pendant les passages les plus calmes = signature de la musique
    quiet = mag.sum(1) < np.percentile(mag.sum(1), 15)
    alpha = np.median(mag[quiet], axis=0) / np.maximum(np.median(smag[quiet], axis=0), 1e-9)
    alpha = np.clip(alpha, 1, 12)
    boost = np.where(freqs < 250, 2.4, 1.3)[None, :]  # la basse de la musique est plus forte
    bg = np.maximum(alpha * smag, boost * sliding_percentile(mag))
    mask = np.clip(1 - (bg ** 2) / np.maximum(mag ** 2, 1e-12), 0, 1) ** 0.5
    band = ((freqs > 110) & (freqs < 9000)).astype(float)
    mask = smooth(mask) * band[None, :]
    voice = istft(M * mask, len(mid))
    music = istft(M * (1 - mask), len(mid))
    peak = max(np.abs(voice).max(), 1e-6)
    write(os.path.join(out_dir, "voix_off.wav"), voice * (0.9 / peak))
    write(os.path.join(out_dir, "musique_fond.wav"), music)
    print("OK", out_dir)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
