---
name: oggang-image-prompts
description: Rédige les prompts d'images ChatGPT OG GANG — remplit projects/<slug>/image_plan.json (groupes narratifs, continuité, champs de scène détaillés) puis génère 05_image_prompts.md et 06_character_reference_prompts.md avec tools/build_prompts.py. Utilisé par /oggang.
---

# Prompts d'images (ChatGPT Image Generation)

Les blocs **style / personnages / interdits** viennent **uniquement** de `visual_style/prompt_blocks.json`. Tu écris seulement ce qui est propre à chaque image, dans `image_plan.json`. Structure et exemple : `visual_style/prompt_templates.md`.

## 1. Inventaire des images
Depuis `04_storyboard.md`, liste les images **uniques** nécessaires.
- **Une image = un sujet principal** (personnage, avec ce qu'il touche). Les éléments qui apparaissent à des moments différents sont des **images séparées** : objet seul, pictogramme seul.
- Réutilise : une même pose peut servir plusieurs scènes (champ `scenes`).
- Ce qui se fait **au montage** n'est **pas** généré : textes, chiffres, flèches, croix, cadres « Société », cercles, foule de pictogrammes simples (sauf si le style l'exige).
- Cible : **15 à 30 images** pour 70 à 90 s.

## 2. Groupes narratifs
Regroupe par séquence (INTRODUCTION, DÉVELOPPEMENT, MÉCANISME, RÉVÉLATION, CONCLUSION…). Pour chaque groupe :
- `generate` : « **séparément** : une conversation pour le groupe, un message par image » (défaut). Exception : les objets seuls très simples peuvent être demandés à la suite dans la même conversation, toujours **un message par image**.
- `references` : planches personnages à joindre.
- `continuity` : ce qui relie les images (même scène, même accessoire, même direction de regard…).
- `keep` / `change` : listes explicites.

## 3. Champs de chaque image (tous en anglais sauf `title_fr` et `edit_use`)
`id` (IMG01…), `scenes`, `title_fr`, `title_en`, `characters` (OGGY/JOEY/DEE/MARKY), `composition`, `pose`, `expression`, `action`, `objects`, `placement`, `details`, `extra_negative`, `edit_use`.

Exigences :
- **Composition** : vue (face, trois-quarts gauche ou droite, profil), plein pied, position horizontale, hauteur occupée en % du canevas.
- **Pose** : chaque membre (bras, mains, jambes, tête, antennes, queue si utile).
- **Expression** : yeux, sourcils, bouche, signes graphiques.
- **Objets** : nature, matière, couleur, nombre exact, taille relative, état. Objets « avec texte » → « blank, no writing ».
- **Placement** : pieds à ~75 % de la hauteur, haut 25 % vide, marges, sens du regard (vers l'endroit où apparaîtra l'élément suivant).
- **Interdits propres** : ce que le modèle risque d'ajouter (table, sol, deuxième personnage, vêtements…).
- Accessoires de scène : décrits **ici**, jamais dans le bloc personnage.
- La direction du regard prépare le montage : un personnage regarde vers la droite si l'élément suivant apparaît à droite.

## 4. Génération
```bash
python3 tools/build_prompts.py projects/<slug>/image_plan.json
```
Relis `05_image_prompts.md` : chaque prompt doit se comprendre **seul**. Vérifie qu'aucun prompt ne demande deux moments dans une image.

## 5. Corrections après génération
Si une image dérive, écris un prompt de correction court qui reprend le bloc personnage et ne nomme **que** l'écart : « Same image, but Joey's head must be purple (#7B3FA0) and his body pink (#E9779A); keep everything else identical. »
