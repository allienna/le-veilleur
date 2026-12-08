---
title: "How Atlan Moved Its Data Platform from Spark and StarRocks to DuckDB on S3"
date: 2026-12-08
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fduckdb.org%2F2026%2F12%2F01%2Fatlan-metadata-platform-duckdb.html%3Futm_source=tldrdata/1/010001a250359c17-c46f376b-a692-4574-a6d3-709bdd12aa6e-000000/Z9QdXo0Xsg2Cg7Mbip-c4_6fnlJdGIS7uODxSicihvc=452"
keywords: ["DuckDB", "Apache Spark", "StarRocks", "Apache Iceberg", "métadonnées", "coûts cloud"]
theme: "Data"
tone: "research"
used_in: ["2026-12-08"]
---

## Résumé
Atlan, la « couche de contexte pour l'IA » utilisée par de grandes entreprises (dont des Fortune 100), a migré l'ensemble de sa plateforme de traitement de métadonnées d'Apache Spark/Delta Lake vers DuckDB exécuté in-process sur des fichiers Parquet et des tables Apache Iceberg dans Amazon S3. L'entreprise a ensuite remplacé StarRocks par un service interne basé sur DuckDB tournant sur du calcul éphémère, réduisant les coûts d'environ 40 %. Cette bascule concerne des volumes allant de centaines de millions à des milliards de lignes par jour, et plusieurs correctifs développés par l'ingénieur Mustafa Khan ont été intégrés dans DuckDB 2.0. Résultat : pipelines plus rapides, moins chers, sans cluster distribué à opérer, et données conservées en formats ouverts chez le client.

