#!/bin/bash
# Chaîne de production MR SECK — une commande par épisode (après génération de la voix).
# Usage : outils/produire.sh production/episodes/<id> [--force]
#
# Pré-requis dans le dossier de l'épisode :
#   episode.json  (configuration des scènes, validée par MR SECK)
#   voix_brute.mp3 + mots_bruts.json  (voix ElevenLabs + transcription)  — OU —  voix.mp3 + mots.json déjà traités
#
# Étapes : 1) traitement voix (tempo, pauses, −12 LUFS)  2) validation pré-rendu (bloquante)
#          3) rendu 3 segments  4) mixage voix + musique  5) contrôle du volume  6) rapport + journal
# La génération de la voix (ElevenLabs) se fait via l'outil MCP de Claude, hors de ce script.
set -euo pipefail
EPDIR=$(realpath "$1"); FORCE=${2:-}
ROOT=$(realpath "$(dirname "$0")/..")
VIDEO="$ROOT/video"; ID=$(basename "$EPDIR")
OUTDIR="$ROOT/sorties"; mkdir -p "$OUTDIR" "$EPDIR/logs"
T0=$(date +%s)
log() { echo "[$(date +%H:%M:%S)] $*" | tee -a "$EPDIR/logs/production.log"; }

TEMPO=$(python3 -c "import json;print(json.load(open('$EPDIR/episode.json')).get('tempo',1.3))")

# 1) Voix
if [ -f "$EPDIR/voix_brute.mp3" ] && { [ ! -f "$EPDIR/voix.mp3" ] || [ "$FORCE" = "--force" ]; }; then
  log "1/6 Traitement de la voix (tempo ×$TEMPO, pauses, −12 LUFS)"
  (cd "$VIDEO" && python3 assemble.py "out/${ID}_vo.wav" "$EPDIR/mots.json" "$TEMPO" 0 "$EPDIR/voix_brute.mp3:$EPDIR/mots_bruts.json:narrateur" | tee -a "$EPDIR/logs/production.log")
  ffmpeg -v error -y -i "$VIDEO/out/${ID}_vo.wav" -af "acompressor=threshold=-22dB:ratio=3:attack=5:release=80,loudnorm=I=-12:TP=-1.0:LRA=7" -ar 44100 -ac 2 -b:a 192k "$EPDIR/voix.mp3"
else
  log "1/6 Voix déjà traitée : voix.mp3"
fi

# 2) Validation (bloquante)
log "2/6 Validation pré-rendu"
if ! node "$ROOT/outils/valider_episode.mjs" "$EPDIR" | tee "$EPDIR/logs/validation.txt"; then
  log "ARRÊT : la validation a trouvé des erreurs bloquantes (voir logs/validation.txt)"; exit 1
fi
TOTAL=$(node "$ROOT/outils/valider_episode.mjs" "$EPDIR" --json | python3 -c "import json,sys;print(json.load(sys.stdin)['duree_s'])")

# 3) Rendu en 3 segments parallèles
log "3/6 Rendu ($TOTAL s, 30 i/s)"
TR0=$(date +%s)
A=$(python3 -c "print(round($TOTAL/3,2))"); B=$(python3 -c "print(round(2*$TOTAL/3,2))")
cd "$VIDEO"
EP="$ID" node render.js video "out/${ID}_s1.mp4" 0 "$A" 30 > "$EPDIR/logs/rendu1.log" 2>&1 &
EP="$ID" node render.js video "out/${ID}_s2.mp4" "$A" "$B" 30 > "$EPDIR/logs/rendu2.log" 2>&1 &
EP="$ID" node render.js video "out/${ID}_s3.mp4" "$B" "$TOTAL" 30 > "$EPDIR/logs/rendu3.log" 2>&1 &
wait
if grep -qi "pageerror\|cue not found" "$EPDIR"/logs/rendu*.log; then log "AVERTISSEMENT : erreurs de page pendant le rendu (voir logs/rendu*.log)"; fi
printf "file '%s'\nfile '%s'\nfile '%s'\n" "${ID}_s1.mp4" "${ID}_s2.mp4" "${ID}_s3.mp4" > "out/${ID}_list.txt"
ffmpeg -v error -y -f concat -safe 0 -i "out/${ID}_list.txt" -c copy "out/${ID}_silent.mp4"
TR=$(( $(date +%s) - TR0 ))

