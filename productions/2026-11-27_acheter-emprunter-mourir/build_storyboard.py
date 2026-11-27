"""Storyboard — format "full_scene" (reference2): one full 3D illustration per shot,
Ken Burns motion, hard cuts on the narration, single-word captions, hook title.
Run: python productions/2026-11-27_acheter-emprunter-mourir/build_storyboard.py
"""
import json
from pathlib import Path

HERE = Path(__file__).parent

# (scene id, first word index, image file in scenes/, kenburns, sfx list)
# kenburns presets alternate push-in / pull-out / pan so consecutive shots never feel static
IN = {"zoom": [1.0, 1.10]}
OUT = {"zoom": [1.12, 1.0]}
UP = {"zoom": [1.06, 1.12], "pan": [[0, 60], [0, -60]]}
SIDE = {"zoom": [1.08, 1.12], "pan": [[-50, 0], [50, 0]]}


def W(i, off=0.0):
    return {"word": i, "offset": off} if off else {"word": i}


def sfx(name, at, gain=0.0):
    return {"name": name, "at": at, "gain": gain}


shots = [
    ("s01", 0, "s01_throne_yacht", IN, [sfx("whoosh", W(0), -8)]),
    ("s02", 7, "s02_refuse_salary", OUT, [sfx("swish", W(7), -6)]),
    ("s03", 13, "s03_not_illegal", UP, [sfx("whoosh", W(13), -9)]),
    ("s04", 19, "s04_startup_tower", UP, [sfx("whoosh", W(19), -8)]),
    ("s05", 27, "s05_one_billion", {"zoom": [1.0, 1.08], "focus": [0.5, 0.3]}, [sfx("cash", W(28), -2), sfx("sparkle", W(30), -8)]),
    ("s06", 31, "s06_one_dollar", OUT, [sfx("fail", W(35), -10)]),
    ("s07", 38, "s07_dream_villa", SIDE, [sfx("whoosh", W(38), -9)]),
    ("s08", 44, "s08_sell_button", IN, [sfx("click", W(46), -4)]),
    ("s09", 49, "s09_tax_bill", IN, [sfx("impact", W(52), -6)]),
    ("s10", 57, "s10_keeps_shares", OUT, [sfx("boing", W(60), -8)]),
    ("s11", 62, "s11_bank_hall", UP, [sfx("whoosh", W(62), -8)]),
    ("s12", 67, "s12_big_check", IN, [sfx("cash", W(70), -3)]),
    ("s13", 72, "s13_collateral_vault", SIDE, [sfx("click", W(77), -2)]),
    ("s14", 78, "s14_loan_contract", OUT, [sfx("swish", W(78), -6)]),
    ("s15", 85, "s15_zero_tax", {"zoom": [1.0, 1.08], "focus": [0.5, 0.3]}, [sfx("ding", W(86), -3), sfx("sparkle", W(87), -8)]),
    ("s16", 88, "test_villa", SIDE, [sfx("whoosh", W(88), -8)]),
    ("s17", 95, "s17_private_jet", IN, [sfx("whoosh", W(96), -6)]),
    ("s18", 97, "s18_superyacht", OUT, [sfx("whoosh", W(98), -6)]),
    ("s19", 99, "s19_stocks_rise", UP, [sfx("riser", W(104), -9)]),
    ("s20", 108, "s20_borrow_again", IN, [sfx("coin", W(111), -4)]),
    ("s21", 119, "s21_grave", {"zoom": [1.15, 1.02]}, [sfx("impact", W(124), -8)]),
    ("s22", 125, "s22_kids_inherit", IN, [sfx("sparkle", W(129), -8)]),
    ("s23", 132, "s23_eraser", IN, [sfx("swish", W(134), -4), sfx("sparkle", W(140), -8)]),
    ("s24", 141, "s24_repay_bank", SIDE, [sfx("coin", W(143), -4)]),
    ("s25", 146, "s25_no_tax", {"zoom": [1.22, 1.14], "focus": [0.5, 0.62]}, [sfx("fail", W(148), -9)]),
    ("s26", 152, "s26_buy", {"zoom": [1.0, 1.14]}, [sfx("impact", W(152), -10)]),
    ("s27", 153, "s27_borrow", {"zoom": [1.0, 1.14]}, [sfx("impact", W(153), -10)]),
    ("s28", 154, "s21_grave", {"zoom": [1.0, 1.16]}, [sfx("impact", W(154), -6)]),
    ("s29", 155, "s29_newspaper", OUT, [sfx("swish", W(155), -6)]),
    ("s30", 167, "s30_3_4_percent", {"zoom": [1.0, 1.08], "focus": [0.5, 0.3]}, [sfx("ding", W(170), -2)]),
    ("s31", 171, "s31_money_vs_coin", UP, [sfx("coin", W(178), -5)]),
    ("s32", 179, "s32_calendar_years", SIDE, [sfx("clock", W(179), -6)]),
    ("s33", 183, "s33_you_taxed", IN, [sfx("swish", W(189), -5)]),
]

