---
title: "How Uber Tests Whether Agent Skills Improve Results"
date: 2026-12-11
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fwww.infoq.com%2Fnews%2F2026%2F12%2Fuber-agent-skills%2F%3Futm_source=tldrdata/1/010001a25fa8afc7-aa8afdb9-50d2-48e8-b9a1-c8a92967fe1b-000000/MWXWVZh4BgQa-z8bxWH3MxoqO15QbLeMF7tLu4BWKJM=452"
keywords: ["agent skills", "Uber", "évaluation LLM", "observabilité", "LLMOps", "aifx"]
theme: "Software"
tone: "news"
used_in: ["2026-12-11"]
---

## Résumé
Uber Engineering a détaillé sa méthode pour vérifier si un « agent skill » améliore réellement l'exécution d'une tâche par un agent IA : exécuter les mêmes prompts avec et sans la compétence dans un environnement isolé, puis faire juger à l'aveugle quelle sortie est meilleure. Sur un test portant sur l'interrogation de leur entrepôt de données, les réponses générées avec la compétence ont gagné 87 % des comparaisons, tandis que les exécutions sans compétence faisaient plus d'appels d'outils, six fois plus d'erreurs d'outils et prenaient 31 % de temps supplémentaire. Uber dispose d'un catalogue partagé de plus de 5 000 compétences, dont une centaine seulement activées par défaut pour toute l'entreprise, avec un système de paliers de gouvernance distincts entre compétences d'équipe et compétences « core ». L'entreprise utilise aussi une CLI interne, « aifx », qui fusionne six couches de configuration pour installer de façon cohérente ces compétences sur différents outils agentiques (Claude Code, Codex, OpenCode, etc.), et s'appuie sur OpenTelemetry pour suivre leur usage sans jamais capturer le contenu des prompts.

## Points clés
- Uber compare les réponses d'un agent avec et sans une compétence donnée, en faisant juger à l'aveugle laquelle est la meilleure.
- Sur le test de requêtage de l'entrepôt de données, la compétence a fait gagner les comparaisons dans 87 % des cas ; sans elle, 13 % d'appels d'outils supplémentaires, six fois plus d'erreurs d'outils, et 31 % de temps en plus.
- Uber teste aussi la suppression de parties des instructions pour vérifier la robustesse de la compétence face à l'évolution des modèles.
- Le catalogue compte plus de 5 000 compétences partagées, mais seulement une centaine environ sont activées en permanence pour toute l'entreprise ; la publication d'une compétence de domaine ne nécessite qu'une approbation par un pair et un contrôle CI, sans revue centrale obligatoire.
- La CLI interne « aifx » fusionne six couches de configuration (entreprise, équipe/programme, dépôt, répertoire de travail, utilisateur, overrides locaux) pour produire la configuration adaptée à l'outil agentique utilisé.
- Le suivi via OpenTelemetry permet aux auteurs de compétences de voir coûts, latence et erreurs sans jamais accéder au contenu des prompts ou des fichiers.

## Analyse approfondie
Uber Engineering a récemment décrit comment ils testent si une compétence d'agent (« agent skill ») améliore réellement l'exécution d'une tâche. Ils exécutent les mêmes prompts avec et sans la compétence dans un environnement isolé, puis font comparer les deux sorties par un juge qui choisit celle qu'il estime meilleure, sans savoir laquelle utilisait la compétence. Ils effectuent également des tests en retirant différentes parties des instructions pour voir si la compétence reste utile, car les modèles eux-mêmes évoluent, bien entendu.

Une compétence regroupe les instructions et, éventuellement, des scripts et des fichiers de référence pour une tâche donnée. Dans le test mené par Uber sur une compétence destinée à interroger leur entrepôt de données, les réponses générées via la compétence ont remporté 87 % des comparaisons. Les exécutions sans la compétence ont effectué 13 % d'appels d'outils supplémentaires, ont connu six fois plus d'erreurs d'outils, et ont pris 31 % de temps en plus.

*Uber compare les réponses avec et sans compétence. Les bandes ombrées montrent l'ampleur de la variation entre exécutions identiques. (source)*

Comparer les réponses indique à Uber si la compétence a aidé sur les prompts effectivement testés, mais ne dit pas si l'agent a réellement suivi la procédure prévue. Uber examine donc séparément quelles compétences et quels outils l'agent a invoqués, et dans quel ordre. Ils exécutent également les évaluations depuis l'ordinateur de l'auteur, afin de détecter plus facilement les problèmes liés aux chemins locaux, aux documents mis en cache et aux outils spécifiques au système d'exploitation.

Publier une compétence chez Uber ne signifie pas l'installer pour tout le monde. L'entreprise dispose d'un catalogue partagé de plus de 5 000 compétences, dont une centaine environ appartiennent au palier « toujours actif » pour l'ensemble de l'entreprise. Une équipe peut publier une compétence de domaine dans le dépôt git partagé après l'approbation d'un seul pair et un contrôle CI, sans passer par un réviseur central. L'équipe plateforme, elle, examine chaque modification des compétences « core » et évalue leur qualité et leur utilité avant toute promotion. Ce système de paliers permet aux équipes de partager leurs propres workflows sans devoir systématiquement passer par l'équipe plateforme, tout en maintenant une revue plus rigoureuse pour les compétences centrales.

Uber utilise une CLI interne appelée « `aifx` » pour appliquer les mêmes options d'installation à travers leurs différents outils (Claude Code, Codex, OpenCode, etc.). La CLI lit les paramètres dans cet ordre : paramètres par défaut de l'entreprise, paramètres d'équipe/programme, paramètres du dépôt, paramètres du répertoire de travail, paramètres utilisateur, puis overrides locaux. Chaque couche peut ajouter des plugins (des ensembles de compétences), mais ne peut pas retirer les plugins ajoutés par une couche précédente. Ainsi, par exemple, un dépôt peut ajouter un ensemble pour travailler avec ses propres outils de déploiement sans supprimer les paramètres par défaut de l'entreprise. La CLI écrit ensuite la configuration combinée dans le format requis par l'agent que le contributeur va lancer.

`aifx` fusionne six couches de paramètres et écrit le résultat dans la configuration de l'agent choisi. (source)

Une fois une compétence distribuée, Uber utilise OpenTelemetry pour suivre quelle version de la compétence a été exécutée et si c'est l'agent ou l'utilisateur qui l'a choisie directement. Les auteurs de compétences peuvent consulter les métriques (coût, latence, erreurs, etc.) sans que les événements d'usage ne contiennent le texte des prompts ni le contenu des fichiers. Cela leur donne un moyen d'identifier quelles compétences méritent un examen plus approfondi.

## Pourquoi ça compte
Cet article illustre une approche concrète et outillée pour évaluer rigoureusement l'impact réel des « agent skills » en production à grande échelle, un enjeu central pour toute organisation qui déploie des agents IA au-delà du prototype.
