# Chaîne de production MR SECK

Elle repose sur une bibliothèque de **modules visuels combinables** (`video/src/kit.js`). Un épisode est décrit par **un seul fichier de configuration** : `production/episodes/<id>/episode.json`. Il n'y a ni vidéo-type rigide, ni code à écrire pour chaque épisode.

## 1. Déroulement

| Étape | Outil | Qui | Coût |
|---|---|---|---|
| 1. Fiche quotidienne (3 sujets, 3 scripts) | Routine de 7 h (à mettre en place) | Automatique | Utilisation de Claude et de la recherche |
| 2. Validation des scripts | Réponse de MR SECK | **MR SECK** | — |
| 3. Voix narrateur (Hugo Doré) | ElevenLabs, via l'outil MCP de Claude | Claude | **≈ 1 crédit par caractère** (≈ 900–1 300 par épisode) |
| 4. Transcription mot par mot | ElevenLabs Scribe | Claude | 0 crédit jusqu'ici (à surveiller) |
| 5. `episode.json` (scènes) | Composition des modules | Claude | Utilisation de Claude |
| 6. **Production en une commande** | `outils/produire.sh production/episodes/<id>` | Automatique | Calcul du conteneur |

`produire.sh` enchaîne :
1. le traitement de la voix (tempo, pauses, −12 LUFS) ;
2. la **validation pré-rendu, bloquante** ;
3. le rendu en 3 segments ;
4. le mixage voix et musique ;
5. le contrôle du volume et une planche d'images ;
6. un rapport par épisode (`rapport.json`) et une ligne dans `production/journal_production.csv`.

## 2. Configuration d'un épisode (résumé)

```json
{ "id": "...", "titre": "...", "dimensions": { "editorial": "...", "narratif": "...", "format": "...", "accroche": "..." },
  "mots": "mots.json", "couts": { "credits_voix": 1150 },
  "scenes": [ { "ancre": "premiers mots de la scène", "fictif": true,
    "decor": ["grille", "separation"],
    "camera": { "type": "orbite", "centre": [0,2,0], "rayon": 9, "a0": 80, "a1": 105 },
    "elements": [ { "type": "mrseck", "geste": "present", "pos": [-1.5,0,1], "gestes": [{ "t": "mot:méthode", "geste": "point" }] },
                  { "type": "prix", "titre": "Prime", "valeur": "10 000 $", "couleur": "vert", "pos": [1,3,0], "t": "mot:prime+0.2" } ] } ] }
```

- **Temps** : en secondes, `"mot:phrase[#n][+/-décalage]"` (synchronisé sur la voix) ou `"fin-2"` (2 s avant la fin de la scène).
- **Décors** : `grille`, `route` (axe x ou z), `damier`, `separation`. Ils se combinent.
- **Caméras** : `dolly`, `orbite`, `suivi` (suit un élément qui a un `id`), `fixe`. S'y ajoutent automatiquement le zoom d'entrée et un léger balancement.
- **Éléments** (35, dont `compteur`, `ticket`, `etapes`, `tasse`) :
  - **personnages :** `mrseck`, `toi`, `foule` ;
  - **objets :** `billet`, `liasse`, `pieces`, `coffre`, `montre`, `piedestal`, `voiture`, `villa`, `immeuble`, `sac`, `enveloppe`, `balance`, `feu`, `grotte`, `miroir`, `barre`, `texte3d`, `anneau`, `ligne` ;
  - **panneaux :** `label`, `prix`, `jauge`, `graphique`, `calendrier`, `liste` (coches ou croix), `source`, `equation` ;
  - **effets :** `halo`, `lueur_sol`, `pluie`.
- **Paramètres communs** : `pos`, `rot`, `echelle`, `t` (apparition avec rebond), `disparait`, `tourne`, `mouvement` (trajectoire), `marche` (personnages), `gestes`, `transparence`, `tete_basse`.

**Fin de vidéo (D-025) :** pas de carton de fin. Dernière scène, puis fondu au noir 1,2 s après la voix (réglable par `queue`).

