"""EXPLIQUÉ n° 30, version « caméra » (2e essai, 17/12/2026) : mêmes voix (0 crédit), mêmes scènes, mêmes sous-titres que render_R30.
Retour de l'utilisateur sur le 1er essai : « c'est la caméra qui bouge dans un monde : zoom arrière, avant, tournée, rotation,
ainsi de suite ; mais parfois, si c'est long, on change ». Donc (camera_director) :
- dans une séquence (même décor), la caméra ne coupe pas : elle avance vers ce dont on parle, recule pour révéler, tourne
  vers l'autre personnage, pivote, suit ce qui bouge ;
- on change de décor de temps en temps, par un mouvement de caméra (zoom avant, zoom arrière, rotation, panoramique filé).
La 1re image reste la couverture (videos/X30_couverture.png).

Usage : python3 render_R30_camera.py SORTIE.mp4
        python3 render_R30_camera.py --planche t1,t2,… SORTIE.png   (images choisies, pour vérifier)
        python3 render_R30_camera.py --check                          (chaque scène, avant et après son plan)
"""
import os, sys
import render_R30 as R
import rec_base as RB
import camera_rig as CR
import camera_director as CD
from camera_director import K

HERE = os.path.dirname(os.path.abspath(__file__))
E, W, V = R.E, R.W, R.V

# Séquences : on reste dans le même décor (la caméra bouge sans couper) ; on change de décor par un mouvement de caméra.
SEQS = [
    ("zoom_in", ("hook", "flip")),                                      # depuis la couverture
    ("spin_cw", ("intro", "same_age", "gifted", "later")),             # le salon : Maxime
    ("whip_r", ("samir_intro", "samir_25", "hands_off", "monthly", "ten_years")),   # on tourne vers Samir, puis retour sur Maxime
    ("zoom_in", ("projects",)),                                         # plongée dans l'horloge → les projets
    ("whip_l", ("stretch",)),
    ("spin_ccw", ("max35",)),
    ("zoom_out", ("time", "compound")),
    ("whip_d", ("snowball",)),                                          # on descend la pente avec la boule de neige
    ("zoom_out", ("calc", "curve_samir", "curve_max", "punch")),
    ("whip_r", ("stock",)),
    ("spin_cw", ("pros", "spiva", "caveat", "crash")),
    ("whip_d", ("quit", "keep")),                                       # la bourse chute : la caméra tombe avec elle
    ("whip_r", ("race_start", "race_end")),
    ("spin_ccw", ("share", "askyou", "comment")),
    ("zoom_out", ("loop",)),
]


def _cl(x): return max(0.0, min(1.0, x))


def cam_snowball(t, s0, dur):   # la caméra suit la boule (même trajet que dans la scène), puis s'écarte quand elle grossit
    u = _cl((t - s0) / max(0.5, dur - 0.2)); x = 70 + 520 * E.ease(u); r = 22 + 130 * u ** 1.6
    y = 330 + x / W * 430 - r * 1.17
    return x, y + 30, 1.34 - 0.3 * u, -2 + 4 * u


def cam_race_start(t, s0, dur):   # on court à côté de Maxime
    u = _cl((t - s0) / max(0.5, dur)); mx = 170 + 400 * E.ease(u)
    return mx + 30, 610, 1.24, -2


def cam_race_end(t, s0, dur):   # on suit Samir jusqu'à l'arrivée, puis on recule pour la fête
    ta = V.T(11, "arriver."); u = _cl((t - s0) / max(0.4, ta + 0.15 - s0)); sx = 240 + 380 * E.ease(u)
    a = CD.smoother((t - ta) / 0.7)
    return sx * (1 - a) + 470 * a, 600 * (1 - a) + 520 * a, 1.24 * (1 - a) + 1.06 * a, -2 * (1 - a) + 3 * a


