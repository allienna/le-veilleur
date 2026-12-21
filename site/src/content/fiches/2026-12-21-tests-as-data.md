---
title: "Tests as data"
date: 2026-12-21
url: "https://programmingdigest.net/links/23964/8e384055-4ef6-4411-8656-1644e3ae163f/email"
keywords: ["tests automatisés", "agents de codage IA", "customer tests", "tests comme données", "DSL de test", "approval testing"]
theme: "Software"
tone: "opinion"
used_in: ["2026-12-21"]
---

## Résumé
L'auteur observe que, lorsque des agents IA écrivent à la fois le code de production et les tests, les développeurs ne font plus confiance à leurs tests. Les agents les refactorent, ils sont verbeux, couplés à l'implémentation et ne prouvent pas toujours la correction du code. Il propose de traiter les développeurs comme les « clients » du code généré. Le contrat entre humains et IA devient alors un ensemble de customer tests, black box, exprimés comme des données (tableaux, YAML, DSL texte) et exécutés par un petit test runner que l'IA génère à bas coût. Ces données sont plus lisibles, résistantes au refactoring et faciles à protéger contre les modifications involontaires. Cela doit s'accompagner de mutation testing, de property-based testing et d'exploration manuelle.

## Points clés
- Dans des entretiens avec 26 développeurs, tous disaient ne pas faire confiance à leurs tests, car l'IA refactore le code et les tests au fil des évolutions.
- Les tests générés par IA sont volumineux, difficiles à lire et couplés à l'implémentation (mocks, stubs). Ils confirment souvent le comportement actuel, bugs compris, plutôt que le comportement attendu.
- Quand l'IA écrit le code, les développeurs deviennent des clients. Les customer tests, écrits dans le langage du métier et en black box, deviennent donc le contrat principal.
- Tests-as-data : on ne garde que les faits (entrée, sortie attendue, état initial) dans des tables, du YAML ou un DSL externe, avec des parsers et des printers. Un test runner généré par l'IA les exécute. Les fichiers de données se protègent plus facilement (lecture seule, contrôles CI, diff).
- Cette approche prolonge Fit, la Specification by Example, les tests tabulaires de Go, l'Approval Testing et les patterns Approved Scenarios/Logs et Constrained Tests d'Ivett Ördög. Un DSL externe empêche l'agent d'écrire des tests sans assertion.
- Il faut compléter par du mutation testing, des oracles (documentation officielle, implémentation alternative), du property-based testing et de l'exploratoire humain. Cela ne convient pas aux prototypes, et les grands pas rendent plus difficile la compréhension de l'architecture.

## Analyse approfondie
*Note : cette section est une restitution détaillée et structurée en français du contenu de la source, et non une traduction intégrale mot à mot.*

### Titre et thèse
**Tests as data** (publié le 11 novembre 2026), sous-titre : « S'assurer que le code généré par l'IA fait ce que nous voulons ».

Le test automatisé pose problème à l'ère des assistants de codage IA. Quand les agents écrivent le code de production et les tests, les développeurs risquent de perdre l'assurance que les tests protègent des erreurs fonctionnelles. L'auteur avance trois affirmations :
1. Quand l'IA écrit le code, les développeurs deviennent ses clients.
2. Les tests clients (customer tests), et non les tests développeurs, deviennent donc le contrat principal entre humains et IA.
3. Déplacer ce contrat dans des données de test plutôt que dans du code de test le protège mieux contre les modifications inattendues par les agents.

L'ensemble vise des tests lisibles par des humains. Les parsers DSL et les test runners sur mesure coûtaient cher à écrire et à maintenir. L'IA les rend désormais peu coûteux.

### Introduction

#### Problèmes du code généré par IA
Au début de 2026, l'auteur a mené des entretiens avec 26 développeurs d'une organisation très investie dans le développement avec des agents de codage. À la question « faites-vous confiance à nos tests ? », y compris chez Thoughtworks, qui se targue de la qualité de ses tests, la réponse était invariablement négative. Même relus à leur création, les tests sont ensuite refactorés par l'IA avec le code existant à chaque nouvelle fonctionnalité. Les développeurs ne sont alors plus sûrs qu'ils garantissent le bon comportement.

