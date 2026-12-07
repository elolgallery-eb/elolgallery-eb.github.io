# 📅 Calendrier du jour

Page web autonome qui affiche, en un coup d'œil, les informations du jour :

- 📅 **La date** — jour de la semaine, jour de l'année, détection de l'année bissextile, et mini calendrier du mois en cours (jour actuel mis en évidence).
- ✨ **La fête du jour** — prénom fêté (source : [fetedujour.fr](https://www.fetedujour.fr)) et dicton populaire du jour (Wikipédia, souvent lié au saint fêté).
- 🌙 **La phase de la lune** — calculée pour Paris (Europe/Paris), avec taux d'illumination et estimation du jour de pleine lune, et fête internationale du jour d'après la liste officielle des Nations Unies (238 journées, 183 dates).
- 🎵 **Nouveautés albums** — classement officiel Deezer des nouveautés albums (top 10).
- 🎬 **Sorties ciné** — nouveautés de la semaine en France (AlloCiné).
- 📜 **Ce jour-là** — événements Disney de ce jour, d'après le portail Disney de Wikipédia.

## Démarrage

Aucune installation requise. Ouvrez simplement le fichier dans un navigateur :

```bash
# Option 1 : ouvrir directement
xdg-open calendrier.html

# Option 2 : serveur local (recommandé pour les cartes en ligne)
python3 -m http.server 8000
# puis ouvrir http://localhost:8000
```

> **Note** : les cartes *Nouveautés albums* (Deezer), *Sorties ciné* (AlloCiné),
> *Ce jour-là* et le *dicton du jour* (Wikipédia, dans la carte Fête du jour)
> nécessitent une connexion internet. Les autres informations (date, fête du
> jour, lune, fête internationale, mini calendrier) sont 100 % autonomes et
> fonctionnent hors ligne.

## Fonctionnement

### Informations autonomes

| Information | Méthode |
|---|---|
| Date | `Date` + `toLocaleDateString("fr-FR")` (bissextile : règle du multiple de 400) |
| Mini calendrier | Génération de la grille du mois via `Date` (même carte que la date) |
| Fête du jour | Table statique `FETES` (366 entrées) |
| Fête internationale | Table statique `JOURS_INTL` (liste officielle des journées internationales de l'ONU, carte lune) |
| Phase de la lune | Calcul synodique (nouvelle lune de référence : 6 janv. 2000, 18 h 14 UTC) |

### Informations en ligne

| Carte | Source | Appel |
|---|---|---|
| Nouveautés albums | API Deezer (`/chart/new_releases/albums`) | via proxy CORS |
| Sorties ciné | AlloCiné (`/film/sorties-semaine/`, HTML parsé) | via proxy CORS |
| Ce jour-là | Portail Disney de Wikipédia (`Portail:Disney/Calendrier/<date>`, wikitext) | direct (CORS activé) |
| Dicton du jour (carte Fête du jour) | API MediaWiki Wikipédia (wikitext de la page du jour, section « Dictons ») | direct (CORS activé) |

Deezer et AlloCiné n'envoient pas d'en-têtes CORS, il est donc impossible de les
appeler directement depuis un navigateur. La page passe par des proxies publics
gratuits avec un mécanisme de repli multi-proxies :

1. `proxy.cors.dev`
2. `api.allorigins.win`

Chaque proxy est essayé 2 fois avec un délai de 15 s avant de passer au suivant.
En cas d'échec total, un bouton **« Réessayer »** est affiché sur la carte.
L'API Wikipédia, elle, autorise les appels directs (CORS `*`), sans proxy ni clé.

## Structure

```
calendrier/
├── calendrier.html   # Page unique (HTML + CSS + JS)
├── .gitignore
└── README.md
```

Le projet est un **fichier HTML autonome** : tout le CSS et le JavaScript sont
intégrés, sans dépendance externe.

## Thème

Palette sombre avec accent doré :

| Variable | Valeur | Usage |
|---|---|---|
| `--bg` | `#0f172a` | Fond principal |
| `--card` | `#1e293b` | Fond des cartes |
| `--accent` | `#fbbf24` | Accent doré (jour actuel, liens) |
| `--text` | `#e2e8f0` | Texte principal |
| `--muted` | `#94a3b8` | Texte secondaire |

## Sources

- [fetedujour.fr](https://www.fetedujour.fr) — prénoms fêtés
- [Deezer API](https://developers.deezer.com/api/chart) — classement nouveautés albums
- [AlloCiné](https://www.allocine.fr/film/sorties-semaine/) — sorties ciné de la semaine
- [Wikipédia — Portail Disney](https://fr.wikipedia.org/wiki/Portail:Disney/Calendrier) — événements Disney de ce jour
- [Wikipédia — API MediaWiki](https://fr.wikipedia.org/w/api.php) (pages de date, section « Dictons ») — dictons populaires du jour

