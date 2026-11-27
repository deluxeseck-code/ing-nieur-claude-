"""Editorial scoring + history so the system never repeats a topic.

  python -m pipeline.topics rank            # ranked table of candidates
  python -m pipeline.topics pick            # print best unused candidate as JSON
  python -m pipeline.topics mark <slug> <production_id>   # record usage
"""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BANK = ROOT / "config" / "topic_bank.json"
HISTORY = ROOT / "productions" / "history.json"
MIN_RELIABILITY = 7  # never pick a topic whose facts can't be verified


def load_bank() -> dict:
    return json.loads(BANK.read_text())


def load_history() -> list:
    return json.loads(HISTORY.read_text()) if HISTORY.exists() else []


def score(c: dict, w: dict) -> float:
    s = c["scores"]
    total = sum(s[k] * w[k] for k in w)
    return round(total / sum(w.values()), 2)


def ranked() -> list:
    bank = load_bank()
    used = {h["slug"] for h in load_history()}
    out = []
    for c in bank["candidates"]:
        c = dict(c)
        c["score"] = score(c, bank["weights"])
        c["eligible"] = (c["slug"] not in used and c.get("status") != "rejected"
                         and c["scores"]["fiabilite"] >= MIN_RELIABILITY)
        out.append(c)
    return sorted(out, key=lambda c: (c["eligible"], c["score"]), reverse=True)


def main(argv: list[str]) -> None:
    cmd = argv[1] if len(argv) > 1 else "rank"
    if cmd == "rank":
        for c in ranked():
            flag = "OK " if c["eligible"] else "-- "
            print(f"{flag}{c['score']:5.2f}  {c['slug']:32s} {c['title']}")
    elif cmd == "pick":
        best = next((c for c in ranked() if c["eligible"]), None)
        print(json.dumps(best, ensure_ascii=False, indent=2) if best else "{}")
    elif cmd == "mark":
        slug, pid = argv[2], argv[3]
        h = load_history()
        h.append({"slug": slug, "production": pid, "date": date.today().isoformat()})
        HISTORY.parent.mkdir(exist_ok=True)
        HISTORY.write_text(json.dumps(h, ensure_ascii=False, indent=2))
        bank = load_bank()
        for c in bank["candidates"]:
            if c["slug"] == slug:
                c["status"] = "used"
        BANK.write_text(json.dumps(bank, ensure_ascii=False, indent=2))
        print(f"marked {slug} -> {pid}")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv)
