# Pourquoi gagner plus ≠ devenir plus riche — vidéo explicative 3D (9:16)

Rendu procédural three.js (style néon low-poly, sol réfléchissant, bloom), voix off française ElevenLabs
(voix « Tomas »), sous-titres mot par mot synchronisés sur le minutage de la transcription.

- `src/engine.js` : moteur (rendu, bloom, sol miroir, matériaux néon, étiquettes, panneaux holographiques, objets low-poly)
- `src/scenes.js` : les 29 plans, chacun calé sur une phrase de la voix off (`anchor`)
- `src/main.js` : minutage des plans + sous-titres depuis `words.json`
- `render.js` : rendu image par image dans Chromium headless → ffmpeg
- `assets/voiceover.mp3` : voix off

## Rendu

```bash
npm install
node render.js stills out/preview 5 30 60          # images de contrôle
node render.js video out/seg1.mp4 0 55 30          # segments (parallélisables)
node render.js video out/seg2.mp4 55 110 30
node render.js video out/seg3.mp4 110 164.94 30
printf "file 'seg1.mp4'\nfile 'seg2.mp4'\nfile 'seg3.mp4'\n" > out/list.txt
ffmpeg -f concat -safe 0 -i out/list.txt -i assets/voiceover.mp3 -c:v copy -c:a aac -b:a 192k -shortest final.mp4
```