# Mise en scène : images clés de la caméra par plan (point visé dans le dessin, zoom, inclinaison).
CAM = {
    "hook": [K(0.0, 360, 600, 1.0), K("doué", 270, 470, 1.2, -2), K("mis", 250, 440, 1.27, -3), K("ami.", 360, 420, 1.1, 0), K(1.0, 360, 430, 1.13, 1)],
    "flip": [K(0.0, 360, 540, 1.0, 3), K("lui", 300, 400, 1.2, -1), K("moins.", 260, 320, 1.3, -3), K(1.0, 260, 320, 1.32, -3)],
    "intro": [K(0.0, 360, 640, 1.0), K("Maxime", 290, 540, 1.12, -1.5), K("Samir.", 440, 540, 1.12, 1.5), K(1.0, 420, 550, 1.1, 1)],
    "same_age": [K(0.0, 360, 480, 1.3, 0), K(1.0, 360, 460, 1.36, -1)],
    "gifted": [K(0.0, 260, 520, 1.25, -3), K("doué", 240, 460, 1.25, -2), K("apprend", 470, 420, 1.18, 2), K("vite.", 480, 500, 1.15, 1), K(1.0, 430, 520, 1.1, 0)],
    "later": [K(0.0, 260, 560, 1.3, 2), K("commencerai", 470, 400, 1.22, -2), K("saurai", 470, 460, 1.2, -1), K(1.0, 380, 580, 1.03, 0)],
    "samir_intro": [K(0.0, 360, 620, 1.12, 0), K("pas", 360, 540, 1.25, -2), K(1.0, 360, 500, 1.3, -2)],
    "samir_25": [K(0.0, 250, 480, 1.25, 2), K("dollars", 300, 600, 1.2, 0), K("dollars+0.6", 480, 520, 1.2, -2), K("mois", 500, 480, 1.18, -1), K(1.0, 400, 560, 1.05, 0)],
    "hands_off": [K(0.0, 500, 470, 1.36, 3), K(1.0, 490, 450, 1.4, 4)],
    "monthly": [K(0.0, 360, 560, 1.0, 0), K("Tous", 360, 430, 1.12, -1), K(1.0, 360, 410, 1.16, -1.5)],
    "ten_years": [K(0.0, 300, 600, 1.12, 2), K("dix", 480, 380, 1.25, -3), K(1.0, 500, 380, 1.3, -6)],
    "projects": [K(0.0, 360, 400, 1.3, 2), K("commencés,", 360, 500, 1.15, 0), K("terminé", 360, 560, 1.08, -1), K(1.0, 360, 560, 1.1, -1)],
    "stretch": [K(0.0, 420, 560, 1.15, 0), K("dur,", 470, 520, 1.25, 3), K("autre", 250, 600, 1.2, -3), K(1.0, 300, 620, 1.12, -2)],
    "max35": [K(0.0, 250, 420, 1.3, -2), K("lance", 250, 380, 1.32, -3), K("double", 470, 460, 1.2, 2), K("quatre", 500, 420, 1.22, 2), K(1.0, 380, 540, 1.04, 0)],
    "time": [K(0.0, 260, 300, 1.35, -2), K("rattrape", 340, 320, 1.3, 0), K("temps.", 360, 520, 1.02, 3), K(1.0, 360, 540, 1.06, 2)],
    "compound": [K(0.0, 360, 330, 1.4, -3), K("rapporte,", 360, 420, 1.25, -1), K("rapporter", 360, 540, 1.08, 1), K("aussi.", 360, 560, 1.02, 0), K(1.0, 360, 560, 1.04, 0)],
    "snowball": cam_snowball,
    "calc": [K(0.0, 360, 420, 1.12, 0), K("supposé", 380, 420, 1.25, -2), K(1.0, 360, 440, 1.18, -1)],
    "curve_samir": [K(0.0, 250, 650, 1.25, -2), K("soixante-douze", 250, 660, 1.27, -1), K("cinquante-cinq", 420, 460, 1.15, 1), K("quarante-quatre", 320, 600, 1.1, 0), K(1.0, 330, 600, 1.12, 0)],
    "curve_max": [K(0.0, 470, 650, 1.25, 2), K("quatre-vingt-seize", 470, 660, 1.27, 2), K("deux#2", 470, 470, 1.15, -1), K("huit", 400, 600, 1.1, 0), K(1.0, 390, 600, 1.12, 0)],
    "punch": [K(0.0, 360, 560, 1.0, 0), K("moins.", 360, 500, 1.12, -3), K(1.0, 360, 500, 1.16, -3)],
    "stock": [K(0.0, 250, 520, 1.3, 2), K("actions", 420, 560, 1.18, -2), K("vite.", 480, 560, 1.25, -3), K(1.0, 480, 560, 1.27, -3)],
    "pros": [K(0.0, 360, 600, 1.02, 0), K("rarement.", 360, 560, 1.15, 2), K(1.0, 360, 560, 1.18, 2)],
    "spiva": [K(0.0, 220, 500, 1.3, -2), K("ans,", 500, 470, 1.3, 2), K("neuf", 300, 600, 1.2, -1), K("dix", 450, 600, 1.2, 1), K("l'indice.", 360, 520, 1.05, 0), K(1.0, 360, 520, 1.08, 0)],
    "caveat": [K(0.0, 360, 330, 1.35, -2), K("promesse.", 360, 420, 1.2, 0), K(1.0, 330, 560, 1.12, 1)],
    "crash": [K(0.0, 300, 560, 1.25, 1), K("perd", 400, 560, 1.3, -1), K("tiers.", 450, 600, 1.25, -5), K(1.0, 450, 620, 1.3, -6)],
    "quit": [K(0.0, 300, 560, 1.15, 0), K("envie", 330, 480, 1.25, 3), K("arrêter.", 440, 700, 1.3, 4), K(1.0, 445, 700, 1.34, 5)],
    "keep": [K(0.0, 360, 560, 1.0, 0), K("continuer", 430, 470, 1.15, -2), K(1.0, 450, 440, 1.2, -2)],
    "race_start": cam_race_start, "race_end": cam_race_end,
    "share": [K(0.0, 260, 560, 1.32, -3), K("doué", 380, 420, 1.1, 0), K(1.0, 400, 440, 1.12, 1)],
    "askyou": [K(0.0, 360, 540, 1.0, 0), K(1.0, 360, 430, 1.18, -2)],
    "comment": [K(0.0, 395, 410, 1.15, 2), K(1.0, 395, 405, 1.21, 2)],
    "loop": [K(0.0, 360, 480, 1.12, 0), K(0.45, 360, 470, 1.14, -1), K(1.0, 360, 600, 1.03, 0)],
}

