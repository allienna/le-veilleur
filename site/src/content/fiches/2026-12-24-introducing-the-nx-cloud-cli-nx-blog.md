---
title: "Introducing the Nx Cloud CLI | Nx Blog"
date: 2026-12-24
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fnx.dev%2Fblog%2Fnx-cloud-cli%3Futm_source=tldrit/1/010001a2a30fe825-ee05034a-e295-47f7-9ebe-a42144b455e5-000000/o3K-FILENlze0tSkUuc746RTZFkS-xfFMvJNQ7IMros=452"
keywords: ["Nx Cloud", "CLI", "agents de code", "CI/CD", "Self-Healing CI", "monorepo"]
theme: "Software"
tone: "news"
used_in: ["2026-12-24"]
---

## Résumé
Nx présente la CLI Nx Cloud (en beta), conçue pour que les agents de code puissent exploiter directement les résultats de CI au lieu de scraper les logs de GitHub Actions. Elle fournit des données structurées (tâches exécutées, échecs, flakiness, logs complets, correctifs Self-Healing CI) en JSON pour les agents et en texte lisible pour les humains. Un plugin pour Claude Code et Codex s'installe en deux commandes. En interne, Nx affirme avoir réduit d'environ 31 % le calcul de sa propre CI grâce à cet outil.

## Points clés
- Le flux des agents se brise souvent au moment de la création de la PR et de la vérification de la CI, car ils doivent scraper des logs `gh run view` volumineux, surtout en monorepo.
- La CLI `nx-cloud` expose des informations structurées : tâches exécutées ou échouées, flakiness, logs complets, correctifs Self-Healing CI déjà proposés.
- `npx nx-cloud agents` installe le plugin Nx Cloud pour Claude Code et Codex. Les sorties sont en JSON pour les agents, avec des codes de sortie cohérents.
- Cas d'usage : `pipeline wait --until failed-run` pour attendre la CI, `pipeline fix apply` pour appliquer un correctif, `org usage` et `api cipe-stats` pour analyser la consommation de crédits.
- Nx estime économiser 31 % de calcul sur sa propre CI, et vise environ 45 %.

## Analyse approfondie
# Présentation de la CLI Nx Cloud

Lorsque nous utilisons intensivement des agents dans notre pipeline de développement, nous avons constaté que le flux se brise souvent au moment de passer à la création d'une PR et à la vérification de la CI. Aujourd'hui, votre agent de code écrit le correctif, puis appelle `gh run view` en shell et épluche plusieurs centaines de lignes de logs GitHub Actions pour trouver le job en échec et comprendre ce qui s'est passé. Dans un monorepo, cela peut représenter beaucoup de données !

Avec la CLI Nx Cloud, nous offrons aux agents un moyen structuré de récupérer les informations dont ils ont besoin, comme :

- quelles tâches ont été exécutées
- quelles tâches ont échoué ; était-ce parce que la tâche est flaky ?
- les logs complets des tâches
- si Self-Healing CI a déjà fourni un correctif

La référence de la CLI Nx Cloud contient la liste complète des commandes et de leurs options.

La CLI est distribuée dans le package `nx-cloud`, il n'y a donc rien à installer globalement. Connectez-vous une fois sur votre machine :

`npx nx-cloud auth login`

Puis installez le plugin Nx Cloud pour vos agents de code :

`npx nx-cloud agents`

La commande `agents` détecte Claude Code et Codex sur votre machine et installe le plugin Nx Cloud (`nx-cloud@nx-plugins`) au niveau utilisateur, ce qui le rend disponible dans chaque dépôt. Le plugin donne à l'agent des skills pour surveiller la CI, examiner les échecs de CI, investiguer les cache misses et appeler l'API Nx Cloud. Une nouvelle session d'agent le prend en compte. Exécutez `npx nx-cloud agents --check` pour voir quels agents l'ont déjà.

La CLI est en beta et activée par défaut, il n'y a donc rien à activer. Si vous avez besoin de la CLI précédente, définissez `NX_CLOUD_EXPERIMENTAL_CLI=false`.

