# EXPLIQUÉ n° 26 — « SMIC ou RSA : le calcul qui oublie la moitié » (format SÉRIE)

Référence : vidéo envoyée le 09/12/2026 (81 s, animation 3D, @bmfbusiness, « Thomas SMIC vs Lucas RSA », « moins de 4 €/h »). On reprend seulement le SUJET : ni les personnages, ni les noms, ni le montage.
Statut : RENDU (09/12/2026), voir bilan en fin de fichier.

## Test du spectateur (D-018) et 5 objectifs (D-021)
- **Qui regarde :** un salarié au SMIC qui se demande si travailler vaut le coup, ou quelqu'un qui hésite à reprendre un emploi.
- **Ce qu'il y gagne :** un calcul complet (pas seulement le mois en cours) et la bonne question à se poser.
- **Objections possibles :** « tu défends le RSA » ou « tu méprises les gens au RSA ». Réponse : on ne juge personne. Malik cherche du travail, et c'est lui qui donne la leçon.
- **5 objectifs :** viralité (débat national, déjà viral) · divertissement (dialogue entre voisins, retournement) · rétention (open loop « la moitié de l'addition », payée par les « 4 oublis ») · valeur (droits à la retraite, au chômage, mutuelle, obligations du RSA) · conversion (question « qu'est-ce que tu ajouterais au calcul ? »).

## Faits vérifiés (sources en légende uniquement, monnaie en euros : sujet français)
- RSA personne seule : 651,69 € depuis le 01/04/2026 (décret n° 2026-220) ; moins le forfait logement de 78,20 € si aide au logement, soit 573,49 €.
- SMIC : 1 897,35 € brut au 01/12/2026 (décret n° 2026-1082), environ 1 502 € net.
- Prime d'activité, personne seule à temps plein au SMIC : environ 154 € avec aide au logement (simulateurs, avant la hausse de décembre). On dit « autour de 150 ». Estimation, à confirmer sur le simulateur de la CAF.
- « Environ 600 € d'écart, moins de 4 €/h » : chiffre **du calcul qui circule**, présenté comme tel, pas comme le nôtre.
- RSA : depuis le 01/01/2025 (loi pour le plein emploi), 15 h d'activité par semaine en général, avec suspension possible.
- Mutuelle d'entreprise obligatoire : au moins 50 % payés par l'employeur.
- Retraite : un an au SMIC à temps plein valide 4 trimestres ; le RSA n'en valide pas (sauf cas particuliers). Droits au chômage : il faut avoir travaillé au moins 6 mois sur les 24 derniers.

## Personnages et voix (eleven_v4, une prise par réplique)
- **Inès**, 26 ans, caissière au SMIC : Paula M (`r77acJhQ7tAysM3mQTBA`).
- **Malik**, son voisin, au RSA, qui cherche un emploi : Solan (`Pusu0gPf7gLZlyRLR2qN`).
- **MR SECK** : Kev (`jGpnMdbhtKgQbVrYezOx`).

## Script : 301 mots, 7 étapes (D-021)

```
Travailler trente-cinq heures au SMIC pour gagner à peine plus que le RSA ? Ce calcul fait le tour des réseaux. Il n'est pas faux… mais il oublie la moitié de l'addition.
Voici Inès, vingt-six ans, caissière à temps plein. Et Malik, son voisin, au RSA.
Franchement, Malik, je me lève à six heures pour quoi ? Tu touches presque pareil que moi.
Presque pareil ? Fais le calcul, tu vas voir.
Allons-y. Au SMIC, Inès touche environ mille cinq cents euros net. Avec la prime d'activité, autour de cent cinquante de plus. Malik, lui, touche cinq cent soixante-treize euros de RSA, aide au logement à part.
Ça fait déjà mille euros d'écart !
Attends. Dans le calcul qui circule, on enlève l'essence, les repas et la mutuelle. Il reste environ six cents euros d'écart. Divisé par ses heures : moins de quatre euros de l'heure.
Donc j'ai raison. Travailler, ça ne sert à rien.
Pas si vite. Ce calcul oublie quatre choses.
Un : depuis 2025, le RSA demande en général quinze heures d'activité par semaine, formation ou recherche d'emploi. Sinon, il peut être suspendu.
Deux : la mutuelle d'entreprise est payée au moins pour moitié par l'employeur.
Trois : un an au SMIC valide quatre trimestres de retraite et ouvre des droits au chômage. Un an de RSA, en général, aucun.
Quatre : un salaire peut monter avec l'expérience. Le RSA, lui, reste au même niveau.
Moi, justement, je cherche un boulot. Ton salaire, ce n'est pas seulement ce mois-ci.
La vraie comparaison, ce n'est pas un mois contre un mois. C'est une trajectoire contre une autre. Et la bonne question n'est pas : travailler, ça vaut le coup ? C'est : comment faire monter ce salaire ?
Envoie ça à quelqu'un qui pense que travailler ne paie pas. Et toi, qu'est-ce que tu ajouterais au calcul ? Dis-le en commentaire, et abonne-toi.
```

## Image et son
Caisse de supermarché claire (Inès), palier et appartement (voisins), scène MR SECK. Barres de revenus qui montent et descendent, liste « 4 oublis » cochée une par une, flèches de trajectoire.
Hook « iris » (la vidéo 25 était en « flash »). Ambiances : supermarché (bips de caisse) et maison.

## Bilan
- Fichier : `videos/X26_serie_smic_ou_rsa_REC.mp4`, 93,5 s, 31 plans, 69 effets sonores, −13,1 LUFS. Planche : `videos/X26_planche.png`. Script : `production/render_R26.py`.
- Voix : 16 répliques, **1 769 crédits** (une prise chacune). Reste environ 7 410.
- Plus long que prévu (93,5 s au lieu de ~85 s) : Kev parle à environ 2,8 mots par seconde. À 280 mots, il faut compter environ 90 s.
- Barres : les montants du « calcul qui circule » ne sont pas affichés pendant la descente. Seul « ~600 € d'écart » apparaît, attribué à ce calcul.
- Nouvelle ambiance `magasin` dans `fx.py` (bips de caisse, chariot, carillon lointain).
- Hook « iris », boucle finale à la caisse du début.
