# JezzBall

Un clone de **JezzBall**, le jeu de réflexion où l'on enferme des balles en traçant des lignes.
Jeu écrit en HTML, CSS et JavaScript pur (aucune dépendance).

## 🎮 Comment jouer

| Action | Contrôle |
|---|---|
| Tracer une ligne | **Clic gauche** / **tap** sur le plateau |
| Changer l'orientation (vertical ↔ horizontal) | **Clic droit** sur le plateau, **Espace**, **Tab** ou le **bouton** du bandeau (↔ / ↕) |

> 💡 Sur mobile, utilisez le bouton doré du bandeau de statistiques pour changer
> l'orientation (pas de clic droit sur tactile).

Le curseur indique l'orientation actuelle du tracé :
- `ew-resize` (↔) : ligne **horizontale**
- `ns-resize` (↕) : ligne **verticale**

## 📜 Règles du jeu

1. **Tracer des lignes** : un clic trace une ligne qui s'étend automatiquement du point cliqué
   jusqu'aux murs ou bords les plus proches. Les lignes ne peuvent être que strictement
   horizontales ou verticales.
2. **Enfermer les balles** : les zones sans balle se remplissent automatiquement (en bleu)
   après chaque tracé (calcul par flood fill sur grille de 5 px).
3. **Vies** : si une balle touche une ligne pendant son animation de tracé,
   la ligne est annulée et vous perdez une vie (3 vies au total).
4. **Niveaux** : chaque niveau validé ajoute une balle supplémentaire.
5. **Victoire** : atteindre 10 balles sur le plateau.

## 📊 Statistiques affichées

- **Surface** : pourcentage de la surface déjà remplie
- **Lignes** : nombre de lignes tracées au niveau actuel
- **Vies** : vies restantes
- **Objectif** : pourcentage de surface à atteindre pour valider le niveau (80 %)

## 🚀 Démarrage

Aucun serveur nécessaire : ouvrir simplement `jezzball.html` dans un navigateur.

```sh
# ou, si vous préférez un serveur local
python3 -m http.server 8000
# puis accéder à http://localhost:8000/jezzball.html
```

## ⚙️ Réglages

Les constantes en haut du script dans `jezzball.html` permettent d'ajuster le jeu :

| Constante | Valeur par défaut | Description |
|---|---|---|
| `WIDTH` / `HEIGHT` | 600 / 400 | Dimensions du plateau (px) |
| `BALL_RADIUS` | 8 | Rayon des balles (px) |
| `BALL_SPEED` | 3 | Vitesse des balles (px / frame) |
| `GOAL_PERCENT` | 80 | Surface à remplir pour valider un niveau (%) |
| `GRID_SIZE` | 5 | Taille d'une case de la grille de calcul (px) |
| `WALL_THICKNESS` | 5 | Épaisseur des murs dessinés (px) |
| `LINE_DURATION` | 0.2 | Durée de l'animation de tracé (secondes) |

## 🏗️ Fonctionnement technique

- **Boucle de jeu** : `requestAnimationFrame` (~60 fps).
- **Physique des balles** : rebonds sur les bords et les murs via réflexion du vecteur
  vitesse par la normale du mur.
- **Tracé automatique** : la ligne part du point cliqué et s'étend des deux côtés jusqu'aux
  murs les plus proches qui couvrent la position du clic (ou aux bords du plateau).
  Une ligne qui traverserait une balle est refusée.
- **Calcul de surface** : flood fill (parcours en largeur, BFS) sur une grille de 5 px.
  Chaque zone connectée ne contenant pas de balle est remplie et comptée.
- **Animation de tracé** : la ligne « jaillit » depuis le centre du clic ; une collision
  avec une balle pendant l'animation annule la ligne et coûte une vie.
