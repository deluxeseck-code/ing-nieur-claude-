# Vidéo « story » TikTok

Le format reprend celui des vidéos IA « story » : vidéo verticale 1080×1920, une image par plan avec un zoom lent, une voix off en français et des sous-titres en gras, en majuscules, avec un mot-clé en rouge.

## Fichiers
- `story.json` : l'histoire (« Le bulletin de Maël »). Pour chaque plan, il y a un prompt d'image, le texte de la voix off et une durée. Les mots entre `*astérisques*` s'affichent en rouge.
- `build.py` : fait tout le montage (ffmpeg + Pillow).
- `images/` : mets-y `01.png` … `20.png`. Si une image manque, un écran de remplacement est généré.
- `audio/` :
  - soit `01.mp3` … `20.mp3`, une voix par plan, qui fixe la durée de chaque plan ;
  - soit `narration.mp3`, une seule piste, et les durées des plans s'y calent ;
  - en option, `music.mp3` comme musique de fond (mixée à 18 %).

## Générer les images
Pour chaque plan, utilise ce prompt : `style_prompt` + la description des personnages présents + le `prompt` du plan, au format 9:16.

## Lancer le montage
```
python3 build.py            # -> out/video.mp4
```
