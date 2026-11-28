# Analyse de la vidéo de référence

Fichier : `reference_video.mp4`. Analysé le 2026-11-28.

## 0. Ce qui a réellement été analysé (et comment)

| Élément | Méthode | Statut |
|---|---|---|
| Données techniques | `ffprobe` | ✅ |
| Images | 117 images (1 par seconde), 5 planches contact (`research/reference/contact_sheets/`) + 2 images en pleine résolution | ✅ examinées visuellement |
| Changements de plan | Détection de scène FFmpeg (seuil 0,06) → `research/reference/scene_cuts.txt` | ✅ 36 changements majeurs détectés |
| Voix off | Transcription locale **faster-whisper `small`**, français, horodatage mot par mot → `research/reference/transcript.txt` / `transcript_words.json` | ✅ (quelques erreurs du modèle : « lavrie » = « laverie », « client ingéré » = « client à gérer ») |
| Volume et silences | `volumedetect`, `silencedetect` | ✅ |
| Musique | Mesure du niveau dans le seul blanc de la piste (18,57 → 18,95 s) : −51 dB | ⚠️ Aucune musique audible détectée. Je ne peux pas exclure un fond très faible. |
| Timbre et ton de la voix | Déduits du débit et du texte uniquement | ⚠️ Je ne peux pas juger le timbre à l'oreille. L'analyse porte sur le débit, les pauses et l'écriture. |
| Effets sonores | Aucun bruitage distinct repéré dans l'analyse de niveau | ⚠️ Pas de détection fine des bruitages |

## 1. Fiche technique

- **Format** : 576×1024 (9:16), H.264, 30 i/s. Audio AAC stéréo 44,1 kHz.
- **Durée** : 117,4 s, soit environ 2 minutes.
- **Voix** : 416 mots en 117 s, soit **≈ 213 mots/minute**. C'est un débit très rapide. 42 phrases, **2,6 s en moyenne par phrase**.
- **Silences** : un seul blanc de plus de 0,35 s sur toute la vidéo. La voix est quasi continue.
- **Niveau** : moyenne −20 dB, crêtes à 0 dB. Voix compressée et forte (son « TikTok »).
- **Plans** : 36 changements majeurs, plus de nombreuses apparitions d'éléments dans un même plan. **Médiane de 2,8 s entre deux changements majeurs**. Il se passe quelque chose à l'écran environ **toutes les 1 à 1,5 s**.

## 2. Composition visuelle

- **Fond 100 % blanc**, sans aucun décor, horizon ni sol (sauf une petite ombre grise ovale sous les pieds).
- **Sujet petit dans le cadre.** Le personnage occupe environ 15 à 25 % de la hauteur. Il y a énormément de blanc autour.
- **Zone de contenu** : le tiers central de l'écran (à peu près entre 25 % et 70 % de la hauteur). Rien n'est collé aux bords.
- **La composition se déplace.** Le groupe d'éléments n'est pas toujours centré : il est parfois en haut à droite (5 s), en bas à gauche (16 s), en haut (48 s). Cela crée du mouvement d'un plan à l'autre sans transition.
- **Peu d'éléments** : 1 à 3 objets par plan, rarement plus. Exception volontaire : la grille de 10 laveries (97 s), qui montre la multiplication.
- **Gros plans d'objet** : l'objet seul, sans personnage, quand la phrase parle de l'objet. Exemples : machine n°4 (30 s), tuyau qui fuit (31 s).

## 3. Style du personnage (« Bob »)

- Silhouette **bâton épaissie**. Corps noir entièrement **hachuré à la main** de traits blancs diagonaux, effet marqueur ou crayon. Pas de remplissage uni.
- **Tête ronde blanche**, deux points noirs pour les yeux, pas de bouche dans la plupart des plans. Un **chapeau de paille jaune** et une **brindille dans la bouche** : ce sont ses signes distinctifs.
- **Proportions** : la tête fait environ 1/4 de la hauteur. Jambes courtes, mains en moufles.
- **Contour noir épais et irrégulier**, avec une petite ombre grise ovale au sol.
- **Expressions minimalistes**, portées par la pose plus que par le visage : poings sur les hanches (confiant), doigt levé (idée), haussement d'épaules avec points d'interrogation (ignorance), épaules tombées avec traits de stress (choc), sourcils froncés (colère), main sur le menton (réflexion), pouce levé (fierté), assis jambes croisées dans un fauteuil jaune (réussite), au lit avec une bulle de billets (revenu passif).
- **Le même personnage dans toute la vidéo**, toujours identique : chapeau, brindille et hachures sont des constantes absolues.

## 4. Objets et illustrations

