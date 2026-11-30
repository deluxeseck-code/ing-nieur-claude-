#!/usr/bin/env python3
"""Épisode 2 « Le piège », calé sur la voix du narrateur (videos/separation/ep2/voix_off.mp3).

Temps relevés sur les sous-titres de la vidéo d'origine (à 0,5 s près).
Usage : python3 render_ep2.py
"""
import os, sys, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "momo-ep1"))
import render as r
import render_narrateur as rn  # personnages et réglages de l'épisode 1 (Bob, Grimaud, Gérard, Sarah)
from PIL import Image, ImageDraw

VOICE = os.path.join(HERE, "..", "separation", "ep2", "voix_off.mp3")
OUT = os.path.join(HERE, "salaire-de-bob-ep2_le-piege.mp4")
W, H = r.W, r.H

# ---------------------------------------------------------------- nouveaux décors
def bg_stage(im, d):
    r.vgrad(d, (10, 16, 40), (4, 6, 16))
    for i in range(10):  # projecteurs
        x = 120 + i * 95
        d.polygon([(x, 120), (x + 18, 120), (x + 90 - i * 18, 900), (x - 60 - i * 6, 900)], fill=(40, 70, 150))
    d.rectangle((170, 330, 910, 820), fill=(225, 235, 250))  # écran géant
    d.rectangle((150, 310, 930, 330), fill=(60, 60, 80))
    r.vgrad(d, (60, 70, 110), (20, 24, 40), 900, 1250)  # scène
    for row in range(6):  # sièges rouges
        y = 1300 + row * 105
        for k in range(14):
            x = k * 80 - (row % 2) * 40
            d.rounded_rectangle((x, y, x + 64, y + 80), radius=14, fill=(150 - row * 10, 20, 30))

def bg_corridor(im, d):
    r.vgrad(d, (70, 45, 25), (25, 15, 8))
    for i in range(8):  # perspective
        k = i / 8
        x0, x1 = 80 + k * 380, W - 80 - k * 380
        y0, y1 = 150 + k * 380, H - 300 - k * 520
        d.rectangle((x0, y0, x1, y0 + 10), fill=(240, 210, 150))
        d.line((x0, y0, x0, y1), fill=(40, 25, 12), width=8)
        d.line((x1, y0, x1, y1), fill=(40, 25, 12), width=8)
    r.vgrad(d, (150, 100, 60), (90, 55, 30), 1400, H)
    for k in range(6):  # tables avec coupes
        d.rectangle((200 + k * 40, 1450 - k * 30, 330 + k * 40, 1470 - k * 30), fill=(245, 240, 230))

def bg_street(im, d):
    r.vgrad(d, (10, 30, 40), (4, 12, 18))
    for i in range(9):
        x = i * 125
        d.rectangle((x, 100, x + 112, 1250), fill=(25 + i % 3 * 6, 60, 75))
        for y in range(120, 1250, 70):
            d.rectangle((x + 10, y, x + 100, y + 40), fill=(70, 120, 130) if random.random() > 0.5 else (35, 70, 85))
    r.vgrad(d, (30, 50, 60), (8, 16, 20), 1250, H)
    d.rounded_rectangle((560, 1180, 1040, 1330), radius=60, fill=(8, 8, 10))  # voiture noire
    d.rounded_rectangle((640, 1110, 940, 1220), radius=50, fill=(14, 14, 18))
    for x in (640, 960):
        d.ellipse((x - 40, 1290, x + 40, 1370), fill=(5, 5, 6))

r.BG_FUNCS.update(stage=bg_stage, corridor=bg_corridor, street=bg_street)

# ---------------------------------------------------------------- nouveaux personnages
GOLD = ((255, 215, 90), (50, 38, 10), (212, 160, 23))
r.CHARS["diane"] = dict(skin=(240, 205, 175), shirt=(200, 30, 40), inner=(25, 25, 28), pants=(30, 30, 34),
                        hair=(40, 30, 28), hairstyle="bob", badge=("9 000 000 €",) + GOLD, brows="smug")
r.CHARS["inv1"] = dict(skin=(225, 180, 140), shirt=(95, 70, 120), inner=(235, 225, 210), pants=(40, 35, 50),
                       hair=(170, 170, 175), hairstyle="short", glasses=True, moustache=True,
                       badge=("1 200 000 €",) + GOLD, brows="worried")
