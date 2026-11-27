# REFERENCE_ANALYSIS — bible de réalisation

Deux vidéos de référence ont été analysées. Elles définissent les **deux formats** que la machine sait produire.

| | Référence 1 (`references/reference.mp4`) | Référence 2 (`references/reference2.mp4`) |
|---|---|---|
| Format machine | **`white_stage`** (fond blanc, éléments séparés) | **`full_scene`** (une illustration complète par plan) |
| Résolution / fps | 576×1024, 30 fps, H.264 + AAC 44,1 kHz | 576×1024, 30 fps, H.264 + AAC |
| Durée | 117,4 s | 63,5 s |
| Langue | Français, ~207 mots/min | Anglais, ~150 mots/min |
| Plans | ~60 changements visuels, plan moyen ≈ 1,9 s | ~33 plans, plan moyen ≈ 1,9 s |
| Loudness | −17,0 LUFS intégré | −17,3 LUFS intégré |
| Première production | `productions/2026-11-27_interets-composes` (Malo) | `productions/2026-11-27_acheter-emprunter-mourir` (Dolph) |

Méthode : extraction d'une image par seconde (planches contact), transcription Whisper‑turbo locale
(`references/reference_transcript.json`, `references/reference2_transcript.json`), détection de silences
(`silencedetect`), spectrogramme, mesure EBU R128. Les détails non observables sont signalés comme tels.

---

## 1. Référence 1 — format `white_stage`

### Ce qu'on voit
- **Fond blanc** uni, aucun décor permanent. Énormément d'espace vide.
- **Personnage** 2D (bonhomme noir texturé, chapeau de paille) petit, centré, ~20 % de la hauteur.
- **Objets illustrés séparés** (lave-linge, local, billets, liasses, distributeur, coffre, lit, avion…) qui
  apparaissent **à côté** du personnage au moment exact où le mot est prononcé.
- **Textes clés** courts : montants en vert (gain) / rouge (perte) au-dessus du personnage
  (« $20.000 », « - $4.000 », « + $30.000 »), titres de temps (« 3 ans plus tard », « 6 mois plus tard »).
- **Phrases-clés écrites mot à mot** (« sans lui / sans employé / sans client problématique ») en petit noir,
  qui se construisent au rythme de la voix — c'est leur sous-titrage.
- Schémas simples : boîte « Société », flèche, cases « Business #1 / #2 », grille de 10 locaux.

### Rythme et montage
- **Coupes franches**, pas de transitions travaillées. Changement visuel toutes les 1 à 3 s.
- Alternance plan simple (personnage seul + texte) / plan riche (local plein de machines, 10 locaux).
- Le personnage change de pose presque à chaque phrase (réflexion, doigt levé, haussement d'épaules,
  pouce levé, sourire satisfait).

### Son
- Narration **très serrée** : un seul silence > 0,25 s sur 117 s, pauses moyennes 0,18 s.
- Bruitages discrets et ponctuels : « blips » aigus (≈3,2 kHz / 5,9 kHz) sur les apparitions de montants
  (≈1 s, 5 s, 17 s, 47 s, 79 s, 99 s), bruit large bande vers 25 s (tuyau qui explose).
- Bande tonale continue ≈1,1 kHz : probablement un fond musical très bas — **non confirmé**.

### Structure narrative (transcription)
Hook chiffré (« 20 000 $ → 3 M$ ») → paradoxe (« jamais lavé un vêtement ») → contexte → problème
(panne, inondation, −4 000 $) → mécanisme (déduction fiscale en société) → astuce (distributeur, marge 100 %)
→ effet boule de neige (2e, 3e, 10e laverie) → révélation (600 000 $/an) → chute humoristique.