Écrire des tests automatisés a été une avancée majeure de la fin du XXe siècle. Le plus pratique est le test-first, puis le TDD, un test à la fois. Cela a permis de livrer des logiciels métier presque sans bugs, à une fraction du coût des spécifications formelles. En 2026, les agents génèrent des tests même sans qu'on le demande. On pourrait espérer le même niveau de correction, mais l'expérience courante dit le contraire. Plusieurs rapports début 2026 montrent une dégradation de la qualité du code déployé. L'auteur ignore les causes, mais juge plausible qu'une baisse de qualité des tests fonctionnels en fasse partie.

#### Problèmes des tests générés par IA
Avec une forte autonomie de l'IA, il faut lui faire confiance pour écrire de bons tests, car tout écrire à la main n'est plus réaliste. L'IA refactore les tests parce que la signature d'une fonction change : ce n'est pas une erreur. Mais lire du code de test généré est encore plus ennuyeux que lire du code de production, et on ne peut pas attendre des développeurs qu'ils relisent tout à chaque étape.

Autre problème : le couplage à l'implémentation. Si on demande à un agent de « couvrir le module X de tests unitaires », il produit beaucoup de tests avec force mocks et stubs. Un test doit échouer quand le code renvoie un mauvais résultat ou produit de mauvais effets de bord. Or les tests très mockés cassent dès que l'implémentation change, même pour un refactoring inoffensif : ce sont des faux positifs. Ils ne prouvent pas non plus que « pour l'entrée X, la sortie doit être Y ». Ils montrent seulement que « l'appel de A invoque B ». Et l'IA écrit le plus souvent des tests qui confirment l'implémentation actuelle, bugs inclus.

En résumé, les tests générés sont problématiques parce que :
- le volume de code de test est grand ;
- le code de test est difficile à lire ;
- les tests sont couplés à l'implémentation ;
- ils peuvent ne même pas prouver que le code est correct.

Imposer que les humains écrivent tous les tests annulerait l'essentiel du bénéfice économique des agents. Existe-t-il un moyen d'écrire des tests bien plus faciles à lire et à écrire pour les humains ? C'est l'objet de l'article.

#### Problèmes des specs générées par IA
Beaucoup de développement assisté par IA suit une forme de spec-driven development (SDD). Aligner l'IA avant de coder est utile, par exemple en lui faisant poser des questions. Mais les « spécifications » en prose Markdown posent problème :
- Le volume de prose générée est difficile à lire. La fatigue conduit à accepter les plans après un coup d'œil rapide, ce que quelqu'un a appelé la *cognitive surrender* (reddition cognitive).
- La maintenance : que faire des specs une fois la fonctionnalité terminée ? Les ensembles de specs durables finissent par devenir trop volumineux.
- Les LLM ne respectent pas toutes les spécifications détaillées. Ils peuvent abandonner des parties pour déclarer « terminé » plus tôt.
- Surtout, l'anglais est ambigu et n'offre pas la précision d'un langage de programmation. Les specs en prose ne s'exécutent pas, les tests si.

#### Ce que propose l'auteur
Les tests visés doivent :
1. prédire le succès en production : s'ils passent, on a confiance que la fonctionnalité est correctement implémentée ;
2. résister au refactoring ;
3. être aussi faciles à lire que possible.

Les techniques proposées :
- **Customer tests** : écrits dans le langage du client.
- **Black box** : tester le système ou ses composants de l'extérieur, sans mentionner de détails d'implémentation.
- **Tests-as-data** : se concentrer sur l'essentiel (entrée, sortie ou effets de bord attendus, mise en place), « juste les faits », sans détails d'implémentation dans le code de test.
- **Test DSL** : trouver les représentations textuelles les plus directes de l'entrée, de la sortie et de l'état du système, compréhensibles par un expert du domaine et produisant un *diff* propre en cas d'échec.

