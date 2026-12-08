# EXPLIQUÉ n° 23 — Pas le bac ? Le métier où on te paie pendant que tu apprends (assistant dentaire)

Référence envoyée le 08/12/2026 (vidéo 3D d'un autre créateur, 65 s) : on reprend **seulement le sujet**. Son non transcrit (pas d'outil local) : tout le contenu ci-dessous vient de nos propres sources.

## Test du spectateur (D-018)
- **Qui regarde :** 18-25 ans sans le bac (ou en reconversion) qui ne peut pas payer une école et veut un vrai métier.
- **Ce qu'il y gagne :** un métier qualifié, une formation gratuite pour lui, un salaire dès le premier mois, et où chercher.
- **Ses objections :** « faut le bac ? » (non) ; « c'est payé combien ? » (chiffres officiels) ; « je vais soigner des dents ? » (non, c'est le dentiste) ; « ça sert à quoi le titre ? » (obligatoire pour exercer).

## Faits vérifiés (légende uniquement, rien d'écrit en mention à l'image)
- Titre « Assistant dentaire », niveau 4 (bac), RNCP 38144, obligatoire pour exercer (Code de la santé publique, art. L4393-8 et s.). Formation de 18 mois en alternance (arrêté du 8 juin 2018). AFGSU niveau 2 intégrée.
- Apprentissage : la formation est gratuite pour l'apprenti (Code du travail, art. L6211-1).
- Salaire minimum de l'apprenti depuis le 1er juin 2026 (SMIC 1 867,02 € brut) : 18-20 ans en 1re année 43 % = 802,82 € brut ; 21-25 ans 53 % = 989,52 € ; 26 ans et plus 100 % = 1 867,02 € (ou minimum conventionnel s'il est plus favorable). Sources : service-public.fr, info.gouv.fr.
- Après le titre : grille de la convention collective des cabinets dentaires (IDCC 1619), accord du 12/02/2026 : assistant dentaire 13,93 € brut/h, soit 2 112,76 € brut/mois (151,67 h). À revérifier sur Légifrance avant publication (sources secondaires concordantes).
- L'assistant dentaire assiste le chirurgien-dentiste sous sa responsabilité ; les soins sont faits par le dentiste.
- **Non retenu (sources contradictoires) :** le volume d'heures de cours (343 h ou 357 h selon les sources) et le diplôme minimum d'entrée (CAP ou brevet selon les centres). On dit seulement « pas besoin du bac » et « la plupart du temps au cabinet ».

## Forme
- Voix : Kev seul (format explicatif REC), D-016 (un plan par phrase), D-017 adulte sobre, **D-019 lumineux**, **D-020 ambiance réelle** (cabinet : aspiration, petits instruments, bip du fauteuil, salle d'attente).
- Hook (D-019, différent de la vidéo 22 « flash ») : style **iris** — la lampe du fauteuil s'allume dans le noir sur l'apprentie, puis une fiche de paie « 802 € » glisse à l'écran.
- Boucle : retour au cabinet, la lampe s'éteint et se rallume.

## Script v1 (11 phrases, 1 189 caractères ≈ 1 189 crédits)
 0. Pas le bac, pas d'argent pour une école ? Il existe un métier où on te paie pendant que tu apprends.
 1. Assistant dentaire. Tu travailles au cabinet, juste à côté du dentiste.
 2. La formation dure dix-huit mois, en alternance : la plupart du temps au cabinet, le reste en cours.
 3. Et tu ne paies pas l'école : en apprentissage, la formation est gratuite pour toi.
 4. Mieux : tu es payé. À dix-huit ans, en première année, c'est au moins 802 euros brut par mois. Et ça monte avec l'âge : à partir de vingt-six ans, c'est au moins le SMIC.
 5. Ton travail : préparer les instruments, les stériliser, aspirer pendant les soins, accueillir les patients, gérer les rendez-vous.
 6. Attention : les soins, c'est le dentiste. Toi, tu l'assistes, tu ne soignes pas.
 7. À la fin, tu obtiens un titre de niveau bac, avec la formation aux gestes d'urgence. Et ce titre est obligatoire pour exercer.
 8. Ensuite, la convention collective prévoit au moins 2 112 euros brut par mois pour un assistant dentaire.
 9. Pour trouver, tape « assistant dentaire en alternance » sur France Travail, ou appelle les cabinets près de chez toi.
10. Envoie ça à quelqu'un qui cherche sa voie. Et toi, tu ferais ce métier ? Dis-le en commentaire, et abonne-toi.

## Coût ElevenLabs
1 189 caractères ≈ **1 189 crédits** (voix Kev, eleven_v4, une prise par phrase), sous la limite des 2 000. En attente de validation.

## Production
- Audio : `production/audio_X27` (11 clips, 68,9 s bruts, 1 189 crédits validés et dépensés, toutes les générations réussies du premier coup).
- Rendu : `production/render_R23.py`. 24 plans (D-016). Hook style `iris` (la lampe du fauteuil s'allume sur Lina). Décor de cabinet clair (D-019), bande sombre douce sous les sous-titres pour la lisibilité sur fond clair.
- Son (D-020) : ambiance de cabinet (aspiration par moments, instruments, bip du fauteuil, fraise au loin) + nappe claire en majeur (`bright_music`), bruitages : aspiration, stérilisateur, clavier, sonnerie.

## Bilan
- Vidéo : `videos/X23_assistant_dentaire_alternance_REC.mp4` (63,4 s, 24 plans, −13,2 LUFS), planche `videos/X23_planche.png`.
- Corrections après la planche : bulletins de paie recentrés (ils sortaient de l'image), étiquette « TU ASSISTES » recentrée, bande sombre sous les sous-titres.
- À faire avant publication : vérifier sur Légifrance le montant de la grille 2026 (13,93 €/h).
- Mise à jour 08/12 : SMIC du 1er décembre → phrase « 815 euros » regénérée (74 crédits) et insérée dans audio_X27/05.mp3 (ancien : 05_v1_802.mp3). Bulletin à 815 €.
