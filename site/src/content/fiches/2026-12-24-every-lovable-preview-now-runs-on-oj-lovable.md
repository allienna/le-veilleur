---
title: "Every Lovable preview now runs on OJ | Lovable"
date: 2026-12-24
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Flovable.dev%2Fblog%2Fevery-preview-runs-on-oj%3Futm_source=tldrdev/1/010001a2a2d526ab-d3f41dde-24d2-4bfb-8128-228e98a574f9-000000/5nF6DZ_NxIHdMoZT1Ml1MsQwodmAx3y2xWGnwznTwJA=452"
keywords: ["serveur de développement", "Rust", "Vite", "Lovable", "performance", "type checking"]
theme: "Software"
tone: "research"
used_in: ["2026-12-24"]
---

## Résumé
Lovable annonce que la migration vers OJ est terminée. OJ est un serveur de développement écrit en Rust qui suit le contrat de Vite. Tous les previews de Lovable sont désormais servis par OJ, et Lovable est lui-même construit avec. L'article décrit le déploiement progressif, qui a touché plus d'un million de sandboxes par jour. Il présente aussi l'architecture actuelle, avec V8 et le runtime Deno embarqués dans le binaire, un type checker et un linter intégrés, et la possibilité de démarrer sans moteur JavaScript. Il termine par des mesures en production sur les previews, le type checking et les builds. Elles montrent des gains nets en latence, en mémoire et en temps de build par rapport à Vite.

## Points clés
- Migration réalisée progressivement derrière un flag (utilisateurs internes, puis 10 %, 50 %, 100 %). Trois règles l'ont encadrée : Vite fait office de spécification, l'agent remonte les problèmes via un outil « vent », et chaque correctif est livré avec des tests.
- OJ embarque désormais V8 et le runtime Deno dans le binaire, qui passe d'environ 30 Mo à environ 98 Mo. Une app Lovable tourne avec 2 processus au lieu de 6. Un démarrage « sans moteur JS » est possible pour les apps simples : 27 à 39 ms pour la première page, contre 385 à 649 ms avec le moteur.
- Le template TanStack Start démarre bien plus vite. Le boot passe de 2 134 ms à 667 ms à froid. Dans un sandbox réel, le temps jusqu'à l'écoute du port passe de 3,7 s à 0,27 s.
- En production, OJ divise par plus de deux la mémoire des previews. Le First Contentful Paint médian passe de 16,5 s à 9,1 s, et les erreurs de hot update tombent de 5,04 à 0,83 pour 100 chargements.
- Le type checker `tsrs` (port Rust de TypeScript 7) et le linter intégrés font passer un lint type-aware de 80,5 s à 22,4 s, et de 23,9 Go à 3,9 Go de mémoire. Les builds de production sont aussi plus rapides, par exemple 109 s contre 134 s avec 9,9 Go de pic mémoire contre 13,0 Go. OJ est open source (MIT).

## Analyse approfondie
# Tous les previews Lovable tournent désormais sur OJ

En septembre, nous écrivions que les previews de Lovable seraient bientôt propulsés par OJ, un serveur de développement écrit en Rust qui fait tourner votre app comme le fait Vite. La migration est terminée : chaque preview Lovable est servi par OJ, et Lovable lui-même est construit avec.

Cet article abordera trois points :

1. Comment faire passer plus d'un million de sandboxes par jour d'un serveur de développement à un autre sans demander à personne de modifier son app.
2. À quoi ressemble OJ en interne aujourd'hui, car l'architecture a beaucoup changé entre la première annonce et le dernier pourcent du déploiement.
3. Un rapport de migration : ce qui a changé pour les previews, le type checking et les builds.

## 1. Le processus de déploiement

Nous avons migré les previews vers OJ derrière un flag, par tranches : d'abord une expérience contrôlée pour tous les utilisateurs internes, puis 10 % de tous les utilisateurs fin octobre, 50 % début novembre, puis tout le monde.

