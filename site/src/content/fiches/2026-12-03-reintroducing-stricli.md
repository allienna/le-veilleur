---
title: "Reintroducing Stricli"
date: 2026-12-03
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fbloomberg.github.io%2Fjs-blog%2Fpost%2Freintroducing-stricli%3Futm_source=tldrdev/1/010001a236aefcf9-80bb202c-05e7-4c7b-a88d-339f04c2f3f4-000000/deCSorZO8V6zi8LlrB4E0doC0oUomOecH8ZIP4sQCwM=452"
keywords: ["CLI", "TypeScript", "Stricli", "Bloomberg", "open source", "type safety"]
theme: "Software"
tone: "news"
used_in: ["2026-12-03"]
---

## Résumé
Bloomberg présente à nouveau Stricli, son framework open source pour construire des interfaces en ligne de commande (CLI) type-safe en TypeScript, initialement publié en 2024. L'article met en avant deux atouts majeurs : des garanties de typage fortes à la compilation comme à l'exécution, et un chargement dynamique du code via `import()` pour n'exécuter que ce qui est nécessaire. Bloomberg annonce aussi la publication d'une documentation au format llms.txt destinée à faciliter l'usage de Stricli par des agents IA, en complément d'un guide de démarrage rapide et de widgets interactifs pour les développeurs humains.

## Points clés
- Stricli est un framework CLI open source créé par Bloomberg, compatible avec tout runtime JavaScript (Node.js, Bun, etc.).
- Il offre un typage riche (énumérations de chaînes, tableaux variadiques) avec cohérence garantie entre le parsing des arguments et l'implémentation des commandes.
- Des assertions runtime détectent les erreurs de saisie (ex. valeur non numérique) et génèrent automatiquement l'aide et les messages d'erreur à partir des types définis.
- Le chargement dynamique via `import()` permet de ne charger que le code réellement nécessaire à l'exécution, sans sacrifier la vérification de types.
- Bloomberg a publié une version llms.txt de la documentation, pensée pour être facilement exploitée par des agents de codage IA.
- Un guide de démarrage rapide et des playgrounds interactifs sont disponibles pour les développeurs humains.

## Analyse approfondie
# Réintroduction de Stricli

## Stricli : construire des CLI type-safe et évolutives

Bloomberg a publié pour la première fois le framework open source Stricli en 2024. Il joue un rôle fondamental dans les interfaces en ligne de commande (CLI) que nous construisons en interne. Ayant constaté à quel point il améliorait notre expérience de développement interne, nous étions heureux de le partager avec l'ensemble de la communauté JavaScript/TypeScript. Stricli peut être utilisé dans n'importe quel runtime compatible JavaScript, qu'il s'agisse de Node.js, Bun, ou de ce qui viendra ensuite.

Bien que nous pensions qu'il y a de nombreuses raisons de se tourner vers Stricli pour créer votre prochaine CLI, nous souhaitions souligner deux domaines spécifiques sur lesquels nous nous sommes concentrés. Ce framework a été conçu dès le départ pour être type-safe, et il s'appuie sur les standards du langage pour charger dynamiquement uniquement le code nécessaire à l'exécution de chaque commande.

## Support de première classe pour les types

Stricli a été conçu en pensant à TypeScript, et il offre des garanties à la compilation assurant que les types circulant depuis l'analyseur d'arguments correspondront aux types attendus par l'implémentation de chaque commande. Stricli propose un ensemble riche de types, incluant des énumérations de chaînes et des tableaux variadiques, vous donnant la flexibilité de spécifier exactement quel type d'entrée votre CLI attend.

Stricli offre également un ensemble intégré d'assertions runtime concernant les arguments configurés de la CLI, rendant facile la détection et la fourniture d'aide si, par exemple, un nombre était attendu pour un argument mais que l'utilisateur a fourni une valeur invalide. Ces assertions runtime sont configurées en parallèle de vos types à la compilation.

Les décisions que vous prenez lors de la configuration de vos types alimentent directement l'aide et les messages d'erreur générés automatiquement par Stricli, rendant clair pour les utilisateurs de votre CLI quel type d'entrée est attendu pour chaque argument. Ainsi, il existe une source unique de vérité sur ce qui est accepté, qui ne pourra pas se désynchroniser.

## Exécution runtime dynamique via import()

Les CLI complexes ont de nombreux chemins de code différents, mais seul un sous-ensemble d'entre eux sera exécuté selon les cas d'usage. Stricli facilite le chargement différé (lazy-load) du seul code nécessaire pour un ensemble donné d'arguments, grâce à son support de chargeurs asynchrones. La voie privilégiée consiste à structurer votre code d'implémentation sous forme de modules ES et à le charger à l'exécution via des instructions `import()` dynamiques. Parce que nous nous appuyons sur des standards du langage que TypeScript connaît par défaut, rien de supplémentaire n'est requis pour garantir que votre code chargé dynamiquement est bien vérifié au niveau des types, assurant ainsi que vous n'avez pas à sacrifier la performance à l'exécution au profit de la sécurité des types.

## Prochaines étapes

Les agents de codage IA sont particulièrement performants lorsqu'il existe des garanties de sécurité des types, et nous pensons que c'est un argument fort en faveur de l'utilisation de Stricli pour construire votre prochaine CLI en TypeScript. En fait, nous venons de publier une version llms.txt de notre documentation qui indiquera à vos agents tout ce qu'ils ont besoin de savoir sur Stricli, dans un format adapté aux tokens.

Pour les humains parmi nous, le guide de démarrage rapide de Stricli est un point de départ parfait, et vous trouverez des widgets de Live Playground interactifs disséminés dans la documentation, vous permettant d'expérimenter avec l'API de Stricli directement dans votre navigateur web.

Si vous avez des retours ou des demandes de fonctionnalités, merci de nous le faire savoir via le suivi des issues GitHub !

## Pourquoi ça compte
Stricli illustre une tendance de fond dans l'outillage développeur : le typage fort et le chargement paresseux au service à la fois de la robustesse humaine et de l'efficacité des agents IA, un point à surveiller pour quiconque conçoit des CLI ou des outils destinés à être consommés par des agents.
