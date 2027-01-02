---
title: "I built and shut down an agent swarm harness (and then pivoted)"
date: 2027-01-02
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fblog.jyotiska.in%2Fi-shut-down-my-agent-swarm-harness%3Futm_source=tldrai/1/010001a2d19efb2c-a2bc33a0-2077-4cc9-b62a-4daba3c43f6e-000000/3Xnlr_0JHz4a6bEOHAzpDTUMxL-66j5NZ_TYiEka8ro=452"
canonical_url: "https://blog.jyotiska.in/i-shut-down-my-agent-swarm-harness/"
authors: ["Jyotiska"]
keywords: ["systèmes multi-agents", "agents de codage", "revue documentaire", "évaluation des LLM", "retour d'expérience", "ancrage de groupe"]
theme: "IA"
tone: "opinion"
used_in: ["2027-01-02"]
---

## Résumé
Après six semaines passées à construire Chorus, un harnais faisant coder plusieurs agents en équipe, Jyotiska a archivé ce moteur, supprimé près de 10 000 lignes de code et réorienté le projet vers l'audit de documents. Selon ce bilan, les équipes d'agents qui modifient un même dépôt dérivent, convergent vers de mauvaises réponses ou bouclent, parce qu'un code est un état partagé fortement couplé. La nouvelle version fait d'abord travailler chaque agent à l'aveugle, exige une citation exacte pour tout constat et conserve les désaccords. Sur 240 sessions menées par Jyotiska, ce mode atteint 96,6 % de rappel contre 91,1 % pour un agent seul.

## Points clés
- Les premiers essais butaient sur des problèmes trop faciles et sur un juge LLM qui notait bien des équipes polies mais dans l'erreur.
- Malgré des worktrees isolés, des PR avec relecture obligatoire et de nombreux garde-fous, les équipes de codage continuaient de dériver ou de tourner en rond.
- Le multi-agent paierait quand la tâche est surtout faite de lecture, répartie sur plusieurs fichiers et vérifiable à peu de frais sans écrire dans un état commun.
- Chorus v3 impose une première passe sans visibilité sur les autres, une vérification des citations en Python et une carte des désaccords.
- Le banc d'essai porte sur quatre modèles, trois configurations et quatre jeux de documents contenant 38 défauts plantés.

## Analyse approfondie
### Les garde-fous ne découplent pas un dépôt

