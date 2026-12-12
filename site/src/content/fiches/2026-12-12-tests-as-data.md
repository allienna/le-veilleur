---
title: "Tests as data"
date: 2026-12-12
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fmartinfowler.com%2Farticles%2Ftests-as-data.html%3Futm_source=tldrdev/1/010001a265086a6d-cd615768-a310-4e82-b21c-72bf6749b691-000000/ioiGJQYsXhgzYOsi0dJZzUU_tx7gbE0nwjwUmBHN5K4=452"
keywords: ["tests en tant que données", "code généré par IA", "customer tests", "DSL de test", "agents de codage", "mutation testing"]
theme: "Software"
tone: "opinion"
used_in: ["2026-12-12"]
---

## Résumé
L'article part d'un constat tiré d'entretiens avec 26 développeurs : quand des agents IA écrivent à la fois le code et les tests, les développeurs ne font plus confiance à ces tests. L'auteur défend trois thèses. Quand l'IA écrit le code, les développeurs deviennent ses clients. Les tests « client » deviennent donc le contrat principal entre humains et IA. Et placer ce contrat dans des données de test plutôt que dans du code de test le protège mieux contre les modifications inattendues des agents. Il propose des tableaux ou des DSL textuels lisibles, exécutés par un runner que l'IA génère à bas coût. Il complète le dispositif avec du mutation testing, des oracles et du property-based testing.

## Points clés
- **Le problème :** les tests générés par IA sont volumineux, difficiles à lire et couplés à l'implémentation (mocks et stubs). Ils sont aussi refactorés par l'IA en même temps que le code, et ils peuvent se contenter de confirmer les bugs existants.
- **Les specs en prose ne suffisent pas :** elles sont trop volumineuses, difficiles à maintenir et ambiguës, et l'IA peut en ignorer des parties. Elles ne sont pas exécutables, alors que les tests le sont.
- **Quatre techniques :** des customer tests (dans le langage du client), en boîte noire, sous forme de données (entrée, sortie attendue, état initial) et exprimés dans un DSL de test qui produit des diffs lisibles.
- **Protection du harnais :** les données de test vivent dans des fichiers texte faciles à verrouiller ou à surveiller dans le contrôle de version, ce qui rend toute modification inattendue plus visible. Seuls le runner et le DSL restent du code.
- **Validation complémentaire :** mutation testing, oracles (documentation officielle, implémentation alternative, système réel), property-based testing, tests exploratoires humains.
- **Limites :** cette approche ne convient pas aux prototypes. Un DSL externe a un coût, et il reste nécessaire de comprendre l'architecture interne.

## Analyse approfondie
*Note : cette section est une restitution structurée et détaillée de l'article, pas une traduction mot à mot. Les exemples de code sont décrits plutôt que reproduits.*

### Introduction

**Résumé de l'auteur.** Les tests automatisés posent problème à l'ère des assistants de codage IA. Quand les agents écrivent code de production et code de test, on risque de perdre la garantie que les tests protègent contre les erreurs fonctionnelles. Trois affirmations :
1. Quand l'IA écrit le code, les développeurs deviennent ses clients.
2. Les tests client, et non les tests développeur, deviennent donc le contrat principal entre humains et IA.
3. Déplacer ce contrat dans des données de test plutôt que dans du code de test le protège mieux contre les modifications inattendues des agents.

L'ensemble vise des tests lisibles par des humains, qui établissent un contrat humain-IA. Les parseurs de DSL et les test runners sur mesure étaient coûteux à écrire et à maintenir. L'IA les rend désormais bon marché. (Article daté du 11 novembre 2026.)

**Problèmes du code généré par IA.** Début 2026, l'auteur a interrogé 26 développeurs d'une organisation très investie dans les agents de codage. Tous venaient de Thoughtworks, qui est fière de la qualité de ses tests. À la question « faites-vous confiance à vos tests ? », ils répondaient invariablement qu'ils n'y faisaient pas vraiment confiance. Même si l'on relit les tests à leur génération, l'IA refactore ensuite le code et les tests au fil des nouvelles fonctionnalités, et l'on ne sait plus s'ils garantissent le bon comportement.

