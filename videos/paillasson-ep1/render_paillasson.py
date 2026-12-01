#!/usr/bin/env python3
"""« Le Paillasson », épisode 1, calé sur la voix off séparée (videos/separation/paillasson/voix_off.mp3).

Même recette que les épisodes de Bob/Momo : on garde la voix, on refait toute l'image
avec nos propres personnages. Temps relevés sur les sous-titres de la vidéo d'origine (à 0,3 s près).
Usage : python3 render_paillasson.py
"""
import os, sys, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "momo-ep1"))
import render as r
import render_narrateur as rn
from PIL import Image

VOICE = os.path.join(HERE, "..", "separation", "paillasson", "voix_off.mp3")
OUT = os.path.join(HERE, "le-paillasson-ep1.mp4")
W, H = r.W, r.H

# ---------------------------------------------------------------- décors
def bg_apart(im, d):
    """Salon : mur chaud, grande fenêtre sur la ville, canapé."""
    r.vgrad(d, (196, 160, 130), (150, 112, 88))
    d.rectangle((560, 180, 1020, 980), fill=(70, 90, 130))                      # fenêtre
    for i in range(14):
        x = 580 + i * 32; hgt = random.randint(250, 600)
        d.rectangle((x, 980 - hgt, x + 26, 980), fill=(40, 50, 80))
        for y in range(980 - hgt + 10, 970, 30):
            if random.random() < 0.5:
                d.rectangle((x + 6, y, x + 14, y + 10), fill=(250, 220, 140))
    d.rectangle((560, 180, 1020, 980), outline=(240, 235, 225), width=18)
    d.rectangle((0, 1300, W, H), fill=(120, 80, 55))                            # parquet
    d.rounded_rectangle((40, 1050, 520, 1350), radius=40, fill=(110, 40, 50))   # canapé
    d.rounded_rectangle((60, 980, 500, 1120), radius=40, fill=(130, 50, 60))
    d.ellipse((800, 1080, 900, 1300), fill=(60, 120, 60))                       # plante

def bg_gala(im, d):
    """Soirée d'entreprise : salle sombre, lustre doré, baies vitrées sur la ville la nuit."""
    r.vgrad(d, (20, 22, 40), (8, 8, 16))
    for i in range(24):
        x = i * 46; hgt = random.randint(300, 800)
        d.rectangle((x, 1150 - hgt, x + 40, 1150), fill=(25, 30, 55))
        for y in range(1150 - hgt + 12, 1140, 28):
            if random.random() < 0.45:
                d.rectangle((x + 8, y, x + 18, y + 10), fill=(255, 210, 120))
    d.ellipse((340, 120, 740, 220), outline=(240, 200, 110), width=14)        # lustre
    for k in range(9):
        x = 360 + k * 45
        d.line((x, 170, x, 260), fill=(255, 225, 150), width=6)
    d.rectangle((0, 1150, W, H), fill=(70, 60, 55))                             # marbre
    for k in range(8):
        d.line((k * 160, 1150, k * 160 - 300, H), fill=(110, 95, 85), width=6)
    for x in (120, 960):                                                         # invités flous
        d.ellipse((x - 60, 900, x + 60, 1020), fill=(60, 40, 70))
        d.rounded_rectangle((x - 90, 1000, x + 90, 1400), radius=60, fill=(30, 30, 45))

def bg_street(im, d):
    """Rue la nuit, berline noire devant la tour."""
    r.vgrad(d, (14, 16, 30), (30, 30, 44))
    d.rectangle((150, 0, 930, 1200), fill=(28, 32, 52))
    for y in range(60, 1180, 70):
        for x in range(190, 900, 90):
            if random.random() < 0.6:
                d.rectangle((x, y, x + 50, y + 36), fill=(240, 200, 120))
    d.rectangle((0, 1200, W, H), fill=(35, 35, 40))
    d.rounded_rectangle((120, 1250, 960, 1560), radius=90, fill=(12, 12, 14))  # voiture
    d.rounded_rectangle((260, 1130, 820, 1300), radius=70, fill=(18, 18, 22))
    for x in (260, 820):
        d.ellipse((x - 90, 1480, x + 90, 1660), fill=(30, 30, 32), outline=(150, 150, 155), width=10)

