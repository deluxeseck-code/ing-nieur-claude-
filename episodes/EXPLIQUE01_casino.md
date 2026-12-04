# EXPLIQUÉ PAR MR SECK · n° 1 — « Pourquoi un casino n'a jamais d'horloge ? »

Format court autonome (environ 1 min 25), inspiré de la **mécanique** de la référence n° 2 (question de curiosité, une idée = une image).
Personnage, script, visuels et structure sont **originaux** : c'est MR SECK (dauphin en costume, fiche S01E01) qui présente.

## Brief communauté (D-005) — AVANT

**Sujet exact :** comment un casino (et une appli de paris) te fait jouer plus longtemps, et pourquoi, sur la durée, la maison gagne.

Ce que la communauté saura après :
1. Les 3 astuces du casino : faire oublier l'heure, le labyrinthe, les jetons.
2. L'avantage de la maison à la roulette européenne : 1 case sur 37 ≈ 2,7 % de chaque mise.
3. Les mêmes astuces existent dans les applis de paris en ligne.
4. Trois réflexes : limite d'argent et de temps, traduire les jetons en euros, la maison gagne sur la durée.

## Ce qui est original (vs la référence)

- MR SECK (dauphin en costume noir, cravate rouge) à la place de la mascotte de la référence.
- **Deux compteurs en haut de l'écran** : « TON TEMPS » (l'horloge disparaît et devient ??:??) et « TON ARGENT » (qui baisse).
- Décor de casino dessiné (tapis rouge, machines qui clignotent, roulette qui tourne), plan du labyrinthe vu de haut.
- **Simulation annoncée** : 1 000 mises de 1 € sur le rouge, la courbe du joueur contre celle du casino.
- Prolongement vers le téléphone (applis de paris), 3 réflexes, mention prévention.
- Effets sonores et musique faits par code, voix ElevenLabs (MR SECK = Kev (D-007), croupier = Antoine).

## Script

| # | Voix | Texte |
|---|---|---|
| 1 | MR SECK | Pourquoi un casino n'a presque jamais d'horloge… ni de fenêtre ? |
| 2 | MR SECK | Suis-moi. On entre. Surveille tes deux compteurs : ton temps… et ton argent. |
| 3 | MR SECK | Règle numéro un : te faire oublier l'heure. Pas de jour, pas de nuit. Quatorze heures ou trois heures du matin ? Impossible à dire. Et plus tu restes, plus tu joues. |
| 4 | MR SECK | Règle numéro deux : le labyrinthe. Pour trouver les toilettes, tu passes devant des dizaines de machines. |
| 5 | MR SECK | Règle numéro trois : les jetons. Un billet de cinquante euros, ça fait mal à donner. Un petit jeton rouge, beaucoup moins. C'est pourtant le même argent. |
| 6 | Croupier (voix « Antoine ») | Faites vos jeux… Rien ne va plus ! |
| 7 | MR SECK | Et le vrai secret, ce sont les maths. À la roulette européenne : trente-sept cases. Sur le rouge, tu gagnes dix-huit fois, tu perds dix-neuf fois. |
| 8 | MR SECK | Une case d'écart. C'est l'avantage du casino : environ deux virgule sept pour cent de chaque mise. Le casino n'a pas besoin de chance. Il a le temps. |
| 9 | MR SECK | Et ces règles sont dans ta poche : les applis de paris en ligne. Pas d'horloge, des pièces virtuelles, des notifications. |
| 10 | MR SECK | Mes trois réflexes : fixe une limite d'argent et de temps. Traduis chaque jeton en vrais euros. Et souviens-toi : sur la durée, la maison gagne. |
| 11 | MR SECK | Prochaine vidéo : pourquoi le pain est tout au fond du supermarché. Abonne-toi ! |

## Vérifications

| Point | Résultat |
|---|---|
| Roulette européenne : 37 cases (0 à 36), 18 rouges | ✅ |
| Rouge : gain 18/37, perte 19/37, espérance = −1/37 ≈ −2,70 % | ✅ |
| 1 000 mises de 1 € : perte moyenne ≈ 27 € (affichée comme simulation) | ✅ |
| « Presque jamais d'horloge », « certains casinos » : pas de généralisation ni de statistique inventée | ✅ |
| Mention prévention : « Les jeux d'argent peuvent créer une dépendance. » | ✅ |

## Coût

1237 caractères ≈ **1 600 crédits** (marge de 10 % : 1 800 au maximum).

## Production

Vidéo : `videos/X01_casino_MRSECK.mp4` (1 min 19, −15 LUFS). Voix : 1 393 crédits. Rendu : `production/render_X01.py`.

## Bilan d'enseignement (D-005) — APRÈS

**Sujet exact enseigné :** comment un casino (et une appli de paris) fait jouer plus longtemps, et pourquoi la maison gagne sur la durée.

| Moment | Ce qui est enseigné à l'écran |
|---|---|
| Règle n° 1 | Pas d'horloge ni de fenêtre : on perd la notion du temps, et plus on reste, plus on joue (le compteur « TON TEMPS » devient « ??:?? »). |
| Règle n° 2 | Le labyrinthe : le chemin vers les toilettes passe devant des dizaines de machines (compteur de machines croisées). |
| Règle n° 3 | Les jetons font moins « mal » qu'un billet, mais c'est le même argent. |
| Les maths | Roulette européenne : 37 cases, rouge = 18 gagnantes contre 19 perdantes. Avantage du casino : 1/37 ≈ 2,7 % de chaque mise. |
| Simulation | 1 000 mises de 1 € sur le rouge (tirage simulé, graine fixe) : −52 € pour cette partie, moyenne attendue ≈ −27 €. |
| Applis | Les mêmes astuces dans les applis de paris : pas d'heure, des pièces virtuelles, des notifications. |
| Réflexes | Limite d'argent et de temps, jeton = vrais euros, sur la durée la maison gagne. |

**Écarts avec le brief :** aucun. Prévention ajoutée sur le carton de fin.
