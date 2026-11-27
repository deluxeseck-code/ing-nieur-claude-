"""Background removal for illustrations drawn on a white/off-white background.

Strategy (no ML model needed, works great for ink-outlined cartoon art):
  1. Pixels that are "paper-like" (bright + low saturation) AND connected to the
     image border are considered background.
  2. Inside that background region the alpha is derived from darkness, so soft
     grey ground shadows survive as semi-transparent shadows and anti-aliased
     edges stay smooth.
  3. Enclosed white areas (a white face inside a black outline) are untouched.
  4. The result is cropped to its content bbox with a small margin.

Usage:
  python -m pipeline.cutout in.png out.png [--keep-shadow] [--threshold 200]
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage


def cutout(img: Image.Image, threshold: int = 205, keep_shadow: bool = True,
           margin: int = 12) -> Image.Image:
    rgb = np.asarray(img.convert("RGB")).astype(np.float32)
    lum = rgb @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    sat = rgb.max(axis=2) - rgb.min(axis=2)

    # estimate paper colour from the border (gen images are often #F8F8F6 not #FFF)
    border = np.concatenate([lum[0], lum[-1], lum[:, 0], lum[:, -1]])
    paper = float(np.percentile(border, 60))
    paper = max(paper, 225.0)

    paperlike = (lum >= threshold) & (sat <= 28)
    labels, _ = ndimage.label(paperlike)
    edge_labels = np.unique(np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]]))
    edge_labels = edge_labels[edge_labels != 0]
    bg = np.isin(labels, edge_labels)

    # grow background by 1px so the antialiased fringe gets soft alpha too
    fringe = ndimage.binary_dilation(bg, iterations=2) & ~bg

    alpha = np.full(lum.shape, 255.0, dtype=np.float32)
    # darkness relative to paper: 0 at paper colour, 1 at (paper - span)
    span = max(paper - threshold + 25.0, 30.0)
    dark = np.clip((paper - lum) / span, 0.0, 1.0)
    if keep_shadow:
        alpha[bg] = (dark[bg] ** 0.9) * 255.0
    else:
        alpha[bg] = 0.0
    alpha[fringe] = np.clip(np.maximum(alpha[fringe], ((paper - lum[fringe]) / 90.0) * 255.0), 0, 255)

    # in semi-transparent background pixels, un-premultiply towards neutral grey
    # so shadows render as grey, not as dirty colour
    out = np.dstack([rgb, alpha]).astype(np.float32)
    semi = bg & (alpha > 0)
    if semi.any():
        g = np.clip(lum[semi] - (255 - lum[semi]) * 0.6, 60, 200)
        for c in range(3):
            out[..., c][semi] = g
    out = np.clip(out, 0, 255).astype(np.uint8)
    res = Image.fromarray(out, "RGBA")

    a = np.asarray(res)[..., 3]
    ys, xs = np.where(a > 12)
    if len(xs):
        x0, x1 = max(xs.min() - margin, 0), min(xs.max() + margin, res.width)
        y0, y1 = max(ys.min() - margin, 0), min(ys.max() + margin, res.height)
        res = res.crop((x0, y0, x1, y1))
    return res


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--threshold", type=int, default=205)
    ap.add_argument("--no-shadow", action="store_true")
    a = ap.parse_args()
    out = cutout(Image.open(a.src), a.threshold, keep_shadow=not a.no_shadow)
    Path(a.dst).parent.mkdir(parents=True, exist_ok=True)
    out.save(a.dst)
    print(f"{a.dst} {out.size}")


if __name__ == "__main__":
    main()
