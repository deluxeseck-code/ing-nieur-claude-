#!/usr/bin/env python3
"""Épisode 8 « La revanche », calé sur la voix du narrateur, avec effets renforcés (fx.py).

Temps relevés sur les sous-titres de la vidéo d'origine (à 0,5 s près).
Usage : python3 render_ep8.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
for sub in ("momo-ep7", "momo-ep6", "momo-ep5", "momo-ep4", "momo-ep3", "momo-ep2", "momo-ep1"):
    sys.path.insert(0, os.path.join(HERE, "..", sub))
import render as r
import render_ep7  # noqa: F401
import fx
from PIL import Image, ImageDraw

VOICE = os.path.join(HERE, "..", "separation", "ep8", "voix_off.mp3")
OUT = os.path.join(HERE, "salaire-de-bob-ep8_la-revanche.mp4")

# ---------------------------------------------------------------- décor : parloir de prison
def bg_prison(im, d):
    r.vgrad(d, (70, 100, 100), (30, 45, 48))
    for x in range(0, r.W, 120):
        d.rectangle((x, 0, x + 14, 1300), fill=(40, 55, 58))       # barreaux
    d.rectangle((0, 1250, r.W, 1290), fill=(90, 110, 110))
    for x in (100, 900):
        d.rectangle((x, 700, x + 70, 900), fill=(25, 25, 28))       # téléphones du parloir
    r.vgrad(d, (80, 95, 95), (35, 42, 44), 1290, r.H)
r.BG_FUNCS["prison"] = bg_prison

GOLD, GREY, GREEN, RED = (r.BADGE_STYLES[k] for k in ("gold", "grey", "green", "red"))
r.CHARS["sandrine"]["badge"] = ("15 000 €",) + GREEN
r.CHARS["milliard"]["badge"] = ("0 €",) + RED
r.CHARS["police"] = dict(skin=(200, 150, 110), shirt=(30, 40, 70), inner=(200, 210, 230), pants=(25, 30, 50),
                         hair=(20, 22, 40), hairstyle="short", cap=(25, 32, 60),
                         badge=("3 200 €",) + GREY, brows="angry")
r.CHARS["reine"] = dict(skin=(242, 210, 180), shirt=(235, 230, 220), inner=(170, 80, 200), pants=(40, 30, 50),
                        hair=(235, 195, 80), hairstyle="bob", badge=("10 000 000 000 €",) + GOLD, brows="smug")

_prev_overlay = r.overlay_img
def overlay_img(kind):
    T = r.text_img
    if kind == "title":
        a = r.pill("LA REVANCHE", 40, r.WHITE, (190, 30, 35), (190, 30, 35), radius=8)
        b = T("ÉPISODE 8", 120, r.WHITE, stroke=6)
        im = Image.new("RGBA", (max(a.width, b.width), a.height + b.height + 10), (0, 0, 0, 0))
        im.alpha_composite(a, ((im.width - a.width) // 2, 0)); im.alpha_composite(b, ((im.width - b.width) // 2, a.height + 10))
        return im, 1300
    if kind == "plaque":
        return r.card([(T("BOB", 150, (120, 85, 10)), 0), (T("DIRECTEUR", 64, (120, 85, 10)), 0)],
                      w=700, bg=(225, 185, 70), border=(150, 110, 20)), 380
    if kind == "envelope":
        return r.card([(T("✉ ENVELOPPE", 70, (110, 70, 30)), 0), (T("50 000 €", 130, (30, 120, 50)), 0),
                       (T("« JUSTE POUR COMMENCER »", 46, (110, 70, 30)), 0)],
                      w=760, bg=(220, 180, 120), border=(140, 100, 50), rot=3), 380
    if kind == "rec":
        return r.card([(T("● REC", 70, (230, 50, 50)), 0), (T("▮▯▮▮▯▮▮▯▮▮▯▮", 70, (60, 220, 120)), 0),
                       (T("« VOLE LES CODES DU COFFRE »", 46, (230, 230, 230)), 0)],
                      w=760, bg=(20, 22, 26), border=(60, 60, 66)), 360
    if kind == "codes":
        return r.card([(T("CODE DU COFFRE", 66, (40, 40, 40)), 0), (T("4 8 1 5", 150, (30, 30, 30)), 0),
                       (T("✗ FAUX", 90, (200, 30, 40)), 0)], w=700, rot=-4), 360
    if kind == "endcard":
        return r.card([(T("ÉPISODE 9", 130, (240, 240, 240)), 0), (T("LA REINE", 64, (245, 197, 24)), 0),
                       (T("ABONNE-TOI POUR LA SUITE", 50, (240, 240, 240)), 0)],
                      w=880, bg=(14, 14, 18), border=(14, 14, 18)), 560
    return _prev_overlay(kind)
r.overlay_img = overlay_img
for k in ("plaque", "envelope", "rec", "codes"):
    fx.DOCS.add(k); fx.LOW_CAPTION.add(k)
r._ov_cache.clear()

B, S, M, PO, Q = "momo", "sandrine", "milliard", "police", "reine"
def anim(a, b, t0=0.0, t1=0.0): return dict(a=a, b=b, t0=t0, t1=t1)
S65 = {"badges": {S: anim(65000, 65000)}}

SC = [
    (0.0, "boss", [S], "title", None, None,
     [(0, "*L'ANCIEN*"), (0.5, "*MILLIARDAIRE*"), (1, "N'A PLUS UN *EURO*,"), (1.5, "MAIS *IL* VIENT"), (2, "DE *PAYER* SARAH"),
      (2.5, "POUR *QU'ELLE*"), (3, "*TRAHISSE* BOB.")],
     {"badges": {S: anim(15000, 65000, 1.8, 2.4)}}),
    (3.5, "stage", [B, "delcourt"], None, None, None,
     [(0, "*HIER*,"), (0.5, "*GRÂCE* À BOB,"), (1, "LE *VIEUX* GRIMAUD"), (2, "A *RÉCUPÉRÉ* SON"), (2.5, "*ENTREPRISE*,"),
      (3, "ET *IL* A"), (3.5, "NOMMÉ *BOB* DIRECTEUR.")], {"badges": {"delcourt": anim(1e9, 1e9)}}),
    (8.0, "boss", [], "plaque", None, None,
     [(0, "CE *MATIN*,"), (0.5, "SUR *LA* PORTE"), (1, "DE *SON* NOUVEAU"), (1.5, "*BUREAU*,"), (2, "IL Y *A*"),
      (2.5, "*BOB* EN LETTRES DORÉES.")], {"sfx": [(0.4, "ding")]}),
    (11.5, "boss", [B], None, B, None,
     [(0, "*SARAH*,"), (0.5, "À *PARTIR*"), (1, "*D'AUJOURD'HUI*,"), (1.5, "TU ES *MON*"), (2, "*BRAS* DROIT.")]),
    (14.5, "boss", [S], None, S, None,
     [(0, "*MERCI*,"), (0.5, "*JE* NE TE"), (1, "*LÂCHERAI*"), (1.5, "*JAMAIS*.")]),
    (16.5, "kitchen", [S, M], None, None, None,
     [(0, "*MAIS* À MIDI,"), (1, "DEVANT *LE* CAFÉ,"), (1.5, "*L'ANCIEN*"), (2, "*MILLIARDAIRE*"), (2.5, "ATTEND *SARAH*.")]),
    (19.5, "kitchen", [M], None, M, None,
     [(0, "*DONNE-MOI* LES CODES"), (1, "DU *COFFRE* DE BOB,"), (2, "ET *MES* AMIS"), (2.5, "TE *PAIERONT* UN"), (3.5, "*MILLION*.")]),
    (23.5, "kitchen", [], "envelope", None, None,
     [(0, "IL *LUI* GLISSE"), (0.5, "UNE *ENVELOPPE*"), (1, "*PLEINE* DE BILLETS"), (2, ": *50 000*,"), (2.5, "JUSTE *POUR* COMMENCER.")],
     {"sfx": [(1.9, "kaching")]}),
    (27.0, "kitchen", [S], None, S, "worried",
     [(0, "*D'ACCORD*…"), (0.5, "*CE* SOIR,"), (1, "TU *AURAS* LES"), (2, "*CODES*.")], S65),
    (29.5, "boss", [S], None, None, None,
     [(0, "*L'APRÈS-MIDI*,"), (0.5, "*BOB* REMARQUE UN"), (1.5, "*DÉTAIL* : LE"), (2, "*COMPTEUR* DE SARAH"), (3, "EST *PASSÉ* DE"),
      (3.5, "*15 000* À"), (4, "*65 000*,"), (4.5, "D'UN *COUP*.")],
     {"badges": {S: anim(15000, 65000, 3.0, 4.4)}}),
    (35.5, "boss", [B], None, B, None,
     [(0, "D'OÙ *VIENNENT* CES"), (1, "*50 000 €* ?")]),
    (37.5, "boss", [S], None, S, "smug",
     [(0, "*JE* LES AI"), (0.5, "*PRIS* POUR LE"), (1.5, "*BOB*."), (2, "ET *J'AI* TOUT"), (2.5, "*ENREGISTRÉ*.")], S65),
    (41.0, "boss", [], "rec", None, None,
     [(0, "ELLE *SORT* SON"), (0.5, "*TÉLÉPHONE*,"), (1, "ET *ON* ENTEND"), (1.5, "LA *VOIX* DU"), (2, "*MILLIARDAIRE* : «"),
      (2.5, "VOLE *LES* CODES"), (3, "DU *COFFRE* ».")], {"sfx": [(0.3, "click")]}),
    (44.5, "boss", [B], None, B, None,
     [(0, "ET *TOI* QUI"), (1, "*REGARDES*,")]),
    (46.0, "boss", [B], "subscribe", B, "smug",
     [(0, "*ABONNE-TOI*,"), (0.5, "*PARCE* QUE CE"), (1, "*SOIR*,"), (1.5, "C'EST *NOUS* QUI"), (2.5, "*TENDONS* LE PIÈGE.")]),
    (49.5, "street", [], "codes", None, None,
     [(0, "LE *SOIR*,"), (0.5, "SARAH *LUI* DONNE"), (1, "UN *PAPIER* AVEC"), (1.5, "LES *CODES*…"), (2, "MAIS *BOB* LES"),
      (2.5, "A *CHANGÉS* UNE"), (3, "*HEURE* AVANT.")]),
    (53.5, "boss", [M], None, None, None,
     [(0, "IL *TAPE* LES"), (0.5, "*FAUX* CODES DEVANT"), (1.5, "LE *COFFRE*."), (2, "*L'ALARME* HURLE,"), (2.5, "ET *LA* POLICE"),
      (3, "*ARRIVE* EN 2"), (3.5, "*MINUTES*.")], {"impact": True}),
    (57.5, "boss", [M], None, M, "worried",
     [(0, "*BOB* !"), (0.5, "TU *M'AS* PIÉGÉ !")], {"impact": True}),
    (59.5, "boss", [B], None, B, "smug",
     [(0, "C'EST *VOUS* QUI"), (0.5, "*AVEZ* VOULU VOLER."), (1.5, "*MOI*,"), (2, "J'AI *JUSTE* CHANGÉ"), (2.5, "*LES* CODES.")]),
    (63.5, "boss", [PO], None, PO, None,
     [(0, "*TENTATIVE* DE VOL."), (1, "VOUS *VENEZ* AVEC"), (1.5, "*NOUS*,"), (2, "*MONSIEUR*.")], {"sfx": [(0.1, "boom")]}),
    (66.0, "boss", [M, PO], None, None, None,
     [(0, "LES *POLICIERS*"), (0.5, "*L'EMMÈNENT*,"), (1, "ET *SARAH* REND"), (1.5, "LES *50 000*.")]),
    (68.0, "boss", [S], None, None, None,
     [(0, "LES *50 000*."), (0.5, "*COMPTEUR*"), (1, "*REDESCEND* À 15"), (1.5, "*000*.")],
     {"badges": {S: anim(65000, 15000, 0.4, 1.4)}}),
    (70.0, "boss", [B], None, B, None,
     [(0, "*SARAH*,"), (0.5, "POUR TA *LOYAUTÉ*,"), (1.5, "TON *SALAIRE* DOUBLE."), (3, "*DÈS* CE SOIR.")]),
    (74.0, "boss", [S], None, None, None,
     [(0, "ET LE *COMPTEUR*"), (1, "DE *SARAH* MONTE"), (2, ": 15 *000*…"), (2.5, "30 *000*.")],
     {"badges": {S: anim(15000, 30000, 1.5, 2.8)}}),
    (77.0, "prison", [M, Q], None, None, None,
     [(0, "MAIS *EN* PRISON,"), (0.5, "*L'ANCIEN*"), (1, "*MILLIARDAIRE*"), (1.5, "*REÇOIT* UNE VISITE"), (2.5, ": UNE *FEMME*"),
      (3, "DONT LE *COMPTEUR*"), (3.5, "*AFFICHE* 10 MILLIARDS.")], {"impact": True}),
    (81.5, "prison", [Q], None, Q, None,
     [(0, "TU AS *PERDU*"), (1, "CONTRE *UN* EMPLOYÉ"), (1.5, "À *0 €*."), (2, "*LAISSE-MOI*"), (2.5, "*FAIRE*."),
      (3, "JE NE *PERDS*"), (3.5, "*JAMAIS*.")]),
    (86.0, "prison", [Q], None, None, None,
     [(0, "*UNE* FEMME À"), (0.5, "10 *MILLIARDS* VEUT"), (1.5, "*S'ATTAQUER* À BOB.")]),
    (88.0, "stage", [B], None, None, "worried",
     [(0, "*ALORS* TOI,"), (0.5, "TU *CROIS* QUE"), (1, "BOB *PEUT* ENCORE"), (1.5, "*GAGNER* ?"), (2, "ABONNE-TOI *POUR LA SUITE*")]),
    (90.5, "night", [], "endcard", None, None, [(0, " ")]),
]
SC = [row if len(row) > 7 else row + ({},) for row in SC]
for row in SC:
    extra = row[7]
    extra.setdefault("banner", "3 100 000 €")
    extra.setdefault("badges", {}).setdefault(B, anim(3_100_000, 3_100_000))
    extra["badges"].setdefault(S, anim(30000, 30000) if row[0] >= 74 else anim(15000, 15000))

if __name__ == "__main__":
    fx.run_fx(SC, VOICE, OUT)