Pendant le déploiement, OJ a été désactivé plus d'une fois. À 10 %, un lot de previews affichait du code périmé, et OJ est resté désactivé jusqu'à la correction. À 50 %, un type d'app TanStack Start échouait à s'hydrater, et le pourcentage a été abaissé jusqu'à la livraison d'un correctif. Le pourcentage du flag est remonté à mesure que les erreurs étaient corrigées.

Trois règles ont rendu l'opération gérable :

- **Vite est la spécification.** Les apps et les plugins s'appuient déjà sur le contrat défini par Vite, donc OJ le suit. OJ n'a pas à avoir d'opinion sur ce que votre app signifie, même si son architecture est différente.
- **L'agent nous dit quand ça fait mal.** L'agent de Lovable dispose d'un outil « vent » (défouloir) pour signaler ce qui le gêne. Pendant le déploiement, la part des « vents » mentionnant le serveur de développement a été notre signal le plus rapide. Lors du pire après-midi, environ un quart d'entre eux en parlaient. Une fois les correctifs livrés, il n'en restait que quelques-uns par heure sur l'ensemble de la plateforme.
- **Chaque correctif est livré avec des tests.** Chaque « vent » signalé donne lieu à plus d'un test unitaire, à des tests end-to-end pilotant un vrai navigateur, et à quelques golden tests.

Par-dessus ces règles, l'OJ de chaque preview émet un span pour chaque requête qu'il sert, ainsi que ses diagnostics (avec Deno OpenTelemetry). Nous avons donc désormais des données pour traiter des questions comme « ce preview m'a semblé lent » de façon bien plus fiable, en examinant la trace d'un seul sandbox.

## 2. L'architecture aujourd'hui

C'est toujours un seul binaire, mais il est passé d'un serveur de développement à toute la chaîne d'outils dont notre sandbox a besoin.

Quand le navigateur demande un module, OJ trouve le fichier sur le disque, compile TypeScript et JSX en JavaScript avec les outils Oxc, enregistre le module dans son module graph, met le résultat en cache et le renvoie. Un fichier qu'OJ a déjà vu est servi directement depuis la mémoire. En production, OJ sert une requête de module en 0,2 ms à la médiane et en 4,2 ms au 95e percentile.

Le file watcher, le resolver, le compilateur, le module graph, le pipeline CSS, le cache et le serveur HTTP et websocket sont des crates Rust distinctes dans un processus partagé. Une modification sur le disque les traverse toutes en une seule étape. Cela permet à OJ de faire son travail sans de nombreuses couches d'abstraction entre les étapes.

### JavaScript s'exécute dans le binaire

En septembre, à l'annonce d'OJ, il lançait un petit sidecar Node uniquement lorsque les plugins ou le code serveur d'une app avaient réellement besoin de JavaScript. Ce n'est plus vrai, et c'est le plus grand changement depuis.

Les plugins Vite, les fichiers de config, Tailwind, le rendu côté serveur et les server functions ont tous besoin d'un moteur JavaScript. OJ en embarque désormais un : il lie V8 et le runtime Deno comme bibliothèque Rust et exécute ce code dans des isolates à l'intérieur de son propre processus. Vous n'avez plus besoin d'installer un runtime JavaScript comme Node, Bun ou Deno.

Aujourd'hui, faire tourner une app Lovable demande 2 processus au lieu de 6 : OJ, et `workerd` de Cloudflare pour les apps ciblant Workers. La contrepartie est la taille : avec V8 lié statiquement, le binaire est passé d'environ 30 Mo à environ 98 Mo, ce qui n'a pas posé de problème jusqu'ici.

### Le serveur de développement sans moteur

Un serveur de développement qui ne démarre aucun moteur JavaScript a toujours été un objectif pour moi avec OJ. Il y a de nombreuses années, je réécrivais des lambdas Node.js en lambdas Rust, et j'ai vu ce que supprimer tout un moteur apporte au cold boot.

