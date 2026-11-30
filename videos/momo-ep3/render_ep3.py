#!/usr/bin/env python3
"""Épisode 3 « La nouvelle patronne », calé sur la voix du narrateur (videos/separation/ep3/voix_off.mp3).

Temps relevés sur les sous-titres de la vidéo d'origine (à 0,5 s près).
Usage : python3 render_ep3.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "momo-ep2"))
sys.path.insert(0, os.path.join(HERE, "..", "momo-ep1"))
import render as r
import render_narrateur as rn
import render_ep2  # noqa: F401  (décors, Diane et investisseurs de l'épisode 2)
from PIL import Image

VOICE = os.path.join(HERE, "..", "separation", "ep3", "voix_off.mp3")
OUT = os.path.join(HERE, "salaire-de-bob-ep3_la-nouvelle-patronne.mp4")
W, H = r.W, r.H

# ---------------------------------------------------------------- décor : la tour noire de Diane
def bg_darktower(im, d):
    r.vgrad(d, (30, 22, 24), (10, 8, 9))
    for i in range(8):
        k = i / 8
        x0, x1 = 60 + k * 400, W - 60 - k * 400
        y0, y1 = 120 + k * 400, H - 260 - k * 560
        d.rectangle((x0 - 40, y0, x0, y1), fill=(120 - i * 10, 20, 26))   # piliers rouges
        d.rectangle((x1, y0, x1 + 40, y1), fill=(120 - i * 10, 20, 26))
        d.rectangle((x0, y0, x1, y0 + 8), fill=(230, 230, 235))            # néons
    r.vgrad(d, (55, 55, 60), (20, 20, 24), 1400, H)
    d.rectangle((60, 1150, 260, 1400), fill=(40, 40, 44))                  # machine à café

r.BG_FUNCS["darktower"] = bg_darktower

# ---------------------------------------------------------------- salaires de cet épisode
GREEN = r.BADGE_STYLES["green"]; GREY = r.BADGE_STYLES["grey"]
r.CHARS["momo"]["badge"] = ("15 000 €",) + GREEN
r.CHARS["delcourt"]["badge"] = ("1 800 €",) + GREY

# ---------------------------------------------------------------- incrustations
_prev_overlay = r.overlay_img
def overlay_img(kind):
    T = r.text_img
    if kind == "title":
        a = r.pill("LA NOUVELLE PATRONNE", 40, r.WHITE, (190, 30, 35), (190, 30, 35), radius=8)
        b = T("ÉPISODE 3", 120, r.WHITE, stroke=6)
        im = Image.new("RGBA", (max(a.width, b.width), a.height + b.height + 10), (0, 0, 0, 0))
        im.alpha_composite(a, ((im.width - a.width) // 2, 0)); im.alpha_composite(b, ((im.width - b.width) // 2, a.height + 10))
        return im, 1300
    if kind in ("dcontract", "dcontract14"):
        rows = [(T("CONTRAT · DIANE CORP", 66, (30, 30, 30)), 0),
                (T("1. … 12. ……………………………", 40, (170, 170, 170)), 0),
                (T("13. SI BOB DÉMISSIONNE, IL DOIT", 46, (190, 30, 35)), 0),
                (T("1 000 000 € À DIANE.", 46, (190, 30, 35)), 0)]
        if kind == "dcontract14":
            rows.append((T("14. ✎ (ligne ajoutée par Bob, en tout petit)", 34, (40, 70, 160), squeeze=0.72), 0))
        return r.card(rows, w=860, rot=-2), 330
    if kind == "project":
        return r.card([(T("PROJET « BOB »", 70, (230, 60, 60)), 0),
                       (T("1. LE SORTIR DE CHEZ GRIMAUD ✓", 44, (230, 220, 220)), 0),
                       (T("2. LUI PRENDRE SES IDÉES ✓", 44, (230, 220, 220)), 0),
                       (T("3. VENDREDI : LE VIRER", 50, (255, 80, 80)), 0),
                       (T("4. IL ME DOIT 1 000 000 €", 44, (255, 120, 120)), 0)],
                      w=880, bg=(40, 22, 24), border=(90, 40, 44)), 330
    if kind == "endcard":
        return r.card([(T("ÉPISODE 4", 130, (240, 240, 240)), 0), (T("LA LIGNE 14", 64, (245, 197, 24)), 0),
                       (T("ABONNE-TOI POUR LA SUITE", 50, (240, 240, 240)), 0)],
                      w=880, bg=(14, 14, 18), border=(14, 14, 18)), 560
    return _prev_overlay(kind)
r.overlay_img = overlay_img
r._ov_cache.clear()

# ---------------------------------------------------------------- scénario
B, P, S, D = "momo", "delcourt", "sandrine", "diane"
def anim(a, b, t0, t1): return dict(a=a, b=b, t0=t0, t1=t1)

SC = [
    (0.0, "darktower", [B], "title", None, None,
     [(0, "BOB *GAGNE* ENFIN"), (0.5, "*15 000 €*"), (1, "PAR *MOIS*."), (1.5, "MAIS SA *NOUVELLE*"),
      (2, "*PATRONNE* VEUT LE"), (2.5, "*REMETTRE* À 0.")]),
    (3.0, "darktower", [B], None, None, None,
     [(0, "ET ELLE NE"), (0.5, "*SAIT* PAS QUE"), (1, "*BOB* A LU"), (1.5, "SON *CONTRAT*.")],
     {"badges": {B: anim(15000, 0, 0.3, 1.2)}}),
    (5.0, "darktower", [B], None, None, None,
     [(0, "*LUNDI* MATIN,"), (0.5, "*BOB* ENTRE DANS"), (1.5, "LA *TOUR* NOIRE"), (2, "DE *DIANE*,"),
      (2.5, "AVEC SON *COMPTEUR*"), (3.5, "TOUT *NEUF* À"), (4, "*15 000 €*.")]),
    (9.5, "boss", [D], None, D, None,
     [(0, "*BIENVENUE*,"), (0.5, "*AVANT* DE COMMENCER,"), (1.5, "TU *SIGNES* TON"), (2, "*NOUVEAU* CONTRAT.")]),
    (12.5, "boss", [B], None, B, "smug",
     [(0, "*CETTE* FOIS,"), (0.5, "*MADAME*,"), (1, "JE LIS *TOUT*,"), (2, "MÊME *LES* LIGNES"), (3, "EN TOUT *PETIT*.")]),
    (16.0, "boss", [], "dcontract", None, None,
     [(0, "BOB *LIT* LE"), (0.5, "*CONTRAT* LIGNE PAR"), (1.5, "*LIGNE*,"), (2, "ET TOUT *EN* BAS,"),
      (2.5, "IL *TROUVE* LE"), (3, "*PIÈGE*.")]),
    (19.5, "boss", [], "dcontract14", None, None,
     [(0, "*BOB* NE DIT"), (0.5, "*RIEN*,"), (1, "IL *SOURIT*,"), (1.5, "ET *QUAND* DIANE"), (2, "*TOURNE* LE DOS,"),
      (2.5, "IL *AJOUTE* UNE"), (3.5, "LIGNE *ENCORE* PLUS"), (4, "*PETITE*,"), (4.5, "JUSTE *EN* DESSOUS.")]),
    (25.0, "boss", [D], None, D, None,
     [(0, "TU AS *FINI* ?"), (0.5, "*JE* SIGNE SANS"), (1, "*LIRE*,"), (1.5, "JE N'AI *PAS*"), (2, "LE *TEMPS*.")]),
    (27.5, "boss", [B], None, None, None,
     [(0, "*TOUTE* LA SEMAINE,"), (1, "BOB *INVENTE* DANS"), (1.5, "SON *NOUVEAU* BUREAU,"), (2.5, "AVEC VUE *SUR*"),
      (3, "TOUTE LA *VILLE*.")]),
    (31.0, "boss", [D], None, D, None,
     [(0, "*TA* MONTRE QUI"), (0.5, "*AFFICHE* LE SALAIRE"), (1.5, "DE *TOUT* LE MONDE,"), (2, "ON *LA* LANCE"),
      (2.5, "*VENDREDI*."), (3, "SOUS *MON* NOM.")]),
    (34.5, "boss", [B], None, B, "smug",
     [(0, "*SOUS* VOTRE NOM,"), (1, "*BIEN* SÛR,"), (1.5, "*MADAME*."), (2, "*COMME* D'HABITUDE.")]),
    (37.5, "darktower", [B, P], None, None, None,
     [(0, "EN *BAS*,"), (0.5, "DEVANT *LA* MACHINE"), (1, "À *CAFÉ*,"), (1.5, "BOB *CROISE* UNE"),
      (2, "*TÊTE* QU'IL CONNAÎT"), (3, "TRÈS *BIEN*.")]),
    (41.0, "darktower", [P], None, P, None,
     [(0, "*BOB* ?"), (0.5, "*DIANE* M'A TOUT"), (1.5, "*PRIS*."), (2, "*MAINTENANT*,"), (2.5, "JE *SERS* LES CAFÉS"),
      (3.5, "À *1 800 €*.")]),
    (45.5, "darktower", [B], None, B, "smug",
     [(0, "UN *CAFÉ*,"), (0.5, "*MONSIEUR*"), (1, "*GRIMAUD*."), (1.5, "ET *CETTE* FOIS,"), (2.5, "C'EST *MOI* QUI"),
      (3, "*LAISSE* LE POURBOIRE.")]),
    (50.0, "darktower", [B], None, B, None,
     [(0, "ET TOI *QUI*"), (0.5, "*REGARDES*,")]),
    (51.0, "darktower", [B], "subscribe", B, None,
     [(0, "*ABONNE-TOI*,"), (0.5, "PARCE *QUE* VENDREDI,"), (1.5, "*QUELQU'UN* VA PERDRE"),
      (2, "*BEAUCOUP* PLUS QU'UN"), (3, "*CAFÉ*.")]),
    (54.5, "night", [S], None, None, "worried",
     [(0, "LE *SOIR*,"), (0.5, "*SARAH* APPELLE BOB,"), (1.5, "*COMPLÈTEMENT*"), (2, "*PANIQUÉE*.")]),
    (57.0, "openspace", [S], None, S, None,
     [(0, "*BOB*,"), (0.5, "DIANE A *RACHETÉ*"), (1.5, "*L'ENTREPRISE* DE GRIMAUD"), (2.5, "*POUR* 1 €,"),
      (3, "ELLE VA *RENVOYER*"), (4, "*TOUT* LE MONDE !")]),
    (62.0, "boss", [B], None, B, "smug",
     [(0, "*ELLE* VEUT TOUT,"), (1, "*MAIS* ELLE N'A"), (2, "TOUJOURS *PAS* LU"), (2.5, "SON *CONTRAT*.")]),
    (65.5, "boss", [], "project", None, None,
     [(0, "TARD *DANS* LA NUIT,"), (0.5, "*DANS* LE BUREAU DE DIANE,"), (1.5, "BOB *TROUVE* UN DOSSIER"),
      (2.5, "AVEC SON *NOM*"), (3.5, "ÉCRIT EN *ROUGE*.")]),
    (69.5, "boss", [D], None, D, None,
     [(0, "TU N'AURAIS *PAS*"), (1, "DÛ *ENTRER* ICI,"), (1.5, "*BOB*."), (2, "*VENDREDI*,"), (2.5, "TON *COMPTEUR*"),
      (3, "*RETOMBE* À 0.")]),
    (73.0, "boss", [B], None, B, "smug",
     [(0, "*VENDREDI*,"), (1, "*MADAME*,"), (1.5, "ON *VERRA* BIEN"), (2.5, "QUI A *LU*"), (3, "LA *LIGNE* 14.")]),
    (77.5, "boss", [], "dcontract14", None, None,
     [(0, "BOB A *CACHÉ*"), (0.5, "UNE LIGNE *SECRÈTE*"), (1, "DANS *LE* CONTRAT"), (1.5, "*DE* DIANE."),
      (2, "*ALORS* TOI,"), (2.5, "*D'APRÈS* TOI,"), (3, "*QU'EST-CE* QU'IL A"), (3.5, "*ÉCRIT* ?"),
      (4, "ABONNE-TOI *POUR LA SUITE*")]),
    (82.0, "night", [], "endcard", None, None, [(0, " ")]),
]
# le bandeau affiche 15 000 € dans tout l'épisode
SC = [row if len(row) > 7 else row + ({},) for row in SC]
for row in SC:
    row[7].setdefault("banner", "15 000 €")

if __name__ == "__main__":
    rn.run(SC, VOICE, OUT)
