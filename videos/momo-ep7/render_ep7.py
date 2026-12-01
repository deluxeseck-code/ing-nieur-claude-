#!/usr/bin/env python3
"""Épisode 7 « Le vrai patron », calé sur la voix du narrateur, avec effets renforcés (fx.py).

Temps relevés sur les sous-titres de la vidéo d'origine (à 0,5 s près).
Usage : python3 render_ep7.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
for sub in ("momo-ep6", "momo-ep5", "momo-ep4", "momo-ep3", "momo-ep2", "momo-ep1"):
    sys.path.insert(0, os.path.join(HERE, "..", sub))
import render as r
import render_ep6  # noqa: F401
import fx
from PIL import Image

VOICE = os.path.join(HERE, "..", "separation", "ep7", "voix_off.mp3")
OUT = os.path.join(HERE, "salaire-de-bob-ep7_le-vrai-patron.mp4")

GOLD, GREY, GREEN, RED = (r.BADGE_STYLES[k] for k in ("gold", "grey", "green", "red"))
r.CHARS["diane"]["badge"] = ("1 €",) + GREY
r.CHARS["delcourt"]["badge"] = ("1 000 €",) + GREY
r.CHARS["sandrine"]["badge"] = ("15 000 €",) + GREEN
r.CHARS["milliard"]["badge"] = ("1 000 000 000 €",) + GOLD

_prev_overlay = r.overlay_img
def overlay_img(kind):
    T = r.text_img
    if kind == "title":
        a = r.pill("LE VRAI PATRON", 40, r.WHITE, (190, 30, 35), (190, 30, 35), radius=8)
        b = T("ÉPISODE 7", 120, r.WHITE, stroke=6)
        im = Image.new("RGBA", (max(a.width, b.width), a.height + b.height + 10), (0, 0, 0, 0))
        im.alpha_composite(a, ((im.width - a.width) // 2, 0)); im.alpha_composite(b, ((im.width - b.width) // 2, a.height + 10))
        return im, 1300
    if kind == "rachat":
        return r.card([(T("CONTRAT DE RACHAT · 1996", 62, (110, 60, 20)), 0),
                       (T("VENDEUR : H. GRIMAUD", 48, (40, 40, 40)), 0),
                       (T("ACHETEUR : LE MILLIARDAIRE", 48, (40, 40, 40)), 0),
                       (T("LIGNE 7 : SI L'ENTREPRISE PAIE", 50, (200, 30, 40)), 0),
                       (T("UN JOUR UN EMPLOYÉ 0 €, ELLE", 50, (200, 30, 40)), 0),
                       (T("REVIENT À SON FONDATEUR.", 50, (200, 30, 40)), 0)],
                      w=900, bg=(250, 244, 230), border=(110, 60, 20), rot=-2), 300
    if kind == "endcard":
        return r.card([(T("ÉPISODE 8", 130, (240, 240, 240)), 0), (T("LA REVANCHE", 64, (245, 197, 24)), 0),
                       (T("ABONNE-TOI POUR LA SUITE", 50, (240, 240, 240)), 0)],
                      w=880, bg=(14, 14, 18), border=(14, 14, 18)), 560
    return _prev_overlay(kind)
r.overlay_img = overlay_img
fx.DOCS.add("rachat"); fx.LOW_CAPTION.add("rachat")
r._ov_cache.clear()

B, P, S, D, M = "momo", "delcourt", "sandrine", "diane", "milliard"
def anim(a, b, t0=0.0, t1=0.0): return dict(a=a, b=b, t0=t0, t1=t1)

SC = [
    (0.0, "boss", [M], "title", None, None,
     [(0, "LE *MILLIARDAIRE* A"), (1, "FAIT *TRAVAILLER* BOB"), (1.5, "*POUR* 0 €,"), (2, "ET *SANS* LE"), (2.5, "*SAVOIR*,"),
      (3, "ÇA *VIENT* DE"), (3.5, "*LUI* COÛTER 1"), (4, "*MILLIARD*.")],
     {"badges": {M: anim(1_000_000_000, 0, 3.0, 3.6)}}),
    (5.0, "boss", [B, M], None, None, None,
     [(0, "*BOB* A DÉCOUVERT"), (1, "QUE CETTE *FORTUNE*"), (1.5, "AVAIT *ÉTÉ* VOLÉE"), (2, "AU *VIEUX* GRIMAUD,"),
      (2.5, "*MAIS* LE MILLIARDAIRE"), (3.5, "L'A *SURPRIS* DEVANT"), (4, "*LE* COFFRE.")]),
    (9.5, "boss", [M], None, M, None,
     [(0, "TU *VAS* FINIR"), (1, "EN *PRISON* POUR"), (1.5, "*VOL*,"), (2, "*MES* CAMÉRAS ONT"), (3, "TOUT *FILMÉ*.")]),
    (13.5, "boss", [B], None, B, "smug",
     [(0, "*LISEZ* LA LIGNE"), (1, "7 *DE* VOTRE"), (1.5, "*CONTRAT*."), (2, "*CELLE* QUE GRIMAUD"), (3, "A *ÉCRITE* EN"),
      (3.5, "*TOUT* PETIT.")]),
    (18.0, "boss", [], "rachat", None, None,
     [(0, "*LIGNE 7* :"), (0.5, "SI *L'ENTREPRISE*"), (1.5, "PAIE UN *JOUR*"), (2, "UN *EMPLOYÉ* 0 €,"), (2.5, "ELLE *REVIENT*"),
      (3.5, "*ENTIÈREMENT* À SON"), (4, "*FONDATEUR*.")]),
    (22.5, "boss", [M], None, M, None,
     [(0, "*RIDICULE*."), (0.5, "*JE* NE PAIE"), (1, "*PERSONNE* 0 €"), (2, "*DANS* MA TOUR !")]),
    (26.5, "boss", [B], None, B, "smug",
     [(0, "*SI* : MOI."), (0.5, "*DEPUIS* HIER MATIN."), (1.5, "ET *C'EST* VOUS"), (2.5, "QUI *L'AVEZ* DIT"), (3, "*DEVANT* TOUTE LA"),
      (3.5, "*TOUR*.")], {"impact": True}),
    (31.0, "boss", [S], None, S, None,
     [(0, "ET *J'AI* TOUT"), (1, "*FILMÉ* : 0 €"), (1.5, "*DEVANT* 50 TÉMOINS.")]),
    (34.0, "openspace", [B], None, B, None,
     [(0, "ET *TOI* QUI"), (1, "*REGARDES*,")]),
    (35.5, "openspace", [B], "subscribe", B, None,
     [(0, "*ABONNE-TOI*,"), (0.5, "*PARCE* QUE DANS"), (1, "10 *SECONDES*,"), (2, "LE *VIEUX* GRIMAUD"), (3, "*MILLIARDAIRE*.")]),
    (39.5, "stage", [M], None, None, None,
     [(0, "À *MINUIT*,"), (0.5, "LA *BANQUE* APPLIQUE"), (1.5, "LA *LIGNE 7*,"), (2, "ET LE *COMPTEUR*"), (2.5, "DU *MILLIARDAIRE*"),
      (3.5, "*S'EFFONDRE* : 1"), (4, "*MILLIARD*…"), (4.5, "0.")],
     {"badges": {M: anim(1_000_000_000, 0, 2.3, 4.6)}}),
    (44.5, "boss", [P], None, None, None,
     [(0, "ET DANS *SON*"), (0.5, "*PETIT* CAFÉ,"), (1, "LE *COMPTEUR* DU"), (1.5, "*VIEUX* GRIMAUD PASSE"),
      (2.5, "DE *1 000*"), (3, "À *1 MILLIARD*.")],
     {"badges": {P: anim(1000, 1_000_000_000, 1.5, 3.3)}, "sfx": [(3.4, "boom")]}),
    (48.5, "boss", [P], None, P, None,
     [(0, "30 *ANS* QUE"), (0.5, "*J'ATTENDS* CE MOMENT,"), (1.5, "*BOB*."), (2, "ET *C'EST* TOI"), (2.5, "QUI *ME* L'AS"),
      (3, "*RENDU*.")], {"badges": {P: anim(1_000_000_000, 1_000_000_000)}}),
    (52.0, "boss", [M], None, M, "worried",
     [(0, "*DIANE* !"), (0.5, "FAIS *QUELQUE* CHOSE !")], {"badges": {M: anim(0, 0)}, "impact": True}),
    (54.0, "boss", [D], None, D, "smug",
     [(0, "*DÉSOLÉE*,"), (0.5, "JE *TRAVAILLE*"), (1, "*TOUJOURS* POUR CELUI"), (1.5, "QUI A LE"), (2, "PLUS *GROS* COMPTEUR.")]),
    (57.0, "boss", [P], None, P, None,
     [(0, "*BOB*,"), (0.5, "JE *TE* NOMME"), (1, "*DIRECTEUR*."), (1.5, "ET TON *SALAIRE*,"), (2.5, "C'EST *TOI* QUI"),
      (3.5, "*L'ÉCRIS*.")], {"badges": {P: anim(1_000_000_000, 1_000_000_000)}}),
    (61.0, "stage", [B], None, B, "smug",
     [(0, "*ALORS* J'ÉCRIS UNE"), (1, "*SEULE* RÈGLE :"), (2, "*ICI*,"), (2.5, "PLUS *PERSONNE* NE"), (3.5, "*TRAVAILLE* POUR 0 €.")]),
    (65.5, "stage", [B], None, None, None,
     [(0, "LE *COMPTE* DE"), (0.5, "BOB *EST* DÉGELÉ"), (1.5, ": *3,1 MILLIONS* €,"), (2.5, "ET *TOUTE* LA"), (3, "TOUR *APPLAUDIT*.")],
     {"badges": {B: anim(0, 3_100_000, 1.5, 2.6)}, "banner": "3 100 000 €"}),
    (69.0, "street", [M], None, None, "worried",
     [(0, "MAIS *EN* BAS,"), (1, "DANS *LA* RUE,"), (1.5, "*L'ANCIEN*"), (2, "*MILLIARDAIRE*,"), (2.5, "À *0 €*,"),
      (3, "SORT *UN* VIEUX"), (3.5, "*CARNET* REMPLI DE"), (4.5, "*NOMS*.")],
     {"badges": {M: anim(0, 0)}, "banner": "3 100 000 €", "sfx": [(3.5, "paper")]}),
    (74.0, "street", [M], None, M, None,
     [(0, "*BOB* M'A PRIS"), (0.5, "UN *MILLIARD*."), (1, "TRÈS *BIEN*."), (2, "*MAINTENANT*,"), (2.5, "JE VAIS *LUI*"),
      (3, "PRENDRE *SES* AMIS.")], {"badges": {M: anim(0, 0)}, "banner": "3 100 000 €"}),
    (78.5, "street", [M], None, None, None,
     [(0, "BOB A *GAGNÉ*,"), (0.5, "MAIS *L'ANCIEN*"), (1, "*MILLIARDAIRE*"), (1.5, "N'A PLUS *RIEN*")],
     {"badges": {M: anim(0, 0)}, "banner": "3 100 000 €"}),
    (80.5, "stage", [B], None, None, "worried",
     [(0, "*ALORS* TOI,"), (0.5, "TU *CROIS* QU'IL"), (1, "VA *S'EN* PRENDRE"), (1.5, "À *SARAH* ?"), (2, "ABONNE-TOI *POUR LA SUITE*")],
     {"banner": "3 100 000 €"}),
    (83.0, "night", [], "endcard", None, None, [(0, " ")], {"banner": "3 100 000 €"}),
]
SC = [row if len(row) > 7 else row + ({},) for row in SC]
for row in SC:
    extra = row[7]
    extra.setdefault("banner", "0 €")
    bob = 3_100_000 if extra["banner"].startswith("3") else 0
    extra.setdefault("badges", {}).setdefault(B, anim(bob, bob))

if __name__ == "__main__":
    fx.run_fx(SC, VOICE, OUT)
