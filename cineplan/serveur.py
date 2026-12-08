#!/usr/bin/env python3
"""Serveur local de CinePlan.

Sert la page cineplan.html et relaie les appels vers les sites publics
d'UGC et de Pathé (réseau Gaumont-Pathé), ce que le navigateur ne peut
pas faire directement (blocage CORS et en-têtes spécifiques).

Aucune dépendance externe : bibliothèque standard uniquement.

Lancement :
    python3 serveur.py          # port 8000 par défaut
    python3 serveur.py 9000     # port personnalisé

Puis ouvrir http://localhost:8000/ dans le navigateur.

Accès réseau : le serveur écoute sur toutes les interfaces, mais le
service d'accès réseau est désactivé par défaut (les connexions
distantes sont refusées, seul 127.0.0.1 répond). Il s'active avec le
bouton « 🌐 Réseau » de la page, puis un téléphone ou une tablette du
même Wi-Fi peut ouvrir http://<ip-de-la-machine>:8000/.
"""

import json
import os
import re
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# Répertoire du projet (là où se trouve ce script)
RACINE = os.path.dirname(os.path.abspath(__file__))

# En-tête User-Agent "navigateur" pour UGC (le site l'accepte normalement)
UA_NAVIGATEUR = "Mozilla/5.0 (X11; Linux x86_64) Firefox/128.0"

# Durée de vie du cache côté serveur (les programmes ne changent pas à la minute)
CACHE_SECONDES = 600

# Cache simple { url : (horodatage, corps) } protégé par un verrou
_cache = {}
_verrou_cache = threading.Lock()

# Service d'accès réseau (iPhone, tablette du même Wi-Fi) : désactivé
# par défaut. Quand il est désactivé, le serveur ne répond qu'aux
# connexions locales (127.0.0.1 / ::1) ; les connexions distantes
# reçoivent une 403. Le bouton « 🌐 Réseau » de la page le bascule.
RESEAU_ACTIF = False

# Port effectif (rempli par main(), utilisé par l'état du service réseau)
PORT = 8000


def http_get(url, headers):
    """Télécharge une URL et renvoie le corps en octets."""
    requete = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(requete, timeout=30) as reponse:
        return reponse.read()


def get_avec_cache(url, headers):
    """http_get avec cache en mémoire (évite de marteler les sites en amont)."""
    maintenant = time.time()
    with _verrou_cache:
        entree = _cache.get(url)
        if entree and maintenant - entree[0] < CACHE_SECONDES:
            return entree[1]
    corps = http_get(url, headers)
    with _verrou_cache:
        _cache[url] = (maintenant, corps)
    return corps


