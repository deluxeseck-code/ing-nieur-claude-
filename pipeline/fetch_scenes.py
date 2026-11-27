"""Download full-scene images listed in a TSV (name<TAB>url) into <prod>/scenes/ (skips existing).
  python -m pipeline.fetch_scenes <prod> <tsv>"""
import sys, urllib.request
from pathlib import Path
prod, tsv = Path(sys.argv[1]), Path(sys.argv[2])
(prod / "scenes").mkdir(exist_ok=True)
for line in tsv.read_text().splitlines():
    if not line.strip():
        continue
    name, url = line.split("\t")[:2]
    out = prod / "scenes" / f"{name}.png"
    if out.exists():
        continue
    out.write_bytes(urllib.request.urlopen(url, timeout=120).read())
    print("got", name)