Le moteur embarqué est la chose la plus coûteuse qu'OJ puisse démarrer. Pour une app React simple, OJ peut déjà lire `vite.config.ts` en Rust et exécuter nativement les plugins qu'il implémente, parmi lesquels le plugin React, le tagger de Lovable et StyleX dans la version qu'OJ supporte. Il conserve aussi sur disque, entre les démarrages, chaque feuille de style Tailwind compilée. Quand rien de ce dont dépend la feuille de style n'a changé, le démarrage suivant sert la copie stockée, et le serveur de développement tourne sans aucun moteur JavaScript.

Chaque ligne ci-dessous est OJ sur une app React simple. Les lignes ne diffèrent que par ce que le boot doit exécuter. La première ligne utilise une app plus petite avec StyleX : React 19, huit modules et la version du plugin StyleX supportée par OJ. Les autres lignes utilisent une app React et Tailwind 3. Ce sont des médianes de cinq boots sur une machine Linux à 56 cœurs, pas des chiffres de production.

| Ce que le boot exécute | Première page | Mémoire | Threads V8 |
|---|---|---|---|
| Uniquement du Rust : config lue en Rust, feuille de style StyleX compilée en Rust | 27 ms | 42 Mo | 0 |
| Uniquement du Rust : config lue en Rust, feuille de style Tailwind issue du cache | 39 ms | 42 Mo | 0 |
| Le moteur CSS : config lue en Rust, feuille de style Tailwind compilée | 39 ms | 230 Mo | 6 |
| La config sur le moteur, puis le moteur CSS | 385 ms | 270 Mo | 6 |
| La config sur le moteur, un plugin host, puis le moteur CSS | 649 ms | 316 Mo | 8 |

Aujourd'hui, cela dépend de l'app. Une config qui fait plus que lister des valeurs, par exemple qui lit `process.env`, ou un plugin qu'OJ n'implémente pas nativement, ramène le boot sur le moteur.

L'app TanStack Start, qui est ce qu'est un nouveau projet Lovable, a déjà fait un grand pas dans cette direction. Un boot Start devait attendre le moteur : il chargeait le plugin de routeur de TanStack, son générateur d'arbre de routes et Babel avant de pouvoir servir la première page. OJ fait maintenant ce travail en Rust. Il génère lui-même l'arbre de routes et découpe lui-même le code des routes, et pour les configs qu'il sait lire en Rust, il ne démarre aucun plugin host.

Nous avons mesuré OJ sur le template Start avant et après ce changement, du début de `oj dev` à la première réponse HTTP 200 pour `/`. Ce sont des médianes de cinq boots sur une machine, pas des chiffres de production.

| Template Start | Avant | Après |
|---|---|---|
| Package de config de Lovable, à froid | 2 134 ms | 667 ms |
| Package de config de Lovable, à chaud | 1 265 ms | 440 ms |
| Une config `tanstackStart()` simple, à froid | 2 028 ms | 548 ms |
| Une config `tanstackStart()` simple, à chaud | 1 157 ms | 281 ms |

Cela se voit aussi dans un vrai sandbox. J'ai lu le log de boot d'OJ sur deux de mes propres projets, l'un sur OJ 0.5.13 et l'autre sur OJ 0.5.14, la version qui contient ce changement. C'est un sandbox par version : ce sont donc des échantillons, pas des chiffres sur l'ensemble de la flotte.

| Phase du boot | OJ 0.5.13 | OJ 0.5.14 |
|---|---|---|
| Plugin host | Démarré, avec 31 plugins actifs | Non démarré, chaque plugin servi nativement |
| Arbre de routes | Généré sur le moteur, 3,4 s | Généré en Rust, environ 20 ms |
| Du démarrage à l'écoute sur le port | 3,7 s | 0,27 s |
| Threads du moteur JavaScript | 11 | 2 |

