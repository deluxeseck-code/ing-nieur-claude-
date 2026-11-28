#!/usr/bin/env python3
"""
Construit edit.json + 08_subtitles.srt pour « Ponzi : 50 % en 45 jours ».
Le timing vient de tools/timeline.py : ESTIMÉ tant que ta voix n'est pas transcrite,
RÉEL dès que 08_subtitles.words.json existe (après tools/transcribe.py). Relancer ce
script après l'enregistrement suffit à recaler toute la vidéo.

    python3 projects/2026-11-28_ponzi-50-pourcent/build_edit.py
"""
import glob, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from timeline import Timeline

SLUG = os.path.basename(HERE)
GROUND = 1150  # ligne des pieds
tl = Timeline(HERE)


# Images remplacées par des poses déjà validées (banque assets/character_refs/poses) : pas de génération
POSES = {
    15: "../../assets/character_refs/poses/joey_05_panique_cut.png",
    17: "../../assets/character_refs/poses/oggy_06_effondre_cut.png",
    26: "../../assets/character_refs/poses/oggy_08_mefiant_cut.png",
    23: "../../assets/character_refs/poses/marky_06_explique_cut.png",
    25: "../../assets/character_refs/poses/joey_04_faux_gentil_cut.png",  # IMG25 reçue tronquée
    22: "../../assets/character_refs/poses/marky_02_pas_impressionne_cut.png",  # PROVISOIRE : IMG22 reçue coupée à la taille
}


def img(i, x, h, y=GROUND, anchor="bottom", **kw):
    d = {"type": "image", "src": POSES.get(i, f"layers/IMG{i:02d}_cut.png"), "x": x, "y": y, "h": h, "anchor": anchor}
    d.update(kw)
    return d


def txt(t, x=540, y=420, size=64, color="ink", weight=800, **kw):
    d = {"type": "text", "text": t, "x": x, "y": y, "size": size, "color": color, "weight": weight}
    d.update(kw)
    return d


def pict(x, y, at=None, h=120, **kw):  # pictogramme « personne »
    return img(8, x, h, y=y, at=at, **kw)


# ------------------------------------------------------------------ scènes
# Chaque scène : déclencheur (premiers mots de la phrase), calques (« at » = mot déclencheur du calque)
S = []


def scene(trigger, layers, camera=None, transition="cut", sfx=None):
    S.append({"trigger": trigger, "layers": layers, "camera": camera, "transition": transition, "sfx": sfx or []})


Z = lambda f=(540, 900), z=1.06: {"zoom_from": 1.0, "zoom_to": z, "focus": list(f)}