class Gestionnaire(BaseHTTPRequestHandler):
    """Routeur HTTP : page statique + deux proxys (UGC et Pathé)."""

    # Ne pas afficher chaque requête dans la console
    def log_message(self, *args):
        pass

    # ---------- Utilitaires de réponse ----------
    def envoyer(self, code, corps, type_contenu):
        self.send_response(code)
        self.send_header("Content-Type", type_contenu)
        self.send_header("Cache-Control", "no-store")
        # Autorise la sonde de la page ouverte en file:// (voir garde-fou JS)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(corps)

    def erreur_json(self, code, message):
        corps = json.dumps({"erreur": message}).encode("utf-8")
        self.envoyer(code, corps, "application/json; charset=utf-8")

    # ---------- Routes ----------
    def do_GET(self):
        parts = urllib.parse.urlsplit(self.path)
        route = parts.path
        params = urllib.parse.parse_qs(parts.query)
        try:
            # Le service réseau est-il actif ? S'il ne l'est pas, toute
            # connexion venant de l'extérieur est refusée : seul le
            # navigateur de la machine elle-même peut ouvrir la page.
            if not RESEAU_ACTIF and not est_locale(self.client_address[0]):
                self.erreur_json(403, "service d'accès réseau désactivé sur cet ordinateur")
                return
            # Page principale
            if route in ("/", "/cineplan.html"):
                chemin = os.path.join(RACINE, "cineplan.html")
                with open(chemin, "rb") as f:
                    self.envoyer(200, f.read(), "text/html; charset=utf-8")

            # État du service d'accès réseau (iPhone / tablette du même Wi-Fi)
            elif route == "/api/reseau":
                self.envoyer(200, json.dumps(etat_reseau()).encode("utf-8"),
                             "application/json; charset=utf-8")

            # Liste des cinémas UGC (fichier local, mis à jour à la main).
            # Deux routes : /api/ugc-cinemas (historique, sondé par la
            # garde-fou file://) et /ugc-cinemas.json (chemin statique,
            # identique à la version hébergée sur Cloudflare Pages)
            elif route in ("/api/ugc-cinemas", "/ugc-cinemas.json"):
                chemin = os.path.join(RACINE, "ugc-cinemas.json")
                with open(chemin, "rb") as f:
                    self.envoyer(200, f.read(), "application/json; charset=utf-8")

            # Programme d'un cinéma UGC à une date donnée (fragment HTML)
            elif route == "/proxy/ugc":
                cinema_id = (params.get("cinemaId") or [""])[0]
                date = (params.get("date") or [""])[0]
                # Validation stricte des paramètres (les URL amont ne reçoivent que ça)
                if not re.fullmatch(r"\d+", cinema_id):
                    self.erreur_json(400, "paramètre cinemaId manquant ou invalide")
                    return
                if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
                    self.erreur_json(400, "paramètre date manquant ou invalide (aaaa-mm-jj)")
                    return
                url = (
                    "https://www.ugc.fr/showingsCinemaAjaxAction!getShowingsForCinemaPage.action"
                    f"?cinemaId={cinema_id}&date={date}"
                )
                corps = get_avec_cache(url, {"User-Agent": UA_NAVIGATEUR})
                self.envoyer(200, corps, "text/html; charset=utf-8")

            # Relai générique vers l'API JSON de MK2 (système Vista).
            # Cette API couvre le réseau MK2 Paris (12 cinémas) ; le
            # site national (mk2.fr) n'est pas joignable depuis ce
            # réseau, d'où la limitation géographique du proxy.
            elif route.startswith("/proxy/mk2/"):
                chemin_api = route[len("/proxy/mk2/"):]
                # Uniquement des chemins simples, sans traversal
                if (
                    not chemin_api
                    or chemin_api.startswith("/")
                    or ".." in chemin_api
                    or not re.fullmatch(r"[\w{}-]+(?:/[\w{}-]+)*", chemin_api)
                ):
                    self.erreur_json(400, "chemin d'API invalide")
                    return
                url = f"https://prod-paris-cf.api.mk2.com/{chemin_api}"
                corps = get_avec_cache(url, {"User-Agent": UA_NAVIGATEUR})
                self.envoyer(200, corps, "application/json; charset=utf-8")

            # Relai générique vers l'API JSON de pathe.fr
            # ATTENTION : l'API ne répond que si l'en-tête User-Agent est vide
            elif route.startswith("/proxy/pathe/"):
                chemin_api = route[len("/proxy/pathe/"):]
                # Uniquement des chemins simples, sans traversal
                if (
                    not chemin_api
                    or chemin_api.startswith("/")
                    or ".." in chemin_api
                    or not re.fullmatch(r"[\w{}-]+(?:/[\w{}-]+)*", chemin_api)
                ):
                    self.erreur_json(400, "chemin d'API invalide")
                    return
                url = f"https://www.pathe.fr/api/{chemin_api}"
                # On conserve les paramètres d'origine (ex. date=aaaa-mm-jj)
                # et on ajoute language=fr
                if parts.query:
                    url = f"{url}?{parts.query}&language=fr"
                else:
                    url = f"{url}?language=fr"
                corps = get_avec_cache(url, {"User-Agent": ""})
                self.envoyer(200, corps, "application/json; charset=utf-8")

            else:
                self.erreur_json(404, "route inconnue")

        except urllib.error.HTTPError as e:
            # Le site amont a répondu par une erreur (403, 500, …)
            self.erreur_json(502, f"le site amont a répondu {e.code}")
        except Exception as e:
            # Réseau down, timeout, etc.
            self.erreur_json(502, f"erreur lors de la relance vers le site amont : {e}")

    def do_POST(self):
        global RESEAU_ACTIF
        parts = urllib.parse.urlsplit(self.path)
        route = parts.path
        try:
            # Comme pour do_GET : pas de POST distant si le service
            # réseau est désactivé (on ne peut pas l'activer à distance)
            if not RESEAU_ACTIF and not est_locale(self.client_address[0]):
                self.erreur_json(403, "service d'accès réseau désactivé sur cet ordinateur")
                return
            # Bascule du service d'accès réseau : corps {"actif": true|false}
            if route == "/api/reseau":
                longueur = int(self.headers.get("Content-Length") or 0)
                try:
                    donnees = json.loads(self.rfile.read(longueur).decode("utf-8"))
                except (json.JSONDecodeError, UnicodeDecodeError):
                    self.erreur_json(400, "corps JSON invalide")
                    return
                if not isinstance(donnees.get("actif"), bool):
                    self.erreur_json(400, "champ « actif » (valeur true ou false) requis")
                    return
                RESEAU_ACTIF = donnees["actif"]
                ip = ip_locale()
                if RESEAU_ACTIF:
                    print(f"Service d'accès réseau ACTIVÉ : http://{ip}:{PORT}/ (même Wi-Fi)")
                else:
                    print("Service d'accès réseau désactivé : uniquement 127.0.0.1")
                self.envoyer(200, json.dumps(etat_reseau()).encode("utf-8"),
                             "application/json; charset=utf-8")
            else:
                self.erreur_json(405, "méthode non autorisée")
        except Exception as e:
            self.erreur_json(500, f"erreur : {e}")


