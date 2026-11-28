#!/usr/bin/env bash
# Analyse technique d'une vidéo (référence ou export terminé) — utilisé par /oggang-review.
# Usage : tools/analyze_video.sh <video.mp4> <dossier_sortie> [seuil_scene=0.06]
# Produit : probe.txt, scene_cuts.txt, contact sheets (1 image/s, 24 par planche),
#           audio.wav (16 kHz mono), loudness.txt, silences.txt
set -euo pipefail
IN="$1"; OUT="$2"; THR="${3:-0.06}"
mkdir -p "$OUT/frames"
ffprobe -v error -show_entries format=duration,bit_rate:stream=codec_name,width,height,r_frame_rate,sample_rate,channels \
  -of default=nw=1 "$IN" > "$OUT/probe.txt"
ffmpeg -v info -i "$IN" -vf "select='gt(scene,$THR)',showinfo" -vsync vfr -f null - 2>&1 \
  | grep -o "pts_time:[0-9.]*" | cut -d: -f2 > "$OUT/scene_cuts.txt" || true
ffmpeg -v error -y -i "$IN" -vf fps=1,scale=288:-1 "$OUT/frames/f_%03d.jpg"
N=$(ls "$OUT/frames" | wc -l); i=0
while [ $((i*24)) -lt "$N" ]; do
  st=$((i*24))
  ffmpeg -v error -y -start_number $((st+1)) -i "$OUT/frames/f_%03d.jpg" -frames:v 1 \
    -vf "drawtext=text='%{eif\:n+$st\:d}s':x=5:y=5:fontsize=28:fontcolor=red:box=1,tile=8x3" "$OUT/sheet_$i.jpg"
  i=$((i+1))
done
ffmpeg -v error -y -i "$IN" -ac 1 -ar 16000 "$OUT/audio.wav" 2>/dev/null || echo "pas d'audio"
ffmpeg -i "$IN" -af ebur128=framelog=quiet -f null - 2>&1 | grep -A12 "Summary" > "$OUT/loudness.txt" || true
ffmpeg -i "$IN" -af silencedetect=n=-35dB:d=0.35 -f null - 2>&1 | grep -E "silence_(start|end)" > "$OUT/silences.txt" || true
echo "cuts: $(wc -l < "$OUT/scene_cuts.txt")  frames: $N  sheets: $i  ->  $OUT"