# 4) Effets sonores (synthétisés, 0 crédit) + mixage voix + musique (ducking), cible −12 LUFS
log "4/6 Effets sonores et mixage"
EFFETS=$(python3 -c "import json;print('oui' if json.load(open('$EPDIR/episode.json')).get('effets', True) else 'non')")
if [ "$EFFETS" = "oui" ]; then
  EP="$ID" node render.js sfx "out/${ID}_sfx.json" > "$EPDIR/logs/sfx.log" 2>&1
  python3 "$ROOT/outils/sfx.py" "out/${ID}_sfx.json" "out/${ID}_sfx.wav" | tee -a "$EPDIR/logs/production.log"
  cp "out/${ID}_sfx.json" "$EPDIR/logs/evenements_sonores.json"
else
  ffmpeg -v error -y -f lavfi -i anullsrc=r=44100:cl=mono -t "$TOTAL" "out/${ID}_sfx.wav"
fi
SFXVOL=$(python3 -c "import json;print(json.load(open('$EPDIR/episode.json')).get('volume_effets',1.0))")
FO=$(python3 -c "print(round($TOTAL-2.8,2))")
MUSIC=$(python3 -c "import json;print(json.load(open('$EPDIR/episode.json')).get('musique','assets/music.mp3'))")
ffmpeg -v error -y -i "$EPDIR/voix.mp3" -i "$MUSIC" -i "out/${ID}_sfx.wav" -filter_complex "[2:a]aformat=channel_layouts=stereo,loudnorm=I=-25:TP=-3,apad=whole_dur=$TOTAL,volume=$SFXVOL[s];[1:a]atrim=0:$TOTAL,asetpts=PTS-STARTPTS,loudnorm=I=-26:TP=-3,afade=t=in:d=0.3,afade=t=out:st=$FO:d=2.8,aformat=channel_layouts=stereo[m];[0:a]aformat=channel_layouts=stereo,apad=whole_dur=$TOTAL,asplit=2[v][vsc];[m][vsc]sidechaincompress=threshold=0.04:ratio=6:attack=15:release=350[md];[v][md][s]amix=inputs=3:normalize=0,alimiter=limit=0.89,loudnorm=I=-12:TP=-1,atrim=0:$TOTAL[a]" -map "[a]" -ar 44100 -b:a 192k "out/${ID}_mix.m4a"
FINAL="$OUTDIR/mr-seck-${ID}.mp4"
ffmpeg -v error -y -i "out/${ID}_silent.mp4" -i "out/${ID}_mix.m4a" -map 0:v -map 1:a -c copy -movflags +faststart "$FINAL"

# 5) Contrôles
log "5/6 Contrôles"
LUFS=$(ffmpeg -i "$FINAL" -af ebur128=framelog=quiet -f null - 2>&1 | grep "I:" | tail -1 | awk '{print $2}')
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$FINAL")
SIZE=$(stat -c %s "$FINAL")
ffmpeg -v error -y -i "$FINAL" -vf "fps=1/5,scale=150:-1,tile=8x2" -frames:v 1 "$EPDIR/logs/planche.jpg"
LUFS_OK=$(python3 -c "print('oui' if abs($LUFS+12)<=1.0 else 'NON')")

# 6) Rapport + journal
TT=$(( $(date +%s) - T0 ))
CREDITS=$(python3 -c "import json;print(json.load(open('$EPDIR/episode.json')).get('couts',{}).get('credits_voix',''))")
python3 - <<PY
import json, datetime
r = {"episode": "$ID", "date": datetime.datetime.now().isoformat(timespec='seconds'), "fichier": "$FINAL",
     "duree_s": round(float("$DUR"), 2), "taille_octets": int("$SIZE"), "lufs": float("$LUFS"), "lufs_conforme": "$LUFS_OK",
     "temps_rendu_s": $TR, "temps_total_s": $TT, "credits_voix": "$CREDITS"}
json.dump(r, open("$EPDIR/rapport.json", "w"), ensure_ascii=False, indent=2)
PY
J="$ROOT/production/journal_production.csv"
[ -f "$J" ] || echo "date,episode,duree_s,lufs,temps_rendu_s,temps_total_s,credits_voix,fichier" > "$J"
echo "$(date -Iseconds),$ID,$DUR,$LUFS,$TR,$TT,$CREDITS,$(basename "$FINAL")" >> "$J"
log "6/6 Terminé : $FINAL — ${DUR}s, ${LUFS} LUFS (conforme : $LUFS_OK), rendu ${TR}s, total ${TT}s"
