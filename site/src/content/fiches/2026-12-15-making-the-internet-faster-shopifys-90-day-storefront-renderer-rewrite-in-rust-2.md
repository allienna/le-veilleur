---
title: "Making the internet faster: Shopify’s 90-day Storefront Renderer rewrite in Rust (2026) - Shopify"
date: 2026-12-15
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fshopify.engineering%2Frust%3Futm_source=tldrdev/1/010001a2747d8a10-eeff6172-8d81-40d0-9e0b-3e3b7b75a264-000000/mFhKnjqLSEU9f8xq1PPsSYAfdmtFGmMoVyi3gWjsYf0=452"
authors: ["Shopify Engineering"]
keywords: ["Rust", "réécriture", "Shopify", "Liquid", "tests de parité", "agents IA"]
theme: "Software"
tone: "research"
used_in: ["2026-12-15"]
---

## Résumé
En 90 jours, une petite équipe d'ingénieurs Shopify a réécrit en Rust le Storefront Renderer, historiquement en Ruby. Il sert des millions de boutiques en ligne et utilise le langage de templates Liquid. Les ingénieurs ont d'abord construit une « usine logicielle en boucle fermée ». Elle s'appuie sur des specs JSON déclaratives qui vérifient que le nouveau moteur produit exactement les mêmes octets que l'ancien, et sur une flotte d'agents IA qui ont fusionné près de 20 000 pull requests. Le renderer Rust a tenu le Black Friday et le Cyber Monday (environ 350 milliards de requêtes en cinq jours) sans incident. Il consomme moins de la moitié du CPU et divise par deux le temps de réponse médian.

## Points clés
- **Pourquoi réécrire :** le renderer Ruby avait atteint ses limites. Près de la moitié du CPU partait dans le modèle objet de Ruby et la contention de verrous, avec des allers-retours coûteux entre Rust et Ruby via la FFI. Le GVL et YJIT n'y changeaient rien.
- **Le parité par les specs :** la correction est définie comme le rendu des mêmes octets que le renderer Ruby. Des specs JSON Given-When-Then, importées à moitié depuis les tests Ruby (via Prism) et à moitié découvertes par différential testing, s'exécutent en local en une fraction de seconde. Cela remplace des boucles de déploiement de plus de 40 minutes.
- **Usine d'agents :** les agents s'attaquaient à un backlog de specs en échec connu (`known_failure`). Ils se coordonnaient via un tableau de messages nommé Usenet et passaient un code checker en plusieurs phases. Les ingénieurs se sont concentrés sur les garde-fous et l'architecture.
- **Architecture « pit of success » :** LiquidVM unifie Liquid et ses objets dans un seul runtime, avec une forme SSA et six passes d'optimisation. Le chargement de données est batché via un IO client unique, avec des entrées typées (parse, don't validate).
- **Résilience reconstruite :** circuit breakers fondés sur un test binomial, admission control par shop, signal de `pressure` pour l'autoscaling, mirroring Envoy (plus de 50 millions de requêtes), fault injection, modèles TLA+ et Game Day, puis un déploiement progressif par règles de routage.
- **Résultats :** plus de 34 000 specs passantes, 80 milliards de requêtes le jour du Black Friday et plus d'un million de requêtes par seconde en pointe. Le CPU est divisé par plus de 2, la mémoire par environ 2, le temps de réponse médian baisse de 48 % et le FCP/LCP est jusqu'à 3x plus rapide chez certains gros marchands.

## Analyse approfondie
*Note : cette section est une traduction française fidèle de l'article, mais condensée. Elle suit sa structure et reprend ses chiffres et ses termes techniques, sans reproduire chaque phrase.*

**Rendre le web plus rapide : la réécriture en 90 jours du Storefront Renderer de Shopify en Rust (2026)**

Comment réécrire rapidement un système éprouvé qui sert 5,5 % de tous les sites web (plus de 14 % du e-commerce américain), et acquérir assez de confiance pour le remplacer entièrement avant la période de plus fort trafic ?

Cet été, un petit groupe d'ingénieurs Shopify s'est fixé un objectif ambitieux : reconstruire l'application web derrière des millions de vitrines en ligne à temps pour le Black Friday.

