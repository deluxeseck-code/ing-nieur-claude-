# Réconciliation — Prompt Maître 00 v3.0

**Date :** 29/11/2026
**Document de référence :** `prompts/PROMPT-00-MR-SECK-v3.0.md` (statut : À VALIDER)

Pour cette étape, aucune vidéo n'a été produite, aucun fichier n'a été supprimé et aucune infrastructure n'a été modifiée. Seuls ont été ajoutés ou complétés : ce dossier, le Prompt 00 v3.0 et le registre des décisions.

---

## 1. Tableau des décisions réconciliées

| N° | Décision | Statut | Où elle apparaît dans la v3.0 |
|---|---|---|---|
| D-001 | Prompt 00 v2.2 de référence | **Remplacée** par D-015 | §31 (historique) |
| D-002 | USD, monnaie de référence | **Active** (élargie : EUR, CAD, FCFA) | §5.3 |
| D-003 | Marchés prioritaires FR, CA, BE, CH, LU | **Active** | §5.2 |
| D-004 | Aucun marché prioritaire définitif sans données | **Active** | §5.2, §21 |
| D-005 | Refaire la vidéo 1 avec le dauphin | **Réalisée** | — |
| D-006 | Voix officielle Kev | **Remplacée** (D-011, puis D-014) | §16.4 |
| D-007 | Dauphin en 3D procédural | **Active** | §16.2 |
| D-008 | Direction artistique néon | **Active**, confirmée par D-016 | §16.1 (réécrit) |
| D-009 | Épinglette MR SECK cerclée d'or | **Active**, confirmée par D-016 | §16.2 |
| D-010 | Narration qui répète « Mister Seck » | **Active** | §17.1 |
| D-011 | Voix Tomas | **Remplacée** (D-013, puis D-014) | — |
| D-012 | Mister Seck réussit, « Toi » fait l'erreur, Mister Seck explique | **Partiellement active.** La partie « Mister Seck explique à la 1re personne » est remplacée par D-014. Le rôle de « Toi » est précisé par D-017 (voir contradiction C1) | §16.3, §17.1 |
| D-013 | Deux voix (Tomas pour Mister Seck, Hugo Doré pour le narrateur) | **Remplacée** par D-014 | — |
| D-014 | Narrateur unique Hugo Doré, −12 LUFS | **Active** | §16.4 |
| D-015 | Prompt 00 v3.0 | **Validée sous réserve** de validation définitive | En-tête, §31 |
| D-016 | Néon et épinglette dorée confirmés ; pas de refonte des 3 vidéos | **Active** | §16.1, §16.2 |
| D-017 | Duo « Toi » et MR SECK ; pas de ChatGPT ni d'affiliation OpenAI | **Active** | §16.3 |
| D-018 | 3 propositions par jour, champs obligatoires, production après validation | **Active** | §4, §22 |
| D-019 | Vidéos hors de Git ; stockage externe à étudier ; sauvegarde vérifiée | **Active** | §28.2 |
| D-020 | Fiche quotidienne à 7 h (Paris) | **Active** | §22 |
| D-021 | Jusqu'à 3 vidéos/jour ; format 60–70 s | **Proposée** | §4, §17.4, §20 |

Note sur la numérotation : ta validation numérotait les décisions D-001 à D-006, ce qui entrait en collision avec le registre existant. Elles sont enregistrées sous **D-015 à D-020** et le numéro d'origine est mentionné dans chaque ligne.

---

## 2. Modifications effectuées (brouillon « 1.0 » → v3.0)

