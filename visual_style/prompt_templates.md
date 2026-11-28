# Modèles de prompts

Les prompts finaux sont **assemblés automatiquement** par `tools/build_prompts.py` :

```
IMAGE <ID> — <titre anglais>
<STYLE>                      ← prompt_blocks.json / style
<BLOC PERSONNAGE> × n        ← prompt_blocks.json / characters (seulement ceux présents)
<ÉCHELLE RELATIVE>           ← si 2 personnages ou plus
SCENE —                      ← image_plan.json (propre à l'image)
- Composition / Pose / Expression / Action / Objects / Placement / Details
<LAYOUT>                     ← marges + 25 % du haut vides
<DO NOT ADD>                 ← interdits + interdits propres à l'image
```

Chaque prompt est donc **autonome** (il contient tout), mais **identique** sur tout ce qui est commun.

## Champs d'une image dans `image_plan.json`

```json
{
  "id": "IMG07",
  "scenes": [12, 13],
  "title_fr": "Joey compte l'argent des nouveaux",
  "title_en": "Joey counting the newcomers' money",
  "characters": ["JOEY"],
  "composition": "Joey alone, full body, three-quarter view facing right, centred horizontally, occupying the middle 45% of the canvas height.",
  "pose": "Standing, holding a fan of banknotes in his left hand, licking the thumb of his right hand to count them.",
  "expression": "Scheming: wide evil grin, eyebrows raised.",
  "action": "Counting money greedily.",
  "objects": "A fan of about eight green paper banknotes (generic, with a simple drawn '$' symbol style ornament but no readable numbers).",
  "placement": "Feet at 75% of the canvas height. Empty white space above.",
  "details": "Small yellow sparkle marks around the banknotes.",
  "extra_negative": "no coins, no table",
  "edit_use": "Calque principal ; pop à l'apparition, compteur rouge « -50 € » ajouté au-dessus."
}
```

## Règles d'écriture d'un bon prompt de scène
1. **Composition d'abord** : cadrage, vue, position dans le cadre, taille relative.
2. **Pose décrite par les membres** : où sont les bras, les mains, les pieds. Pas « il est content », mais « bras levés en V, poings fermés ».
3. **Expression décrite par les traits** : yeux, sourcils, bouche, signes (sueur, traits de choc).
4. **Objets nommés précisément** : matière, couleur, nombre, taille par rapport au personnage.
5. **Placement chiffré** : en pourcentage du cadre (« pieds à 75 % de la hauteur »).
6. **Un seul moment par image.** Pas « il prend l'argent puis s'enfuit ».
7. **Interdits spécifiques** à l'image en plus des interdits globaux (ex. « pas de table », « pas de deuxième Oggy »).
8. **Pas de texte dans l'image.** Si un objet porte habituellement du texte (enveloppe, panneau, coupon), demander « blank, no writing » ou des motifs graphiques sans lettres.

## Modèles rapides par type de plan

**Personnage seul, réaction** : `composition`: full body, front view, centred, 45 % of canvas height / `pose`: membres / `expression`: traits / `objects`: none.

**Personnage + objet en interaction** : personnage à gauche (trois-quarts vers la droite), objet à droite, contact précisé (« sa main droite tient… »).

**Objet seul (gros plan)** : `characters: []`, objet centré, 50 à 60 % de la largeur, vue trois-quarts légèrement plongeante, ombre grise.

**Foule / multiplication** : pictogrammes ou petits personnages en file, tous identiques, alignés, même taille. Préciser le nombre exact.

**Pictogramme conceptuel** : « flat black pictogram, solid fill, no outline variation, simple geometric shapes », sans hachures.
