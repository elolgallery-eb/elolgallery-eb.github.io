/**
 * Relai vers le fragment HTML « séances » du site UGC, en imitant la
 * route /proxy/ugc?cinemaId=…&date=… du serveur local (serveur.py).
 *
 * Le site UGC renvoie un fragment HTML (celui que ses propres pages
 * utilisent) ; la page l'analyse avec DOMParser. Comme pour le serveur
 * local, on envoie un User-Agent « navigateur » et on met le résultat
 * en cache 10 minutes (les programmes ne changent pas à la minute).
 */

// Mêmes règles de validation stricte que le serveur local
const RE_ID = /^\d+$/;
const RE_DATE = /^\d{4}-\d{2}-\d{2}$/;
const UA = "Mozilla/5.0 (X11; Linux x86_64) Firefox/128.0";
const TIMEOUT_MS = 30000;

const erreurJson = (code, message) =>
  new Response(JSON.stringify({ erreur: message }), {
    status: code,
    headers: { "Content-Type": "application/json; charset=utf-8" },
  });

export async function onRequest(context) {
  const url = new URL(context.request.url);

  // Validation stricte des paramètres (les URL amont ne reçoivent que ça)
  const cinemaId = url.searchParams.get("cinemaId") || "";
  const date = url.searchParams.get("date") || "";
  if (!RE_ID.test(cinemaId)) return erreurJson(400, "paramètre cinemaId manquant ou invalide");
  if (!RE_DATE.test(date)) return erreurJson(400, "paramètre date manquant ou invalide (aaaa-mm-jj)");

  const amont =
    "https://www.ugc.fr/showingsCinemaAjaxAction!getShowingsForCinemaPage.action" +
    "?cinemaId=" + cinemaId + "&date=" + date;

  // Cache 10 min (identique au serveur local) : clé = URL exacte amont
  const cache = caches.default;
  const enCache = await cache.match(amont);
  if (enCache) return enCache;

  // fetch() n'a pas d'option timeout ici : on passe un AbortController
  const controleur = new AbortController();
  const minuterie = setTimeout(() => controleur.abort(), TIMEOUT_MS);
  let rep;
  try {
    rep = await fetch(amont, { headers: { "User-Agent": UA }, signal: controleur.signal });
  } catch (e) {
    return erreurJson(502, "erreur lors de la relance vers le site amont : " + e.message);
  } finally {
    clearTimeout(minuterie);
  }
  if (!rep.ok) return erreurJson(502, "le site amont a répondu " + rep.status);
  const corps = await rep.text();

  const reponse = new Response(corps, {
    status: 200,
    headers: {
      "Content-Type": "text/html; charset=utf-8",
      "Cache-Control": "public, max-age=600",
    },
  });
  // L'écriture en cache ne bloque pas la réponse renvoyée au client
  context.waitUntil(cache.put(amont, reponse.clone()));
  return reponse;
}
