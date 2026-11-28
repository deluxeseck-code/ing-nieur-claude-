---
name: oggang-video-editing
description: Prépare et réalise le montage OG GANG avec FFmpeg et tools/render.py — plan de montage (07_editing_plan.md), edit.json, sous-titres, animatique, détourage des images, recalage sur la voix réelle, rendu final 1080x1920. Utilisé par /oggang.
---

# Montage

Format complet de `edit.json` : `tools/EDIT_FORMAT.md`. Zones et tailles : `visual_style/composition_rules.md`.

## 07_editing_plan.md
1. Paramètres : 1080×1920, 30 i/s, H.264 CRF 18, AAC 192k, voix −14 LUFS.
2. **Tableau de montage** : `| Scène | Début–fin (estimé) | Calques (image → position/taille) | Entrée | Micro-anim | Texte/chiffre (couleur, moment) | Caméra | Transition | SFX |`.
3. Bruitages : `assets/sfx/` (`pop` apparition, `whoosh` déplacement, `ding` gain ou révélation, `buzz` perte ou erreur, `tick` compteur). **Maximum un SFX toutes les 2 s**, gain −14 à −18 dB. Ils soulignent, ils ne décorent pas.
4. Musique : facultative, discrète (−24 dB, baisse automatique sous la voix). Fournie par l'utilisateur, libre de droits. On n'en télécharge pas sans accord.
5. Points d'attention : synchronisation des chiffres, lisibilité.

## Grammaire d'animation (chaque animation sert la phrase)
| Intention | Réglage |
|---|---|
| Un objet est nommé | `enter: pop` sur le mot |
| Un personnage arrive ou part | `slide_left`/`slide_right` ou `move` + `exit` |
| Choc / mauvaise nouvelle | `shake` + SFX `buzz` |
| Joie / réussite | `hop` |
| Rire, moquerie, réaction | `wiggle` |
| Personnage qui écoute ou attend | `bob` |
| Montrer un élément | `arrow` (rouge = problème, bleu = flux) ou `circle` |
| C'est faux / annulé | `cross` |
| Montant | `counter` (le chiffre défile) ou `text` pop |
| Idée abstraite | `text` + `reveal: words` |
| Chapitre / saut temporel | texte plein écran + `transition_in: fade` |
| Plan long (plus de 2,5 s) | `camera` zoom 1,00 → 1,06 vers le sujet |

## Avant les images (dans /oggang)
`edit.json` avec les `src` attendus (`layers/IMGxx_cut.png`) et un timing estimé, puis :
```bash
python3 tools/placeholders.py projects/<slug>/edit.json
python3 tools/render.py projects/<slug>/edit.json --preview -o exports/<slug>.animatic.mp4
```

## Après réception (M1 → M3 de /oggang)
1. `python3 tools/prep_image.py generated_images/<slug>/*.png --outdir projects/<slug>/layers`. Les sorties s'appellent `IMGxx_cut.png`. Supprime les cartes provisoires.
2. `HF_HUB_DISABLE_XET=1 python3 tools/transcribe.py voiceovers/<slug>.wav -o projects/<slug>/08_subtitles --script projects/<slug>/03_voiceover.txt`
3. **Recalage** : dans `08_subtitles.words.json`, trouve le mot déclencheur de chaque scène (storyboard). `start` de la scène = début de ce mot − 0,05 s ; `end` = `start` de la scène suivante. Les `in` des chiffres = début du mot du chiffre − début de la scène.
4. Contrôle : `--frames` sur 6 à 10 instants clés, puis **regarde les PNG**.
5. Rendu final → `exports/<slug>.mp4`, puis `ffprobe` (1080×1920, 30 i/s, durée = voix).

Ne dis jamais qu'une animation est faite tant que le rendu n'a pas été produit et vérifié.
