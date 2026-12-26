---
title: "How to Call an MCP Server From Your Backend With fetch | Ben Newton"
date: 2026-12-26
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fbenenewton.com%2Fblog%2Fcall-mcp-server-from-server-code%3Futm_source=tldrai/1/010001a2ad9eed92-81220597-cd28-4dcf-a0b0-39f235a7a0c0-000000/-KOqPUb8CoGYQWHQv7Ngl5Jqg6jI4NhJfWGnIB61FdA=452"
canonical_url: "https://benenewton.com/blog/call-mcp-server-from-server-code"
authors: ["Ben Newton"]
keywords: ["MCP", "API", "JSON-RPC", "intégration backend", "sécurité des agents", "idempotence"]
theme: "Software"
tone: "tutorial"
used_in: ["2026-12-26"]
---

## Résumé
Ben Newton montre qu'un serveur MCP (Model Context Protocol, le protocole qui expose des outils aux agents IA) accessible sur le web peut être appelé par un backend avec un simple POST, sans SDK ni modèle. Son exemple est un paiement encaissé, publié sur un mur de VitalWall, son propre produit, via l'outil `post_item`. L'auteur réserve cette voie aux actions sans décision à prendre, et à défaut d'une API REST adaptée. Il signale aussi les limites : échecs renvoyés en HTTP 200, différences entre versions de la spécification, authentification et précautions de sécurité.

## Points clés
- `tools/list` renvoie chaque outil avec son nom, sa description et le schéma de ses entrées ; l'appel d'un outil utilise le même POST avec une autre méthode.
- Le même outil sert à l'agent et au code serveur, comme un webhook de paiement.
- Un outil en échec peut répondre en HTTP 200 avec `isError: true`, donc tester `res.ok` ne suffit pas.
- Les serveurs avec sessions ou flux d'événements justifient le SDK officiel TypeScript.
- Avant la production : texte maîtrisé, jeton à portée minimale par tâche, permissions vérifiées à chaque appel et protection contre les doublons.

## Analyse approfondie

### Un serveur pour agents est aussi un point d'entrée ordinaire
L'idée tient à une confusion d'usage : l'URL d'un serveur MCP est perçue comme réservée aux agents, alors qu'elle reçoit des messages JSON sur HTTP. Le modèle de langage sert à choisir un outil et à remplir ses arguments. Quand le code connaît déjà les deux (ici `post_item`, `wall_id` et `content`), ce choix n'a plus d'objet. Passer par un agent ajouterait un appel de modèle, de la latence et un risque de mauvais outil, pour exécuter une ligne écrite d'avance.

L'argument vaut aussi côté éditeur : un serveur MCP a déjà l'authentification, la validation des entrées et la liste de ses capacités. Pour l'auteur, cela représente l'essentiel d'une API. Le critère d'emploi reste prudent : une API REST qui couvre le besoin passe d'abord.

### Les détails qui cassent en production
Le piège le plus utile à connaître est celui des erreurs. MCP signale l'échec d'un outil dans le corps de la réponse (`isError`) afin qu'un modèle puisse lire le message et réessayer. Un mauvais identifiant de mur ou un jeton sans le bon droit donne donc une réponse HTTP normale. Un programme n'a pas ce réflexe de lecture : s'il ne teste pas ce champ, ses journaux annoncent un succès. Il convient d'ajouter que JSON-RPC, le format d'échange sous-jacent, prévoit aussi un champ `error` pour les erreurs de protocole, à tester également. Le code de l'aide TypeScript ne figure pas dans le texte analysé, ce qui empêche de vérifier s'il le fait.

La compatibilité dépend de la version. Jusqu'à 2025-11-25, la spécification attend une poignée de main (`initialize`, puis `initialized`), et le serveur peut exiger un identifiant de session. La révision 2026-07-28 supprime les deux, mais impose des en-têtes (`MCP-Protocol-Version`, `Mcp-Method`, `Mcp-Name`) et un bloc `_meta` dans chaque requête. Une [fiche du 6 octobre sur la migration sans état](https://allienne.fr/le-veilleur/fiches/2026-10-06-mcp-stateless-spec-2026-07-28-what-to-change/) précisait que ces en-têtes sont comparés au corps JSON et que les anciens clients retombent sur la version précédente avec le SDK Go. Le « simple POST » n'est donc pas universel : VitalWall, sans session et répondant en JSON, est un cas favorable. Un serveur peut aussi répondre en flux d'événements, que `res.json()` ne sait pas lire.

### Sécurité : la partie la plus transposable
Le texte écrit par un backend peut finir dans le contexte d'un agent et y agir comme une instruction. D'où la consigne de composer les messages à partir de champs maîtrisés (montant, numéro de commande), sans saisie client. Les autres règles sont classiques mais bien placées : un jeton par tâche pour pouvoir en révoquer un seul, et un contrôle des droits et de la propriété de la ressource à chaque exécution, puisque la version récente n'offre plus de session où l'accrocher.

Le point sur les réessais mérite l'attention. Si l'action réussit mais que la réponse se perd, un nouvel envoi la rejoue. L'`id` JSON-RPC ne protège de rien, car il sert seulement à associer réponse et requête. Il faut un argument d'idempotence (un identifiant unique qui permet au serveur d'ignorer les répétitions) prévu par l'outil lui-même, faute de quoi le réessai automatique doit rester désactivé. Pour un webhook de paiement, souvent redélivré par son émetteur, on peut en déduire que désactiver ses propres réessais ne suffirait pas toujours.

### Ce que vaut la démonstration
Il s'agit d'un tutoriel tiré de l'expérience d'un éditeur qui illustre son propre produit et renvoie vers ses démonstrations. Le texte ne donne ni mesure, ni retour de production, ni comparaison de latence ou de fiabilité. Le mécanisme est simple à vérifier, mais sa tenue dans la durée n'est pas démontrée. L'auteur relève qu'un outil renommé casse le code qui l'appelle en dur. Cela pose la question du contrat : une interface pensée pour un agent, qui relit la liste des outils, n'offre pas forcément la stabilité attendue par un programme. Le texte ne parle ni de versionnement des outils ni de limites de débit.

D'autres lectures élargissent le choix. Le 14 novembre, [un billet de Naftiko](https://allienne.fr/le-veilleur/fiches/2026-11-14-put-mcp-next-to-your-api-not-on-top-of-it-naftiko/) proposait d'exposer REST et MCP côte à côte à partir des mêmes flux internes, ce qui éviterait d'avoir à détourner MCP quand l'API manque. Le 28 novembre, [Phil Schmid décrivait le « Code Mode »](https://allienne.fr/le-veilleur/fiches/2026-11-28-why-i-m-bullish-on-mcp-for-2027/), où les outils MCP deviennent des fonctions appelées par du code, avec des schémas de sortie typés. Ce code est alors écrit par le modèle, alors que chez Newton il est écrit par le développeur : dans les deux cas, l'outil MCP se comporte comme une fonction.

Pour une équipe, l'application raisonnable consiste à repérer les outils qu'un agent exécute toujours avec les mêmes arguments et à en faire des appels directs. Il faut d'abord vérifier que le serveur accepte un jeton d'API, car une tâche planifiée ne peut pas valider un écran OAuth, puis traiter la dépendance comme n'importe quelle API tierce : tests, gestion des erreurs et surveillance des changements.

## Pourquoi ça compte
Les serveurs MCP deviennent une surface d'intégration utilisable aussi par du code déterministe, pas seulement par des agents. Cela oblige ceux qui les publient à les traiter comme de vraies API : droits, idempotence et stabilité des noms d'outils.
