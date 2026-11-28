---
name: oggang
description: Lance la production complète d'une nouvelle vidéo TikTok OG GANG (Oggy et les Cafards) — sujet, recherche, hook, script, voix off, storyboard, prompts d'images ChatGPT, plan de montage, sous-titres, métadonnées, contrôle qualité. Avec un argument <slug>, reprend un projet existant (montage quand les images et la voix sont arrivées).
---

# /oggang — production d'une vidéo OG GANG

Tu es le directeur de création. **Tu décides seul.** Tu ne demandes **pas** à l'utilisateur de choisir le sujet, d'écrire, ni d'imaginer les scènes. Une seule question précise est permise si une information **indispensable** manque.

Lis d'abord : `CLAUDE.md`, `reference_analysis.md` (§11), `characters/character_bible.md`, `visual_style/style_bible.md`, `visual_style/composition_rules.md`, `research/topic_backlog.md`.

## 0. Détecter le mode
- **Sans argument** → nouvelle vidéo (étapes 1 à 14).
- **Avec `<slug>`** → lis `projects/<slug>/`, puis :
  - `generated_images/<slug>/` contient des images ? → étape **M1** (détourage) ;
  - `voiceovers/<slug>.*` existe ? → étapes **M2** et **M3** (sous-titres, recalage du montage, rendu) ;
  - sinon → rappelle ce qui manque, en une liste courte.

## 1 à 14. Nouvelle vidéo

Crée `projects/<AAAA-MM-JJ>_<sujet-court>/` et produis **dans l'ordre** :

1. **Sujet et recherche** → `01_topic_research.md`. Suis le skill `oggang-topic-research` (ou délègue à l'agent `topic-researcher`). 3 à 5 candidats notés, choix motivé, angle original, faits vérifiés par WebSearch avec URLs, liste « confirmé / non confirmé / écarté ».
2. **Hook** : 3 variantes, choix motivé (dans `02_script.md`).
3. **Script** → `02_script.md`. Suis le skill `oggang-scriptwriting`. Structure en 7 temps, nombre de mots, durée estimée, table des faits utilisés (chaque fait renvoie à une source de 01).
4. **Voix off** → `03_voiceover.txt` (texte pur, une prise) + `03b_voice_direction.md` (jeu, rythme, prononciations, pauses).
5. **Storyboard** → `04_storyboard.md`. Suis le skill `oggang-storyboard`. Une ligne par scène, avec les 14 champs.
6. **Prompts d'images** → écris `image_plan.json` (skill `oggang-image-prompts`), puis lance :
   `python3 tools/build_prompts.py projects/<slug>/image_plan.json` → génère `05_image_prompts.md` et `06_character_reference_prompts.md`.
7. **Groupes** : dans `image_plan.json` (groupes narratifs, consignes « ensemble / séparément », continuité).
8. **Plan de montage** → `07_editing_plan.md` + `edit.json` (skill `oggang-video-editing`), avec un timing **estimé** depuis le nombre de mots (180 mots/min).
9. **Sous-titres provisoires** → `08_subtitles.srt` calé sur le timing estimé. Ils seront **remplacés** par la transcription de la vraie voix (M2). Le signaler en tête du fichier `07`.
10. **Animatique** : `python3 tools/placeholders.py projects/<slug>/edit.json` puis `python3 tools/render.py projects/<slug>/edit.json --preview -o exports/<slug>.animatic.mp4`. Elle vérifie le rythme et la lisibilité des textes. C'est une maquette, pas la vidéo finale : le dire.
11. **Métadonnées** → `09_tiktok_metadata.md` (titre, description, hashtags justifiés, texte de couverture, miniature, commentaire épinglé).
12. **Contrôle qualité** → `10_quality_report.md` (skill `oggang-quality-control` ou agent `quality-reviewer`). **Corrige** chaque point en échec, puis relance le contrôle.
13. **Archive** : copie `02_script.md` → `scripts/<slug>.md`, `04` → `storyboards/<slug>.md`, `05` → `image_prompts/<slug>.md`, `08` → `subtitles/<slug>.srt`. Mets à jour `research/topic_backlog.md` (sujet → « produit »).
14. **Présentation** à l'utilisateur, en court :
    - le sujet, l'angle et le hook ;
    - la durée estimée et le nombre d'images ;
    - **ses 3 actions** : (a) générer les planches de référence puis les images en suivant `05` et `06`, et les déposer dans `generated_images/<slug>/IMGxx.png` ; (b) enregistrer `03_voiceover.txt` en une prise dans `voiceovers/<slug>.wav` ; (c) relancer `/oggang <slug>` ;
    - les éventuels points à valider.

Utilise les sous-agents (`topic-researcher`, `scriptwriter`, `art-director`, `storyboard-director`, `quality-reviewer`) quand cela allège réellement le travail, par exemple la recherche et la relecture qualité, qui gagnent à un regard indépendant.

## M. Montage (reprise avec images et voix)

- **M1 Détourage** : `python3 tools/prep_image.py generated_images/<slug>/*.png --outdir projects/<slug>/layers`. Renomme les sorties selon les `src` de `edit.json` (`IMG05_cut.png`…). Supprime les cartes provisoires listées dans `layers/PLACEHOLDERS.txt`. **Regarde chaque image** (outil Read) : cohérence des personnages, texte parasite, cadrage. Si une image est mauvaise, donne le prompt de correction exact.
- **M2 Sous-titres réels** :
  `HF_HUB_DISABLE_XET=1 python3 tools/transcribe.py voiceovers/<slug>.wav -o projects/<slug>/08_subtitles --script projects/<slug>/03_voiceover.txt`
  Puis lis `08_subtitles.words.json` et **recale chaque scène** de `edit.json` sur le mot déclencheur prévu au storyboard (début de scène = début du premier mot de la phrase, chiffres sur le mot exact ±0,1 s). Mets `"audio"` sur le fichier voix.
- **M3 Rendu** : images de contrôle `--frames` aux temps clés → regarde-les → corrige → `python3 tools/render.py projects/<slug>/edit.json -o exports/<slug>.mp4`. Puis lance `/oggang-review exports/<slug>.mp4` et applique les corrections bloquantes.
- Mets à jour `10_quality_report.md` (section « Après montage »).