Quand l'IA écrit le code, les développeurs deviennent en quelque sorte des clients. Les tests sont un contrat décrivant ce que le code doit faire pour nous. Les placer dans des fichiers de données interprétés par un test runner relativement petit les protège mieux d'une manipulation inattendue par l'IA, et la même IA écrit facilement ces runners.

Et le TDD ? Faire suivre le TDD canonique à l'IA est difficile, car elle génère d'abord beaucoup de code. Les agents semblent plus performants quand on leur dit ce qu'on veut et comment valider le résultat, et moins quand on ajoute des instructions sur la manière d'y arriver. Ces techniques fournissent ce « comment valider ». On peut y voir du test-first à plus grands pas. Les petits pas restent plus sûrs en général, mais l'article cherche à permettre de grands pas en sécurité.

### Techniques de base

#### Customer tests
Écrire des tests était l'une des pratiques originelles de l'Extreme Programming. On parle de « tests développeur » (la plupart disent *tests unitaires*). Une autre pratique d'origine était le *customer test*, ou test d'acceptation : un test écrit dans le langage du client, décrivant ce que le logiciel doit faire du point de vue des utilisateurs. Un client peut comprendre ce qu'il prouve, ce qui aide à aligner clients et développeurs. Quand une machine écrit l'essentiel du code, les développeurs jouent de plus en plus le rôle de clients : ils spécifient le comportement sans détails d'implémentation, qu'ils délèguent à l'IA.

L'auteur pense donc que **les customer tests sont le type de test principal sur lequel s'appuyer, surtout quand le code de production est généré par IA**. Les tests unitaires restent utiles, mais ne sont pas la source de vérité première pour spécifier le comportement.

Les customer tests :
- définissent le contenu fonctionnel d'une user story : s'ils passent, elle est fonctionnellement complète ;
- protègent des régressions : un test qui passe doit toujours passer, jusqu'à ce que la règle métier change ;
- soutiennent le refactoring, car ils testent le comportement et non l'implémentation ;
- surtout, assurent l'alignement entre développeurs et clients, qui peuvent lire le test et vérifier qu'on teste la bonne chose.

En revanche, ils peuvent être difficiles à manier : implémentés en end-to-end, ils sont lents et instables (flaky). Des solutions suivent.

#### Se concentrer sur l'essentiel
L'article donne deux tests Java d'un endpoint `/hello` : sans paramètre, la réponse est « Hello, world! » ; avec `name=Joe`, c'est « Hello, Joe! ». Le code est noyé de boilerplate (construction de la requête HTTP, envoi, assertions). L'essentiel tient en trois éléments : le *nom du test*, l'*entrée* et la *sortie attendue*. Tout le reste masque l'intention.

On peut donc écrire un fichier YAML : une suite « greetings » avec des tests (« default greeting », « personalised greeting »), chacun avec une requête (ressource, nom) et le greeting attendu. Ce fichier alimente un test paramétré que l'IA écrit très facilement. Le processus normal :
1. Esquisser un exemple du *DSL* de test souhaité.
2. Faire écrire un test runner par l'IA.
3. Humains et IA ajoutent d'autres cas, par exemple « le nom ne doit pas être entièrement composé d'espaces », avec une erreur attendue.

On peut aller plus loin avec une table CSV (colonnes : test_name, resource, name, greeting, error). Un tableau permet de voir d'un coup d'œil les cas couverts et ceux qui manquent, et facilite l'ajout de cas.

C'est l'essence des tests-as-data. Ils répondent à la perte de confiance parce qu'ils sont (1) centrés sur ce qui intéresse le développeur-client, (2) plus résistants au refactoring et (3) plus faciles à surveiller quand l'IA les modifie, puisqu'ils sont dans des fichiers texte. Les tables conviennent quand entrée, état initial et sortie sont des valeurs scalaires. Pour des données structurées, il faut des scénarios structurés.

