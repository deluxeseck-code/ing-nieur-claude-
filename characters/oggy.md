# Oggy

**Rôle** : le héros naïf et sincère, double du spectateur. Il découvre, se fait avoir et comprend.

## Silhouette
Poire arrondie : tête large, ventre rond, jambes courtes. Reconnaissable en ombre chinoise par la tête ronde qui se fond dans un corps en poire, et par la longue queue fine.

## Couleurs
| Zone | Couleur | Code |
|---|---|---|
| Pelage | bleu moyen | `#4F9BD9` |
| Ventre | bleu très pâle, presque blanc | `#DCEEFB` |
| Nez | rouge | `#E0302B` |
| Yeux | blanc + pupilles noires | `#FFFFFF` / `#111111` |
| Contour | noir | `#111111` |

## Proportions
- Hauteur de référence : **100 %** (étalon pour les autres).
- Tête ≈ 1/3 de la hauteur totale, un peu plus large que haute.
- Ventre : grand ovale clair du torse à l'entrejambe.
- Bras courts et dodus, mains rondes à 4 doigts.
- Jambes courtes, grands pieds arrondis.
- Queue fine, à peu près aussi longue que le corps, légèrement courbée.

## Visage
- **Yeux** : deux grands ovales blancs **collés l'un à l'autre**, petites pupilles rondes noires.
- **Nez** : boule rouge au centre, sous les yeux.
- **Bouche** : large, très expressive. C'est elle qui porte l'émotion.
- **Oreilles** : deux petits triangles arrondis sur le haut de la tête.
- **Pas de moustaches** (choix de simplification du style maison).

## Expressions (variantes de référence)
1. Neutre, léger sourire
2. Émerveillé : yeux écarquillés, bouche en O
3. Heureux : grand sourire, yeux fermés de joie
4. Inquiet : sourcils relevés au centre, bouche tremblante, goutte de sueur
5. Furieux : sourcils baissés, dents serrées, joues rouges
6. Effondré : yeux mouillés, bouche grande ouverte en pleurs
7. Pensif : main au menton, yeux vers le haut
8. Méfiant : un œil plissé, regard en coin

## Poses de référence
- **Neutre** : debout, bras légèrement écartés, trois-quarts.
- **Confiant** : poings sur les hanches.
- **Idée** : index levé.
- **Ignorance** : haussement d'épaules, paumes vers le haut.
- **Choc** : bras levés, corps en arrière.
- **Abattu** : épaules tombées, tête basse.
- **Tend ou reçoit un objet** : bras tendu vers l'avant.
- **Marche** : profil, une jambe en avant.

## Accessoires
Aucun accessoire permanent. Accessoires de scène autorisés : billets, téléphone, valise, enveloppe… Ils sont décrits dans le prompt de la scène.

## Angles de vue
Face (explication, punchline) · trois-quarts (par défaut) · profil (marche) · dos (départ, rare).

## Règles de cohérence
- Le ventre clair est **toujours** visible de face et de trois-quarts.
- Le nez est **toujours** rouge et rond.
- Les yeux sont **toujours** collés.
- Jamais de vêtements, jamais de mains humaines.
- Toujours le plus grand personnage de l'image (sauf objet géant voulu).

## Référence validée
- `assets/character_refs/oggy_turnaround.png` (validée le 2026-11-28) : **c'est la vérité visuelle.** Joins-la à chaque conversation ChatGPT où Oggy apparaît.
- Le bloc texte (v1.1) a été aligné sur cette planche : oreilles pointues écartées, yeux ronds presque collés en haut du visage, sourire large jusqu'aux joues.
- `assets/character_refs/oggy_expressions.png` (validée le 2026-11-28) : 8 expressions **en pied** (neutre, émerveillé, heureux, inquiet, furieux, effondré, pensif, méfiant).
- Ces 8 poses (et les 4 vues) sont découpées et détourées dans `assets/character_refs/poses/` (`oggy_0X_<expression>_cut.png`, `oggy_vue_0X_<vue>_cut.png`) par `tools/split_sheet.py`. Elles servent de **poses de réserve** réutilisables dans toutes les vidéos (réactions rapides sans nouvelle génération).