R.V.hook_style = "camera"   # couverture → la caméra plonge dans la scène : impact, bip REC, coup à la coupe
R.V.HOOK_SOUNDS = dict(RB.Video.HOOK_SOUNDS, camera=[("bassdrop", 0.0), ("recbeep", 0.02), ("slam", 0.28)])
# roll_scale 0,3 : mesuré sur le 1er rendu du 2e essai, la caméra tournait 45 % du temps contre 7 à 14 % dans les vidéos
# de référence ; on garde les rotations franches des changements de scène et on adoucit les inclinaisons dans les plans.
RIG = CD.Director(R.V, R.scene_raw, SEQS, CAM, cover=os.path.join(HERE, "..", "videos", "X30_couverture.png"), roll_scale=0.3)
V = RIG.install()

if __name__ == "__main__":
    if sys.argv[1] == "--planche":
        CR.planche(RIG, [float(x) for x in sys.argv[2].split(",")], sys.argv[3])
    elif sys.argv[1] == "--check":   # chaque mot-clé trouvé ; chaque scène rendue sur toute la plage où le réalisateur peut l'afficher
        bad = 0                       # (fondu de 0,07 s de part et d'autre du plan : on vérifie avec 0,5 s de marge)
        for j in range(len(V.PLANS)):
            try: RIG.keys(j)
            except Exception as ex: bad += 1; print("ERREUR caméra", V.PLANS[j][1], repr(ex))
        for j, (s0, name, k, e) in enumerate(V.PLANS):
            t = max(0.0, s0 - 0.5)
            while t < min(V.TOTAL, e + 0.5):
                try: RIG.tile(j, t)
                except Exception as ex: bad += 1; print("ERREUR", name, round(t, 2), repr(ex))
                t += 0.1
        print("vérification :", "OK" if not bad else f"{bad} erreur(s)")
    else:
        if R.PROVISOIRE: print("ATTENTION : voix provisoires (silence) :", ", ".join(R.PROVISOIRE))
        V.render(sys.argv[1])
