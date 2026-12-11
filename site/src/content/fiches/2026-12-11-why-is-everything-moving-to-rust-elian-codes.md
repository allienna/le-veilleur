---
title: "Why Is Everything Moving to Rust? · Elian Codes"
date: 2026-12-11
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fwww.elian.codes%2Fblog%2F26-12-03-why-is-everything-moving-to-rust%3Futm_source=tldrdev/1/010001a25fe0a12f-6a0ba477-70be-4ee0-bade-a147fcd2eb67-000000/mssqijYQmNDssWz01IZIEnkGhSufIJeIhprhnSSYTYQ=452"
authors: ["Elian"]
keywords: ["Rust", "JavaScript", "Laravel", "agents de codage", "outils de développement", "performance"]
theme: "Software"
tone: "opinion"
used_in: ["2026-12-11"]
---

## Résumé
L'auteur part de deux annonces du 1er décembre (Laravel Rust et le récapitulatif de novembre de VoidZero) pour s'interroger sur la place croissante de Rust dans l'écosystème JavaScript et web. Sa thèse centrale est que ce n'est pas tant Rust lui-même qui devient incontournable, mais que les agents de codage changent la manière dont on choisit un langage de programmation, en rendant les outils plus rapides et les ports de langage plus faisables. Il illustre cela par des bundlers, linters et compilateurs écrits en Rust qui accélèrent considérablement les boucles de rétroaction, sans que les développeurs aient à apprendre Rust eux-mêmes. Il conclut qu'il ne faut pas tout réécrire en Rust, mais que la frontière historique entre langages s'assouplit grâce à ces nouveaux outils et aux agents IA.