#### Tous les tests ne tiennent pas dans un tableau
L'auteur découvre l'idée de customer tests dans le livre de Ron Jeffries, *Extreme Programming Adventures in C#* (2004), qui décrit un éditeur d'articles en XML. Son premier test (réécrit pour la clarté) a un bloc « avant » (deux paragraphes, curseur « | » au milieu du premier), une action (« appuyer sur entrée ») et un bloc « après » (le paragraphe est coupé et une nouvelle ligne vide apparaît). Ce test vit dès le départ dans un fichier texte, et Jeffries montre comment écrire un runner simple.

Autre exemple : pour les interpréteurs et compilateurs, l'auteur juge l'approche waterfall (grammaire d'abord, puis chaque étage) moins efficace que partir du plus simple programme significatif (« Hello, world! ») et ajouter les fonctionnalités test par test. Avec des agents de codage, cela permet d'écrire sans risque des interpréteurs très complexes. L'exemple est un interpréteur BASIC : des tests YAML avec un champ `program` (lignes BASIC utilisant `LEN`, `LEFT$`) et un champ `expected` listant les sorties.

Pour une application web (une todo-list), le scénario suit le schéma `GIVEN model` / `WHEN user` / `THEN page` / `THEN model` : l'état initial est deux todos (un coché, un non), l'action est de cliquer sur le toggle de « buy milk », et on attend l'affichage « 2 items left » et un modèle mis à jour. L'affichage est simplifié du HTML vers une représentation texte. Elle s'insère facilement dans les tests, produit un diff clair en cas d'échec et résiste aux changements d'apparence. La fonction qui transforme le HTML ou le DOM en texte s'appelle une « projection », ou plus simplement un *printer*.

Un second printer montre le contenu de l'état interne de l'application (section `THEN model`). Pour une opération censée changer l'état, on ne doit pas se contenter de voir le changement dans l'UI : il faut vérifier que l'état persistant a aussi changé. L'exemple emploie aussi deux *parsers* : l'un pour `GIVEN model`, qui met en place l'état de départ, l'autre pour `WHEN user`, qui reconnaît un vocabulaire d'opérations applicables. Le printer et le parser de l'état doivent pouvoir accéder à l'état de l'application, par exemple via un *side channel*. Tous ces mécanismes se retrouvent dans un test runner qu'un agent génère aisément.

### S'appuyer sur des traditions existantes

#### Fit et *specification by example*
Ward Cunningham, à l'origine de beaucoup d'idées popularisées par l'XP, raconte que vers 2002 ses clients fournissaient leurs spécifications dans des documents Excel. Fatigué de recopier les données dans le code de test, il a écrit un programme qui lit Excel et exécute les tests. Les clients pouvaient ainsi étendre et affiner la spécification, et lui vérifier que ses programmes y correspondaient. Il a appelé l'outil Fit, qui a des implémentations dans plusieurs langages.

En 2004, Martin Fowler a publié son article sur la Specification by Example : clarifier des exigences compliquées en faisant s'accorder développeurs et métier sur des *exemples de ce qui doit arriver*. Gojko Adzic a publié un livre du même titre en 2011, à l'époque où des approches similaires émergeaient, dont les plus populaires étaient Cucumber et son langage Gherkin.

Cette tradition a popularisé les customer tests, mais pas sans coûts : extraire automatiquement des tables de documents est lent et fragile, et Cucumber demande une couche de code d'interprétation, source de bugs et de malentendus. James Shore, adopteur précoce de Fit et mainteneur de plusieurs implémentations, a fini désabusé : le but premier de l'outil est d'améliorer la communication avec les clients, mais la plupart ne voulaient pas écrire les tables. Il discutait avec eux puis écrivait lui-même les tests Fit. L'usage de Fit et Gherkin a ensuite été souvent délégué à des équipes QA testant après coup, ce qui contredit le but initial. Il en a conclu que, si les clients n'écrivent pas les tests, le coût de maintenance des runners ne vaut pas la peine et qu'écrire les tests en code est plus sensé.

L'auteur pense que la situation actuelle change ce constat :
1. Quand l'IA écrit l'essentiel du code, les développeurs sont dans la position des clients : ils décrivent ce qu'ils veulent et donnent du feedback.
2. Écrire et maintenir la machinerie qui exécute les customer tests est rapide et peu coûteux pour les agents.

La Specification by Example peut aider avec les problèmes du SDD, en clarifiant les critères d'acceptation par des exemples, donc avec une description bien plus courte. En faisant de ces tests une partie intégrante de la spécification, on la rend exécutable et impossible à contourner par les agents. Elle ne périme pas non plus, puisqu'elle s'exécute en CI.

#### Pratiques de test en Go
Dans la tradition du langage Go, la plupart des tests sont tabulaires. Le package `fmt` est testé avec un tableau de structs (format, valeur, sortie attendue), par exemple `%x` appliqué à « abc » donne « 616263 ». Un petit runner exécute toutes les lignes contre la fonction `fmt`. Beaucoup de fonctions de la bibliothèque standard sont testées ainsi.

Go a aussi une pratique établie de scénarios dans des fichiers texte, notamment quand le test dépend de fichiers ou vérifie leur création. L'outil en ligne de commande `go` est testé avec un DSL sur mesure qui permet de définir une variable d'environnement, de préparer un fichier, d'exécuter une commande (`go run hello.go`) et de vérifier la sortie sur stderr.

#### Approval testing
Troisième tradition pertinente : les Approval Tests, popularisés par Llewellyn Falco. On fait générer par le système un fichier représentant une séquence de calculs, l'aspect de l'UI à un instant donné ou une représentation lisible de l'état interne. Le point central est que cette représentation est *compréhensible par des humains*, qui peuvent l'*approuver*. Une fois approuvé, le fichier peut être régénéré aux exécutions suivantes, et toute différence signale un changement de comportement. Le runner peut venir d'une bibliothèque ou être généré ad hoc par un agent. Ce qui compte ici, c'est que ce que les humains regardent est de la donnée de test, pas du code de test.

Idée clé : rendre l'état et la sortie de l'application lisibles et « diffables », afin qu'un test en échec montre un diff textuel net entre attendu et obtenu. (L'article renvoie à une vidéo de Llewellyn Falco et Lada Kesseler.)

