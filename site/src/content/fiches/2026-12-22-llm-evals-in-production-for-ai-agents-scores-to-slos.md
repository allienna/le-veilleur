---
title: "LLM Evals in Production for AI Agents: Scores to SLOs"
date: 2026-12-22
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fwww.honeycomb.io%2Fblog%2Fturn-llm-evals-in-production-into-slos%3Futm_source=tldrdata/1/010001a2984e434e-1208d5e7-3216-45a9-8a4c-0a8351a58598-000000/QasS5IvXVXti6YcMwVJSyNpo8memTovS4ZpRo8hypV0=452"
keywords: ["évaluations LLM", "agents IA", "SLO", "observabilité", "production", "LLM-as-a-judge"]
theme: "IA"
tone: "opinion"
used_in: ["2026-12-22"]
---

## Résumé
L'article montre que l'évaluation en production d'un agent IA diffère de celle d'un appel LLM unique : l'agent enchaîne plusieurs appels de modèle et d'outils, et une défaillance peut naître entre ce qu'il sait et ce qu'il dit. Il part de l'exemple de l'agent de support de Cursor, qui a inventé une règle de limitation à un appareil. L'auteur propose de transformer les scores d'évaluation en SLI et SLO rattachés aux traces, pour remonter à la trajectoire responsable d'une régression. L'article est publié par Honeycomb, qui présente son outillage comme la solution.

