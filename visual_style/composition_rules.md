# Règles de composition (cadre 1080×1920)

## Zones de sécurité TikTok

```
y=0     ┌────────────────────────────┐
        │  zone UI haute (onglets)    │  0–180 px : rien d'important
y=180   ├────────────────────────────┤
        │  CHIFFRES-CLÉS / TITRES     │  220–620 px
        │                            │
        │  ILLUSTRATION              │  450–1200 px  (zone principale)
        │  (personnages + objets)    │
        │                       ┃icô│  droite x>960 : icônes TikTok
y=1200  ├───────────────────────┃nes┤
        │  SOUS-TITRES (centre y≈1330)│  1240–1440 px, largeur ≤ 860 px
y=1440  ├────────────────────────────┤
        │  zone UI basse (pseudo,    │  1440–1920 px : description,
        │  description, musique)     │  rien d'important
y=1920  └────────────────────────────┘
```

- **Marges latérales** : 80 px à gauche, 120 px à droite (icônes).
- **Ligne de sol virtuelle** des personnages : y ≈ 1150 (pieds), réglée par `"anchor":"bottom"` dans `edit.json`.

## Tailles de référence (hauteur à l'écran)
| Élément | Hauteur |
|---|---|
| Oggy seul | 450–650 px |
| Oggy + 1 personnage ou objet | 380–520 px |
| Groupe de 3–4 personnages | 300–420 px (Oggy) |
| Gros plan objet | 500–750 px |
| Chiffre-clé | 90–140 px de corps de texte |
| Marqueur temporel plein écran | 70–90 px |
| Phrase-clé mot par mot | 52–64 px |
| Sous-titres | 54–60 px, graisse 800, contour blanc 7 px |

## Placement
- **Chiffre au-dessus du sujet** qu'il qualifie, centré sur lui.
- **Celui qui parle ou agit** à gauche, **ce qui arrive** à droite (sens de lecture).
- **Flux d'argent** : de gauche (donneur) vers la droite (receveur), flèche `info` ; en rouge si c'est une perte pour le héros.
- **Varier le centre de gravité** d'un plan à l'autre (haut-gauche puis bas-droite…), comme la référence. Ne jamais centrer 5 plans de suite.
- **Un seul point focal** par instant. Si deux éléments, le nouveau est celui qui apparaît (pop) ; l'ancien ne bouge plus.

## Images générées → calques
- Chaque image générée contient **un sujet principal** (personnage + son objet en contact) sur blanc.
- Les éléments qui doivent **apparaître à des moments différents** sont générés **séparément** (image distincte ou objet seul).
- Haut de l'image (25 %) laissé vide : c'est là qu'on ajoute les chiffres.
- Détourage : `tools/prep_image.py` (le blanc extérieur devient transparent, les blancs intérieurs sont gardés).

## Texte à l'écran (jamais dans les images générées)
1. **Chiffre-clé** (vert/rouge) : apparaît sur le mot prononcé (±0,15 s).
2. **Marqueur temporel** (« 45 jours plus tard ») : seul à l'écran ou au-dessus du personnage, 1 à 1,5 s.
3. **Phrase-clé mot par mot** : pour une idée abstraite sans image concrète. 8 mots maximum.
4. **Étiquette** (« Boston, 1920 », « Nouveaux ») : 1 à 3 mots, au-dessus de l'élément.
5. **Sous-titres** : toute la narration, zone basse, 2 lignes maximum, 32 caractères par ligne.