### Timeline condensée (extrait)
| Temps | Narration | Écran | Fonction |
|---|---|---|---|
| 0–1 s | « Bob a investi 20 000 $… » | personnage seul → billets + « $20.000 » vert | hook chiffré |
| 2–3 s | « …dans une laverie » | + lave-linge | concrétisation |
| 3–5 s | « 3 ans plus tard… 3 M$ » | titre temps → liasse géante + « $3.000.000 » | révélation |
| 9–10 s | « Au début, Bob ne connaît rien » | « au début » → haussement d'épaules « ?? » | contexte |
| 13–15 s | « sans lui, sans employé, sans client » | bureau vide + phrase mot à mot | argument |
| 20–23 s | « louer un local, 10 machines » | local vide → se remplit | action |
| 28–31 s | « machine n°4… tuyau explose » | grille 10 machines, flèche rouge, tuyau qui goutte | problème |
| 35 s | « 4 000 $ » | « - $4.000 » rouge seul | chiffre choc |
| 40–50 s | mécanisme société | boîte « Société », + $10.000 / - $4.000 | explication |
| 95–100 s | « 3e, puis 10e laverie » | 2 → 3 → 10 locaux | escalade |
| 112–117 s | « le fisc appelle ça un revenu passif » | phrase mot à mot + personnage | chute |

### Règles extraites pour `white_stage`
1. Chaque phrase a une illustration ; chaque montant a son texte coloré.
2. L'objet apparaît **sur le mot** (pas avant, pas après) avec un « pop ».
3. Le personnage réagit (pose) à chaque nouvelle idée.
4. Coupes franches, plans de 1 à 3 s, jamais plus de ~4,5 s sans changement.
5. Bruitage léger sur les apparitions importantes, musique quasi inaudible.

---

## 2. Référence 2 — format `full_scene`

### Ce qu'on voit
- **Chaque plan est une illustration complète** (décor détaillé : port de Monaco, bureau, chantier naval,
  île, pont de yacht, coffre-fort…). Le héros change de tenue selon la scène.
- Personnages secondaires récurrents (antagoniste/assistant).
- **Accroche** : titre fixe en haut pendant ~5 s (« 150K$ FOR ONE NIGHT? », jaune + rouge, italique,
  contour noir).
- **Chiffres intégrés à l'image** (« $2 BILLION » en lettres d'or, « $700 MILLION DUE », facture « $70 MILLION »,
  « $0.00 PAID IN FULL »).
- **Sous-titres mot à mot** : un seul mot à l'écran, très gros, jaune, italique gras, contour noir,
  centré vers 60 % de la hauteur.
- Mouvement : léger zoom / recadrage sur certaines images, majoritairement coupes franches.

### Structure narrative
Question-hook → « ça n'a rien à voir avec… » → personnage + gros chiffre → problème (impôt) → refus →
astuce 1, 2, 3 (chacune = 1 plan + 1 chiffre) → « mais il a tout perdu ? Non. » → vie de luxe →
« légalement intouchable » → chute ironique.

### Règles extraites pour `full_scene`
1. 1 plan ≈ 1 idée ≈ 1,5–2,5 s ; coupe sur le mot qui introduit l'idée.
2. Les montants sont **dans l'image** (texte généré) et repris en couleur dans le sous-titre.
3. Un seul mot de sous-titre à la fois, toujours lisible (contour noir épais).
4. Titre-accroche en haut pendant les 5–6 premières secondes.
5. Le héros est présent dans ~85 % des plans ; les autres plans montrent l'objet/la conséquence.

---

## 3. Ce que la machine reproduit (et ce qu'elle ne copie pas)

| Reproduit | Non copié |
|---|---|
| logique « une phrase = une image », rythme 1–3 s, pop sur le mot | personnages des références (bonhomme au chapeau ; personnages d'une série animée existante) |
| montants colorés, titres de temps, phrases mot à mot | scripts (les nôtres sont originaux et sourcés) |
| hook chiffré, mécanisme expliqué, chute | assets, typographies propriétaires |
| coupes franches + légers mouvements | — |

Limites d'analyse : la présence exacte d'une musique dans la référence 1 n'est pas certaine ;
le détail image par image entre deux secondes n'a été échantillonné qu'à 1 fps (plus finement aux coupes).
