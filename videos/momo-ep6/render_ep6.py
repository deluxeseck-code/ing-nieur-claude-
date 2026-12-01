#!/usr/bin/env python3
"""Épisode 6 « Le milliardaire », calé sur la voix du narrateur, avec effets renforcés (fx.py).

Temps relevés sur les sous-titres de la vidéo d'origine (à 0,5 s près).
Usage : python3 render_ep6.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
for sub in ("momo-ep5", "momo-ep4", "momo-ep3", "momo-ep2", "momo-ep1"):
    sys.path.insert(0, os.path.join(HERE, "..", sub))
import render as r
import render_ep5  # noqa: F401  (décors, personnages et écrans des épisodes précédents)
import fx
from PIL import Image

VOICE = os.path.join(HERE, "..", "separation", "ep6", "voix_off.mp3")
OUT = os.path.join(HERE, "salaire-de-bob-ep6_le-milliardaire.mp4")

GOLD, GREY, GREEN, RED = (r.BADGE_STYLES[k] for k in ("gold", "grey", "green", "red"))
r.CHARS["diane"]["badge"] = ("1 €",) + GREY
r.CHARS["delcourt"]["badge"] = ("1 000 €",) + GREY
r.CHARS["sandrine"]["badge"] = ("15 000 €",) + GREEN
r.CHARS["milliard"]["badge"] = ("1 000 000 000 €",) + GOLD

_prev_overlay = r.overlay_img
def overlay_img(kind):
    T = r.text_img
    if kind == "title":
        a = r.pill("LE MILLIARDAIRE", 40, r.WHITE, (190, 30, 35), (190, 30, 35), radius=8)
        b = T("ÉPISODE 6", 120, r.WHITE, stroke=6)
        im = Image.new("RGBA", (max(a.width, b.width), a.height + b.height + 10), (0, 0, 0, 0))
        im.alpha_composite(a, ((im.width - a.width) // 2, 0)); im.alpha_composite(b, ((im.width - b.width) // 2, a.height + 10))
        return im, 1300
    if kind == "deed":
        return r.card([(T("ACTE DE PROPRIÉTÉ · SECRET", 60, (110, 60, 20)), 0),
                       (T("GROUPE V. · 1 000 000 000 €", 52, (40, 40, 40)), 0),
                       (T("ACHETÉE EN 1996", 48, (40, 40, 40)), 0),
                       (T("FONDÉE PAR : H. GRIMAUD", 66, (200, 30, 40)), 0)],
                      w=880, bg=(250, 244, 230), border=(110, 60, 20), rot=-2), 330
    if kind == "endcard":
        return r.card([(T("ÉPISODE 7", 130, (240, 240, 240)), 0), (T("LE VRAI PATRON", 64, (245, 197, 24)), 0),
                       (T("ABONNE-TOI POUR LA SUITE", 50, (240, 240, 240)), 0)],
                      w=880, bg=(14, 14, 18), border=(14, 14, 18)), 560
    return _prev_overlay(kind)
r.overlay_img = overlay_img
fx.DOCS.add("deed"); fx.LOW_CAPTION.add("deed")
r._ov_cache.clear()

B, P, S, D, M = "momo", "delcourt", "sandrine", "diane", "milliard"
def anim(a, b, t0=0.0, t1=0.0): return dict(a=a, b=b, t0=t0, t1=t1)

SC = [
    (0.0, "openspace", [B], "title", None, None,
     [(0, "BOB *AVAIT* 3"), (0.5, "*MILLIONS*."), (1, "MAIS *CE* MATIN,"), (1.5, "UN *MILLIARDAIRE* A"), (2.5, "*RACHETÉ* SA BANQUE,"),
      (3.5, "ET SON *COMPTEUR*"), (4, "*TOMBE* À 0.")],
     {"badges": {B: anim(3_100_000, 0, 3.2, 4.2)}, "banner": "3 100 000 €"}),
    (4.5, "darktower", [B, M, D], None, None, None,
     [(0, "LE *MILLIARDAIRE*"), (1, "ENTRE *DANS* LE BUREAU,"), (1.5, "*SON* COMPTEUR"), (2, "*AFFICHE* 1 MILLIARD,"),
      (3, "ET *DERRIÈRE* LUI"), (3.5, "*MARCHE* DIANE,"), (4.5, "PAYÉE *1 €*.")], {"impact": True}),
    (9.5, "darktower", [M], None, M, None,
     [(0, "*TON* ARGENT EST À MOI,"), (1, "*BOB*."), (1.5, "ET *À* PARTIR"), (2, "*D'AUJOURD'HUI*,"), (2.5, "TU *TRAVAILLES* POUR MOI"),
      (3.5, "À *0 €*.")]),
    (14.5, "darktower", [D], None, D, "smug",
     [(0, "*BIENVENUE* À 0,"), (0.5, "*BOB*."), (1, "ÇA TE *VA*"), (1.5, "*TELLEMENT* BIEN.")]),
    (16.5, "darktower", [B], None, B, "worried",
     [(0, "*POURQUOI* MOI ?"), (1, "VOUS *AVEZ* 1"), (1.5, "*MILLIARD*,"), (2, "ET *MOI*,"), (2.5, "JE *NE* VOUS"), (3, "AI *RIEN* FAIT !")]),
    (20.5, "darktower", [M], None, M, None,
     [(0, "*TU* AS APPRIS"), (1, "À *TOUT* LE"), (1.5, "MONDE À *LIRE*"), (2, "LES *CONTRATS*."), (2.5, "ET *LES* GENS"),
      (3, "*QUI* LISENT,"), (3.5, "*ÇA* ME COÛTE"), (4, "*TRÈS* CHER.")]),
    (25.0, "darktower", [S], None, S, "worried",
     [(0, "*BOB*,"), (0.5, "IL A *RACHETÉ*"), (1, "TOUTE *LA* TOUR."), (2, "ON NE *PEUT*"), (2.5, "RIEN *FAIRE* CONTRE LUI…")]),
    (28.5, "darktower", [B], None, B, "smug",
     [(0, "*SI*,"), (0.5, "*SARAH*."), (1, "CE *QUE* JE"), (1.5, "FAIS *TOUJOURS* :"), (2.5, "LIRE *CE* QUE"),
      (3, "LUI *NE* LIT"), (3.5, "*JAMAIS*.")]),
    (32.5, "openspace", [B], None, B, None,
     [(0, "ET *TOI* QUI"), (0.5, "*REGARDES*,")]),
    (33.5, "openspace", [B], "subscribe", B, None,
     [(0, "*ABONNE-TOI*,"), (0.5, "*PARCE* QUE CE"), (1, "*MILLIARD*,"), (2, "JE *VAIS* ALLER"), (3, "LE *CHERCHER*.")]),
    (37.0, "boss", [B], None, None, None,
     [(0, "LA *NUIT*,"), (0.5, "BOB *MONTE* AU"), (1, "*DERNIER* ÉTAGE,"), (1.5, "ET *ENTRE* DANS"), (2.5, "LE *BUREAU* DU"),
      (3, "*MILLIARDAIRE*.")]),
    (40.5, "boss", [], "deed", None, None,
     [(0, "DANS *LE* COFFRE,"), (1, "IL *TROUVE* L'ACTE"), (1.5, "DE *PROPRIÉTÉ* DE"), (2.5, "TOUTE LA *FORTUNE*,"),
      (3, "ET *UN* NOM"), (3.5, "ÉCRIT *EN* TOUT"), (4, "*PETIT*.")], {"sfx": [(3.6, "boom")]}),
    (45.0, "boss", [B], None, B, "worried",
     [(0, "*GRIMAUD* ?"), (0.5, "LE *VIEUX* GRIMAUD"), (1.5, "A *FONDÉ* CETTE"), (2, "*ENTREPRISE* ?")], {"impact": True}),
    (47.5, "boss", [P], None, P, None,
     [(0, "IL Y *A*"), (0.5, "30 *ANS*,"), (1, "CE *GARÇON* ÉTAIT"), (2, "MON *STAGIAIRE*,"), (2.5, "*PAYÉ* 0 €,"),
      (3.5, "ET *IL* M'A"), (4, "*TOUT* VOLÉ.")]),
    (53.0, "boss", [B], None, B, "sad",
     [(0, "COMME *VOUS* AVEC"), (0.5, "*MOI*,"), (1, "*GRIMAUD*.")]),
    (54.5, "boss", [P], None, P, None,
     [(0, "ET *C'EST* POUR"), (1, "ÇA *QUE* JE"), (1.5, "SAIS *EXACTEMENT*"), (2.5, "COMMENT *LE* FAIRE"), (3, "*TOMBER*.")]),
    (58.0, "boss", [B, M], None, None, None,
     [(0, "MAIS *DERRIÈRE* BOB,"), (1, "*S'ALLUME* : LE"), (1.5, "*MILLIARDAIRE*"), (2, "*ÉTAIT* LÀ DEPUIS"), (3, "LE *DÉBUT*.")],
     {"impact": True}),
    (61.5, "boss", [M], None, M, "smug",
     [(0, "*BONSOIR*,"), (0.5, "TU AS *LU*"), (1, "LA DERNIÈRE *PAGE* ?"), (2, "*MOI* AUSSI.")]),
    (64.5, "boss", [M], None, None, None,
     [(0, "LE *MILLIARDAIRE* A"), (1, "*1 MILLIARD* ET"), (1.5, "UN *COUP* D'AVANCE.")]),
    (66.5, "boss", [B], None, None, "worried",
     [(0, "*ALORS* TOI,"), (0.5, "TU *CROIS* QUE"), (1, "BOB *ET* GRIMAUD"), (1.5, "*PEUVENT* LE BATTRE ?"),
      (2.5, "ABONNE-TOI *POUR LA SUITE*")]),
    (69.5, "night", [], "endcard", None, None, [(0, " ")]),
]
SC = [row if len(row) > 7 else row + ({},) for row in SC]
for row in SC:
    extra = row[7]
    extra.setdefault("banner", "0 €")
    extra.setdefault("badges", {}).setdefault(B, anim(0, 0))
    extra["badges"].setdefault(D, anim(1, 1))

if __name__ == "__main__":
    fx.run_fx(SC, VOICE, OUT)
