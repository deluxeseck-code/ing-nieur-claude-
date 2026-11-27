"""Modular asset library with cache.

  python -m pipeline.assets plan <prod>                 # which storyboard assets are missing?
  python -m pipeline.assets ingest <tsv>                # lines: name<TAB>url[<TAB>prompt]
  python -m pipeline.assets ingest-pose <dir> <tsv>     # same, for a character pose library
  python -m pipeline.assets sheet [out.png]             # contact sheet of the whole library
  python -m pipeline.assets list

Library layout:
  assets/raw/<name>.png        original generation (white background)
  assets/library/<name>.png    transparent, cropped cut-out used by the renderer
  assets/library/index.json    name -> {prompt, source_url_expired_ok, size, added}
An asset is generated ONCE and reused by every future video (cache = the library itself).
"""
from __future__ import annotations

import json
import sys
import urllib.request
from datetime import date
from pathlib import Path

from PIL import Image, ImageDraw

from pipeline.cutout import cutout

ROOT = Path(__file__).resolve().parent.parent
LIB = ROOT / "assets" / "library"
RAW = ROOT / "assets" / "raw"
INDEX = LIB / "index.json"


def index() -> dict:
    return json.loads(INDEX.read_text()) if INDEX.exists() else {}


def _download(url: str, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(url, timeout=120) as r:
        dst.write_bytes(r.read())


def ingest(tsv: Path, target: str = "library", char_dir: Path | None = None) -> None:
    idx = index()
    for line in tsv.read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        parts = line.split("\t")
        name, url = parts[0], parts[1]
        prompt = parts[2] if len(parts) > 2 else ""
        if target == "library":
            raw, out = RAW / f"{name}.png", LIB / f"{name}.png"
        else:
            raw, out = char_dir / "raw" / f"{name}.png", char_dir / "poses" / f"{name}.png"
        if not raw.exists():
            _download(url, raw)
        cut = cutout(Image.open(raw))
        out.parent.mkdir(parents=True, exist_ok=True)
        cut.save(out)
        if target == "library":
            idx[name] = {"prompt": prompt, "size": list(cut.size), "added": date.today().isoformat()}
        print(f"ingested {name:24s} {cut.size}")
    if target == "library":
        INDEX.write_text(json.dumps(idx, indent=1, ensure_ascii=False))


def needed(prod: Path) -> set[str]:
    sb = json.loads((prod / "storyboard.json").read_text())
    names = set()
    for sc in sb["scenes"]:
        for el in sc.get("elements", []):
            if el.get("type", "image") == "image":
                names.add(el["asset"])
    return names


def plan(prod: Path) -> None:
    have = {p.stem for p in LIB.glob("*.png")}
    need = needed(prod)
    missing = sorted(need - have)
    print(f"storyboard uses {len(need)} assets; library has {len(have)}; missing {len(missing)}")
    for m in missing:
        print("  MISSING", m)
    # missing poses
    sb = json.loads((prod / "storyboard.json").read_text())
    poses = {p.stem for p in (ROOT / "character" / "poses").glob("*.png")}
    for sc in sb["scenes"]:
        for el in sc.get("elements", []):
            if el.get("type") == "character":
                for p in [el.get("pose", "neutral")] + [x["pose"] for x in el.get("poses", [])]:
                    if p not in poses:
                        print("  MISSING POSE", p)
            if el.get("type") == "secondary":
                d = ROOT / "character" / el["char"]
                for p in [el.get("pose", "neutral")] + [x["pose"] for x in el.get("poses", [])]:
                    if not (d / f"{p}.png").exists() and not (d / "poses" / f"{p}.png").exists():
                        print(f"  MISSING SECONDARY POSE {el['char']}/{p}")
    sys.exit(1 if missing else 0)


def sheet(out: Path) -> None:
    files = sorted(LIB.glob("*.png"))
    cols, cw, chh = 5, 260, 300
    rows = (len(files) + cols - 1) // cols
    im = Image.new("RGB", (cols * cw, rows * chh), (235, 235, 240))
    d = ImageDraw.Draw(im)
    for i, f in enumerate(files):
        a = Image.open(f)
        a.thumbnail((cw - 20, chh - 40))
        x, y = (i % cols) * cw, (i // cols) * chh
        im.paste(a, (x + (cw - a.width) // 2, y + 8), a)
        d.text((x + 8, y + chh - 26), f.stem, fill=(200, 0, 0))
    im.save(out)
    print(out)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "plan":
        plan(Path(sys.argv[2]))
    elif cmd == "ingest":
        ingest(Path(sys.argv[2]))
    elif cmd == "ingest-pose":
        d = Path(sys.argv[2])
        ingest(Path(sys.argv[3]), "pose", d)
    elif cmd == "sheet":
        sheet(Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "cache" / "library_sheet.png")
    elif cmd == "list":
        for k, v in sorted(index().items()):
            print(f"{k:24s} {v['size']}")
    else:
        raise SystemExit(__doc__)
