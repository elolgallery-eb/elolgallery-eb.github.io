# CinePlan

CinePlan est une page web qui vous aide à **planifier vos sorties cinéma dans une même journée** :
vous choisissez un cinéma (UGC, Gaumont-Pathé ou MK2) et une date, vous cochez un ou plusieurs
films à l'affiche, et l'application vous propose les **3 meilleurs plans de séances**, classés par
**temps d'attente minimal** entre les films, **sans chevauchement**.

L'application repose sur **deux couches** :

- une **page front-end** unique (`cineplan.html`) qui gère l'affichage, la sélection et le calcul
  des plannings ;
- un **petit serveur local** (`serveur.py`) qui sert la page et **relaie** les appels vers les
  sites d'UGC, de Pathé et de MK2, là où le navigateur se heurterait au blocage CORS et aux
  en-têtes spécifiques.

Il n'y a **aucune dépendance externe** : le serveur n'utilise que la bibliothèque standard de
Python 3.

---

## Contenu du dépôt

| Fichier | Rôle |
|---|---|
| `cineplan.html` | Toute l'interface et la logique de calcul (HTML + CSS + JS dans un seul fichier). |
| `index.html` | Petite page de redirection vers `cineplan.html` (sert de racine en hébergement statique). |
| `serveur.py` | Serveur HTTP local : sert la page et fait le proxy vers UGC / Pathé / MK2. |
| `ugc-cinemas.json` | Liste des cinémas UGC (id, nom, ville), servie par le serveur local en local et par le CDN en web. |
| `functions/` | **Pages Functions** Cloudflare : le proxy web, équivalent des routes `/proxy/…` de `serveur.py`. |
| `lancer.sh` | Script d'un clic (macOS / Linux) : démarre le serveur s'il n'est pas lancé, puis ouvre la page. |
| `lancer.bat` | Équivalent de `lancer.sh` pour Windows (double-clic ou invite de commandes). |
| `serveur.log` | Journal du serveur (créé par `lancer.sh` / `lancer.bat`). |

---

## Démarrage rapide

Après avoir installé Python 3 (voir « Installation par plateforme » ci-dessous) :

- **macOS / Linux** : `./lancer.sh`
- **Windows** : double-cliquer sur `lancer.bat` (ou `lancer.bat` dans une invite de commandes)

Le lanceur démarre le serveur s'il ne tourne pas, puis ouvre `http://localhost:8000/`
dans votre navigateur.

### En manuel

```bash
python3 serveur.py          # port 8000 par défaut
python3 serveur.py 9000     # pour utiliser un autre port
```

Puis ouvrir `http://localhost:8000/` dans le navigateur.

> **Important** : la page ne fonctionne que **servie par `serveur.py`**. Si vous ouvrez le
> fichier `cineplan.html` directement (double-clic, adresse `file://`), un garde-fou détecte la
> situation : s'il parvient à joindre le serveur, il redirige vers `http://localhost:8000/` ;
> sinon il affiche une bannière indiquant de lancer `./lancer.sh`.

### Arrêter le serveur

- Lancé dans un terminal : **Ctrl+C**.
- Lancé par `lancer.sh` : `pkill -f "serveur.py"` (ou fermer la fenêtre du terminal ne suffit
  pas, le processus a été placé en arrière-plan avec `nohup`).

---

## Version web (Cloudflare Pages)

Le dépôt contient aussi une **version web** hébergée sur
[Cloudflare Pages](https://pages.cloudflare.com) : aucune installation, accessible depuis
n'importe quel navigateur (y compris iPhone).

### Comment ça marche

- Les fichiers statiques (`cineplan.html`, `index.html`, `ugc-cinemas.json`) sont servis par
  le CDN Cloudflare ; `index.html` redirige vers `cineplan.html`.
- Le dossier `functions/` contient des **Pages Functions** qui reproduisent le proxy de
  `serveur.py` (routes `/proxy/ugc`, `/proxy/pathe/…`, `/proxy/mk2/…`), avec le même cache
  de 10 minutes. Elles tournent sur le **même domaine** que la page : pas de problème CORS.
- Le bouton « 🌐 Service d'accès réseau » est masqué en version web (il ne pilote que le
  serveur local).

