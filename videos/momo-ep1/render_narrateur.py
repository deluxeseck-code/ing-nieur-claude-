#!/usr/bin/env python3
"""Version calée sur la voix du narrateur (videos/separation/voix_off.mp3).

Les temps (en secondes) viennent des sous-titres de la vidéo d'origine, relevés à 0,5 s près.
Chaque scène : (début, décor, personnages, incrustation, qui parle, humeur, [(t, sous-titre), ...])
"""
import os, subprocess
import render as r

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE = os.path.join(HERE, "..", "separation", "voix_off.mp3")
OUT = os.path.join(HERE, "salaire-de-momo-ep1_voix-narrateur.mp4")

# ---- personnages : mêmes dessins, salaires de l'histoire racontée
r.CHARS["delcourt"]["badge"] = ("400 000 €", (255, 215, 90), (50, 38, 10), (212, 160, 23))
r.CHARS["sandrine"]["badge"] = ("2 900 €", r.WHITE, (45, 45, 48), (130, 130, 135))
r.CHARS["kevin"]["badge"] = ("3 400 €", r.WHITE, (45, 45, 48), (130, 130, 135))
r.CHARS["gerard"] = dict(skin=(205, 150, 110), shirt=(196, 168, 120), inner=(25, 25, 28), pants=(50, 50, 60),
                         hair=(70, 45, 30), hairstyle="short", badge=("12 000 €", r.WHITE, (18, 90, 45), (50, 200, 100)),
                         brows="angry")
r.BANNER_TEXT = "SALAIRE DE BOB "

