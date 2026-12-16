"""Ajoute la couverture à la toute fin d'une vidéo (16/12/2026).

Usage : python3 add_cover.py ../videos/X28_..._REC.mp4 ../videos/X28_couverture.png
La couverture reste 0,3 s à l'écran après le dernier mot, en silence. Sur TikTok :
« Modifier la couverture », puis glisser le curseur tout au bout de la vidéo pour la choisir.
Le hook du début n'est pas touché. Une vidéo déjà traitée est refusée (marqueur dans les métadonnées).
"""
import json, os, subprocess, sys

MARK = "couverture en fin (0,3 s)"
src, png = sys.argv[1], sys.argv[2]
meta = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format_tags=comment", "-of", "json", src],
                                 capture_output=True, text=True, check=True).stdout)
if meta.get("format", {}).get("tags", {}).get("comment") == MARK:
    sys.exit(f"déjà fait : {src}")
tmp = src + ".cover.mp4"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src,
                "-loop", "1", "-framerate", "30", "-t", "0.3", "-i", png,
                "-f", "lavfi", "-t", "0.3", "-i", "anullsrc=r=44100:cl=stereo",
                "-filter_complex", "[0:v]setsar=1[v0];[1:v]format=yuv420p,setsar=1[v1];[v0][0:a][v1][2:a]concat=n=2:v=1:a=1[v][a]",
                "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", "30",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-metadata", f"comment={MARK}", tmp], check=True)
os.replace(tmp, src)
print("ok", src)