Chaque fois que c'est possible, OJ délivre le preview aussi vite que possible et ne démarre pas le moteur quand l'app n'en a pas réellement besoin. OJ gérera nativement de plus en plus de chemins de plugins, afin que cela vaille pour davantage d'apps.

### Type checker et linter intégrés

OJ embarque désormais un vérificateur TypeScript : tsrs, le portage en Rust du compilateur TypeScript 7.

- `oj typecheck` reprend la ligne de commande de `tsc`, et affiche et se termine comme `tsc`, de sorte que tout ce qui appelle `tsc` peut l'appeler à la place.
- `oj lint` exécute l'oxlint du projet avec OJ comme backend pour les règles type-aware.

Les deux ont changé les chiffres lors de la bascule. Une exécution de lint type-aware a pris 22,4 s et 3,9 Go de mémoire au pic avec OJ 0.4.12, là où tsgolint 0.16.0 a pris 80,5 s et 23,9 Go.

Le type check qui s'exécute lors du build d'une app est devenu environ deux fois plus rapide au 95e percentile au moment où il est passé sur OJ.

### Valeurs d'environnement à l'exécution

Normalement, une valeur `import.meta.env` est figée dans le code compilé : pointer un preview en cours d'exécution vers un autre backend imposait donc de redémarrer le serveur de développement.

OJ peut maintenant traiter certaines clés comme des valeurs d'exécution : le module compilé les lit depuis la page au chargement, et quand elles changent, les pages ouvertes récupèrent les nouvelles valeurs. Rien ne redémarre et rien ne se recompile, ce qui nous évite beaucoup d'attente, notamment pour les variantes de preview ou lorsque la base de données d'un preview démarre après son serveur de développement.

## 3. Rapport de migration

### Previews

Le tableau ci-dessous n'est pas une comparaison directe. Nous n'avons pas fait tourner OJ et Vite sur les mêmes projets sous la même charge, et la colonne OJ comptait environ 1,6 fois plus de chargements de previews que la colonne Vite. Chaque colonne couvre 72 heures : la colonne OJ avec tous les previews sur OJ, et la colonne Vite les dernières 72 heures où Vite servait encore la moitié des previews. Chaque chiffre est une médiane, un percentile ou un taux sur l'ensemble des previews de la période.

| En production | OJ | Vite |
|---|---|---|
| First contentful paint, médiane | 9,1 s | 16,5 s |
| Partie serveur du time to first byte, médiane | 269 ms | 374 ms |
| Partie serveur du time to first byte, 95e percentile | 1,36 s | 2,87 s |
| Rechargements de preview dus à un module périmé, pour 100 chargements* | 0 | 10,8 |
| Erreurs de hot update, pour 100 chargements | 0,83 | 5,04 |
| Heap et stacks de l'arbre de processus, médiane | 354 MiB | 729 MiB |
| Heap et stacks de l'arbre de processus, 90e percentile | 865 MiB | 1,80 GiB |
| Mémoire résidente de l'arbre de processus, médiane | 409 MiB | 933 MiB |
| Mémoire résidente de l'arbre de processus, 90e percentile | 936 MiB | 1,99 GiB |
| CPU de l'arbre de processus, en part d'un cœur, médiane | 0,56 % | 0,57 % |

\* Cette ligne n'est pas non plus une comparaison directe entre Vite et OJ. OJ dispose d'un correctif sur mesure, sa logique de dead socket. Le client s'attend désormais à recevoir des nouvelles du serveur à intervalle régulier et se reconnecte quand ce n'est pas le cas.

Les hot updates sont différents : les deux colonnes ci-dessous ont été mesurées pendant que chaque serveur de développement servait la moitié des previews.

| Production, médiane | OJ | Vite |
|---|---|---|
| Temps mis par un hot update pour aller du serveur de développement à l'éditeur, sur l'ensemble des hot updates | 82 ms | 157 ms |

La ligne sur les hot updates est la médiane sur tous les hot updates en production, pas un benchmark. Elle compare une horloge de navigateur à une horloge de sandbox : lisez-la comme une tendance et non comme un chiffre précis. Pour un projet typique, les deux serveurs de développement sont équivalents, à environ 76 ms. La différence se situe dans les mises à jour les plus lentes.

