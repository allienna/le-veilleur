---
title: "Why not rewrite ESLint in Rust? · eslint/eslint · Discussion #21626"
date: 2026-12-08
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fgithub.com%2Feslint%2Feslint%2Fdiscussions%2F21626%3Futm_source=tldrdev/1/010001a2506f35cf-06f7888e-8bda-42c9-af77-fcae9303c9f2-000000/Mil_WiBaig_jNXJhHD5p24rXEcIeU1zNFgz5Vti4llU=452"
authors: ["Nicholas Zakas"]
keywords: ["ESLint", "Rust", "JavaScript", "performance", "écosystème open source", "maintenance bénévole"]
theme: "Software"
tone: "opinion"
used_in: ["2026-12-08"]
---

## Résumé
Nicholas Zakas, créateur d'ESLint, répond dans cette discussion GitHub à la question récurrente de savoir pourquoi le projet n'est pas réécrit en Rust, comme l'ont fait des linters concurrents (oxlint, Biome, etc.). Il explique que l'équipe, entièrement bénévole et déjà limitée en temps, maîtrise profondément JavaScript/TypeScript et perdrait sa base de contributeurs ainsi que ses boucles de « dogfooding » en changeant de langage principal. Il démontre également que la lenteur perçue d'ESLint tient moins à JavaScript lui-même qu'à des pièges de performance évitables (désoptimisations V8, garbage collection, choix d'API lentes), des gains substantiels ayant déjà été obtenus sans changer de langage. Il conclut en n'excluant pas un usage ciblé de Rust via des modules natifs Node.js, mais écarte une réécriture complète du projet.

## Points clés
- L'équipe ESLint est entièrement bénévole, sans mainteneurs à temps plein, ce qui rend une réécriture complète irréaliste en termes de charge de travail.
- L'équipe et les contributeurs connaissent JavaScript/TypeScript en profondeur ; passer à Rust aliénerait une grande partie de la base de contributeurs existante.
- Le « dogfooding » (ESLint utilisé pour linter son propre code) est une source clé de qualité qui serait perdue en changeant de langage principal.
- L'écosystème de règles, plugins et parseurs repose entièrement sur npm/JavaScript, rendant l'interopérabilité avec Rust complexe et coûteuse.
- La lenteur perçue d'ESLint provient surtout de pièges de performance JavaScript (désoptimisations, garbage collection, API lentes) plutôt que du langage lui-même ; des optimisations ont déjà réduit le temps d'exécution de 9 à 10 % sur de grandes bases de code.
- Zakas n'exclut pas un usage stratégique et ciblé de Rust (modules natifs via napi-rs, comme pour le nouveau parseur TypeScript) sans réécrire l'ensemble du projet.

## Analyse approfondie
« Merci, je veux juste dire que quoi que vous décidiez, c'est bien pour moi, je suis reconnaissant pour votre travail. Tout change si vite que qui sait ce qu'il en sera dans un an... 🦾 »

« Merci, Nicholas, pour ces 13 années de maintenance d'ESLint. C'est devenu un outil du quotidien pour tant de développeurs JavaScript, et je suis reconnaissant pour tout le travail que vous et l'équipe accomplissez en coulisses pour le faire vivre. »

« Merci beaucoup de ne pas migrer vers Rust, comme c'est la tendance en ce moment. Je suis moi-même un développeur JS pur et dur, et je ne m'imagine pas écrire dans un autre langage pour linter mon code JS. Merci encore pour tout votre travail ! »

« ESLint est un outil parfait. J'espère que vous et vos contributeurs pourrez continuer à le maintenir, et je crois que vous traverserez cette période difficile. »

« Merci pour cet exposé concis et transparent ! Il est tout à fait logique de formuler la position de l'équipe sur ce sujet, afin de bien cadrer les attentes. »

« J'ajouterais aussi un point (et demi) : chacun est libre d'essayer les linters basés sur Rust qui existent déjà ! Certains sont relativement faciles à adopter ou à tester, même avec une configuration ESLint existante (par exemple oxlint). Ceci dit, ESLint donne vraiment une impression plus « indépendante » et « stable », dans le sens où il n'a pas besoin de satisfaire des investisseurs, et qu'il ne peut pas être facilement arrêté par une entité corporate ou assimilée. C'est quelque chose de *très* précieux au vu de l'état actuel de chaînes d'outils fragiles et de créateurs peu fiables. »

« On m'a posé cette question à de nombreuses reprises ces deux dernières années, ce qui est naturel étant donné que les alternatives basées sur Rust continuent d'apparaître. Malheureusement, la plupart des personnes qui posent cette question n'ont pas vraiment réfléchi à ce qu'impliquerait un tel changement. Elles constatent que les linters basés sur Rust sont nettement plus rapides qu'ESLint et se disent simplement : « si ESLint faisait ça, ESLint serait plus rapide aussi ». La réalité, comme c'est souvent le cas, est bien plus complexe que ne le suggère la question. »

### Disponibilité de l'équipe
La première chose à comprendre à propos d'ESLint, c'est l'équipe : tout le monde est bénévole et travaille sur son temps libre. ESLint n'a pas, et n'a jamais eu, de mainteneurs à temps plein. Les membres les plus prolifiques de l'équipe travaillent peut-être 10 heures par semaine sur le projet ; la plupart y consacrent beaucoup moins de temps. Cela seul rend difficile la mise en œuvre de changements à grande échelle nécessitant coordination et validation.

Réaliser une réécriture complète d'ESLint, quel que soit le langage cible, représente un travail considérable, même en utilisant l'IA. Et ce travail viendrait s'ajouter à la maintenance continue habituelle qu'exige le projet. L'équipe n'a pas la disponibilité nécessaire pour un projet d'une telle ampleur.

### Les connaissances de l'équipe et des contributeurs
Autre caractéristique de l'équipe ESLint : ce sont des personnes qui ont une connaissance approfondie de JavaScript et de TypeScript. Ils vivent et respirent ces langages au quotidien. Une partie de ce qui les a attirés vers le projet était la possibilité de contribuer de manière significative en écrivant du JavaScript. Ils aiment écrire du JavaScript et résoudre des problèmes en JavaScript.

Les nouveaux contributeurs sont souvent des développeurs JavaScript qui utilisent ESLint, trouvent un problème ou une lacune fonctionnelle, et sont enthousiastes à l'idée de l'implémenter eux-mêmes en JavaScript. Il n'y a pas de changement de contexte : ils utilisent simplement les connaissances qu'ils possèdent déjà pour améliorer ESLint.

Passer à Rust reviendrait à s'aliéner une grande partie de l'équipe et de la base de contributeurs actuelle. Le nombre de personnes qui connaissent suffisamment bien Rust pour contribuer de manière significative au projet est bien plus restreint que celui des personnes qui connaissent JavaScript. Et là encore, pour des gens qui travaillent sur leur temps libre, leur demander de prendre le temps d'apprendre Rust représente un effort considérable.

En aparté : j'ai moi-même pris le temps d'apprendre Rust il y a quelques années, et ce fut un parcours ardu. J'ai fini par apprécier le langage, mais j'ai été heureux de revenir à JavaScript une fois ce projet terminé.

### Le dogfooding
Une partie de ce qui fait la qualité d'ESLint vient du fait que nous utilisons ESLint pour linter la base de code d'ESLint elle-même. Nous activons autant de règles que possible et utilisons autant de plugins et de fonctionnalités que nous le pouvons pour tester ESLint en profondeur. Nous ressentons la douleur de chaque utilisateur d'ESLint lorsque quelque chose prend trop de temps, qu'un message d'erreur est confus, ou qu'il y a un crash. De nombreux rapports de bugs sont générés en interne grâce à ce processus, et les demandes de fonctionnalités suivent les véritables points de friction rencontrés par les membres de l'équipe lorsqu'ils essaient de maintenir ESLint.

Passer à Rust signifierait perdre toutes ces boucles de test supplémentaires qui se produisent naturellement dans le cadre du développement d'ESLint. Écrire du Rust en permanence signifierait perdre le contact avec ce que vivent au quotidien les développeurs JavaScript.

### L'écosystème basé sur JavaScript
Tout l'écosystème d'ESLint repose sur JavaScript : règles personnalisées, parseurs, plugins et processeurs. À moins de vouloir complètement s'aliéner l'écosystème, une réécriture en Rust devrait trouver un moyen de faire fonctionner tous les packages npm existants sur lesquels les gens s'appuient. Résoudre cette interaction Rust-JavaScript n'est pas une mince affaire, ce qui explique pourquoi les plugins basés sur JavaScript sont arrivés tardivement dans le développement des linters basés sur Rust. Oui, c'est techniquement possible, mais c'est aussi techniquement complexe, juste pour revenir au niveau de référence que nous avons déjà.

### La question de la performance
Quand quelqu'un demande « pourquoi ne réécrivez-vous pas ESLint en Rust ? », ce qu'il demande en réalité, c'est « pourquoi ESLint ne peut-il pas être plus rapide ? ». En tant qu'utilisateur d'ESLint, vous ne devriez pas vous soucier du langage dans lequel ESLint est écrit, tant qu'il fait le travail dans un délai raisonnable. Les gens ont assimilé Rust à des exécutables rapides, donc au lieu de poser la vraie question, ils sautent directement à ce qu'ils croient être la solution. Rust est rapide, ESLint ne l'est pas, donc un ESLint construit sur Rust est la réponse.

Voilà la chose : JavaScript n'est pas réellement lent. V8 est incroyablement rapide et compile le JavaScript en code machine. Dans Node.js, on peut activer le cache de compilation V8 afin que le JavaScript n'ait pas besoin d'être recompilé lorsqu'il n'a pas changé. Le défi réside dans les nombreux pièges de performance que comporte JavaScript :

- Les désoptimisations : lorsque le code fait quelque chose d'inattendu, V8 ne peut pas le compiler et revient à interpréter le JavaScript lui-même. Éviter les désoptimisations est une part importante de ce qui rend JavaScript rapide.
- Le ramasse-miettes (garbage collection) : le plus gros gouffre de temps est souvent le nettoyage par V8 des anciennes références mémoire. Pour moi, c'est le véritable avantage de Rust : on écrit du code sans jamais avoir à se soucier du ramasse-miettes. En JavaScript, chaque objet créé vous rapproche d'un nouveau cycle de garbage collection, ce qui signifie qu'il faut être beaucoup plus prudent lors de la création de grandes quantités d'objets.
- Les chemins lents : il existe souvent plusieurs façons de faire les choses en JavaScript, et on peut accidentellement choisir l'option la plus lente si l'on n'y prête pas attention. Par exemple, une boucle `for` classique est une façon bien plus rapide de parcourir les éléments d'un tableau qu'une boucle `for-of` qui utilise le protocole d'itération. Pour de petits jeux de données, cela n'a pas d'importance, mais cela devient un problème majeur pour de grands jeux de données.

J'ai constaté récemment qu'en traitant ces problèmes, la performance d'ESLint s'améliore substantiellement. Nous travaillons à déployer des changements liés à ces points de blocage. Par exemple, cette nouvelle façon de parcourir les AST a réduit le temps d'exécution d'ESLint de 9 à 10 % sur de grandes bases de code, dans mes propres tests.

Je pense qu'il reste encore beaucoup à faire pour accélérer ESLint en écrivant du JavaScript plus efficace, et les outils d'IA ont rendu plus facile que jamais l'identification des problèmes et le prototypage de plusieurs solutions afin de trouver la meilleure voie à suivre. Je crois que nous verrons la performance globale d'ESLint s'améliorer sensiblement au cours des prochains mois, à mesure que nous déploierons une série de changements.

### À quel moment ESLint n'est-il plus ESLint ?
Sur un plan philosophique, je pense qu'il est également utile de se demander ce que signifierait pour ESLint une réécriture en Rust. Cela signifierait :

- Une équipe différente. Je ne sais pas combien des membres actuels de l'équipe resteraient.
- Un noyau différent. Du code nouveau, non testé, non éprouvé, faisant tourner l'ensemble. ESLint bénéficie d'années de développement et de tests qui seraient tous perdus.
- Des turbulences dans l'écosystème. Si l'on se fixe comme objectif de devoir prendre en charge tous les packages existants de l'écosystème ESLint, cela demandera énormément de travail avant qu'une nouvelle version puisse être livrée. La livrer sans cela produirait une curiosité plutôt qu'un outil utilisable. Bien sûr, on pourrait décider de ne pas prendre en charge les packages existants, ce qui pose ses propres difficultés.

Avec tous ces changements, pourrait-on vraiment encore appeler ce projet « ESLint » ? Le nom du projet signifie quelque chose pour les gens, et si l'on change sa signification de façon aussi importante, devrait-on vraiment continuer à utiliser ce nom ?

### Pourquoi ne pas créer un projet entièrement nouveau ?
Si ESLint ne serait plus ESLint après une réécriture en Rust, alors pourquoi ne pas lancer un projet entièrement nouveau et laisser derrière nous la base de code actuelle d'ESLint ? Repartir de zéro serait certainement plus simple que d'essayer de tout adapter à partir de la base de code actuelle d'ESLint. Cela nous donnerait l'opportunité d'explorer des approches différentes qui ne peuvent simplement pas fonctionner avec ESLint.

Après 13 ans à maintenir ESLint, je ne peux pas me relancer dans un projet ambitieux à partir de zéro. Je n'en ai tout simplement plus la force. Je fais face à des problèmes de santé chroniques depuis plus d'une décennie, qui m'ont privé de la stabilité d'un salaire à temps plein, sans même parler de la capacité à mener une vie normale. Repartir de zéro exigerait à la fois un engagement à temps plein et un soutien financier à temps plein, et je ne dispose d'aucun des deux pour le moment.

### Ne pas fermer la porte à Rust...
Bien que je ne voie pas de réécriture en Rust se profiler, je pense qu'il existe des manières stratégiques d'utiliser Rust au sein d'ESLint, principalement par la création de modules natifs Node.js via napi-rs. Par exemple, le nouveau parseur TypeScript est écrit à la fois en TypeScript et en Rust, ce qui nous permet de déterminer si la version Rust apporte des bénéfices supplémentaires par rapport à la version TypeScript. Comme écrire des parseurs est un problème déjà résolu et que personne n'aime vraiment les écrire à la main, utiliser l'IA pour créer une version Rust du parseur nous offre un bon terrain d'exploration sans avoir à réécrire tout ESLint. Si cette approche fonctionne bien, je peux envisager que nous étendions l'usage des modules natifs Node.js dans le projet.

## Pourquoi ça compte
Ce billet illustre un débat récurrent dans l'écosystème du tooling JavaScript (Rust/Go vs JS pour la performance, cf. Biome, oxlint, Rolldown, SWC) et offre le contrepoint argumenté d'un mainteneur historique sur les coûts réels — humains, techniques et de gouvernance — d'une réécriture, un éclairage utile pour toute veille sur l'évolution des chaînes d'outils JavaScript.