## Points clés
- Un agent produit de nombreuses sorties par requête. Les évaluations se font donc à plusieurs niveaux : réponse finale, usage des outils, trajectoire et réussite de la tâche. Les erreurs se composent : cinq étapes à 97 % chacune donnent environ 86 % de réussite globale.
- Les évaluations offline (jeu de référence, API simulées) sont nécessaires mais insuffisantes. Les entrées de production évoluent, par exemple après un changement de schéma d'API, et les échecs rares n'apparaissent qu'à grande échelle.
- Les scores doivent être écrits comme attributs sur les traces, avec leur contexte (versions du modèle, du prompt et des outils, sources de récupération, nombre d'étapes). On combine quelques garde-fous inline sur les actions à risque avec une évaluation asynchrone échantillonnée.
- Un score de juge LLM n'est pas une vérité absolue : il faut le calibrer en relisant à la main des trajectoires proches du seuil, et le recalibrer à chaque changement de juge ou de grille. Le SLI est la part des conversations qui passent, l'SLO fixe une cible par agent ou intention, et l'alerte porte sur le burn rate du budget d'erreur.
- Dans l'exemple de l'article, un champ `plan` renommé côté backend fait chuter le taux de réussite de 97 % à 91 %. Seul un juge de fidélité voyant les sorties des outils détecte le problème, qu'une évaluation de pertinence de la seule réponse laisserait passer.

## Analyse approfondie
*Note : cette section est une restitution détaillée et reformulée de l'article, pas une traduction intégrale mot à mot.*

### Introduction : l'affaire « Sam » de Cursor
En avril 2025, un développeur déconnecté de Cursor à chaque changement de machine a écrit au support et reçu la réponse de « Sam » : Cursor limiterait désormais chaque abonnement à un seul appareil, par sécurité. Cette politique n'existait pas. Sam était un agent IA, et les déconnexions venaient d'un changement de sécurité des sessions déployé la même semaine. Le cofondateur Michael Truell a corrigé sur Reddit, mais la règle inventée avait déjà circulé sur Reddit et Hacker News et certains clients avaient résilié (source citée : eWeek).

On ignore comment cet agent était construit, mais la défaillance est classique : l'agent avait un symptôme réel à expliquer, rien dans son contexte ne l'expliquait, et il a produit une raison plausible, envoyée sans relecture humaine. La plupart des assistants de support fonctionnent ainsi : l'agent décide quoi consulter et quels outils appeler avant de demander au modèle de rédiger. Un modèle peut réussir toutes les évaluations pré-production et l'agent peut quand même envoyer une réponse comme celle de Sam, car l'échec se situe entre ce que l'agent savait et ce qu'il a dit. L'article explique comment les évaluations LLM en production changent derrière un agent, et comment les convertir en SLO qui pointent la trajectoire à l'origine d'une régression.

### Que sont les évaluations LLM quand un agent est impliqué ?
Les évaluations LLM mesurent si les sorties d'un modèle atteignent un niveau de qualité défini. Avec un appel unique, on note une réponse (justesse, fidélité au contexte source, pertinence, sécurité). Un agent produit plusieurs sorties par requête : pour une question de facturation, il peut classer l'intention, chercher dans le centre d'aide, appeler une API de facturation, vérifier l'éligibilité à un remboursement, puis rédiger. Chaque étape peut échouer seule, alors que le client ne lit que la dernière.

Les évaluations se font donc à plusieurs niveaux :
- **Réponse finale** : justesse, fidélité (la réponse est appuyée par ce que l'agent a réellement récupéré et ce que ses outils ont réellement renvoyé), pertinence, sécurité. Un faible score de fidélité reste le principal moyen d'opérationnaliser la détection d'hallucinations.
- **Usage des outils** : bon outil, arguments valides, résultat bien lu.
- **Trajectoire** : le chemin était-il sensé ? Boucles longues et appels inutiles s'y repèrent.
- **Réussite de la tâche** : problème résolu, ou escaladé vers un humain quand l'agent ne pouvait pas le résoudre.

Ces niveaux se composent : cinq étapes réussies chacune à 97 % donnent environ 86 % pour l'exécution complète. Il n'existe pas de standard unique : on combine contrôles à référence, revue humaine, heuristiques et LLM-as-a-judge (un second modèle note une réponse ou une trajectoire selon une grille). Ragas et DeepEval proposent des métriques de précision des appels d'outils et d'accomplissement d'objectif, Promptfoo exécute des tests d'agents multi-tours. Le framework compte moins que le fait de cibler les échecs que les clients remarqueraient.

### Pourquoi les évaluations offline ne suffisent pas
Les évaluations offline détectent les régressions avant release : un golden dataset de conversations permet de comparer modèles, prompts, outils et stratégies de récupération, et sa place est en CI. Mais pour un agent, un cas de test est un état de départ (dossier du client, réponses de chaque API), et ces API sont simulées. En production, elles expirent, ou changent de schéma de réponse un mardi après-midi sans prévenir l'équipe de l'agent.

**Les entrées de production dépassent le jeu de référence.** Aucun jeu de test chez Cursor ne pouvait contenir le symptôme des déconnexions, puisqu'il est né du déploiement de l'entreprise elle-même. Un champ renommé dans une API interne ou un article d'aide archivé change ce que l'agent voit, sans bouger le score offline. Les évaluations de production se passent aussi de vérité terrain : elles notent des propriétés de l'exécution (fidélité aux sorties d'outils, tâche accomplie).

**Les échecs rares n'apparaissent qu'à grande échelle.** Un agent traitant 100 000 conversations par jour avec 2 % d'échecs produit 2 000 mauvais résultats quotidiens, avec six à huit appels par conversation, donc beaucoup plus de points de défaillance qu'une application à appel unique. Offline et production couvrent des causes différentes : une trajectoire échouée en production doit être ajoutée au jeu offline.

### Intégrer les évaluations en production pour les agents
Une évaluation n'est utile que si l'on remonte du score à l'exécution mesurée. Pour un agent, l'unité est la trace entière : un span racine pour l'invocation, des spans enfants pour chaque appel de modèle et d'outil. Les conventions sémantiques GenAI d'OpenTelemetry définissent des opérations pour invoquer un agent et exécuter un outil, ainsi que l'attribut `gen_ai.conversation.id` pour relier les tours d'une conversation.

Les résultats d'évaluation s'écrivent comme attributs de la trace (score d'étape sur le span concerné, score de trajectoire sur la racine), avec le contexte utile : version du modèle et du prompt, nom, version et statut d'erreur de l'outil, source de récupération et identifiants des documents, version de l'agent, nombre d'étapes.

**Inline vs asynchrone.** L'évaluation inline s'exécute dans la boucle de l'agent avant qu'une action prenne effet : vérifier un montant de remboursement avant l'appel de l'outil de facturation, ou une politique énoncée avant l'envoi de la réponse. L'e-mail de Sam est le genre de sortie qu'un tel garde-fou vise à bloquer. Le coût : latence et tokens de juge sur le chemin où le client attend. L'évaluation asynchrone (évaluation en ligne) note les exécutions terminées : c'est là qu'on suit les tendances et détecte les régressions, avec un juge qui lit toute la trajectoire. La plupart des équipes ont quelques garde-fous inline sur les actions à haut risque et de l'asynchrone pour le reste.

**Échantillonnage.** Juger une trajectoire coûte plus cher qu'une réponse, parfois plus que l'exécution elle-même. Pas de taux universel : il dépend du coût par évaluation, de la variété des conversations, des dégâts possibles d'une mauvaise action (remboursements, modifications de comptes) et de la rareté de l'échec cherché. L'objectif est d'évaluer assez de trafic représentatif sans créer une seconde charge de production.

### Des résultats d'évaluation aux objectifs de fiabilité
Un résultat devient opérationnel quand on définit ce qu'est une exécution acceptable et qu'on mesure la fréquence à laquelle la production y parvient. La condition de réussite reste distincte de la cible, car chacune se règle à son rythme. Exemple : un juge LLM note, pour chaque conversation de facturation échantillonnée, si le problème est résolu et si chaque affirmation de politique est appuyée par un document récupéré. La conversation passe si elle franchit le seuil sur les deux. La part de conversations qui passent est le SLI ; l'SLO fixe la cible (par exemple 97 % sur 28 jours). On le définit par agent ou intention : un agent qui déplace de l'argent mérite une cible plus stricte qu'un agent qui répond sur les raccourcis clavier, et la moyenne masque le problème de celui qui compte.

**Du score au signal réussite/échec.** Les scores d'un modèle ne sont pas une vérité terrain. Avec un seuil initial de 0,8 sur la fidélité, il faut faire lire par le support cinquante trajectoires notées entre 0,7 et 0,9 : si la plupart des 0,75 sont correctes, on abaisse le seuil. Il faut aussi lire de près les 0,85, car une politique inventée en prose fluide peut bien scorer, et vérifier séparément conversations longues et courtes. Il faut recalibrer à chaque changement d'évaluateur (nouveau juge, grille modifiée, contexte différent comme l'ajout des sorties d'outils).

**Du signal à l'SLO.** Le SLI se comporte alors comme tout signal de fiabilité : au lieu d'alerter sur chaque mauvaise conversation, on alerte quand le budget d'erreur se consume trop vite. L'alerte sur le burn rate absorbe le bruit d'une sortie non déterministe tout en se déclenchant sur une baisse soutenue. Des signaux d'étape complètent l'SLO : taux d'erreur des outils, taux d'escalade, nombre médian d'étapes, part des exécutions atteignant une limite de tentatives. Ils bougent souvent avant les scores du juge et coûtent presque rien à calculer. Un SLO de qualité n'attrapera pas toutes les politiques inventées avant qu'un client les lise : certaines apparaîtront d'abord en ticket de support. Les SLO de Honeycomb permettent de définir et surveiller ces cibles sur la télémétrie de production.

### Enquêter sur une régression de qualité
Une alerte de burn dit seulement que la qualité a baissé. Exemple : l'SLO de réussite de l'agent de facturation se met à consommer du budget un jeudi matin, le taux passant de 97 % à 91 % en quelques heures sans déploiement de l'agent. Comme les scores sont sur les mêmes traces que le reste de la télémétrie, on peut séparer exécutions réussies et échouées et les comparer par version de modèle et de prompt, outils appelés (version, erreurs), source de récupération, déploiement, plan ou segment client, nombre d'étapes, latence des outils.

Ici, presque toutes les exécutions en échec appellent l'outil de statut de compte, qui renvoyait un champ `plan` vide : une équipe backend l'avait renommé la veille. L'agent n'a levé aucune erreur : il a déduit le plan à partir de la conversation et rédigé des réponses assurées sur des conditions de facturation inapplicables, comme dans l'affaire Sam. Une évaluation de pertinence de la seule réponse aurait validé la plupart de ces cas ; le juge de fidélité les a fait échouer parce qu'il voyait la sortie de l'outil, qui n'appuyait rien. La solution : un contrôle de schéma sur la réponse de l'outil, et une discussion avec l'équipe propriétaire de l'API.

**Comparer trajectoires réussies et échouées.** Cela exige une télémétrie à forte cardinalité : on ne sait pas à l'avance que l'attribut déterminant sera un champ de la réponse d'un outil, il faut donc pouvoir découper par n'importe quel attribut de n'importe quel span après coup. Les échecs d'agents viennent d'interactions entre le modèle et son environnement. Honeycomb est conçu pour cette exploration, et BubbleUp fait ressortir les attributs qui distinguent le plus les exécutions échouées.

### Erreurs courantes
- **Ne noter que la réponse finale** : le juge ne peut pas vérifier la cohérence avec les outils. Lui donner la trajectoire, ou au moins les sorties d'outils pertinentes.
- **Prendre le juge pour la vérité** : c'est un modèle avec ses biais, à valider sur des trajectoires relues par des humains avant d'en faire un SLO.
- **Changer l'évaluateur sans recalibrer** : nouveau juge, grille modifiée ou contexte ajouté peuvent invalider la référence.
- **N'échantillonner que le trafic peu coûteux** : les longues conversations coûtent le plus à juger et sont celles où les agents se perdent.
- **Une seule cible pour tout** : remboursement et FAQ n'ont pas le même coût d'échec, et un chiffre agrégé cache les régressions.
- **Mélanger les signaux** : scores du juge, retours négatifs, escalades et tickets rouverts mesurent différemment. Choisir celui de l'SLO, les autres servent d'indices.
- **Fixer des seuils sans lire les sorties proches** : 0,8 ne signifie rien tant qu'on n'a pas lu les exécutions à 0,78 et 0,82.

### Dans Honeycomb
Les évaluations deviennent actionnables quand les scores sont sur les mêmes traces que le reste de la télémétrie. Honeycomb permet d'y attacher les résultats d'évaluation et de construire des SLO d'observabilité IA, dont les trajectoires sous-jacentes s'interrogent par n'importe quel attribut. Pour les workflows multi-étapes, Agent Timeline présente dans l'ordre chaque étape, appels de modèle et d'outils ensemble, ce qui permet de voir la réponse d'outil mal interprétée et ce que le modèle a écrit ensuite. L'approche vaut aussi pour un pipeline RAG avec un SLO de fidélité de récupération, ou un orchestrateur dont chaque sous-agent porte son propre SLO de réussite.

### Construire une boucle de rétroaction de production
Les évaluations ne s'arrêtent pas au déploiement : en production, elles donnent une lecture continue de la conformité des conversations réelles, et un SLO rend une baisse visible en quelques heures. Relier les scores aux traces permet de retrouver le changement en amont responsable, et les trajectoires échouées retournent dans le jeu offline pour la release suivante. L'article invite à essayer Honeycomb gratuitement.

## Pourquoi ça compte
À mesure que les agents IA prennent en charge le support et des actions sensibles, mesurer leur qualité en production avec des SLO adossés aux traces devient une pratique de fiabilité à part entière. L'article donne des repères concrets (calibration du juge, échantillonnage, cibles par intention), mais vient d'un éditeur d'observabilité, ce qui oriente sa conclusion.
