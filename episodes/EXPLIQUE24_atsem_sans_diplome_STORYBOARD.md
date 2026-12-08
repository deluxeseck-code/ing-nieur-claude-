# EXPLIQUE 24 — Devenir ATSEM (même sans diplôme)

Référence : vidéo envoyée le 08/12/2026 (68 s, style 3D). On reprend seulement le SUJET.
Statut : BRIEF — en attente de validation des crédits.

## Faits vérifiés (sources → légende uniquement)
- Concours externe : CAP AEPE (ou équivalent) exigé. Dispense de diplôme pour les pères et mères d'au moins 3 enfants (décret 81-317) et les sportifs de haut niveau.
- Concours interne : agents publics, 2 ans de services auprès de jeunes enfants en milieu scolaire et maternel.
- 3e concours : 4 ans d'activité professionnelle auprès de jeunes enfants, sans condition de diplôme. → Formulation exacte à revérifier sur Légifrance (décret 92-850).
- Décret 2025-360 du 18/04/2025 : pendant 5 ans, au moins 60 % des postes vont à l'interne, au plus 30 % à l'externe, et entre 5 et 10 % au 3e concours.
- Le concours est organisé par le centre de gestion (CDG). Lauréat = inscrit sur une liste d'aptitude ; il faut ensuite trouver soi-même une commune qui recrute.
- SMIC au 1/12/2026 (décret 2026-1082) : 12,51 €/h, soit 1 897,35 € brut par mois. Le chiffre de la référence (1 867 €) est celui de juin et n'est plus à jour.

## Script (voix MR SECK, environ 65 s, hook « freeze »)
1. Tu peux travailler dans une école maternelle sans aucun diplôme. Et c'est la mairie qui te paie.
2. Le métier, c'est ATSEM : agent territorial spécialisé des écoles maternelles.
3. Tu prépares les activités, tu veilles à l'hygiène des petits, tu entretiens le matériel. Tu aides l'enseignant toute la journée.
4. Pour le concours externe, il faut normalement le CAP Accompagnant éducatif petite enfance.
5. Mais si tu as au moins trois enfants, ou si tu es sportif de haut niveau, tu es dispensé du diplôme.
6. Sinon, le CAP peut se préparer adulte, et ton CPF peut aider à le financer.
7. Il y a aussi deux autres portes. Le concours interne, si tu travailles déjà dans le public auprès de jeunes enfants. Et le troisième concours, avec quatre ans d'expérience auprès d'enfants. Là, aucun diplôme demandé.
8. Et depuis 2025, pour cinq ans, la majorité des places va au concours interne.
9. C'est le centre de gestion de ton département qui organise le concours.
10. Attention : réussir, ce n'est pas être embauché. Tu es inscrit sur une liste, et c'est à toi de démarcher les communes.
11. Au début, tu es payé au niveau du SMIC : environ 1 897 euros brut par mois.
12. Envoie ça à quelqu'un qui adore les enfants mais pense qu'il n'a pas le niveau.

## Plans prévus (light, D-016 à D-020)
École maternelle lumineuse, classe avec petites tables, gommettes et pots de peinture, barrière « diplôme » qui se lève, trois portes (externe, interne, 3e), camembert 60/30/10, bâtiment CDG, liste d'aptitude, mairie, fiche de paie.
Ambiance : bed « accueil » (cour d'école → babble d'enfants doux), score bright.

## Production / Bilan
- Voix : `production/audio_X28`, 12 clips, 69,1 s, **1 235 crédits** (validés le 08/12/2026).
- Rendu : `production/render_R24.py` → `videos/X24_atsem_sans_diplome_REC.mp4`. 24 plans (un par phrase, `V.recut = False`).
- Hook « freeze » (le précédent était « whip » pour 17 v2 et « iris » pour 23).
- Son (D-020) : nouveau lit `ecole` dans fx.py (petites voix d'enfants au loin, crayons, chaise qui frotte) ; extérieur = `street`. Nouveaux bruitages : water, creak, paper.
- La référence affichait 1 867 € (SMIC de juin) : corrigé en 1 897 € (SMIC au 01/12/2026).
- Résultat : 66,4 s, 24 plans, −13,1 LUFS. Planche : `videos/X24_planche.png`.