Nous avons aussi examiné chaque heure séparément. Sur 111 heures, du 28 novembre au 2 décembre (UTC), la médiane des 90e percentiles horaires était de 25,7 s sur Vite et de 1,6 s sur OJ. Certaines heures, le 90e percentile sur Vite atteignait plusieurs minutes.

Ces pics viennent d'un petit groupe de projets. Tant que la moitié des previews tournait sur chaque serveur de développement, les 100 projets les plus actifs envoyaient 31 % de tous les hot updates Vite, en rafales allant jusqu'à des centaines de milliers en une heure. Pendant une rafale, le retard augmentait d'environ une seconde par seconde, si bien que les mises à jour arrivaient plusieurs minutes après avoir été horodatées par le serveur de développement. Des rafales se produisent aussi sur OJ, mais bien moins souvent. Une fois tous les previews passés sur OJ, les 100 projets les plus actifs envoyaient 2,4 % des hot updates. Les mises à jour de plus d'une minute sont passées de 25 % de tous les hot updates à 1,5 %.

### Serveur de développement sur l'app web de Lovable

L'app web de Lovable est elle-même une grosse app. Sa config lit `process.env`, donc son boot démarre encore le moteur. Elle démarre pourtant bien plus vite que sur Vite. Une partie du gain vient du transfert d'une plus grande part du travail de TanStack vers Rust, et nous continuons à porter davantage : OJ génère l'arbre de routes et découpe lui-même le code des routes.

