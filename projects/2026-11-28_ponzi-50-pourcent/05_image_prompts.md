# 05 — Prompts d'images ChatGPT : Ponzi : 50 % en 45 jours

**26 images** en **5 groupes**. Les images vont dans `generated_images/2026-11-28_ponzi-50-pourcent/` avec **exactement** le nom indiqué (`IMG01.png`, …).

## Mode d'emploi (à lire une fois)

1. **Commence par `06_character_reference_prompts.md`** : génère les planches de référence de Joey, Oggy, Dee Dee, Marky et garde-les.
2. **Une conversation ChatGPT par groupe.** Ouvre une nouvelle conversation, colle le **message d'ouverture** ci-dessous, joins les planches de référence des personnages du groupe, puis envoie les prompts du groupe **un par un** (un message = une image).
3. **Ne demande jamais plusieurs images dans un seul message** : les scènes se mélangeraient. Si une image dérive (couleur, proportions), réponds : *« Recommence en respectant exactement la planche de référence de X. »*
4. Format : choisis **portrait 2:3 (1024×1536)** si ChatGPT le propose.
5. Si ChatGPT refuse un nom de personnage, retire simplement la ligne de nom en tête du bloc personnage : la description visuelle suffit.
6. Après génération : `python3 tools/prep_image.py generated_images/2026-11-28_ponzi-50-pourcent/*.png --outdir projects/2026-11-28_ponzi-50-pourcent/layers` (détourage automatique).

### Message d'ouverture (à coller au début de chaque conversation)

```
We are producing a series of illustrations for a vertical educational cartoon. I will send you several image requests one after the other. For EVERY image: follow the STYLE, the CHARACTER descriptions and the DO NOT ADD list exactly, keep each character identical to the reference sheet I give you (same colours, same proportions, same face), generate exactly ONE image per request, never merge two requests into one image, and never add text. Answer each request with the image only.
```

## Vue d'ensemble

| Groupe | Images | Génération | Scènes couvertes |
|---|---|---|---|
| G01 — INTRODUCTION — L'offre impossible | IMG01, IMG02, IMG03, IMG04, IMG05, IMG06, IMG07 | Séparément : 1 conversation pour le groupe, 1 message = 1 image (IMG01 → IMG07, dans l'ordre). | 1, 2, 3, 5, 6, 7, 10 |
| G02 — LE MÉCANISME — Qui paie qui | IMG08, IMG09, IMG10, IMG11, IMG12, IMG13, IMG14 | Séparément : 1 conversation, 1 message = 1 image. IMG08 et IMG13 (pictogramme et billet seul) peuvent être faits à la suite des autres dans la même conversation, toujours un message par image. | 7, 8, 9, 10, 11, 12, 13, 14, 15, 17 |
| G03 — LA PYRAMIDE ET L'EFFONDREMENT | IMG15, IMG16, IMG17, IMG18 | Séparément : 1 conversation, 1 message = 1 image (IMG15 → IMG18). | 13, 14, 15, 16, 18, 19, 20, 30 |
| G04 — HISTOIRE VRAIE — Boston, 1920 | IMG19, IMG20, IMG21, IMG22, IMG23, IMG24 | Séparément : 1 conversation, 1 message = 1 image (IMG19 → IMG24). | 22, 23, 24, 25, 26, 27, 28, 29 |
| G05 — CONCLUSION — La question à se poser | IMG25, IMG26 | Séparément : 1 conversation, 1 message = 1 image (IMG25, IMG26). Les deux regardent le spectateur (vue de face). | 31, 32 |

---

## G01 — INTRODUCTION — L'offre impossible

