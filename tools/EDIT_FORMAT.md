# Format `edit.json` (moteur `tools/render.py`)

Repère : **1080×1920**, origine en haut à gauche. Temps des calques **relatifs au début de la scène**. Chemins relatifs au dossier du `edit.json`.

```json
{
  "fps": 30,
  "background": "white",
  "audio": "../../voiceovers/<slug>.wav",
  "subtitles": "08_subtitles.srt",
  "subtitles_burn": true,
  "subtitle_style": {"size": 58, "y": 1330, "color": "ink", "stroke": 7},
  "music": {"src": "../../assets/music/xxx.mp3", "gain_db": -24},
  "sfx": [{"t": 1.20, "src": "../../assets/sfx/pop.wav", "gain_db": -14}],
  "duration": null,
  "scenes": [
    {
      "id": 1, "start": 0.00, "end": 2.80,
      "transition_in": "cut",
      "camera": {"zoom_from": 1.0, "zoom_to": 1.06, "focus": [540, 900]},
      "layers": [ ... ]
    }
  ]
}
```

- `duration` : nul = durée de l'audio.
- `music` : optionnelle. Elle est **automatiquement baissée quand la voix parle** (sidechain). −24 dB par défaut.
- La voix est normalisée à **−14 LUFS** (niveau TikTok) avec un limiteur à −1,5 dBTP.

## Scène
| Clé | Valeurs |
|---|---|
| `transition_in` | `cut` (défaut), `fade` / `white` (voile blanc 0,18 s) |
| `transition_dur` | secondes |
| `camera` | `zoom_from`, `zoom_to`, `focus` [x,y] ou `focus_from` / `focus_to` (panoramique) |

## Calques (communs)
| Clé | Rôle |
|---|---|
| `in`, `out` | apparition et disparition (s, relatif scène) ; `out` nul = fin de scène |
| `enter` | `pop` (défaut), `fade`, `slide_left`, `slide_right`, `slide_up`, `slide_down`, `drop` (chute avec rebond), `grow`, `none` |
| `enter_dur`, `enter_offset` | durée (0,3 s) et distance (420 px) d'entrée |
| `exit`, `exit_dur` | `fade`, `pop`, `slide_*` |
| `move` | `{"dx":-300,"dy":0,"from":0.5,"to":2.0}` déplacement (marche, fuite) |
| `bob` | respiration (idle) ; `bob_amp` |
| `wiggle` | balancement comique ; `wiggle_deg`, `wiggle_hz` |
| `shake` | tremblement de choc ; `shake_amp`, `shake_dur` |
| `hop` | sautille (joie) ; `hop_amp`, `hop_period` |
| `pulse` | battement de mise en évidence |
| `rotate` | rotation fixe (degrés) |

## Types de calques
- **`image`** : `src`, `x`, `y`, `h` (hauteur px) ou `w`, `anchor` (`center` / `bottom` = pieds sur y), `flip` (miroir).
- **`text`** : `text`, `size`, `weight` (600/700/800), `color`, `stroke`, `max_w`, `reveal: "words"` + `word_dur` (mot par mot).
- **`counter`** : chiffre qui défile. `from`, `to`, `prefix`, `suffix`, `decimals`, `count_dur`, `color`, `size`.
- **`arrow`** : `from` [x,y], `to` [x,y], `color`, `width`. Elle se dessine progressivement.
- **`box`** : cadre carré. `w`, `h`, `label` (étiquette au-dessus), `color`, `fill`.
- **`circle`** : entoure un élément (tracé progressif). `r`, `color`, `width`.
- **`cross`** : croix rouge qui se trace (« faux », « annulé »). `size`, `color`, `width`.

## Commandes
```bash
python3 tools/render.py projects/<slug>/edit.json --frames 1,5.5,12   # images de contrôle
python3 tools/render.py projects/<slug>/edit.json --preview            # 540x960 15 i/s, rapide
python3 tools/render.py projects/<slug>/edit.json                      # export final -> exports/<slug>.mp4
```

Les calques dont l'image n'existe pas encore font échouer le rendu. Tant que les images ne sont pas générées, lance `tools/placeholders.py` pour créer des cartes provisoires et produire une animatique.
