---
title: "Get Started with GPU-Accelerated DuckDB Analytics Using the Sirius Core Extension | NVIDIA Technical Blog"
date: 2026-11-30
url: "https://substack.com/redirect/38aa2d78-aa42-49a9-9192-6100a1c22937?j=eyJ1IjoiN3Y1bG1jIn0.HlvPOGYPdVknSYzEK1JIj6IFkAFn8zuyjtfU9Mbft9Q"
keywords: ["DuckDB", "GPU", "Sirius", "NVIDIA", "SQL analytique", "benchmark TPC-H"]
theme: "Data"
tone: "tutorial"
used_in: ["2026-11-30"]
---

## Résumé
NVIDIA et DuckLabs ont publié Sirius, une extension cœur open-source pour DuckDB qui apporte l'accélération GPU au moteur de requêtes analytiques, sans réécriture de SQL ni changement de schéma. L'installation se fait en deux commandes SQL (`INSTALL sirius; LOAD sirius;`), avec un repli automatique sur CPU pour les fonctionnalités non supportées. Les benchmarks basés sur TPC-H (de 100 Go à 10 To, données sur Amazon S3) montrent des accélérations de 3,25x à 5,50x par rapport aux meilleures configurations DuckDB sur CPU, avec jusqu'à 79 % de réduction du coût de calcul à l'échelle SF10K. L'article détaille aussi un tutoriel pas-à-pas pour exécuter sa première requête GPU.

## Points clés
- Sirius est un moteur SQL GPU-natif open-source, développé par l'University of Wisconsin–Madison et NVIDIA.
- Installation et activation en deux commandes SQL, compatibles avec le workflow standard de DuckDB (DuckDB 2.0 requis).
- Les requêtes non supportées basculent automatiquement sur le moteur CPU de DuckDB (fallback transparent).
- Gains mesurés : de 3,25x à 5,50x plus rapide que les meilleures configurations CPU sur des échelles TPC-H allant de 100 Go à 10 To.
- À l'échelle SF10K (10 To), la configuration GPU ajustée réduit le coût de calcul de requête d'environ 79 % par rapport au CPU.
- Le réglage (tuning) de la configuration est déterminant à grande échelle : sans ajustement, la configuration à deux GPU n'a pas terminé le test à SF10K.

## Analyse approfondie
À mesure que les jeux de données grossissent, les requêtes analytiques peuvent prendre de plus en plus de temps à s'exécuter, ce qui ralentit l'exploration des données, les pipelines et les applications. Pour les développeurs utilisant DuckDB, réduire les temps de requête permet de garder des analyses réactives et peut diminuer les coûts de calcul.

NVIDIA et DuckLabs ont collaboré pour publier Sirius en tant qu'extension cœur de DuckDB, apportant l'accélération GPU au moteur de requêtes analytiques de DuckDB. Avec deux commandes SQL, vous pouvez installer et charger Sirius pour accélérer les requêtes analytiques supportées sur les GPU NVIDIA, sans réécrire votre SQL ni modifier les schémas de base de données.

Sirius, développé grâce à une collaboration entre l'University of Wisconsin–Madison et NVIDIA, est un moteur SQL GPU-natif open-source.

Cet article présente l'extension cœur, montre comment exécuter votre première requête GPU, et explique comment Sirius s'intègre à DuckDB.

Sirius accélère les requêtes supportées dans leur ensemble. DuckDB gère l'analyse syntaxique (parsing) et l'optimisation SQL, tandis que Sirius exécute les plans de requête résultants sur le GPU. L'extension cœur intègre cette capacité dans le workflow standard de DuckDB : installer Sirius, le charger, puis exécuter vos requêtes.

Avec cette version, vous pouvez :

- **Installer directement depuis DuckDB.** Utilisez `INSTALL sirius;` et `LOAD sirius;` pour télécharger et activer l'extension.
- **Conserver un SQL familier.** Exécutez les requêtes analytiques supportées sur les GPU NVIDIA sans les traduire vers une API de programmation GPU séparée.
- **Utiliser le repli CPU.** Les requêtes comportant des fonctionnalités non supportées basculent automatiquement vers le moteur CPU de DuckDB.

Commencez par un petit exemple, puis appliquez le même workflow à vos propres requêtes analytiques.

Vous aurez besoin de DuckDB 2.0 et d'un GPU NVIDIA avec un pilote compatible.

Ouvrez DuckDB avec une base de données sauvegardée sur fichier.

```
duckdb getting_started.duckdb
```

Utilisez l'extension TPC-H de DuckDB pour générer un petit jeu de données analytique pour cet exemple.

```
INSTALL tpch;
LOAD tpch;
CALL dbgen(sf=0.01);
CHECKPOINT;
```

L'extension TPC-H crée les tables d'exemple, dont `lineitem`, qui contient les lignes de commande. Elle fournit les données d'exemple pour ce tutoriel et est distincte de l'extension Sirius.

L'instruction `CHECKPOINT` persiste les données générées afin que Sirius puisse lire les tables natives de DuckDB.

Dans la même session DuckDB, installez et chargez Sirius.

```
-- Sirius pèse environ 700 Mo ; le temps de téléchargement dépend de votre connexion.
INSTALL sirius;
LOAD sirius;
```

