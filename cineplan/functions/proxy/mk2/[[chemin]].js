/**
 * Relai générique vers l'API Vista de MK2 (prod-paris-cf.api.mk2.com),
 * en imitant la route /proxy/mk2/<chemin> du serveur local (serveur.py).
 *
 * Cette API couvre le réseau MK2 Paris (12 cinémas) ; le site national
 * (mk2.fr) n'est pas joignable d'ici, d'où la limitation géographique.
 */

const UA = "Mozilla/5.0 (X11; Linux x86_64) Firefox/128.0";
const TIMEOUT_MS = 30000;
// Uniquement des chemins simples, sans traversal
const RE_CHEMIN = /^[\w{}-]+(?:\/[\w{}-]+)*$/;

const erreurJson = (code, message) =>
  new Response(JSON.stringify({ erreur: message }), {
    status: code,
    headers: { "Content-Type": "application/json; charset=utf-8" },
  });

export async function onRequest(context) {
  // [[chemin]] capture tous les segments après /proxy/mk2/
  // (ex. "films/un-film/sessions")
  const cheminApi = (context.params.chemin || []).join("/");
  if (!cheminApi || cheminApi.includes("..") || !RE_CHEMIN.test(cheminApi)) {
    return erreurJson(400, "chemin d'API invalide");
  }

  const amont = "https://prod-paris-cf.api.mk2.com/" + cheminApi;

  // Cache 10 min (identique au serveur local) : clé = URL exacte amont
  const cache = caches.default;
  const enCache = await cache.match(amont);
  if (enCache) return enCache;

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
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "public, max-age=600",
    },
  });
  context.waitUntil(cache.put(amont, reponse.clone()));
  return reponse;
}
