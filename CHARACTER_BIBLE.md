# CHARACTER_BIBLE

La machine gère deux univers, chacun lié à un format (voir `REFERENCE_ANALYSIS.md`).

| Personnage | Format | Style | Statut | Bibliothèque |
|---|---|---|---|---|
| **Dolph** (dauphin en costume) | `full_scene` | 3D type film d'animation | **Mascotte principale (fournie par vous)** | `character/dauphin/source/` (références) |
| **Malo** | `white_stage` | 2D encre + aplats + hachures | mascotte du format fond blanc | `character/poses/` (21 poses) |
| **Théo** | `white_stage` | idem | ami/contrepoint de Malo | `character/theo/poses/` (7 poses) |

---

## 1. Dolph — mascotte principale (format `full_scene`)

Design fourni par le propriétaire de la chaîne (`character/dauphin/source/front.png`, `back.png`, `front_grey.png`).
Le nom « Dolph » est une proposition et peut être changé dans les scripts.

### Apparence (à répéter mot pour mot dans chaque prompt)
- Tête de dauphin **bleu vif brillant**, museau et ventre **blancs**, grands yeux ronds bleu foncé, **sourcils noirs épais**,
  large sourire ouvert, langue rose. Aileron dorsal sur le haut de la tête (visible de dos).
- **Mains bleues** de dauphin (4 doigts), **queue bleue** qui sort à l'arrière du pantalon (nageoire caudale en V).
- **Costume noir** deux boutons, **chemise blanche**, **cravate rouge vif**, **ceinture noire à boucle argentée**,
  **chaussures noires** en cuir.
- Proportions : tête ≈ 1/4 de la hauteur, silhouette d'adulte trapu ; posture droite et confiante.

### Règles de cohérence
1. Chaque génération reçoit **les deux images de référence** (face + dos) via le flow ElevenLabs
   « Dauphin - character & scenes » (nœuds `cui1sAzzWV0EBSbiaovE` face, `xBArLVUOoJSaV0Gwllf4` dos).
2. Préfixe de prompt obligatoire (dans `productions/*/shots.json` et le skill) :
   *« Main character 'Dolph' = EXACTLY the dolphin mascot in the reference images (identical face, glossy blue head with
   white muzzle, big eyes with dark eyebrows, wide smile, blue hands, blue tail fin out the back of the trousers,
   black suit, white shirt, red tie, black belt with silver buckle, black shoes). »*
3. Le costume ne change pas (contrairement au héros de la référence) — c'est la signature visuelle de la mascotte.
   Les accessoires (lunettes de soleil, casquette de capitaine, valise…) sont autorisés s'ils ne cachent pas le visage.
4. Rendu 3D type film d'animation, décor complet, lumière cinéma ; le personnage est dans le tiers central/bas.
5. Variantes autorisées : **enfants dauphins** (mêmes couleurs, petits costumes) pour la famille de Dolph.
6. Personnages secondaires génériques (jamais de personnes réelles ni de personnages existants) : banquier morse,
   notaire hibou, percepteur bouledogue.

### Expressions / poses validées en production
Royal détendu (canapé), dédaigneux (repousse l'enveloppe), « non-non » du doigt, fier bras croisés, joie bras levés,
regard pince-sans-rire, rêveur (vue de dos à la grille), inquiet (sueur, bouton « VENDRE »), horrifié (facture),
câlin malicieux (certificats), marche de dos (queue visible), grand sourire (chèque), saut de joie, pointe le spectateur.

---

## 2. Malo — mascotte du format `white_stage`

Garçon-bonhomme à **grosse tête ronde blanche** (≈40 % de la hauteur), **lunettes rondes noires**, **une seule mèche bouclée**
sur le sommet, sweat à capuche **turquoise #19B3A6** avec poche kangourou, pantalon **bleu marine**, **baskets orange #FF7A1A**,
mains « moufles » blanches. Trait d'encre noir épais légèrement tremblé, aplats + hachures crayon légères, petite ombre grise au sol.

Personnalité : curieux, malin, bienveillant — il « teste » les idées pour le spectateur.

**Bibliothèque de 21 poses** (`character/poses/*.png`, détourées, métadonnées dans `character/poses.json`) :
neutral, walk, run, surprised, thinking, happy, sad, scared, angry, explain, point_up, point_side, present, sit,
shrug, thumbs_up, facepalm, hold_object, look_side, talk, old_happy (Malo à 65 ans : mèche et moustache blanches, gilet turquoise, canne).

Règles : le renderer normalise chaque pose sur la **largeur du visage** (`face_w`, référence 310 px) et ancre la pose sur
l'axe du visage (`anchor_x`) et la ligne des pieds, donc la tête ne « saute » pas d'une pose à l'autre.
Nouvelle pose = génération ElevenLabs avec `character/master_raw.png` (nœud `yhxkNW5kI7ra9D49NCuP`) en référence,
puis `python -m pipeline.assets ingest-pose character <tsv>` et `python -m pipeline.pose_meta character`.

## 3. Théo — ami de Malo

Même univers : tête ronde blanche **sans lunettes**, **cheveux bruns en bataille**, **casquette rouge à l'envers**,
tee-shirt **moutarde #F2B705** avec étoile blanche, jogging gris, baskets blanc/rouge. Insouciant, rieur.
Poses : neutral, party, chill, surprised, thumbs_up, determined, old (65 ans : cheveux gris, barbe, gilet gris, canne).

---

## 4. Palette & typo communes
- Sous-titres `white_stage` : Poppins Bold, encre #141418, mot actif turquoise #10A094.
- Sous-titres `full_scene` : Poppins Black Italic, jaune #FFE14D, contour noir 9 px ; mots-clés vert #7CFF6B.
- Montants : gain vert #16A34A, perte rouge #DC2626.
