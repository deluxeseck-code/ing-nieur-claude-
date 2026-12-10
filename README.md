# ing-nieur-claude-

## Page « Créer une vidéo »

`creer.html` est une page de création de vidéos courtes (TikTok, Reels, Shorts) par IA.
Elle est en HTML, CSS et JavaScript, sans dépendance ni étape de build.

Ouvrir `creer.html` dans un navigateur, ou servir le dossier :

```sh
python3 -m http.server 8000   # puis http://localhost:8000/creer.html
```

### Ce que fait la page
- Idée en une phrase, avec contrôle de la saisie et exemples, ou import d'une vidéo d'inspiration (MP4, MOV, WebM, 200 Mo max).
- Style (7 styles), durée et ton.
- Réglages avancés en 4 étapes repliables : Visuel, Script, Voix et son, Intelligences artificielles.
- Coût en crédits calculé en direct, options réservées aux abonnés, achat de packs.
- Bouton « Clap ! » (ou Ctrl + Entrée) qui lance une génération simulée et affiche les données envoyées.
- Thème clair ou sombre, utilisable au clavier et sur mobile.

### Démo uniquement
Crédits, offre et génération sont simulés dans le navigateur (`localStorage`).
Pour brancher un vrai serveur, remplacer `startGeneration()` dans `assets/creer.js` par un appel API qui envoie `buildPayload()`.
Le nom « Tournio » est provisoire : il se change dans `creer.html` et dans la constante `BRAND` de `assets/creer.js`.
