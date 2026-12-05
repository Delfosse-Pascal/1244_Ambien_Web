# Ambien — site statique local

<!-- bloc-github:debut -->
> 📦 **Dépôt GitHub de la collection « 1244_Ambien_Web »** — fichiers texte uniquement ; les médias restent sur le site.

- 🌐 **Site en ligne** : <https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/1244_Ambien_Web/index.html>
- 💾 **En local** : copiez le dossier complet (avec les médias) et double-cliquez sur `index.html`.

## 📁 Contenu du dossier

| Dossier | Contenu (premier niveau) |
|---|---|
| racine | HTML : 1 · sous-dossiers (non versionnés) : 3 |
| `_site/` | HTML : 1 · code : 6 · sous-dossiers (non versionnés) : 2 |
| `Ambien/` | sous-dossiers (non versionnés) : 3 |
| `musique/` | HTML : 1 · images : 3 · audio : 9 |

## 🚫 Ce que ce dépôt GitHub contient (et ne contient pas)

- Seuls les **fichiers texte** (HTML, CSS, JS, JSON, Markdown, TXT, scripts) de la racine et des sous-dossiers directs sont versionnés, 10 Mo maximum par fichier.
- **Ne sont pas versionnés** : images, audio, vidéos, polices, curseurs, PDF et ebooks, archives, exécutables, ainsi que tous les sous-dossiers de 2e niveau et plus.
- Un clone du dépôt ne contient donc pas les médias : la consultation complète se fait en ligne ou avec une copie locale du dossier.
<!-- bloc-github:fin -->


Site HTML/CSS/JS pur, sans framework ni build, qui présente les matériaux **Ambien** (1 244 images WebP) et la **musique** (9 MP3).
Il fonctionne hors-ligne par simple double-clic sur `index.html`.

## Structure

```
/index.html                         ← accueil : présentation, « Les dossiers », « Copeaux de pellicule »
/Ambien/Ambien_64_WEBP/index.html   ← catégorie 64 px   (74 images, 2 pages)
/Ambien/Ambien_128_WEBP/index.html  ← catégorie 128 px  (602 images, 13 pages)
/Ambien/Ambien_2048_WEBP/index.html ← catégorie 2048 px (568 images, 12 pages)
/<catégorie>/page-2.html …          ← pagination, 50 médias par page
/musique/index.html                 ← les 9 morceaux (liste avec disque vinyle)
/_site/site.css                     ← styles communs : 23 thèmes, menus, grilles, curseur, lightbox
/_site/site.js                      ← menus, thèmes, polices, lightbox, pellicules, curseur
/_site/donnees.js                   ← données de la pellicule défilante (générées)
/_site/lecteur.js                   ← logique commune des lecteurs (musique, et vidéo si besoin)
/_site/musique.html                 ← lecteur audio (fenêtre indépendante)
/_site/miniatures/                  ← réductions 384 px des images 2048 px (grilles et pellicules)
/_site/durees.json                  ← cache des durées (ffprobe)
/_site/generer.py                   ← générateur, relançable
/_site/tests/                       ← banc de test Chrome (banc.mjs), contrôle des liens, captures
```

Les médias ne sont jamais modifiés, déplacés ni renommés. Les trois captures d’exemple de `musique/` (`curseur voulu.jpg`, `theme.jpg`, `pellicule defilante automatiquement.jpg`) sont ignorées.

## Ouvrir le site

- Double-cliquez sur `index.html`. Navigateurs conseillés : Chrome, Edge ou Firefox récents.
- **Autorisez les fenêtres pop-up** pour ce site : le lecteur Musique s’ouvre dans sa propre fenêtre. Si elles sont bloquées, un message l’indique.

## Fonctionnalités

- **Menus** : réseaux sociaux, menu du site distant, puis la barre de boutons en pilules, tous centrés.
- **♫ Musique** : ouvre le lecteur dans une fenêtre à part. La musique continue pendant que vous changez de page ; un nouveau clic ne recharge pas le lecteur.
- **▶ Vidéos à la suite** : absent, car le site ne contient aucune vidéo. Si vous ajoutez des vidéos (mp4, webm, mov) puis relancez `generer.py`, le bouton et `_site/videos.html` sont recréés automatiquement.
- **Aa Police** : 9 polices disponibles hors-ligne sous Windows (Calligraphie, Georgia, Segoe UI, Cambria, Palatino Linotype, Trebuchet MS, Garamond, Verdana, Consolas). Mémorisée.
- **◐ Thèmes** : 23 ambiances avec aperçu réel. Échap ou un clic à côté ferme le panneau. Mémorisé. Au premier chargement, le thème suit le réglage clair/sombre du système.
- Thème et police changent en direct dans toutes les pages et fenêtres ouvertes, lecteurs compris.
- **Curseur animé** : anneau rouge néon en pointillés, point central, traînée de particules ; doré au survol des liens et boutons.
- **Pellicules** : « Copeaux de pellicule » sur l’accueil (24 rendus, molette et flèches), et un défilé automatique de 44 miniatures en bas de chaque page (pause au survol).
- **Visionneuse (lightbox)** : clic sur une image, flèches ← → , compteur, nom et dimensions, Échap pour fermer.
- **Galeries** : 6 mises en page en rotation (grille, colonnes, pellicule horizontale, mosaïque, colonnes décalées, tuiles serrées). Taille, dimensions et durée sous chaque média.
- **Ordre** : du plus long au plus court (durée réelle) pour la musique ; les images, sans durée, sont par ordre alphabétique.
- **Lecteurs** : lecture/pause, précédent/suivant, barre de progression, 🔀 aléatoire **pondéré par la durée** (jamais deux fois de suite le même), 🔁 répétition, enchaînement automatique, **volume 100 % par défaut et mémorisé**, aucun démarrage automatique.
- Respect de `prefers-reduced-motion` : animations coupées, pas de traînée.

## Ressources externes et hors-ligne

Chaque page charge depuis `filedn.eu` : favicon, `style.css`, `basedusite.css`, `script.js`, `menu.js` (tous en `defer`). Nos fichiers `_site/` passent après et ont le dernier mot. Sans Internet, le site reste identique et fonctionnel ; seul le menu distant `nav.menu` est absent.

Correction de `menu.js` : il insère son `<nav class="menu">` **dans** le premier `<header>` (notre barre d’outils). `site.js` le ressort au chargement (puis au `load` et 800 ms après) pour obtenir l’ordre : menu social → menu distant → barre d’outils. Les styles distants (fond bleu, boutons verts, marges) sont écrasés.

## Régénérer après ajout de médias

```
python _site\generer.py
```

- Il faut **ffmpeg** et **ffprobe** dans le PATH, et **Pillow** (`pip install pillow`).
- Il scanne les dossiers, mesure les durées (cache `durees.json`), crée les miniatures manquantes, écrit toutes les pages, `donnees.js` et les deux lecteurs, puis affiche le tableau de contraste des 23 thèmes.
- Titres des catégories : dictionnaire `TITRES` en tête de `generer.py` (ex. `"Ambien/Ambien_64_WEBP": "Ambien 64 px"`).

## Vérifier

```
python _site\tests\verifier_liens.py
node _site\tests\banc.mjs
```

`verifier_liens.py` contrôle chaque lien, image et ancre. `banc.mjs` pilote Chrome headless (Node 22+) : centrage, boutons, lecteurs, lightbox, pellicules, curseur, passe hors-ligne ; captures dans `_site/tests/captures/`.