| § | Modification | Origine |
|---|---|---|
| En-tête | Version 3.0, statut À VALIDER, référence au registre des décisions | D-015, audit n°3 (A1) |
| 1 | Ajout de la séparation des fonctions : le Prompt 00 arbitre, le Prompt 10 contrôle | Audit n°1 et n°2 |
| 4 | Trois propositions par jour ; objectif de 3 vidéos/jour sous conditions | D-018, D-021 |
| 5.1 | Langue de production : français | Audit n°2 |
| 5.3 | Montants ronds et mention « exemple fictif » à l'écran ; règles réelles dans la monnaie du pays, datées | D-002, audit n°1 |
| 7 | Points déjà relevés (doublons, branches manquantes) listés pour l'audit des piliers | Audit n°2 |
| 9 | Suppression du niveau « Grand domaine » (7 niveaux) | Audit n°3 (A10) |
| 10 | Typologie des informations et sources à privilégier réintégrées depuis la v2.2 | v2.2 §10 |
| 11 | Action concrète obligatoire en fin de vidéo | Audit n°1 |
| 12 | État actuel documenté : **aucun connecteur, aucune donnée** ; voie d'import CSV | Ta précision n°2 |
| 13 | Style 6 renommé « Enquêtes et **analyses** économiques » | Audit n°2 (C1) |
| 15.1 | **Historique éditorial et règles anti-répétition chiffrées** | Tes précisions n°3 et n°4 |
| 16.1 | **Réécrit : direction artistique néon**, dorures autorisées | D-008, D-016 |
| 16.2 | Description complète du dauphin (fiche v2), épinglette, pas de badge à l'écran | D-007, D-009 |
| 16.3 | **Duo « Toi » et MR SECK** ; interdiction de toute référence à ChatGPT, OpenAI ou un autre outil d'IA | D-012, D-017 |
| 16.4 | Voix Hugo Doré, MR SECK ne parle pas, traitement audio standard (−12 LUFS) | D-014 |
| 16.5 | Carton de fin avec action ; slogan à valider | Production |
| 17.1 | Règle narrative officielle | D-010, D-012, D-014 |
| 17.4 | Format standard de 60–70 s (proposé) | D-021 |
| 18 | Publication manuelle uniquement | §27 du brouillon |
| 20 | **Tableau des postes de coût**, y compris Claude, recherche et infrastructure | Ta précision n°1 |
| 22 | Contenu obligatoire de chaque proposition aligné sur ta liste ; 7 h, heure de Paris | D-018, D-020 |
| 23.1–23.3 | Registre des décisions, statuts unifiés, règles de versionnement | Audit n°2 et n°3 (A6) |
| 25 | **Nouvelle section Conformité** | Audit n°2 et n°3 (A8) |
| 26 | **Grille calibrée** avec repères ; critères bloquants | Audit n°2 et n°3 (A9) |
| 27 | Le document d'audit v2.0 devient la base du Prompt 10 | Audit n°3 |
| 28 | Environnement réel vérifié ; politique de stockage ; règles de sauvegarde | D-019, ta précision n°2 |
| 31 | Historique des versions | Audit n°3 |

---

## 3. Contradictions et points restants à trancher