punches = {"s05": W(28), "s12": W(70), "s15": W(86), "s21": W(124), "s28": W(154), "s30": W(170)}

words = json.loads((HERE / "words.json").read_text())["words"]
MAX_SHOT = 1.7          # longer shots get a mid-shot "jump cut" punch-in on the same image
CLOSE = {"zoom": [1.42, 1.5], "focus": [0.5, 0.42]}

scenes = []
for k, (sid, w, img, kb, fx) in enumerate(shots):
    nxt = shots[k + 1][1] if k + 1 < len(shots) else len(words)
    t0, t1 = words[w]["s"], (words[nxt]["s"] if nxt < len(words) else words[-1]["e"] + 0.5)
    pieces = [(sid, w, kb)]
    if sid != "s01" and t1 - t0 > MAX_SHOT and nxt - w >= 4:
        mid_t = (t0 + t1) / 2
        mid = min(range(w + 2, nxt - 1), key=lambda i: abs(words[i]["s"] - mid_t))
        pieces = [(sid, w, kb), (sid + "b", mid, CLOSE)]
    for pid, pw, pkb in pieces:
        bgimg = {"image": f"scenes/{img}.png", "kenburns": pkb}
        if pid == "s01":
            bgimg = {"video": "scenes/v01_intro.mp4", "rate": 1.5, "kenburns": {"zoom": [1.0, 1.05]}}
        sc = {"id": pid, "from_word": pw, "background": bgimg, "elements": [],
              "sfx": fx if pid == sid else [], "camera": {"zoom": [1.0, 1.0]}}
        if pid == sid and sid in punches:
            sc["camera"]["punch"] = [{"at": punches[sid], "amount": 0.07, "dur": 0.3}]
        scenes.append(sc)

for _unused in []:
    pass

storyboard = {
    "production_id": HERE.name,
    "format": "full_scene",
    "fps": 30, "width": 1080, "height": 1920,
    "lead": 0.03, "tail": 0.5,
    "title": {"lines": [{"text": "1 MILLIARD…", "color": "#FFD60A"}, {"text": "0 $ D'IMPÔT ?", "color": "#FF3B30"}],
              "until": 5.2, "y": 250, "size": 104, "stroke": 10},
    "captions": {"enabled": True, "mode": "word", "y": 1190, "size": 92, "stroke": 9, "color": "#FFE14D",
                 "key_color": "#7CFF6B", "keywords_idx": [28, 35, 70, 86, 87, 152, 153, 154, 170]},
    "music": {"file": "assets/music/curious_bed.mp3", "gain_db": -26, "duck": True},
    "scenes": scenes,
}
(HERE / "storyboard.json").write_text(json.dumps(storyboard, ensure_ascii=False, indent=1))
print(f"{len(scenes)} shots -> {HERE / 'storyboard.json'}")