Le TDD et le test-first ont été une avancée majeure de la fin du XXᵉ siècle. Ils permettaient de livrer du code presque sans bug, pour une fraction du coût des spécifications formelles. En 2026, les agents génèrent des tests même sans qu'on le demande, et l'on pourrait espérer le même niveau de correction. Ce n'est souvent pas le cas, et plusieurs rapports du début 2026 indiquent que la qualité du code déployé se dégrade. L'auteur ignore les causes avec certitude, mais pense qu'un déclin de la qualité des tests fonctionnels est plausible.

**Problèmes des tests générés par IA.** Avec une forte autonomie de l'IA, écrire tous les tests à la main n'est plus réaliste. L'IA refactore les tests parce que les signatures de fonctions changent, ce qui est normal. Mais relire du code de test généré est encore plus ennuyeux que relire du code de production, donc personne ne relit tout.

Les tests générés sont aussi souvent couplés à l'implémentation. Si l'on demande de « couvrir le module X », l'agent produit beaucoup de tests pleins de mocks et de stubs. Ces tests cassent au moindre refactoring inoffensif, ce qui donne des faux positifs. Pire, ils prouvent que « quand A est appelée, elle appelle B » plutôt que « pour l'entrée X, la sortie est Y ». L'IA écrit surtout des tests qui confirment l'implémentation actuelle, bugs compris.

En résumé, ces tests sont problématiques parce que :
- le volume de code de test est important ;
- il est difficile à lire ;
- il est couplé à l'implémentation ;
- il peut ne pas prouver que le code est correct.

Imposer aux humains d'écrire tous les tests annulerait l'essentiel du bénéfice économique des agents. L'auteur propose donc un moyen d'écrire des tests beaucoup plus faciles à lire et à écrire pour les humains.

**Problèmes des specs générées par IA.** Le développement piloté par les specs (SDD) est très répandu. Aligner l'IA avant de développer est utile, par exemple en la faisant poser des questions. Mais les « spécifications » en prose Markdown posent problème :
- Le volume est trop important. La fatigue s'installe et l'on valide après un coup d'œil rapide, ce que quelqu'un a appelé la *cognitive surrender*.
- La maintenance est difficile : que fait-on des specs une fois la fonctionnalité terminée ? Leur volume finit par devenir ingérable.
- Les LLM ne respectent pas toutes les spécifications détaillées. Ils peuvent abandonner certaines parties pour déclarer plus vite « terminé ».
- L'anglais, comme toute langue naturelle, est ambigu et moins précis qu'un langage de programmation. En bref, les specs en prose ne sont pas exécutables, les tests le sont.

**Ce que propose l'auteur.** Les tests doivent :
1. prédire le succès en production ;
2. résister au refactoring ;
3. être aussi faciles à lire que possible.

Les techniques proposées sont :
- **Customer tests :** écrits dans le langage du client.
- **Boîte noire :** on teste le système ou ses composants de l'extérieur, sans mentionner de détails d'implémentation.
- **Tests-as-data :** on se concentre sur l'essentiel (entrée, sortie ou effets attendus, mise en place), « juste les faits ».
- **DSL de test :** la manière la plus directe de représenter entrées, sorties et état du système sous forme de texte compréhensible par un expert métier, avec un *diff* propre en cas d'échec.

Les tests forment un contrat sur ce que le code doit faire. Les placer dans des fichiers de données interprétés par un petit runner les protège mieux d'une manipulation inattendue par l'IA, et c'est la même IA qui écrit facilement ces runners.

**Et le TDD ?** Faire suivre le TDD canonique à l'IA est difficile, car elle génère beaucoup de code avant d'écrire les tests. Les agents semblent plus performants quand on leur dit ce que l'on veut et comment valider le résultat, et moins quand on leur impose le « comment ». Les techniques décrites fournissent ce « comment valider ». C'est une forme de test-first avec de plus grands pas. Les petits pas sont plus sûrs, mais l'article cherche à rendre les grands pas sûrs.

### Techniques de base

