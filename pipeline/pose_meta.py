"""Compute per-pose metadata (face width, anchor) so every pose renders at the same head size
and the head stays put when poses switch.  python -m pipeline.pose_meta [character_dir]"""
import json, sys, glob
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

def face_metrics(path):
    a = np.asarray(Image.open(path).convert("RGBA"))
    rgb, al = a[..., :3].astype(int), a[..., 3]
    white = (al > 200) & (rgb.min(axis=2) > 225)
    lab, n = ndimage.label(white)
    sizes = ndimage.sum(white, lab, range(1, n + 1))
    k = int(np.argmax(sizes)) + 1
    ys, xs = np.where(lab == k)
    return int(xs.max() - xs.min()), float(xs.mean()) / a.shape[1], a.shape[1], a.shape[0]

def main(d="character"):
    d = Path(d)
    meta_path = d / "poses.json"
    old = json.loads(meta_path.read_text()) if meta_path.exists() else {}
    manual = {p: v.get("scale", 1.0) for p, v in old.get("poses", {}).items()}
    poses = {}
    for f in sorted(glob.glob(str(d / "poses" / "*.png"))):
        name = Path(f).stem
        fw, ax, w, h = face_metrics(f)
        poses[name] = {"face_w": fw, "anchor_x": round(ax, 3), "w": w, "h": h, "scale": manual.get(name, 1.0)}
    out = {"character": old.get("character", "Malo"), "ref_face_w": 310, "ref_height": 700, "poses": poses}
    meta_path.write_text(json.dumps(out, indent=1))
    print(f"{len(poses)} poses -> {meta_path}")

if __name__ == "__main__":
    main(*sys.argv[1:])