| N° | Point | Proposition |
|---|---|---|
| **C1** | **Rôle de « Toi ».** D-012 et les 3 vidéos produites : Toi **fait l'erreur courante**. D-017 : Toi est un « interlocuteur **intelligent, analytique et pédagogique** ». | Formulation retenue dans le §16.3 : Toi est intelligent, curieux et analytique. Dans les histoires, il illustre **le choix courant que beaucoup font**, n'est jamais ridiculisé, et découvre la meilleure approche avec MR SECK. **À confirmer.** Si tu veux un Toi qui *pose les questions* plutôt que de *faire l'erreur*, il faut adapter la règle narrative du §17.1 et les futurs scripts. |
| **C2** | **Budget 3 vidéos/jour.** Il reste environ 52 000 crédits jusqu'au renouvellement (vers le 28/12). 3 vidéos/jour demandent environ 83 000 crédits sur cette période. | (a) 2 vidéos/jour jusqu'au 28/12, puis 3/jour ; ou (b) acheter des crédits supplémentaires. **Décision attendue.** |
| **C3** | **Format de 60–70 s (D-021).** Les 3 vidéos produites durent de 1 min 04 à 1 min 35. | Valider 60–70 s comme standard. Les formats plus longs restent possibles au cas par cas. |
| **C4** | **Coûts de Claude et de l'infrastructure.** Inconnus du système (plan, limites, dépassements). | Me communiquer ton type d'abonnement ou le vérifier dans tes paramètres. La routine de 7 h et la production consomment de l'utilisation. |
| **C5** | **Slogan** « Comprendre l'argent. Construire sa richesse. » sur le carton de fin. | Proposition de ma part : le valider, le remplacer ou le retirer. |
| **C6** | **Prompts 01 à 10** non rédigés ; le document d'audit v2.0 reste à transformer en Prompt 10. | À traiter un par un après validation du Prompt 00 (phase 8). |
| **C7** | **Registre des décisions** dans `audit/` alors que la v3.0 prévoit `decisions/`. | Déplacement en phase 1, avec ton accord (c'est une modification de structure). |

---

## 4. Plan de construction technique actualisé

Chaque phase démarre seulement après validation de la précédente si elle touche à la structure. Aucune ne supprime de fichier sans accord.

| Phase | Contenu | Dépend de | Coûts à prévoir |
|---|---|---|---|
| **0** | **Validation définitive du Prompt 00 v3.0** et réponses à C1–C5 | — | — |
| **1** | Structure documentaire : `prompts/`, `decisions/`, `bibliotheque/{connaissances,pedagogie,editoriale}/`, `production/episodes/`, `outils/`, `analytics/imports/` (création de dossiers, déplacement du registre) | 0 | Utilisation de Claude |
| **2** | **Étude du stockage des vidéos** : comparatif de 3 à 4 solutions (Google Drive, Cloudflare R2, Backblaze B2, GitHub Releases pour les versions finales) selon le coût, les accès nécessaires et la facilité de restauration. **Sauvegarde vérifiée** de toutes les vidéos (sommes de contrôle), plan de restauration testé. **Pas de migration ni de nettoyage de l'historique Git sans ta validation.** | 0 | Selon la solution retenue (à chiffrer) |
| **3** | Schémas (fiche de connaissance, proposition, historique) et `outils/valider.py` (champs obligatoires, sources, doublons, règles anti-répétition du §15.1) | 1 | Utilisation de Claude |
| **4** | Amorçage : banque de sujets (tes 12 sujets, puis enrichissement), fiches de connaissances des 3 épisodes produits, historique des 3 vidéos avec leurs 4 dimensions | 3 | Utilisation de Claude, recherche |
| **5** | **Première fiche quotidienne rédigée à la main** (3 propositions), soumise pour valider le format | 4 | Utilisation de Claude, recherche |
| **6** | **Routine planifiée à 7 h (Paris)** : lecture du dépôt, recherche, 3 propositions, contrôle, enregistrement, notification, rapport d'erreur en cas d'échec | 5 validée | Utilisation quotidienne de Claude et de la recherche, à surveiller la première semaine |
| **7** | **Scènes modèles** (une douzaine de plans réutilisables pilotés par un fichier par épisode) et **pipeline en une commande** : voix → transcription → rythme et volume → rendu → mixage → contrôle du volume → dépôt dans le stockage choisi | 1 (et 2 pour le dépôt des vidéos) | Utilisation de Claude ; crédits ElevenLabs à chaque production |
| **8** | Prompts 01 à 10 rédigés et audités un par un, en commençant par le Prompt 10 (audit), puis le 08 (automatisation) | 0 | Utilisation de Claude |
| **9** | Montée en cadence : 1, puis 2, puis 3 vidéos/jour selon le budget (C2), avec un bilan hebdomadaire (qualité, répétitions, coûts réels) | 6 et 7 | Crédits ElevenLabs (environ 950 par vidéo de 60–70 s) |
| **10** | Analytics : import des exports CSV par pays et par plateforme dès les premières publications | Publications réelles | Utilisation de Claude |

**Prochaine étape demandée :** ta validation définitive du Prompt 00 v3.0, ou tes corrections, et tes réponses à C1 à C5.
