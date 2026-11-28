# Bible de style OG GANG

Dérivée de `reference_analysis.md`. Les blocs injectés dans les prompts sont dans `prompt_blocks.json`.

## Identité en une phrase
**Un dessin explicatif sur page blanche, où Oggy et les Cafards vivent l'explication au lieu de la regarder.**

## Les 12 règles visuelles

1. **Format** : vidéo 1080×1920 (9:16), 30 i/s. Images générées en 1024×1536 (2:3), placées puis recadrées au montage.
2. **Fond blanc pur** `#FFFFFF`. Aucun décor, aucun sol. Seulement une ombre ovale grise sous les pieds et les objets posés.
3. **Trait** : contour noir épais façon marqueur, légèrement irrégulier, identique sur personnages et objets.
4. **Couleur** : aplats et hachures diagonales légères. Pas de dégradé, pas de rendu 3D.
5. **Deux registres d'objets** :
   - **objets concrets** en clipart semi-réaliste peint (billets, machines, coffres, bâtiments) ;
   - **concepts** en pictogrammes plats noirs (foule, cadre « Société », silhouette).
6. **Petit sujet, beaucoup de blanc** : un personnage seul occupe 20 à 35 % de la hauteur du cadre vidéo.
7. **1 à 3 éléments par plan.** Plus seulement pour montrer une multiplication (foule, grille, pyramide).
8. **Accumulation** : on construit la scène élément par élément, chacun sur le mot qui le nomme.
9. **Métaphore littérale** : on dessine l'expression au premier degré.
10. **Texte à l'écran ajouté au montage**, jamais dans l'image générée (voir `composition_rules.md`).
11. **Couleurs à intention** (voir `color_palette.md`) : vert = gain, rouge = perte ou danger, noir = texte. Les couleurs des personnages ne servent jamais à coder une information.
12. **Cohérence absolue** : mêmes personnages, même trait, même blanc, du début à la fin.

## Ce qu'on ne fait jamais
- Décors de la série (maison d'Oggy, jardin…) ou arrière-plans colorés
- Personnages humanisés ou vêtus
- Plus de 3 éléments sans raison narrative
- Transitions décoratives (balayages, glitch, zooms rotatifs)
- Texte long généré dans l'image
- Couleurs « pour faire joli »

## Ton visuel
Comique **dans l'action**, sérieux **dans l'information**. Les gags (Oggy qui pleure, Dee Dee qui bave) accompagnent l'explication, ils ne la remplacent pas. Chaque gag doit illustrer la phrase dite.

## Mouvement (montage)
- Apparition : **pop** (0,3 s) pour les objets, **glissé court** pour les personnages qui entrent.
- Caméra : **zoom lent** de 1,00 à 1,06 sur les plans de plus de 2,5 s, jamais plus de 1,15.
- Transition : **cut** par défaut, **fondu blanc 0,18 s** pour un changement de chapitre.
- Personnages : changement de pose (nouvelle image) à chaque phrase. Micro-animations : respiration, balancement de réaction, tremblement de choc, saut de joie.