**Customer tests.** Écrire des tests était l'une des pratiques originelles de l'Extreme Programming. On les appelle « tests développeur » ou tests unitaires. Une autre pratique d'origine était le *customer test* (ou test d'acceptation) : un test écrit dans le langage du client, qui décrit ce que le logiciel doit faire du point de vue des utilisateurs. Quand une machine écrit l'essentiel du code, les développeurs jouent de plus en plus le rôle de « clients ». Ils spécifient le quoi, en termes aussi libres que possible de détails d'implémentation, puisqu'ils délèguent ceux-ci à l'IA.

**Thèse centrale : les customer tests sont le principal type de test sur lequel s'appuyer, surtout quand le code de production est généré par IA.** Les tests unitaires restent utiles, mais ne sont plus la source de vérité pour le comportement.

Les customer tests :
- définissent le contenu fonctionnel d'une user story ;
- protègent des régressions ;
- soutiennent le refactoring, car ils testent le comportement ;
- assurent l'alignement entre développeurs et clients, qui peuvent les lire et réagir.

Inconvénient : surtout en end-to-end, ils peuvent être lents et fragiles. Des solutions sont présentées plus loin.

**Se concentrer sur l'essentiel.** L'auteur prend deux tests HTTP Java pour un endpoint `/hello`, l'un sans paramètre et l'autre avec `name=Joe`. Presque tout le code est du boilerplate : seuls le nom du test, l'entrée et la sortie attendue comptent (« Hello, world! » par défaut, « Hello, <nom>! » sinon). Il propose de n'écrire que cela, dans un fichier YAML (suite, liste de tests avec nom, requête et salutation attendue). Ce fichier alimente un test paramétré que l'IA écrit très facilement. Le processus type :
1. Esquisser le DSL de test souhaité.
2. Faire écrire un runner par l'IA.
3. Humains et IA ajoutent d'autres cas (par exemple une erreur si le nom n'est composé que d'espaces).

On peut aller plus loin avec un tableau CSV (nom du test, ressource, nom, salutation, erreur). **Un tableau montre d'un coup d'œil les cas couverts et ceux qui manquent, et facilite l'ajout de cas.** C'est l'essence des tests-as-data. Ils sont centrés sur ce qui intéresse le développeur-client, plus résistants au refactoring, et leurs modifications par l'IA sont plus faciles à repérer dans des fichiers texte. Les tableaux fonctionnent quand entrées, état et sorties sont des valeurs scalaires. Pour des données structurées, il faut des scénarios structurés.

**Tout ne tient pas dans un tableau.** L'auteur a découvert l'idée de customer tests dans *Extreme Programming Adventures in C#* de Ron Jeffries (2004). Le livre décrit un éditeur d'articles à balisage XML et commence par un test texte : un état « avant » avec le curseur (« | ») au milieu d'un paragraphe, l'action « appuyer sur Entrée », puis l'état « après » avec un nouveau paragraphe vide contenant le curseur. Ce test vit dès le départ dans un fichier texte.

Second exemple : pour les interpréteurs et compilateurs, l'auteur préfère partir du plus simple programme significatif (« Hello, world! ») et construire les fonctionnalités test par test, plutôt que de concevoir d'abord la grammaire puis chaque étape (approche waterfall). Avec des agents, cela permet d'écrire en sécurité des interpréteurs très complexes. Il donne un extrait d'une expérience d'interpréteur BASIC : des tests YAML avec un programme (par exemple des appels à `LEN` et `LEFT$`) et la liste des sorties attendues.

Troisième exemple, pour une application web de type todo-list : un scénario `GIVEN model` (état initial : « buy milk » coché, « walk the dog » non coché), `WHEN user` (clic sur la case de « buy milk »), `THEN page` (rendu textuel simplifié : les deux tâches décochées, « 2 items left ») et `THEN model` (état interne). Le rendu HTML/DOM est converti en texte simplifié. Ce texte est facile à insérer dans un test, donne un diff clair et résiste aux changements d'apparence. La fonction qui fait cette transformation s'appelle une *projection*, ou plus simplement un *printer*. Un second printer montre l'état interne : en testant une opération qui doit modifier l'état, on veut vérifier aussi que l'état persistant a changé, pas seulement l'interface.