r.CHARS["inv3"] = dict(skin=(242, 201, 160), shirt=(40, 130, 90), inner=(245, 240, 235), pants=(40, 40, 48),
                       hair=(200, 80, 40), hairstyle="bob", badge=("1 800 000 €",) + GOLD, brows="worried")
r.CHARS["inv4"] = dict(skin=(110, 70, 45), shirt=(220, 180, 40), inner=(30, 30, 32), pants=(40, 40, 60),
                       hair=(20, 15, 12), hairstyle="short", badge=("2 500 000 €",) + GOLD, brows="worried")

# ---------------------------------------------------------------- incrustations
_prev_overlay = r.overlay_img
def overlay_img(kind):
    T = r.text_img
    if kind == "title":
        a = r.pill("LE PIÈGE", 40, r.WHITE, (190, 30, 35), (190, 30, 35), radius=8)
        b = T("ÉPISODE 2", 120, r.WHITE, stroke=6)
        im = Image.new("RGBA", (max(a.width, b.width), a.height + b.height + 10), (0, 0, 0, 0))
        im.alpha_composite(a, ((im.width - a.width) // 2, 0)); im.alpha_composite(b, ((im.width - b.width) // 2, a.height + 10))
        return im, 1300
    if kind == "idea":
        return r.card([(T("IDÉE N°31 : « ORIGINE »", 64, (30, 30, 30)), 0),
                       (T("L'appli qui montre qui a eu chaque idée", 44, (90, 90, 90), squeeze=0.72), 0),
                       (T("…", 40, (160, 160, 160)), 0),
                       (T("+ AFFICHE LE VRAI AUTEUR", 52, (190, 30, 35)), 0)], w=860, rot=-2), 360
    if kind == "screen":
        rows = [(T("ORIGINE · IDÉES VENDUES", 60, (120, 190, 255)), 0)]
        for name, amount in [("APPLI « BONJOUR »", "3 000 000 €"), ("MONTRE-SALAIRE", "2 400 000 €"),
                             ("CAFÉ AUTOMATIQUE", "900 000 €"), ("ROBOT-PHOTOCOPIEUR", "1 100 000 €")]:
            rows.append((T(f"{name}  ·  {amount}", 46, (235, 235, 240)), 0))
            rows.append((T("AUTEUR : BOB (STAGIAIRE, 0 €)", 34, (255, 90, 90)), 0))
        return r.card(rows, w=900, bg=(16, 26, 52), border=(60, 70, 110)), 300
    if kind == "endcard":
        return r.card([(T("ÉPISODE 3", 130, (240, 240, 240)), 0), (T("LA NOUVELLE PATRONNE", 60, (245, 197, 24)), 0),
                       (T("ABONNE-TOI POUR LA SUITE", 50, (240, 240, 240)), 0)],
                      w=880, bg=(14, 14, 18), border=(14, 14, 18)), 560
    return _prev_overlay(kind)
r.overlay_img = overlay_img
r._ov_cache.clear()

# ---------------------------------------------------------------- scénario
B, P, G, S, D = "momo", "delcourt", "gerard", "sandrine", "diane"
def anim(a, b, t0, t1): return dict(a=a, b=b, t0=t0, t1=t1)
GR12 = {"badges": {P: anim(12000, 12000, 0, 0)}}
B15 = {"banner": "15 000 €", "badges": {B: anim(15000, 15000, 0, 0)}}

SC = [
    (0.0, "openspace", [B], "title", None, None,
     [(0, "DANS CETTE *VILLE*,"), (1, "TON *SALAIRE*"), (1.5, "*S'AFFICHE*"), (2, "*AU-DESSUS* DE TA TÊTE."), (2.5, "*BOB* GAGNE 0 €.")]),
    (3.5, "stage", [P], None, None, None,
     [(0, "ET CE *SOIR*,"), (0.5, "IL *VA* FAIRE"), (1, "*PERDRE* DES MILLIONS"), (2, "À SON *PATRON*.")],
     {"badges": {P: anim(400000, 17512, 0.8, 2.2)}}),
    (6.0, "parvis", [B], "box", None, "smug",
     [(0, "*HIER* SOIR,"), (0.5, "*BOB* A GLISSÉ"), (1, "*UNE* IDÉE PIÉGÉE"), (2, "DANS *LA* BOÎTE"), (2.5, "À *IDÉES* DU"), (3, "*PATRON*.")]),
    (9.5, "boss", [P], None, None, None,
     [(0, "*GRIMAUD* OUVRE"), (1, "*L'ENVELOPPE*,"), (1.5, "ET *LIT* L'IDÉE"), (2, "DE *BOB*.")]),
    (12.0, "boss", [P], None, P, None,
     [(0, "*UNE* APPLICATION QUI"), (1, "*MONTRE* QUI A"), (2, "EU *CHAQUE* IDÉE"), (2.5, "*DE* L'ENTREPRISE ?"),
      (3.5, "*GÉNIAL*,"), (4, "JE *LA* PRÉSENTE"), (4.5, "*CE SOIR* AUX"), (5.5, "*INVESTISSEURS* !")]),
    (18.0, "boss", [], "idea", None, None,
     [(0, "*INVESTISSEURS* !"), (0.5, "MAIS IL *NE* LIT PAS LA"), (1, "*DERNIÈRE* LIGNE,"), (2, "ÉCRITE *EN* TOUT PETIT,"),
      (2.5, "*EXACTEMENT*"), (3, "*COMME* DANS LE"), (3.5, "*CONTRAT* DE BOB.")]),
    (22.5, "openspace", [S], None, S, None,
     [(0, "QU'EST-CE *QUE* TU"), (1, "AS MIS *DANS*"), (1.5, "CETTE *ENVELOPPE* ?")]),
    (25.0, "openspace", [B], None, B, "smug",
     [(0, "LA MÊME *CHOSE*"), (0.5, "QUE *LUI* DANS"), (1, "MON *CONTRAT* :"), (1.5, "*UNE* PETITE LIGNE"),
      (2.5, "QUE *PERSONNE* NE"), (3, "*LIT*.")]),
    (28.5, "openspace", [G], None, G, None,
     [(0, "*BOB* !"), (0.5, "CE *SOIR*,"), (1, "*GRANDE* PRÉSENTATION."), (2, "ET *TOI*,"), (2.5, "TU *SERS* LES"), (3, "PETITS *FOURS*.")]),
    (32.5, "corridor", [B], None, None, None,
     [(0, "LE *SOIR*,"), (0.5, "DANS LES *COULISSES*,"), (1.5, "BOB *ATTRAPE* UN"), (2, "*PLATEAU* DE CHAMPAGNE,"),
      (3, "AVEC *UN* GRAND"), (3.5, "*SOURIRE*.")]),
    (36.5, "corridor", [B], None, B, None,
     [(0, "ET TOI *QUI*"), (1, "*REGARDES*,")]),
    (38.0, "corridor", [B], "subscribe", B, None,
     [(0, "*ABONNE-TOI*,"), (0.5, "*PARCE* QUE CE SOIR,"), (1.5, "*MON* COMPTEUR VA"), (2.5, "*ENFIN* BOUGER !")]),
    (41.5, "stage", ["inv1", D, "inv3", "inv4"], None, None, None,
     [(0, "ENFIN *BOUGER* !"), (0.5, "DANS LA *SALLE*,"), (1, "*INVESTISSEURS*"), (1.5, "*ATTENDENT*,"),
      (2, "ET CHACUN *GAGNE*"), (3, "PLUS *D'UN* MILLION.")]),
    (45.5, "stage", [P], None, P, None,
     [(0, "*MESDAMES* ET MESSIEURS,"), (1, "VOICI MA *NOUVELLE*"), (2, "*INVENTION* : ORIGINE !")]),
    (49.0, "stage", [], "screen", None, None,
     [(0, "IL *APPUIE* SUR"), (0.5, "LE *BOUTON*,"), (1, "ET *SUR* L'ÉCRAN"), (1.5, "*GÉANT*,"), (2, "LA LISTE *DES*"),
      (2.5, "IDÉES DE *L'ENTREPRISE*"), (3, "*APPARAÎT*.")]),
    (52.5, "stage", ["inv1"], None, "inv1", None,
     [(0, "*30* IDÉES,"), (1, "ET *TOUTES*"), (1.5, "*VIENNENT*…"), (2, "D'UN *STAGIAIRE* À"), (3, "*0 €* ?")]),
    (56.0, "stage", [P], None, P, None,
     [(0, "C'EST *UNE* ERREUR !"), (1, "*COUPEZ* L'ÉCRAN,"), (1.5, "TOUT *DE* SUITE !")]),
    (58.5, "stage", [P], None, None, None,
     [(0, "UN *PAR* UN,"), (0.5, "*INVESTISSEURS*"), (1, "SE *LÈVENT* ET"), (1.5, "*QUITTENT* LA SALLE,"),
      (2.5, "ET LE *COMPTEUR*"), (3, "DE *GRIMAUD*"), (3.5, "*S'EFFONDRE*.")],
     {"badges": {P: anim(400000, 12000, 0.8, 3.6)}}),
    (62.5, "stage", [P], None, P, None,
     [(0, "QUI A *FAIT* ÇA ?"), (0.5, "*QUI* ?!")], GR12),
    (63.5, "stage", [B], None, B, "smug",
     [(0, "C'EST *MOI*,"), (0.5, "*MONSIEUR*."), (1, "*C'ÉTAIT* ÉCRIT EN"), (2, "TOUT *PETIT*"), (2.5, "EN *BAS* DE"), (3, "LA *PAGE*.")]),
    (67.0, "stage", [G], None, G, None,
     [(0, "*BOB* ?"), (0.5, "LE *STAGIAIRE* ?"), (1.5, "*IMPOSSIBLE* !")]),
    (69.5, "stage", [B, D], None, None, None,
     [(0, "MAIS *UNE* FEMME"), (0.5, "EN *TAILLEUR* ROUGE"), (1, "*S'AVANCE* VERS BOB,"), (2, "LA *SEULE*"),
      (2.5, "*INVESTISSEUSE*"), (3, "RESTÉE *DANS* LA"), (3.5, "*SALLE*.")]),
    (73.5, "stage", [D], None, D, None,
     [(0, "*30* IDÉES EN 3 ANS"), (0.5, "*SANS* ÊTRE PAYÉ…"), (1.5, "*BOB*,"), (2, "JE T'OFFRE *UN*"), (2.5, "*VRAI* SALAIRE.")]),
    (76.5, "stage", [B], None, None, None,
     [(0, "*ET* POUR LA"), (0.5, "*PREMIÈRE* FOIS DE"), (1.5, "SA *VIE*,"), (2, "LE *COMPTEUR* DE"), (2.5, "*BOB* BOUGE :"),
      (3, "0 €…"), (3.5, "*15 000 €*.")],
     {"banner": "15 000 €", "badges": {B: anim(0, 15000, 1.8, 3.6)}}),
    (80.5, "stage", [B], None, B, None,
     [(0, "*15 000* ?"), (0.5, "*PAR* AN ?")], B15),
    (82.0, "stage", [D], None, D, None,
     [(0, "PAR *MOIS*,"), (0.5, "*ON* COMMENCE LUNDI.")], {"banner": "15 000 €"}),
    (84.0, "stage", [S], None, S, None,
     [(0, "*BOB* !"), (0.5, "TU AS *RÉUSSI* !")], {"banner": "15 000 €"}),
    (85.5, "street", [D], None, None, None,
     [(0, "MAIS *DEHORS*,"), (0.5, "EN *MONTANT* DANS"), (1, "*SA* VOITURE NOIRE,"), (2, "*DIANE* PASSE UN APPEL"),
      (3, "À *VOIX* BASSE.")], {"banner": "15 000 €"}),
    (89.5, "street", [D], None, D, None,
     [(0, "C'EST *FAIT*."), (0.5, "*GRIMAUD*"), (1, "*TRAVAILLE* POUR MOI,"), (1.5, "ET IL NE"), (2, "SAIT *TOUJOURS* PAS"),
      (2.5, "*LIRE* UN CONTRAT."), (3.5, "BOB VIENT *ENFIN*"), (4.5, "D'AVOIR *UN* SALAIRE.")], {"banner": "15 000 €"}),
    (94.5, "street", [B], None, B, None,
     [(0, "*ALORS* TOI,"), (0.5, "*TU* CROIS QUE"), (1, "*DIANE* VA LE"), (2, "PIÉGER *AUSSI* ?"), (2.5, "ABONNE-TOI *POUR LA SUITE*")],
     B15),
    (97.5, "night", [], "endcard", None, None, [(0, " ")]),
]

if __name__ == "__main__":
    rn.run(SC, VOICE, OUT)
