"""EXPLIQUÉ n° 30 en version « caméra » (17/12/2026) : mêmes voix (0 crédit), mêmes scènes, mêmes sous-titres que render_R30,
mais plus aucune coupe. Chaque tableau est une pièce d'un même monde ; la caméra voyage de l'une à l'autre (camera_rig).
Essai demandé par l'utilisateur le 16/12 : « la transition des images : au lieu de pousser l'image, la caméra qui bouge ».
La 1re image reste la couverture (videos/X30_couverture.png), puis la caméra file vers la première scène.

Usage : python3 render_R30_camera.py SORTIE.mp4
        python3 render_R30_camera.py --planche t1,t2,… SORTIE.png   (images choisies, pour vérifier)
        python3 render_R30_camera.py --check                          (chaque scène, avant et après son plan)
"""
import os, sys
import render_R30 as R
import rec_base as RB
import camera_rig as CR

HERE = os.path.dirname(os.path.abspath(__file__))

# Le monde : chaque groupe de plans est une pièce ; la lettre dit où elle est par rapport à la précédente
# (R = à droite, D = en dessous, U = au-dessus). Plans du même groupe = même décor : la caméra recadre sans voyager.
SHOTS = [
    ("R", ("hook", "flip")),                                   # depuis la couverture
    ("D", ("intro", "same_age")),
    ("R", ("gifted",)),
    ("R", ("later",)),
    ("U", ("samir_intro",)),
    ("R", ("samir_25", "hands_off")),
    ("R", ("monthly",)),
    ("D", ("ten_years",)),
    ("R", ("projects",)),
    ("U", ("stretch",)),
    ("R", ("max35",)),
    ("D", ("time",)),
    ("R", ("compound",)),
    ("D", ("snowball",)),                                      # la boule de neige descend : la caméra aussi
    ("R", ("calc", "curve_samir", "curve_max", "punch")),
    ("U", ("stock",)),
    ("R", ("pros", "spiva")),
    ("R", ("caveat", "crash")),
    ("D", ("quit",)),                                          # la bourse chute : la caméra tombe d'un étage
    ("R", ("keep",)),
    ("U", ("race_start",)),
    ("R", ("race_end",)),                                      # on suit la course
    ("D", ("share",)),
    ("R", ("askyou",)),
    ("U", ("comment",)),
    ("R", ("loop",)),
]

# Cadrages de repos (décalage dx, dy en pixels de la pièce, zoom z). Par défaut : centré, z = 1,05, lente avancée.
FRAMING = {
    "hook": dict(z=1.08, z0=0.9, ramp=1.6),        # on arrive large (on voit la pièce dans le monde), puis on s'approche
    "flip": dict(dy=-50, z=1.10),                    # « à cinquante-cinq ans » : on s'approche des compteurs
    "intro": dict(z=1.02), "same_age": dict(dy=-40, z=1.12),
    "samir_25": dict(z=1.04), "hands_off": dict(dx=60, dy=-20, z=1.12),
    "calc": dict(dy=-40, z=1.06), "curve_samir": dict(dx=-15, dy=40, z=1.08), "curve_max": dict(dx=15, dy=40, z=1.08),
    "punch": dict(z=1.03),
    "pros": dict(z=1.04), "spiva": dict(dy=-30, z=1.1),
    "caveat": dict(z=1.04), "crash": dict(dx=20, dy=30, z=1.12),
}

R.V.hook_style = "camera"   # la caméra file vers la scène : un impact, le bip REC, puis l'arrivée
R.V.HOOK_SOUNDS = dict(RB.Video.HOOK_SOUNDS, camera=[("bassdrop", 0.0), ("recbeep", 0.02), ("slam", 0.40)])
RIG = CR.Rig(R.V, R.scene_raw, SHOTS, FRAMING, cover=os.path.join(HERE, "..", "videos", "X30_couverture.png"))
V = RIG.install()

if __name__ == "__main__":
    if sys.argv[1] == "--planche":
        CR.planche(RIG, [float(x) for x in sys.argv[2].split(",")], sys.argv[3])
    elif sys.argv[1] == "--check":   # chaque scène rendue bien avant, pendant et bien après son plan
        bad = 0
        for j, (s0, name, k, e) in enumerate(V.PLANS):
            t = max(0.0, s0 - 12)
            while t < min(V.TOTAL, e + 8):
                try: RIG.tile(RIG.shot_cell[RIG.plan_shot[j]], t)
                except Exception as ex: bad += 1; print("ERREUR", name, round(t, 2), repr(ex))
                t += 0.25
        print("vérification :", "OK" if not bad else f"{bad} erreur(s)")
    else:
        if R.PROVISOIRE: print("ATTENTION : voix provisoires (silence) :", ", ".join(R.PROVISOIRE))
        V.render(sys.argv[1])