#### Approved Scenarios et Approved Logs
Ivett Ördög promeut depuis un moment les techniques décrites ici. Elle a publié les patterns Approved Scenarios et Approved Logs, qui recommandent un DSL pour exprimer des customer tests. Le premier sert à spécifier le comportement en amont. Le second s'appuie sur le système en marche pour générer une représentation textuelle de son état, qu'on peut retoucher pour créer de nouveaux tests, notamment sur des systèmes existants ou pour écrire un test en échec avant de corriger un bug.

Un DSL typique a trois parties : la mise en place de l'état du système, la ou les actions, et une représentation de l'état après les actions. Pour démarrer :
1. Choisir un format de DSL, probablement avec l'IA, et écrire un premier test.
2. Faire générer par un agent le parser DSL et le test runner.
3. Le développeur vérifie que le runner fonctionne en le confrontant au code de production.
4. L'agent ajoute des scénarios en prenant le premier test comme modèle.

Selon l'auteur, Approved Scenarios s'applique à un système qui a déjà assez de structure pour permettre un premier test significatif, comme le pattern Spike and Stabilize de Dan Terhorst-North. En partant de zéro, le premier test pourrait servir à générer un Walking Skeleton.

Les deux patterns sont des instances du pattern Constrained Tests d'Ördög : un agent ne peut pas facilement « tricher » en écrivant des tests plus faibles que prévu. Rendre l'assertion obligatoire dans la syntaxe du DSL le rend moins probable, ce qui suppose un DSL externe avec un parser. Selon elle, avec un DSL interne (de simples fonctions du langage), un agent pourrait écrire des tests sans assertion ou avec des assertions faibles, et gonfler artificiellement la couverture. Un DSL externe, où l'assertion est partie intégrante de la syntaxe, rend cela moins probable. Le pattern vise à ce que la couverture indique fiablement quelles parties du code sont testées, ce qui justifie la surcharge d'un DSL externe.

