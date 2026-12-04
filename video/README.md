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

## Musique de fond

`assets/music.mp3` (ElevenLabs Music, instrumental 115 BPM), mixée sous la voix avec ducking :

```bash
ffmpeg -i assets/voiceover.mp3 -i assets/music.mp3 -filter_complex "[1:a]atrim=0:117,asetpts=PTS-STARTPTS,loudnorm=I=-22:TP=-3,afade=t=in:d=0.3,afade=t=out:st=114.4:d=2.6,aformat=channel_layouts=stereo[m];[0:a]aformat=channel_layouts=stereo,apad=whole_dur=117,asplit=2[v][vsc];[m][vsc]sidechaincompress=threshold=0.04:ratio=6:attack=15:release=350[md];[v][md]amix=inputs=2:normalize=0,alimiter=limit=0.89,loudnorm=I=-14:TP=-1,atrim=0:117[a]" -map "[a]" out/mix.m4a
ffmpeg -i ../pourquoi-gagner-plus-dollars.mp4 -i out/mix.m4a -map 0:v -map 1:a -c copy ../pourquoi-gagner-plus-dollars-musique.mp4
```
