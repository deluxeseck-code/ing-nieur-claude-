#!/usr/bin/env python3
"""Épisode 5 « Les impôts », calé sur la voix du narrateur, version avec effets renforcés (fx.py).

Temps relevés sur les sous-titres de la vidéo d'origine (à 0,5 s près).
Usage : python3 render_ep5.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
for sub in ("momo-ep4", "momo-ep3", "momo-ep2", "momo-ep1"):
    sys.path.insert(0, os.path.join(HERE, "..", sub))
import render as r
import render_ep4  # noqa: F401  (décors, personnages et écrans des épisodes précédents)
import fx
from PIL import Image

VOICE = os.path.join(HERE, "..", "separation", "ep5", "voix_off.mp3")
OUT = os.path.join(HERE, "salaire-de-bob-ep5_les-impots.mp4")

# ---------------------------------------------------------------- personnages
GOLD, GREY, GREEN, RED = (r.BADGE_STYLES[k] for k in ("gold", "grey", "green", "red"))
r.CHARS["diane"]["badge"] = ("6 000 000 €",) + GOLD
r.CHARS["delcourt"]["badge"] = ("0 €",) + RED
r.CHARS["sandrine"]["badge"] = ("15 000 €",) + GREEN
r.CHARS["milliard"] = dict(skin=(240, 210, 180), shirt=(235, 230, 220), inner=(25, 25, 28), pants=(30, 30, 34),
                           hair=(230, 200, 90), hairstyle="short", badge=("1 000 000 000 €",) + GOLD, brows="smug")

# ---------------------------------------------------------------- incrustations
_prev_overlay = r.overlay_img
def overlay_img(kind):
    T = r.text_img
    if kind == "title":
        a = r.pill("LES IMPÔTS", 40, r.WHITE, (190, 30, 35), (190, 30, 35), radius=8)
        b = T("ÉPISODE 5", 120, r.WHITE, stroke=6)
        im = Image.new("RGBA", (max(a.width, b.width), a.height + b.height + 10), (0, 0, 0, 0))
        im.alpha_composite(a, ((im.width - a.width) // 2, 0)); im.alpha_composite(b, ((im.width - b.width) // 2, a.height + 10))
        return im, 1300
    if kind == "report":
        return r.card([(T("IMPÔTS · SIGNALEMENT", 64, (30, 50, 110)), 0),
                       (T("PERSONNE SIGNALÉE : BOB", 50, (40, 40, 40)), 0),
                       (T("MOTIF : 5 MILLIONS EN 1 SOIR", 50, (40, 40, 40)), 0),
                       (T("SIGNÉ PAR : DIANE", 66, (200, 30, 40)), 0)], w=880, rot=-2), 330
    if kind == "accounts":
        return r.card([(T("ANNEXE 12 · COMPTES DE DIANE", 58, (30, 50, 110)), 0),
                       (T("COMPTE COURANT · 12 000 €", 48, (40, 40, 40)), 0),
                       (T("ASSURANCE VIE · 40 000 €", 48, (40, 40, 40)), 0),
                       (T("COMPTE SECRET · ÎLES CAÏMANS", 50, (200, 30, 40)), 0),
                       (T("6 000 000 €", 100, (200, 30, 40)), 0)], w=900, rot=2), 300
    if kind == "endcard":
        return r.card([(T("ÉPISODE 6", 130, (240, 240, 240)), 0), (T("LE MILLIARDAIRE", 64, (245, 197, 24)), 0),
                       (T("ABONNE-TOI POUR LA SUITE", 50, (240, 240, 240)), 0)],
                      w=880, bg=(14, 14, 18), border=(14, 14, 18)), 560
    return _prev_overlay(kind)
r.overlay_img = overlay_img
r._ov_cache.clear()

# ---------------------------------------------------------------- scénario
B, P, S, D, F, M = "momo", "delcourt", "sandrine", "diane", "fisc", "milliard"
def anim(a, b, t0=0.0, t1=0.0): return dict(a=a, b=b, t0=t0, t1=t1)

SC = [
    (0.0, "boss", [B], "title", None, None,
     [(0, "BOB A *GAGNÉ*"), (0.5, "5 *MILLIONS* EN"), (1, "*UNE* SOIRÉE."), (1.5, "*MAIS* CE MATIN,"), (2, "*UN* HOMME DES"),
      (3, "IMPÔTS *VIENT* LUI"), (3.5, "EN *PRENDRE* LA"), (4, "*MOITIÉ*.")],
     {"badges": {B: anim(5_000_000, 2_500_000, 3.0, 4.2)}}),
    (4.5, "stage", [B, D], None, None, None,
     [(0, "*HIER* SOIR,"), (0.5, "BOB A *FAIT*"), (1, "TOMBER SA *PATRONNE*"), (1.5, "*GRÂCE* À UNE"), (2, "*LIGNE* CACHÉE DANS"),
      (3, "SON *CONTRAT*.")]),
    (8.0, "boss", [B, F], None, None, None,
     [(0, "MAIS *CE* MATIN,"), (0.5, "*L'HOMME* EN COSTUME"), (1.5, "GRIS POSE *UN*"), (2, "DOSSIER *ÉNORME* SUR"),
      (2.5, "*LE* BUREAU DE"), (3, "*BOB*.")], {"sfx": [(2.1, "boom"), (2.1, "paper")]}),
    (11.5, "boss", [F], None, F, None,
     [(0, "5 *MILLIONS* EN"), (0.5, "UNE *SOIRÉE*,"), (1.5, "*MONSIEUR* BOB."), (2, "*L'ÉTAT* EN VEUT"), (3, "LA *MOITIÉ*.")]),
    (15.0, "boss", [B], None, B, "worried",
     [(0, "*LA* MOITIÉ ?"), (1, "MAIS *J'AI* TRAVAILLÉ"), (2, "3 *ANS* POUR"), (2.5, "*0 €* !")], {"impact": True}),
    (18.0, "boss", [F], None, F, None,
     [(0, "0 € !"), (0.5, "*JUSTEMENT*."), (1, "0 *€* PENDANT"), (2, "3 *ANS*,"), (2.5, "ÇA *AUSSI*,"), (3, "C'EST *TRÈS* SUSPECT.")]),
    (22.5, "boss", [B], None, None, "worried",
     [(0, "BOB *SIGNE*,"), (0.5, "ET *SON* COMPTEUR"), (1.5, "SE COUPE *EN*"), (2, "DEUX : 5")],
     {"badges": {B: anim(5_000_000, 3_200_000, 1.5, 2.5)}, "sfx": [(0.1, "paper")]}),
    (25.0, "boss", [B], None, None, "worried",
     [(0, "*MILLIONS*…"), (0.5, "2,5 *MILLIONS*.")],
     {"banner": "2 500 000 €", "badges": {B: anim(3_200_000, 2_500_000, 0, 0.5)}}),
    (26.0, "boss", [S], None, S, None,
     [(0, "*BOB*,"), (0.5, "QUI A *ENVOYÉ*"), (1, "*LES* IMPÔTS CHEZ TOI"), (2, "LE *LENDEMAIN* DE"), (3, "TA *VICTOIRE* ?")]),
    (29.5, "boss", [B], None, B, "smug",
     [(0, "*BONNE* QUESTION,"), (1, "*SARAH*."), (1.5, "ET LA *RÉPONSE*"), (2, "EST *SÛREMENT* DANS"), (3, "CE *DOSSIER*.")]),
    (33.0, "boss", [B], None, B, None,
     [(0, "ET *TOI* QUI"), (0.5, "*REGARDES*,")]),
    (34.0, "boss", [B], "subscribe", B, None,
     [(0, "*ABONNE-TOI*,"), (0.5, "*PARCE* QUE DANS"), (1, "*CE* DOSSIER,"), (2, "*UN* NOM QUE"), (2.5, "*TU* CONNAIS TRÈS"), (3.5, "*BIEN*.")]),
    (38.0, "boss", [], "report", None, None,
     [(0, "BOB *OUVRE* LE DOSSIER,"), (0.5, "ET EN *BAS*"), (1, "DE LA *PREMIÈRE* PAGE,"), (2, "IL *TROUVE* LA"),
      (2.5, "*SIGNATURE* DE LA"), (3, "*PERSONNE* QUI L'A ENVOYÉ :")], {"sfx": [(2.6, "boom")]}),
    (42.0, "boss", [B], None, B, "smug",
     [(0, "*DIANE*,"), (0.5, "*ÉVIDEMMENT*."), (1, "*MAIS* ELLE A"), (1.5, "*FAIT* UNE ERREUR"), (2.5, ": *ELLE* NE"),
      (3, "LIT *JAMAIS* JUSQU'AU"), (4, "*BOUT*.")]),
    (46.5, "boss", [], "accounts", None, None,
     [(0, "À LA *DERNIÈRE*"), (0.5, "*PAGE*,"), (1, "*DIANE* A JOINT"), (1.5, "SES *PROPRES* COMPTES"), (2, "PAR *ERREUR*,"),
      (2.5, "*AVEC* UN COMPTE"), (3.5, "SECRET AUX *ÎLES*"), (4, "*CAÏMANS*.")], {"sfx": [(3.0, "kaching")]}),
    (51.0, "boss", [B], None, B, "smug",
     [(0, "*MONSIEUR*…"), (0.5, "VOUS *AVEZ* LU"), (1, "LA *DERNIÈRE* PAGE ?")]),
    (53.0, "boss", [F], None, F, None,
     [(0, "6 *MILLIONS* CACHÉS"), (1, "AUX ÎLES *CAÏMANS*…"), (1.5, "*MADAME* DIANE VA"), (2.5, "AVOIR *DE* MES"), (3, "*NOUVELLES*.")]),
    (56.5, "darktower", [D], None, None, None,
     [(0, "*UNE* HEURE PLUS TARD,"), (1, "*L'HOMME* DES IMPÔTS"), (2, "*ENTRE* CHEZ DIANE,"), (2.5, "*ET* SON COMPTEUR"),
      (3.5, "*S'EFFONDRE* : 6"), (4, "*MILLIONS*…"), (4.5, "0.")],
     {"badges": {D: anim(6_000_000, 0, 2.6, 4.6)}}),
    (61.5, "darktower", [D], None, D, None,
     [(0, "C'EST *ENCORE* TOI ?!")], {"badges": {D: anim(0, 0)}, "impact": True}),
    (62.5, "boss", [B], None, None, "smug",
     [(0, "ET POUR *AVOIR*"), (0.5, "*SIGNALÉ* LA FRAUDE,"), (1.5, "L'ÉTAT *VERSE* UNE")],
     {"badges": {B: anim(2_500_000, 2_800_000, 1.5, 2.0)}}),
    (64.5, "boss", [B], None, None, "smug",
     [(0, "*RÉCOMPENSE* À BOB"), (1, ": *600 000 €*.")],
     {"banner": "3 100 000 €", "badges": {B: anim(2_800_000, 3_100_000, 0, 0.6)}}),
    (66.0, "boss", [P], None, P, None,
     [(0, "*BOB*…"), (0.5, "*MAINTENANT* QUE TU"), (1, "ES *RICHE*,"), (1.5, "TU *POURRAIS* ME"), (2.5, "PAYER *UN* PEU ?")]),
    (69.5, "boss", [B], None, B, "smug",
     [(0, "*BIEN* SÛR,"), (0.5, "*GRIMAUD*."), (1, "*1 000 €*"), (1.5, "PAR *MOIS*."), (2, "ET *CETTE* FOIS,"),
      (3, "C'EST *ÉCRIT* EN"), (3.5, "*GROS*.")]),
    (73.5, "street", [D], None, None, None,
     [(0, "MAIS LE *SOIR*,"), (1, "DANS LA *RUE*,"), (1.5, "DIANE *REÇOIT* UN"), (2, "*APPEL* D'UN NUMÉRO"), (3, "*MASQUÉ*.")],
     {"badges": {D: anim(0, 0)}, "phone": True}),
    (77.0, "boss", [M], None, M, None,
     [(0, "*MADAME*,"), (0.5, "*VOUS* VOULEZ VOUS"), (1.5, "*VENGER* DE BOB ?"), (2.5, "*MOI* AUSSI."), (3, "*ET* MOI,"),
      (3.5, "J'AI *UN* MILLIARD.")], {"impact": True}),
    (82.0, "boss", [B], None, None, "worried",
     [(0, "BOB A *MAINTENANT*…"), (1, "MAIS UN *MILLIARDAIRE*"), (2, "VEUT *SA* PEAU."), (2.5, "*ALORS* TOI,"),
      (3, "TU *CROIS* QU'IL"), (3.5, "VA *S'EN* SORTIR ?"), (4, "ABONNE-TOI *POUR LA SUITE*")]),
    (86.5, "night", [], "endcard", None, None, [(0, " ")]),
]

# bandeau et compteur de Bob par défaut selon le moment de l'histoire
SC = [row if len(row) > 7 else row + ({},) for row in SC]
for row in SC:
    st, extra = row[0], row[7]
    if st < 25.0:
        extra.setdefault("banner", "5 000 000 €"); bob = 5_000_000
    elif st < 64.5:
        extra.setdefault("banner", "2 500 000 €"); bob = 2_500_000
    else:
        extra.setdefault("banner", "3 100 000 €"); bob = 3_100_000
    extra.setdefault("badges", {}).setdefault(B, anim(bob, bob))

if __name__ == "__main__":
    fx.run_fx(SC, VOICE, OUT)