Vingt ans de thèmes propulsés par Liquid et des milliards de requêtes quotidiennes reposent sur le Storefront Renderer. Une réécrite livrée avant le week-end le plus important des marchands offrait de gros gains de performance, mais il fallait y arriver avec confiance.

Même avec une flotte d'agents IA, réécrire des millions de lignes de Ruby en 90 jours ne se fait pas au hasard. Chaque changement devait être vérifié automatiquement et rapidement : le nouveau renderer devait reproduire le comportement validé de l'ancien et tenir la charge. L'équipe a donc construit d'abord la **closed-loop software factory** (usine logicielle en boucle fermée).

Au Black Friday, près de 20 000 pull requests avaient été fusionnées, soit en moyenne 1,4 million de lignes modifiées par semaine.

Rust sert désormais des dizaines de milliards de requêtes par jour et absorbe les plus gros flash sales en production avec la moitié de l'utilisation CPU et la moitié du temps de réponse médian. Les pages se chargent jusqu'à 3x plus vite pour plusieurs des plus gros marchands.

L'article couvre comment une grande **application web multi-tenant** dynamique a été réécrite en sécurité : la boucle qui a vérifié chaque changement, l'architecture sur laquelle les agents ont construit, et les tests en conditions réelles sur le trafic de production.

### Pourquoi réécrire ?

L'équipe n'avait presque plus de moyens d'accélérer le renderer Ruby. Plus tôt dans l'année, des mois d'améliorations du runtime et de réglage du garbage collector hors bande avaient réduit la latence globale de plus de 20 %, mais les gains s'aplatissaient. Le renderer Ruby avait lui-même été extrait à la main du monolithe Rails sur plusieurs années depuis 2019, déployé mondialement et abondamment optimisé. Liquid, le langage de template de tous les thèmes, tourne sur une machine virtuelle qui était déjà du Rust dans le processus Ruby (liquid-c, 2014).

Pourtant, chaque valeur lue par un template depuis un objet de la boutique impliquait un appel de Rust vers Ruby à travers une foreign function interface (FFI). Près de la moitié du temps CPU était absorbée par le modèle objet de Ruby et la contention de verrous, diluée sur tout le cycle de vie de la requête sans coupable unique. La VM ressemblait à une voiture rapide coincée entre des stops.

Dans le renderer Rust, les mêmes lectures sont unifiées dans un seul runtime.

Pourquoi le JIT de Ruby n'aidait-il pas ? YJIT compile les méthodes fréquentes, mais ne réduit pas le coût des sorties fréquentes de la VM via le dispatch générique de l'API C. La flexibilité de Liquid laissait aussi une longue traîne de chemins trop rarement empruntés pour être compilés.

Plus de threads n'aidaient pas non plus : le **global VM lock** de Ruby, comme le GIL de Python, n'autorise qu'un seul thread à exécuter du Ruby à la fois. Plus d'un tiers du temps restant d'une requête était de l'attente de données, et ce runtime Ruby/Rust « split-brain » gérait mal les IO concurrentes. Porter un morceau de plus en natif n'aurait fait que déplacer la frontière. Il fallait réécrire tout le renderer pour obtenir une architecture unifiée.

### Parité : la complexité de remplacer Storefront

Le conseil classique est de ne jamais réécrire de zéro un système qui marche, et un nouveau renderer implique d'ordinaire une bascule « big bang ». L'équipe est restée incrémentale en appliquant le pattern **Strangler Fig** au niveau de la couche de routage (Envoy). Les deux renderers tournaient côte à côte derrière lui, et des règles de routage déplaçaient des requêtes entières, chemin par chemin et boutique par boutique, par étapes réversibles. Tout acheteur pouvait être servi par l'un ou l'autre, qui devaient donc renvoyer la même page.

Les pages de vitrine semblent très cacheables, mais elles sont extrêmement dynamiques. La personnalisation dépend du marché et de la langue de l'acheteur, de qui est connecté et des produits disponibles pour lui, de son panier, de sa devise au taux de change en direct, du fait qu'il soit humain ou agent d'achat, et de bien d'autres entrées.

