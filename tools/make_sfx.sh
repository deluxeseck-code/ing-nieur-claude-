#!/usr/bin/env bash
# Génère une petite banque de bruitages synthétiques libres de droits (FFmpeg uniquement).
# Usage : tools/make_sfx.sh [assets/sfx]
set -euo pipefail
D="${1:-assets/sfx}"; mkdir -p "$D"
# pop : apparition d'un objet
ffmpeg -v error -y -f lavfi -i "sine=f=900:d=0.09" -af "asetrate=44100*1.0,afade=t=out:st=0.02:d=0.07,volume=0.8" "$D/pop.wav"
# whoosh : déplacement / transition
ffmpeg -v error -y -f lavfi -i "anoisesrc=d=0.35:c=pink:a=0.6" -af "highpass=f=600,lowpass=f=4000,afade=t=in:d=0.15,afade=t=out:st=0.15:d=0.2" "$D/whoosh.wav"
# ding : chiffre positif / révélation
ffmpeg -v error -y -f lavfi -i "sine=f=1320:d=0.5" -af "afade=t=out:st=0.05:d=0.45,volume=0.6" "$D/ding.wav"
# buzz : erreur / perte
ffmpeg -v error -y -f lavfi -i "sine=f=140:d=0.35" -af "aeval=sgn(val(0))*0.4,lowpass=f=1200,afade=t=out:st=0.25:d=0.1" "$D/buzz.wav"
# tick : compteur
ffmpeg -v error -y -f lavfi -i "sine=f=2000:d=0.03" -af "afade=t=out:st=0.005:d=0.025,volume=0.5" "$D/tick.wav"
ls -1 "$D"
