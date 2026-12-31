---
title: "The next wave of software innovation will come from removing layers"
date: 2026-12-31
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fserce.me%2Fposts%2F2026-12-29-the-next-wave-of-software-innovation-will-come-from-removing-layers%3Futm_source=tldrnewsletter/1/010001a2c6ad7513-644996f9-b1ef-40b3-a658-3149183334a0-000000/g_3W7g9oEGU2ti-K6GzP0JgL80-lDvVmyyytbQzLs1Y=452"
canonical_url: "https://serce.me/posts/2026-12-29-the-next-wave-of-software-innovation-will-come-from-removing-layers"
authors: ["Sergey Tselovalnikov"]
keywords: ["abstractions", "agents IA", "dépendances logicielles", "réécriture de code", "performance", "maintenance"]
theme: "Software"
tone: "opinion"
used_in: ["2026-12-31"]
---

## Résumé
Sergey Tselovalnikov soutient que la prochaine vague d'innovation logicielle viendra du retrait de couches d'abstraction, et non de leur empilement. Ces couches servent surtout à rendre la complexité gérable par des cerveaux humains, et les agents IA abaissent le coût de construire sur mesure ce qu'on empruntait jusqu'ici à un framework, une bibliothèque ou un runtime. L'auteur cite des bibliothèques remplacées par du code ciblé, des migrations de Node ou Java vers Rust et de la cryptographie écrite en assembleur chez Amazon. Il prévoit que le mouvement gagnera des projets établis en 2027, tout en précisant que la plupart des applications n'ont sans doute aucune raison de descendre très bas.

## Points clés
- Une abstraction réduit le code à écrire et rend les implémentations interchangeables, au prix d'informations masquées, de performances et de capacités perdues.
- La nouveauté avancée est économique : le sur-mesure, autrefois réservé à des ingénieurs exceptionnels et très coûteux, deviendrait abordable avec les agents.
- Les exemples vont du remplacement de grosses dépendances (Redis) au changement de runtime (Copilot chez GitHub, Discord, projet annoncé par Bazel).
- L'auteur distingue dans un addendum l'abstraction (ce qu'on a besoin de connaître) de la dépendance (ce sur quoi on repose).
- La maintenance du code sur mesure reste une question ouverte, à arbitrer au cas par cas.

## Analyse approfondie
### Le coût d'une couche dépend de ce qu'elle empêche de voir

Le point de départ est une petite application Kotlin sous Spring Boot : un point d'accès HTTP qui renvoie le total des commandes payées d'un client. Quelques lignes suffisent, parce que presque tout est délégué. Spring Data JPA déduit une requête du seul nom de la méthode `findByCustomerIdAndPaidTrue`, Hibernate (un ORM, qui traduit entre objets du code et lignes de la base) produit le SQL, et Spring MVC relie les annotations aux requêtes HTTP. En dessous restent la JVM et sa compilation à la volée, les appels système, puis l'optimiseur de requêtes de la base et ses lectures disque.

L'argument est que cette pile a un double prix. Une interface commune à plusieurs implémentations tend vers leur plus petit dénominateur commun : un ORM générique masque les fonctions propres à une base, un runtime multiplateforme limite l'accès aux API du système. Et comprendre réellement quelques lignes suppose de connaître tout ce qu'elles déclenchent.

L'exemple montre d'ailleurs un peu moins que ce qu'on pourrait en tirer. Tel qu'il est écrit, le code charge toutes les commandes payées du client puis les additionne en mémoire, alors qu'une somme calculée en SQL laisserait ce travail à la base. Ce gaspillage, que l'article ne relève pas, se corrige sans retirer la moindre couche, JPA permettant d'écrire sa propre requête. On peut en déduire qu'une partie des gains promis au sur-mesure s'obtient d'abord en utilisant mieux l'abstraction en place, travail pour lequel un agent est tout aussi disponible.

### Trois gestes différents sous le même mot

Le raisonnement historique est simple : on a ajouté des couches parce que l'esprit humain ne pouvait pas tenir un grand système entier. Si des agents absorbent une partie de ce détail et écrivent le code à bas prix, l'arbitrage jusque-là stable entre généralité et adéquation au besoin se déplace.

Les preuves avancées recouvrent toutefois des opérations distinctes. Dans le cas de Redis, une dépendance lourde disparaît mais l'abstraction reste la même, ce que l'auteur reconnaît en addendum. Passer de Node ou de Java à Rust retire une machine d'exécution, mais revient surtout à réécrire un système existant dans un autre langage, avec ses propres bibliothèques. Les primitives cryptographiques d'Amazon, écrites en assembleur et prouvées formellement, descendent réellement dans la pile, sur un périmètre étroit et critique ; le billet ne dit d'ailleurs pas que des agents y aient participé. Le cas le plus ambitieux, celui où une nouvelle dépendance apporte aussi une nouvelle abstraction mieux ajustée, est justement celui que l'auteur annonce sans l'illustrer.

L'ensemble relève de l'opinion prospective appuyée sur des anecdotes : aucun chiffre de performance, de coût ou de maintenance n'accompagne les exemples. Un ordre de grandeur existe pourtant pour GitHub. Le 12 novembre, [un article sur le retour des réécritures](https://allienne.fr/le-veilleur/fiches/2026-11-12-the-codebase-rewrite-is-back/) rapportait environ 800 000 lignes du runtime Copilot portées de TypeScript vers Rust en quelque trois mois et demi, pour près de 120 000 $ de tokens et trois semaines d'un ingénieur senior, mais aussi des dizaines de régressions. Il expliquait surtout ce succès économique par l'existence de l'ancien système, qui sert de spécification vérifiable. Cela appuie la thèse pour le portage à comportement constant et invite à ne pas l'étendre aux abstractions neuves, qui n'ont pas de modèle auquel se comparer.

### Une couche partagée mutualise aussi sa correction

L'auteur admet que les abstractions existantes ont été longuement travaillées, que les changer comporte un risque et que le code de remplacement n'est pas forcément bon marché à entretenir. Il rappelle que les bibliothèques réutilisables répartissaient leur coût de développement entre de nombreuses applications. La réserve pèse plus lourd que la place qu'elle occupe. Ce qui se partage ne se limite pas à l'écriture initiale : les correctifs de sécurité, les cas limites découverts par d'autres et la familiarité des nouveaux arrivants avec un framework répandu en font partie. Le billet ne traite pas de ces bénéfices précis. Un remplacement taillé pour un projet les perd, et un agent qui réduit le coût de production ne les restitue pas de lui-même.

La thèse reste néanmoins plus mesurée que son titre. L'auteur juge improbable que beaucoup d'applications gagnent à descendre jusqu'à l'assembleur ou à un système d'exploitation dédié, et répond que, pour la plupart, ne rien changer est probablement le bon choix. Il en résulte, par déduction, un profil de candidat au retrait : une dépendance dont on n'exploite qu'une petite partie, ou une couche dont le surcoût de calcul se mesure, avec un comportement assez bien testé pour vérifier le remplacement. La hausse du coût du calcul, mentionnée comme accélérateur possible, renforcerait le second cas. Sans mesure préalable du gain ni propriétaire pour le code produit, l'équipe risque d'échanger une complexité documentée et entretenue ailleurs contre une complexité qui n'appartient qu'à elle.

## Pourquoi ça compte
Les agents IA rouvrent des choix d'architecture longtemps tenus pour acquis, en particulier le poids des dépendances et des runtimes. Le signal à suivre en 2027 sera la publication de gains mesurés et de coûts d'entretien réels, au-delà des annonces de migration.
