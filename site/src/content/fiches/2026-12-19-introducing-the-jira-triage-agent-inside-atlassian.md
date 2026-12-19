---
title: "Introducing the Jira Triage Agent - Inside Atlassian"
date: 2026-12-19
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fwww.atlassian.com%2Fblog%2Fjira%2Fintroducing-jira-triage-agent%3Futm_source=tldrit/1/010001a289504bd3-7ad1df0c-5b1a-4dfa-a537-e5665d2575d7-000000/K7lz89iXmTB9EkjA5-Eq_9yqOLTwXXyf1HGEnq-0Q4k=452"
keywords: ["Jira", "agent de triage", "Atlassian", "Teamwork Graph", "agents IA", "automatisation"]
theme: "Software"
tone: "news"
used_in: ["2026-12-19"]
---

## Résumé
Atlassian présente le Jira Triage Agent, un agent IA qui transforme les demandes dispersées et non structurées (Slack, vidéos Loom, e-mails) en tâches Jira structurées et priorisées. Il s'appuie sur le Teamwork Graph, qui lui donne le contexte de l'organisation: propriétaires, composants, historique des décisions et règles de l'équipe. L'agent attribue labels, composants et priorité, puis route le ticket vers la bonne équipe ou la bonne personne. Il peut aussi déclencher des agents de code qui préparent des PR. Il est disponible pour les clients Jira Cloud qui ont activé Rovo.

## Points clés
- Le goulot d'étranglement du triage manuel (contexte manquant, composants, priorités, routage) ralentit les équipes et prive les agents IA en aval des entrées structurées dont ils ont besoin.
- L'agent s'appuie sur le Teamwork Graph: propriété, composants, schémas de décision historiques et règles définies par l'équipe.
- Trois cas d'usage: routage de bugs depuis Slack, passage d'un bug filmé sur Loom à une PR générée par un agent, et triage continu 24h/24 avec détection de doublons.
- Les contrôles au niveau du space permettent de régler le degré d'autonomie de l'agent et de définir quels changements exigent une validation humaine.
- Il est disponible nativement pour Jira Cloud avec Rovo. Les recommandations mises en avant dans le panneau d'un work item sont annoncées d'ici la fin de l'année.

## Analyse approfondie
**Un triage qui connaît votre équipe et transforme une demande désordonnée en travail priorisé, prêt pour chaque boucle.**

Le travail arrive rarement dans une file propre et priorisée. Il atterrit partout: un rapport de bug lâché dans un chat d'équipe, un enregistrement d'écran ad hoc partagé sur Loom, ou une demande non formatée envoyée par e-mail à travers plusieurs départements.

Avant qu'un ingénieur ou un agent de code IA puisse faire quoi que ce soit, quelqu'un dans l'équipe doit faire le sale boulot: courir après le contexte manquant, attribuer des composants, estimer des priorités au jugé, et router manuellement le ticket ou la tâche. À mesure que le volume de travail augmente, le triage s'enlise dans des files d'attente humaines. Les demandes restent en suspens, le contexte s'estompe, et les agents IA en aval attendent d'exécuter des tâches qui n'ont pas les entrées structurées dont ils ont besoin pour être le plus efficaces.

Bien gérer l'intake du travail exige une couche de triage qui comprend votre organisation et se connecte directement à votre moteur d'exécution.

**C'est ce que fait le Jira Triage Agent:** il transforme des demandes entrantes fragmentées et non structurées en work items structurés et priorisés, ancrés dans la façon dont votre équipe travaille réellement, puis il relie ce travail directement à l'exécution agentique.

### Comment ça fonctionne

Propulsé par l'Atlassian Teamwork Graph, le Jira Triage Agent évalue les demandes entrantes au regard de la propriété, des composants, des schémas de décision historiques et des règles définies par l'équipe de votre organisation. Il attribue des labels, des composants et des niveaux de sévérité ou de priorité à partir des schémas d'urgence passés, puis route le travail vers l'équipe ou la personne appropriée selon la propriété des domaines. Des contrôles au niveau du space vous permettent d'adapter la logique de triage et de routage aux besoins de votre équipe, de définir précisément le degré d'autonomie de l'agent, et de préciser quels changements requièrent une approbation humaine avant toute action.

### De l'intake quotidien au travail prêt à exécuter

Voici trois façons dont les équipes utilisent le Triage agent pour éliminer le goulot d'étranglement de l'intake:

#### 1. Routage de bugs à latence zéro depuis Slack

Quand un collègue signale une erreur d'API inattendue dans un canal Slack, il mentionne `@Jira` pour capturer le fil de discussion et créer un bug dans Jira. Le Triage Agent analyse les détails et le contexte de l'erreur, relie le bug au bon composant de service backend, définit la sévérité, et le route directement vers la file de sprint de l'ingénieur d'astreinte.

**Le résultat:** les bugs urgents sont triés et assignés sans casser la concentration des développeurs ni laisser les demandes enfouies dans les canaux de discussion.

#### 2. Des bug reports vidéo Loom aux PR générées par un agent

Un responsable customer success enregistre une vidéo Loom de 60 secondes montrant une modale d'interface cassée. La vidéo est convertie en work item Jira, où le Triage Agent extrait les étapes de reproduction et tague le composant frontend. Via l'automatisation Jira, le work item structuré déclenche un agent de code qui localise le composant défaillant, rédige le correctif et ouvre une PR pour relecture.

**Le résultat:** les correctifs passent du rapport visuel à la pull request sans aucune rédaction ni répartition manuelle de ticket.

#### 3. Un triage continu sans le goulot d'étranglement du grooming

Les demandes entrantes à fort volume et les rapports de cas limites sont analysés et classés en continu, 24h/24 et 7j/7, dès leur arrivée dans Jira. En travaillant item par item, l'agent applique les conventions propres à l'équipe, signale les doublons probables et relie les travaux connexes, de sorte que chaque nouveau work item arrive déjà trié.

**Le résultat:** quand quelqu'un ouvre le backlog, chaque work item a déjà été catégorisé, tagué et recoupé avec les autres. L'équipe sait ce qu'est chaque élément et quoi en faire, au lieu de partir d'un tas de rapports non triés.

### **Disponible d'ici la fin de l'année:**

**Recommandations mises en avant**: examinez les catégorisations et les prochaines actions suggérées par le Triage Agent en haut du panneau dès l'ouverture d'un work item Jira.

### Intégrez l'orchestration IA à votre workflow de développement logiciel

En ancrant le triage dans le Teamwork Graph et en le connectant aux workflows Jira, Jira aide les équipes à passer des demandes entrantes à une exécution coordonnée. Les équipes gagnent en visibilité sur les décisions de triage et sur les passages de relais pilotés par les workflows entre personnes et agents, tout en gardant le contrôle sur la manière dont le travail est réalisé.

Le Triage Agent est disponible nativement pour les clients Jira Cloud ayant activé Rovo. Les administrateurs de space peuvent configurer les règles de triage et les préférences de routage directement dans les paramètres du projet.

Si vous découvrez Jira, lancez-vous dès aujourd'hui. Les clients existants peuvent apprendre à configurer le Jira Triage Agent en quelques étapes.

## Pourquoi ça compte
Cette annonce illustre le passage des assistants IA isolés à des agents orchestrés dans les outils de gestion de projet, avec le triage comme porte d'entrée de l'exécution agentique. Pour une veille tech, elle montre comment les éditeurs relient contexte organisationnel (graphe de connaissances), automatisation et agents de code, tout en gardant des garde-fous de validation humaine.