## Points clés
- De nombreux outils JS (Rolldown, Oxlint, Oxfmt, SWC, Biome, tsrs) sont déjà écrits en Rust sans que l'application elle-même change de langage.
- Les benchmarks de VoidZero montrent des gains spectaculaires (jusqu'à 122× plus rapide pour Oxlint, mémoire divisée par 6 pour Rolldown/Vite), mais ce sont des chiffres communiqués par les auteurs des outils, à prendre avec prudence.
- Laravel Rust est un nouveau framework (en bêta) reprenant la philosophie de Laravel mais pour Rust, sans remplacer Laravel PHP.
- L'auteur avance que les agents de codage réduisent le coût d'apprentissage d'un nouveau langage, rendant les garanties de Rust (sécurité mémoire, typage fort) plus attractives car les checks rapides du compilateur offrent une boucle de correction efficace pour les agents.
- Il rappelle que la vitesse des outils ne remplace pas la réflexion métier : un compilateur ne peut pas décider si un client doit pouvoir annuler une réservation sans frais.
- Conclusion : pas de réécriture généralisée en Rust, mais une dilution progressive des frontières entre langages grâce aux outils et aux agents IA.

## Analyse approfondie
Le 1er décembre, deux annonces ont attiré mon attention.

Taylor Otwell a présenté Laravel Rust, un framework web full-stack officiel qui transpose la philosophie de Laravel dans un langage de programmation entièrement différent.

Le même jour, VoidZero a publié son récapitulatif de novembre, avec des améliorations de performance assez impressionnantes sur l'ensemble de sa chaîne d'outils JavaScript.

Comme je passe pas mal de temps dans les deux écosystèmes, je trouve cette combinaison particulièrement intéressante.

Ces dernières années, il semble que presque toutes les annonces du développement web impliquent Rust. Bundlers, linters, formatteurs, compilateurs. Et maintenant, même Laravel.

Je ne suis pas convaincu que tout le monde va devenir développeur Rust. Je commence cependant à me demander si les agents de codage ne changent pas certaines des raisons pour lesquelles on choisit un langage de programmation au départ.

### Vous utilisez probablement déjà Rust

Vous utilisez peut-être déjà Rust sans avoir écrit une seule ligne de ce langage.

Regardez certains outils de l'écosystème JavaScript :

- Rolldown pour le bundling.
- Oxlint et Oxfmt pour le linting et le formatage.
- SWC pour compiler JavaScript et TypeScript.
- Biome pour le formatage et le linting.
- tsrs pour l'analyse TypeScript.

J'ai utilisé plusieurs de ces outils dans mes propres projets. J'ai d'ailleurs récemment reconstruit mon propre site avec Astro, Vite+ et Void, en passant de Biome aux outils inclus dans Vite+.

Ce qui est amusant, c'est que mon code applicatif n'a pas fondamentalement changé. J'écris toujours du TypeScript, je construis des sites avec Astro et des applications avec Vue.

Ce qui a changé, c'est le logiciel qui traite ce code.

Un bundler écrit en Rust produit toujours du JavaScript pour le navigateur. Un formatteur écrit en Rust formate toujours mon TypeScript. Je n'ai pas besoin d'apprendre un autre langage pour en bénéficier.

Et c'est, je pense, une grande partie de la raison pour laquelle Rust a eu autant de succès dans l'outillage JavaScript.

Même TypeScript lui-même bénéficie de ce traitement. En octobre, Cloudflare et VoidZero ont annoncé tsrs, un port Rust du compilateur TypeScript développé en collaboration avec l'équipe TypeScript. TypeScript avait déjà fait migrer son propre compilateur vers Go. Il existe maintenant une autre implémentation, qui vise à préserver le même langage tout en facilitant l'exécution du compilateur dans des environnements comme le navigateur via WebAssembly.

Le langage que vous écrivez et le langage dans lequel vos outils sont écrits n'ont vraiment pas besoin d'être les mêmes.

### La partie intéressante de ces benchmarks

Le récapitulatif de novembre de VoidZero contient quelques chiffres qui méritent qu'on s'y attarde :

| Opération | Amélioration rapportée |
|---|---|
| Linting avec prise en compte des types via tsrs vs typescript-eslint | Jusqu'à 98× plus rapide |
| Oxlint avec tsrs vs exécutions séparées de typescript-eslint et tsc | Jusqu'à 122× plus rapide |
| Formatage natif de Vue dans Oxfmt vs son implémentation précédente | 12 à 31× plus rapide |
| Mémoire au repos d'un serveur de dev Vite propulsé par Rolldown sur macOS | 1 411 Mo → 216 Mo |

Ce sont des benchmarks rapportés par les auteurs des outils, sur des charges de travail particulières. Ils ne garantissent pas que votre projet deviendra cent fois plus rapide. Et toutes ces améliorations ne sont pas attribuables à Rust lui-même. Le partage du travail entre outils et l'amélioration de l'implémentation comptent aussi.

Ce qui m'intéresse davantage, c'est la manière dont la vitesse change le comportement.

Si vérifier un projet prend trente secondes, je ne vais probablement pas lancer cette vérification après chaque petite modification. Je vais faire quelques changements, lancer la vérification, et espérer me souvenir de quel changement a causé une erreur.

Si cela prend moins d'une seconde, pourquoi ne le ferais-je pas plus souvent ?

C'est aussi quelque chose que j'ai apprécié avec Vite+. Avoir le formatage, le linting et la vérification de type disponibles via une seule commande rend la vérification de mon code moins une décision en soi.

Imaginez maintenant combien de fois un agent de codage peut traverser ce même processus en travaillant sur une fonctionnalité.

### Et maintenant, il y a Laravel Rust

Laravel a toujours été l'un de mes exemples préférés d'expérience développeur bien pensée.

Routage, authentification, modèles de base de données, files d'attente, planification, emails. Toutes ces choses dont on a besoin quand on construit une véritable application, réunies dans un seul écosystème.

Laravel Rust applique cette approche à Rust. Ce n'est pas une réécriture ligne par ligne de Laravel PHP, et cela ne le remplace pas. C'est un nouveau framework, actuellement en bêta, conçu autour d'un langage et d'un runtime différents.

Il prend même en charge Inertia. Je pourrais donc construire une application avec Laravel Rust en back-end, Vue et TypeScript en front-end, et le même outillage basé sur Vite que j'utilise déjà par ailleurs.

Il y a cependant une distinction assez importante ici. Remplacer un linter JavaScript ne m'oblige pas à repenser la façon d'écrire mon application. Passer de PHP à Rust, si.

Mais je n'aurais pas à abandonner toutes les conventions et idées qui m'ont fait apprécier Laravel au départ. Laravel peut être plus qu'un framework PHP ; il peut aussi être une approche pour construire des applications.

C'est une perspective plutôt excitante.

### Pourquoi maintenant ? Je pense que l'IA y a sa part

Rust n'est pas nouveau. La performance, la sécurité mémoire ou le typage fort ne sont pas non plus de nouveaux arguments en sa faveur.

Le compromis a toujours été le temps et l'expertise nécessaires pour construire quelque chose. Ce n'est pas un hasard si PHP et JavaScript ont été si populaires pour le développement web. C'est relativement facile de faire passer une idée de sa tête à un navigateur.

Les agents de codage changent une partie de cette équation.

Il est intéressant de noter que l'annonce de tsrs souligne aussi que l'IA rend les ports de langage ambitieux plus réalisables. L'équipe prévoit d'utiliser des agents, aux côtés de tests de compatibilité, pour maintenir l'implémentation Rust synchronisée avec le TypeScript d'origine. C'est un autre aspect de la même histoire : les agents peuvent nous aider à construire les outils que nous utilisons pour vérifier le code que les agents écrivent.

L'annonce de Laravel établit ce lien de façon assez explicite. Les nouveaux projets Laravel Rust incluent même des instructions destinées à aider les agents de codage à travailler dans le respect des conventions du framework.

Si un agent m'aide à écrire du code dans un langage que je connais moins bien, une partie de la friction initiale liée à l'utilisation de ce langage disparaît. Mais je dois toujours comprendre comment la chose fonctionne, la maintenir et vérifier qu'elle fait ce que j'avais prévu.

Un compilateur peut aider sur ce dernier point.

En Rust sûr, par exemple, le compilateur impose des règles autour de l'ownership et du borrowing qui écartent de nombreux bugs liés à la mémoire. Le système de types nous aide aussi à exprimer quelles valeurs et opérations sont valides.

Ces vérifications donnent à un agent quelque chose de concret avec quoi travailler. Il peut effectuer un changement, lancer une vérification, obtenir une erreur et la corriger. Plus ces vérifications sont rapides, plus vite ce processus peut se dérouler.

Cette boucle de rétroaction compte tout autant en TypeScript ou en PHP. Rust n'a pas le monopole des bons systèmes de types, d'un outillage décent ou des tests automatisés. Une compilation Rust n'est pas non plus nécessairement rapide, surtout sur un gros projet.

Plus important encore, le compilateur ne peut pas dire à un agent si un client doit pouvoir annuler une réservation d'hôtel sans payer de frais. C'est une décision métier. Il faut l'exprimer dans l'application, la tester et s'assurer qu'elle correspond bien à ce que l'entreprise voulait.

Malheureusement, il nous faut encore réfléchir.

Je dirais que plus on est capable de générer de code, plus il devient précieux de disposer d'outils qui aident à le vérifier. Et peut-être que cela change ce que nous sommes prêts à sacrifier pour obtenir des garanties plus solides lors du choix d'un langage.

### Qu'est-ce que tout cela signifie pour les personnes qui utilisent nos applications ?

Personne ne visite votre site parce que votre formatteur est écrit en Rust.

Personne ne réserve un hôtel, n'achète quelque chose en ligne ou ne lit un article de blog parce que vous avez remplacé PHP par un langage compilé.

Les gens se soucient de savoir si la chose fonctionne, si elle est suffisamment rapide et s'ils peuvent lui faire confiance.

Il y a quelques façons dont ces évolutions pourraient réellement aider.

Une boucle de rétroaction plus courte nous encourage à vérifier notre travail plus souvent. Cela facilite la détection des régressions avant leur mise en production, quel que soit le langage dans lequel l'application elle-même est écrite.

Un back-end plus efficace peut servir davantage de requêtes avec le même matériel. De meilleures décisions de bundling peuvent réduire la quantité de données que quelqu'un doit télécharger. C'est particulièrement significatif quand on utilise un appareil plus lent ou une connexion de mauvaise qualité.

Bien sûr, un bundler plus rapide ne produit pas automatiquement un site plus léger. Et réécrire son back-end en Rust ne corrigera pas une image de héros de cinq mégaoctets ni une requête de base de données catastrophique.

Il y a aussi un aspect économique. Si je peux prendre en charge plus de clients avec la même infrastructure, je n'aurai peut-être pas besoin de mettre à niveau mes serveurs aussi rapidement. Pour une petite entreprise ou un développeur indépendant, c'est de l'argent qui peut être consacré à construire quelque chose d'utile plutôt qu'autre chose.

Et si nous faisons moins de calculs inutiles pour rendre le même service, il y a un potentiel de réduction de la consommation d'énergie. Cela dépend de la manière dont l'infrastructure est utilisée et de si les économies se traduisent réellement en moins de ressources consommées. Ce n'est pas une conséquence automatique du choix d'un langage plus efficace.

Mais c'est une bonne raison de se soucier de l'efficacité logicielle au-delà des chiffres d'un benchmark.

### Devrions-nous tout réécrire en Rust ?

Non. Absolument pas.

J'ai de nombreuses applications écrites en PHP et en TypeScript qui fonctionnent parfaitement bien. Les réécrire simplement parce qu'il existe un nouveau framework serait une façon plutôt coûteuse de n'accomplir que très peu.

Il y a aussi une grande différence entre Laravel PHP, avec des années de packages, d'intégrations et de connaissances accumulées, et un framework entré en bêta cette semaine seulement.

Même avec les agents de codage, l'expertise, le débogage, la sécurité, le déploiement et la maintenance comptent toujours. Être capable de générer du code dans un langage n'est pas la même chose qu'être capable de faire fonctionner de manière responsable une application écrite dans ce langage.

Parfois, la meilleure solution reste un simple fichier HTML statique. Parfois, c'est une application Laravel classique. Parfois, Rust pourrait effectivement être le bon choix.

### Peut-être que Rust n'est pas vraiment le sujet

Je ne pense pas que JavaScript va disparaître. Je ne pense pas non plus que PHP va disparaître.

Ce que je pense qu'il se passe, c'est que nous sommes un peu moins contraints par les frontières historiques entre langages de programmation.

J'ai déjà bénéficié de Rust dans mes projets TypeScript sans changer le langage dans lequel j'écris mes composants. Laravel explore la possibilité de conserver une façon familière de construire des applications tout en changeant le langage sous-jacent. Et les agents de codage facilitent l'expérimentation avec des outils et des langages qui auraient pu sembler hors de portée auparavant.

La question n'est pas de savoir si la prochaine application que je construirai sera écrite en Rust.

C'est de savoir si, avec de meilleurs outils et une manière de travailler différente, je ferais aujourd'hui les mêmes choix technologiques qu'il y a cinq ans.

Je n'en suis pas sûr. Et c'est ce qui rend cela intéressant.

## Pourquoi ça compte
Cet article illustre bien comment l'essor des agents de codage redistribue les cartes dans le choix des langages et outils, en rendant des garanties type-safety/performance (Rust) plus accessibles sans imposer un changement radical de pratique aux développeurs. C'est un signal utile pour une veille tech sur la convergence entre IA générative et évolution de l'outillage web (Rust, Laravel, JavaScript/TypeScript).