def bg_lobby(im, d):
    """Entrée de la soirée : comptoir d'accueil, porte vitrée, tapis rouge."""
    r.vgrad(d, (90, 70, 50), (50, 38, 30))
    d.rectangle((300, 150, 780, 1200), fill=(170, 190, 200))                    # porte vitrée
    d.rectangle((300, 150, 780, 1200), outline=(212, 160, 23), width=16)
    d.line((540, 150, 540, 1200), fill=(212, 160, 23), width=10)
    d.rectangle((0, 1200, W, H), fill=(60, 50, 44))
    d.polygon([(380, 1200), (700, 1200), (900, H), (180, H)], fill=(160, 25, 35))  # tapis rouge
    d.rounded_rectangle((680, 1000, 1060, 1320), radius=20, fill=(30, 25, 22))     # comptoir

r.BG_FUNCS.update(apart=bg_apart, gala=bg_gala, street=bg_street, lobby=bg_lobby)

# ---------------------------------------------------------------- personnages
GREY, GREEN, GOLD, RED = (r.BADGE_STYLES[k] for k in ("grey", "green", "gold", "red"))
BLUE = r.CHARS["momo"]["head"]
r.CHARS["bruno"] = dict(head=BLUE, skin=BLUE, shirt=(175, 175, 172), pants=(120, 120, 125),
                        glasses=True, tuft=True, beard=(95, 130, 160), brows="happy", hero=True,
                        stains=[(250, 700, 22), (420, 820, 30), (300, 950, 18), (460, 640, 14)],
                        badge=("LE PAILLASSON",) + RED)
r.CHARS["bruno_pdg"] = dict(head=BLUE, skin=BLUE, shirt=(28, 38, 80), inner=(245, 245, 248), tie=(170, 25, 45),
                            pants=(28, 38, 80), glasses=True, tuft=True, brows="smug", hero=True,
                            badge=("PDG",) + GOLD)
r.CHARS["bruno_secret"] = dict(r.CHARS["bruno_pdg"], badge=("???",) + GOLD)   # en costume, avant la révélation
r.CHARS["vanessa"] = dict(r.CHARS["vautrin"], badge=("MANAGER",) + GREEN)
r.CHARS["vanessa_gala"] = dict(r.CHARS["vautrin"], shirt=(14, 110, 90), pants=(14, 110, 90), badge=("MANAGER",) + GREEN)
r.CHARS["vanessa_gala"].pop("inner", None)
r.CHARS["amant"] = dict(skin=(150, 100, 70), shirt=(22, 22, 26), inner=(22, 22, 26), tie=(212, 160, 23),
                        pants=(22, 22, 26), hair=(20, 18, 18), hairstyle="short", brows="smug",
                        badge=("LE COLLÈGUE",) + GREY)
r.CHARS["directeur"] = dict(r.CHARS["delcourt"], skin=(240, 210, 150), brows="happy", badge=("DIRECTEUR",) + GREEN)
r.CHARS["voiturier"] = dict(skin=(225, 180, 140), shirt=(30, 30, 34), inner=(250, 250, 250), bow=(20, 20, 22),
                            pants=(30, 30, 34), hair=(90, 60, 40), hairstyle="short", brows="worried",
                            badge=("ACCUEIL",) + GREY)