# ---- incrustations adaptées au texte du narrateur
_orig_overlay = r.overlay_img
def overlay_img(kind):
    T = r.text_img
    if kind == "title":
        a = r.pill("LE STAGIAIRE", 40, r.WHITE, (190, 30, 35), (190, 30, 35), radius=8)
        b = T("ÉPISODE 1", 120, r.WHITE, stroke=6)
        from PIL import Image
        im = Image.new("RGBA", (max(a.width, b.width), a.height + b.height + 10), (0, 0, 0, 0))
        im.alpha_composite(a, ((im.width - a.width) // 2, 0)); im.alpha_composite(b, ((im.width - b.width) // 2, a.height + 10))
        return im, 1300
    if kind == "error":
        return r.card([(T("PHOTOCOPIEUSE", 70, (40, 40, 40)), 0), (T("EN PANNE", 110, (200, 30, 30)), 0)],
                      w=700, bg=(225, 235, 225)), 420
    if kind == "sale":
        return r.card([(T("✓ VENTE CONCLUE", 70, (30, 140, 60)), 0),
                       (T("APPLICATION « BONJOUR »", 50, (50, 50, 50)), 0),
                       (T("IDÉE DE : BOB (STAGIAIRE)", 46, (190, 30, 35)), 0),
                       (T("3 000 000 €", 140, (20, 20, 20)), 0)], w=880), 420
    if kind == "contract":
        return r.card([(T("CONTRAT DE STAGE", 70, (30, 30, 30)), 0),
                       (T("STAGIAIRE À VIE", 66, (190, 30, 35)), 0),
                       (T("NON PAYÉ", 66, (190, 30, 35)), 0),
                       (T("signé : Bob", 46, (40, 70, 160)), 0)], w=840, rot=3), 330
    if kind == "notebook":
        return r.card([(T("LE PLAN", 64, (40, 60, 140)), 0),
                       (T("La pire idée", 64, (40, 40, 40), squeeze=0.75), 0),
                       (T("de toute sa vie…", 64, (40, 40, 40), squeeze=0.75), 0)],
                      w=760, bg=(250, 246, 220), border=(120, 100, 60), rot=-4), 380
    if kind == "endcard":
        return r.card([(T("ÉPISODE 2", 130, (240, 240, 240)), 0), (T("LE PIÈGE", 64, (245, 197, 24)), 0),
                       (T("ABONNE-TOI POUR LA SUITE", 50, (240, 240, 240)), 0)],
                      w=860, bg=(14, 14, 18), border=(14, 14, 18)), 560
    return _orig_overlay(kind)
r.overlay_img = overlay_img

B, P, G, S, K = "momo", "delcourt", "gerard", "sandrine", "kevin"
SC = [
    (0.0, "openspace", [B], "title", None, None,
     [(0, "DANS CETTE *VILLE*,"), (1, "TON *SALAIRE*"), (1.5, "*S'AFFICHE*"), (2, "*AU-DESSUS* DE TA"), (2.5, "*TÊTE*.")]),
    (3.0, "boss", [P], None, None, None,
     [(0, "BOB *GAGNE* 0 €."), (0.5, "ET SON *PATRON*,"), (1.5, "*400 000 €*,"), (2, "*GRÂCE* À LUI.")]),
    (5.5, "parvis", [K, B, S], None, None, None,
     [(0, "*CHAQUE* MATIN,"), (1, "BOB *ARRIVE* LE"), (1.5, "*PREMIER* À LA"), (2, "*TOUR*,"), (2.5, "AVEC *LE* MÊME"), (3, "*SOURIRE*.")]),
    (9.0, "openspace", [B], None, B, None,
     [(0, "*BONJOUR* TOUT LE MONDE !"), (1, "*BELLE* JOURNÉE POUR"), (2, "*TRAVAILLER* !")]),
    (11.5, "openspace", [S, B, K], None, None, None,
     [(0, "*PERSONNE* NE RÉPOND"), (1, "*ICI*,"), (1.5, "ON NE *PARLE*"), (2, "PAS À *QUELQU'UN*"), (2.5, "*QUI* GAGNE 0.")]),
    (15.0, "openspace", [G], None, G, None,
     [(0, "1 *000* PAGES"), (0.5, "À *PHOTOCOPIER*,"), (1.5, "POUR *DANS* 10"), (2, "*MINUTES* !")]),
    (17.5, "openspace", [B, G], None, None, None,
     [(0, "*GÉRARD*,"), (0.5, "LE *CHEF*,"), (1, "LUI *JETTE* UNE"), (1.5, "PILE *DE* DOSSIERS"), (2, "*DANS* LES BRAS.")]),
    (20.5, "openspace", [B], None, B, None,
     [(0, "*AVEC* PLAISIR,"), (1, "*CHEF* !"), (1.5, "10 *MINUTES*,"), (2, "C'EST *LARGEMENT* ASSEZ !")]),
    (24.0, "repro", [B], None, None, None,
     [(0, "DANS *LA* SALLE"), (0.5, "*DE* PHOTOCOPIE,")]),
    (25.5, "repro", [], "error", None, None,
     [(0, "LA MACHINE *TOMBE*"), (0.5, "EN *PANNE* DÈS"), (1, "LA *PREMIÈRE* PAGE.")]),
    (27.5, "repro", [B], None, B, None,
     [(0, "PAS *GRAVE* !"), (0.5, "JE *VAIS* TOUT"), (1, "*RECOPIER* À LA"), (1.5, "*MAIN* !")]),
    (29.5, "repro", [S], None, S, None,
     [(0, "*BOB*,"), (0.5, "*POURQUOI* TU RESTES"), (1.5, "*ICI* ?"), (2, "TU *GAGNES* 0 €.")]),
    (32.5, "repro", [B], None, B, None,
     [(0, "*PARCE* QUE LE"), (0.5, "*PATRON* M'A PROMIS"), (1.5, "*QU'UN* JOUR,"), (2, "JE SERAI *PAYÉ* !")]),
    (35.5, "repro", [S], None, S, None,
     [(0, "IL DIT *ÇA*"), (1, "À TOUS *LES*"), (1.5, "*STAGIAIRES*,"), (2, "*BOB*,"), (2.5, "*DEPUIS* 20 ANS.")]),
    (39.0, "kitchen", [B], None, None, None,
     [(0, "À *MIDI* PILE,"), (0.5, "BOB *PRÉPARE* LE"), (1, "*CAFÉ* DU PATRON"), (2, ": 3 *SUCRES*,"), (2.5, "*COMME* CHAQUE JOUR.")]),
    (42.5, "kitchen", [B], None, B, None,
     [(0, "ET *TOI* QUI"), (0.5, "*REGARDES*,")]),
    (43.5, "kitchen", [B], "subscribe", B, None,
     [(0, "*ABONNE-TOI*,"), (0.5, "*PARCE* QU'UN JOUR,"), (1.5, "*MON* COMPTEUR VA"), (2.5, "*EXPLOSER*,"), (3, "TU *VAS* VOIR !")]),
    (47.5, "boss", [B, P], None, None, None,
     [(0, "DANS SON *BUREAU*,"), (0.5, "LE *PATRON*,"), (1, "*MONSIEUR*"), (1.5, "*GRIMAUD*,"), (2, "COMPTE *SES* BILLETS.")]),
    (50.5, "boss", [P], None, P, None,
     [(0, "TON *CAFÉ* EST"), (0.5, "*FROID*,"), (1, "TU ES *VIRÉ*.")]),
    (52.5, "boss", [B], None, B, "worried",
     [(0, "OH *NON*,"), (0.5, "*MONSIEUR*,"), (1, "*PITIÉ* !")]),
    (54.0, "boss", [P], None, P, None,
     [(0, "JE *PLAISANTE*."), (1, "TU *NE* ME"), (1.5, "*COÛTES* RIEN,"), (2, "JE *TE* GARDE"), (2.5, "*À VIE*.")]),
    (57.0, "boss", [], "sale", None, None,
     [(0, "MAIS *SUR*"), (0.5, "L'ORDINATEUR DU *PATRON*,"), (1.5, "BOB VOIT *L'IDÉE*"), (2, "QU'IL *AVAIT* MISE"),
      (2.5, "*DANS* LA BOÎTE"), (3, "À *IDÉES*,"), (3.5, "VENDUE 3 *MILLIONS*.")]),
    (61.5, "boss", [B], None, B, "worried",
     [(0, "C'EST *MON* IDÉE,"), (1, "*ÇA* !")]),
    (63.0, "boss", [P], None, P, None,
     [(0, "*RELIS* TON CONTRAT,"), (1, "*BOB*."), (1.5, "TOUT *CE* QUE"), (2, "TU *INVENTES*"), (2.5, "*M'APPARTIENT*.")]),
    (66.0, "boss", [], "contract", None, None,
     [(0, "*EN* BAS DU"), (0.5, "*CONTRAT*,"), (1, "*ÉCRIT* EN TOUT"), (2, "PETIT : *STAGIAIRE*"), (2.5, "*À VIE*,"),
      (3, "NON *PAYÉ*."), (3.5, "ET *LA* SIGNATURE"), (4, "*DE* BOB.")]),
    (70.5, "boss", [B], None, B, "sad",
     [(0, "J'AI *SIGNÉ* ÇA…"), (1.5, "*SANS* LIRE.")]),
    (73.0, "openspace", [B], None, None, "sad",
     [(0, "POUR *LA* PREMIÈRE"), (0.5, "*FOIS*,"), (1, "LE *SOURIRE* DE"), (1.5, "BOB *DISPARAÎT*.")]),
    (75.5, "openspace", [S], None, S, None,
     [(0, "*BOB*,"), (0.5, "*QU'EST-CE* QU'IL T'A"), (1.5, "*FAIT* ?")]),
    (77.5, "openspace", [B], None, B, "sad",
     [(0, "*SARAH*,"), (0.5, "MES *IDÉES*,"), (1, "IL *EN* A"), (1.5, "*VENDU* COMBIEN,"), (2.5, "EN *TOUT* ?")]),
    (80.5, "openspace", [S], None, S, None,
     [(0, "*TOUTES*,"), (0.5, "*BOB*."), (1, "*DEPUIS* 3 ANS,"), (2, "AU *MOINS* 30"), (2.5, "*MILLIONS*.")]),
    (84.0, "night", [B], None, None, "sad",
     [(0, "CE *SOIR-LÀ*,"), (0.5, "BOB NE *RENTRE*"), (1, "PAS *CHEZ* LUI"), (1.5, ": IL *RESTE*"), (2, "*SEUL* DANS LA"), (2.5, "*TOUR*.")]),
    (87.0, "night", [], "notebook", None, None,
     [(0, "ET *IL* ÉCRIT"), (0.5, "*TOUTE* LA NUIT.")]),
    (88.5, "parvis", [B], None, B, "smug",
     [(0, "S'IL *VOLE* MES IDÉES,"), (0.5, "*ALORS* JE VAIS"), (1.5, "LUI *DONNER* LA"), (2, "PIRE *IDÉE* DE"), (2.5, "*TOUTE* SA VIE.")]),
    (92.0, "parvis", [B], "box", None, "smug",
     [(0, "AU PETIT *MATIN*,"), (0.5, "BOB *GLISSE* UNE"), (1, "*ENVELOPPE* DANS LA"), (2, "*BOÎTE* À IDÉES,"),
      (2.5, "AVEC UN *PIÈGE*"), (3, "À *L'INTÉRIEUR*.")]),
    (95.5, "boss", [P], None, None, None,
     [(0, "BOB *VIENT* DE"), (0.5, "*DÉCLARER* LA GUERRE"), (1, "À SON *PATRON*.")]),
    (97.0, "parvis", [B], None, B, "smug",
     [(0, "*ALORS* TOI,"), (0.5, "TU *CROIS* QU'IL"), (1, "PEUT *LE* FAIRE"), (1.5, "*TOMBER* ?"), (2, "ABONNE-TOI *POUR LA SUITE*")]),
    (99.5, "night", [], "endcard", None, None, [(0, " ")]),
]

def build_scenes(SC, VOICE):
    total = r.probe(VOICE)
    scenes = []
    for i, row in enumerate(SC):
        st, bg, chars, ov, spk, mood, timed = row[:7]
        end = SC[i + 1][0] if i + 1 < len(SC) else total
        sc = dict(bg=bg, chars=chars, overlay=ov, speaker=spk, mood=mood, timed=timed,
                  start=st, dur=end - st, cap=" ".join(w for _, w in timed), chunks=[[" "]], vfile=None)
        if len(row) > 7:
            sc.update(row[7])
        scenes.append(sc)
    return total, scenes

def voice_filter(SC):
    """Coupe la voix (et le son TikTok de fin) au début de l'écran de fin, avec un fondu de 0,3 s."""
    cut = SC[-1][0]
    return f"[1:a]aresample=44100,aformat=channel_layouts=stereo,afade=t=out:st={cut - 0.3:.2f}:d=0.3[v];"

def remix(SC, VOICE, OUT):
    """Refait seulement le son d'une vidéo déjà rendue (image copiée telle quelle)."""
    total, scenes = build_scenes(SC, VOICE)
    r.SCENES = scenes
    tmp = os.environ.get("TMPDIR", "/tmp")
    mus = os.path.join(tmp, "narrateur_mus.wav")
    r.build_audio(total, mus)
    tmp_out = OUT + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", OUT, "-i", VOICE, "-i", mus, "-filter_complex",
                    voice_filter(SC) + "[2:a]volume=0.45[m];[v][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-movflags", "+faststart", tmp_out], check=True)
    os.replace(tmp_out, OUT)
    print("OK son refait ->", OUT)