def est_locale(adresse_ip):
    """Vrai si la connexion vient de la machine elle-même (boucle locale)."""
    return adresse_ip == "::1" or adresse_ip.startswith("127.")


def etat_reseau():
    """État du service d'accès réseau, renvoyé par la route /api/reseau."""
    return {
        "actif": RESEAU_ACTIF,
        "ip": ip_locale(),
        "port": PORT,
    }


def ip_locale():
    """Devine l'adresse IP de la machine sur le réseau local.

    Une « connexion » fictive vers une adresse publique : la carte
    réseau choisie pour y accéder est celle du réseau local, donc son
    adresse source est l'IP attendue. Renvoie None en échec.
    """
    import socket

    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))  # aucun paquet n'est réellement envoyé
        ip = s.getsockname()[0]
        s.close()
        return ip
    except OSError:
        return None


def main():
    global PORT

    # Port : argument de ligne de commande, sinon 8000
    try:
        port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    except ValueError:
        print("Port invalide, utilisation du port 8000")
        port = 8000
    PORT = port

    # Écoute sur toutes les interfaces (0.0.0.0) : cela permet aux
    # téléphones et tablettes du même réseau Wi-Fi (iPhone, Android…)
    # d'accéder à la page via l'adresse IP de la machine. Tant que le
    # service réseau est désactivé (par défaut), les connexions
    # distantes sont refusées : seul l'accès local fonctionne.
    serveur = ThreadingHTTPServer(("0.0.0.0", port), Gestionnaire)
    print("CinePlan — serveur local démarré")
    print(f"Ouvrez dans votre navigateur : http://localhost:{port}/")
    ip = ip_locale()
    if ip:
        print("Accès réseau (téléphone / tablette) : désactivé par défaut.")
        print(f"Activez-le avec le bouton « 🌐 Réseau » de la page, puis ouvrez http://{ip}:{port}/")
    print("Appuyez sur Ctrl+C pour arrêter.")
    try:
        serveur.serve_forever()
    except KeyboardInterrupt:
        print("\nArrêt du serveur.")
        serveur.server_close()


if __name__ == "__main__":
    main()