### Conseils d'implémentation

#### Pas toujours du end-to-end
Implémenter les customer tests en end-to-end via l'UI est courant, mais ce n'est pas la seule voie : tout en end-to-end rend les tests lents et fragiles. Mieux vaut exécuter la plupart des tests en contournant l'UI, via la couche de service (les classes ou fonctions appelées par l'UI et d'autres points d'entrée pour exécuter les opérations métier). C'est pertinent quand la logique est bien plus complexe que l'UI, par exemple en finance. L'auteur cite un cas d'assurance : un ensemble complexe de règles pour apparier un sinistre à un avocat. Les customer tests ont permis de bien comprendre ce que le client voulait, et ont été implémentés au niveau service.

Autre problème : quand le point d'entrée du test est loin, en nombre d'appels, de la logique à exercer. Pour tester la logique d'un composant « C », le test doit « persuader » A de configurer B, qui configure C : c'est comme construire un bateau dans une bouteille avec des bâtons. On peut s'en passer : pour un composant important à spécifier en détail, on écrit directement des customer tests dessus. L'exemple est un composant qui vérifie si l'adresse IP de l'utilisateur figure dans une allowlist. La liste étant assez complexe, on a écrit un customer test ciblé, implémenté comme test unitaire avec son propre DSL YAML : une allowlist (id, `ip_or_cidr`, `is_enabled`) puis des vérifications `is_ip_allowed` avec résultat attendu, couvrant le flag d'activation, l'échec fermé (fail closed) sur liste vide et la correspondance IPv4 /32. Utiliser un DSL de test pour chaque point important est désormais peu coûteux, car l'IA construit les runners à très bas prix.

#### Customer tests pour l'UI
Tester les UI est notoirement difficile, alors qu'elles contiennent souvent une logique importante. Les outils de type Selenium sont lents et instables. Playwright réduit l'instabilité en automatisant l'attente du rendu. Le browser-based component testing est récemment passé en *Trial* dans le Technology Radar de Thoughtworks. D'autres approches évitent le navigateur : JSDOM monte les composants dans un DOM simulé et permet d'interagir comme un utilisateur ; les frameworks frontend populaires s'en servent pour leurs tests de composants en processus. Aslak Hellesøy donne aussi des pistes pour des tests end-to-end sous la milliseconde.

#### Gérer les systèmes externes
Les applications métier dépendent de services externes (passerelles de paiement, serveurs mail, inventaire…). Tester en end-to-end contre eux pose des problèmes : indisponibilité, lenteur, absence de version de test, ou environnement de test peu pratique. L'auteur raconte avoir travaillé avec une passerelle de paiement de test et une carte de test dont il fallait régulièrement faire réapprovisionner le plafond de quelques millions d'euros, car les tests tournaient en continu. Autre exemple : l'API de test d'une bourse qui respecte les horaires réels, donc impossible à utiliser hors séance, avec en plus des limiteurs de débit.

Un critère de succès du codage agentique est un feedback rapide et fiable : il faut pouvoir lancer les tests, même end-to-end, en local sans services externes. On peut faire tourner des bases de données et serveurs mail locaux. Pour les services tiers sur mesure, la solution traditionnelle est WireMock ou Mountebank, avec des instructions précises, ce qui demande beaucoup de travail. Une approche émergente consiste à faire générer par des agents des simulateurs locaux des services externes, à partir de l'API publiée. Justin McCarthy l'a popularisée sous le nom de Digital Twins ; Clare Liguori les appelle *mock services* dans une présentation sur les gains de productivité avec les agents.

Il est souvent utile de lancer le même test en processus pour un feedback rapide, et hors processus comme test d'intégration avec des dépendances plus réalistes. Avec les tests-as-data, il suffit que l'IA génère différents runners pour les mêmes tests. Uberto Barbini a expliqué une technique similaire en tests-as-code, moins directe à adopter. Le sujet des tests black box avec dépendances externes est vaste ; voir les articles de Martin Fowler et de Ham Vocke.

