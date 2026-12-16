---
title: "HTTP cache control tested: only 1 of 8 setups was both fast and fresh after a deploy"
date: 2026-12-16
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Ftabishapps.com%2Fblog%2Fhttp-cache-control-test%3Futm_source=tldrdev/1/010001a279a32e1e-0f73746b-a030-4e00-8322-35844dd409b3-000000/dApFbJ1Y9aGngs5J0vAMYx-UBSUsrKj_0MP5ZqpVpr8=452"
keywords: ["cache HTTP", "Cache-Control", "déploiement", "performance web", "immutable", "ETag"]
theme: "Software"
tone: "research"
used_in: ["2026-12-16"]
---

## Résumé
L'auteur a servi une petite page (4 fichiers, 286 Ko) avec 8 configurations d'en-têtes de cache différentes. Il l'a testée dans Chrome headless, avec un réseau ralenti, avant et après un « déploiement ». Sans en-têtes ou avec `no-store`, une revisite coûte 285 Ko et environ 600 ms. Avec `max-age`, elle coûte 0 Ko et environ 183 ms. Quatre configurations sur huit affichaient encore l'ancienne version après le déploiement, même après un rechargement normal. Seule la combinaison de noms de fichiers hachés, de `max-age=31536000, immutable` pour les assets et de `no-cache` pour le HTML était à la fois rapide et à jour.