La même base de code qui rend les pages Liquid sert environ 140 endpoints : l'API GraphQL Storefront, les endpoints accessibles aux thèmes en JS, les API de recherche, l'Universal Commerce Protocol pour les agents, et bien d'autres fonctionnalités. Liquid est en production chez Shopify depuis 2006 et toute page de cette époque est encore supportée.

Cinq couches interagissent pour rendre une page Liquid : plus de 300 objets, filtres et tags propres à Shopify, le thème du marchand, les données et réglages de la boutique, la requête dynamique, et la sémantique brute de Liquid. Pour la seule couche thème, le thème phare Horizon compte 555 réglages de listes déroulantes dans l'Admin.

Vingt ans de thèmes mettent aussi en jeu la **loi de Hyrum** : avec assez d'utilisateurs, chaque comportement observable, ici chaque octet possible du HTML, est utilisé par quelqu'un, qu'il soit documenté ou non. Cela inclut des comportements souvent mal compris, comme `{% if cart.item_count %}` qui passe sur un panier vide, car seuls `nil` et `false` sont faux.

Contre quoi vérifier une application réécrite ? Une spécification conçue à l'avance aurait décrit le renderer que l'on *croyait* avoir, pas le comportement réel. La `correction` voulait donc dire : **rendre les mêmes octets que le renderer Ruby** pour la même requête sur le même état.

Il existait déjà des vérifications partielles. Un gros effort avait spécifié Liquid open source via des tests de conformité, avec du fuzzing pour atteindre des entrées d'interpréteur qu'aucun test ne nommait. Un service appelé Verifier contrôlait aussi les déploiements du Storefront Renderer en rejouant des requêtes en shadow hors bande, mais il n'y avait pas de boucle de vérification locale rapide couvrant les cinq couches.

Une boucle plus lente via le seul Verifier avait été essayée : à chaque tour, générer du code, le déployer, rejouer des requêtes enregistrées et analyser le HTML divergent. Chaque essai coûtait un déploiement de plus de 40 minutes, et il fallait regrouper un écheveau de diffs HTML en causes racines pour que les LLM enquêtent. Il restait en plus la plupart des 140 endpoints à couvrir.

#### Les specs : un contrat JSON partagé pour rendre les vitrines

Les dernières semaines de l'été ont servi à construire ce qui jugerait le renderer : un format de specs local-first, un runner et les premiers exemples sauvegardés. Chaque spec est une description JSON déclarative, indépendante du langage, d'une requête de bout en bout et de sa réponse. Elle s'exécute sur une **baseline** fixe de lignes de base de données et ne porte, sous forme de patch, que les lignes qu'elle ajoute ou modifie.

L'exemple présenté a commencé comme un test Ruby sur l'argent : un acheteur suédois ouvre une page produit (`?country=SE`) sur une boutique vendant en dollars canadiens. Les specs suivent le format Given-When-Then : *Given* les lignes du patch, *when* ses `steps` envoient la requête, *then* chacun de ses `checks` doit être vrai sur la réponse. Cet exemple vérifie la conversion en `714,00 SEK` (virgule comprise) pour un prix qui s'afficherait 100,00 dollars canadiens. Les specs peuvent aussi lister des `effects` de bord, comme une métrique de timing ici. D'autres testent les événements de tracking, les lignes de log attendues, les appels à des services sortants et les écritures dans le cache et la base.

La première tâche a été d'importer un gros volume de tests d'intégration Ruby existants dans ce format. L'équipe a parsé l'arbre syntaxique de chaque test avec Prism, transformé chaque assertion en check avec une provenance auditable, exécuté chaque test sur un renderer Ruby inchangé pour enregistrer toute sa requête et son état requis, puis fait aider des agents à réduire les tests (en intégrant les assertions white-box) à un ensemble minimal de couverture comparable. Environ la moitié de la bibliothèque de specs vient de cet import.

Chaque check conserve le fichier Ruby et la ligne de son assertion, et le même fichier JSON peut juger Ruby, Rust ou toute autre implémentation derrière un adaptateur.

