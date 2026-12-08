# EXPLIQUÉ n° 22 — « Je rigole ! » : la blague de trop (format SÉRIE dialoguée, brief, 07/12/2026)

## Origine
Demande de l'utilisateur : refaire la vidéo de référence (Panda, Pig, « je rigole ») sous forme de **scène dialoguée façon série**, avec voix off à la fin. Sujet repris : poser une limite au lieu de tout tolérer pour éviter la confrontation. Adaptation MR SECK : la blague porte sur l'argent (« le dernier à sortir sa carte », « radin »). Personnages, dialogues, dessins et sons sont les nôtres (aucun animal, aucune image IA, aucune réplique copiée telle quelle).

## Test du spectateur (D-018)
- **Qui regarde :** quelqu'un qui rit aux piques sur sa façon de gérer son argent, ou qui dit toujours « laisse tomber ».
- **Ce qu'il gagne :** se reconnaître dans la scène, la phrase simple pour poser une limite, et l'idée que faire attention à son argent n'est pas être radin.
- **Accroche :** situation vécue (au resto, l'addition arrive, une amie se moque devant tout le monde).
- **Question finale :** sur la vie du spectateur (« tu as déjà laissé passer une blague de trop ? »).

## Sources
Aucun chiffre ni règle de droit dans ce script : pas de source nécessaire. Histoire inventée (légende).

## Personnages (inventés, adultes, D-017) et voix ElevenLabs
- **Sam**, 30 ans : Jean / Solan « Natural and Professional » (`Pusu0gPf7gLZlyRLR2qN`), jeune homme, parisien.
- **Léa**, son amie : Lisa (`SS96pcQPRECLpa3gaFwY`), jeune femme, expressive.
- **Nora**, la compagne de Sam : Paula M « Warm & Conversational » (`r77acJhQ7tAysM3mQTBA`).
- **Voix off** : Kev (`jGpnMdbhtKgQbVrYezOx`), la voix MR SECK habituelle.
Modèle eleven_v4, une prise par réplique.

## Format série
Scène 1 : resto, l'addition (répliques 0 à 5). Scène 2 : le soir, chez Sam et Nora (6 à 8). Puis la voix off sur fond sobre (9 à 11), retour à Nora (12) et voix off de fin (13). Un plan par réplique ; le personnage qui parle est mis en avant (bouche qui bouge, les autres légèrement assombris), sous-titres colorés par personnage. Fin en boucle : retour au resto, l'addition revient, Sam sort sa carte et sourit.

## Script v1 (14 répliques, 1 236 caractères ≈ 1 236 crédits)
 0. **LÉA** : Franchement Sam, t'es toujours le dernier à sortir ta carte. Tu calcules même le prix de l'eau !
 1. **SAM** : Pardon ? Ça veut dire quoi, ça ?
 2. **LÉA** : Oh, ça va, je rigole !
 3. **SAM** : Moi, je ne trouve pas ça drôle. Tu me fais passer pour un radin devant tout le monde.
 4. **LÉA** : Ouh là, t'es susceptible !
 5. **NORA** : Sam, laisse tomber. Elle plaisantait.
 6. **SAM** : Nora, ça m'a fait mal que tu prennes son parti. Elle m'a manqué de respect, et c'est moi qui passe pour le problème.
 7. **NORA** : Pas besoin de recadrer tout le monde, Sam. Parfois, il faut juste se taire.
 8. **SAM** : Et toi, combien de fois tu t'es tue alors que ça te blessait ?
 9. **VOIX OFF** : Certaines personnes ont tellement peur du conflit qu'elles acceptent presque tout. Elles rient à des blagues qui les blessent, juste pour ne pas faire d'histoire.
10. **VOIX OFF** : Mais poser une limite, ce n'est pas être difficile. Pas besoin de crier, ni d'insulter. Une phrase suffit : je n'apprécie pas, merci d'arrêter.
11. **VOIX OFF** : Et faire attention à son argent, ce n'est pas être radin. C'est savoir où part ce qu'on gagne.
12. **NORA** : Donc, il y a une différence entre rester calme et avoir peur de parler.
13. **VOIX OFF** : Exactement. Tu peux respecter les gens, sans les laisser te manquer de respect. Envoie ça à quelqu'un qui dit toujours oui. Et toi, tu as déjà laissé passer une blague de trop ? Dis-le en commentaire, et abonne-toi.

## Coût ElevenLabs
14 répliques, 1 236 caractères ≈ **1 236 crédits** (sous la limite des 2 000). Crédits restants sur le compte avant génération : 14 010.

## Production
- Audio : `production/audio_X26` (14 clips, 69,6 s bruts, 1 236 crédits validés et dépensés, toutes les générations réussies du premier coup).
- Rendu : `production/render_R22.py` (classe `SerieVideo` : étiquette du personnage au-dessus des sous-titres (« MR SECK » pour la voix off), couleur par personnage ; bouche animée sur les mots ; non-locuteurs assombris).
- 27 plans, un par phrase (D-016, `recut = False`). Plans larges (trio à table, duo à la maison) en alternance avec des gros plans façon champ/contrechamp.
- Hook : l'addition claque sur la table, Léa et Nora posent leur carte, « ET SAM ? ». Boucle : retour au resto, Sam pose sa carte et sourit, bouton S'ABONNER.

## Bilan
- Vidéo : `videos/X22_serie_blague_de_trop_REC.mp4`, planche `videos/X22_planche.png`.
- Corrections après la planche : personnages agrandis dans les plans larges, cartes et addition remontées sur la table (elles passaient sous l'étiquette du locuteur), texte « ADDITION » lisible.
- Premier épisode au format série : à comparer en rétention avec les épisodes 20 et 21 (même thème « oser parler ») avant d'en refaire d'autres.
- v2 (08/12) : D-019 appliquée (hook `flash` au lieu du glitch, image plus lumineuse) ; l'étiquette de la voix off devient « MR SECK ».
- v3 (08/12) : D-020 appliquée (ambiance resto / appartement, bruitages réels, écho de pièce sur les voix, musique seulement sous l'émotion).
