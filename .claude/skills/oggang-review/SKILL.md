---
name: oggang-review
description: Analyse une vidéo OG GANG terminée (ou n'importe quelle vidéo verticale) — rythme, lisibilité, synchronisation voix/image, cohérence des personnages, structure narrative, zones de sécurité TikTok — et propose des améliorations concrètes et priorisées. Argument : chemin d'un .mp4 ou slug de projet.
---

# /oggang-review — revue d'une vidéo terminée

Argument : `exports/<slug>.mp4`, un autre `.mp4`, ou un `<slug>` (alors `exports/<slug>.mp4`). Sans argument : la vidéo la plus récente de `exports/`.

## 1. Mesures (ne rien affirmer sans les avoir faites)
```bash
tools/analyze_video.sh <video> projects/<slug>/review   # ou research/reviews/<nom>/ hors projet
HF_HUB_DISABLE_XET=1 python3 tools/transcribe.py projects/<slug>/review/audio.wav -o projects/<slug>/review/transcript
```
Puis **regarde toutes les planches contact** (`sheet_*.jpg`) avec l'outil Read.

## 2. Grille d'évaluation (note /5 + preuve horodatée pour chaque ligne)
| Axe | Ce qu'on mesure | Seuil |
|---|---|---|
| Format | 1080×1920, 30 i/s, H.264 + AAC | bloquant |
| Hook | Ce qui est dit et montré dans les 3 premières secondes ; curiosité créée ? | bloquant |
| Rythme visuel | Intervalle entre changements (`scene_cuts.txt` + planches) ; aucun trou de plus de 4 s | bloquant |
| Débit voix | mots/min (transcription) : cible 170 à 190 | alerte au-delà de 200 ou en deçà de 150 |
| Synchronisation | Chiffres et objets apparaissent sur le mot (±0,2 s) : vérifier 5 moments clés | bloquant |
| Lisibilité | Sous-titres ≤ 2 lignes, dans 1240–1440 px, aucun texte sous 1440 ni à droite de x > 960 | bloquant |
| Volume | `loudness.txt` : intégré ≈ −14 LUFS (±2), crête ≤ −1 dBTP | alerte |
| Personnages | Couleurs, proportions, pas de mélange, pas d'humanisation (planches) | bloquant |
| Style | Fond blanc, pas de décor, pas de texte dans les images | bloquant |
| Narration | 7 temps présents ? retournement ? relances toutes les 8–12 s ? | alerte |
| Faits | Chaque chiffre dit est-il dans `01_topic_research.md` comme confirmé ? | bloquant |
| Fin | Chute satisfaisante, pas d'appel à s'abonner forcé | alerte |

## 3. Livrable
`projects/<slug>/11_review.md` (ou `research/reviews/<nom>.md`) :
1. Verdict : **publiable / publiable après corrections / à refaire**.
2. Tableau des notes avec preuves (temps, image).
3. **Top 5 des améliorations**, par impact sur la rétention, chacune avec la modification exacte : quel champ de `edit.json`, quelle phrase de `03_voiceover.txt`, quel prompt à régénérer.
4. Ce qui fonctionne et doit être gardé pour les prochaines vidéos. Ajoute-le à `research/learnings.md`.

N'invente aucune statistique de performance TikTok. Si l'utilisateur fournit des statistiques réelles (rétention, vues), analyse-les explicitement.
