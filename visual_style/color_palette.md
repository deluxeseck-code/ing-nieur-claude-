# Palette OG GANG

Chaque couleur a **une seule signification**. Les noms entre parenthèses sont ceux utilisés dans `edit.json` (moteur `tools/render.py`).

## Couleurs d'information (montage)

| Rôle | Nom moteur | Code | Usage | Jamais pour |
|---|---|---|---|---|
| Texte, contours | `ink` | `#111111` | Sous-titres, phrases-clés, marqueurs temporels, étiquettes | — |
| Fond | `paper` | `#FFFFFF` | Fond unique de toutes les vidéos | — |
| **Gain, progrès, vrai** | `gain` | `#16B22D` | Montants gagnés, hausse, « ✔ », bonne réponse | Décor |
| **Perte, danger, faux** | `loss` | `#E01B2D` | Montants perdus, flèches d'alerte, croix, erreur, arnaque révélée | Titres neutres |
| Attention, focus | `focus` | `#FFC400` | Étincelles, surlignage ponctuel d'un objet clé (rare) | Texte (illisible sur blanc) |
| Information neutre | `info` | `#286EE6` | Flèches de flux ou de transfert neutres (argent qui circule) | Gain ou perte |
| Secondaire | `muted` | `#8C8C8C` | Éléments « passés » ou estompés, échelle de comparaison | Info importante |

**Règle** : un chiffre n'est vert que s'il représente un gain **pour le personnage concerné à ce moment-là**. Exemple : le même billet est vert quand Oggy le reçoit, rouge quand il le perd.

## Couleurs des personnages (fixes, jamais réutilisées comme code)

| Personnage | Zone | Code |
|---|---|---|
| Oggy | pelage | `#4F9BD9` |
| Oggy | ventre | `#DCEEFB` |
| Oggy | nez | `#E0302B` |
| Joey | tête | `#7B3FA0` |
| Joey | corps | `#E9779A` |
| Dee Dee | tête | `#F08A24` |
| Dee Dee | corps | `#3E6FD8` |
| Marky | tête | `#5DAA3C` |
| Marky | corps | `#8A8F98` |

## Contrastes vérifiés (sur blanc)
- `ink` : contraste maximal (texte).
- `gain` `#16B22D` et `loss` `#E01B2D` : lisibles en **grande taille** (chiffres ≥ 80 px). Ne pas les utiliser pour les sous-titres.
- `focus` jaune : jamais pour du texte.