# --- G01 L'OFFRE
scene("Joey promet à Oggy", [
    img(1, 330, 420, enter="slide_right", bob=True),
    img(2, 760, 600, at="à Oggy", enter="pop", bob=True, flip=True),
    txt("?!", x=760, y=470, size=90, color="loss", at="impossible", enter="pop"),
], camera=Z((540, 900)), sfx=[("à Oggy", "pop")])
scene("cinquante pour cent de bénéfice", [
    img(1, 330, 420, enter="none"), img(2, 760, 600, enter="none", flip=True),
    txt("+50\u00a0%", y=360, size=150, color="gain", enter="pop"),
    txt("en 45\u00a0jours", y=500, size=70, at="en quarante-cinq", enter="pop"),
], camera=Z((540, 700), 1.05), sfx=[("cinquante", "ding")])
scene("Oggy hésite", [
    img(3, 360, 600, enter="none", wiggle=True, wiggle_deg=2),
    img(4, 780, 420, at="puis lui confie", enter="slide_left"),
    txt("100\u00a0€", x=560, y=520, size=100, at="cent euros", enter="pop"),
], sfx=[("cent euros", "pop")])
scene("Quarante-cinq jours plus tard", [
    txt("45\u00a0jours plus tard", y=860, size=84, enter="pop"),
], transition="fade")
scene("Joey lui rend", [
    img(5, 330, 420, enter="slide_right"),
    img(6, 770, 600, at="cent cinquante", enter="pop"),
    {"type": "counter", "from": 100, "to": 150, "suffix": "\u00a0€", "x": 540, "y": 420, "size": 120, "color": "gain",
     "weight": 800, "at": "cent cinquante", "count_dur": 0.6},
], sfx=[("cent cinquante", "ding")])
scene("Oggy n'en revient pas", [
    img(6, 540, 680, enter="none", hop=True, hop_amp=30),
    txt("+50\u00a0€", y=380, size=130, color="gain", enter="pop"),
], camera=Z((540, 850), 1.08))
scene("Alors il en parle", [
    img(7, 300, 600, enter="pop"),
    *[pict(620 + 110 * (k % 4), 760 + 170 * (k // 4), at="voisins", h=150, **{"in_offset": 0.08 * k}) for k in range(8)],
], sfx=[("voisins", "pop")])
scene("Le lendemain", [
    img(9, 860, 420, y=760, enter="pop"),
    txt("le lendemain", y=300, size=60, enter="pop"),
    *[pict(760 - 95 * k, 800, at="file d'attente", h=130, **{"in_offset": 0.06 * k}) for k in range(8)],
    *[pict(100 + 95 * k, 1080, at="fait le tour", h=130, **{"in_offset": 0.06 * k}) for k in range(9)],
], camera={"zoom_from": 1.08, "zoom_to": 1.0, "focus": [540, 900]})

# --- G02 LE MÉCANISME
scene("Sauf que Joey", [
    img(10, 360, 520, enter="pop", wiggle=True, wiggle_deg=3),
    img(11, 780, 380, at="jamais rien", enter="pop"),
    txt("0\u00a0€ investi", x=780, y=560, size=72, color="loss", at="rien investi", enter="pop"),
], sfx=[("jamais", "buzz")])
scene("Les cinquante euros d'Oggy", [
    img(6, 180, 420, enter="pop"),
    img(5, 540, 330, at="sortent", enter="pop"),
    img(12, 900, 380, at="nouveaux", enter="slide_left"),
    txt("nouveau", x=900, y=640, size=48, at="nouveaux", enter="pop"),
    {"type": "arrow", "from": [820, 980], "to": [640, 980], "color": "info", "width": 16, "at": "poche"},
    {"type": "arrow", "from": [440, 980], "to": [280, 980], "color": "info", "width": 16, "at": "poche", "in_offset": 0.4},
    txt("50\u00a0€", x=360, y=640, size=72, color="gain", at="cinquante euros", enter="pop"),
], sfx=[("poche", "whoosh")])
scene("C'est tout le secret", [
    txt("les premiers", x=270, y=560, size=56, at="les premiers", enter="pop"),
    *[pict(170 + 100 * k, 760, at="les premiers", h=140) for k in range(3)],
    txt("les suivants", x=810, y=560, size=56, at="suivants", enter="pop"),
    *[pict(690 + 85 * k, 760, at="suivants", h=140, **{"in_offset": 0.05 * k}) for k in range(4)],
    {"type": "arrow", "from": [660, 900], "to": [440, 900], "color": "info", "width": 18, "at": "l'argent des"},
    img(13, 550, 120, y=980, anchor="center", at="l'argent des", enter="pop"),
])
scene("Et chaque client satisfait", [
    img(14, 400, 620, enter="pop", hop=True, hop_amp=20),
    txt("meilleur vendeur", x=560, y=380, size=66, at="meilleur vendeur", enter="pop"),
], camera=Z((500, 850), 1.06))

# --- G03 LA PYRAMIDE ET L'EFFONDREMENT
ROW = lambda n, y, at, h=70: [pict(540 + (k - (n - 1) / 2) * 62, y, at=at, h=h, **{"in_offset": 0.03 * k}) for k in range(n)]
scene("Le problème, c'est que", [
    img(15, 540, 300, y=560, enter="drop", shake=True),
    *ROW(4, 720, "cent clients"),
    txt("100", x=900, y=680, size=56, at="cent clients", enter="pop"),
    *ROW(6, 840, "cent cinquante"),
    txt("150", x=980, y=800, size=56, color="loss", at="cent cinquante", enter="pop"),
], sfx=[("cent cinquante", "tick")])
PYR = ROW(4, 720, None) + ROW(6, 840, None)
for L in PYR:
    L["enter"] = "none"
scene("Puis deux cent vingt-cinq", [
    img(15, 540, 300, y=560, enter="none"), *PYR, *ROW(9, 960, "deux cent"),
    txt("225", x=1000, y=920, size=56, color="loss", enter="pop"),
], camera={"zoom_from": 1.0, "zoom_to": 0.98, "focus": [540, 900]}, sfx=[("deux cent", "tick")])
PYR2 = PYR + [dict(L, enter="none") for L in ROW(9, 960, None)]
scene("Puis plus de trois cents", [
    img(15, 540, 300, y=560, enter="none", shake=True), *PYR2, *ROW(14, 1080, "trois cents", h=66),
    txt("+\u00a0de 300", x=540, y=1180, size=60, color="loss", enter="pop"),
], sfx=[("trois cents", "tick")])
scene("Au bout de vingt tours", [
    img(16, 540, 760, y=1180, enter="grow", enter_dur=0.6),
    txt("après 20\u00a0tours", y=300, size=58, enter="pop"),
    {"type": "counter", "from": 0, "to": 300000, "prefix": "+ de ", "suffix": "", "x": 540, "y": 400, "size": 100,
     "color": "loss", "weight": 800, "at": "trois cent mille", "count_dur": 0.9},
    txt("nouveaux clients", y=490, size=52, at="trois cent mille", enter="pop"),
], camera={"zoom_from": 1.12, "zoom_to": 1.0, "focus": [540, 900]}, sfx=[("trois cent mille", "buzz")])
scene("Un jour, plus personne", [
    img(9, 540, 480, y=900, enter="none", bob=True),
    txt("…", y=420, size=120, enter="fade"),
], transition="fade")
scene("et tout s'écroule", [
    img(16, 540, 760, y=1180, enter="none", shake=True, shake_amp=24, shake_dur=0.5,
        move={"dy": 900, "from": 0.35, "to": 1.2}, rotate=0),
], sfx=[("s'écroule", "buzz")])
scene("Oggy, qui avait tout réinvesti", [
    img(17, 540, 560, enter="drop"),
    txt("0\u00a0€", y=420, size=140, color="loss", at="perd tout", enter="pop"),
], camera=Z((540, 900), 1.06))
scene("Joey, lui, est déjà loin", [
    img(18, 260, 400, enter="none", move={"dx": 1000, "from": 0.4, "to": 1.6}),
], sfx=[("déjà loin", "whoosh")])

# --- G04 HISTOIRE VRAIE
scene("Cette histoire est vraie", [
    txt("HISTOIRE VRAIE", y=900, size=96, enter="pop"),
], transition="fade", sfx=[("vraie", "ding")])
scene("En mille neuf cent vingt", [
    txt("1920", y=380, size=90, enter="pop"),
    txt("Boston", y=480, size=64, at="à Boston", enter="pop"),
    img(19, 540, 620, at="un homme", enter="fade", enter_dur=0.4),
])
scene("cinquante pour cent en quarante-cinq", [
    img(19, 540, 620, enter="none"),
    txt("+50\u00a0%", y=340, size=150, color="gain", enter="pop"),
    txt("en 45\u00a0jours", y=480, size=70, at="quarante-cinq jours", enter="pop"),
], camera=Z((540, 800), 1.05), sfx=[("cinquante", "ding")])
scene("Son prétexte", [
    img(20, 270, 300, y=860, anchor="center", at="coupons postaux", enter="pop"),
    txt("coupon-réponse", x=270, y=660, size=46, at="coupons postaux", enter="pop"),
    txt("Europe", x=270, y=1060, size=58, at="en Europe", enter="pop"),
    {"type": "arrow", "from": [440, 860], "to": [640, 860], "color": "info", "width": 18, "at": "échangés"},
    img(21, 820, 360, y=860, anchor="center", at="plus de timbres", enter="pop"),
    txt("États-Unis", x=820, y=1060, size=58, at="aux États-Unis", enter="pop"),
], sfx=[("coupons postaux", "pop"), ("plus de timbres", "pop")])
scene("Jusqu'à ce qu'un journaliste", [
    img(22, 420, 640, enter="slide_right"),
    txt("Clarence Barron", x=600, y=380, size=60, at="Clarence Barron", enter="pop"),
    txt("journaliste financier", x=600, y=460, size=44, color="muted", at="Clarence Barron", enter="pop"),
])
scene("Pour justifier tout cet argent", [
    img(23, 230, 480, enter="pop"),
    {"type": "box", "x": 580, "y": 880, "w": 220, "h": 520, "fill": "muted", "border": 6, "at": "cent soixante"},
    {"type": "counter", "from": 0, "to": 160000000, "x": 600, "y": 480, "size": 66, "color": "ink", "weight": 800,
     "at": "cent soixante", "count_dur": 0.8},
    txt("coupons nécessaires", x=600, y=555, size=40, at="cent soixante", enter="pop"),
], sfx=[("cent soixante", "tick")])
scene("Il n'en circulait", [
    img(23, 230, 480, enter="none"),
    {"type": "box", "x": 580, "y": 880, "w": 220, "h": 520, "fill": "muted", "border": 6, "enter": "none"},
    txt("160\u202f000\u202f000", x=600, y=480, size=66, enter="none"),
    {"type": "box", "x": 830, "y": 1137, "w": 60, "h": 6, "fill": "loss", "color": "loss", "border": 3, "at": "vingt-sept mille"},
    txt("env. 27\u202f000", x=830, y=960, size=52, color="loss", at="vingt-sept mille", enter="pop"),
    {"type": "arrow", "from": [830, 1000], "to": [830, 1115], "color": "loss", "width": 12, "at": "vingt-sept mille", "in_offset": 0.2},
], sfx=[("vingt-sept mille", "buzz")])
scene("Quelques semaines plus tard", [
    img(19, 400, 620, enter="none", move={"dy": 40, "from": 0.2, "to": 0.6}),
    img(24, 760, 260, y=900, anchor="center", at="tout s'effondrait", enter="drop"),
    txt("août\u00a01920", y=380, size=72, enter="pop"),
], sfx=[("s'effondrait", "buzz")])
scene("Cet homme s'appelait", [
    img(19, 540, 560, enter="none"),
    txt("CHARLES PONZI", y=380, size=96, at="Charles Ponzi", enter="pop"),
], camera=Z((540, 700), 1.06))
scene("Et depuis, cette arnaque", [
    img(16, 540, 600, y=1150, enter="pop"),
    txt("la « pyramide de Ponzi »", y=420, size=64, at="porte son nom", enter="pop"),
])

# --- G05 CONCLUSION
scene("La prochaine fois", [
    img(25, 540, 640, enter="pop"),
    txt("gain énorme", y=320, size=72, color="gain", at="gain énorme", enter="pop"),
    txt("+ garanti", y=410, size=72, color="gain", at="et garanti", enter="pop"),
])
scene("pose une seule question", [
    img(26, 540, 640, enter="pop"),
    txt("D'où vient vraiment l'argent ?", y=380, size=66, at="d'où vient", enter="none", reveal="words", word_dur=0.22),
], camera=Z((540, 820), 1.08))


# Affichage des sous-titres : dit en lettres -> affiché en chiffres
NB = "\u00a0"  # espace insécable : un nombre et son unité ne sont jamais coupés
DISPLAY = [
    ("cinquante pour cent", f"50{NB}%"), ("quarante-cinq jours", f"45{NB}jours"), ("Quarante-cinq jours", f"45{NB}jours"),
    ("cent cinquante euros", f"150{NB}€"), ("cent euros", f"100{NB}€"), ("cinquante euros", f"50{NB}€"),
    ("cent cinquante nouveaux", f"150{NB}nouveaux"), ("cent clients", f"100{NB}clients"), ("deux cent vingt-cinq", "225"),
    ("trois cent mille", f"300{NB}000"), ("trois cents", "300"), ("vingt tours", f"20{NB}tours"),
    ("mille neuf cent vingt", "1920"), ("cent soixante millions", f"160{NB}millions"), ("vingt-sept mille", f"27{NB}000"),
]

# ------------------------------------------------------------------ assemblage
def build():
    tl.cursor = 0
    starts = []
    for sc in S:
        starts.append(max(0.0, tl.at(sc["trigger"]) - 0.08))
    starts[0] = 0.0
    end_all = tl.duration
    scenes, sfx = [], []
    for i, sc in enumerate(S):
        st, en = starts[i], (starts[i + 1] if i + 1 < len(S) else end_all)
        tl.cursor = max(0, [k for k, w in enumerate(tl.words) if w["s"] >= st - 0.01][0] if st > 0 else 0)
        layers = []
        for L in sc["layers"]:
            L = dict(L)
            at, off = L.pop("at", None), L.pop("in_offset", 0.0)
            t_in = (tl.at(at, advance=False) - st) if at else 0.0
            L["in"] = round(max(0.0, t_in + off), 3)
            layers.append(L)
        d = {"id": i + 1, "trigger": sc["trigger"], "start": round(st, 3), "end": round(en, 3),
             "transition_in": sc["transition"], "layers": layers}
        if sc["camera"]:
            d["camera"] = sc["camera"]
        scenes.append(d)
        for at, name in sc["sfx"]:
            sfx.append({"t": round(tl.at(at, advance=False), 3), "src": f"../../assets/sfx/{name}.wav",
                        "gain_db": -16 if name != "tick" else -18})
    voice = sorted(glob.glob(os.path.join(ROOT, "voiceovers", SLUG + ".*")))
    edit = {
        "_note": ("TIMING RÉEL (voix transcrite)" if tl.real else
                  "TIMING ESTIMÉ (≈180 mots/min) — relancer build_edit.py après tools/transcribe.py"),
        "fps": 30, "background": "white",
        "audio": os.path.relpath(voice[0], HERE) if voice else None,
        "subtitles": "08_subtitles.srt", "subtitles_burn": True,
        "subtitle_style": {"size": 56, "y": 1330, "color": "ink", "stroke": 7},
        "duration": None if voice else round(end_all, 2),
        "sfx": sfx, "scenes": scenes,
    }
    json.dump(edit, open(os.path.join(HERE, "edit.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    tl.write_srt(os.path.join(HERE, "08_subtitles.srt"), DISPLAY)
    print(f"edit.json : {len(scenes)} scènes, durée ≈ {end_all:.1f}s, timing {'RÉEL' if tl.real else 'ESTIMÉ'}"
          f", audio={'oui' if voice else 'non'}")
    # contrôle de rythme : plus long intervalle sans nouveauté à l'écran (début de scène ou apparition de calque)
    ev = sorted({round(s["start"] + L["in"], 2) for s in scenes for L in s["layers"]} | {s["start"] for s in scenes} | {end_all})
    holes = [(round(a, 1), round(b - a, 2)) for a, b in zip(ev, ev[1:]) if b - a > 4.0]
    print("rythme : plus long intervalle sans nouveauté =", round(max(b - a for a, b in zip(ev, ev[1:])), 2), "s",
          ("⚠️ " + str(holes)) if holes else "✅")


if __name__ == "__main__":
    build()