## Points clés
- Spark posait des problèmes de coûts croissants et d'erreurs out-of-memory récurrentes sur la charge de lignage (milliards de lignes de requêtes SQL ingérées).
- DuckDB a été adopté progressivement : d'abord comme composant in-process dans les workers Python (Kubernetes/Temporal) lisant/écrivant directement sur S3, sans cluster à dimensionner.
- StarRocks a été abandonné en octobre au profit d'un service DuckDB maison sur compute éphémère, avec une instance isolée par client, pour ~40 % de coûts en moins.
- ClickHouse (stockage de traces) est en cours de remplacement par une architecture DuckDB → stockage objet, jugée plus rapide et plus simple à déployer.
- Le nouveau registre IA d'Atlan repose directement sur DuckDB, Iceberg et un catalogue Iceberg REST, déployé sur AWS.
- Atlan contribue activement à DuckDB (gestion mémoire des agrégats, cache de fichiers externe, fonctions JSON d'édition et de diff) et teste déjà DuckDB 2.0 en alpha sans régression.

## Analyse approfondie
**Comment Atlan a fait migrer sa plateforme de données de Spark et StarRocks vers DuckDB sur S3**

*TL;DR : Atlan, la couche de contexte pour l'IA, traite les métadonnées de certaines des plus grandes entreprises du monde, jusqu'à des milliards de lignes lors des journées de forte charge. L'entreprise a déplacé ce traitement de Spark vers DuckDB exécuté in-process sur des fichiers Parquet et des tables Iceberg dans S3, puis a remplacé StarRocks par un service DuckDB sur du calcul éphémère, réduisant les coûts d'environ 40 %. Voici comment et pourquoi la plateforme de données d'Atlan repose désormais sur DuckDB et le stockage objet.*

Atlan fait désormais tourner l'intégralité de sa plateforme de données sur DuckDB et du stockage objet, pour des charges de travail à la fois analytiques et opérationnelles. DuckDB s'exécute in-process sur des fichiers Parquet et des tables Apache Iceberg dans Amazon S3 ; un service DuckDB sur du calcul éphémère a remplacé StarRocks pour un coût environ 40 % inférieur, et le nouveau registre IA d'Atlan repose sur la même fondation. Plusieurs des correctifs d'Atlan sont intégrés dans DuckDB 2.0.

Atlan est la couche de contexte pour l'IA. L'entreprise a démarré comme un outil de catalogue de données et de lignage qui récupère les métadonnées de chaque entrepôt, base de données et outil de BI utilisé par une organisation, afin que les équipes data puissent voir d'où vient un chiffre, qui en est propriétaire, et s'il est fiable. Ce problème ne fait que croître avec la taille de l'organisation, ce qui explique pourquoi la clientèle d'Atlan est plutôt composée de grandes entreprises, dont des entreprises du Fortune 100.

La même question se pose désormais du côté des agents IA. Lorsqu'un agent répond à la question « quel était notre taux de churn le trimestre dernier ? », une réponse 200 OK de l'API ne garantit pas que la réponse est correcte, car l'agent peut ne pas savoir quelle source il a utilisée. Atlan fournit aux agents un contexte gouverné et vérifiable, afin que la sortie d'un agent puisse être tracée et vérifiée de la même manière qu'un tableau de bord. Les agents lisent aussi ce contexte bien plus souvent que les humains, et réécrivent ce qu'ils apprennent, ce qui met beaucoup plus de pression sur la plateforme sous-jacente.

Atlan ingère les métadonnées de chaque actif de données dans les systèmes qu'elle connecte : métadonnées techniques, données d'usage et lignage. Jusqu'en 2024, tout ce traitement tournait sur Apache Spark avec Delta Lake. Une des parties les plus lourdes consistait à construire le lignage, pour lequel Atlan ingère l'historique des requêtes des entrepôts de données de ses clients, des milliards de lignes, et détermine quelles tables alimentent quels rapports.

Spark ne suivait plus la charge de travail. Les coûts augmentaient avec chaque nouveau client, et les pipelines échouaient régulièrement avec des erreurs de mémoire insuffisante (out-of-memory) que les ingénieurs devaient ensuite examiner. La charge de travail consistait en de l'analytique par lots sur des fichiers dans du stockage objet, et faire tourner un cluster distribué pour cela ajoutait un coût et une charge opérationnelle que l'équipe voulait éviter.

Atlan suivait DuckDB depuis les versions 0.2. Pour une équipe qui voulait traiter des fichiers dans S3 sans faire tourner de cluster, DuckDB convenait bien : il s'exécute à l'intérieur du processus Python que le pipeline utilise déjà, n'a aucune dépendance externe, et lit directement le Parquet depuis le stockage objet. « Ça semblait presque trop beau pour être vrai », dit Mustafa Khan, ingénieur logiciel senior chez Atlan depuis quatre ans, qui a dirigé la migration avec un architecte.

Les premières versions plantaient avec des erreurs de segmentation (segfaults), et l'équipe a ouvert une série de tickets en 2024, dont certains ont conduit à des améliorations du lecteur Parquet de DuckDB. L'approche restait néanmoins adaptée à Atlan : démarrer avec un petit composant tournant dans le processus existant, et n'ajouter de l'infrastructure que lorsque la charge de travail l'exige réellement.

Les pipelines de métadonnées d'Atlan font désormais tourner DuckDB in-process, à l'intérieur de workers Python sur des pods Kubernetes et des workflows Temporal. Chaque worker lit les fichiers Parquet dont il a besoin depuis S3, exécute localement les requêtes de lignage et de traitement, puis réécrit les résultats dans le stockage objet. Atlan n'a pas besoin de dimensionner un cluster ni de maintenir un coordinateur actif, et il n'y a pas de second système à déployer chez le client. Cela compte, car beaucoup de ses clients entreprise veulent que la plateforme et les données restent dans leur propre compte cloud, et avec DuckDB, les données y restent dans des formats ouverts, Parquet et Iceberg, que d'autres moteurs peuvent lire également.

Les volumes de données sont inchangés. Sur l'ensemble de sa base clients, Atlan traite des centaines de millions de lignes un jour normal et des milliards lors des journées les plus chargées. Selon Mustafa, les pipelines sont plus rapides que les versions Spark et coûtent bien moins cher à exploiter.

Après la migration de Spark, DuckDB est devenu le choix par défaut d'Atlan pour toute charge de travail lisant ou écrivant dans S3, et l'entreprise a depuis remplacé d'autres systèmes par DuckDB.

Le plus récent est StarRocks. Avec DuckDB faisant déjà tourner les pipelines, Atlan voulait un moteur unique pour le traitement et le service des données, ainsi qu'une instance isolée par client plutôt qu'un cluster partagé. En octobre, l'entreprise a arrêté ses clusters StarRocks. Elle fait désormais tourner un service interne basé sur DuckDB sur du calcul éphémère, qui lit et écrit directement dans le stockage objet. Les coûts ont baissé d'environ 40 %.

Atlan remplace également ClickHouse pour le stockage des traces, avec une conception qui écrit directement depuis DuckDB vers le stockage objet, car c'est plus rapide sur la charge de travail d'Atlan et plus simple à déployer. Le nouveau registre IA, construit sur AWS, utilise DuckDB pour lire et écrire dans S3, avec des tables Apache Iceberg et un catalogue Iceberg REST au-dessus. Atlan peut toujours être déployé sur n'importe quel cloud, mais sa plateforme de données repose désormais sur DuckDB et le stockage objet, pour les charges de travail analytiques comme opérationnelles.

Atlan fait déjà tourner la version alpha de DuckDB 2.0 en interne et prévoit de livrer sa prochaine version de plateforme de données sur cette base, n'ayant constaté aucune régression par rapport à la version 1.x utilisée auparavant.

Mustafa a vu plusieurs de ses pull requests fusionnées pour la version 2.0 :

- les agrégats dont l'état contient des chaînes ou des listes débordent désormais sur disque au lieu d'échouer avec une erreur de mémoire insuffisante (#24499)
- un paramètre optionnel permet au cache de fichiers externe d'écrire les blocs évincés de fichiers distants dans le répertoire temporaire, afin qu'une requête ultérieure les relise depuis le disque local plutôt que de les récupérer à nouveau depuis S3 (#24062)
- des fonctions JSON pour l'édition en place : `json_set`, `json_insert`, `json_replace`, `json_remove` (#23786)
- des fonctions JSON pour les diffs de type merge-patch, la normalisation, la fusion profonde et la suppression des valeurs nulles (#21668, #21531, #21748), traitées dans « Reconciling JSON in DuckDB, One Patch at a Time »

Par exemple, pour définir un champ d'un document de métadonnées en place :

```
SELECT json_set('{"name": "orders", "owner": "finance"}', '$.certificate', '"VERIFIED"') AS updated;
```
```
{"name":"orders","owner":"finance","certificate":"VERIFIED"}
```

Et pour calculer le patch qui transforme une version d'un document en la suivante :

```
SELECT json_merge_patch_diff(
    '{"name": "orders", "owner": "finance", "tags": ["pii"]}',
    '{"name": "orders", "owner": "sales"}'
) AS patch;
```
```
{"tags":null,"owner":"sales"}
```

Le paramètre de cache de fichiers externe est désactivé par défaut et s'active avec :

```
SET external_file_cache_spill = true;
```

Les prochaines propositions d'Atlan concernent sa charge de travail la plus lourde, Iceberg sur S3 : une meilleure récupération et mise en cache des manifestes, moins d'aller-retours vers le stockage objet, et un filtrage (« filter pushdown ») amélioré dans le scanner Iceberg.

Ces améliorations profitent aussi directement aux clients d'Atlan. Le Lakehouse d'Atlan expose les métadonnées de chaque client via un catalogue Iceberg REST, et DuckDB est l'un des moteurs avec lesquels ils peuvent l'interroger.

Nous remercions Mustafa pour cet échange. Si vous lisez ceci, que vous utilisez DuckDB, et que vous souhaitez partager votre histoire, écrivez-nous.

Atlan est la couche de contexte pour l'IA. L'entreprise se connecte aux entrepôts de données, bases de données et outils de BI utilisés par une organisation, et transforme leurs métadonnées, lignage et définitions métier en contexte gouverné que les humains et les agents IA peuvent utiliser tous deux.

## Pourquoi ça compte
Ce cas illustre une tendance de fond dans l'ingénierie data : remplacer des clusters distribués coûteux (Spark, StarRocks, ClickHouse) par des moteurs in-process comme DuckDB directement branchés sur du stockage objet et des formats ouverts (Parquet, Iceberg), avec des gains de coûts significatifs et moins de complexité opérationnelle. C'est aussi un signal que les infrastructures de métadonnées/lignage deviennent critiques à mesure que des agents IA, et non plus seulement des humains, consomment ce contexte en continu.