**Génération :** Séparément : 1 conversation pour le groupe, 1 message = 1 image (IMG01 → IMG07, dans l'ordre).

**Personnages de référence à joindre :** Oggy, Joey

**Continuité :** Joey (vendeur rusé, à GAUCHE au montage, tourné vers la droite) fait face à Oggy (à DROITE, tourné vers la gauche). Chaque image ne contient qu'UN personnage : ils sont réunis au montage. Les billets sont toujours les mêmes : billets génériques verts.

**À conserver d'une image à l'autre :**
- Couleurs et proportions exactes des planches de référence
- Billets : même billet générique vert, sans chiffres ni texte
- Fond blanc, ombre grise ovale au sol
- Joey toujours orienté vers la droite, Oggy vers la gauche (sauf indication)

**Ce qui change entre les images :**
- La pose et l'expression d'une image à l'autre
- La quantité de billets : 1 billet (IMG03) → liasse (IMG05) → éventail (IMG06)

### IMG01 — Joey fait son offre (vendeur)

*Scène(s) 1, 2 — usage au montage : Calque gauche des scènes 1–2 ; entrée glissée depuis la gauche, respiration.*

```
IMAGE IMG01 — Joey making a sales pitch

STYLE — Clean 2D explainer doodle illustration, like a hand-drawn whiteboard explainer. Pure white background (#FFFFFF) filling the whole canvas: no scenery, no floor line, no horizon, no frame, no vignette, no paper texture. Thick black hand-drawn outlines (marker style, slightly irregular, about 8-10 px at 1024 px width). Flat solid colours with light hand-drawn diagonal hatching strokes for shading; no gradients, no 3D render, no glossy highlights. Characters are drawn in this doodle style; props and objects are drawn as polished semi-realistic clipart with soft painted shading and the same black outline, isolated on white. A soft light-grey oval cast shadow under each character's feet and under objects standing on the ground. Lots of empty white space around the subject. Vertical 2:3 canvas (1024x1536) that will be placed in a 9:16 video.

JOEY (cartoon cockroach, the leader, the smallest of the three cockroaches, about half of Oggy's height) — Stands upright on two thin legs, two thin arms ending in small rounded cartoon hands. Head: purple (#8E4FB8), a wide rounded oval, slightly oversized for his body, with two very long thin black antennae rising from the top and curving outward. Eyes: two big round white eyes with black pupils under thick, low, scheming purple eyebrows. Mouth: wide mischievous closed-mouth grin. Body: an upright oval with a bright pink belly (#F0559A) crossed by 5-6 thin horizontal segment lines; on his back a dark magenta-maroon cockroach shell (#8E2350) made of two wing halves split by a vertical centre line, visible at the sides of the body from the front. Arms, legs and oval feet are purple like the head. No clothes unless the scene specifies a prop. Black outline all around.

SCENE —
- Composition: Joey alone, full body, three-quarter view facing RIGHT, standing in the centre of the canvas, occupying about 40% of the canvas height.
- Pose: Weight on his back leg, leaning slightly forward. Left hand on his hip. Right arm extended forward and to the right, palm open and facing up, as if presenting an amazing offer to someone off-frame on the right. Antennae curved up energetically.
- Expression: Fake friendly salesman face: very wide toothy smile, eyebrows raised high, eyes wide open and shiny, one small sparkle on his teeth.
- Action: Pitching an irresistible deal to someone on his right.
- Objects: None.
- Placement: Feet at about 75% of the canvas height. Upper 25% of the canvas completely empty.
- Details: Three small motion lines near the extended hand to suggest enthusiasm.

LAYOUT — Keep every element fully inside the canvas with at least 8% white margin on all sides. Elements must not overlap unless the scene requires contact (holding, touching). Leave the upper 25% of the canvas empty (numbers and text will be added in editing).

DO NOT ADD — no text, no letters, no numbers, no captions, no speech bubbles with words, no logos, no watermark, no signature, no background scenery, no ground plane, no coloured background, no borders, no extra characters, no humans, no human clothing on the characters unless explicitly requested below, no realistic fur, no 3D/CGI look, no photo, no blur, no drop shadow other than the grey oval under the feet, no duplicated limbs, no characters cropped by the image edge. Also: no table, no papers, no money in this image, no second character, no hat.
```

### IMG02 — Oggy écoute, intrigué

*Scène(s) 1, 2 — usage au montage : Calque droit des scènes 1–2 ; pop sur « à Oggy ».*

```
IMAGE IMG02 — Oggy listening, intrigued

STYLE — Clean 2D explainer doodle illustration, like a hand-drawn whiteboard explainer. Pure white background (#FFFFFF) filling the whole canvas: no scenery, no floor line, no horizon, no frame, no vignette, no paper texture. Thick black hand-drawn outlines (marker style, slightly irregular, about 8-10 px at 1024 px width). Flat solid colours with light hand-drawn diagonal hatching strokes for shading; no gradients, no 3D render, no glossy highlights. Characters are drawn in this doodle style; props and objects are drawn as polished semi-realistic clipart with soft painted shading and the same black outline, isolated on white. A soft light-grey oval cast shadow under each character's feet and under objects standing on the ground. Lots of empty white space around the subject. Vertical 2:3 canvas (1024x1536) that will be placed in a 9:16 video.

OGGY (anthropomorphic cartoon cat, main character) — Chubby pear-shaped body standing upright on two short legs. Medium blue fur (#4F9BD9) everywhere, flat colour, with a pale near-white light-blue belly patch (#DCEEFB): a large oval from the chest down to the crotch. Head: big and round, slightly wider than tall, about one third of his total height, joined to the body by a very short neck; two pointed triangular blue ears on top of the head, set wide apart. Eyes: two large round white eyes set very close together (almost touching) at the top of the face, each with a small round black pupil. Nose: a round red ball nose (#E0302B) in the centre of the face, under the eyes. Mouth: a wide curved mouth line under the nose that reaches the sides of the face. Short plump arms ending in round blue cartoon hands with four fingers. Large rounded feet. A long thin blue tail with a slight curve. No clothes, no accessories, no whiskers. Black outline all around.

SCENE —
- Composition: Oggy alone, full body, three-quarter view facing LEFT, centred, occupying about 55% of the canvas height.
- Pose: Standing, upper body leaning slightly toward the left as if listening closely. Right hand raised to his chin, index finger touching it. Left arm hanging relaxed. Tail curled behind him.
- Expression: Intrigued and tempted: eyes wide, pupils looking left, eyebrows raised, small open-mouthed 'ooh' shape.
- Action: Listening to an offer coming from the left.
- Objects: None.
- Placement: Feet at about 75% of the canvas height. Upper 25% empty.
- Details: Two tiny curved curiosity lines above his head.

LAYOUT — Keep every element fully inside the canvas with at least 8% white margin on all sides. Elements must not overlap unless the scene requires contact (holding, touching). Leave the upper 25% of the canvas empty (numbers and text will be added in editing).

DO NOT ADD — no text, no letters, no numbers, no captions, no speech bubbles with words, no logos, no watermark, no signature, no background scenery, no ground plane, no coloured background, no borders, no extra characters, no humans, no human clothing on the characters unless explicitly requested below, no realistic fur, no 3D/CGI look, no photo, no blur, no drop shadow other than the grey oval under the feet, no duplicated limbs, no characters cropped by the image edge. Also: no question marks, no money, no second character.
```

### IMG03 — Oggy hésite et tend un billet

*Scène(s) 3 — usage au montage : Calque gauche scène 3 ; balancement léger (hésitation).*

```
IMAGE IMG03 — Oggy hesitantly handing over one banknote

STYLE — Clean 2D explainer doodle illustration, like a hand-drawn whiteboard explainer. Pure white background (#FFFFFF) filling the whole canvas: no scenery, no floor line, no horizon, no frame, no vignette, no paper texture. Thick black hand-drawn outlines (marker style, slightly irregular, about 8-10 px at 1024 px width). Flat solid colours with light hand-drawn diagonal hatching strokes for shading; no gradients, no 3D render, no glossy highlights. Characters are drawn in this doodle style; props and objects are drawn as polished semi-realistic clipart with soft painted shading and the same black outline, isolated on white. A soft light-grey oval cast shadow under each character's feet and under objects standing on the ground. Lots of empty white space around the subject. Vertical 2:3 canvas (1024x1536) that will be placed in a 9:16 video.

OGGY (anthropomorphic cartoon cat, main character) — Chubby pear-shaped body standing upright on two short legs. Medium blue fur (#4F9BD9) everywhere, flat colour, with a pale near-white light-blue belly patch (#DCEEFB): a large oval from the chest down to the crotch. Head: big and round, slightly wider than tall, about one third of his total height, joined to the body by a very short neck; two pointed triangular blue ears on top of the head, set wide apart. Eyes: two large round white eyes set very close together (almost touching) at the top of the face, each with a small round black pupil. Nose: a round red ball nose (#E0302B) in the centre of the face, under the eyes. Mouth: a wide curved mouth line under the nose that reaches the sides of the face. Short plump arms ending in round blue cartoon hands with four fingers. Large rounded feet. A long thin blue tail with a slight curve. No clothes, no accessories, no whiskers. Black outline all around.

SCENE —
- Composition: Oggy alone, full body, three-quarter view facing RIGHT, centred, about 55% of the canvas height.
- Pose: Body slightly pulled back (hesitating), but his right arm is stretched forward to the right, holding ONE banknote between thumb and finger at arm's length. Left hand clutching his own belly nervously. Feet together.
- Expression: Hesitant and nervous: eyebrows raised in the middle, wobbly uncertain smile, one big sweat drop on his forehead, eyes looking at the banknote.
- Action: Reluctantly giving his money.
- Objects: ONE generic green paper banknote (rectangular, simple ornamental border and a plain oval in the centre, NO numbers, NO text, NO currency sign), held at the tip of his right hand.
- Placement: Feet at about 75% of the canvas height. The banknote is on the right side, at chest height, fully visible.

LAYOUT — Keep every element fully inside the canvas with at least 8% white margin on all sides. Elements must not overlap unless the scene requires contact (holding, touching). Leave the upper 25% of the canvas empty (numbers and text will be added in editing).

DO NOT ADD — no text, no letters, no numbers, no captions, no speech bubbles with words, no logos, no watermark, no signature, no background scenery, no ground plane, no coloured background, no borders, no extra characters, no humans, no human clothing on the characters unless explicitly requested below, no realistic fur, no 3D/CGI look, no photo, no blur, no drop shadow other than the grey oval under the feet, no duplicated limbs, no characters cropped by the image edge. Also: no wallet, no coins, no second banknote, no second character.
```

### IMG04 — Joey reçoit, main ouverte

*Scène(s) 3 — usage au montage : Calque droit scène 3 ; entrée glissée depuis la droite.*

```
IMAGE IMG04 — Joey receiving with an open palm

STYLE — Clean 2D explainer doodle illustration, like a hand-drawn whiteboard explainer. Pure white background (#FFFFFF) filling the whole canvas: no scenery, no floor line, no horizon, no frame, no vignette, no paper texture. Thick black hand-drawn outlines (marker style, slightly irregular, about 8-10 px at 1024 px width). Flat solid colours with light hand-drawn diagonal hatching strokes for shading; no gradients, no 3D render, no glossy highlights. Characters are drawn in this doodle style; props and objects are drawn as polished semi-realistic clipart with soft painted shading and the same black outline, isolated on white. A soft light-grey oval cast shadow under each character's feet and under objects standing on the ground. Lots of empty white space around the subject. Vertical 2:3 canvas (1024x1536) that will be placed in a 9:16 video.

JOEY (cartoon cockroach, the leader, the smallest of the three cockroaches, about half of Oggy's height) — Stands upright on two thin legs, two thin arms ending in small rounded cartoon hands. Head: purple (#8E4FB8), a wide rounded oval, slightly oversized for his body, with two very long thin black antennae rising from the top and curving outward. Eyes: two big round white eyes with black pupils under thick, low, scheming purple eyebrows. Mouth: wide mischievous closed-mouth grin. Body: an upright oval with a bright pink belly (#F0559A) crossed by 5-6 thin horizontal segment lines; on his back a dark magenta-maroon cockroach shell (#8E2350) made of two wing halves split by a vertical centre line, visible at the sides of the body from the front. Arms, legs and oval feet are purple like the head. No clothes unless the scene specifies a prop. Black outline all around.

SCENE —
- Composition: Joey alone, full body, three-quarter view facing LEFT, centred, about 40% of the canvas height.
- Pose: Standing, both arms extended forward to the LEFT, palms open and cupped upward, ready to receive something. Antennae leaning forward.
- Expression: Greedy innocent face: big sweet smile, eyes half-closed with satisfaction, eyebrows raised innocently.
- Action: Waiting to receive money from someone on the left.
- Objects: None (hands empty).
- Placement: Feet at about 75% of the canvas height. Upper 25% empty.

LAYOUT — Keep every element fully inside the canvas with at least 8% white margin on all sides. Elements must not overlap unless the scene requires contact (holding, touching). Leave the upper 25% of the canvas empty (numbers and text will be added in editing).

DO NOT ADD — no text, no letters, no numbers, no captions, no speech bubbles with words, no logos, no watermark, no signature, no background scenery, no ground plane, no coloured background, no borders, no extra characters, no humans, no human clothing on the characters unless explicitly requested below, no realistic fur, no 3D/CGI look, no photo, no blur, no drop shadow other than the grey oval under the feet, no duplicated limbs, no characters cropped by the image edge. Also: no money in his hands, no second character.
```

### IMG05 — Joey rend une liasse de billets

*Scène(s) 5, 10 — usage au montage : Scène 5 (à gauche) ; réutilisée scène 10 au centre (Joey intermédiaire du flux d'argent).*

```
IMAGE IMG05 — Joey handing back a stack of banknotes

STYLE — Clean 2D explainer doodle illustration, like a hand-drawn whiteboard explainer. Pure white background (#FFFFFF) filling the whole canvas: no scenery, no floor line, no horizon, no frame, no vignette, no paper texture. Thick black hand-drawn outlines (marker style, slightly irregular, about 8-10 px at 1024 px width). Flat solid colours with light hand-drawn diagonal hatching strokes for shading; no gradients, no 3D render, no glossy highlights. Characters are drawn in this doodle style; props and objects are drawn as polished semi-realistic clipart with soft painted shading and the same black outline, isolated on white. A soft light-grey oval cast shadow under each character's feet and under objects standing on the ground. Lots of empty white space around the subject. Vertical 2:3 canvas (1024x1536) that will be placed in a 9:16 video.

JOEY (cartoon cockroach, the leader, the smallest of the three cockroaches, about half of Oggy's height) — Stands upright on two thin legs, two thin arms ending in small rounded cartoon hands. Head: purple (#8E4FB8), a wide rounded oval, slightly oversized for his body, with two very long thin black antennae rising from the top and curving outward. Eyes: two big round white eyes with black pupils under thick, low, scheming purple eyebrows. Mouth: wide mischievous closed-mouth grin. Body: an upright oval with a bright pink belly (#F0559A) crossed by 5-6 thin horizontal segment lines; on his back a dark magenta-maroon cockroach shell (#8E2350) made of two wing halves split by a vertical centre line, visible at the sides of the body from the front. Arms, legs and oval feet are purple like the head. No clothes unless the scene specifies a prop. Black outline all around.

SCENE —
- Composition: Joey alone, full body, three-quarter view facing RIGHT, centred, about 40% of the canvas height.
- Pose: Standing proudly, chest out. Right arm stretched forward to the right holding a small stack of banknotes. Left hand making a confident thumbs up near his chest.
- Expression: Proud and generous-looking: wide confident grin, eyebrows up, one eye winking.
- Action: Paying back an investor generously.
- Objects: A small neat stack of about six generic green paper banknotes (same design: ornamental border, plain oval centre, NO numbers, NO text, NO currency sign), held in his right hand.
- Placement: Feet at about 75% of the canvas height. Banknotes on the right at chest height.
- Details: Two small yellow sparkles near the banknotes.

LAYOUT — Keep every element fully inside the canvas with at least 8% white margin on all sides. Elements must not overlap unless the scene requires contact (holding, touching). Leave the upper 25% of the canvas empty (numbers and text will be added in editing).

DO NOT ADD — no text, no letters, no numbers, no captions, no speech bubbles with words, no logos, no watermark, no signature, no background scenery, no ground plane, no coloured background, no borders, no extra characters, no humans, no human clothing on the characters unless explicitly requested below, no realistic fur, no 3D/CGI look, no photo, no blur, no drop shadow other than the grey oval under the feet, no duplicated limbs, no characters cropped by the image edge. Also: no sack, no coins, no second character.
```

### IMG06 — Oggy émerveillé avec ses billets

*Scène(s) 5, 6, 10 — usage au montage : Scènes 5–6 (saut de joie) ; scène 10 à gauche (Oggy reçoit l'argent des nouveaux).*

```
IMAGE IMG06 — Oggy amazed holding a fan of banknotes

STYLE — Clean 2D explainer doodle illustration, like a hand-drawn whiteboard explainer. Pure white background (#FFFFFF) filling the whole canvas: no scenery, no floor line, no horizon, no frame, no vignette, no paper texture. Thick black hand-drawn outlines (marker style, slightly irregular, about 8-10 px at 1024 px width). Flat solid colours with light hand-drawn diagonal hatching strokes for shading; no gradients, no 3D render, no glossy highlights. Characters are drawn in this doodle style; props and objects are drawn as polished semi-realistic clipart with soft painted shading and the same black outline, isolated on white. A soft light-grey oval cast shadow under each character's feet and under objects standing on the ground. Lots of empty white space around the subject. Vertical 2:3 canvas (1024x1536) that will be placed in a 9:16 video.

OGGY (anthropomorphic cartoon cat, main character) — Chubby pear-shaped body standing upright on two short legs. Medium blue fur (#4F9BD9) everywhere, flat colour, with a pale near-white light-blue belly patch (#DCEEFB): a large oval from the chest down to the crotch. Head: big and round, slightly wider than tall, about one third of his total height, joined to the body by a very short neck; two pointed triangular blue ears on top of the head, set wide apart. Eyes: two large round white eyes set very close together (almost touching) at the top of the face, each with a small round black pupil. Nose: a round red ball nose (#E0302B) in the centre of the face, under the eyes. Mouth: a wide curved mouth line under the nose that reaches the sides of the face. Short plump arms ending in round blue cartoon hands with four fingers. Large rounded feet. A long thin blue tail with a slight curve. No clothes, no accessories, no whiskers. Black outline all around.

SCENE —
- Composition: Oggy alone, full body, FRONT view, centred, about 55% of the canvas height.
- Pose: Standing, both arms raised in front of his face, holding a fan of banknotes in both hands, elbows out. Knees slightly bent with excitement. Tail up.
- Expression: Amazed: eyes very wide and shining, mouth wide open in a big O, cheeks slightly flushed.
- Action: Discovering that he really got his money back plus profit.
- Objects: A fan of about seven generic green paper banknotes (same design: ornamental border, plain oval centre, NO numbers, NO text, NO currency sign).
- Placement: Feet at about 75% of the canvas height. Upper 25% empty.
- Details: Four small yellow sparkles around the banknotes.

LAYOUT — Keep every element fully inside the canvas with at least 8% white margin on all sides. Elements must not overlap unless the scene requires contact (holding, touching). Leave the upper 25% of the canvas empty (numbers and text will be added in editing).

DO NOT ADD — no text, no letters, no numbers, no captions, no speech bubbles with words, no logos, no watermark, no signature, no background scenery, no ground plane, no coloured background, no borders, no extra characters, no humans, no human clothing on the characters unless explicitly requested below, no realistic fur, no 3D/CGI look, no photo, no blur, no drop shadow other than the grey oval under the feet, no duplicated limbs, no characters cropped by the image edge. Also: no coins, no wallet, no second character.
```

### IMG07 — Oggy en parle à tout le monde

*Scène(s) 7 — usage au montage : Scène 7, à gauche ; des pictogrammes « voisins » apparaissent à droite.*

```
IMAGE IMG07 — Oggy enthusiastically telling everyone

STYLE — Clean 2D explainer doodle illustration, like a hand-drawn whiteboard explainer. Pure white background (#FFFFFF) filling the whole canvas: no scenery, no floor line, no horizon, no frame, no vignette, no paper texture. Thick black hand-drawn outlines (marker style, slightly irregular, about 8-10 px at 1024 px width). Flat solid colours with light hand-drawn diagonal hatching strokes for shading; no gradients, no 3D render, no glossy highlights. Characters are drawn in this doodle style; props and objects are drawn as polished semi-realistic clipart with soft painted shading and the same black outline, isolated on white. A soft light-grey oval cast shadow under each character's feet and under objects standing on the ground. Lots of empty white space around the subject. Vertical 2:3 canvas (1024x1536) that will be placed in a 9:16 video.

OGGY (anthropomorphic cartoon cat, main character) — Chubby pear-shaped body standing upright on two short legs. Medium blue fur (#4F9BD9) everywhere, flat colour, with a pale near-white light-blue belly patch (#DCEEFB): a large oval from the chest down to the crotch. Head: big and round, slightly wider than tall, about one third of his total height, joined to the body by a very short neck; two pointed triangular blue ears on top of the head, set wide apart. Eyes: two large round white eyes set very close together (almost touching) at the top of the face, each with a small round black pupil. Nose: a round red ball nose (#E0302B) in the centre of the face, under the eyes. Mouth: a wide curved mouth line under the nose that reaches the sides of the face. Short plump arms ending in round blue cartoon hands with four fingers. Large rounded feet. A long thin blue tail with a slight curve. No clothes, no accessories, no whiskers. Black outline all around.

SCENE —
- Composition: Oggy alone, full body, three-quarter view facing RIGHT, centred, about 55% of the canvas height.
- Pose: Standing, leaning forward to the right. Left hand cupped beside his mouth like a megaphone. Right arm stretched to the right with index finger pointing, inviting people. One foot lifted as if bouncing.
- Expression: Overjoyed and excited: huge open smile, eyes closed in happy crescents, eyebrows up.
- Action: Shouting the good news to his neighbours on the right.
- Objects: None.
- Placement: Feet at about 75% of the canvas height. Right third of the canvas left empty (pictograms will be added there in editing).
- Details: Three small curved sound lines coming out of his mouth toward the right.

LAYOUT — Keep every element fully inside the canvas with at least 8% white margin on all sides. Elements must not overlap unless the scene requires contact (holding, touching). Leave the upper 25% of the canvas empty (numbers and text will be added in editing).

DO NOT ADD — no text, no letters, no numbers, no captions, no speech bubbles with words, no logos, no watermark, no signature, no background scenery, no ground plane, no coloured background, no borders, no extra characters, no humans, no human clothing on the characters unless explicitly requested below, no realistic fur, no 3D/CGI look, no photo, no blur, no drop shadow other than the grey oval under the feet, no duplicated limbs, no characters cropped by the image edge. Also: no megaphone, no speech bubble, no people, no second character.
```

---

## G02 — LE MÉCANISME — Qui paie qui

**Génération :** Séparément : 1 conversation, 1 message = 1 image. IMG08 et IMG13 (pictogramme et billet seul) peuvent être faits à la suite des autres dans la même conversation, toujours un message par image.

**Personnages de référence à joindre :** Joey, Dee Dee

**Continuité :** Joey est le guichetier de l'arnaque. Dee Dee joue « un nouveau client » qui apporte son argent. Le pictogramme IMG08 représente toute personne anonyme (voisin, client) et sera dupliqué des dizaines de fois au montage : il doit être simple, plat et noir.

**À conserver d'une image à l'autre :**
- Même billet générique vert que G01
- Même stand en bois pour Joey (IMG09) si regénéré
- Pictogramme : silhouette noire plate unique

**Ce qui change entre les images :**
- Joey : vendeur au stand → hausse les épaules (IMG10)
- Apparition de Dee Dee (IMG12)

### IMG08 — Pictogramme « personne » (client anonyme)

*Scène(s) 7, 8, 11, 13, 14, 15 — usage au montage : Dupliqué en file d'attente, en rangées de pyramide, « premiers / suivants ».*

```
IMAGE IMG08 — Flat black person pictogram

STYLE — Clean 2D explainer doodle illustration, like a hand-drawn whiteboard explainer. Pure white background (#FFFFFF) filling the whole canvas: no scenery, no floor line, no horizon, no frame, no vignette, no paper texture. Thick black hand-drawn outlines (marker style, slightly irregular, about 8-10 px at 1024 px width). Flat solid colours with light hand-drawn diagonal hatching strokes for shading; no gradients, no 3D render, no glossy highlights. Characters are drawn in this doodle style; props and objects are drawn as polished semi-realistic clipart with soft painted shading and the same black outline, isolated on white. A soft light-grey oval cast shadow under each character's feet and under objects standing on the ground. Lots of empty white space around the subject. Vertical 2:3 canvas (1024x1536) that will be placed in a 9:16 video.

SCENE —
- Composition: ONE single flat pictogram of a generic person, centred, occupying about 50% of the canvas height.
- Pose: Standing straight, front view, arms slightly away from the body.
- Expression: No face at all.
- Action: None.
- Objects: The pictogram itself: a solid black (#111111) round head and a rounded trapezoid body with simple arms and legs, like a universal 'user' icon. Flat solid fill, no hatching, no outline variation, no shading, no shadow.
- Placement: Centred with large white margins.
- Details: Must look like a clean vector icon, NOT a cartoon character.

LAYOUT — Keep the pictogram fully inside the canvas with at least 20% white margin on all sides. No other element.

DO NOT ADD — no text, no letters, no numbers, no captions, no speech bubbles with words, no logos, no watermark, no signature, no background scenery, no ground plane, no coloured background, no borders, no extra characters, no humans, no human clothing on the characters unless explicitly requested below, no realistic fur, no 3D/CGI look, no photo, no blur, no drop shadow other than the grey oval under the feet, no duplicated limbs, no characters cropped by the image edge. Also: no face, no grey shadow under it, no ground, no colour other than black, no second pictogram.
```

### IMG09 — Joey derrière son petit stand

*Scène(s) 8, 17 — usage au montage : Scène 8 (au bout de la file) et scène 17 (attend, plus personne ne vient).*

```
IMAGE IMG09 — Joey behind a small wooden booth

STYLE — Clean 2D explainer doodle illustration, like a hand-drawn whiteboard explainer. Pure white background (#FFFFFF) filling the whole canvas: no scenery, no floor line, no horizon, no frame, no vignette, no paper texture. Thick black hand-drawn outlines (marker style, slightly irregular, about 8-10 px at 1024 px width). Flat solid colours with light hand-drawn diagonal hatching strokes for shading; no gradients, no 3D render, no glossy highlights. Characters are drawn in this doodle style; props and objects are drawn as polished semi-realistic clipart with soft painted shading and the same black outline, isolated on white. A soft light-grey oval cast shadow under each character's feet and under objects standing on the ground. Lots of empty white space around the subject. Vertical 2:3 canvas (1024x1536) that will be placed in a 9:16 video.

JOEY (cartoon cockroach, the leader, the smallest of the three cockroaches, about half of Oggy's height) — Stands upright on two thin legs, two thin arms ending in small rounded cartoon hands. Head: purple (#8E4FB8), a wide rounded oval, slightly oversized for his body, with two very long thin black antennae rising from the top and curving outward. Eyes: two big round white eyes with black pupils under thick, low, scheming purple eyebrows. Mouth: wide mischievous closed-mouth grin. Body: an upright oval with a bright pink belly (#F0559A) crossed by 5-6 thin horizontal segment lines; on his back a dark magenta-maroon cockroach shell (#8E2350) made of two wing halves split by a vertical centre line, visible at the sides of the body from the front. Arms, legs and oval feet are purple like the head. No clothes unless the scene specifies a prop. Black outline all around.

SCENE —
- Composition: Joey standing BEHIND a small wooden booth/counter, front view, centred. The booth plus Joey occupy about 45% of the canvas height.
- Pose: Joey's upper body visible above the counter, both hands on the counter top, rubbing his hands together.
- Expression: Scheming: wide evil grin, eyebrows raised, eyes narrowed.
- Action: Waiting for customers at his booth.
- Objects: A small simple wooden market booth (light brown planks, black outline) with a closed grey metal cash box on the counter top. The booth front is completely blank: NO sign, NO lettering.
- Placement: Booth base at about 75% of the canvas height. Upper 25% empty.

LAYOUT — Keep every element fully inside the canvas with at least 8% white margin on all sides. Elements must not overlap unless the scene requires contact (holding, touching). Leave the upper 25% of the canvas empty (numbers and text will be added in editing).

DO NOT ADD — no text, no letters, no numbers, no captions, no speech bubbles with words, no logos, no watermark, no signature, no background scenery, no ground plane, no coloured background, no borders, no extra characters, no humans, no human clothing on the characters unless explicitly requested below, no realistic fur, no 3D/CGI look, no photo, no blur, no drop shadow other than the grey oval under the feet, no duplicated limbs, no characters cropped by the image edge. Also: no sign, no awning text, no customers, no money visible, no second character.
```

### IMG10 — Joey hausse les épaules (rien investi)

*Scène(s) 9 — usage au montage : Scène 9, à gauche ; balancement comique.*

```
IMAGE IMG10 — Joey shrugging with empty hands

STYLE — Clean 2D explainer doodle illustration, like a hand-drawn whiteboard explainer. Pure white background (#FFFFFF) filling the whole canvas: no scenery, no floor line, no horizon, no frame, no vignette, no paper texture. Thick black hand-drawn outlines (marker style, slightly irregular, about 8-10 px at 1024 px width). Flat solid colours with light hand-drawn diagonal hatching strokes for shading; no gradients, no 3D render, no glossy highlights. Characters are drawn in this doodle style; props and objects are drawn as polished semi-realistic clipart with soft painted shading and the same black outline, isolated on white. A soft light-grey oval cast shadow under each character's feet and under objects standing on the ground. Lots of empty white space around the subject. Vertical 2:3 canvas (1024x1536) that will be placed in a 9:16 video.

JOEY (cartoon cockroach, the leader, the smallest of the three cockroaches, about half of Oggy's height) — Stands upright on two thin legs, two thin arms ending in small rounded cartoon hands. Head: purple (#8E4FB8), a wide rounded oval, slightly oversized for his body, with two very long thin black antennae rising from the top and curving outward. Eyes: two big round white eyes with black pupils under thick, low, scheming purple eyebrows. Mouth: wide mischievous closed-mouth grin. Body: an upright oval with a bright pink belly (#F0559A) crossed by 5-6 thin horizontal segment lines; on his back a dark magenta-maroon cockroach shell (#8E2350) made of two wing halves split by a vertical centre line, visible at the sides of the body from the front. Arms, legs and oval feet are purple like the head. No clothes unless the scene specifies a prop. Black outline all around.

SCENE —
- Composition: Joey alone, full body, FRONT view, centred, about 40% of the canvas height.
- Pose: Classic shrug: shoulders up, both forearms out to the sides, palms open and EMPTY facing up. Feet apart.
- Expression: Sly and unashamed: crooked smirk, one eyebrow raised, eyes looking sideways at the viewer.
- Action: Admitting he never invested anything.
- Objects: None (hands visibly empty).
- Placement: Feet at about 75% of the canvas height. Upper 25% empty.

LAYOUT — Keep every element fully inside the canvas with at least 8% white margin on all sides. Elements must not overlap unless the scene requires contact (holding, touching). Leave the upper 25% of the canvas empty (numbers and text will be added in editing).

DO NOT ADD — no text, no letters, no numbers, no captions, no speech bubbles with words, no logos, no watermark, no signature, no background scenery, no ground plane, no coloured background, no borders, no extra characters, no humans, no human clothing on the characters unless explicitly requested below, no realistic fur, no 3D/CGI look, no photo, no blur, no drop shadow other than the grey oval under the feet, no duplicated limbs, no characters cropped by the image edge. Also: no money, no question marks, no second character.
```

### IMG11 — Coffre-fort vide (toile d'araignée)

*Scène(s) 9 — usage au montage : Scène 9, à droite ; pop sur « jamais rien ».*

```
IMAGE IMG11 — Empty open safe with a cobweb

STYLE — Clean 2D explainer doodle illustration, like a hand-drawn whiteboard explainer. Pure white background (#FFFFFF) filling the whole canvas: no scenery, no floor line, no horizon, no frame, no vignette, no paper texture. Thick black hand-drawn outlines (marker style, slightly irregular, about 8-10 px at 1024 px width). Flat solid colours with light hand-drawn diagonal hatching strokes for shading; no gradients, no 3D render, no glossy highlights. Characters are drawn in this doodle style; props and objects are drawn as polished semi-realistic clipart with soft painted shading and the same black outline, isolated on white. A soft light-grey oval cast shadow under each character's feet and under objects standing on the ground. Lots of empty white space around the subject. Vertical 2:3 canvas (1024x1536) that will be placed in a 9:16 video.

SCENE —
- Composition: Close-up object: a small dark grey metal safe with its door wide open, three-quarter view, centred, occupying about 45% of the canvas width.
- Objects: The safe is completely EMPTY inside, with one small cobweb in an upper inside corner and a tiny dust cloud at the bottom. Round combination dial on the open door. Semi-realistic clipart rendering with soft shading and black outline.
- Placement: Bottom of the safe at about 70% of the canvas height, soft grey shadow under it.

LAYOUT — Keep every element fully inside the canvas with at least 8% white margin on all sides. Elements must not overlap unless the scene requires contact (holding, touching). Leave the upper 25% of the canvas empty (numbers and text will be added in editing).

DO NOT ADD — no text, no letters, no numbers, no captions, no speech bubbles with words, no logos, no watermark, no signature, no background scenery, no ground plane, no coloured background, no borders, no extra characters, no humans, no human clothing on the characters unless explicitly requested below, no realistic fur, no 3D/CGI look, no photo, no blur, no drop shadow other than the grey oval under the feet, no duplicated limbs, no characters cropped by the image edge. Also: no money, no gold, no characters, no text or numbers on the dial.
```

### IMG12 — Dee Dee, nouveau client, tend son billet

*Scène(s) 10 — usage au montage : Scène 10, à droite, entrée glissée ; étiquette « nouveau » au-dessus.*

```
IMAGE IMG12 — Dee Dee as a new client handing over a banknote

STYLE — Clean 2D explainer doodle illustration, like a hand-drawn whiteboard explainer. Pure white background (#FFFFFF) filling the whole canvas: no scenery, no floor line, no horizon, no frame, no vignette, no paper texture. Thick black hand-drawn outlines (marker style, slightly irregular, about 8-10 px at 1024 px width). Flat solid colours with light hand-drawn diagonal hatching strokes for shading; no gradients, no 3D render, no glossy highlights. Characters are drawn in this doodle style; props and objects are drawn as polished semi-realistic clipart with soft painted shading and the same black outline, isolated on white. A soft light-grey oval cast shadow under each character's feet and under objects standing on the ground. Lots of empty white space around the subject. Vertical 2:3 canvas (1024x1536) that will be placed in a 9:16 video.

DEE DEE (cartoon cockroach, the glutton, the widest of the three cockroaches, about half of Oggy's height) — Same cockroach family design as Joey but very round and fat: a big ball-like body standing upright on two short legs, two short arms ending in small rounded cartoon hands. Head: orange (#F08A24), round, sitting directly on the body, with two long thin black antennae. Eyes: two round white eyes with black pupils and simple thin raised eyebrows (goofy, never scheming). Mouth: big, often open and greedy, sometimes with tongue out. Body: a big round blue belly (#3E6FD8) crossed by 5-6 thin horizontal segment lines; on his back a dark navy-blue cockroach shell (#1F3A80) made of two wing halves split by a vertical centre line, visible at the sides of the body from the front. Arms, legs and oval feet are orange like the head. No clothes unless the scene specifies a prop. Black outline all around.

SCENE —
- Composition: Dee Dee alone, full body, three-quarter view facing LEFT, centred, about 40% of the canvas height.
- Pose: Standing on tiptoes, leaning forward to the left, right arm stretched out to the left holding one banknote, left hand on his big round belly.
- Expression: Greedy and eager: tongue sticking out of the side of his mouth, eyes wide and fixed on the money he hopes to earn, eyebrows up.
- Action: Rushing to invest his money.
- Objects: ONE generic green paper banknote (same design as before: ornamental border, plain oval centre, NO numbers, NO text, NO currency sign).
- Placement: Feet at about 75% of the canvas height. Banknote on the left at chest height.
- Details: One small drool drop at the corner of his mouth.

LAYOUT — Keep every element fully inside the canvas with at least 8% white margin on all sides. Elements must not overlap unless the scene requires contact (holding, touching). Leave the upper 25% of the canvas empty (numbers and text will be added in editing).

DO NOT ADD — no text, no letters, no numbers, no captions, no speech bubbles with words, no logos, no watermark, no signature, no background scenery, no ground plane, no coloured background, no borders, no extra characters, no humans, no human clothing on the characters unless explicitly requested below, no realistic fur, no 3D/CGI look, no photo, no blur, no drop shadow other than the grey oval under the feet, no duplicated limbs, no characters cropped by the image edge. Also: no food, no second character, no wallet.
```

### IMG13 — Un billet seul (icône de flux)

*Scène(s) 11 — usage au montage : Scène 11, au milieu de la flèche « suivants → premiers ».*

```
IMAGE IMG13 — A single banknote on its own

STYLE — Clean 2D explainer doodle illustration, like a hand-drawn whiteboard explainer. Pure white background (#FFFFFF) filling the whole canvas: no scenery, no floor line, no horizon, no frame, no vignette, no paper texture. Thick black hand-drawn outlines (marker style, slightly irregular, about 8-10 px at 1024 px width). Flat solid colours with light hand-drawn diagonal hatching strokes for shading; no gradients, no 3D render, no glossy highlights. Characters are drawn in this doodle style; props and objects are drawn as polished semi-realistic clipart with soft painted shading and the same black outline, isolated on white. A soft light-grey oval cast shadow under each character's feet and under objects standing on the ground. Lots of empty white space around the subject. Vertical 2:3 canvas (1024x1536) that will be placed in a 9:16 video.

SCENE —
- Composition: Close-up object: ONE generic green paper banknote, flat, slightly tilted (about 10 degrees), centred, occupying about 60% of the canvas width.
- Objects: Same banknote design as all other images: green paper, ornamental border, plain oval in the centre, NO numbers, NO text, NO currency sign. Semi-realistic clipart rendering, black outline.
- Placement: Centred vertically and horizontally, soft grey shadow under it.

LAYOUT — Keep the banknote fully inside the canvas with at least 15% white margin. No other element.

DO NOT ADD — no text, no letters, no numbers, no captions, no speech bubbles with words, no logos, no watermark, no signature, no background scenery, no ground plane, no coloured background, no borders, no extra characters, no humans, no human clothing on the characters unless explicitly requested below, no realistic fur, no 3D/CGI look, no photo, no blur, no drop shadow other than the grey oval under the feet, no duplicated limbs, no characters cropped by the image edge. Also: no hand, no coins, no second banknote.
```

### IMG14 — Oggy, meilleur vendeur de l'arnaque (pouce levé)

*Scène(s) 12 — usage au montage : Scène 12 ; saut de joie, étiquette « meilleur vendeur ».*

```
IMAGE IMG14 — Oggy as an enthusiastic promoter, thumbs up

STYLE — Clean 2D explainer doodle illustration, like a hand-drawn whiteboard explainer. Pure white background (#FFFFFF) filling the whole canvas: no scenery, no floor line, no horizon, no frame, no vignette, no paper texture. Thick black hand-drawn outlines (marker style, slightly irregular, about 8-10 px at 1024 px width). Flat solid colours with light hand-drawn diagonal hatching strokes for shading; no gradients, no 3D render, no glossy highlights. Characters are drawn in this doodle style; props and objects are drawn as polished semi-realistic clipart with soft painted shading and the same black outline, isolated on white. A soft light-grey oval cast shadow under each character's feet and under objects standing on the ground. Lots of empty white space around the subject. Vertical 2:3 canvas (1024x1536) that will be placed in a 9:16 video.

OGGY (anthropomorphic cartoon cat, main character) — Chubby pear-shaped body standing upright on two short legs. Medium blue fur (#4F9BD9) everywhere, flat colour, with a pale near-white light-blue belly patch (#DCEEFB): a large oval from the chest down to the crotch. Head: big and round, slightly wider than tall, about one third of his total height, joined to the body by a very short neck; two pointed triangular blue ears on top of the head, set wide apart. Eyes: two large round white eyes set very close together (almost touching) at the top of the face, each with a small round black pupil. Nose: a round red ball nose (#E0302B) in the centre of the face, under the eyes. Mouth: a wide curved mouth line under the nose that reaches the sides of the face. Short plump arms ending in round blue cartoon hands with four fingers. Large rounded feet. A long thin blue tail with a slight curve. No clothes, no accessories, no whiskers. Black outline all around.

SCENE —
- Composition: Oggy alone, full body, three-quarter view facing RIGHT, centred, about 55% of the canvas height.
- Pose: Standing proudly, chest out, right hand giving a big thumbs up toward the viewer, left hand holding a red-and-white cartoon megaphone raised toward the right.
- Expression: Proud and naive: huge confident smile, eyes closed in happy crescents.
- Action: Promoting the scheme to everyone without realising it is a scam.
- Objects: A small red-and-white cartoon megaphone (blank, no text) in his left hand.
- Placement: Feet at about 75% of the canvas height. Upper 25% empty.
- Details: Three short sound lines coming out of the megaphone.

LAYOUT — Keep every element fully inside the canvas with at least 8% white margin on all sides. Elements must not overlap unless the scene requires contact (holding, touching). Leave the upper 25% of the canvas empty (numbers and text will be added in editing).

DO NOT ADD — no text, no letters, no numbers, no captions, no speech bubbles with words, no logos, no watermark, no signature, no background scenery, no ground plane, no coloured background, no borders, no extra characters, no humans, no human clothing on the characters unless explicitly requested below, no realistic fur, no 3D/CGI look, no photo, no blur, no drop shadow other than the grey oval under the feet, no duplicated limbs, no characters cropped by the image edge. Also: no text on the megaphone, no people, no second character.
```

---

## G03 — LA PYRAMIDE ET L'EFFONDREMENT

**Génération :** Séparément : 1 conversation, 1 message = 1 image (IMG15 → IMG18).

**Personnages de référence à joindre :** Oggy, Joey

**Continuité :** Joey passe de l'inquiétude (IMG15) à la fuite (IMG18) ; Oggy perd tout (IMG17). La pyramide IMG16 est faite des mêmes pictogrammes noirs que IMG08.

**À conserver d'une image à l'autre :**
- Pictogramme identique à IMG08
- Sac d'argent brun simple, sans symbole écrit

**Ce qui change entre les images :**
- Émotion : panique (Joey) → désespoir (Oggy) → fuite (Joey)

### IMG15 — Joey inquiet en haut de la pyramide

*Scène(s) 13, 14, 15 — usage au montage : Scènes 13–15, au sommet de la pyramide de pictogrammes ; tremblement.*

```
IMAGE IMG15 — Joey sweating and worried, looking down

STYLE — Clean 2D explainer doodle illustration, like a hand-drawn whiteboard explainer. Pure white background (#FFFFFF) filling the whole canvas: no scenery, no floor line, no horizon, no frame, no vignette, no paper texture. Thick black hand-drawn outlines (marker style, slightly irregular, about 8-10 px at 1024 px width). Flat solid colours with light hand-drawn diagonal hatching strokes for shading; no gradients, no 3D render, no glossy highlights. Characters are drawn in this doodle style; props and objects are drawn as polished semi-realistic clipart with soft painted shading and the same black outline, isolated on white. A soft light-grey oval cast shadow under each character's feet and under objects standing on the ground. Lots of empty white space around the subject. Vertical 2:3 canvas (1024x1536) that will be placed in a 9:16 video.

JOEY (cartoon cockroach, the leader, the smallest of the three cockroaches, about half of Oggy's height) — Stands upright on two thin legs, two thin arms ending in small rounded cartoon hands. Head: purple (#8E4FB8), a wide rounded oval, slightly oversized for his body, with two very long thin black antennae rising from the top and curving outward. Eyes: two big round white eyes with black pupils under thick, low, scheming purple eyebrows. Mouth: wide mischievous closed-mouth grin. Body: an upright oval with a bright pink belly (#F0559A) crossed by 5-6 thin horizontal segment lines; on his back a dark magenta-maroon cockroach shell (#8E2350) made of two wing halves split by a vertical centre line, visible at the sides of the body from the front. Arms, legs and oval feet are purple like the head. No clothes unless the scene specifies a prop. Black outline all around.

SCENE —
- Composition: Joey alone, full body, FRONT view, centred, about 35% of the canvas height.
- Pose: Standing stiffly, both hands pressed against his cheeks, knees slightly knocked together. Antennae drooping and trembling.
- Expression: Panicked: eyes wide and looking DOWN, pupils tiny, mouth open in a nervous zigzag line, three big sweat drops flying off his head.
- Action: Realising he needs more and more new people below him.
- Objects: None.
- Placement: Feet at about 60% of the canvas height (he will sit on top of a pyramid of pictograms in editing). Lower 40% empty.
- Details: Small tremble lines on both sides of his body.

LAYOUT — Keep every element fully inside the canvas with at least 8% white margin on all sides. Elements must not overlap unless the scene requires contact (holding, touching). Leave the upper 25% of the canvas empty (numbers and text will be added in editing).

DO NOT ADD — no text, no letters, no numbers, no captions, no speech bubbles with words, no logos, no watermark, no signature, no background scenery, no ground plane, no coloured background, no borders, no extra characters, no humans, no human clothing on the characters unless explicitly requested below, no realistic fur, no 3D/CGI look, no photo, no blur, no drop shadow other than the grey oval under the feet, no duplicated limbs, no characters cropped by the image edge. Also: no pyramid, no people, no ground, no second character.
```

### IMG16 — Pyramide géante de pictogrammes

*Scène(s) 16, 18, 30 — usage au montage : Scène 16 (zoom arrière), scène 18 (elle s'écroule), scène 30 (symbole « pyramide de Ponzi »).*

```
IMAGE IMG16 — Huge pyramid made of tiny person pictograms

STYLE — Clean 2D explainer doodle illustration, like a hand-drawn whiteboard explainer. Pure white background (#FFFFFF) filling the whole canvas: no scenery, no floor line, no horizon, no frame, no vignette, no paper texture. Thick black hand-drawn outlines (marker style, slightly irregular, about 8-10 px at 1024 px width). Flat solid colours with light hand-drawn diagonal hatching strokes for shading; no gradients, no 3D render, no glossy highlights. Characters are drawn in this doodle style; props and objects are drawn as polished semi-realistic clipart with soft painted shading and the same black outline, isolated on white. A soft light-grey oval cast shadow under each character's feet and under objects standing on the ground. Lots of empty white space around the subject. Vertical 2:3 canvas (1024x1536) that will be placed in a 9:16 video.

SCENE —
- Composition: A big triangle (pyramid) made of MANY tiny identical flat black person pictograms (round head + simple body), arranged in neat horizontal rows: 1 pictogram at the top, then each row wider than the one above, about 14 rows. The pyramid occupies about 80% of the canvas width and 55% of the canvas height, centred.
- Objects: Only the pictograms, all identical, flat solid black (#111111), no faces, evenly spaced.
- Placement: Base of the pyramid at about 78% of the canvas height. Upper 25% empty.
- Details: The top pictogram is drawn in RED (#E01B2D) instead of black.

LAYOUT — Keep every element fully inside the canvas with at least 8% white margin on all sides. Elements must not overlap unless the scene requires contact (holding, touching). Leave the upper 25% of the canvas empty (numbers and text will be added in editing).

DO NOT ADD — no text, no letters, no numbers, no captions, no speech bubbles with words, no logos, no watermark, no signature, no background scenery, no ground plane, no coloured background, no borders, no extra characters, no humans, no human clothing on the characters unless explicitly requested below, no realistic fur, no 3D/CGI look, no photo, no blur, no drop shadow other than the grey oval under the feet, no duplicated limbs, no characters cropped by the image edge. Also: no ground, no outline around the pyramid, no Egyptian pyramid, no stones, no characters.
```

### IMG17 — Oggy ruiné, à genoux, poches vides

*Scène(s) 19 — usage au montage : Scène 19 ; entrée en chute, chiffre rouge « 0 € ».*

```
IMAGE IMG17 — Oggy ruined, kneeling with empty pockets

STYLE — Clean 2D explainer doodle illustration, like a hand-drawn whiteboard explainer. Pure white background (#FFFFFF) filling the whole canvas: no scenery, no floor line, no horizon, no frame, no vignette, no paper texture. Thick black hand-drawn outlines (marker style, slightly irregular, about 8-10 px at 1024 px width). Flat solid colours with light hand-drawn diagonal hatching strokes for shading; no gradients, no 3D render, no glossy highlights. Characters are drawn in this doodle style; props and objects are drawn as polished semi-realistic clipart with soft painted shading and the same black outline, isolated on white. A soft light-grey oval cast shadow under each character's feet and under objects standing on the ground. Lots of empty white space around the subject. Vertical 2:3 canvas (1024x1536) that will be placed in a 9:16 video.

OGGY (anthropomorphic cartoon cat, main character) — Chubby pear-shaped body standing upright on two short legs. Medium blue fur (#4F9BD9) everywhere, flat colour, with a pale near-white light-blue belly patch (#DCEEFB): a large oval from the chest down to the crotch. Head: big and round, slightly wider than tall, about one third of his total height, joined to the body by a very short neck; two pointed triangular blue ears on top of the head, set wide apart. Eyes: two large round white eyes set very close together (almost touching) at the top of the face, each with a small round black pupil. Nose: a round red ball nose (#E0302B) in the centre of the face, under the eyes. Mouth: a wide curved mouth line under the nose that reaches the sides of the face. Short plump arms ending in round blue cartoon hands with four fingers. Large rounded feet. A long thin blue tail with a slight curve. No clothes, no accessories, no whiskers. Black outline all around.

SCENE —
- Composition: Oggy alone, full body, FRONT view, centred, about 45% of the canvas height.
- Pose: Kneeling on the ground, both arms hanging down holding two empty white pockets turned inside out on his sides (cartoon pockets popping out of his hips). Head tilted back.
- Expression: Devastated: crying loudly, mouth wide open, two streams of tears flowing from his eyes, eyebrows sloping up in the middle.
- Action: Realising he lost everything.
- Objects: Two empty inside-out pockets, one small moth flying out of one pocket.
- Placement: Knees at about 75% of the canvas height. Upper 25% empty.

LAYOUT — Keep every element fully inside the canvas with at least 8% white margin on all sides. Elements must not overlap unless the scene requires contact (holding, touching). Leave the upper 25% of the canvas empty (numbers and text will be added in editing).

DO NOT ADD — no text, no letters, no numbers, no captions, no speech bubbles with words, no logos, no watermark, no signature, no background scenery, no ground plane, no coloured background, no borders, no extra characters, no humans, no human clothing on the characters unless explicitly requested below, no realistic fur, no 3D/CGI look, no photo, no blur, no drop shadow other than the grey oval under the feet, no duplicated limbs, no characters cropped by the image edge. Also: no trousers or clothes (the pockets pop directly out of his hips), no money, no second character.
```

### IMG18 — Joey s'enfuit avec un sac d'argent

*Scène(s) 20 — usage au montage : Scène 20 ; traverse l'écran vers la droite.*

```
IMAGE IMG18 — Joey running away with a big money sack

STYLE — Clean 2D explainer doodle illustration, like a hand-drawn whiteboard explainer. Pure white background (#FFFFFF) filling the whole canvas: no scenery, no floor line, no horizon, no frame, no vignette, no paper texture. Thick black hand-drawn outlines (marker style, slightly irregular, about 8-10 px at 1024 px width). Flat solid colours with light hand-drawn diagonal hatching strokes for shading; no gradients, no 3D render, no glossy highlights. Characters are drawn in this doodle style; props and objects are drawn as polished semi-realistic clipart with soft painted shading and the same black outline, isolated on white. A soft light-grey oval cast shadow under each character's feet and under objects standing on the ground. Lots of empty white space around the subject. Vertical 2:3 canvas (1024x1536) that will be placed in a 9:16 video.

JOEY (cartoon cockroach, the leader, the smallest of the three cockroaches, about half of Oggy's height) — Stands upright on two thin legs, two thin arms ending in small rounded cartoon hands. Head: purple (#8E4FB8), a wide rounded oval, slightly oversized for his body, with two very long thin black antennae rising from the top and curving outward. Eyes: two big round white eyes with black pupils under thick, low, scheming purple eyebrows. Mouth: wide mischievous closed-mouth grin. Body: an upright oval with a bright pink belly (#F0559A) crossed by 5-6 thin horizontal segment lines; on his back a dark magenta-maroon cockroach shell (#8E2350) made of two wing halves split by a vertical centre line, visible at the sides of the body from the front. Arms, legs and oval feet are purple like the head. No clothes unless the scene specifies a prop. Black outline all around.

SCENE —
- Composition: Joey alone, full body, SIDE PROFILE facing RIGHT, centred, about 40% of the canvas height.
- Pose: Running fast to the right: body leaning forward, legs in a wide running stride, one foot off the ground. A big bulging money sack slung over his left shoulder, held with both hands.
- Expression: Gleeful: wide mischievous grin, eyes narrowed, antennae streaming backwards from the speed.
- Action: Escaping with all the money.
- Objects: A big brown burlap sack, tied at the top, bulging, with a few green banknotes sticking out of the opening. NO symbol or writing on the sack.
- Placement: Feet at about 75% of the canvas height. Upper 25% empty.
- Details: Speed lines and a small dust cloud behind his feet (on the left).

LAYOUT — Keep every element fully inside the canvas with at least 8% white margin on all sides. Elements must not overlap unless the scene requires contact (holding, touching). Leave the upper 25% of the canvas empty (numbers and text will be added in editing).

DO NOT ADD — no text, no letters, no numbers, no captions, no speech bubbles with words, no logos, no watermark, no signature, no background scenery, no ground plane, no coloured background, no borders, no extra characters, no humans, no human clothing on the characters unless explicitly requested below, no realistic fur, no 3D/CGI look, no photo, no blur, no drop shadow other than the grey oval under the feet, no duplicated limbs, no characters cropped by the image edge. Also: no dollar or euro sign on the sack, no road, no second character.
```

---

## G04 — HISTOIRE VRAIE — Boston, 1920

**Génération :** Séparément : 1 conversation, 1 message = 1 image (IMG19 → IMG24).

**Personnages de référence à joindre :** Marky

**Continuité :** Partie réelle de l'histoire. Charles Ponzi n'est PAS dessiné comme un personnage : c'est une silhouette noire anonyme (IMG19). Marky joue le journaliste Clarence Barron (rôle illustratif, cohérent avec son caractère lucide).

**À conserver d'une image à l'autre :**
- Silhouette IMG19 identique dans toutes ses apparitions (une seule image réutilisée)
- Marky : même calculatrice dans IMG22 et IMG23

**Ce qui change entre les images :**
- Marky : calcule (IMG22) → révèle le résultat, surpris (IMG23)

### IMG19 — Silhouette d'un homme des années 1920 (Ponzi)

*Scène(s) 22, 23, 28, 29 — usage au montage : Scènes 22–23, 28–29 : « un homme », Charles Ponzi (jamais de portrait réaliste).*

```
IMAGE IMG19 — Black silhouette of a 1920s man in a straw boater hat

STYLE — Clean 2D explainer doodle illustration, like a hand-drawn whiteboard explainer. Pure white background (#FFFFFF) filling the whole canvas: no scenery, no floor line, no horizon, no frame, no vignette, no paper texture. Thick black hand-drawn outlines (marker style, slightly irregular, about 8-10 px at 1024 px width). Flat solid colours with light hand-drawn diagonal hatching strokes for shading; no gradients, no 3D render, no glossy highlights. Characters are drawn in this doodle style; props and objects are drawn as polished semi-realistic clipart with soft painted shading and the same black outline, isolated on white. A soft light-grey oval cast shadow under each character's feet and under objects standing on the ground. Lots of empty white space around the subject. Vertical 2:3 canvas (1024x1536) that will be placed in a 9:16 video.

SCENE —
- Composition: ONE full-body solid black silhouette of a slim man from the 1920s, three-quarter view facing right, centred, occupying about 55% of the canvas height.
- Pose: Standing confidently, one hand on his hip, the other resting on a walking cane.
- Expression: No facial features at all (pure silhouette).
- Objects: Recognisable 1920s outline: straw boater hat, three-piece suit, cane. Everything is a flat solid black (#111111) shape, no inner details, no hatching.
- Placement: Feet at about 75% of the canvas height. Soft light-grey oval shadow under the feet. Upper 25% empty.

LAYOUT — Keep every element fully inside the canvas with at least 8% white margin on all sides. Elements must not overlap unless the scene requires contact (holding, touching). Leave the upper 25% of the canvas empty (numbers and text will be added in editing).

DO NOT ADD — no text, no letters, no numbers, no captions, no speech bubbles with words, no logos, no watermark, no signature, no background scenery, no ground plane, no coloured background, no borders, no extra characters, no humans, no human clothing on the characters unless explicitly requested below, no realistic fur, no 3D/CGI look, no photo, no blur, no drop shadow other than the grey oval under the feet, no duplicated limbs, no characters cropped by the image edge. Also: no face, no colour, no realistic portrait, no resemblance to any real photograph, no text, no second person.
```

### IMG20 — Coupon-réponse postal d'époque (vierge)

*Scène(s) 24 — usage au montage : Scène 24, à gauche (« Europe »).*

```
IMAGE IMG20 — Vintage international postal reply coupon, blank

STYLE — Clean 2D explainer doodle illustration, like a hand-drawn whiteboard explainer. Pure white background (#FFFFFF) filling the whole canvas: no scenery, no floor line, no horizon, no frame, no vignette, no paper texture. Thick black hand-drawn outlines (marker style, slightly irregular, about 8-10 px at 1024 px width). Flat solid colours with light hand-drawn diagonal hatching strokes for shading; no gradients, no 3D render, no glossy highlights. Characters are drawn in this doodle style; props and objects are drawn as polished semi-realistic clipart with soft painted shading and the same black outline, isolated on white. A soft light-grey oval cast shadow under each character's feet and under objects standing on the ground. Lots of empty white space around the subject. Vertical 2:3 canvas (1024x1536) that will be placed in a 9:16 video.

SCENE —
- Composition: Close-up object: one small rectangular vintage paper coupon, slightly tilted, centred, occupying about 55% of the canvas width.
- Objects: Old cream-coloured paper slip with a decorative engraved-style border pattern and a blank circle in the middle, like an old postal voucher. NO letters, NO numbers, NO words anywhere. Semi-realistic clipart rendering with soft shading, black outline.
- Placement: Centred, soft grey shadow under it.

LAYOUT — Keep the coupon fully inside the canvas with at least 15% white margin. No other element.

DO NOT ADD — no text, no letters, no numbers, no captions, no speech bubbles with words, no logos, no watermark, no signature, no background scenery, no ground plane, no coloured background, no borders, no extra characters, no humans, no human clothing on the characters unless explicitly requested below, no realistic fur, no 3D/CGI look, no photo, no blur, no drop shadow other than the grey oval under the feet, no duplicated limbs, no characters cropped by the image edge. Also: no text, no stamp marks with letters, no hand.
```

### IMG21 — Petite pile de timbres d'époque

*Scène(s) 24 — usage au montage : Scène 24, à droite (« États-Unis »).*

```
IMAGE IMG21 — Small pile of vintage postage stamps

STYLE — Clean 2D explainer doodle illustration, like a hand-drawn whiteboard explainer. Pure white background (#FFFFFF) filling the whole canvas: no scenery, no floor line, no horizon, no frame, no vignette, no paper texture. Thick black hand-drawn outlines (marker style, slightly irregular, about 8-10 px at 1024 px width). Flat solid colours with light hand-drawn diagonal hatching strokes for shading; no gradients, no 3D render, no glossy highlights. Characters are drawn in this doodle style; props and objects are drawn as polished semi-realistic clipart with soft painted shading and the same black outline, isolated on white. A soft light-grey oval cast shadow under each character's feet and under objects standing on the ground. Lots of empty white space around the subject. Vertical 2:3 canvas (1024x1536) that will be placed in a 9:16 video.

SCENE —
- Composition: Close-up object: a small messy pile of about eight vintage postage stamps, centred, occupying about 55% of the canvas width.
- Objects: Rectangular stamps with perforated edges, in muted red, blue and green, each with a simple blank oval vignette (no portrait, no letters, no numbers). Semi-realistic clipart rendering, black outline.
- Placement: Centred, soft grey shadow under the pile.

LAYOUT — Keep the pile fully inside the canvas with at least 15% white margin. No other element.

DO NOT ADD — no text, no letters, no numbers, no captions, no speech bubbles with words, no logos, no watermark, no signature, no background scenery, no ground plane, no coloured background, no borders, no extra characters, no humans, no human clothing on the characters unless explicitly requested below, no realistic fur, no 3D/CGI look, no photo, no blur, no drop shadow other than the grey oval under the feet, no duplicated limbs, no characters cropped by the image edge. Also: no text, no numbers, no faces on the stamps, no envelope.
```

### IMG22 — Marky, journaliste, fait le calcul

*Scène(s) 25 — usage au montage : Scène 25 ; nom « Clarence Barron » ajouté au montage.*

```
IMAGE IMG22 — Marky as a financial journalist doing the maths

STYLE — Clean 2D explainer doodle illustration, like a hand-drawn whiteboard explainer. Pure white background (#FFFFFF) filling the whole canvas: no scenery, no floor line, no horizon, no frame, no vignette, no paper texture. Thick black hand-drawn outlines (marker style, slightly irregular, about 8-10 px at 1024 px width). Flat solid colours with light hand-drawn diagonal hatching strokes for shading; no gradients, no 3D render, no glossy highlights. Characters are drawn in this doodle style; props and objects are drawn as polished semi-realistic clipart with soft painted shading and the same black outline, isolated on white. A soft light-grey oval cast shadow under each character's feet and under objects standing on the ground. Lots of empty white space around the subject. Vertical 2:3 canvas (1024x1536) that will be placed in a 9:16 video.

MARKY (cartoon cockroach, the calm one, the tallest and thinnest of the three cockroaches, about two thirds of Oggy's height) — Same cockroach family design as Joey but tall and skinny, slightly hunched, standing upright on two long thin legs, two long thin arms ending in small rounded cartoon hands. Head: green (#5DAA3C), sitting on a long thin green neck; the head is wide with a long rounded snout pointing forward (clearly visible in three-quarter and profile views), with two long thin black antennae. Eyes: two white eyes with heavy half-closed green eyelids (droopy, relaxed, unimpressed look), black pupils and thin curved eyebrows. Mouth: small calm half-smile. Body: a long narrow grey belly (#9AA0A8) crossed by 5-6 thin horizontal segment lines; on his back a dark slate-grey cockroach shell (#4E545C) made of two wing halves split by a vertical centre line, visible at the sides of the body from the front. Arms, legs and oval feet are green like the head. No clothes unless the scene specifies a prop. Black outline all around.

SCENE —
- Composition: Marky alone, full body, three-quarter view facing RIGHT, centred, about 50% of the canvas height.
- Pose: Standing, slightly hunched, a folded newspaper tucked under his left arm, holding a chunky beige vintage calculator in his left hand and typing on it with his right index finger.
- Expression: Unimpressed and focused: heavy half-closed eyelids, one eyebrow raised, small sceptical mouth.
- Action: Calculating whether the scheme is possible.
- Objects: A chunky beige vintage calculator with a blank dark display and round buttons (no numbers visible), a folded newspaper with only grey wavy lines instead of text. Scene props: a small brown fedora hat with a white press card tucked in the band (the card is blank).
- Placement: Feet at about 75% of the canvas height. Upper 25% empty.

LAYOUT — Keep every element fully inside the canvas with at least 8% white margin on all sides. Elements must not overlap unless the scene requires contact (holding, touching). Leave the upper 25% of the canvas empty (numbers and text will be added in editing).

DO NOT ADD — no text, no letters, no numbers, no captions, no speech bubbles with words, no logos, no watermark, no signature, no background scenery, no ground plane, no coloured background, no borders, no extra characters, no humans, no human clothing on the characters unless explicitly requested below, no realistic fur, no 3D/CGI look, no photo, no blur, no drop shadow other than the grey oval under the feet, no duplicated limbs, no characters cropped by the image edge. Also: no readable text or numbers anywhere, no desk, no second character.
```

### IMG23 — Marky montre le résultat, surpris

*Scène(s) 26, 27 — usage au montage : Scènes 26–27, à gauche ; barres 160 000 000 / 27 000 ajoutées au montage à droite.*

```
IMAGE IMG23 — Marky pointing up at the result, eyes wide open

STYLE — Clean 2D explainer doodle illustration, like a hand-drawn whiteboard explainer. Pure white background (#FFFFFF) filling the whole canvas: no scenery, no floor line, no horizon, no frame, no vignette, no paper texture. Thick black hand-drawn outlines (marker style, slightly irregular, about 8-10 px at 1024 px width). Flat solid colours with light hand-drawn diagonal hatching strokes for shading; no gradients, no 3D render, no glossy highlights. Characters are drawn in this doodle style; props and objects are drawn as polished semi-realistic clipart with soft painted shading and the same black outline, isolated on white. A soft light-grey oval cast shadow under each character's feet and under objects standing on the ground. Lots of empty white space around the subject. Vertical 2:3 canvas (1024x1536) that will be placed in a 9:16 video.

MARKY (cartoon cockroach, the calm one, the tallest and thinnest of the three cockroaches, about two thirds of Oggy's height) — Same cockroach family design as Joey but tall and skinny, slightly hunched, standing upright on two long thin legs, two long thin arms ending in small rounded cartoon hands. Head: green (#5DAA3C), sitting on a long thin green neck; the head is wide with a long rounded snout pointing forward (clearly visible in three-quarter and profile views), with two long thin black antennae. Eyes: two white eyes with heavy half-closed green eyelids (droopy, relaxed, unimpressed look), black pupils and thin curved eyebrows. Mouth: small calm half-smile. Body: a long narrow grey belly (#9AA0A8) crossed by 5-6 thin horizontal segment lines; on his back a dark slate-grey cockroach shell (#4E545C) made of two wing halves split by a vertical centre line, visible at the sides of the body from the front. Arms, legs and oval feet are green like the head. No clothes unless the scene specifies a prop. Black outline all around.

SCENE —
- Composition: Marky alone, full body, three-quarter view facing RIGHT, centred, about 50% of the canvas height.
- Pose: Standing upright, left hand holding the same beige calculator down by his side, right arm raised high pointing up and to the right with his index finger.
- Expression: Surprised for once: eyelids FULLY open, eyebrows high, small 'o' mouth.
- Action: Revealing a shocking number located on his upper right.
- Objects: The same chunky beige vintage calculator (blank display). Same small brown fedora with blank press card.
- Placement: Feet at about 75% of the canvas height. Right half of the canvas left empty (a bar chart will be added in editing).

LAYOUT — Keep every element fully inside the canvas with at least 8% white margin on all sides. Elements must not overlap unless the scene requires contact (holding, touching). Leave the upper 25% of the canvas empty (numbers and text will be added in editing).

DO NOT ADD — no text, no letters, no numbers, no captions, no speech bubbles with words, no logos, no watermark, no signature, no background scenery, no ground plane, no coloured background, no borders, no extra characters, no humans, no human clothing on the characters unless explicitly requested below, no realistic fur, no 3D/CGI look, no photo, no blur, no drop shadow other than the grey oval under the feet, no duplicated limbs, no characters cropped by the image edge. Also: no chart, no numbers, no text, no second character.
```

### IMG24 — Menottes

*Scène(s) 28 — usage au montage : Scène 28 ; tombe à côté de la silhouette (« tout s'effondrait », arrestation en août 1920).*

```
IMAGE IMG24 — Pair of handcuffs

STYLE — Clean 2D explainer doodle illustration, like a hand-drawn whiteboard explainer. Pure white background (#FFFFFF) filling the whole canvas: no scenery, no floor line, no horizon, no frame, no vignette, no paper texture. Thick black hand-drawn outlines (marker style, slightly irregular, about 8-10 px at 1024 px width). Flat solid colours with light hand-drawn diagonal hatching strokes for shading; no gradients, no 3D render, no glossy highlights. Characters are drawn in this doodle style; props and objects are drawn as polished semi-realistic clipart with soft painted shading and the same black outline, isolated on white. A soft light-grey oval cast shadow under each character's feet and under objects standing on the ground. Lots of empty white space around the subject. Vertical 2:3 canvas (1024x1536) that will be placed in a 9:16 video.

SCENE —
- Composition: Close-up object: one pair of steel handcuffs, closed, slightly tilted, centred, occupying about 50% of the canvas width.
- Objects: Shiny grey metal handcuffs linked by a short chain. Semi-realistic clipart rendering with soft shading, black outline.
- Placement: Centred, soft grey shadow under them.

LAYOUT — Keep the handcuffs fully inside the canvas with at least 15% white margin. No other element.

DO NOT ADD — no text, no letters, no numbers, no captions, no speech bubbles with words, no logos, no watermark, no signature, no background scenery, no ground plane, no coloured background, no borders, no extra characters, no humans, no human clothing on the characters unless explicitly requested below, no realistic fur, no 3D/CGI look, no photo, no blur, no drop shadow other than the grey oval under the feet, no duplicated limbs, no characters cropped by the image edge. Also: no hands, no police badge, no text.
```

---

## G05 — CONCLUSION — La question à se poser

**Génération :** Séparément : 1 conversation, 1 message = 1 image (IMG25, IMG26). Les deux regardent le spectateur (vue de face).

**Personnages de référence à joindre :** Joey, Oggy

**Continuité :** Joey refait son offre, cette fois au SPECTATEUR ; Oggy a appris la leçon et devient méfiant. Les deux images doivent avoir la même taille de personnage relative à leur planche.

**À conserver d'une image à l'autre :**
- Billets identiques aux groupes précédents
- Vue de face, regard caméra

**Ce qui change entre les images :**
- Joey tente → Oggy se méfie

### IMG25 — Joey tend des billets au spectateur

*Scène(s) 31 — usage au montage : Scène 31 ; « gain énorme + garanti » en vert au-dessus.*

```
IMAGE IMG25 — Joey offering banknotes to the viewer

STYLE — Clean 2D explainer doodle illustration, like a hand-drawn whiteboard explainer. Pure white background (#FFFFFF) filling the whole canvas: no scenery, no floor line, no horizon, no frame, no vignette, no paper texture. Thick black hand-drawn outlines (marker style, slightly irregular, about 8-10 px at 1024 px width). Flat solid colours with light hand-drawn diagonal hatching strokes for shading; no gradients, no 3D render, no glossy highlights. Characters are drawn in this doodle style; props and objects are drawn as polished semi-realistic clipart with soft painted shading and the same black outline, isolated on white. A soft light-grey oval cast shadow under each character's feet and under objects standing on the ground. Lots of empty white space around the subject. Vertical 2:3 canvas (1024x1536) that will be placed in a 9:16 video.

JOEY (cartoon cockroach, the leader, the smallest of the three cockroaches, about half of Oggy's height) — Stands upright on two thin legs, two thin arms ending in small rounded cartoon hands. Head: purple (#8E4FB8), a wide rounded oval, slightly oversized for his body, with two very long thin black antennae rising from the top and curving outward. Eyes: two big round white eyes with black pupils under thick, low, scheming purple eyebrows. Mouth: wide mischievous closed-mouth grin. Body: an upright oval with a bright pink belly (#F0559A) crossed by 5-6 thin horizontal segment lines; on his back a dark magenta-maroon cockroach shell (#8E2350) made of two wing halves split by a vertical centre line, visible at the sides of the body from the front. Arms, legs and oval feet are purple like the head. No clothes unless the scene specifies a prop. Black outline all around.

SCENE —
- Composition: Joey alone, full body, FRONT view, centred, about 45% of the canvas height, looking straight at the viewer.
- Pose: Standing, leaning slightly toward the viewer, right arm stretched toward the viewer holding a fan of banknotes, left hand hidden behind his back with crossed fingers (visible on one side).
- Expression: Fake trustworthy face: big innocent smile, eyebrows raised, eyes wide and sparkling.
- Action: Making a 'guaranteed' offer to the viewer.
- Objects: A fan of about five generic green banknotes (same design, NO numbers, NO text, NO currency sign).
- Placement: Feet at about 75% of the canvas height. Upper 25% empty.
- Details: Two small yellow sparkles near the banknotes.

LAYOUT — Keep every element fully inside the canvas with at least 8% white margin on all sides. Elements must not overlap unless the scene requires contact (holding, touching). Leave the upper 25% of the canvas empty (numbers and text will be added in editing).

DO NOT ADD — no text, no letters, no numbers, no captions, no speech bubbles with words, no logos, no watermark, no signature, no background scenery, no ground plane, no coloured background, no borders, no extra characters, no humans, no human clothing on the characters unless explicitly requested below, no realistic fur, no 3D/CGI look, no photo, no blur, no drop shadow other than the grey oval under the feet, no duplicated limbs, no characters cropped by the image edge. Also: no contract, no text, no second character.
```

### IMG26 — Oggy méfiant, main au menton

*Scène(s) 32 — usage au montage : Scène 32 (finale) ; question écrite mot par mot au-dessus.*

```
IMAGE IMG26 — Oggy suspicious, hand on chin

STYLE — Clean 2D explainer doodle illustration, like a hand-drawn whiteboard explainer. Pure white background (#FFFFFF) filling the whole canvas: no scenery, no floor line, no horizon, no frame, no vignette, no paper texture. Thick black hand-drawn outlines (marker style, slightly irregular, about 8-10 px at 1024 px width). Flat solid colours with light hand-drawn diagonal hatching strokes for shading; no gradients, no 3D render, no glossy highlights. Characters are drawn in this doodle style; props and objects are drawn as polished semi-realistic clipart with soft painted shading and the same black outline, isolated on white. A soft light-grey oval cast shadow under each character's feet and under objects standing on the ground. Lots of empty white space around the subject. Vertical 2:3 canvas (1024x1536) that will be placed in a 9:16 video.

OGGY (anthropomorphic cartoon cat, main character) — Chubby pear-shaped body standing upright on two short legs. Medium blue fur (#4F9BD9) everywhere, flat colour, with a pale near-white light-blue belly patch (#DCEEFB): a large oval from the chest down to the crotch. Head: big and round, slightly wider than tall, about one third of his total height, joined to the body by a very short neck; two pointed triangular blue ears on top of the head, set wide apart. Eyes: two large round white eyes set very close together (almost touching) at the top of the face, each with a small round black pupil. Nose: a round red ball nose (#E0302B) in the centre of the face, under the eyes. Mouth: a wide curved mouth line under the nose that reaches the sides of the face. Short plump arms ending in round blue cartoon hands with four fingers. Large rounded feet. A long thin blue tail with a slight curve. No clothes, no accessories, no whiskers. Black outline all around.

SCENE —
- Composition: Oggy alone, full body, FRONT view, centred, about 55% of the canvas height, looking straight at the viewer.
- Pose: Standing, arms: left arm across his belly supporting his right elbow, right hand on his chin. Weight on one leg.
- Expression: Suspicious and wise: one eye squinted almost shut, the other eye open looking sideways at the viewer, one eyebrow raised high, mouth a small sceptical flat line.
- Action: Asking himself where the money really comes from.
- Objects: None.
- Placement: Feet at about 75% of the canvas height. Upper 25% empty.

LAYOUT — Keep every element fully inside the canvas with at least 8% white margin on all sides. Elements must not overlap unless the scene requires contact (holding, touching). Leave the upper 25% of the canvas empty (numbers and text will be added in editing).

DO NOT ADD — no text, no letters, no numbers, no captions, no speech bubbles with words, no logos, no watermark, no signature, no background scenery, no ground plane, no coloured background, no borders, no extra characters, no humans, no human clothing on the characters unless explicitly requested below, no realistic fur, no 3D/CGI look, no photo, no blur, no drop shadow other than the grey oval under the feet, no duplicated limbs, no characters cropped by the image edge. Also: no question marks, no money, no second character.
```