L'exemple utilise aussi deux *parsers* : l'un dans `GIVEN model` pour mettre l'application dans l'état voulu, l'autre dans `WHEN user` pour interpréter la commande envoyée (un vocabulaire d'opérations). Le printer et le parser de l'état ont besoin d'un accès à l'état de l'application, par exemple via un *side channel*. Tous ces mécanismes sont réunis dans un test runner qu'un agent génère aisément.

### S'appuyer sur des traditions existantes

**Fit et *specification by example*.** Ward Cunningham, à l'origine de nombreuses idées de l'XP, raconte qu'autour de 2002 ses clients fournissaient leurs spécifications dans des fichiers Excel. Lassé de recopier les données dans du code de test, il a écrit un programme qui lisait Excel et exécutait les tests automatiquement. Les clients pouvaient ainsi étendre la spécification et lui vérifier ses programmes. Cet outil, Fit, a été décliné en plusieurs langages.

En 2004, Martin Fowler a publié son article *Specification by Example* : clarifier des exigences complexes en faisant s'accorder développeurs et métier sur des exemples de ce qui doit se passer. Gojko Adzic a publié en 2011 un livre du même titre, et des approches similaires sont apparues, dont Cucumber et son langage Gherkin. Cette tradition a popularisé les customer tests, mais avec des coûts : l'extraction de tableaux depuis des documents peut être lente et fragile, et Cucumber demande une couche de code d'interprétation, source de bugs et de malentendus.

James Shore, adopteur précoce de Fit et mainteneur de plusieurs implémentations, a fini désabusé. Les clients ne voulaient pas écrire les tableaux de test, donc il discutait avec eux puis écrivait lui-même les tests Fit. Fit et Gherkin ont ensuite été confiés aux équipes QA pour tester après coup, ce qui contredit l'objectif initial de faciliter la conversation avec les clients. Si les clients n'écrivent pas les tests, le coût de maintenance des runners n'en vaut pas la peine, et écrire les tests en code est plus sensé.

L'auteur pense que la situation actuelle change la donne :
1. Quand l'IA écrit l'essentiel du code, les développeurs sont dans la position de clients : ils décrivent ce qu'ils veulent et donnent un retour.
2. Écrire et maintenir la mécanique d'exécution des customer tests est rapide et peu coûteux pour les agents.

La specification by example répond aussi aux problèmes du SDD : des exemples rendent la description des critères d'acceptation beaucoup plus courte. En intégrant ces tests à la spécification, on la rend exécutable et impossible à contourner par les agents. Et ces specs ne deviennent pas obsolètes, puisqu'elles tournent en CI.

**Pratiques de test en Go.** La tradition Go est largement tabulaire. Le package `fmt` est testé via un tableau de structures (format, valeur, sortie attendue) et un court runner exécute chaque ligne. Beaucoup de fonctions de la bibliothèque standard sont testées ainsi. Go a aussi une pratique établie de scénarios en fichiers texte, notamment quand le test dépend de fichiers. L'outil en ligne de commande `go` est testé avec un DSL sur mesure : définir une variable d'environnement, créer un fichier, exécuter une commande (`go run`), vérifier la sortie d'erreur.

**Approval testing.** Une troisième tradition, popularisée par Llewellyn Falco : le système génère un fichier (séquence de calculs, rendu d'UI à un instant donné, représentation lisible de l'état interne) que des humains peuvent *approuver*. Une fois approuvé, le fichier est régénéré lors des exécutions suivantes, et toute différence signale un changement de comportement. Le runner peut venir d'une bibliothèque d'approval testing ou être généré ad hoc par un agent. Ce qui est regardé par les humains, c'est de la donnée de test, pas du code. Idée clé : rendre l'état et la sortie de l'application lisibles et « diffables ». Falco et Lada Kesseler expliquent la pratique dans une vidéo.