# ---------------------------------------------------------------- incrustations
_prev_overlay = r.overlay_img
def overlay_img(kind):
    T = r.text_img
    if kind == "title":
        a = r.pill("LE PAILLASSON", 40, r.WHITE, (190, 30, 35), (190, 30, 35), radius=8)
        b = T("ÉPISODE 1", 120, r.WHITE, stroke=6)
        im = Image.new("RGBA", (max(a.width, b.width), a.height + b.height + 10), (0, 0, 0, 0))
        im.alpha_composite(a, ((im.width - a.width) // 2, 0)); im.alpha_composite(b, ((im.width - b.width) // 2, a.height + 10))
        return im, 1300
    if kind == "sale":  # l'acte de rachat de l'entreprise de Vanessa
        return r.card([(T("✓ RACHAT CONCLU", 70, (30, 140, 60)), 0),
                       (T("ENTREPRISE DE VANESSA", 50, (50, 50, 50)), 0),
                       (T("NOUVEAU PROPRIÉTAIRE :", 46, (90, 90, 90)), 0),
                       (T("BRUNO", 140, (20, 20, 20)), 0)], w=880), 420
    if kind == "endcard":
        return r.card([(T("ÉPISODE 2", 130, (240, 240, 240)), 0), (T("LA SURPRISE", 64, (245, 197, 24)), 0),
                       (T("ABONNE-TOI POUR LA SUITE", 50, (240, 240, 240)), 0)],
                      w=880, bg=(14, 14, 18), border=(14, 14, 18)), 560
    return _prev_overlay(kind)
r.overlay_img = overlay_img
r._ov_cache.clear()
r.BANNER_TEXT = "BRUNO : "

# ---------------------------------------------------------------- scénario
B, BP, BS, V, VG, L, D, A = "bruno", "bruno_pdg", "bruno_secret", "vanessa", "vanessa_gala", "amant", "directeur", "voiturier"
PAIL = {"banner": "PAILLASSON", "banner_red": True}
SECRET = {"banner": "PATRON SECRET"}
PDG = {"banner": "PDG"}

SC = [
    # --- à la maison
    (0.0, "apart", [V], "title", V, None,
     [(0, "CE SOIR *TU*"), (1.0, "*VIENS* À LA"), (1.3, "SOIRÉE DE MA *BOÎTE*")], PAIL),
    (2.3, "apart", [B], None, B, "happy",
     [(0, "*ENFIN* MERCI MON"), (0.7, "*BÉBÉ* D'AMOUR"), (1.4, "JE METS *QUOI*")], PAIL),
    (4.0, "apart", [V], None, V, None,
     [(0, "DÉJÀ DES *VÊTEMENTS*"), (1.0, "*PROPRES* ET COUPE CETTE BARBE"), (1.7, "ON DIRAIT *UN*"),
      (2.3, "*PAILLASSON*")], PAIL),
    (6.7, "kitchen", [B], None, B, "happy",
     [(0, "TOUT *POUR* TOI"), (0.6, "MON PETIT *CHAT*"), (1.3, "TU VAS *ÊTRE*"), (1.6, "*FIER*")], PAIL),
    (8.7, "apart", [V], None, V, None,
     [(0, "COMMENCE PAR *ÊTRE*"), (1.0, "*PRÉSENTABLE* 1 BISOU")], PAIL),
    (10.3, "apart", [B], None, B, "happy",
     [(0, "POUR ME *MOTIVER*")], PAIL),
    (11.0, "apart", [V], None, V, None,
     [(0, "MON BÉBÉ *NON*"), (1.0, "ET CE *SOIR*"), (1.3, "TU ME *COLLES*"), (1.7, "*PAS* COMPRIS")], PAIL),
    (13.3, "kitchen", [B], None, B, "happy",
     [(0, "PROMIS MON *P'TIT*"), (0.7, "*CHAT* JE SERAI SAGE")], PAIL),
    (15.0, "apart", [V], None, V, None,
     [(0, "ET M'APPELLE *PAS*"), (0.3, "COMME ÇA *DEVANT* EUX")], PAIL),
    (16.0, "apart", [B], None, B, "happy",
     [(0, "C'EST *BON* BÉBÉ")], PAIL),
    (17.0, "apart", [V], None, V, None,
     [(0, "*IL* VIENT IL EST"), (0.7, "TOUT *CONTENT* LE PAUVRE")], PAIL),
    (19.0, "apart", [B, V], None, B, "happy",
     [(0, "TU *PARLES* DE"), (0.3, "*MOI* MON BÉBÉ"), (0.7, "*D'AMOUR*")], PAIL),
    (20.0, "apart", [V], None, V, None,
     [(0, "*OUI* VA"), (0.7, "TE LAVER BRUNO *SÉRIEUSEMENT*")], PAIL),
    (21.7, "apart", [V], None, V, None,
     [(0, "BREF MON *CŒUR*"), (0.6, "*JE* LE RENVOIE"), (1.3, "APRÈS LE *BONJOUR*"), (1.6, "*AU* DIRECTEUR"),
      (2.3, "APRÈS J'SUIS *TOUTE*"), (3.0, "*À* TOI")], PAIL),
    # --- la révélation
    (25.0, "kitchen", [B], None, B, "sad",
     [(0, " "), (0.7, "ELLE ME *TROMPE*")], PAIL),
    (26.3, "kitchen", [], "sale", None, None,
     [(0, "*ALORS* QUE JE"), (0.4, "VIENS DE *RACHETER*"), (1.0, "*SA* BOÎTE")], SECRET),
    (28.3, "kitchen", [B], None, B, "smug",
     [(0, "*TU* VAS RENCONTRER"), (0.7, "LE VRAI *PATRON*"), (1.4, "MON *P'TIT* CHAT"), (2.0, "ET LUI *IL*"),
      (2.4, "FAIT PAS LA *VAISSELLE*")], SECRET),
    (31.7, "apart", [B], None, B, "smug",
     [(0, "TU VOULAIS *1*"), (0.3, "*MARI* PRÉSENTABLE MON"), (1.3, "P'TIT *CHAT*"), (2.0, "TU VAS *ÊTRE*"),
      (2.3, "*SERVI*")], SECRET),
    (34.7, "apart", [BS], None, BS, "smug",
     [(0, "*CE* SOIR JE"), (0.3, "REMETS *CE* COSTUME"), (1.3, "*ET* TOI JE"), (1.6, "TE *REMETS* À"),
      (2.0, "TA *PLACE*")], SECRET),
    # --- Vanessa s'en va
    (37.3, "apart", [B, V], None, V, None,
     [(0, "T'ES *ENCORE* À"), (0.4, "*POIL*"), (1.0, "J'AI *1* URGENCE"), (1.7, "JE PARS *DEVANT*")], SECRET),
    (39.7, "apart", [B], None, B, "happy",
     [(0, "1 *URGENCE* MON"), (0.3, "*PETIT* CHAT"), (1.0, "JE PEUX *T'AIDER*")], SECRET),
    (41.3, "apart", [V], None, V, None,
     [(0, "OUI EN *RESTANT*"), (0.7, "*ICI* PENDANT QUE"), (1.4, "JE ME *DÉPÊCHE*")], SECRET),
    (43.3, "apart", [B], None, B, "smug",
     [(0, "COMME TU *VEUX*"), (0.4, "MON BÉBÉ *PRENDS*"), (1.0, "1 *TAXI*")], SECRET),
    (45.0, "apart", [V], None, V, None,
     [(0, " "), (0.3, "FAIS *PAS* TON"), (1.0, "INTÉRESSANT *DEVANT* MON"), (1.3, "*DIRECTEUR* SURTOUT")], SECRET),
    # --- la soirée
    (47.0, "gala", [L], None, L, None,
     [(0, " "), (0.3, "T'ES *MAGNIFIQUE*"), (1.3, "*ALORS* IL EST"), (1.7, "OÙ TON *PAILLASSON*")], SECRET),
    (49.3, "gala", [VG], None, VG, None,
     [(0, "IL SE *FAIT*"), (0.7, "BEAU *POUR* MOI"), (1.0, "IL EST *MIGNON*"), (1.7, "QUAND IL Y *CROIT*")], SECRET),
    (51.7, "gala", [L], None, L, None,
     [(0, "TU VAS *PAS*"), (0.3, "*ME* LE LAISSER"), (1.0, "TOUTE LA *SOIRÉE*")], SECRET),
    (53.3, "gala", [VG, L], None, VG, None,
     [(0, "1 *BONJOUR* AU"), (0.7, "*DIRECTEUR* ET HOP"), (1.4, "RETOUR *CANAPÉ* PARFAIT")], SECRET),
    (56.0, "gala", [L, VG], None, L, None,
     [(0, "*CE* SOIR JE"), (0.7, "TE GARDE *POUR*"), (1.0, "*MOI*")], SECRET),
    # --- Bruno arrive
    (57.3, "street", [A], None, A, None,
     [(0, "MONSIEUR LE *PRÉSIDENT*"), (1.0, "*NOUS* SOMMES PRÊTS"), (1.7, "*À* PARTIR"), (2.7, "JE *PRÉVIENS* DE"),
      (3.4, "VOTRE *ARRIVÉE*")], SECRET),
    (61.3, "street", [BS], None, BS, "smug",
     [(0, "*NON*"), (0.4, "*JE* LEUR FAIS"), (1.0, "*LA* SURPRISE"), (2.0, "*ON* VERRA AVEC"), (2.7, "*LEQUEL* DE MES"),
      (3.4, "EMPLOYÉS *MA* FEMME"), (4.0, "ME *TROMPE*")], SECRET),
    (65.3, "gala", [D, VG], None, D, None,
     [(0, "*VANESSA*"), (1.0, "*VOTRE* MARI NOUS"), (1.7, "FAIT *L'HONNEUR* DE VENIR")], SECRET),
    (67.7, "gala", [VG], None, VG, None,
     [(0, "*OUI* IL DÉCOUVRE"), (1.0, "LES *SOIRÉES* OÙ"), (1.6, "ON VIENT *HABILLÉ*")], SECRET),
    (70.0, "gala", [D], None, D, None,
     [(0, "QU'IL *FASSE* BONNE"), (0.7, "IMPRESSION NOTRE *NOUVEAU*"), (1.3, "*PDG* ARRIVE CE SOIR")], SECRET),
    (72.3, "gala", [VG], None, VG, None,
     [(0, "*AH* OUI VOUS"), (0.7, "L'AVEZ DÉJÀ *RENCONTRÉ*")], SECRET),
    (74.3, "gala", [D], None, D, None,
     [(0, "JAMAIS *ALORS* CE"), (0.7, "SOIR AUCUNE *FAUSSE* NOTE")], SECRET),
    (75.7, "lobby", [A], None, A, None,
     [(0, "*BONSOIR* MONSIEUR VOTRE"), (1.3, "*NOM* S'IL VOUS"), (1.6, "*PLAÎT*")], SECRET),
    (77.3, "lobby", [BP], None, BP, "smug",
     [(0, "*BRUNO* DELCOURT"), (1.0, "JE SUIS *PDG*")], PDG),
    (79.0, "lobby", [A], None, A, None,
     [(0, "*EXCUSEZ-MOI* JE PRÉVIENS"), (0.7, "LE *DIRECTEUR* IL"), (1.3, "VOUS ATTEND AVEC *IMPATIENCE*")], PDG),
    (81.3, "lobby", [BP], None, BP, "smug",
     [(0, "*SURTOUT* PAS MA"), (1.0, "FEMME M'A *FAIT*"), (1.4, "DÉJÀ 1 *SURPRISE*"), (2.7, "*OUI* À MON"),
      (3.4, "*TOUR* DE LUI"), (3.7, "EN FAIRE *1*")], PDG),
    (85.8, "gala", [], "endcard", None, None, [(0, " ")], PDG),
]

if __name__ == "__main__":
    rn.run(SC, VOICE, OUT)