Pour chaque fichier de spec, le pipeline de build génère un test Rust qui installe les lignes de la spec dans une base locale et envoie la requête à travers les mêmes couches de service qu'en production. Une hypothèse qui coûtait un déploiement de plus de 40 minutes se vérifie désormais sur un laptop, en une fraction de seconde. Le runner traite chaque échec connu comme pytest traite un **strict expected failure** : une spec que le renderer Rust ne passe pas encore porte une marque `known_failure`, et une spec marquée qui se met à passer fait échouer l'exécution. Les marques d'échec devaient donc être retirées dans le même changement qui faisait passer la spec.

Au début de la semaine 1, il n'y avait en Rust que le squelette pour charger les données et rendre du JSON de base, et l'objectif du Black Friday était à douze semaines. Le premier jour de cette semaine, le renderer Rust a passé ses 20 premières specs.

#### L'usine : une flotte d'agents qui livre la réécriture

Avec un backlog de specs en échec connu, les agents pouvaient implémenter rapidement les exigences manquantes. Une spec comme celle de l'acheteur suédois entrait dans la file marquée en échec connu. Un agent écrivait le comportement manquant jusqu'à ce que la spec passe en local, retirait sa marque `known_failure` et ouvrait une pull request sur laquelle toutes les specs déjà passantes tournaient aussi en CI. Chaque changement était aussi relu indépendamment par un agent.

La découverte de nouvelles specs passait par le Verifier, comme dans le pipeline de **differential testing** mis en place plus tôt dans l'année. Cela faisait d'abord partie de la boucle d'implémentation avant d'être déplacé hors bande. Les agents collectaient et distillaient les différences observées sur les builds déployés du renderer Rust directement dans le format de spec partagé. Seuls étaient retenus les candidats qui passaient en local sur Ruby et échouaient sur Rust. L'autre moitié de la bibliothèque est arrivée ainsi, et l'ensemble a formé la **boucle fermée**.

La boucle fournissait le travail et jugeait chaque changement. Avec de nombreux agents en parallèle, chacun n'avait besoin de savoir que ce que les autres avaient en main. À la semaine 3, ils ont reçu un simple **tableau de messages** partagé entre machines, nommé Usenet d'après les newsgroups qui l'ont inspiré. Chaque tâche prenait la forme d'un post nommant les specs qu'elle fermerait et les chemins qu'elle devait modifier. Avant d'éditer quoi que ce soit, les agents lisaient le tableau, vérifiaient quelles tâches actives touchaient les mêmes chemins, puis réclamaient la tâche si elle était libre. Chaque réclamation finissait par expirer si son agent ne continuait pas à poster.

Les specs pouvaient aussi être vertes sur un changement faux : par exemple, les agents réimplémentaient souvent de petites routines Ruby qui existaient déjà dans des utilitaires partagés. L'équipe a donc ajouté un **code checker** en plusieurs phases. Il exécute des lints déterministes sur chaque diff et pose une liste de questions oui/non à un petit modèle classifieur quand un jugement est nécessaire, par exemple pour savoir s'il faut utiliser les utilitaires partagés.

L'attention humaine s'est progressivement déplacée vers l'amélioration de ces garde-fous, la responsabilité des arbitrages sur les changements les plus risqués, et les décisions d'architecture, d'infrastructure et de résilience. Dès la semaine 5, des centaines de pull requests étaient fusionnées chaque jour et, malgré une merge queue, la PR médiane était fusionnée environ une heure après son ouverture.

Les garde-fous ne s'exécutent toutefois qu'après l'écriture du code. L'architecture offrait aux agents un **pit of success** (fosse de réussite) dans lequel tomber d'avance.

### LiquidVM : Liquid et ses objets dans un seul runtime

Les objets Liquid, comme `cart` ou `product`, sont la façon dont un template lit les données d'une boutique. Historiquement, la majorité de ces objets étant en Ruby, leur migration morceau par morceau vers Rust avait été coûteuse avec des rendements décroissants. Après la réécriture, chaque objet est derrière un `trait` Rust : au lieu de dispatcher vers Ruby, chacun est une simple consultation d'état dans la VM.

Avant l'exécution de la VM, son compilateur abaisse chaque template parsé en forme **static single assignment (SSA)**, un graphe de basic blocks où chaque valeur est assignée exactement une fois, et six passes d'optimisation réécrivent ce graphe. Prenons une boucle dont la condition `if` n'est jamais vraie :

