# Sport « Age for Age » : vidéos verticales pour le public US

Générateur de vidéos courtes (TikTok / Reels / YouTube Shorts) au format **« Age for Age »** : deux légendes
comparées âge par âge, avec une courbe de carrière animée, des analyses, des sous-titres synchronisés,
une musique originale et une question finale qui fait commenter.

**Direction artistique** : éditoriale, épurée, haut de gamme.
- Typographie : Inter / Inter Display (chiffres fins en très grand, chasse fixe pour que les compteurs ne tremblent pas).
- Fond noir profond avec deux halos très discrets aux couleurs des joueurs.
- Une seule information forte à l'écran à la fois.
- Animations fluides : révélations masquées, chiffres qui défilent, courbes qui se tracent.
- Sous-titres « karaoké » sobres, en deux lignes équilibrées.

Tout est **créé en code** : graphiques, typographie animée, musique et bruitages.
Aucune photo, aucun logo, aucun son récupéré ailleurs.

## Épisode 1 : *MJ vs LeBron, Age for Age*

| | |
|---|---|
| Format | 1080×1920 (9:16), 30 i/s, H.264 + AAC, -14 LUFS |
| Durée | ≈ 92 s (plus d'1 min, éligible au programme de monétisation TikTok) |
| Langue | anglais (public US) |
| Fichiers | `output/mj-vs-lebron_PREVIEW_sans_voix.mp4`, `output/mj-vs-lebron_cover.jpg` |

**Déroulé**

| Temps | Scène | Contenu |
|---|---|---|
| 0–7 s | Accroche | Typographie pleine page : « 40 · Final game, April 16, 2003 » / « 41 · Still playing, Season 24 », puis « Age for age. Who really did more? » |
| 7–79 s | Courbe âge par âge | Âge en très grand avec l'année réelle de chaque joueur. Points de carrière exacts, équipe du moment, bagues et MVP. Courbe des points de 18 à 42 ans, avec un marqueur par titre, les retraites de Jordan en bandes « RETIRED » et la saison en cours de LeBron en pointillés |
| | Analyses (une à la fois) | No. 1 · 3 yrs d'avance · 63 vs Boston · 2× MVP · MVP + DPOY · 27 vs 28 · Retired (baseball) · 3–1 · 72–10 · 6–0 · Ring 4 · **361 matchs manqués, avec une courbe « What if? » ≈ 43 165** · No. 1 marqueur all-time · 40,000 · 43 à 40 ans · 24 saisons |
| 79–85 s | Verdict | « Peak vs Longevity » : 8 stats, le meilleur en couleur |
| 85–92 s | Question | **Who's your GOAT?** Michael Jordan / LeBron James · Comment below |

### ⚠️ Voix off : à ajouter

Le script anglais est prêt dans `episodes/mj-vs-lebron/script.txt`, avec les balises d'intonation ElevenLabs.
La vidéo actuelle est une **preview sans voix** : les sous-titres affichent déjà le texte, calé sur un timing estimé.
Dès que la voix existe, une commande recale **tout** dessus : scènes, cartes, sous-titres mot à mot et ducking de la musique.

```bash
# voix enregistrée ou générée (mp3/wav/m4a) : calage sur les pauses entre paragraphes
python3 build.py episodes/mj-vs-lebron --voice voiceover.mp3
# + horodatage mot à mot (transcription ElevenLabs Scribe, Whisper…) : sous-titres au mot près
python3 build.py episodes/mj-vs-lebron --voice voiceover.mp3 --words words.json
```

Trois façons d'obtenir la voix :
1. **ElevenLabs** (voix « Olumide Gbenro – Sports Commentator / NBA Voice Over », modèle `eleven_v4`) : il faut
   ≈ 1 574 crédits par prise, et le compte n'en avait plus que 712. Après recharge, la génération et le
   calage se relancent depuis Claude.
2. **Ta propre voix**, la plus « originale » : lis le script en marquant une petite pause (~0,5 s) entre chaque paragraphe.
3. **Voix locale gratuite** (Kokoro-82M, licence Apache-2.0) : demande l'autorisation d'installer le modèle dans l'environnement.

### Le script (traduction FR)

1. Michael Jordan a joué son dernier match à 40 ans. LeBron James en a 41… et joue encore. Alors, âge pour âge, qui a vraiment fait plus ?
2. À 18 ans, LeBron est drafté n°1, directement après le lycée. Jordan à 18 ans ? En première année de fac.
3. Cette avance est énorme : à 21 ans, LeBron a plus de 6 000 points. Jordan n'est qu'un rookie.
4. Puis Jordan explose. À 23 ans : 63 points contre les Celtics, toujours le record en playoffs.
5. Les MVP arrivent : LeBron à 24 et 25 ans. Jordan à 25 ans, MVP ET Défenseur de l'année, la même saison.
6. Premier titre ? LeBron à 27 ans, Jordan à 28. Puis Jordan en gagne trois d'affilée… et à 30 ans, il arrête pour jouer au baseball.
7. LeBron à 31 ans : mené 3–1 par une équipe à 73 victoires… et il gagne quand même.
8. Jordan revient à 32 ans, fait 72–10, puis un deuxième three-peat. Six Finales, six bagues, jamais un Game 7.
9. À 35 ans, LeBron gagne son 4e titre, avec une 3e franchise.
10. La stat cachée ? Jordan est parti deux fois… soit environ 360 matchs jamais joués.
11. Pendant ce temps, LeBron empile : à 38 ans, meilleur marqueur de l'histoire. À 39 : 40 000 points, l'or olympique et un parquet partagé avec son fils.
12. La dernière saison de Jordan, à 40 ans ? Le premier joueur de 40 ans à marquer 40 points.
13. Et LeBron à 41 ans : plus de 43 000 points… et une 24e saison, record absolu.
14. C'est donc le pic contre la longévité : 6 sur 6 en Finales… ou plus de points que n'importe qui, jamais.
15. C'est qui ton GOAT ? Commente MJ ou LeBron, avec LA stat qui clôt le débat.

## Fabriquer la vidéo

Prérequis : Python 3 + numpy, Node + Playwright (Chromium), ffmpeg.

```bash
python3 build.py episodes/mj-vs-lebron                      # preview sans voix
node engine/render.js episodes/mj-vs-lebron --stills 4.8,30  # images fixes pour vérifier un plan
```

| Fichier | Rôle |
|---|---|
| `episodes/<ep>/script.txt` | Voix off. **1 paragraphe = 1 scène** (balises `[excited]` lues par ElevenLabs, retirées des sous-titres) |
| `episodes/<ep>/episode.json` | Toutes les données : joueurs, couleurs, saisons, événements datés, analyses, verdict, question |
| `engine/timing.py` | Timing mot à mot : estimé, calé sur les pauses d'un audio, ou importé d'une transcription |
| `engine/engine.js` | Moteur d'animation (canvas) : tout est dessiné image par image, de façon déterministe |
| `engine/render.js` | Capture image par image avec Playwright, puis encodage ffmpeg. Exporte aussi `cues.json` (moments des bruitages) |
| `engine/audio.py` | Musique cinématique minimaliste (piano feutré, nappe, pulsation douce, 92 BPM, La mineur) et sound design discret, **synthétisés** ; ducking sous la voix ; normalisation -14 LUFS |
| `assets/fonts/inter/` | Inter et Inter Display (licence SIL OFL) |
| `build.py` | Enchaîne tout et produit `output/<ep>_FINAL.mp4` (ou `_PREVIEW_sans_voix.mp4`) |

### Créer un nouvel épisode

Copie `episodes/mj-vs-lebron` puis modifie :
- `script.txt` : ton texte, avec un paragraphe par moment clé ;
- `episode.json` :
  - `players` : nom, date de naissance, couleur ;
  - `seasons` : `[début, fin, valeur]`, la valeur cumulée de la courbe (points, yards, buts…), et `pointAnchors` pour les jalons exacts ;
  - `chart` : bornes d'âge et de valeur, graduations ;
  - `teams`, `breaks` (retraites ou pauses, affichées en bandes) et `whatIf` (projection en pointillés, optionnelle) ;
  - `events` : date et compteurs incrémentés (`rings` place un marqueur sur la courbe, `mvp` alimente la légende) ;
  - `ageKeys` : « quand la voix dit ce mot, le curseur est à tel âge » (`"ev:<id>+0.02"` = juste après un événement) ;
  - `insights` : « quand la voix dit ce mot, afficher ce fait », avec un surtitre, un grand chiffre ou mot (`big`) et une phrase courte ;
  - `intro`, `verdict`, `question`.

Idées d'épisodes pour le public US : **Brady vs Mahomes** (Super Bowls par âge), **Tiger vs Jack** (majeurs par âge),
**Kobe vs MJ**, **Ohtani vs Babe Ruth** (two-way), **Caitlin Clark vs Diana Taurasi**.

## Chiffres et sources (vérifiés le 30/11/2026)

- **Jordan** : 32 292 points en saison régulière (15 saisons), 6 titres et 6 Finals MVP (6–0 en Finales, aucun Game 7), 5 MVP, 10 titres de meilleur marqueur, 30,1 pts/match, 14 All-Star, 11 All-NBA, DPOY 1988, or olympique 1984 et 1992. 63 pts à Boston (20/04/1986), 43 pts à 40 ans (21/02/2003). Matchs manqués pendant ses deux premières retraites : 82 + 65 (1993–95) + 50 + 82 + 82 (1998–2001) = 361.
- **LeBron** : 43 440 points en saison régulière à la fin de 2025-26 (2025-26 : 60 matchs, 20,9 pts/match, 1 256 pts), 43 000 atteints le 22/02/2026 contre Boston. 4 titres, 4 Finals MVP (4–6 en Finales), 4 MVP, 22 All-Star d'affilée (2026), 21 All-NBA (inéligible en 2026 avec 60 matchs, règle des 65), or olympique 2008, 2012 et 2024. Il dépasse les 32 292 points de MJ le 06/03/2019. Signé aux 76ers en juillet 2026 (2 ans, 8 M$), 24e saison en 2026-27.
- Sources : [theScore (43K)](https://www.thescore.com/nba/news/3484241) · [Land of Basketball 2025-26](https://www.landofbasketball.com/nba_players_season_stats/2026/lebron_james.htm) · [Fox Sports (22e All-Star)](https://www.foxsports.com/articles/nba/lebron-james-selected-to-nba-allstar-game-for-22nd-consecutive-year-extending-record) · [Lakers Nation (All-NBA 2026)](https://lakersnation.com/lakers-star-lebron-james-ineligible-for-regular-season-awards-ending-21-year-all-nba-streak/amp) · [ESPN (76ers)](https://africa.espn.com/nba/story/_/id/49440164/lebron-chooses-76ers-sign-2-year-8-million-contract) · [NBA.com (dépasse MJ, 2019)](https://www.nba.com/lakers/news/190306-lebron-james-passes-michael-jordan-4th-all-time-scoring-list)
- La barre de points avance entre la première et la dernière date de chaque saison, calée sur des points d'ancrage réels (dépasse MJ, Kareem, 40 000, 43 000). Les âges affichés sont les âges réels à la date de l'événement.

## Publication

- **Titre** : `MJ vs LeBron: Age for Age 🐐 Who Really Did More?`
- **Description** : `Same age. Same game. Different paths. Peak or longevity — who's YOUR GOAT? 👇 #NBA #MichaelJordan #LeBronJames #GOAT #Basketball #NBAShorts`
- **Commentaire épinglé** : `MJ or LeBron? You get ONE stat to defend your pick 👇`
- Zones sûres respectées : rien d'essentiel dans les ~20 % du bas ni sur le bord droit (boutons TikTok / Reels / Shorts).