- **Deux registres** :
  - **Objets « réalistes illustrés »** : machine à laver, local commercial, liasses de billets, coffre-fort, distributeur, bidon de lessive. Rendu semi-réaliste façon clipart peint, avec des ombres douces, détourés sur fond blanc.
  - **Pictogrammes plats noirs** : groupe de personnes (= clients), carré vide (= société), carré avec billet (= argent).
- **Les objets s'ajoutent au personnage pour raconter** : un billet en main, puis une machine à côté, puis trois machines, puis un local, puis les machines dans le local. La scène se construit par **accumulation**.
- **Les métaphores sont prises au pied de la lettre** : « blanchir » = billets près d'une machine à laver, « tour de billets » = 3 000 000 $ empilés plus haut que le personnage, « l'argent rentre même quand il dort » = lit et bulle de rêve remplie de billets.
- **Personnages secondaires** : un plombier en salopette bleue, au même style que Bob. Il entre, puis repart.

## 5. Textes à l'écran

- **Police** : sans-serif géométrique (type Montserrat, Gilroy ou Proxima), graisse semi-grasse. Majuscules uniquement sur les noms (« LOCAL »).
- **Trois usages** :
  1. **Chiffres-clés** en **vert** (gain : `$20.000`, `+ $10.000`, `$600.000/an`) ou en **rouge** (perte : `- $4.000`). Grands, au-dessus du sujet.
  2. **Marqueurs temporels** en noir, centrés, seuls à l'écran : « 3 ans plus tard », « au début », « le premier mois », « 6 mois plus tard » (avec une icône calendrier), « maintenant ». Ils **réinitialisent l'attention** et découpent l'histoire en chapitres.
  3. **Phrases-clés écrites mot par mot**, synchronisées avec la voix : « toutes / les dépenses liées au / business, se déduisent / des bénéfices ». Elles servent aux phrases abstraites, quand on n'a rien de concret à dessiner.
- **Étiquettes** au-dessus des cadres : « Société », « Gouvernement », « Business #1 », « Business #2 ».
- **Aucun sous-titre complet** dans la référence. Le texte à l'écran est **sélectif**. ⇒ Pour OG GANG, nous ajoutons des sous-titres lisibles (demande explicite), placés **sous** la zone d'illustration pour ne pas entrer en concurrence avec les chiffres-clés.

## 6. Flèches, chiffres, symboles

- **Grosse flèche rouge épaisse** qui pointe la machine n°4 (29 s) : désigner l'élément dont on parle.
- **Petite flèche rose vers le bas** entre le personnage et la « Société » (40 s) : transfert ou mise dans une structure.
- **Emoji** utilisés avec parcimonie : 💯 au-dessus de la tête (« marge de 100 % »), calendrier « July 17 ».
- **Signes d'émotion façon manga** : points d'interrogation orange, traits de choc au-dessus de la tête, étincelles jaunes autour de l'argent.

## 7. Apparitions, mouvements, transitions

- **Apparition sèche** (cut) ou **petit « pop »** de l'élément. Pas de fondu long.
- **Glissements courts** : le personnage glisse hors du cadre (57 s), l'argent glisse vers le gouvernement.
- **Fondu enchaîné rapide** pour la réduction d'échelle (39-40 s) : Bob et son local deviennent petits et pâles, puis le cadre « Société » apparaît.
- **Zoom ou recadrage** léger entre deux plans du même sujet (le personnage change de taille entre 4 s et 5 s pour faire de la place à la pile de billets).
- **Pas de transitions décoratives** : ni balayage, ni glitch, ni rotation. Le **cut** est la transition par défaut.
- **Animation des personnages** : quasi nulle. On change d'**image-pose** à chaque phrase (pose A puis pose B), comme un diaporama rapide. C'est ce qui rend le format **produisible avec des images fixes**.

## 8. Structure narrative