```
{% for product in products %}
  {% if 3 > 5 %}SALE {% endif %}
  <li>{{ product.title | downcase }}</li>
{% endfor %}
```

Sans **loop vectorization** pour regrouper les itérations, on aurait un **N+1** de requêtes en base, avec une lecture par produit. Désormais, sans aucune sortie de la VM, ce lot peut en plus s'exécuter avec les autres lectures portant sur le même handle.

### Architecture de requête orientée données

#### Flux de requête

Pour garantir une conception orientée données, un principe précoce de la réécriture était de faire passer les données de façon unidirectionnelle à travers des étapes typées (**parse, don't validate**) plutôt que dans un sac global de valeurs non typées. Du code qui demande la boutique avant qu'une étape ne l'ait résolue ne compile plus.

Chaque endpoint nomme les entrées dont il a besoin sous forme de struct et ne reçoit rien d'autre. En Ruby, avec un objet de requête partagé, un endpoint pouvait lire n'importe quel header, si bien que les entrées déterminant si une page rendue pouvait être réutilisée étaient listées à la main.

#### IO et chargement de données

En Rust, les lectures en base sortent du renderer via un unique **IO client**, qui regroupe en batch sous chaque site d'appel, à la manière de **l'approche de GraphQL**. La première lecture ouvre un lot et rend la main au scheduler. Les lectures de la même requête vers le même réplica sont coalescées, et chaque lot part en un appel multi-statements. Par exemple, six statements sont coalescés en deux allers-retours, sans mélange entre requêtes.

De façon asynchrone, le data loader réutilise de manière préemptive un **plan** enregistré lors de rendus de pages similaires, et charge en batch tôt dans la requête dès que possible. Les pages étant assemblées à partir de sections qui se connaissent peu, l'équipe veille aussi à partager les valeurs réutilisées entre différentes parties d'un même template.

Deux lectures indépendantes ne peuvent pas partager un lot si le code attend la fin de la première avant de démarrer la seconde ; une règle du code checker bloque donc ce schéma. De nombreuses specs vérifient aussi le nombre d'allers-retours IO pour éviter les régressions inattendues.

### Scale et résilience : reconstruire la sécurité offerte gratuitement par les workers Ruby

Pendant que les agents comblaient l'écart de parité spec par spec, l'équipe travaillait en parallèle sur l'infrastructure, le passage à l'échelle et la résilience pour que le nouveau renderer tienne en flash sale.

Chaque pod Kubernetes du renderer Ruby exécute de nombreux processus workers (modèle **pre-fork**), chacun rendant une page à la fois. Le renderer Rust est un processus multi-thread par pod, servant de nombreuses requêtes simultanément ; aucune des règles réglées pour un worker ne s'appliquait plus.

#### Circuit breakers : un test binomial à la place d'un suivi de fenêtre

Copier les règles de circuit breaker de Ruby s'est vite avéré inefficace sur Rust. Un breaker cesse d'envoyer des requêtes à une dépendance qui échoue sans cesse. Chaque worker Ruby en garde un par shard de base de données, via Semian, la bibliothèque de résilience open source de Shopify, et l'ouvre après un nombre fixe d'erreurs. Le premier breaker Rust copiait cette règle de fenêtre à la lettre, sans voir que le processus Rust portait désormais le trafic de nombreux anciens workers Ruby.

Il fallait une règle portant sur la part d'échecs, quel que soit le volume. Le compte de lectures par shard a donc été remplacé par un **test binomial** unilatéral : les échecs récents seraient-ils surprenants sur un shard sain ? Le breaker s'ouvre lorsque les *k* échecs parmi les *n* requêtes les plus récentes seraient improbables, au niveau de confiance *γ*, si la vraie part d'échecs du shard était au plus un plafond *c* :

∑<sub>i=k</sub><sup>n</sup> binom(n, i) c<sup>i</sup> (1 − c)<sup>n − i</sup> ≤ 1 − γ

Avant qu'il ne bloque une requête, la nouvelle règle a tourné en **shadow mode** à côté de l'ancienne en production, jusqu'à ce que l'équipe soit sûre qu'elle suffirait à l'échelle. Chaque shard a un breaker partagé par toutes les requêtes du processus.

#### Admission Control : limites de concurrence par boutique et signal de pression pour l'autoscaler

En Ruby, le nombre de workers limitait la concurrence des connexions en plafonnant le nombre de rendus pouvant acquérir des connexions simultanément. Un processus Rust servant beaucoup de requêtes avait besoin d'un autre mécanisme pour éviter d'épuiser les pools de connexions.

Un nombre fixe de slots gouverne l'admission vers Rust derrière une file courte. La taille de cette file est la borne supérieure avant, dans le pire des cas seulement, un **load shedding** avec un 503. Pour limiter les voisins bruyants, chaque boutique ne peut occuper qu'une part fixe des slots et des positions de file. Finalement, plutôt que d'isoler chaque shard par bulkhead comme en Ruby, l'équipe a choisi un pool de connexions borné, où toute attente expirée compte dans le circuit breaker binomial du shard.

Pour l'autoscaling, un nouveau signal `pressure` indique combien de travail on demande à un processus, en multiple de ce qu'il peut raisonnablement faire. Les requêtes refusées par l'admission comptent aussi dans la pression.

`pressure = max(CPU, (λ · S) / C)`

D'après la loi de Little, *λ* est le débit d'arrivée des rendus, *S* le temps moyen pendant lequel l'un occupe un slot, et *C* le nombre de slots. De façon équivalente :

`(λ · S) / C = (slots occupés / C) × (arrivées / admissions)`

Quand toutes les arrivées sont admises, le second ratio vaut 1. Dès que des arrivées sont refusées, la pression croît proportionnellement et l'autoscaler redimensionne rapidement chaque pool de pods Kubernetes sur la pression moyenne du pool.

#### Mirroring et simulation : éprouver l'infra face aux pics de production

Pour construire les breakers et l'admission control, il a fallu dépasser les specs, avec des load tests et du **request mirroring** dans Envoy. Avec le mirroring, Ruby répond à l'acheteur comme d'habitude pendant que des copies des requêtes en lecture seule sont envoyées à Rust.

Au total, plus de 50 millions de requêtes mirrorées ont révélé des lacunes autrement passées inaperçues : des breakers qui s'ouvraient trop tôt ou trop tard, un autoscaling trop lent ou trop rapide, des retries manquants, et d'autres garde-fous nécessaires sous charge.

Les load tests ont commencé à la semaine 7 et le premier test de charge à l'échelle de l'entreprise a eu lieu à la semaine 8, tous deux avant le déplacement des premières boutiques. Pour les défaillances plus rares, l'équipe a construit une suite de **fault-injection**, vérifié des modèles TLA+ de ses conceptions concurrentes clés sur jusqu'à neuf millions d'états, et organisé un Game Day des protocoles de reprise avec les SRE.

#### La montée en charge : chaque déplacement de trafic comme règle de routage

Chaque déplacement de trafic était une règle publiée dans le **control plane** de la couche de routage. Les règles pouvaient cibler des requêtes par route, ensemble de boutiques et part de sessions d'acheteurs. Avant toute migration, un kill-switch pour ces règles avait été validé. Un hash de la session de chaque acheteur l'épinglait à un seul renderer, ce qui évitait les états mélangés.

L'équipe a commencé à la semaine 9 par un **canary release** des premières boutiques, puis par des parts de sessions. La condition de chaque étape était la sécurité du rollback : les deux renderers partageant paniers et sessions, un acheteur renvoyé sur Ruby conservait les deux.

Progressivement, des cohortes plus grandes de boutiques clés ont été déplacées, jusqu'à ce qu'il devienne clair que passer entièrement à Rust était le choix le plus sûr : un seul système à gérer plutôt que plusieurs modes côte à côte. À la semaine 11, lors du deuxième test de charge d'entreprise, le trafic de Rust a été basculé volontairement vers Ruby puis ramené. À la semaine 12, cette répétition faite, les plus grosses boutiques ont migré. L'essentiel du trafic était déplacé avant le début de la semaine du Black Friday.

### Semaine du Black Friday : nos plus gros flash sales et la performance

Le Black Friday, les marchands ont vendu 7,6 milliards de dollars en une journée, avec un pic de 6,8 millions de dollars par minute. Sur le Black Friday et le Cyber Monday, ils ont vendu 18,1 milliards de dollars à plus de 94 millions d'acheteurs. Le renderer Rust est entré dans ce week-end avec plus de 34 000 specs passantes et plus d'un milliard de comparaisons en direct avec Ruby, servant plus de 60 milliards de requêtes par jour. Le Black Friday, il en a servi 80 milliards. Ce week-end-là, Rust a franchi pour la première fois le million de requêtes par seconde.

À la première minute de l'un des plus gros flash sales de la saison, le trafic d'une seule boutique vers le renderer Rust a bondi à 49x son niveau dix minutes plus tôt, et Rust a absorbé le pic de plusieurs millions de requêtes. Son temps de réponse médian cette minute-là était de 18 millisecondes.

En efficacité serveur, les pages de vitrine sont désormais rendues avec **moins de la moitié du CPU** et environ la moitié de la mémoire par rapport à Ruby. Le temps de réponse serveur médian a baissé de 48 %, et sur les pages rendues à froid, le 90e percentile a baissé d'environ 40 %.

Enfin, les lectures de LiquidVM sont unifiées dans un seul runtime, sans garbage collector ni interpréteur Ruby. Les gains ont atteint les vrais acheteurs à chaque étape du chargement, et plusieurs des plus gros marchands ont vu des accélérations jusqu'à 3x sur le FCP et le LCP du navigateur.

### Boucler la boucle : les trois mécanismes sur lesquels l'équipe s'est appuyée

Quand une réécriture est-elle assez testée pour tourner à grande échelle ? La couverture seule est peu corrélée à la capacité d'une suite à trouver des fautes ; l'équipe s'est donc demandé comment chaque type de défaut pouvait être livré et quel instrument l'arrêterait. Chaque instrument a eu un rôle, dont les méthodes formelles comme TLA+, mais trois mécanismes ont porté l'essentiel : le **framework de specs**, l'**architecture** et le **battle-testing en production**.

Le framework de specs a fourni une boucle locale rapide de contrôle de parité. Un backlog de specs en échec, issu des tests et alimenté par la production, a fourni une file constante de travail aux agents et garanti l'absence de régression au fil du développement. Les comparaisons avec le trafic de production ont fait remonter les exigences que les tests portés avaient manquées, comme ce que les ingénieurs d'Anthropic ont constaté indépendamment en migrant leur Messages API vers Rust.

L'architecture a fourni un pit of success : elle mettait vite les agents sur la voie verte, et refusait simplement de compiler quand un comportement était erroné.

Quand il a fallu passer à l'échelle, la source de vérité est devenue la simulation et le shadowing depuis la production. La montée finale n'était qu'une note de bas de page au regard de ce qui avait déjà été testé à grande échelle.

Douze semaines après le passage de ses 20 premières specs, le renderer Rust a traversé le Black Friday et le Cyber Monday, soit environ 350 milliards de requêtes en cinq jours, sans le moindre incident. C'est désormais la plus grande application de Shopify exposée aux acheteurs, et son périmètre va continuer de s'étendre.

### Remerciements

Cette réécriture est le travail de nombreuses personnes. Marco Rudilosso, Ian Ker-Seymer, Dominic Petrick, Guillaume Malette et Logan Martel l'ont portée de bout en bout. Félix Descôteaux, Justin Reid, Fletcher Dares et Samuel Williams ont chacun pris en charge des éléments clés d'infrastructure pour préparer le week-end BFCM. Côté management, Philip Tolton et Mathieu Perreault ont soutenu le projet tout du long. Beaucoup d'autres y ont contribué. Merci à tous, aux équipes qui ont aidé à faire passer l'infrastructure à l'échelle, aux SRE qui ont mené les tests de charge et le Game Day, et à tous ceux dont le travail sur le renderer Ruby d'origine a fixé le standard que celui-ci devait égaler.

## Pourquoi ça compte
Ce retour d'expérience montre une méthode reproductible pour réécrire un système critique avec des agents IA : un oracle exécutable (specs de parité), des garde-fous automatisés et une architecture qui rend les erreurs impossibles à compiler. Il apporte aussi des chiffres de production concrets (CPU divisé par 2, 80 milliards de requêtes par jour) pour arbitrer entre Ruby et Rust.