#### Protéger le harnais de test
Les agents peuvent « tricher » : pour déclarer la tâche finie, affaiblir ou désactiver des tests. C'est une des raisons de la perte de confiance. Quand l'essentiel des tests est dans des fichiers texte, les développeurs peuvent les protéger de toute modification quand aucun changement de spec n'est attendu, ou au moins vérifier en contrôle de version qu'ils n'ont pas été modifiés. Il est plus difficile de manquer une modification, et on peut inspecter les données avec moins de fatigue qu'avec du code de test.

| Quand | Changements du code de production ? | Changements des données de test ? | Changements du runner ? |
|---|---|---|---|
| Nouvelle fonctionnalité | Oui | Oui | Non |
| Refactoring du code de production | Oui | Non | Non |
| Amélioration de la couverture | Non | Oui | Non |
| Amélioration du DSL de test | Non | Oui | Oui |

Selon le type de tâche, on peut protéger les fichiers qu'on n'attend pas de voir modifiés en les rendant en lecture seule de façon que l'agent ne puisse pas contourner, ou via un contrôle CI vérifiant quels fichiers ont changé. Les hooks des harnais de codage donnent un feedback rapide au modèle qui tente de modifier ce qu'il ne devrait pas, mais ne sont pas infaillibles. L'IA peut encore nous surprendre : le runner est du code et peut être modifié, et l'implémentation du DSL est aussi source de confusion. D'où les techniques complémentaires suivantes.

#### Valider les tests
Quand l'IA écrit une partie ou la plupart des tests, il reste un problème de revue. Les techniques ci-dessus la rendent moins coûteuse, mais le volume reste significatif, avec fatigue cognitive et risque de cognitive surrender. Deux stratégies : valider les tests, et valider autrement le produit.

D'abord le **mutation testing** : on injecte volontairement des fautes dans le code de production et on vérifie qu'un test casse, avec un message d'erreur correct et informatif. Le plus simple est de modifier à la main (transformer un `+` en `-`, commenter une branche d'un `if`). On peut demander à l'IA d'en faire, puis adopter une bibliothèque qui automatise le processus en CI.

