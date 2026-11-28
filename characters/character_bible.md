# Bible des personnages OG GANG

> **Source unique pour les prompts :** `visual_style/prompt_blocks.json`. Les fiches ci-dessous expliquent et détaillent, mais **les prompts n'utilisent que le JSON**, injecté automatiquement par `tools/build_prompts.py`. Si tu modifies un personnage, modifie le JSON, puis mets la fiche à jour.

## ⚠️ Point à valider : les couleurs des cafards

Ton brief indiquait **Joey jaune** et **Dee orange**. D'après les sources consultées ([TV Tropes, fiche des personnages](https://www.tvtropes.org/pmwiki/pmwiki.php/Characters/OggyAndTheCockroaches) ; [Wikipédia](https://en.wikipedia.org/wiki/Oggy_and_the_Cockroaches)), les couleurs de la série sont :

| Personnage | Tête | Corps | Silhouette |
|---|---|---|---|
| **Joey** | violette | rose | le plus petit, chef |
| **Dee Dee** | **orange** ✔ | bleu | rond, gros, glouton |
| **Marky** | **verte** ✔ | gris | grand, maigre, calme |

J'ai suivi **les couleurs de la série**, car ton objectif est que les personnages soient reconnaissables. Je n'ai pas pu consulter de planche de modèle officielle : vérifie les fiches contre un épisode et corrige le JSON si un détail diffère. Si tu préfères **ta** palette (Joey jaune), il suffit de changer une ligne du JSON.

## Le style maison « OG GANG »

On **ne redessine pas** les personnages dans le style de la série animée (décors, rendu télé). On les transpose dans le **style « doodle explicatif »** de la référence :

- contour noir épais façon marqueur, légèrement irrégulier ;
- couleurs plates et hachures diagonales légères pour les ombres ;
- petite ombre grise ovale au sol ;
- personnages **petits** dans le cadre, fond blanc pur ;
- objets en clipart semi-réaliste détouré.

Les personnages restent **eux-mêmes** : silhouette, couleurs, visage. Seul le trait change.

## Échelle relative (règle de lisibilité)

Dans la série, les cafards sont minuscules face à Oggy. Pour la lisibilité sur téléphone, **on les agrandit volontairement** :

| | Hauteur relative | Largeur relative |
|---|---|---|
| Oggy | 100 % | 100 % |
| Marky | ≈ 66 % | fin (≈ 35 %) |
| Joey | ≈ 50 % | ≈ 35 % |
| Dee Dee | ≈ 50 % | ≈ 70 % (2× Joey) |

## Rôles narratifs récurrents

| Personnage | Rôle par défaut | Utilisation dans les explications |
|---|---|---|
| **Oggy** | Le spectateur : naïf, sincère, émotif | Celui qui découvre, se fait avoir, comprend. Le public s'identifie à lui. |
| **Joey** | Le cerveau : rusé, ambitieux, manipulateur | Celui qui monte le plan, l'arnaque, l'astuce. Il incarne le « mécanisme ». |
| **Dee Dee** | L'appétit : glouton, impulsif | La tentation, la consommation, l'avidité, le client qui en veut plus. |
| **Marky** | Le calme : lucide, blasé, observateur | Celui qui voit clair, fait le calcul, dit la vérité. Il incarne souvent la « révélation ». |

Ces rôles sont des **points de départ**. Un épisode peut les inverser si l'histoire le demande, par exemple Marky naïf pour une fois. Ce doit être un choix narratif explicite.

## Règles de cohérence absolues

1. **Jamais humanisés** : pas de vêtements permanents, pas de mains à cinq doigts, pas de nez humain, pas de cheveux.
2. **Accessoires = accessoires de scène uniquement** (chapeau de bandit, valise, blouse…), notés dans le prompt de la scène, retirés ensuite. Le JSON personnage n'en contient aucun.
3. **Couleurs fixes** (codes hexadécimaux dans `visual_style/color_palette.md`). Pas de variation d'éclairage.
4. **Jamais de mélange** : un cafard n'a jamais deux couleurs d'un autre (ex. Joey n'a pas la tête orange). La paire tête/corps identifie chaque cafard à coup sûr.
5. **Silhouettes distinctes** : on doit reconnaître chaque personnage **en ombre chinoise** (petit / rond / grand-fin / chat poire).
6. **Une seule version par personnage et par image.** Pas de doublon sauf foule volontaire (et alors en pictogramme).
7. **Toujours en entier** dans le cadre, pieds visibles, sauf gros plan explicitement demandé.
8. **Le visage porte l'émotion** : yeux et bouche suffisent. Les signes d'émotion (sueur, traits de choc, « ? ») sont autorisés, comme dans la référence.

## Angles de vue autorisés

- **Face** : explication, regard caméra, punchline.
- **Trois-quarts** (gauche ou droite) : par défaut, dès que le personnage interagit avec un objet ou un autre personnage.
- **Profil** : marche, entrée ou sortie de scène, poursuite.
- **Dos** : rare. Personnage qui part (« Joey, lui, est déjà loin »).
- Toujours **à hauteur des yeux**. Pas de plongée ni de contre-plongée dramatique (style explicatif neutre).

## Système de références visuelles

1. Générer les planches **turnaround** et **expressions** de chaque personnage une fois (prompts dans `06_character_reference_prompts.md` de n'importe quel projet).
2. Les ranger dans `assets/character_refs/` :
   `oggy_turnaround.png`, `oggy_expressions.png`, `joey_turnaround.png`…
3. **Joindre ces planches à chaque conversation ChatGPT** de génération de scène.
4. Ne jamais régénérer les planches entre deux vidéos, sauf correction volontaire. C'est ce qui garantit la cohérence de la série.

Fiches détaillées : [oggy.md](oggy.md) · [joey.md](joey.md) · [dee.md](dee.md) · [marky.md](marky.md)

> Note : Oggy et les Cafards sont des personnages protégés appartenant à Xilam. Une utilisation sur TikTok peut entraîner des réclamations de droits ou une démonétisation. Le cadre « fan-art éducatif » ne garantit rien.

## Banque de poses prêtes à animer
`assets/character_refs/poses/` : chaque planche validée est découpée en poses détourées par `tools/split_sheet.py` (détection par personnage, pas de grille). Elles sont utilisables directement dans `edit.json` pour les réactions simples, sans nouvelle génération. À la date du 2026-11-28 : Oggy (4 vues + 8 expressions), Joey (4 vues + 6 expressions), Dee Dee (4 vues + 6 expressions), Marky (4 vues + 6 expressions). Les 4 personnages sont validés.
