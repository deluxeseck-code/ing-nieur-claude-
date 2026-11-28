---
name: oggang-storyboard
description: Découpe le script OG GANG en scènes visuelles précises (04_storyboard.md) — une scène par phrase ou groupe de mots, avec les 14 champs requis, prête pour la génération d'images et le montage. Utilisé par /oggang.
---

# Storyboard

Entrée : `02_script.md`, `03_voiceover.txt`. Règles : `reference_analysis.md` §11, `visual_style/composition_rules.md`.

## Découpage
- **Une scène par phrase**. Une phrase longue (plus de 3 s) se coupe en 2 ou 3 temps visuels sur ses mots-clés.
- **Mot déclencheur** : pour chaque scène, le mot exact de la voix off qui la déclenche. C'est ce qui permet le recalage automatique sur la vraie voix.
- Chaque scène doit **ajouter** quelque chose. Interdit : une scène qui répète visuellement la précédente sans nouveauté.
- Varier les plans : personnage seul, personnage et objet, gros plan objet, texte plein écran, pictogrammes. **Pas plus de 3 plans du même type d'affilée.**
- **Accumulation** : préférer ajouter un élément à une scène existante plutôt que tout changer.
- Prévoir une **réutilisation d'images** : la même pose peut servir 2 fois, avec un zoom ou un nouvel élément différent. Cela réduit le nombre d'images à générer.

## Les 14 champs (par scène)
1. N° de scène · 2. **Phrase exacte** de la voix off (et mot déclencheur en **gras**) · 3. Durée estimée (s) · 4. Personnages · 5. Action · 6. Expression · 7. Position (zone du cadre, vue) · 8. Objets visibles · 9. Texte à afficher · 10. Chiffres à afficher (couleur) · 11. Flèches / annotations · 12. Composition (taille, placement, centre de gravité) · 13. Mouvement (entrée, micro-animation, caméra) · 14. Transition vers la suivante · + **Image(s) source** (IMGxx, ou « texte seul »).

## Format de `04_storyboard.md`
- En-tête : durée totale estimée, nombre de scènes, nombre d'images uniques, rythme moyen.
- Tableau récapitulatif : `| # | t estimé | Phrase (déclencheur) | Visuel | Image |`.
- Puis une **fiche détaillée par scène** avec les 14 champs.
- Fin : **contrôle** (aucun trou de plus de 4 s ; chaque chiffre dit est affiché ; chaque personnage a un rôle ; relances placées).

Durées estimées : 180 mots/min ≈ 0,33 s par mot. Le recalage réel se fait après l'enregistrement (`/oggang <slug>`, étape M2).
