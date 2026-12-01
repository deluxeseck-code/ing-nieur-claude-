#!/usr/bin/env python3
"""Épisode 9 « La reine » (fin de saison), calé sur la voix du narrateur, avec effets renforcés (fx.py).

Temps relevés sur les sous-titres de la vidéo d'origine (à 0,5 s près).
Usage : python3 render_ep9.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
for sub in ("momo-ep8", "momo-ep7", "momo-ep6", "momo-ep5", "momo-ep4", "momo-ep3", "momo-ep2", "momo-ep1"):
    sys.path.insert(0, os.path.join(HERE, "..", sub))
import render as r
import render_ep8  # noqa: F401
import fx
from PIL import Image

VOICE = os.path.join(HERE, "..", "separation", "ep9", "voix_off.mp3")
OUT = os.path.join(HERE, "salaire-de-bob-ep9_la-reine.mp4")

GOLD, GREY, GREEN, RED = (r.BADGE_STYLES[k] for k in ("gold", "grey", "green", "red"))
r.CHARS["sandrine"]["badge"] = ("30 000 €",) + GREEN
r.CHARS["delcourt"]["badge"] = ("1 000 000 000 €",) + GOLD

_prev_overlay = r.overlay_img
def overlay_img(kind):
    T = r.text_img
    if kind == "title":
        a = r.pill("LA REINE", 40, r.WHITE, (190, 30, 35), (190, 30, 35), radius=8)
        b = T("ÉPISODE 9", 120, r.WHITE, stroke=6)
        im = Image.new("RGBA", (max(a.width, b.width), a.height + b.height + 10), (0, 0, 0, 0))
        im.alpha_composite(a, ((im.width - a.width) // 2, 0)); im.alpha_composite(b, ((im.width - b.width) // 2, a.height + 10))
        return im, 1300
    if kind == "vente":
        return r.card([(T("ACTE DE VENTE", 70, (30, 30, 30)), 0), (T("ENTREPRISE GRIMAUD", 50, (60, 60, 60)), 0),
                       (T("100 %", 140, (30, 30, 30)), 0), (T("ACHETEUSE : LA REINE", 50, (60, 60, 60)), 0),
                       (T("✔ VENDU", 90, (200, 30, 40)), 0)], w=760, rot=-3), 330
    if kind == "x2":
        return r.card([(T("×2", 200, (245, 197, 24)), 0), (T("LA MONTRE-SALAIRE", 66, (245, 197, 24)), 0)],
                      w=820, bg=(40, 30, 70), border=(80, 70, 120)), 380
    if kind == "lastpage":
        return r.card([(T("DERNIÈRE PAGE", 54, (110, 110, 110)), 0), (T("CETTE IDÉE", 100, (200, 30, 40)), 0),
                       (T("A ÉTÉ VOLÉE", 100, (200, 30, 40)), 0), (T("À BOB.", 100, (30, 30, 30)), 0)], w=880), 330
    if kind == "endcard":
        return r.card([(T("SAISON 2 ?", 130, (240, 240, 240)), 0), (T("LE SALAIRE DE BOB", 64, (245, 197, 24)), 0),
                       (T("DIS-LE EN COMMENTAIRE", 50, (240, 240, 240)), 0)],
                      w=880, bg=(14, 14, 18), border=(14, 14, 18)), 560
    return _prev_overlay(kind)
r.overlay_img = overlay_img
for k in ("vente", "x2", "lastpage"):
    fx.DOCS.add(k); fx.LOW_CAPTION.add(k)
r._ov_cache.clear()

B, P, S, Q, PO = "momo", "delcourt", "sandrine", "reine", "police"
I1, I3, I4 = "inv1", "inv3", "inv4"
def anim(a, b, t0=0.0, t1=0.0): return dict(a=a, b=b, t0=t0, t1=t1)

SC = [
    (0.0, "boss", [B, Q], "title", None, None,
     [(0, "LA *FEMME* LA"), (0.5, "PLUS *RICHE* DU"), (1, "PAYS *VIENT* D'ACHETER"), (1.5, "*L'ENTREPRISE* DE BOB,"),
      (2.5, "*JUSTE* POUR POUVOIR"), (3.5, "LE *VIRER*.")], {"banner": "3 100 000 €", "badges": {B: anim(3_100_000, 3_100_000)}}),
    (4.0, "prison", ["milliard", Q], None, None, None,
     [(0, "*HIER*,"), (0.5, "BOB A *ENVOYÉ*"), (1, "LE *MILLIARDAIRE* EN PRISON…"), (2, "ET *C'EST* ELLE"), (2.5, "*QU'IL* A APPELÉE"),
      (3, "POUR *SE* VENGER"), (3.5, ": LA *REINE*.")], {"banner": "3 100 000 €"}),
    (8.5, "boss", [], "vente", None, None,
     [(0, "CE *MATIN*,"), (0.5, "D'UNE *SEULE*"), (1, "*SIGNATURE*,"), (1.5, "ELLE *RACHÈTE* 100 %"), (2.5, "DE *L'ENTREPRISE*.")],
     {"banner": "3 100 000 €", "sfx": [(1.9, "boom")]}),
    (11.5, "boss", [Q], None, Q, None,
     [(0, "*BOB*,"), (0.5, "JE SUIS *TA*"), (1, "*PATRONNE*."), (1.5, "ET *TU* ES"), (2, "*VIRÉ*.")],
     {"banner": "3 100 000 €", "impact": True}),
    (14.5, "openspace", [P, B, S], None, None, "worried",
     [(0, "ET *DEVANT* TOUS"), (0.5, "LES *EMPLOYÉS*,"), (2, "LE *COMPTEUR* DE"), (2.5, "BOB *TOMBE* :"), (3, "3 000 000…"), (3.5, "0.")],
     {"banner": "0 €", "badges": {B: anim(3_100_000, 0, 1.8, 3.6)}}),
    (18.0, "openspace", [Q], None, Q, None,
     [(0, "0 €."), (1, "*VOILÀ* TA VRAIE"), (1.5, "*PLACE*,"), (2, "PETIT *EMPLOYÉ*.")]),
    (21.0, "openspace", [P, B, Q], None, None, "sad",
     [(0, "TOUT LE *MONDE*"), (0.5, "BAISSE LA *TÊTE*…"), (1, "ET *ELLE* REPART"), (1.5, "AVEC *LE* CARNET"), (2, "*D'IDÉES* DE BOB,"),
      (2.5, "*SOUS* LE BRAS.")], {"sfx": [(1.5, "paper")]}),
    (24.5, "openspace", [S], None, S, "worried",
     [(0, "*BOB*,"), (0.5, "ELLE A *PRIS*"), (1, "TON *CARNET* !"), (1.5, "*TOUTES* TES IDÉES"), (2.5, "SONT *DEDANS* !")]),
    (27.5, "openspace", [B], None, B, "smug",
     [(0, "PAS *TOUTES*,"), (0.5, "*SARAH*."), (1.5, "LA DERNIÈRE *PAGE*,"), (2, "*JE* L'AI ÉCRITE"), (3, "*EXPRÈS* POUR ELLE.")]),
    (31.5, "stage", [I1, I3, Q, I4, "diane"], None, None, None,
     [(0, "LE *SOIR*,"), (0.5, "AU *GRAND* GALA,"), (1.5, "LA *REINE* MONTE"), (2, "SUR *SCÈNE* DEVANT"), (2.5, "LES *PLUS* GROS"),
      (3, "*INVESTISSEURS*"), (3.5, "DU *PAYS*.")], {"badges": {"diane": anim(1, 1)}}),
    (35.5, "stage", [Q], None, Q, None,
     [(0, "*VOICI* MON INVENTION"), (1, "DU *SIÈCLE* :"), (1.5, "LA *MONTRE* QUI"), (2.5, "*DOUBLE* VOTRE SALAIRE !")]),
    (39.0, "stage", [], "x2", None, None,
     [(0, "!"), (0.5, "ELLE LANCE *L'ÉCRAN*"), (1, "*GÉANT*…"), (1.5, "*DERNIÈRE* PAGE DU")], {"sfx": [(0.3, "ding")]}),
    (41.0, "stage", [], "lastpage", None, None,
     [(0, "*CARNET* QUI S'AFFICHE,"), (1, "EN *ÉNORME*.")], {"impact": True}),
    (43.0, "stage", [I4], None, I4, None,
     [(0, "*BOB* !"), (0.5, "*VOLEUSE* !")], {"badges": {I4: anim(12000, 12000)}}),
    (44.5, "stage", [B, Q], None, None, None,
     [(0, "*VOLEUSE* !"), (0.5, "ALORS BOB *MONTE*"), (1, "SUR *SCÈNE*,"), (1.5, "AVEC *LE* VRAI"), (2, "*CARNET*…"),
      (2.5, "*CELUI* QU'IL N'A"), (3, "*JAMAIS* LÂCHÉ.")]),
    (48.5, "stage", [B], None, B, "smug",
     [(0, "LE *CARNET* QU'ELLE"), (0.5, "A *VOLÉ*,"), (1, "*C'ÉTAIT* UNE COPIE."), (2.5, "LES *VRAIES* IDÉES"),
      (3, "SONT *À* MOI.")], {"impact": True}),
    (52.0, "stage", [B, I3, I4, Q], None, None, None,
     [(0, "UN *PAR* UN,"), (1, "*INVESTISSEURS*"), (1.5, "*TOURNENT* LE DOS"), (2, "À LA *REINE*…"), (2.5, "ET *VIENNENT* SIGNER"),
      (3.5, "AVEC *BOB*.")]),
    (56.0, "stage", [Q], None, None, None,
     [(0, "ET LE *COMPTEUR*"), (0.5, "DE LA *REINE*"), (1, "*S'EFFONDRE* : 10"), (1.5, "*MILLIARDS*…"), (2.5, "1 *MILLIARD*…"),
      (3, "0.")], {"badges": {Q: anim(1e10, 0, 1.2, 3.2)}}),
    (59.5, "stage", [Q], None, Q, "worried",
     [(0, "*NON*…"), (0.5, "*C'EST*"), (1, "*MOI*,"), (1.5, "*JE* NE PERDS"), (2.5, "*JAMAIS* !")], {"badges": {Q: anim(0, 0)}}),
    (62.5, "stage", [B], None, B, "smug",
     [(0, "*VOUS* NE PERDEZ"), (1, "*JAMAIS*…"), (1.5, "VOUS *N'AVEZ* JAMAIS RIEN"), (2.5, "*CRÉÉ*.")]),
    (65.5, "stage", [PO], None, PO, None,
     [(0, "*MADAME*,"), (0.5, "*VOL*"), (1, "*D'INVENTION*."), (1.5, "VOUS *VENEZ* AVEC"), (2, "*NOUS*.")], {"sfx": [(0.1, "boom")]}),
    (68.0, "corridor", [PO, Q, PO], None, None, None,
     [(0, "ET LA *REINE*"), (0.5, "QUITTE SON *PROPRE*"), (1, "*GALA*…"), (1.5, "ENTRE *DEUX* POLICIERS.")],
     {"badges": {Q: anim(0, 0)}}),
    (70.5, "stage", [B], None, None, "smug",
     [(0, "ET LE *COMPTEUR*"), (0.5, "DE BOB *S'ENVOLE*"), (1, ": 1 *MILLION*…"), (2, "1 *MILLIARD*…"), (2.5, "*20 MILLIARDS*.")],
     {"banner": "20 000 000 000 €", "badges": {B: anim(0, 2e10, 0.6, 2.9)}, "sfx": [(3.0, "boom")]}),
    (74.0, "parvis", [S, B, P], None, None, None,
     [(0, "9 *ÉPISODES*,"), (1, "BOB ÉTAIT *STAGIAIRE*"), (1.5, "À *0 €*."), (2, "CE *SOIR*,"), (2.5, "C'EST *L'HOMME* LE"),
      (3, "MIEUX *PAYÉ* DU"), (3.5, "*PAYS*.")]),
    (78.5, "parvis", [P], None, P, None,
     [(0, "JE *L'AI* SU"), (0.5, "DÈS *LE* PREMIER"), (1, "*JOUR*,"), (1.5, "*PETIT*."), (2, "TU ÉTAIS *FAIT*"), (2.5, "POUR *ÇA*.")]),
    (82.0, "parvis", [B], None, B, None,
     [(0, "ET TOI QUI *REGARDES*,")]),
    (83.0, "parvis", [B], "subscribe", B, None,
     [(0, "*ABONNE-TOI*,"), (0.5, "*PARCE* QUE MON"), (1, "*HISTOIRE* NE FAIT"), (2, "QUE *COMMENCER*.")]),
    (86.0, "parvis", [B], None, B, "smug",
     [(0, "*ALORS* TOI,"), (0.5, "TU *VEUX* UNE"), (1, "*SAISON 2* ?"), (1.5, "DIS-LE EN *COMMENTAIRE*.")]),
    (88.5, "night", [], "endcard", None, None, [(0, " ")]),
]
SC = [row if len(row) > 7 else row + ({},) for row in SC]
for row in SC:
    st, extra = row[0], row[7]
    extra.setdefault("banner", "20 000 000 000 €" if st >= 70.5 else "0 €")
    bob = 2e10 if st >= 70.5 else 0
    extra.setdefault("badges", {}).setdefault(B, anim(bob, bob))
    extra["badges"].setdefault(Q, anim(1e10, 1e10))

if __name__ == "__main__":
    fx.run_fx(SC, VOICE, OUT)