Le plus singulier dans ce bilan est que l'abandon vient après un effort d'ingénierie poussé, et non après un prototype bâclé. Chaque agent disposait de son propre worktree Git (une copie de travail séparée d'un même dépôt), d'un périmètre attitré et d'une liste de tâches. Le code n'entrait dans la branche principale qu'après une pull request relue par un pair. S'y ajoutaient un plafond d'appels pour la planification, une progression par quorum quand un agent calait et des issues de secours contre les blocages. Les exécutions réussies, sur un jeu de navigateur ou une application web, avaient quelque chose de spectaculaire.

Les échecs prennent trois formes. La dérive : une session a consommé 2 379 appels au modèle en lectures, réécritures de listes et messages de statut, sans un seul commit fusionné. Le conformisme : les agents qui se lisent dès le premier tour s'alignent sur la première voix assurée, au point d'obtenir 20 sur 20 du juge de collaboration avec une réponse fausse. La boucle : un agent change une interface, casse la pull request d'un autre, ce qui déclenche une relecture et une nouvelle tâche chez un troisième, jusqu'à 3 723 appels sans sortir de la planification.

L'explication proposée vient des systèmes distribués. On n'ajoute pas des nœuds de consensus pour accélérer les écritures d'une machine à états séquentielle, car chaque écriture validée par l'un périme l'état local des autres. Un agent unique, qui garde tout le diff dans son contexte et lance les tests lui-même, évite cette agitation. Le raisonnement est cohérent et explique pourquoi les verrous et les relectures ne suffisent pas : ils empêchent les écritures incohérentes, mais ne suppriment pas la dépendance entre les tâches.

Sa démonstration reste toutefois incomplète. Le billet décrit un dispositif rigoureux, dix tâches DeepSWE notées par des tests cachés, avec des séries comparant agent seul et équipe, mais n'en publie aucun score. Les trois pannes sont illustrées par des sessions marquantes, sans fréquence ni coût comparé. L'étude de Kim et ses co-auteurs, qui trouve la coordination nuisible sur les tâches très séquentielles, est présentée comme concordant avec la base d'exécutions, sans que la comparaison soit montrée. Quant à la référence à Panickssery et ses co-auteurs, elle est mal ajustée : ce travail porte sur la préférence des LLM évaluateurs pour leurs propres productions, pas sur une prime au consensus fluide. La conclusion la plus sûre est donc que ce harnais, avec ces modèles, n'a pas rendu l'équipe rentable sur du code.

### Lire seul d'abord, débattre ensuite

La nouvelle cible est ce que la psychologie sociale appelle les tâches à profil caché : l'information décisive est dispersée entre les participants ou les pièces. Le billet cite une police d'assurance dont une clause annule une demande après 14 jours alors qu'une autre impose 15 jours d'attente pour une analyse, ou une levée de fonds où le revenu récurrent annoncé gonfle des pilotes résiliables et un mois record multiplié par douze.

Dans l'audit à l'aveugle, chaque spécialiste lit sans voir les constats des autres, puis vient le contre-interrogatoire. Chaque constat doit citer le texte mot pour mot, et un programme vérifie l'emplacement exact, sans juge LLM. La frontière est bien tracée : le code prouve que les mots existent, pas qu'ils ont été bien compris, ce qui reste à la charge des pairs. Les désaccords persistants sont consignés tels quels pour que l'utilisateur tranche.

Cette prudence envers l'échange précoce répond à un problème observé, sans en faire une loi générale. Le 3 décembre, [une étude sur des équipes d'agents](https://allienne.fr/le-veilleur/fiches/2026-12-03-the-amazing-effectiveness-of-agent-teams/) montrait qu'à nombre d'agents égal, des équipes de dix partageant librement un forum, sans rôles, battaient des agents isolés sur 10 des 12 tâches d'optimisation testées. Le partage immédiat peut donc aussi aider, notamment quand une découverte d'un agent sert de point de départ aux autres.

### L'écart net sépare l'agent seul du groupe, moins les protocoles

Les chiffres sont les plus favorables sur les dossiers complexes à tableaux multiples (salle de données d'investisseur, essai clinique de phase III) : 94,6 % de rappel, c'est-à-dire de défauts plantés effectivement retrouvés, contre 84,7 % en solo. Le piège du revenu annualisé est repéré 19 fois sur 20 par le conseil à l'aveugle, contre 9 fois sur 20 par un modèle seul.

L'ensemble est plus nuancé. Face à la discussion ouverte, le gain de rappel n'est que de 1,7 point (96,6 % contre 94,9 %), même si l'exécution est plus rapide, 261 secondes contre 341. On peut en déduire que l'essentiel du progrès vient de la présence de plusieurs lecteurs, et une petite part seulement de l'isolement initial. De même, le slogan selon lequel l'architecture bat le prix du modèle repose, pour le rappel, sur 97,3 % contre 96,7 % entre un conseil de modèle léger et un modèle haut de gamme seul. La précision (la part des signalements qui sont justes) sépare davantage les deux, 89,9 % contre 85,6 %, pour un coût proche, 0,072 contre 0,078 dollar par exécution.

Il s'agit d'un banc d'essai conçu et exécuté par Jyotiska pour son propre outil, sur des défauts plantés dans quatre jeux seulement. La supériorité est dite statistique sans que le test soit précisé, et le billet n'indique pas que l'agent seul disposait d'un budget de tokens comparable à celui du conseil. Or [une méthode de contrôle relayée le 18 novembre](https://allienne.fr/le-veilleur/fiches/2026-11-18-when-claude-code-subagents-help-and-when-one-session-wins/) demande précisément cette égalité, car un surcroît de tokens peut passer pour un mérite de l'architecture. Enfin, ce test porte sur des documents : il ne compare pas la v3 au code et ne prouve rien sur le diagnostic initial.

La portée pratique tient surtout à la méthode : choisir des tâches où l'agent seul n'est pas déjà au plafond, noter la réponse par un contrôle déterministe plutôt que sur la qualité apparente de la collaboration, et lire les journaux complets au-delà des démonstrations réussies. Jyotiska annonce d'ailleurs un prochain billet sur les cas où un modèle seul atteint 99 % et où un conseil est inutile.

## Pourquoi ça compte
Ce retour d'expérience propose un critère concret avant de multiplier les agents : la tâche consiste-t-elle à lire et vérifier en parallèle, ou à écrire dans un état partagé ? Les chiffres avancés en faveur de Chorus restent à reproduire de façon indépendante.