## Points clés
- Sans en-têtes ou avec `no-store`, une revisite retélécharge les 285 Ko (~600 ms). `no-cache` + ETag ne télécharge rien mais coûte 363 ms, car chaque fichier est revalidé. `max-age` descend à ~183 ms, soit un aller-retour réseau pour le HTML.
- Après un déploiement, 4 configurations sur 8 servaient l'ancienne version : `Last-Modified` seul, `max-age=10`, `max-age` d'un an sans hash, et le HTML mis en cache 1 heure. Dans trois de ces cas, un simple rechargement ne corrigeait rien.
- Seule la configuration 7 (noms hachés + `max-age=31536000, immutable`, HTML en `no-cache`) était rapide et fraîche : seul le nouveau fichier de 147 Ko est téléchargé.
- `Last-Modified` seul suffit à mettre un fichier en cache, par heuristique de fraîcheur (RFC 9111, ~10 % de l'âge du fichier). Et `no-cache` signifie « vérifier avant de réutiliser », pas « ne pas mettre en cache ».
- Recommandations : HTML en `no-cache` + ETag ; assets hachés en `public, max-age=31536000, immutable` ; fichiers à nom fixe en `no-cache` ou `max-age` court ; contenus sensibles en `no-store`.

## Analyse approfondie
# Cache HTTP testé : seule 1 configuration sur 8 était à la fois rapide et à jour après un déploiement

- **Le test :** j'ai servi une petite page (4 fichiers, 286 Ko) depuis un serveur local avec 8 configurations d'en-têtes de cache différentes. Chrome headless l'a visitée, revisitée, rechargée, puis j'ai « déployé » un nouvel `app.js` et visité à nouveau. Trois exécutions pour chaque configuration.
- **Le résultat :** les visites répétées coûtent 285 Ko et environ 600 ms sans en-têtes ou avec `no-store`, et 0 Ko et environ 183 ms avec `max-age`. Mais 4 configurations sur 8 affichaient encore l'ancienne version après le déploiement, même après un rechargement normal. Une seule configuration était à la fois rapide et à jour.
- **Le conseil :** donnez à chaque fichier un nom haché et envoyez `max-age=31536000, immutable`. Envoyez `no-cache` pour la page HTML qui pointe vers ces fichiers.

La plupart des guides sur le cache HTTP expliquent ce que signifie chaque en-tête. Je voulais voir ce que fait réellement le navigateur, et ce qui se passe le jour où l'on livre une modification. J'ai donc mesuré les deux.

Un en-tête de cache indique au navigateur combien de temps il peut réutiliser un fichier sans interroger le serveur. Le principal est `Cache-Control`. Le compromis est simple : plus un fichier est réutilisé longtemps, plus la page est rapide, mais plus longtemps les utilisateurs peuvent rester bloqués avec une ancienne copie. Le guide MDN sur le cache HTTP décrit les règles. Ce test montre comment elles s'articulent en pratique.

## Comment ai-je testé le cache HTTP ?

- **La page.** Un fichier HTML, plus `app.js` (147 Ko), `style.css` (40 Ko) et `logo.png` (100 Ko). Premier chargement total : 4 requêtes, 286 Ko. J'ai servi les fichiers sans compression pour que le nombre d'octets soit exact.
- **Le serveur.** Un script Node de 60 lignes. Il répond aux requêtes conditionnelles (`If-None-Match`) par `304 Not Modified`, et journalise chaque requête reçue. J'ai compté les requêtes et les octets à partir de ce journal, et non depuis le navigateur ; une requête servie depuis le cache du navigateur n'y apparaît donc pas.
- **Le navigateur.** Chrome 158 en mode headless, avec un profil neuf à chaque exécution et le cache normal activé. Le réseau était ralenti à 170 ms de latence et 9 Mbit/s, de sorte qu'un aller-retour vers le serveur coûte un temps réel.
- **Les 8 configurations.** Le HTML avait toujours `no-cache` et un ETag, sauf dans la dernière configuration. Les trois assets changeaient ainsi :
  1. aucun en-tête de cache ;
  2. `Last-Modified` seul (une date vieille d'un an) ;
  3. `Cache-Control: no-store` ;
  4. `Cache-Control: no-cache` plus un ETag ;
  5. `max-age=10` plus un ETag (volontairement court, pour que le test puisse le voir expirer) ;
  6. `max-age=31536000` (un an) plus un ETag ;
  7. un an plus `immutable`, avec un nom de fichier contenant un hash de son contenu (`app.7740828d.js`) ;
  8. comme 6, mais le HTML avait aussi `max-age=3600`.
- **Les étapes.** Première visite. Revisite après 3 secondes. Rechargement (F5). Revisite après 12 secondes. Puis j'ai modifié `app.js` sur le serveur (un « déploiement »), visité à nouveau, puis rechargé. Chaque étape ouvre la page depuis `about:blank`, comme une nouvelle visite. Je n'ai pas testé le rechargement forcé (Shift+reload).

## Combien un en-tête de cache fait-il économiser lors d'une visite répétée ?

| Configuration | Requêtes au serveur | Ko téléchargés | Temps de chargement |
|---|---|---|---|
| 1. Aucun en-tête de cache | 4 | 285 | 603 ms |
| 3. no-store | 4 | 285 | 607 ms |
| 4. no-cache + ETag | 4 (toutes en 304) | 0 | 363 ms |
| 2. Last-Modified seul | 1 | 0 | 182 ms |
| 5. max-age=10 (dans les 10 s) | 1 | 0 | 182 ms |
| 6. max-age d'un an | 1 | 0 | 184 ms |
| 7. immutable + noms hachés | 1 | 0 | 183 ms |
| 8. HTML en cache pendant 1 heure | 0 | 0 | 8 ms |

La première visite a coûté 606 ms. Sans en-têtes ou avec `no-store`, une visite répétée a coûté pareil : Chrome a retéléchargé les 285 Ko. Avec `no-cache` et un ETag, il n'a rien téléchargé, mais il a quand même interrogé le serveur pour chacun des 4 fichiers, ce qui a pris 363 ms. Avec `max-age`, seul le HTML a été requêté et la page s'est chargée en environ 183 ms. Quand le HTML était lui aussi mis en cache, la page s'est chargée en 8 ms, sans aucun réseau.

Les 183 ms correspondent presque exactement à un aller-retour réseau, car la page HTML est toujours vérifiée. Les en-têtes de cache sur les assets ne peuvent pas descendre en dessous.

## Que se passe-t-il quand on déploie une nouvelle version ?

| Configuration | Revisite après déploiement | Rechargement normal après déploiement |
|---|---|---|
| 1. Aucun en-tête de cache | Nouvelle version, 285 Ko | Nouvelle version |
| 2. Last-Modified seul | **Ancienne version**, aucune requête | **Ancienne version** |
| 3. no-store | Nouvelle version, 285 Ko | Nouvelle version |
| 4. no-cache + ETag | Nouvelle version, 4 requêtes, 147 Ko | Nouvelle version |
| 5. max-age=10 | **Ancienne version** (dans la fenêtre de 10 s) | **Ancienne version** |
| 6. max-age d'un an | **Ancienne version** | **Ancienne version** |
| 7. immutable + noms hachés | Nouvelle version, 2 requêtes, 147 Ko | Nouvelle version |
| 8. HTML en cache pendant 1 heure | **Ancienne version**, aucune requête | **Ancienne version** |

C'est le tableau qui compte. Quatre configurations ont continué à afficher l'ancien `app.js`. La configuration 5 illustre le compromis attendu de `max-age` : avec une valeur d'une heure, les utilisateurs resteraient bloqués jusqu'à une heure. Les configurations 2, 6 et 8 sont pires, car un simple rechargement ne les a pas corrigées. Le rechargement de Chrome a revalidé la page HTML mais réutilisé le script en cache, si bien que l'utilisateur voyait toujours l'ancienne version. Seul un rechargement forcé ou un vidage du cache aiderait, et vos visiteurs ne le feront pas.

Seule la configuration 7 était à la fois rapide et à jour. Après le déploiement, le HTML (qui pointait désormais vers `app.70b52c9c.js`) a été récupéré à nouveau, le seul nouveau fichier de 147 Ko a été téléchargé, et le CSS et le logo inchangés sont restés dans le cache. Un nouveau nom de fichier est une nouvelle URL, il n'y a donc rien de périmé à réutiliser.

## Qu'est-ce qui m'a surpris ?

- **Un en-tête `Last-Modified` seul suffit à mettre un fichier en cache.** Dans la configuration 2, il n'y avait ni `Cache-Control` ni `max-age`, et pourtant Chrome n'a fait aucune requête pour les 3 assets. Les règles de cache HTTP (RFC 9111) permettent à un navigateur de deviner une durée de fraîcheur, et l'estimation courante est de 10 % de l'âge du fichier. Ma date avait un an, l'estimation était donc de quelques semaines. De nombreux serveurs statiques envoient `Last-Modified` par défaut, cela peut donc vous arriver sans que vous ayez rien configuré.
- **Un `max-age` d'un an sans noms hachés a complètement ignoré le déploiement.** Même le rechargement n'a pas récupéré le nouveau script.
- **`no-cache` ne veut pas dire « ne pas mettre en cache ».** Cela veut dire « vérifier avant d'utiliser ». Dans la configuration 4, les fichiers étaient stockés, et chacun était validé par un 304. C'est `no-store` qui empêche le stockage, et il s'est comporté comme une absence d'en-têtes.
- **`no-cache` divise par deux le temps d'une visite répétée mais ne le supprime pas.** 363 ms contre 183 ms ici, parce que chaque fichier attend sa propre vérification. Sur un réseau mobile lent, ces vérifications s'additionnent.

## Que ne montre pas ce test ?

- **Un seul navigateur.** Chrome 158 uniquement. Safari et Firefox suivent le même standard mais diffèrent dans les détails, comme la façon dont le rechargement traite les sous-ressources, et l'estimation des « 10 % de l'âge ». Je ne les ai pas testés.
- **Local et simple.** Un serveur, pas de CDN, pas de proxy, pas de compression. Un CDN ajoute son propre cache et ses propres en-têtes (`s-maxage`, `stale-while-revalidate`), que je n'ai pas testés.
- **Le timing est émulé.** La latence de 170 ms est un réglage, pas un vrai réseau. Le nombre de requêtes et d'octets provient du journal du serveur et est exact. Utilisez les temps de chargement comme comparaison, pas comme une promesse.
- **Rechargement forcé et `Expires` non testés.** Je n'ai pas testé Shift+reload ni l'ancien en-tête `Expires`.
- **Une IA a aidé à construire le test.** J'ai rédigé le plan et les scripts avec l'aide d'un assistant IA et je les ai exécutés moi-même. Les scripts sont listés dans le kit de cet article.

## Que mettre dans Cache-Control ?

- **Pages HTML :** `Cache-Control: no-cache` avec un ETag. La page est toujours vérifiée, un déploiement est donc visible.
- **Fichiers avec un hash dans le nom** (issus d'un bundler comme Vite ou webpack, ou du `_next/static` de Next.js) : `Cache-Control: public, max-age=31536000, immutable`. Mis en cache un an, remplacés par un nouveau nom quand ils changent.
- **Fichiers dont le nom ne change jamais** (un logo, `robots.txt`) : `no-cache` avec un ETag, ou un `max-age` court avec lequel vous pouvez vivre.
- **Réponses privées ou sensibles :** `no-store`. Cela coûte un téléchargement complet à chaque fois, comme le montre la configuration 3.
- **Ne vous fiez jamais à l'estimation du navigateur.** Si un fichier a `Last-Modified` mais pas `Cache-Control`, définissez vous-même l'en-tête.

La même idée de « mesurer le comportement par défaut avant de lui faire confiance » traversait notre test du lazy loading des images, qui mesurait les données du premier chargement plutôt que les visites répétées.

## FAQ

### Quelle est la différence entre no-cache et no-store ?

`no-cache` permet au navigateur de garder une copie mais l'oblige à vérifier auprès du serveur avant de la réutiliser. Dans mon test, chaque fichier a reçu un 304 et rien n'a été téléchargé. `no-store` demande au navigateur de ne pas conserver la réponse, et une visite répétée a donc retéléchargé les 285 Ko.

### Que fait Cache-Control max-age ?

`max-age=N` permet au navigateur de réutiliser un fichier pendant N secondes sans contacter le serveur. Dans mon test, une visite répétée avec `max-age` n'a fait aucune requête pour les assets et s'est chargée en environ 183 ms au lieu de 603 ms. Le coût est qu'un fichier modifié n'est pas vu avant la fin du délai.

### Que signifie Cache-Control immutable ?

`immutable` indique au navigateur que le fichier ne changera jamais à cette URL, il n'a donc pas besoin de le revalider, même au rechargement. C'est sûr uniquement quand le nom du fichier change avec son contenu, comme dans `app.7740828d.js`. Voir la RFC 8246.

### Cache-Control ou ETag : lequel me faut-il ?

Ils font des choses différentes. `Cache-Control` dit combien de temps une copie peut être réutilisée. Un ETag permet au navigateur de demander « est-ce que ça a changé ? » et d'obtenir une courte réponse 304 plutôt que le fichier. Dans mon test, `no-cache` plus un ETag a économisé tous les octets mais pas les allers-retours.

### Pourquoi mon site affiche-t-il encore l'ancienne version après un déploiement ?

Généralement parce qu'un fichier a été mis en cache avec un long `max-age` et a gardé le même nom. Dans mon test, un rechargement normal n'a pas réglé le problème. Donnez aux assets un nom de fichier haché et servez la page HTML avec `no-cache`.

### Cache-Control l'emporte-t-il sur Expires ?

Oui. Quand les deux sont présents, `max-age` a priorité sur `Expires`, selon la RFC 9111. Je n'ai pas testé `Expires` moi-même.

## Sources

- MDN : HTTP caching (en-têtes, fraîcheur, validation).
- IETF : RFC 9111, HTTP Caching (fraîcheur heuristique, `max-age` et `Expires`).
- IETF : RFC 8246, HTTP Immutable Responses.
- web.dev : Prevent unnecessary network requests with the HTTP Cache.

## Pourquoi ça compte
Les problèmes de « site qui affiche l'ancienne version après un déploiement » sont classiques, et cette mesure chiffrée montre que des configurations courantes (`Last-Modified` par défaut, `max-age` long sans hash) y mènent sans que le rechargement n'y change rien. Le schéma noms hachés + `immutable` + HTML en `no-cache` est une règle simple à auditer dans n'importe quelle chaîne de déploiement front-end.
