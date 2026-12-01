#!/usr/bin/env python3
"""Épisode 4 « La ligne 14 », calé sur la voix du narrateur (videos/separation/ep4/voix_off.mp3).

Temps relevés sur les sous-titres de la vidéo d'origine (à 0,5 s près).
Usage : python3 render_ep4.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
for sub in ("momo-ep3", "momo-ep2", "momo-ep1"):
    sys.path.insert(0, os.path.join(HERE, "..", sub))
import render as r
import render_narrateur as rn
import render_ep3  # noqa: F401  (décors, personnages et écrans des épisodes 2 et 3)
from PIL import Image

VOICE = os.path.join(HERE, "..", "separation", "ep4", "voix_off.mp3")
OUT = os.path.join(HERE, "salaire-de-bob-ep4_la-ligne-14.mp4")

# ---------------------------------------------------------------- personnages
GOLD, GREY = r.BADGE_STYLES["gold"], r.BADGE_STYLES["grey"]
r.CHARS["fisc"] = dict(skin=(235, 200, 170), shirt=(210, 195, 170), inner=(80, 60, 110), pants=(60, 60, 66),
                       hair=(235, 235, 235), hairstyle="short", moustache=True, glasses=True,
                       badge=("4 200 €",) + GREY, brows="angry")
r.CHARS["diane"]["badge"] = ("12 000 000 €",) + GOLD

# ---------------------------------------------------------------- incrustations
_prev_overlay = r.overlay_img
def overlay_img(kind):
    T = r.text_img
    if kind == "title":
        a = r.pill("LA LIGNE 14", 40, r.WHITE, (190, 30, 35), (190, 30, 35), radius=8)
        b = T("ÉPISODE 4", 120, r.WHITE, stroke=6)
        im = Image.new("RGBA", (max(a.width, b.width), a.height + b.height + 10), (0, 0, 0, 0))
        im.alpha_composite(a, ((im.width - a.width) // 2, 0)); im.alpha_composite(b, ((im.width - b.width) // 2, a.height + 10))
        return im, 1300
    if kind == "dc14big":
        return r.card([(T("CONTRAT · DIANE CORP", 66, (30, 30, 30)), 0),
                       (T("13. SI BOB DÉMISSIONNE, IL DOIT", 42, (190, 30, 35)), 0),
                       (T("1 000 000 € À DIANE.", 42, (190, 30, 35)), 0),
                       (T("14. SI DIANE RENVOIE BOB,", 56, (20, 130, 60)), 0),
                       (T("ELLE LUI DONNE", 56, (20, 130, 60)), 0),
                       (T("LA MOITIÉ DE SA FORTUNE.", 56, (20, 130, 60)), 0)], w=900, rot=-1), 300
    if kind == "endcard":
        return r.card([(T("ÉPISODE 5", 130, (240, 240, 240)), 0), (T("LES IMPÔTS", 64, (245, 197, 24)), 0),
                       (T("ABONNE-TOI POUR LA SUITE", 50, (240, 240, 240)), 0)],
                      w=880, bg=(14, 14, 18), border=(14, 14, 18)), 560
    return _prev_overlay(kind)
r.overlay_img = overlay_img
r._ov_cache.clear()

# ---------------------------------------------------------------- scénario
B, P, S, D, F = "momo", "delcourt", "sandrine", "diane", "fisc"
I1, I4 = "inv1", "inv4"
def anim(a, b, t0=0.0, t1=0.0): return dict(a=a, b=b, t0=t0, t1=t1)

SC = [
    (0.0, "boss", [], "dcontract14", None, None,
     [(0, "BOB A *CACHÉ*"), (0.5, "UNE LIGNE *SECRÈTE*"), (1.5, "DANS *LE* CONTRAT"), (2, "DE SA *PATRONNE*,")]),
    (3.0, "stage", [D], "title", None, None,
     [(0, "ET CE *SOIR*,"), (0.5, "DEVANT *100*"), (1, "*INVESTISSEURS*,"), (1.5, "ELLE VA *ENFIN*"), (2, "*LA* LIRE.")],
     {"badges": {D: anim(12_000_000, 6_000_000, 1.0, 2.4)}}),
    (5.5, "stage", [I1, D, I4], None, None, None,
     [(0, "*DIANE* A VOLÉ"), (0.5, "L'*IDÉE* DE BOB"), (1, ": UNE *MONTRE*"), (1.5, "*QUI* AFFICHE LE"),
      (2.5, "SALAIRE DE *TOUT*"), (3, "LE *MONDE*."), (3.5, "ET CE *SOIR*,"), (4, "ELLE LA *PRÉSENTE*"), (4.5, "SOUS SON *NOM*.")],
     {"badges": {D: anim(9_000_000, 9_000_000)}}),
    (10.5, "stage", [D], None, D, None,
     [(0, "*MESDAMES* ET MESSIEURS,"), (1, "*VOICI* MA CRÉATION"), (2, "*MONTRE-SALAIRE* !")],
     {"badges": {D: anim(9_000_000, 9_000_000)}}),
    (13.5, "stage", [D], None, None, None,
     [(0, "LA *SALLE*"), (0.5, "*APPLAUDIT*,"), (1, "ET LE *COMPTEUR*"), (1.5, "DE DIANE *GRIMPE*"), (2.5, "*ENCORE* : 9"),
      (3, "*MILLIONS*…"), (3.5, "*12* MILLIONS.")],
     {"badges": {D: anim(9_000_000, 12_000_000, 1.5, 3.6)}}),
    (17.5, "stage", [D], None, D, None,
     [(0, "ET POUR *FÊTER* ÇA,"), (1, "UNE PETITE *SURPRISE*"), (2, ": *BOB*,"), (2.5, "MON *STAGIAIRE*…"), (3, "*TU ES VIRÉ* !")]),
    (21.5, "stage", [B], None, None, None,
     [(0, "LE *COMPTEUR* DE"), (0.5, "BOB *S'EFFONDRE* :")],
     {"badges": {B: anim(15000, 0, 0.6, 1.5)}}),
    (23.0, "stage", [B], None, None, "worried",
     [(0, "15 000,"), (0.5, "ET IL *PASSE*"), (1, "MÊME *DANS* LE"), (1.5, "*ROUGE*.")],
     {"banner": "-1 000 000 €", "badges": {B: anim(0, -1_000_000, 0, 0.8)}}),
    (25.0, "stage", [D], None, D, None,
     [(0, "ET *D'APRÈS* TON"), (0.5, "*CONTRAT*,"), (1, "*BOB*,"), (1.5, "*MAINTENANT*,"), (2, "TU ME *DOIS*"), (2.5, "*1 MILLION*.")]),
    (28.0, "stage", [P], None, P, None,
     [(0, "*HA* !"), (0.5, "*BIENVENUE* AU CLUB,"), (1.5, "*BOB* !")]),
    (30.0, "stage", [S], None, S, None,
     [(0, "*BOB*,"), (0.5, "DIS-MOI *QUE* TU"), (1, "*AVAIS* PRÉVU ÇA…")]),
    (32.0, "corridor", [B], None, B, None,
     [(0, "ET TOI *QUI*"), (0.5, "*REGARDES*,")]),
    (33.0, "corridor", [B], "subscribe", B, None,
     [(0, "*ABONNE-TOI*,"), (0.5, "*PARCE* QUE LE"), (1.5, "*MEILLEUR*,"), (2, "C'EST *CE* QUI"), (2.5, "*ARRIVE* DANS 10"),
      (3, "*SECONDES*.")]),
    (37.0, "stage", [B], None, B, "smug",
     [(0, "*AVANT* DE ME"), (1, "*VIRER*…"), (1.5, "VOUS *AVEZ* LU"), (2, "*LA LIGNE 14* ?")]),
    (40.0, "stage", [D], None, D, None,
     [(0, "LA *LIGNE 14* ?"), (1, "IL N'Y *A*"), (1.5, "QUE *13* LIGNES"), (2, "DANS *CE* CONTRAT !")]),
    (43.0, "stage", [], "dc14big", None, None,
     [(0, "BOB *POSE* LE"), (0.5, "*CONTRAT* SOUS LA CAMÉRA,"), (1.5, "ET *SUR* L'ÉCRAN"), (2.5, "*GÉANT*,"), (3, "LA LIGNE *14*"),
      (3.5, "*GROSSIT*,"), (4, "DEVANT *TOUTE* LA"), (4.5, "*SALLE*.")]),
    (48.0, "stage", [I1], None, I1, None,
     [(0, "*SIGNÉ* DE SA"), (0.5, "*MAIN*."), (1, "*PARFAITEMENT*"), (1.5, "*VALABLE*.")]),
    (50.0, "stage", [B, D], None, None, None,
     [(0, "LE *COMPTEUR* DE"), (1, "*DIANE* SE COUPE"), (1.5, "EN DEUX,"), (2, "*ET* CELUI DE")],
     {"badges": {B: anim(-1_000_000, 4_300_000, 1.0, 3.0), D: anim(12_000_000, 6_700_000, 1.0, 3.0)}}),
    (53.0, "stage", [B, D], None, None, None,
     [(0, "BOB *REMONTE* :"), (0.5, "-1 *MILLION*…"), (1, "*5 MILLIONS*.")],
     {"banner": "5 000 000 €", "badges": {B: anim(4_300_000, 5_000_000, 0, 1.2), D: anim(6_700_000, 6_000_000, 0, 1.2)}}),
    (55.0, "stage", [D], None, D, None,
     [(0, "TU AS *RÉÉCRIT*"), (0.5, "MON *CONTRAT* ?")],
     {"badges": {D: anim(6_000_000, 6_000_000)}}),
    (56.0, "stage", [B], None, B, "smug",
     [(0, "*MADAME*,"), (0.5, "VOUS *L'AVEZ* SIGNÉ"), (1.5, "SANS LE *LIRE*."), (2, "*C'EST* VOUS QUI"), (2.5, "ME L'AVEZ *APPRIS*.")]),
    (59.5, "boss", [B, S], None, None, None,
     [(0, "LE *LENDEMAIN*,"), (0.5, "BOB *S'INSTALLE* AU"), (1.5, "*DERNIER* ÉTAGE DE"), (2, "LA *TOUR*,"), (2.5, "*DANS* SA PROPRE"),
      (3, "*ENTREPRISE*.")]),
    (63.5, "boss", [B], None, B, None,
     [(0, "TU ES *MA*"), (0.5, "*DIRECTRICE*."), (1.5, "*15 000 €*"), (2, "PAR *MOIS*."), (2.5, "ET *SANS* PETITES"), (3.5, "*LIGNES*.")]),
    (67.5, "boss", [S], None, S, None,
     [(0, "*15 000* ?"), (1, "*BOB*,"), (1.5, "*MERCI* !")],
     {"badges": {S: anim(2900, 15000, 0, 0.8)}}),
    (69.5, "boss", [P], None, P, None,
     [(0, "*ET* MOI,"), (0.5, "*BOB* ?"), (1, "TU AS *UN*"), (1.5, "POSTE *POUR* MOI ?")]),
    (71.5, "boss", [B], None, B, "smug",
     [(0, "*BIEN* SÛR,"), (1, "*MONSIEUR* GRIMAUD."), (2, "*STAGIAIRE*,"), (2.5, "*SIGNEZ* ICI…"), (3.5, "ET *LISEZ* BIEN"),
      (4.5, "TOUT EN *BAS*.")]),
    (77.5, "boss", [P], None, None, None,
     [(0, "*GRIMAUD* SIGNE SANS LIRE,"), (1, "ET SON *COMPTEUR*"), (2, "*TOMBE* À 0.")],
     {"badges": {P: anim(1800, 0, 1.0, 2.0)}}),
    (80.0, "boss", [B, F], None, None, None,
     [(0, "MAIS LE *SOIR* MÊME,"), (1, "UN HOMME *EN*"), (1.5, "*COSTUME* GRIS FRAPPE"), (2, "*À* LA PORTE"), (2.5, "*DE* BOB,"),
      (3, "AVEC *UN* DOSSIER"), (3.5, "*TRÈS* ÉPAIS.")]),
    (84.0, "boss", [F], None, F, None,
     [(0, "*MONSIEUR* BOB."), (1.5, "JE *SUIS* DES"), (2, "*IMPÔTS*."), (2.5, "ON DOIT *PARLER*"), (3, "DE *VOS* 5"), (3.5, "*MILLIONS*.")]),
    (88.5, "boss", [B], None, None, "worried",
     [(0, "BOB A *ENFIN*"), (0.5, "GAGNÉ *DES* MILLIONS."), (1, "*ALORS* TOI,"), (1.5, "TU *CROIS* QU'IL"), (2, "*VA* RÉUSSIR À"),
      (2.5, "*LES* GARDER ?"), (3, "ABONNE-TOI *POUR LA SUITE*")],
     {"badges": {B: anim(5_000_000, 2_500_000, 1.8, 2.6)}}),
    (92.0, "night", [], "endcard", None, None, [(0, " ")]),
]

# bandeau et compteur de Bob par défaut selon le moment de l'histoire
SC = [row if len(row) > 7 else row + ({},) for row in SC]
for row in SC:
    st, extra = row[0], row[7]
    if st < 23.0:
        extra.setdefault("banner", "15 000 €"); bob = 15000
    elif st < 53.0:
        extra.setdefault("banner", "-1 000 000 €"); bob = -1_000_000
    else:
        extra.setdefault("banner", "5 000 000 €"); bob = 5_000_000
    extra.setdefault("badges", {}).setdefault(B, anim(bob, bob))

if __name__ == "__main__":
    rn.run(SC, VOICE, OUT)
