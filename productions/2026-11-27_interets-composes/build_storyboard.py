"""Storyboard for 2026-11-27_interets-composes.
Every element is anchored on a word index of words.json (python -m pipeline.words show <prod>).
Run: python productions/2026-11-27_interets-composes/build_storyboard.py
"""
import json
from pathlib import Path

HERE = Path(__file__).parent
G = 1230  # ground line


def W(i, off=0.0):
    return {"word": i, "offset": off} if off else {"word": i}


def malo(pose, x=540, h=450, at=None, **kw):
    return {"type": "character", "pose": pose, "x": x, "y": G, "h": h, "at": at, "loop": "idle", **kw}


def theo(pose, x=540, h=450, at=None, **kw):
    return {"type": "secondary", "char": "theo", "pose": pose, "x": x, "y": G, "h": h, "at": at, "loop": "idle", **kw}


def img(asset, x, y=G, h=300, at=None, anchor="bottom", **kw):
    return {"type": "image", "asset": asset, "x": x, "y": y, "h": h, "at": at, "anchor": anchor, **kw}


def txt(text, x=540, y=560, style="title", at=None, **kw):
    return {"type": "text", "text": text, "x": x, "y": y, "style": style, "at": at, **kw}


def counter(to, x=540, y=520, at=None, style="money", suffix=" €", dur=0.8, **kw):
    return {"type": "counter", "from": 0, "to": to, "x": x, "y": y, "style": style, "suffix": suffix,
            "dur": dur, "at": at, **kw}


def sfx(name, at, gain=0.0):
    return {"name": name, "at": at, "gain": gain}


