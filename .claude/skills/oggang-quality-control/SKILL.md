---
name: oggang-quality-control
description: Contrôle qualité d'un projet OG GANG avant livraison — 14 critères (originalité, hook, valeur, faits, personnages, storyboard, prompts, animabilité, sous-titres, format, synchronisation, fluidité, conclusion) avec preuves, et corrections obligatoires des échecs. Produit 10_quality_report.md.
---

# Contrôle qualité

Pour **chaque critère** : statut ✅ / ⚠️ / ❌, preuve concrète (citation, numéro de scène, mesure), action corrective. **Tout ❌ bloquant doit être corrigé**, puis le contrôle relancé. Le rapport final montre l'historique : « ❌ → corrigé → ✅ ».

| # | Critère | Comment vérifier | Bloquant |
|---|---|---|---|
| 1 | Script original | Pas de reprise du sujet ni des phrases de la référence ou d'une source ; angle propre | oui |
| 2 | Hook fort | Les 2 premières phrases créent une question précise ; pas de préambule ; tenu par la suite | oui |
| 3 | Valeur réelle | Le spectateur peut expliquer le mécanisme après visionnage (résumer en 1 phrase) | oui |
| 4 | Faits vérifiés | Chaque fait et chiffre du `03_voiceover.txt` est « Confirmé » dans `01` ; calculs refaits | oui |
| 5 | Personnages cohérents | Tous les prompts passent par `build_prompts.py` ; rôles conformes à la bible ; aucun humanisé | oui |
| 6 | Storyboard = script | Chaque phrase de `03` apparaît dans `04`, dans l'ordre, mot pour mot | oui |
| 7 | Image = narration | Chaque scène illustre sa phrase (pas une illustration générique) | oui |
| 8 | Prompts détaillés | Les 15 points (personnage, apparence, position, pose, expression, action, objets, disposition, fond, composition, proportions, style, couleurs, contours, interdits) présents dans chaque prompt | oui |
| 9 | Animabilité | Un sujet par image, fond blanc, éléments séparés quand ils apparaissent séparément, haut vide pour les chiffres | oui |
| 10 | Sous-titres lisibles | ≤ 2 lignes, ≤ 32 caractères par ligne, ≥ 0,6 s, zone 1240–1440 px | oui |
| 11 | Format vertical | `edit.json` en 1080×1920 ; rendu vérifié par `ffprobe` (après montage) | oui |
| 12 | Synchronisation voix | Avant voix : timing estimé cohérent (180 mots/min). Après : chiffres sur le mot ±0,2 s | oui après montage |
| 13 | Montage fluide | Aucun trou de plus de 4 s ; pas plus de 3 plans identiques d'affilée ; transitions sobres | oui |
| 14 | Conclusion satisfaisante | La fin répond au hook et laisse une idée ou une question ; pas d'appel forcé à s'abonner | oui |
| + | Durée | 60–90 s visés (écart justifié sinon) | non |
| + | Métadonnées | Titre ≤ 80 caractères, 3–6 hashtags justifiés, pas de promesse de viralité | non |

## Mesures automatiques utiles
```bash
wc -w projects/<slug>/03_voiceover.txt                           # mots → durée (÷180×60)
python3 -I -c "import json;print(len(json.load(open('projects/<slug>/edit.json'))['scenes']))"
grep -c "\-\->" projects/<slug>/08_subtitles.srt
```
Vérifie l'ordre « script ↔ storyboard » en comparant les phrases.

## Livrable : `10_quality_report.md`
Verdict global, tableau des 14 critères + extras, corrections effectuées, points restant à valider par l'utilisateur, section « Après montage » (remplie par `/oggang <slug>`).