### Mise en place (une seule fois)

1. Pousser le dépôt sur GitHub (branche `main`).
2. Dans le [tableau de bord Cloudflare](https://dash.cloudflare.com) : **Workers & Pages** →
   **Create** → **Pages** → **Connect to Git** → choisir le dépôt.
3. Réglages de build :
   - **Framework preset** : `None`
   - **Build command** : `exit 0` (indispensable pour que les Pages Functions soient
     compilées ; « Disable builds » les désactiverait)
   - **Build output directory** : `/`
4. **Save and Deploy**.

### Mise à jour

Chaque `git push` sur `main` déclenche un nouveau déploiement automatique. L'URL est de la
forme `https://<nom-du-projet>.pages.dev/`.

> **Note** : le plan gratuit de Cloudflare inclut 100 000 requêtes/jour pour les Pages
> Functions — largement suffisant pour un usage personnel.

---

## Installation par plateforme

CinePlan n'a qu'un seul prérequis : **Python 3** (version 3.8 ou supérieure). Aucune bibliothèque
à installer (`pip install` inutile), aucune base de données.

### Windows

1. **Installer Python 3** (choisissez l'une des deux méthodes) :
   - **Microsoft Store** : cherchez « Python 3.13 » (ou la version la plus récente) et
     installez-le ;
   - **python.org** : téléchargez l'installeur Windows 64 bits et, à la première écran,
     **cochez « Add python.exe to PATH »** avant d'installer.
2. **Vérifier** dans une invite de commandes (PowerShell ou `cmd`) :
   ```bat
   python --version
   ```
   (sur Windows, la commande est `python`, parfois `py` ; `python3` ne fonctionne pas toujours.)
3. **Lancer** — double-cliquer sur **`lancer.bat`** (ou, depuis une invite de commandes :
   ```bat
   cd C:\chemin\vers\cineplan
   lancer.bat
   ```
   ). Le script détecte si le serveur tourne déjà, le démarre sinon (en arrière-plan, dans une
   console minimisée), puis ouvre la page.
4. Le script ouvre **http://localhost:8000/** dans le navigateur par défaut.
5. Pour arrêter : dans la **barre des tâches**, repérer la console minimisée
   « CinePlan serveur », l'ouvrir et appuyer sur **Ctrl+C** (ou fermer la fenêtre).
   Alternative depuis PowerShell :
   ```powershell
   taskkill /f /im python.exe
   ```
   (attention : cette commande arrête *tous* les processus Python de la machine — à réserver à
   un usage dédié).

> Lancer en manuel (sans le script) : `python serveur.py` dans une console, puis ouvrir
> http://localhost:8000/ manuellement. Pour arrêter : **Ctrl+C** dans cette console.
> Le `lancer.bat` cherche la commande Python dans cet ordre : `python`, `py`, `python3`.
> `lancer.sh` (bash) reste utilisable sous **Git Bash** ou **WSL** si vous préférez.

> **Pare-feu** : le serveur écoute sur le réseau local (pour l'accès depuis un téléphone, voir
> « iPhone / mobile » ci-dessous). Si Windows propose d'autoriser l'application sur le réseau
> **privé**, acceptez — sinon l'iPhone ne pourra pas la joindre. L'usage reste confidentiel :
> seules les machines du même réseau local y ont accès.

### macOS

1. **Installer Python 3** (les versions récentes de macOS n'en embarquent pas) :
   - **Homebrew** : `brew install python` ;
   - **python.org** : téléchargez l'installeur macOS et suivez les étapes.
2. **Vérifier** dans le terminal :
   ```bash
   python3 --version
   ```
   Si la première exécution déclenche l'installation des « Command Line Tools » Apple,
   confirmez — c'est normal.
3. **Lancer** depuis le dossier du projet (le script d'un clic fonctionne tel quel, bash est
   fourni par macOS) :
   ```bash
   cd /chemin/vers/cineplan
   ./lancer.sh
   ```
   …ou en manuel :
   ```bash
   python3 serveur.py
   ```
4. Le script ouvre automatiquement **http://localhost:8000/** ; en manuel, saisissez cette
   adresse dans le navigateur.
5. Pour arrêter : **Ctrl+C** (lancé dans le terminal) ou
   `pkill -f "serveur.py"` (lancé par `lancer.sh`).

> **Pare-feu** : le serveur écoute sur le réseau local (pour l'accès depuis un téléphone, voir
> « iPhone / mobile » ci-dessous). macOS vous demandera peut-être d'autoriser Python à « accepter
> les connexions entrantes » — acceptez si vous voulez y accéder depuis un iPhone.

### Linux (Ubuntu / Debian)

1. **Installer Python 3** (souvent déjà présent) :
   ```bash
   sudo apt update && sudo apt install -y python3
   ```
2. **Vérifier** :
   ```bash
   python3 --version
   ```
3. **Lancer** (bash est fourni par la distribution) :
   ```bash
   cd /chemin/vers/cineplan
   ./lancer.sh
   ```
   …ou en manuel : `python3 serveur.py`.
4. Le script ouvre **http://localhost:8000/** ; en manuel, saisissez cette adresse.
5. Pour arrêter : **Ctrl+C** (lancé dans le terminal) ou `pkill -f "serveur.py"`
   (lancé par `lancer.sh`).

> **Pare-feu** : le serveur écoute sur le réseau local (pour l'accès depuis un téléphone, voir
> « iPhone / mobile » ci-dessous). Si `ufw` ou `firewalld` sont actifs, autorisez le port :
> `sudo ufw allow from 192.168.0.0/16 to any port 8000` (ou autorisez le port dans `firewalld`).

### iPhone / mobile (iOS)

L'iPhone ne peut pas faire tourner le serveur Python (pas d'installation de Python possible
sur iOS) : c'est **votre ordinateur qui sert la page**, et l'iPhone vient s'y connecter.

1. **Lancer le serveur** sur l'ordinateur (comme ci-dessus) et ouvrir
   `http://localhost:8000/` dans le navigateur de l'ordinateur.
2. **Activer le service d'accès réseau** : en bas de la page, le bouton
   **« 🌐 Service d'accès réseau »** est **désactivé par défaut** (seul l'ordinateur peut
   ouvrir la page). Le toucher : il passe à « activé » et affiche l'adresse à ouvrir sur le
   téléphone, `http://<ip-de-l'ordinateur>:8000/`.
3. **Mettre l'iPhone et l'ordinateur sur le même Wi-Fi.** C'est indispensable : `localhost`
   désigne *la machine elle-même*, donc sur l'iPhone il ne faut **jamais** taper
   `http://localhost:8000/`.
4. **Ouvrir Safari** sur l'iPhone et saisir l'adresse affichée sous le bouton
   (ex. `http://192.168.1.42:8000/`).
5. **Astuce « application »** : dans Safari, toucher l'icône **Partager** (carré avec une flèche)
   puis **« Sur l'écran d'accueil »**. La page s'ouvre ensuite en plein écran, comme une
   application, avec son icône. Les cinémas favoris (étoile `★`) sont conservés : ils sont
   mémorisés dans le `localStorage` de Safari, par appareil.
6. **Quand vous avez fini**, désactivez le service avec le même bouton (sur l'ordinateur ou
   l'iPhone) : les connexions distantes sont de nouveau refusées.
7. Si l'accès est refusé alors que le service est activé, c'est le pare-feu de l'ordinateur :
   voir les notes « Pare-feu » de la section Windows / macOS / Linux ci-dessus.

> **Sécurité** : *tant qu'il est activé*, le serveur est accessible à toute machine du même
> réseau local (pas au-delà, pas depuis Internet). Il ne fait que servir la page et relayer
> des lectures publiques — aucune donnée personnelle n'y transite. Sur un réseau d'entreprise
> ou un Wi-Fi public, évitez de l'utiliser ainsi. Par défaut il est **désactivé**, et on ne
> peut pas le réactiver à distance (le bouton ne répond que depuis l'ordinateur).
>
> **IP de l'ordinateur** : si elle n'est pas affichée ou a changé (reconnexion Wi-Fi), la
> retrouver avec `ipconfig` (Windows), `ifconfig` (macOS) ou `hostname -I` (Linux) : c'est
> l'adresse de type `192.168.x.x` de la connexion Wi-Fi.

### En résumé

| | Windows | macOS | Linux (Ubuntu/Debian) |
|---|---|---|---|
| Python | `python` (Store ou python.org) | `python3` (Homebrew ou python.org) | `python3` (`sudo apt install python3`) |
| Lancement rapide | `lancer.bat` (double-clic) | `./lancer.sh` | `./lancer.sh` |
| Lancement manuel | `python serveur.py` + ouvrir l'URL | `python3 serveur.py` | `python3 serveur.py` |
| Arrêt | Fermer la console « CinePlan serveur » / `taskkill /f /im python.exe` | Ctrl+C / `pkill -f "serveur.py"` | Ctrl+C / `pkill -f "serveur.py"` |
| Port | 8000 (modifiable : `python serveur.py 9000`) | 8000 (modifiable : `python3 serveur.py 9000`) | 8000 (modifiable : `python3 serveur.py 9000`) |

---

## Comment l'application fonctionne (du point de vue de l'utilisateur)

1. **Choisir un cinéma** — un seul menu déroulant regroupant les trois réseaux :
   - **UGC** (cinémas issus de `ugc-cinemas.json`) ;
   - **Gaumont-Pathé** (les cinémas Pathé, dont les anciens cinémas Gaumont, récupérés depuis
     l'API publique de `pathe.fr`) ;
   - **MK2 (Paris)** (les 12 cinémas du réseau MK2 Paris, récupérés depuis l'API Vista de MK2).
     Seuls les cinémas parisiens sont disponibles : l'API du site national `mk2.fr` n'est pas
     joignable depuis ce serveur.

   **Recherche** : au-dessus du menu, une boîte de recherche filtre les cinémas à la frappe,
   par nom ou par ville, sans distinguer la casse ni les accents (« saint etienne » retrouve
   « Saint-Étienne »). Le cinéma déjà sélectionné et le choix « — Sélectionnez un cinéma — »
   restent visibles pendant la recherche ; les groupes sans résultat sont masqués.

   **Cinémas favoris** : le bouton étoile `☆` à droite du menu ajoute le cinéma sélectionné à une
   liste de favoris ; il passe à `★` (or) pour l'en retirer. Les favoris remontent en tête du menu
   dans un groupe dédié « ★ Favoris », dans l'ordre d'ajout, et ne figurent plus dans les groupes
   UGC / Pathé (pas de doublon). La liste est **persistée dans le `localStorage` du navigateur**
   (donc par navigateur et par machine) : elle survit au rechargement de la page.
2. **Choisir une date** — la date du jour par défaut ; le planning se construit sur cette journée.
3. **Appliquer des filtres de séances** — trois cases à cocher :
   - **VF** et **VOST** : les versions de doublage prises en compte ;
   - **IMAX / 4DX / Dolby** : concerne Pathé (IMAX/4DX/Dolby) et MK2 (Dolby Atmos). Ne concerne
     pas UGC (réseau qui ne publie pas ces informations).
   Une séance n'est retenue pour le planning que si sa version est cochée **et** (si elle est en
   format premium) que le filtre premium est aussi coché.
4. **Sélectionner des films** — les films à l'affiche s'affichent en cartes (affiche, titre,
   genres, durée et puces des séances autorisées). On coche un ou plusieurs films.
5. **Générer le planning** — le bouton « Générer mon planning » affiche les 3 meilleurs plans.

Chaque **plan** propose, pour chaque film, une séance avec :
- l'heure de **début et de fin réelles** de projection (pas une durée théorique) ;
- la version (VF / VOST), le format premium le cas échéant, et la salle ;
- l'**attente** avant le film suivant ;
- en pied de plan : la durée totale de la journée (films + attentes) et l'heure de fin.

---

## L'algorithme de planning

Le cœur du calcul est la fonction `calculerPlans` dans `cineplan.html`. Principe :

1. **Filtrage** — pour chaque film sélectionné, on ne garde que les séances autorisées par les
   filtres VF / VOST / premium.
2. **Énumération** — on construit le **produit cartésien** d'une séance par film (toutes les
   combinaisons possibles de séances).
3. **Tri et test de chevauchement** — chaque combinaison est triée par heure de départ. On
   vérifie que **aucune séance ne démarre avant la fin de la précédente** (la fin utilisée est
   l'heure de fin réelle communiquée par le réseau). Toute combinaison avec chevauchement est
   écartée.
4. **Score** — pour chaque combinaison valide, on cumule le **temps d'attente total** (somme des
   écarts entre la fin d'un film et le début du suivant).
5. **Classement** — les plans valides sont triés par attente croissante, puis par fin de journée
   la plus tôt, et on ne conserve que les **3 meilleurs**.

> Le nombre de combinaisons est le produit du nombre de séances de chaque film. Pour des
> multiplexes classiques (une dizaine de séances par film, quelques films cochés), le calcul est
> instantané.

---

## Le serveur (`serveur.py`) en détail

Le serveur est écrit en **Python 3, sans aucune dépendance externe** (uniquement la
bibliothèque standard : `http.server`, `urllib`, `threading`, etc.).

### Pourquoi un serveur intermédiaire ?

Le navigateur ne peut pas interroger directement `ugc.fr` et `pathe.fr` :

- **blocage CORS** : ces sites n'autorisent pas les appels cross-origin depuis une page locale ;
- **en-têtes spécifiques** : l'API de Pathé ne répond que dans des conditions précises d'en-tête
  `User-Agent`.

Le serveur local, lui, est sur la même origine que la page et peut envoyer n'importe quel
en-tête. Il fait donc le **relai**.

### Les routes

| Route | Ce qu'elle fait |
|---|---|
| `GET /` (ou `/cineplan.html`) | Renvoie la page principale. |
| `GET /api/ugc-cinemas` (ou `/ugc-cinemas.json`) | Renvoie `ugc-cinemas.json` (liste des cinémas UGC). La route `/ugc-cinemas.json` est le même chemin qu'en version web. |
| `GET /proxy/ugc?cinemaId=<id>&date=<aaaa-mm-jj>` | Relaye vers l'endpoint UGC et renvoie le fragment HTML du programme. |
| `GET /proxy/pathe/<chemin>?…` | Relaye vers `https://www.pathe.fr/api/<chemin>` et renvoie le JSON. |
| `GET /proxy/mk2/<chemin>?…` | Relaye vers `https://prod-paris-cf.api.mk2.com/<chemin>` (API Vista de MK2, réseau Paris). |
| `GET /api/reseau` | État du service d'accès réseau (`actif`, `ip`, `port`). |
| `POST /api/reseau` | Active / désactive le service d'accès réseau (corps `{"actif": true}` ou `false`). |

Toute autre route renvoie `404` ; toute méthode autre que `GET`/`POST` renvoie `405`.

**Service d'accès réseau** : le serveur écoute sur toutes les interfaces, mais par défaut il ne
répond qu'aux connexions locales (`127.0.0.1`, `::1`) — les connexions venues du réseau reçoivent
une `403`. Le bouton « 🌐 Service d'accès réseau » de la page (qui appelle `POST /api/reseau`)
lève ce verrou pour permettre l'accès depuis un iPhone ou une tablette du même Wi-Fi. Le verrou
est remis au redémarrage du serveur, et on ne peut pas réactiver le service à distance.

### Spécificités par réseau

**UGC** — l'endpoint appelé est :

```
https://www.ugc.fr/showingsCinemaAjaxAction!getShowingsForCinemaPage.action?cinemaId=<id>&date=<date>
```

Il renvoie un **fragment HTML** (celui que le site utilise pour ses propres pages). La page le
parsing ensuite avec `DOMParser`. On l'appelle avec un `User-Agent` de type navigateur.

**Pathé** — l'API JSON publique se trouve sous `https://www.pathe.fr/api/`.
**Point important** : elle ne répond correctement que si l'en-tête `User-Agent` est **vide**. Le
serveur l'envoie donc vide. La page utilise notamment :

- `GET /api/cinemas` — la liste des cinémas Pathé ;
- `GET /api/shows?date=<date>` — le catalogue national des films d'une date ;
- `GET /api/show/<slug>/showtimes/<slugCinema>/<date>` — les séances d'un film dans un cinéma ;
- `GET /api/show/<slug>` — les détails d'un film (durée, genres, affiche).

> Comme Pathé n'offre pas d'endpoint « programme d'un cinéma » tout prêt, la page reconstruit le
> programme d'un cinéma donné en interrogeant le catalogue national puis, film par film (appels
> **bornés en parallèle**, avec compteur de progression), les séances dans le cinéma choisi. C'est
> ce qui explique le petit temps de chargement la première fois pour une date/cinéma.

**MK2** — l'API JSON (système *Vista*) est servie par `https://prod-paris-cf.api.mk2.com`.
Elle répond avec un `User-Agent` de type navigateur. La page utilise :

- `GET /cinemas` — la liste des cinémas MK2 (réseau **Paris**, 12 salles) ;
- `GET /films` — le catalogue des films (durée `runTime`, genres, affiche `graphicUrl`, et
  `nextSessionDateByCinema` : la date de la prochaine séance **par cinéma**) ;
- `GET /films/<slug>/sessions` — toutes les séances d'un film (tous cinémas, toutes dates).

> Deux particularités :
> - Le champ `showTime` des séances porte un suffixe `Z` (UTC) mais contient en réalité
>   l'**heure locale** de projection — le site MK2 lui-même l'affiche sans conversion. La page
>   extrait donc `HH:MM` directement, sans changement de fuseau.
> - L'API ne renvoie pas d'heure de fin de séance : la page l'**estime** en ajoutant la durée
>   du film (`runTime`) à l'heure de début.
>
> L'API ne couvre que le **réseau MK2 Paris** : l'hôte d'API du site national `mk2.fr` n'est pas
> joignable depuis ce serveur, seuls les 12 cinémas parisiens sont donc proposés (groupe
> « MK2 (Paris) » du menu).

### Validation et sécurité

- Les paramètres `cinemaId` (chiffres) et `date` (format `aaaa-mm-jj`) de la route UGC sont
  **validés strictement** avant tout appel amont.
- Le chemin de la route Pathé est restreint à des segments simples (lettres, chiffres, tirets,
  accolades) et **interdit tout `..`** ou slash de début (anti path-traversal).
- En cas d'erreur amont (403, 500…) ou de problème réseau, le serveur renvoie une **502** avec un
  message JSON explicite plutôt que de faire planter la page.

### Cache

Pour éviter de marteler les sites en amont, les réponses sont **mises en cache en mémoire pendant
10 minutes** (600 s), protégées par un verrou (le serveur est multi-thread). Les programmes
cinéma ne changent pas à la minute, donc ce cache n'a pas d'impact perceptible.

### Multi-threading

`ThreadingHTTPServer` gère chaque requête dans un thread distinct : indispensable quand la page
lance une dizaine d'appels en parallèle (reconstitution du programme Pathé).

### En-tête CORS

Le serveur renvoie `Access-Control-Allow-Origin: *`. Cela autorise la **sonde** effectuée par la
page quand elle est ouverte en `file://` (le garde-fou) à vérifier si le serveur est vivant avant
de rediriger.

---

## Le script `lancer.sh`

Le navigateur **ne peut pas** démarrer un processus local (restriction de sécurité). Ce script
remplace ce geste :

1. Il se place dans son propre dossier (fonctionne depuis n'importe où).
2. Il teste si le serveur répond déjà sur le port 8000 :
   - **oui** → il ne relance rien ;
   - **non** → il démarre `python3 serveur.py 8000` en arrière-plan (`nohup`, journal dans
     `serveur.log`) et attend qu'il réponde.
3. Il ouvre `http://localhost:8000/` avec l'outil d'ouverture du bureau (`xdg-open`, avec
   replis).

---

## Garde-fou `file://` dans `cineplan.html`

Si la page est ouverte en direct comme fichier (plutôt que via `http://localhost:8000/`) :

- la page **sonde** `http://localhost:8000/api/ugc-cinemas` (délai de 2 s) ;
- si le serveur répond → **redirection** vers `http://localhost:8000/` ;
- sinon → affichage de la **bannière** « Impossible de joindre le serveur local » avec l'invite de
  lancer `./lancer.sh`.

---

## Structure des données (côté page)

Un **film à l'affiche** est représenté ainsi :

```js
{
  id,                  // identifiant chez le réseau
  titre,
  genres,              // chaîne, ex. "Drame" ou "Famille, Comédie, Animation"
  dureeTexte,          // ex. "1h42"
  affiche,             // URL de l'affiche (ou null → pastille de repli)
  seances: [
    {
      debut,           // "HH:MM"
      fin,             // "HH:MM" (heure de fin réelle de projection)
      version,         // "VF" | "VOST"
      premium,         // true si IMAX/4DX/Dolby
      premiumLabel,    // "IMAX" | "4DX" | "DOLBY" | null
      salle            // "Salle 3" | null
    }
  ]
}
```

Un **plan** est une liste ordonnée de séances (une par film) avec le temps d'attente total
calculé et les bornes de la journée (premier début, dernière fin).

---

## Limites connues et points de vigilance

- **UGC, pas de formats premium** : l'endpoint UGC ne publie pas les informations IMAX / 4DX /
  Dolby ; le filtre premium ne s'applique donc qu'à Pathé et MK2 (signalé dans l'interface).
- **MK2, Paris seulement** : l'API jointe (`prod-paris-cf.api.mk2.com`) couvre les 12 cinémas du
  réseau MK2 Paris. Le site national `mk2.fr` (et son API) n'est pas joignable depuis ce serveur,
  d'où l'absence des cinémas MK2 de province.
- **MK2, heure de fin estimée** : l'API ne renvoie pas l'heure de fin de séance ; elle est
  calculée en ajoutant la durée du film à l'heure de début (un court interstice d'introduction
  peut la décaler d'un ou deux minutes).
- **Fraîcheur des données** : les horaires proviennent directement des sites des réseaux et sont
  mis en cache 10 min côté serveur. En cas de modification de dernière minute, rechargez la page.
- **Fiabilité des sites amont** : UGC, Pathé et MK2 ne sont pas affiliés à ce projet et peuvent
  changer leurs sites à tout moment. En cas de 502, c'est l'amont qui a posé problème ;
  réessayez plus tard.
- **Liste UGC** : `ugc-cinemas.json` est une copie d'une liste publique. Un nouveau cinéma UGC
  peut y manquer ; il suffit d'ajouter une entrée `{ "id": "…", "nom": "…", "ville": "…" }`.
- **Port** : par défaut 8000. Si le port est occupé, utilisez-en un autre
  (`python3 serveur.py 9000` ou en adaptant `lancer.sh`), puis ajustez l'URL du garde-fou dans
  `cineplan.html` si vous ouvrez le fichier en `file://`.
- **Accès réseau local** : par défaut, le serveur ne répond qu'à l'ordinateur lui-même
  (127.0.0.1). L'accès depuis un téléphone (voir « iPhone / mobile ») s'active avec le bouton
  « 🌐 Service d'accès réseau » de la page, qui reste désactivé au redémarrage du serveur.
  Quand il est actif, le serveur est joignable par toute machine du même réseau Wi-Fi — ce qui
  est l'intention — mais rien ne le rend accessible depuis Internet.

---

## Dépannage rapide

| Symptôme | Cause probable / solution |
|---|---|
| Bannière « Impossible de joindre le serveur local » | Le serveur n'est pas lancé → `./lancer.sh`. |
| Le film s'ouvre sur une page d'erreur du navigateur | Vous avez ouvert `file://` sans serveur → `./lancer.sh`. |
| « site amont momentanément indisponible » pour Pathé ou MK2 | L'API correspondante a renvoyé une erreur → réessayez ; vérifiez la connexion. |
| Chargement Pathé / MK2 long la 1ʳᵉ fois | Normal : reconstitution du programme film par film. Le cache accélère les rechargements. |
| « port 8000 déjà occupé » | Un autre processus utilise le port → `python3 serveur.py 9000`. |
| Un cinéma UGC manque | Ajoutez-le dans `ugc-cinemas.json` puis rechargez. |
| L'iPhone ne trouve pas la page | Le bouton « 🌐 Service d'accès réseau » est-il **activé** ? Même Wi-Fi que l'ordinateur ? Adresse `http://<ip-de-l'ordinateur>:8000/` (pas `localhost`) ? Pare-feu de l'ordinateur (voir « iPhone / mobile »). |