**Approved Scenarios et Approved Logs.** Ivett Ördög promeut depuis un moment les techniques décrites ici. Ses patterns Approved Scenarios et Approved Logs recommandent un DSL pour exprimer des customer tests. Le premier sert quand on spécifie le comportement en amont. Le second s'appuie sur le système en marche, qui produit une représentation textuelle de son état, ajustable pour générer de nouveaux tests, notamment sur des systèmes existants ou pour écrire un test en échec avant de corriger un bug. Un DSL typique comporte trois parties : la mise en place de l'état, la ou les actions, et l'état après les actions. Pour démarrer :
1. Choisir un format de DSL, probablement avec l'IA, et écrire un premier test.
2. Faire générer le parser et le runner par un agent.
3. Vérifier que le runner fonctionne correctement, en le confrontant au code de production.
4. L'agent ajoute des scénarios en prenant le premier test comme modèle.

Selon l'auteur, Approved Scenarios s'applique à un système déjà assez structuré pour permettre un premier test pertinent, comme le pattern Spike and Stabilize de Dan Terhorst-North. En partant de zéro, le premier test pourrait servir à générer un Walking Skeleton.

Ces deux patterns sont des instances du pattern **Constrained Tests** d'Ördög : un agent ne peut pas facilement « tricher » en écrivant des tests plus faibles que prévu. L'assertion est obligatoire dans la syntaxe du DSL, ce qui exige un DSL externe avec un parser. Dans un DSL interne (de simples fonctions du langage), un agent pourrait écrire des tests sans assertion ou avec des assertions faibles, et gonfler artificiellement la couverture. Le DSL externe rend cela moins probable. Le surcoût d'un DSL externe se justifie donc : la couverture devient un indicateur fiable de ce qui est testé.

### Conseils d'implémentation

**Pas toujours de bout en bout.** Les customer tests sont souvent implémentés en end-to-end via l'UI, ce qui les rend lents et fragiles. Une bonne pratique consiste à exécuter la plupart des tests en contournant l'UI, via la couche service, surtout quand la logique est plus complexe que l'interface (finance, par exemple). L'auteur cite un cas dans l'assurance : des règles complexes d'appariement entre un sinistre et un avocat. Écrire des customer tests a permis de bien comprendre l'attente du client, et le test a été implémenté au niveau service.