| Temps | Étape | Contenu |
|---|---|---|
| 0–8,6 s | **Hook en 3 temps** | Mise de départ (20 000 $) → résultat absurde (3 M$) → paradoxe (« il n'a jamais lavé un seul vêtement ») |
| 8,9–24,9 s | **Mise en place** | Motivation du héros, choix du business, premières actions |
| 25–36,9 s | **Problème** | Catastrophe (panne, inondation, facture de 4 000 $), émotion (« Bob est furieux ») |
| 37–60 s | **Mécanisme n°1** | Explication pédagogique (déduction des charges) avec un **exemple chiffré** 10 000 − 4 000 = 6 000 |
| 60–76 s | **Mécanisme n°2** | Astuce (distributeur, produits non périssables, marge de 100 %) |
| 76–97,5 s | **Escalade** | Réinvestissement → 2e, 3e, 10e laverie |
| 97,9–110 s | **Résultat** | 50 000 $/mois, 600 000 $/an, zéro employé |
| 110–117 s | **Chute** | Punchline en deux phrases : « Le FISC appelle ça un revenu passif. Bob appelle ça une bonne journée. » |

- **Héros récurrent nommé**, avec une phrase de caractérisation à chaque étape : « Bob ne panique pas », « Bob est malin », « Bob est ingénieux ».
- **Un chiffre par étape**, toujours affiché à l'écran.
- **Pas d'appel à l'action**, pas de « abonne-toi ». La fin est une **blague qui conclut**.

## 9. Voix off et lien voix/image

- **Une phrase = une image.** Chaque phrase déclenche un changement visuel. Les phrases longues sont découpées en 2 ou 3 changements (mot-clé → image).
- **Le mot affiché est le mot prononcé** : les chiffres apparaissent quand on les entend, à ±0,2 s près.
- **La phrase abstraite devient du texte, la phrase concrète devient une image.** « Toutes les dépenses liées au business se déduisent des bénéfices » est écrite à l'écran. « Un tuyau explose » est dessinée.
- **Phrases courtes au présent** (« Bob décide », « Bob reçoit »), sujet-verbe-complément, sans subordonnées complexes.
- **Connecteurs de relance** : « Mais », « Alors », « Donc », « Concrètement », « Car ». Ils annoncent qu'on avance.

## 10. Relances d'attention (repérées)

| t | Relance |
|---|---|
| 3,1 s | Saut temporel + chiffre énorme |
| 6,1 s | Paradoxe |
| 25,5 s | « C'est la catastrophe » : le problème arrive |
| 37,2 s | « Mais Bob ne panique pas » : retournement |
| 44,5 s | « Concrètement » : passage au concret chiffré |
| 64,4 s | « Bob est malin » : nouvelle astuce |
| 75,9 s | « 6 mois plus tard » : saut temporel |
| 86,1 s | « Bob est ingénieux » : caractérisation |
| 92,9 s | Escalade rapide (3e, puis 10e) |
| 97,9 s | « Maintenant » + gros chiffre |
| 113,4 s | Punchline finale |

Environ **une relance toutes les 10 s**, avec un **saut temporel ou un retournement** toutes les 20 à 25 s.

## 11. Règles réutilisées pour OG GANG

Ces règles sont reprises dans `CLAUDE.md` et `visual_style/`. On reproduit la **mécanique** de la référence, pas son sujet.

1. **Fond blanc pur, aucun décor.** Seulement une ombre ovale grise au sol.
2. **Personnages petits** (20 à 35 % de la hauteur du cadre 9:16), avec beaucoup de blanc autour.
3. **Une phrase = un changement visuel.** Viser un changement toutes les 1,5 à 3 s, jamais plus de 4 s sans rien de nouveau.
4. **Construction par accumulation** : on part du personnage seul et on ajoute les objets un par un.
5. **Métaphore littérale** : l'expression du texte est dessinée au premier degré.
6. **Chiffres-clés** grands, en vert (gain) ou en rouge (perte), placés au-dessus du sujet et apparaissant sur le mot prononcé.
7. **Phrase abstraite = texte écrit mot par mot**, en noir, au centre.
8. **Marqueurs temporels plein écran** (« 3 mois plus tard ») pour découper en chapitres.
9. **Pictogrammes plats** pour les concepts (groupe = foule, carré = structure).
10. **Le personnage change de pose à chaque phrase.** Les poses sont générées comme des images distinctes.
11. **Hook en 3 temps** : situation → résultat inattendu → paradoxe.
12. **Héros caractérisé** : « Oggy ne panique pas », « Joey est malin ».
13. **Une relance toutes les 8 à 12 s**, avec un retournement au milieu.
14. **Chute en deux phrases parallèles** (« X appelle ça… Y appelle ça… ») ou question finale naturelle. Pas d'appel à s'abonner.
15. **Cut par défaut**, pop pour les apparitions, glissés courts. Pas d'effets gratuits.
16. **Voix rapide et continue.** La référence est à ~210 mots/min. Pour une voix humaine naturelle, on vise **170 à 190 mots/min**, soit **200 à 280 mots pour 70 à 90 s**.

## 12. Différences volontaires avec la référence

- **Personnages** : Oggy et les Cafards au lieu d'un bonhomme générique. Le **casting à plusieurs** permet des conflits (arnaqueur ou victime, complices), que la référence n'avait pas.
- **Sous-titres complets** ajoutés (lisibilité sans le son), placés dans la zone de sécurité, sous l'illustration.
- **Débit légèrement plus lent** que la référence, adapté à une voix enregistrée par toi.
- **Faits vérifiés et sourcés** dans `01_topic_research.md`. La référence est une histoire illustrative, nous signalons ce qui est réel et ce qui est mis en scène.