**Effets sonores (synthétisés, 0 crédit) :** `outils/sfx.py` génère une piste calée automatiquement sur les événements visuels (`node render.js sfx`) : *whoosh* à chaque changement de plan, *pop* aux apparitions, *impact* sur les chiffres et textes 3D, tic-tac montant + « ka-ching » sur les compteurs, caisse sur le total du ticket, *ding* sur les étapes, pièces, montée sur jauges et barres, gros impact au hook (image 1). Désactivable par `"effets": false`, volume par `"volume_effets"` (défaut 1,0). Liste des événements : `logs/evenements_sonores.json`.

**Animation automatique :** flottement léger des objets et panneaux, flash bref à chaque coupe (mode `"demarrage": "direct"`), pulsation du compteur à l'arrivée, secousse de caméra sur les impacts, le hook et la caisse.

## 3. Validation automatique (`outils/valider_episode.mjs`)

**Erreurs bloquantes :**
- type, décor ou caméra inconnu ; paramètre obligatoire manquant ; couleur inconnue ;
- ancre ou repère « mot: » introuvable dans la voix ;
- montant affiché ($, €, FCFA…) sans `"fictif": true` sur la scène ;
- terme interdit (ChatGPT, OpenAI, « garanti », « sans risque »…) ;
- Mister Seck absent de l'épisode ;
- dimension de style manquante.

**Avertissements :**
- élément probablement hors cadre (projection caméra au début, au milieu et à la fin de la scène) ;
- scène trop courte, temps au-delà de la scène, étiquette trop longue ;
- même type de caméra 3 fois de suite, composition identique entre scènes voisines ;
- plus de 40 % des compositions identiques à un épisode précédent ;
- même style éditorial et même accroche qu'un autre épisode ;
- durée hors de la cible 60–70 s.

## 4. Coûts et durées mesurés

Les mesures réelles sont reportées dans `production/journal_production.csv`.

| Poste | Valeur mesurée | Source |
|---|---|---|
| Voix narrateur, 60–80 s | 1 224 crédits (ép. 2), 1 421 (ép. 3), 1 852 (ép. 1, plus long) | Historique ElevenLabs |
| Transcription | 0 crédit jusqu au 29/11, **165 crédits** le 30/11 (épisode immobilier, 114 s brutes) | Historique ElevenLabs |
| Rendu, sans GPU | ≈ 0,33 s par image et par segment ; 3 segments en parallèle | Journaux de rendu |
| Temps de rendu d'un épisode de 58–64 s | **217–261 s** de rendu, **229–273 s** au total (tests ép. 2, A, B ; 0 erreur de page) | `rapport.json` |
| Voix tests A et B | 1 159 et 1 067 crédits | Compte ElevenLabs |
| Utilisation de Claude, recherche, infrastructure | **non mesurable depuis le système** | À vérifier dans le compte de MR SECK |

**Plafond actuel (D-021) :** 2 vidéos par jour maximum jusqu'au renouvellement des crédits (vers le 28/12/2026), avec une réserve pour les reprises. Aucun achat de crédits.

## 5. Limites techniques connues

- La voix est générée par l'outil MCP ElevenLabs de Claude : `produire.sh` ne peut pas l'appeler seul. C'est l'étape de la chaîne qui reste orchestrée par Claude.
- Le conteneur est **éphémère** : tout doit être poussé sur GitHub. Les vidéos finales vont dans `sorties/`, exclu de Git (D-019) ; le stockage externe reste à choisir.
- Rendu sans GPU : comptez quelques minutes par épisode. Le calcul est parallélisé sur 3 segments.
- Le contrôle hors-cadre est une **approximation** (balancement de caméra non simulé, éléments mobiles évalués à leur position finale) : les avertissements demandent un coup d'œil sur la planche.
- **Aucun accès** aux statistiques ni aux commentaires des réseaux sociaux (aucun connecteur).
- Diversité : le validateur détecte les répétitions de composition, mais la variété créative (choix des modules, angles, objets) reste du ressort de la rédaction de chaque épisode.