Autre problème : quand le point d'entrée du test est loin, en nombre d'appels, de la logique à exercer. Pour tester un composant « C », le test doit « persuader » un composant « A » de configurer « B » pour qu'il configure « C ». L'auteur compare cela à construire un bateau dans une bouteille. On peut plutôt écrire des customer tests directement sur le composant important. Exemple : un composant qui vérifie qu'une adresse IP figure dans une allowlist. L'allowlist était assez complexe pour qu'on ne se fie pas aux seuls tests end-to-end, donc l'équipe a écrit un customer test ciblé, implémenté comme test unitaire, avec son propre DSL (liste de tests YAML : allowlist avec id, plage CIDR, état activé ; puis IP et résultat attendu — par exemple, l'allowlist vide refuse tout). Utiliser un DSL de test pour chaque chose importante est peu coûteux, car l'IA construit les runners à bas prix.

**Customer tests pour l'UI.** Tester les UI est réputé difficile, alors qu'elles contiennent une logique importante. Les outils type Selenium sont lents et instables. Playwright réduit l'instabilité en automatisant l'attente du rendu, et le test de composants dans le navigateur est passé en *Trial* au Technology Radar de Thoughtworks. On peut aussi se passer du navigateur : JSDOM permet aux runners de monter des composants dans un DOM simulé et d'interagir comme un utilisateur ; les frameworks frontend populaires l'utilisent pour leurs tests de composants en processus. Aslak Hellesøy donne des pistes pour des tests end-to-end sub-milliseconde.

**Systèmes externes.** Les applications métier dépendent de services externes (paiement, mail, stocks…). Les tester de bout en bout avec ces services pose des problèmes : indisponibilité, lenteur, absence de version de test, contraintes diverses. L'auteur raconte une passerelle de paiement de test avec une carte de test dont il fallait régulièrement faire recharger le plafond de plusieurs millions d'euros par ses responsables, car les tests tournaient en continu. Autre exemple : une API de bourse de test qui respecte les horaires d'ouverture, donc inutilisable hors séance, ou des limiteurs de débit.

L'agentic coding exige un retour rapide et fiable, donc il faut pouvoir lancer les tests localement, sans services externes. On peut lancer des bases de données et serveurs de mail locaux. Pour les services tiers spécifiques, la solution traditionnelle (WireMock, Mountebank) demande beaucoup de configuration. Une approche émergente consiste à faire générer par des agents des simulateurs locaux des services externes à partir de leur API publiée. Justin McCarthy les appelle *Digital Twins* ; Clare Liguori les nomme *mock services* dans une présentation sur les gains de productivité avec les agents de codage.

Il est souvent utile d'exécuter le même test en processus pour un retour rapide, et hors processus en test d'intégration plus réaliste. Avec les tests-as-data, il suffit de faire générer par l'IA différents runners pour les mêmes données. Uberto Barbini décrit une technique similaire avec des tests-as-code, moins simple à adopter. Les articles de Martin Fowler et Ham Vocke approfondissent les tests en boîte noire avec dépendances externes.

**Protéger le harnais de test.** Les agents peuvent « tricher » : affaiblir ou désactiver des tests pour clore une tâche. C'est l'une des raisons de la perte de confiance. Quand l'essentiel des tests est dans des fichiers texte, on peut protéger ces fichiers de toute modification lorsqu'aucun changement de spec n'est attendu, ou au moins vérifier dans le contrôle de version qu'ils n'ont pas bougé. Une modification est plus difficile à manquer, et on l'inspecte avec moins de fatigue que du code de test.

| Situation | Changement du code de production ? | Changement des données de test ? | Changement du runner ? |
|---|---|---|---|
| Nouvelle fonctionnalité | Oui | Oui | Non |
| Refactoring du code de production | Oui | Non | Non |
| Amélioration de la couverture | Non | Oui | Non |
| Amélioration du DSL de test | Non | Oui | Oui |

Selon le type de tâche, on peut rendre en lecture seule, de façon que l'agent ne puisse la contourner, les fichiers qu'il ne doit pas modifier, ou vérifier en CI quels fichiers ont changé. Les hooks des harnais de codage donnent un retour rapide au modèle mais ne sont pas infaillibles. Il reste une marge de surprise : le runner est du code et peut être modifié, et l'implémentation du DSL peut aussi prêter à confusion.

**Valider les tests.** Même si les techniques réduisent le coût de relecture, le volume reste important : fatigue cognitive et risque de *cognitive surrender*. Deux stratégies : valider les tests, ou valider le produit autrement.

D'abord le **mutation testing** : on injecte volontairement des fautes dans le code de production (transformer un `+` en `-`, commenter une branche d'un `if`) et l'on vérifie qu'un test casse, avec un message d'erreur correct et informatif. On peut le faire à la main, demander à l'IA de le faire, puis adopter une bibliothèque et l'intégrer à la CI.

Le mutation testing prouve que les tests détectent les fautes, mais pas que ce qu'ils spécifient est correct. Il faut valider les sorties attendues avec un **oracle**, quelqu'un ou quelque chose capable de dire la sortie correcte pour toute entrée. Parfois c'est seulement l'expert métier, mais on trouve souvent d'autres oracles : réglementations officielles, documents de conformité, manuels techniques, documentation d'API. Pour un interpréteur COBOL, l'auteur a fourni aux agents les manuels IBM officiels (PDF et texte) pour le dialecte IBM i. Autre oracle : une implémentation alternative, par exemple un algorithme simple en force brute comparé à un algorithme complexe et efficace. Pour le même interpréteur COBOL, tous les customer tests, en grande partie générés par IA, devaient passer de la même façon sur un vrai système IBM i et sur son portable, ce qui validait qu'ils spécifiaient le même comportement que la machine IBM.