scenes = [
    # --- HOOK -------------------------------------------------------------------------------
    {"id": "s01_hook_duo", "from_word": 0, "camera": {"zoom": [1.0, 1.04]},
     "elements": [
         malo("talk", x=300, h=430, at=None, poses=[{"pose": "present", "at": W(2)}]),
         img("piggy_bank", 500, h=150, at=W(2), loop="float"),
         txt("10 ans", 300, 600, "accent", at=W(9)),
         theo("chill", x=790, h=430, at=W(11), enter="slide_left"),
         txt("30 ans", 790, 600, "accent", at=W(15)),
     ],
     "sfx": [sfx("pop", W(2), -4), sfx("ding", W(9), -8), sfx("whoosh", W(11), -6), sfx("ding", W(15), -8)]},

    {"id": "s02_hook_twist", "from_word": 17, "camera": {"zoom": [1.0, 1.06], "punch": [{"at": W(25), "amount": 0.07}]},
     "elements": [
         txt("?", 540, 820, "big", size=300, at=None, until=W(22), loop="wiggle", exit="pop"),
         malo("happy", x=390, h=460, at=W(22), emph=[{"type": "jump", "at": W(25)}]),
         img("money_stack_big", 720, h=560, at=W(24), enter="drop", loop="none"),
     ],
     "sfx": [sfx("riser", W(18), -10), sfx("impact", W(23), -6), sfx("cash", W(25), -5), sfx("sparkle", W(26), -10)]},

    # --- CONTEXT ----------------------------------------------------------------------------
    {"id": "s03_rewind", "from_word": 27, "transition": "zoom",
     "elements": [img("rewind_clock", 540, 900, h=420, anchor="center", loop="spin_ccw", spin_speed=240)],
     "sfx": [sfx("whoosh", W(27), -4), sfx("clock", W(28), -10)]},

    {"id": "s04_malo_25", "from_word": 30, "camera": {"zoom": [1.0, 1.04]},
     "elements": [
         malo("talk", x=330, h=450),
         txt("25 ans", 330, 565, "accent", at=W(32), until=W(37), exit="pop"),
         img("piggy_bank", 790, h=230, at=W(35)),
         img("banknote", 430, 860, h=110, anchor="center", at=W(37), enter="pop",
             moves=[{"at": W(37, 0.15), "to": [790, 1040], "dur": 0.45, "scale": 0.7}], until=W(39, 0.2), exit="shrink"),
         txt("200 € / mois", 560, 520, "money", size=100, at=W(38)),
     ],
     "sfx": [sfx("ding", W(32), -9), sfx("pop", W(35), -5), sfx("swish", W(37), -6), sfx("coin", W(39), -4)]},

    {"id": "s05_pas_plus", "from_word": 40,
     "elements": [malo("thumbs_up", x=540, h=480, emph=[{"type": "squash", "at": W(41)}], enter="zoom"),
                  ],
     "sfx": [sfx("click", W(40), -6)]},

    {"id": "s06_theo_profite", "from_word": 42, "transition": "slide",
     "elements": [
         theo("party", x=540, h=470, enter="slide_left", loop="bob"),
         img("party_popper", 230, 700, h=240, anchor="center", at=W(47), loop="wiggle"),
         img("vacation", 845, 720, h=260, anchor="center", at=W(49), loop="float"),
         img("smartphone", 225, G, h=270, at=W(51), loop="float"),
     ],
     "sfx": [sfx("whoosh", W(42), -6), sfx("pop", W(47), -4), sfx("pop", W(49), -4), sfx("sparkle", W(52), -8)]},

    {"id": "s07_jai_le_temps", "from_word": 53,
     "elements": [
         theo("chill", x=640, h=470),
         {"type": "shape", "shape": "card", "x": 360, "y": 640, "w": 470, "h": 150, "fill": "white", "line": 7,
          "radius": 40, "at": W(53)},
         txt("« J'ai le temps »", 360, 640, "label", size=52, at=W(53)),
     ],
     "sfx": [sfx("pop", W(53), -6)]},

    # --- DEVELOPMENT ------------------------------------------------------------------------
    {"id": "s08_malo_35_stop", "from_word": 59, "camera": {"zoom": [1.0, 1.03], "punch": [{"at": W(63), "amount": 0.05}]},
     "elements": [
         malo("neutral", x=330, h=450, poses=[{"pose": "present", "at": W(63)}]),
         txt("35 ans", 330, 565, "accent", at=W(60)),
         img("stop_sign", 790, h=380, at=W(63), enter="drop"),
     ],
     "sfx": [sfx("ding", W(60), -9), sfx("impact", W(63), -8)]},

    {"id": "s09_plus_un_euro", "from_word": 65,
     "elements": [
         malo("shrug", x=290, h=420),
         img("coin", 760, 820, h=230, anchor="center", at=W(68), loop="float"),
         {"type": "shape", "shape": "cross", "x": 760, "y": 820, "size": 300, "line": 12, "at": W(70)},
     ],
     "sfx": [sfx("coin", W(68), -6), sfx("swish", W(70), -4)]},

    {"id": "s10_total_24k", "from_word": 72,
     "elements": [
         malo("point_side", x=260, h=420),
         img("piggy_bank", 720, h=320, at=W(72), emph=[{"type": "pulse", "at": W(77)}]),
         counter(24000, 540, 540, at=W(77), dur=0.6),
     ],
     "sfx": [sfx("pop", W(72), -6), sfx("ding", W(77), -6)]},

    # --- TURNING POINT ----------------------------------------------------------------------
    {"id": "s11_theo_reveil", "from_word": 79, "transition": "slide", "camera": {"zoom": [1.0, 1.05]},
     "elements": [
         img("alarm_clock", 790, 760, h=280, anchor="center", at=W(81), loop="shake"),
         theo("chill", x=360, h=460, poses=[{"pose": "surprised", "at": W(88)}], emph=[{"type": "jump", "at": W(88)}]),
     ],
     "sfx": [sfx("whoosh", W(79), -8), sfx("clock", W(81), -6), sfx("boing", W(88), -6)]},

    {"id": "s12_theo_200", "from_word": 89,
     "elements": [
         theo("determined", x=320, h=450),
         img("piggy_bank", 790, h=240, at=W(89)),
         txt("200 € / mois", 560, 470, "money", size=96, at=W(92)),
         img("banknote", 790, 620, h=110, anchor="center", at=W(92), enter="pop",
             moves=[{"at": W(92, 0.1), "to": [790, 1060], "dur": 0.4, "scale": 0.6}], until=W(92, 0.55), exit="shrink"),
         img("banknote", 790, 620, h=110, anchor="center", at=W(95), enter="pop",
             moves=[{"at": W(95, 0.1), "to": [790, 1060], "dur": 0.4, "scale": 0.6}], until=W(95, 0.55), exit="shrink"),
         img("banknote", 790, 620, h=110, anchor="center", at=W(99), enter="pop",
             moves=[{"at": W(99, 0.1), "to": [790, 1060], "dur": 0.4, "scale": 0.6}], until=W(99, 0.55), exit="shrink"),
         img("banknote", 790, 620, h=110, anchor="center", at=W(100, 0.2), enter="pop",
             moves=[{"at": W(100, 0.3), "to": [790, 1060], "dur": 0.4, "scale": 0.6}], until=W(100, 0.75), exit="shrink"),
     ],
     "sfx": [sfx("coin", W(92, 0.45), -6), sfx("coin", W(95, 0.45), -6), sfx("coin", W(99, 0.45), -6), sfx("coin", W(100, 0.65), -6)]},

    {"id": "s13_30_ans", "from_word": 101, "camera": {"zoom": [1.0, 1.06]},
     "elements": [
         img("calendar", 540, 920, h=360, anchor="center", emph=[{"type": "shake", "at": W(102)}]),
         counter(30, 540, 560, at=W(101), style="accent", suffix=" ans", dur=0.8, size=130),
     ],
     "sfx": [sfx("clock", W(101), -6)]},

    {"id": "s14_total_72k", "from_word": 104,
     "elements": [
         theo("thumbs_up", x=300, h=440),
         img("money_bag", 760, h=330, at=W(106), enter="drop"),
         counter(72000, 540, 520, at=W(106), dur=0.7),
     ],
     "sfx": [sfx("pop", W(104), -8), sfx("ding", W(106), -5)]},

    {"id": "s15_trois_fois_plus", "from_word": 108,
     "elements": [
         {"type": "shape", "shape": "bar", "x": 340, "y": 1150, "anchor_y": 1.0, "w": 170, "h": 170, "fill": "teal", "grow": 0.4},
         txt("Malo", 340, 1210, "label", size=50),
         txt("24 000 €", 340, 930, "label", size=52),
         {"type": "shape", "shape": "bar", "x": 740, "y": 1150, "anchor_y": 1.0, "w": 170, "h": 510, "fill": "#F2B705", "grow": 0.6, "at": W(108)},
         txt("Théo", 740, 1210, "label", size=50),
         txt("72 000 €", 740, 590, "label", size=52, at=W(109)),
         txt("× 3", 540, 400, "accent", size=140, at=W(110)),
     ],
     "sfx": [sfx("swish", W(108), -6), sfx("ding", W(110), -6)]},

    # --- TENSION ----------------------------------------------------------------------------
    {"id": "s16_65_ans", "from_word": 113, "transition": "zoom", "camera": {"zoom": [1.0, 1.1]},
     "elements": [
         txt("65 ans", 540, 600, "big", at=W(115)),
         img("hourglass", 540, G, h=360, at=W(113), emph=[{"type": "spin", "at": W(116), "dur": 0.6}]),
         txt("?", 840, 900, "big", size=220, at=W(119), loop="wiggle"),
         txt("?", 240, 900, "big", size=220, at=W(120), loop="wiggle"),
     ],
     "sfx": [sfx("whoosh", W(113), -8), sfx("riser", W(117), -9)]},

    {"id": "s17_7_pourcent", "from_word": 121,
     "elements": [
         img("stock_chart", 540, 980, h=380, anchor="center", enter="grow_up"),
         txt("7 % / an", 540, 590, "accent", size=140, at=W(126)),
     ],
     "sfx": [sfx("swish", W(121), -6), sfx("ding", W(126), -5)]},

    {"id": "s18_bourse_moyenne", "from_word": 129,
     "elements": [
         malo("explain", x=300, h=430),
         img("stock_chart", 790, 820, h=250, anchor="center", at=W(134)),
         txt("moyenne long terme", 790, 640, "small", size=40, at=W(138)),
         txt("− inflation", 790, 1030, "loss", size=72, at=W(143)),
     ],
     "sfx": [sfx("pop", W(134), -8), sfx("click", W(138), -6), sfx("pop", W(143), -6)]},

    # --- REVEAL -----------------------------------------------------------------------------
    {"id": "s19_theo_234k", "from_word": 145, "transition": "slide",
     "elements": [
         theo("old", x=320, h=480, emph=[{"type": "pulse", "at": W(152)}]),
         img("money_stack_medium", 770, h=300, at=W(149), enter="drop"),
         counter(234000, 540, 500, at=W(149), dur=0.9),
         txt("Pas mal.", 540, 640, "label", at=W(151)),
     ],
     "sfx": [sfx("whoosh", W(145), -8), sfx("coin", W(149), -5), sfx("ding", W(150), -8)]},

    {"id": "s20_malo_260k", "from_word": 153, "camera": {"zoom": [1.0, 1.05], "punch": [{"at": W(156), "amount": 0.08}]},
     "elements": [
         malo("old_happy", x=540, h=490, enter="zoom", moves=[{"at": W(155), "to": [320, G], "dur": 0.35}]),
         img("money_stack_big", 770, h=620, at=W(156), enter="drop"),
         counter(260000, 540, 440, at=W(156), dur=1.0, size=124),
     ],
     "sfx": [sfx("riser", W(153), -9), sfx("impact", W(156), -4), sfx("cash", W(156, 0.15), -4), sfx("sparkle", W(157), -8)]},

    {"id": "s21_trois_fois_moins", "from_word": 158,
     "elements": [
         malo("thumbs_up", x=540, h=470, emph=[{"type": "jump", "at": W(161)}]),
         txt("3× moins versé", 540, 520, "accent", size=100, at=W(159)),
     ],
     "sfx": [sfx("ding", W(159), -7), sfx("boing", W(161), -9)]},

    # --- EXPLANATION ------------------------------------------------------------------------
    {"id": "s22_secret", "from_word": 164, "transition": "zoom", "captions": False,
     "elements": [
         malo("point_up", x=320, h=450),
         img("golden_key", 790, 820, h=260, anchor="center", at=W(165), loop="float"),
         {"type": "kinetic", "words": [164, 170], "x": 540, "y": 330, "style": "title", "size": 76, "max_w": 900,
          "enter": "none", "highlight": ["intérêts", "composés."]},
     ],
     "sfx": [sfx("sparkle", W(165), -7), sfx("ding", W(170), -6)]},

    {"id": "s23_rapporte", "from_word": 171,
     "elements": [
         img("coin", 340, 900, h=240, anchor="center"),
         {"type": "shape", "shape": "arrow", "x": 560, "y": 900, "length": 150, "width": 90, "angle": 90, "fill": "teal", "at": W(174)},
         img("coin", 760, 900, h=150, anchor="center", at=W(176)),
         txt("+ intérêts", 760, 760, "accent", size=60, at=W(176)),
     ],
     "sfx": [sfx("coin", W(171), -8), sfx("swish", W(174), -7), sfx("coin", W(176), -5)]},

    {"id": "s24_interets_des_interets", "from_word": 177, "camera": {"zoom": [1.0, 1.05]},
     "elements": [
         img("coin", 540, 1080, h=180, anchor="center"),
         img("coin", 370, 840, h=150, anchor="center", at=W(180)),
         img("coin", 710, 840, h=150, anchor="center", at=W(180, 0.08)),
         img("coin", 240, 610, h=120, anchor="center", at=W(183)),
         img("coin", 430, 610, h=120, anchor="center", at=W(183, 0.06)),
         img("coin", 650, 610, h=120, anchor="center", at=W(183, 0.12)),
         img("coin", 840, 610, h=120, anchor="center", at=W(183, 0.18)),
     ],
     "sfx": [sfx("coin", W(177), -8), sfx("coin", W(180), -6), sfx("coin", W(183), -5), sfx("sparkle", W(183, 0.2), -9)]},

    {"id": "s25_boule_de_neige", "from_word": 184, "transition": "slide",
     "elements": [
         {"type": "shape", "shape": "line", "x": 540, "y": G + 4, "length": 960, "line": 6, "color": "grey", "enter": "fade"},
         img("snowball", 170, h=110, at=W(186), loop="spin", spin_speed=200,
             moves=[{"at": W(189), "to": [800, G], "dur": 1.5, "scale": 3.2, "ease": "linear"}]),
     ],
     "sfx": [sfx("pop", W(186), -8), sfx("whoosh", W(189), -6), sfx("whoosh", W(191), -9)]},

    {"id": "s26_40_vs_30", "from_word": 193,
     "elements": [
         malo("neutral", x=165, h=360),
         img("snowball", 400, h=360, at=W(195)),
         txt("40 ans", 400, 780, "accent", size=88, at=W(200)),
         theo("neutral", x=690, h=360, at=W(202), enter="slide_left"),
         img("snowball", 905, h=190, at=W(204)),
         txt("30 ans", 905, 960, "accent", size=72, at=W(206)),
     ],
     "sfx": [sfx("pop", W(195), -6), sfx("ding", W(200), -8), sfx("whoosh", W(202), -9), sfx("pop", W(204), -7)]},

    # --- LESSON + CTA -----------------------------------------------------------------------
    {"id": "s27_pas_combien", "from_word": 207,
     "elements": [
         malo("thinking", x=320, h=450),
         img("money_bag", 780, h=290, at=W(211)),
         {"type": "shape", "shape": "cross", "x": 780, "y": 1080, "size": 300, "line": 12, "at": W(214)},
     ],
     "sfx": [sfx("pop", W(211), -6), sfx("swish", W(214), -4)]},

    {"id": "s28_le_temps", "from_word": 216, "camera": {"zoom": [1.0, 1.05], "punch": [{"at": W(220), "amount": 0.06}]},
     "elements": [
         malo("point_up", x=320, h=450),
         img("hourglass", 780, h=400, at=W(216), emph=[{"type": "spin", "at": W(218), "dur": 0.6}]),
         txt("LE TEMPS", 540, 500, "accent", size=130, at=W(220)),
     ],
     "sfx": [sfx("pop", W(216), -7), sfx("whoosh", W(218), -9), sfx("impact", W(220), -9)]},

    {"id": "s29_cta", "from_word": 221, "transition": "slide",
     "elements": [
         malo("talk", x=290, h=430, emph=[{"type": "jump", "at": W(225)}]),
         theo("thumbs_up", x=790, h=430, at=W(226), enter="slide_left"),
         txt("?", 540, 820, "big", size=200, at=W(227), loop="wiggle"),
         img("comment_bubble", 540, 520, h=210, anchor="center", at=W(228), loop="float"),
     ],
     "sfx": [sfx("whoosh", W(221), -8), sfx("boing", W(225), -9), sfx("pop", W(226), -6), sfx("pop", W(228), -4)]},
]

numbers = [38, 77, 92, 106, 126, 149, 156]
storyboard = {
    "production_id": HERE.name,
    "fps": 30, "width": 1080, "height": 1920,
    "lead": 0.08, "tail": 0.8,
    "camera_default": {"zoom": [1.0, 1.03]},
    "captions": {"enabled": True, "size": 62, "y": 1415, "max_words": 3, "max_chars": 20, "keywords_idx": numbers},
    "footnote": {"text": "Simulation : 200 €/mois, 7 %/an, hors frais et impôts. Pas un conseil financier.",
                 "from": 40.3, "y": 1268, "size": 26},
    "music": {"file": "assets/music/curious_bed.mp3", "gain_db": -27, "duck": True},
    "scenes": scenes,
}
(HERE / "storyboard.json").write_text(json.dumps(storyboard, ensure_ascii=False, indent=1))
print(f"{len(scenes)} scenes -> {HERE / 'storyboard.json'}")