Le mutation testing prouve que les tests détectent les fautes, mais pas qu'ils spécifient quelque chose de correct. Il faut valider la sortie attendue grâce à un *oracle*, quelqu'un ou quelque chose qui sait quelle sortie est correcte pour toute entrée. Parfois le seul oracle est une personne (l'expert du domaine), mais il en existe d'autres : documentation officielle, réglementations, documents de conformité internes, manuels techniques, docs d'API. Pour un interpréteur COBOL, l'auteur a fourni les manuels officiels IBM (PDF et texte) afin que les agents disposent d'une source faisant autorité pour le dialecte des machines IBM i.

Une implémentation alternative peut aussi servir d'oracle, par exemple un algorithme simple en force brute comparé à un algorithme complexe et efficace. Dans le même projet COBOL, tous les customer tests devaient passer de la même façon sur un vrai système IBM i que sur son ordinateur portable, ce qui validait que les tests, surtout générés par IA, spécifiaient le même comportement que la machine IBM. Autre avantage des tests-as-data : exécuter les mêmes tests dans plusieurs environnements en faisant écrire un autre runner, utile pour réécrire un système avec des tests de caractérisation exécutés sur l'ancien et le nouvel environnement.

#### Au-delà des tests par l'exemple
Les tests vus jusqu'ici sont basés sur des exemples. Le property-based testing (PBT), complémentaire, exerce le système avec une grande variété d'entrées aléatoires pour vérifier qu'aucune séquence d'entrées ne le conduit dans un état indésirable. Au minimum, qu'aucune entrée ne provoque de crash ; plus finement, la vérification d'invariants (par exemple « le solde client ne doit jamais être négatif ») ou la comparaison avec un oracle.

Selon la nature de l'application, on peut trouver d'autres moyens créatifs : pour un jeu, faire jouer des centaines de parties à l'IA contre elle-même ; pour un compilateur, lui faire écrire un programme complexe et voir comment il tourne ; pour une application web, simuler des utilisateurs et des parcours via un outil comme agent-browser. On peut demander à son agent d'autres idées.

### Limites d'applicabilité
Ces techniques conviennent aux systèmes de production. Tout effort de développement n'en a pas besoin : au démarrage, on peut générer un prototype, explorer l'espace des possibles et observer ce que produit l'agent, sans trop se soucier des tests, car apprendre vite prime sur faire évoluer le système en sécurité. Une fois les besoins mieux compris, on jette le prototype pour le reconstruire avec des tests, ou on le stabilise et on ajoute la couverture après coup.

La machinerie d'un DSL externe demande un travail supplémentaire pour s'assurer qu'il exprime bien ce qu'on veut et que le runner, les printers et les parsers sont corrects. Cela se justifie si l'on relit ces tests, au moins un échantillon. Parfois il est plus judicieux de laisser le modèle écrire les tests comme il veut, plus vite et moins cher, surtout si d'autres moyens valident que le système fait ce qu'on veut.

Les grands pas permis par ces techniques compliquent la compréhension du fonctionnement du système par les humains. Comprendre l'architecture interne reste important, et d'autres techniques sont nécessaires pour l'acquérir et la maintenir. Ces approches ne suffisent souvent pas à garantir la correction du système ; d'autres techniques de test automatisé peuvent s'y ajouter et, surtout, le test exploratoire humain est toujours recommandé.

### Conclusion
Point de départ : beaucoup de développeurs qui donnent une forte autonomie à l'IA ne jugent pas la couverture de tests digne de confiance, surtout parce que les tests générés sont difficiles à lire et changent dès que le code de production change, même pour des refactorings.

La solution proposée consiste en :
- des customer tests dans le langage du client (qui inclut désormais les développeurs) ;
- des tests black box au niveau système ou composant ;
- des tests paramétrés tabulaires quand c'est applicable ;
- des DSL de test ad hoc quand les tables ne suffisent pas ;
- des données de test (tables ou scénarios) déplacées dans des fichiers texte faciles à distinguer du code de test ;
- un test runner généré par IA qui exécute ces fichiers.

Cela améliore la fiabilité des tests : plus expressifs, dépourvus de détails non pertinents, robustes au refactoring et plus faciles à protéger des changements inattendus par les agents. Cela aide aussi à écrire des specs qui reposent sur autre chose que de la prose Markdown pour garantir le comportement voulu.

Ces techniques clarifient la spécification fonctionnelle et font partie d'un harnais d'ingénierie. Elles doivent être associées à d'autres : mutation testing, tests basés sur les propriétés, linters et scanners, test exploratoire manuel par des humains.

C'est d'actualité, car la plupart du code sera de plus en plus écrit par des machines, tests compris. Il faut façonner ces tests de manière à ce que les gens gardent le contrôle. On peut commencer en formulant ses tests dans le langage du client et en suivant le processus décrit pour les Constrained Tests.

### Avertissement et remerciements
L'article exprime le point de vue d'un praticien, pas nécessairement celui de son employeur ; chaque situation est différente. Plusieurs relecteurs (dont Birgitta Böckeler, Martin Fowler, James Shore, Ivett Ördög, parmi d'autres) ont commenté des brouillons. L'auteur a utilisé l'IA pour le brainstorming, la recherche, la critique et la relecture, mais affirme que toute la prose est de lui. Révision significative : publication le 11 novembre 2026.

## Pourquoi ça compte
Quand les agents de codage écrivent aussi les tests, la confiance dans les suites de tests est un enjeu central de qualité logicielle. Cet article propose une réponse concrète et peu coûteuse : des tests-as-data lisibles, protégeables et exécutés par des runners générés par IA. Il s'adresse à toute équipe qui industrialise le développement assisté par IA.