def run(SC, VOICE, OUT):
    """SC : liste de (début, décor, persos, incrustation, qui parle, humeur, sous-titres[, extra dict])."""
    total = r.probe(VOICE)
    scenes = []
    for i, row in enumerate(SC):
        st, bg, chars, ov, spk, mood, timed = row[:7]
        end = SC[i + 1][0] if i + 1 < len(SC) else total
        sc = dict(bg=bg, chars=chars, overlay=ov, speaker=spk, mood=mood, timed=timed,
                  start=st, dur=end - st, cap=" ".join(w for _, w in timed), chunks=[[" "]], vfile=None)
        if len(row) > 7:
            sc.update(row[7])
        scenes.append(sc)
    r.SCENES = scenes
    tmp = os.environ.get("TMPDIR", "/tmp")
    mus = os.path.join(tmp, "narrateur_mus.wav")
    r.build_audio(total, mus)
    nframes = int(total * r.FPS)
    print(f"Durée {total:.1f} s, {nframes} images, {len(scenes)} plans")
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{r.W}x{r.H}",
                           "-r", str(r.FPS), "-i", "-", "-i", VOICE, "-i", mus, "-filter_complex",
                           voice_filter(SC) + "[2:a]volume=0.45[m];"
                           "[v][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]",
                           "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", OUT],
                          stdin=subprocess.PIPE)
    si = 0
    for f in range(nframes):
        gt = f / r.FPS
        while si + 1 < len(scenes) and gt >= scenes[si + 1]["start"]:
            si += 1
        s = scenes[si]
        ff.stdin.write(r.render_frame(s, gt - s["start"], gt).tobytes())
        if f % 600 == 0:
            print(f"  {f}/{nframes}", flush=True)
    ff.stdin.close(); ff.wait()
    print("OK ->", OUT)

def main():
    run(SC, VOICE, OUT)

if __name__ == "__main__":
    main()
