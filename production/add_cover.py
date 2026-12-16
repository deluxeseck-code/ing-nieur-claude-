"""Met la couverture en toute première image de la vidéo (16/12/2026 : « au début, pas à la fin »).

Usage : python3 add_cover.py 28   → ../videos/X28_*_REC.mp4 avec ../videos/X28_couverture.png
- La couverture remplace l'image pendant le silence d'avant la voix (le hook sonore joue dessus) :
  la durée ne change pas et le son est copié tel quel ; la scène et le premier mot arrivent ensemble.
- TikTok prend la première image comme couverture par défaut (rien à régler).
- À lancer sur le rendu d'origine. Une vidéo déjà traitée est refusée (marqueur dans les métadonnées).
"""
import glob, importlib, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
VID = os.path.join(HERE, "..", "videos")
MARK = "couverture au début"
NUM = sys.argv[1]
MOD = {"27": "render_R27", "28": "render_R28", "29": "render_R29", "30": "render_R30"}[NUM]
src = glob.glob(os.path.join(VID, f"X{NUM}_*_REC.mp4"))[0]
png = os.path.join(VID, f"X{NUM}_couverture.png")

meta = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format_tags=comment", "-of", "json", src],
                                 capture_output=True, text=True, check=True).stdout)
if meta.get("format", {}).get("tags", {}).get("comment"):
    sys.exit(f"vidéo déjà traitée ({meta['format']['tags']['comment']}) : repartir du rendu d'origine — {src}")

sys.path.insert(0, HERE)
V = importlib.import_module(MOD).V
D = V.STARTS[0]                     # début de la voix (0,45 s dans les vidéos 27 à 30)
tmp = src + ".cover.mp4"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-loop", "1", "-framerate", "30", "-t", f"{D:.3f}", "-i", png,
                "-filter_complex", "[0:v]setsar=1[m];[1:v]format=yuv420p,setsar=1[c];[m][c]overlay=0:0:eof_action=pass[v]",
                "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", "30",
                "-c:a", "copy", "-movflags", "+faststart", "-metadata", f"comment={MARK} ({D:.2f} s)", tmp], check=True)
os.replace(tmp, src)
print("ok", os.path.basename(src), f"couverture de 0 à {D:.2f} s")