Vite dispose aussi d'un mode de dev bundlé (`experimental.bundledDev`), appelé auparavant full bundle mode. Nous n'avons pas pu l'utiliser sur les previews pendant la migration : après une modification, il laissait une sortie périmée jusqu'à un redémarrage, ce qui cassait les apps TanStack Start (vite#23314), et nous avons trouvé d'autres problèmes en chemin. Vite a depuis fermé cette issue, et maintient un design doc et une roadmap pour ce mode. Sur l'app web de Lovable, nous pouvons le tester maintenant, c'est pourquoi les tableaux ont une colonne pour lui.

Chaque chiffre à chaud est la médiane de trois boots sur le même checkout, chronométrés depuis le démarrage du processus.

| App web de Lovable, boot à chaud | OJ 0.5.20 | Vite 8.4.0 | Vite 8.4.0, bundled dev |
|---|---|---|---|
| Port en écoute | 8,9 s | 14,9 s | 10,3 s |
| Rendu de `/` une fois à l'écoute | 12,4 s | 40,0 s | 37,1 s |
| Du démarrage à la première réponse 200 pour `/` | 21,3 s | 54,9 s | 47,4 s |
| Mémoire après le rendu, arbre de processus complet | 4,3 Go | 4,2 Go | 4,0 Go |
| Dont le serveur de développement lui-même | 3,66 Go, 380 threads | 3,42 Go, 223 threads | 3,26 Go |
| Dont `workerd` | 0,64 Go | 0,74 Go | 0,74 Go |

Un boot à froid, avec `.oj-cache` et `node_modules/.vite` supprimés, correspond à un seul boot de chaque.

| App web de Lovable, boot à froid | OJ 0.5.20 | Vite 8.4.0 | Vite 8.4.0, bundled dev |
|---|---|---|---|
| Du démarrage à la première réponse 200 pour `/` | 58,0 s | 91,4 s | 63,7 s |
| Mémoire après le rendu | 4,5 Go | 11,1 Go | 9,4 Go |

OJ et Vite en mode par défaut ont servi la même page : même titre, et un HTML qui diffère de moins de 1,3 Ko. La mémoire à chaud est à peu près la même dans les trois cas. L'essentiel correspond au module graph côté serveur d'environ 5 000 modules, que détient un seul moteur JavaScript, plus `workerd`.

### Type checking

Le vérificateur a aussi accéléré d'autres tâches, à trois endroits : le type check que les agents exécutent dans le sandbox lorsqu'ils construisent une app, le lint dans notre CI, et un lint type-aware local.

| Type checking et linting | OJ | Avant OJ |
|---|---|---|
| Type check au build d'une app, 95e percentile | environ 4 s | environ 8 s |
| Lint de la cible web principale dans notre CI, temps | 9,1 s | 15,0 s |
| Lint de la cible web principale dans notre CI, mémoire au pic | 2,2 Go | 5,6 Go |
| Lint type-aware, OJ 0.4.12 contre tsgolint 0.16.0, temps | 22,4 s | 80,5 s |
| Lint type-aware, OJ 0.4.12 contre tsgolint 0.16.0, mémoire au pic | 3,9 Go | 23,9 Go |

### Builds

Les builds de production ont eux aussi commencé à migrer. L'app de Lovable est désormais construite avec `oj build`. Vite 8.2.1 est la version avec laquelle l'app était construite auparavant.

| Build de production de l'app de Lovable | Temps réel | Mémoire au pic |
|---|---|---|
| OJ 0.5.0 | 83 s | 10,0 Go |
| Vite 8.4.0-beta.1 | 152 s | 13,4 Go |
| Vite 8.4.0-beta.1, heap V8 plafonné à 2 Go | 150 s | 12,0 Go |
| Vite 8.2.1 | 180 s | 13,7 Go |

| Exécution ultérieure, même app | OJ 0.5.3 | Vite 8.4.0 |
|---|---|---|
| Temps réel | 109 s | 134 s |
| Mémoire au pic | 9,9 Go | 13,0 Go |

Chaque build s'est exécuté dans son propre cgroup, et le chiffre de mémoire est le pic enregistré par le cgroup, donc il compte tous les processus de l'arbre. Dans les builds Vite, l'essentiel du pic est de la mémoire native et non du JavaScript : avec le heap V8 plafonné à 2 Go, le build Vite 8.4 atteint tout de même 12,0 Go au pic.

Le changement a atteint notre pipeline de déploiement le 2 décembre. Sur les 91 déploiements qui ont construit le bundle dans les 19 heures suivant le changement, et les 25 qui l'ont construit dans les trois heures précédentes, le build a raccourci à tous les niveaux.

| Build de déploiement web dans notre CI, médiane | OJ | Vite |
|---|---|---|
| L'action bundle | 175 s | 239 s |
| L'invocation Bazel complète | 323 s | 416 s |
| L'étape de build complète | 465 s | 551 s |

## La suite

Le serveur de développement était la première étape, et le build de production de l'app de Lovable la deuxième. Ensuite, les apps Lovable passeront de `vite build` à `oj build`.

OJ existe aussi en version WebAssembly. Le pipeline de compilation se construit en WebAssembly et s'exécute dans le navigateur, sur un système de fichiers en mémoire. La conférence ci-dessous inclut une démo de cette version.

Si vous préférez regarder, j'ai donné une conférence sur OJ au meetup Rust de Stockholm chez Lovable : « Making sandboxes go brrrrrrr with oj ».

OJ est open source sous licence MIT sur github.com/lovablelabs/oj.

Vous pouvez l'installer avec `brew install lovable-oj` ou `cargo install oj --locked`, ou sur Arch Linux via le paquet AUR `lovable-oj-bin`, puis lancer `oj dev` dans n'importe quelle app.

## Pourquoi ça compte
Ce retour d'expérience montre à grande échelle (plus d'un million de sandboxes par jour) qu'une réécriture en Rust de l'outillage front-end, compatible avec le contrat de Vite, apporte des gains mesurables en latence, en mémoire et en temps de build. Il illustre aussi une tendance de fond : l'outillage JavaScript migre vers Rust (Oxc, tsgo, oxlint), avec un moteur JS embarqué seulement quand il le faut.