Chaque commande affiche du JSON lorsqu'elle est exécutée par un agent IA, et du texte lisible lorsque c'est vous. Vous pouvez forcer l'un ou l'autre avec `--json` ou `--no-json`. Les codes de sortie sont cohérents entre les commandes, ce qui permet à un agent de distinguer « le pipeline a échoué » de « la commande a échoué » sans analyser la sortie.

Voici trois façons dont nous utilisons la CLI Nx Cloud. Vous pouvez exécuter ces commandes vous-même ou demander à votre agent de le faire.

### Surveiller la CI et corriger les échecs

C'est le workflow que nous utilisons le plus. Lorsque nous demandons à un agent d'ouvrir une PR, nous lui demandons aussi de rester jusqu'à ce que la CI passe.

Comment l'agent sait-il alors que quelque chose échoue ?

`npx nx-cloud pipeline wait --until failed-run`

`pipeline wait` interroge Nx Cloud (polling) jusqu'à la fin du pipeline (ou, avec `--until failed-run`, jusqu'au premier run en échec), puis affiche le statut, les tâches en échec et les dernières lignes de leurs logs. Si l'agent a besoin de plus, il lit le log complet d'une seule tâche :

`npx nx-cloud pipeline task logs <runId> <taskId>`

Dans l'exemple ci-dessus, la vérification de types a échoué parce qu'un mock de test n'avait pas une propriété obligatoire. Une fois le correctif poussé, l'agent relance `pipeline wait`, cette fois pour le nouveau commit.

Si Self-Healing CI a déjà proposé un correctif, l'agent peut l'appliquer localement, le relire et le pousser, ou laisser Nx Cloud le committer sur la branche et attendre le nouveau pipeline :

`npx nx-cloud pipeline fix apply <fixId> --locally`

Nous détaillerons cela dans notre prochain article sur la surveillance et la correction de la CI.

### Analyser l'usage et les coûts

Si vous êtes administrateur d'organisation, vous pouvez obtenir une ventilation quotidienne de l'usage de votre organisation pour un mois donné.

`npx nx-cloud org usage --period 2026-11 --daily`

Et si vous voulez creuser un dépôt en particulier ?

L'agent a utilisé `nx-cloud api cipe-stats` pour comparer les pipelines réussis dans l'un de nos workspaces. En moyenne, nous avons utilisé 2 % de crédits en moins par run en novembre. On pourrait penser que peu de choses avaient changé, non ?

En réalité, la médiane a chuté de 17 %, tandis que le 99e percentile a augmenté de 39 %. La question suivante à poser à l'agent est donc : qu'ont en commun ces runs coûteux ?

Nous verrons comment utiliser ces données pour optimiser la CI dans un prochain article, où nous laisserons un agent travailler toute une nuit sur un dépôt réel.

### Connecter un dépôt à Nx Cloud

Si vous voulez essayer dans un dépôt qui n'est pas encore connecté à Nx Cloud, exécutez la commande suivante à la racine de votre workspace.

`npx nx-cloud onboard`

L'assistant vous guide pour connecter votre dépôt et ajoute le `nxCloudId` à votre `nx.json`. Vous pouvez aussi demander à votre agent de connecter le workspace pour vous.

En interne, nous utilisons la CLI Nx Cloud pour **surveiller, tester et améliorer automatiquement notre propre CI**, avec une estimation de 31 % de calcul en moins jusqu'ici et environ 45 % attendus une fois le travail terminé. Restez à l'écoute pour d'autres retours sur la façon de l'appliquer à votre propre CI.

La CLI Nx Cloud est nouvelle et nous la façonnons selon votre usage. Envoyez-nous vos retours avec `npx nx-cloud feedback`, ou demandez à votre agent de le faire à votre place.

## Pourquoi ça compte
Cet outil illustre la tendance à rendre l'infrastructure de CI directement consommable par des agents de code, avec des sorties structurées plutôt que du scraping de logs. C'est un signal utile pour les équipes qui industrialisent des workflows agentiques sur des monorepos.