Avantage supplémentaire des tests-as-data : exécuter les mêmes tests dans plusieurs environnements en faisant écrire un autre runner, ce qui est pratique en cas de réécriture de système (tests de caractérisation contre l'ancien et le nouvel environnement).

**Au-delà des tests par l'exemple.** Les tests précédents sont basés sur des exemples. Le *property-based testing* (PBT) est complémentaire : il exerce le système avec une grande variété d'entrées aléatoires pour vérifier qu'aucune séquence ne le mène à un état indésirable. Au minimum, aucune entrée ne provoque de crash ; plus sophistiqué, on vérifie des invariants (par exemple, le solde d'un client n'est jamais négatif) ou on compare à un oracle.

Selon l'application, on peut inventer d'autres moyens : pour un jeu, faire jouer l'IA contre elle-même des centaines de parties ; pour un compilateur, lui faire implémenter un programme complexe et observer ses performances ; pour une application web, simuler des utilisateurs avec un outil comme agent-browser. L'auteur suggère aussi de demander directement à l'agent de proposer d'autres idées.

### Limites d'applicabilité

- Ces techniques conviennent aux systèmes de production. Pour un prototype, une preuve de concept ou une expérience, apprendre vite prime sur l'évolution sûre du système. On peut ensuite jeter le prototype et le reconstruire avec des tests, ou le stabiliser et ajouter la couverture après coup.
- La mécanique d'un DSL externe demande du travail : s'assurer qu'il exprime bien ce que l'on veut, et que runner, printers et parsers sont corrects. Cela se justifie si l'on relit ces tests, au moins un échantillon. Parfois il est plus rapide et moins cher de laisser le modèle écrire ses tests comme il veut, surtout si d'autres moyens valident le système.
- Les grands pas rendent plus difficile pour les humains de bien comprendre le fonctionnement du système. Comprendre l'architecture interne reste important, et d'autres techniques sont nécessaires pour l'acquérir et l'entretenir.
- Ces approches ne suffisent souvent pas à garantir la correction. D'autres techniques de test automatisé existent et, surtout, le test exploratoire humain est toujours recommandé.

### Conclusion

Le point de départ : de nombreux développeurs qui donnent beaucoup d'autonomie à l'IA ne jugent pas leur couverture de tests fiable, surtout parce que les tests générés sont difficiles à lire et changent dès que le code de production change, même pour de simples refactorings.

La solution proposée :
- des customer tests qui parlent le langage du client (ce qui inclut aujourd'hui les développeurs) ;
- des tests en boîte noire au niveau du système ou du composant ;
- des tests paramétrés tabulaires quand c'est possible ;
- des DSL de test ad hoc là où les tableaux ne suffisent pas ;
- les données de test (tableaux ou scénarios) déplacées dans des fichiers texte faciles à distinguer du code de test ;
- un test runner généré par IA qui exécute ces fichiers.

Les tests deviennent plus expressifs, dépourvus de détails non pertinents, robustes au refactoring et plus faciles à protéger contre des changements inattendus des agents. Cela aide aussi à écrire des specs qui reposent sur autre chose que de la prose Markdown. Ces techniques clarifient la spécification fonctionnelle et font partie d'un *engineering harness*. Elles doivent être associées à d'autres : mutation testing, tests basés sur les propriétés, linters et scanners, tests exploratoires manuels.

Ce sujet est d'actualité car la plupart du code, tests compris, sera vraisemblablement écrit par des machines. Il faut façonner ces tests pour que les gens gardent le contrôle. Pour commencer, on peut formuler ses tests dans le langage du client et suivre le processus Constrained Tests décrit plus haut.

### Avertissement et remerciements

L'article est le point de vue d'un praticien et ne représente pas nécessairement celui de son employeur. L'auteur invite à retenir ce qui est utile et à prêter attention à ce que dit son propre système. Plusieurs relecteurs ont commenté les brouillons : Ben O'Mahony, Birgitta Böckeler, David Farley, David Lucas, Gabriele Lana, Ivett Ördög, James Shore, Joshua Kerievsky, Martin Fowler, Max Kanat-Alexander, Paolo Perrotta, Premanand Chandrasekaran, Valentina Servile et Wei Zhang. L'auteur indique avoir utilisé l'IA pour le brainstorming, la recherche, la critique et la relecture, mais avoir écrit lui-même toute la prose.

## Pourquoi ça compte
La perte de confiance dans les tests générés par IA est l'un des principaux freins à l'adoption des agents de codage sur des systèmes de production. L'article propose une approche concrète, qui s'appuie sur des pratiques éprouvées (specification by example, approval testing). Il recentre le rôle du développeur sur la définition du contrat plutôt que sur la relecture de code.