L'extension cœur sélectionne automatiquement le backend CUDA correspondant à votre pilote. `INSTALL` télécharge l'extension, et `LOAD` l'active dans la connexion courante.

Une fois Sirius chargé, exécutez la requête SQL suivante.

```
SELECT
    l_returnflag,
    SUM(l_quantity) AS total_quantity
FROM lineitem
GROUP BY l_returnflag
ORDER BY l_returnflag;
```

Cette requête regroupe les lignes de commande par indicateur de retour (return flag) et calcule la quantité totale pour chaque groupe. Les requêtes supportées s'exécutent sur le GPU tout en conservant la même syntaxe SQL qu'avec DuckDB.

La requête renvoie :

```
l_returnflag  total_quantity
A                 380456.00
N                 774222.00
R                 381449.00
```

Vous disposez maintenant d'un workflow complet : créer des données, charger l'extension et exécuter une requête analytique. Le petit jeu de données permet une mise en place rapide et illustre l'utilisation de Sirius ; il n'a pas pour but de démontrer un avantage de performance.

Utilisez la même approche avec vos propres tables DuckDB ou vos workflows Parquet supportés. Les requêtes comportant des fonctionnalités non supportées basculent automatiquement vers le moteur CPU de DuckDB.

Sirius intègre l'exécution GPU dans le workflow de traitement de requêtes de DuckDB. DuckDB reste l'interface SQL de l'application et gère l'analyse syntaxique et l'optimisation des requêtes. Sirius exécute les requêtes supportées sur le GPU et renvoie les résultats via la même connexion.

Cette intégration permet aux développeurs de continuer à exprimer les opérations analytiques en SQL tout en utilisant le parallélisme du GPU pour les charges de travail supportées. L'application reçoit les résultats de requête via DuckDB, préservant l'interface utilisée par les scripts et applications existants.

Nous avons évalué Sirius par rapport à DuckDB basé sur CPU en utilisant des exécutions à froid (cold runs) de requêtes dérivées du benchmark TPC-H, avec des données stockées sur Amazon S3. Les tests ont couvert les facteurs d'échelle 100 (100 Go), 1 000 (1 To), 3 000 (3 To) et 10 000 (10 To), en mesurant le temps d'exécution total des requêtes et le coût de calcul au moment de la requête, sous des paramètres par défaut et optimisés. Ces tests ont utilisé des builds de développement figés (pinned). Les mesures de temps de Sirius excluent la récupération/export des résultats, tandis que les mesures de DuckDB incluent la sortie CSV. Les coûts de calcul au moment de la requête couvrent le temps d'exécution mesuré de l'instance et excluent le démarrage, la validation, le stockage, S3 et le temps d'inactivité.

Avec des paramètres optimisés, Sirius exécuté sur des instances AWS équipées de deux GPU NVIDIA a livré des accélérations de 3,25x à 5,50x par rapport aux meilleures configurations DuckDB sur CPU testées. À SF1K, le temps d'exécution total des requêtes est passé de 347,3 secondes à 63,2 secondes. À SF3K, le temps d'exécution est passé de 752,4 secondes à 160,6 secondes, soit une accélération de 4,69x. Le coût de calcul au moment de la requête à SF3K a également diminué d'environ 71 %.

L'avantage de coût le plus important est apparu à SF10K. La configuration à deux GPU optimisée a terminé la charge de travail en 729,9 secondes, contre 2 369,4 secondes pour la meilleure configuration DuckDB sur CPU testée. Cela représente une **accélération de 3,25x et une réduction d'environ 79 % du coût de calcul au moment de la requête**.

Les résultats montrent également comment la taille de la charge de travail influence les choix de configuration. À SF100, un seul GPU offrait le coût le plus bas, tandis que deux GPU offraient le temps d'exécution le plus court. À SF10K, la configuration à deux GPU optimisée a surpassé la configuration à un seul GPU optimisée, à la fois en temps d'exécution et en coût. L'optimisation (tuning) s'est révélée particulièrement importante à cette échelle : à SF10K, la configuration par défaut à deux GPU a été marquée comme « n'a pas terminé » (did not finish), tandis que la configuration optimisée a terminé la charge de travail en 729,9 secondes.

Le dépôt Sirius fournit un outil d'exécution de benchmarks, des définitions de requêtes, des détails de configuration et des instructions d'installation pour examiner le dispositif de test et évaluer les performances sur votre propre matériel. Les résultats varieront selon la structure des requêtes, la taille du jeu de données, le matériel et les conditions de cache.

L'extension cœur Sirius apporte l'analytique accélérée par GPU dans le workflow SQL familier de DuckDB. Installez l'extension, exécutez l'exemple, et explorez comment l'exécution GPU s'applique à vos données.

À mesure que vos données grossissent, utilisez Sirius pour accélérer les requêtes supportées tout en conservant votre SQL, vos outils et votre workflow dans DuckDB. Partagez vos résultats et vos retours avec la communauté Sirius.

## Pourquoi ça compte
Cette extension illustre une tendance de fond : l'accélération GPU gagne les moteurs analytiques grand public sans rupture d'usage (même SQL, même schéma), ce qui abaisse la barrière d'adoption du calcul GPU pour les équipes data qui gèrent des volumes croissants à moindre coût.
