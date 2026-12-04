---
title: "DuckDB Scales: DuckDB for the Long-Tail of Workloads"
date: 2026-12-04
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fducklabs.com%2Fnews%2F2026%2F12%2F01%2Fduckdb-scales%3Futm_source=tldrdata/1/010001a23b9c1440-8d015e1f-df81-42e3-9838-f95a6f37004c-000000/TRPJFvCVGoWymAS3AqrF96eqrjyA28Ie8weZosORPWk=452"
keywords: ["DuckDB", "calcul distribué", "data lake", "Amazon Athena", "benchmark TPC-H"]
theme: "Data"
tone: "news"
used_in: ["2026-12-04"]
---

## Résumé
DuckLabs annonce DuckDB Scales, une nouvelle extension qui permet à DuckDB de s'exécuter de façon distribuée sur plusieurs nœuds afin de traiter des requêtes à l'échelle du pétaoctet, alors que DuckDB était jusqu'ici optimisé pour une exécution mono-machine. L'extension est disponible dès maintenant en préversion dans Amazon Athena, et une version open source est prévue pour le premier semestre 2027. Elle repose sur une architecture coordinateur/workers échangeant leurs résultats via le stockage objet, avec exécution spéculative, agrégation distribuée et tolérance aux pannes par idempotence. Sur le benchmark TPC-H à l'échelle 100 000 (100 To, 866 milliards de lignes), le temps médian d'exécution des requêtes passe de 1,19 heure sur une seule machine à 57,1 secondes sur un cluster de 256 nœuds.

## Points clés
- Nouvelle extension de calcul distribué pour DuckDB, pensée pour la « longue traîne » des requêtes volumineuses (pétaoctet) qui, bien que rares, génèrent le plus de valeur.
- Architecture coordinateur/workers : le coordinateur découpe le plan logique en étapes, les workers exécutent des requêtes SQL autonomes sur des fichiers stockés sur du stockage objet (S3) au format DuckLake ou Iceberg.
- Exécution spéculative : la requête tourne simultanément en mono-machine et en mode distribué ; la première à terminer l'emporte, l'autre est annulée.
- Tolérance aux pannes assurée par des tâches idempotentes livrées en sémantique « au moins une fois », avec gestion native de l'asymétrie de distribution des données (data skew).
- Scalabilité quasi linéaire : 84 % d'efficacité à 256 workers, avec un débit de scan atteignant environ 54 milliards de lignes par seconde.
- Disponible en préversion sur Amazon Athena ; open source prévu pour le premier semestre 2027, avec prise en charge des mises à jour (INSERT, DELETE, UPDATE) sur tables Iceberg via le Glue Data Catalog.

## Analyse approfondie
# DuckDB Scales : DuckDB pour la longue traîne des charges de travail

*TL;DR : DuckDB Scales est une nouvelle extension qui permet à DuckDB de fonctionner de façon distribuée. Cela signifie que DuckDB peut répartir le travail sur de nombreux nœuds pour traiter des requêtes volumineuses. DuckDB Scales est disponible dès maintenant en préversion dans le service Amazon Athena. Nous prévoyons de le publier en open source au premier semestre 2027. Dans cet article, nous présentons la motivation derrière DuckDB Scales, expliquons les décisions architecturales de haut niveau et montrons comment il monte en charge.*

Parallèlement à cet article, nous avons également publié un communiqué de presse intitulé « DuckLabs Introduces DuckDB Scales, Extending DuckDB Analytics Beyond a Single Machine ».

### Motivation

DuckDB a été conçu dès le départ pour être aussi efficace que possible sur une seule machine. Pour y parvenir, il utilise toutes les astuces disponibles : exécution vectorisée, parallélisme piloté par morceaux (morsel-driven parallelism), prise en compte de la NUMA, traitement de données plus grandes que la mémoire disponible, etc. Grâce à cela, DuckDB peut servir des charges de travail considérables en utilisant un seul serveur.

Dans le même temps, nous constatons qu'à un certain point, il n'est pas toujours pratique de confiner les requêtes à la capacité d'une seule machine. Les grandes organisations internationales et les expériences scientifiques de grande ampleur disposent souvent de jeux de données dépassant le pétaoctet. Et même si seule une petite fraction des requêtes touche réellement de larges portions de ces données, ces requêtes du 99e percentile, situées dans la « longue traîne » de la distribution des requêtes, génèrent souvent le plus de valeur. Elles méritent donc toute notre attention chez DuckLabs. Notre mission est de renforcer votre confiance lorsque vous travaillez avec des données, et dire aux utilisateurs de se tourner ailleurs pour les jeux de données massifs ne va pas dans ce sens.

Afin que les utilisateurs de DuckDB puissent continuer à utiliser DuckDB et son dialecte SQL convivial, nous avons développé l'extension DuckDB Scales, qui monte en charge horizontalement pour prendre en charge des charges de travail de l'ordre du pétaoctet.

### Architecture

DuckDB Scales fonctionne en utilisant plusieurs nœuds pour répartir le calcul. Les données résident dans un stockage objet tel qu'Amazon S3, dans un format de data lake, DuckLake ou Iceberg.

À un niveau général, le coordinateur découpe un plan logique optimisé en étapes et suit l'état de préparation des entrées de chaque étape. Ensuite, un nœud worker reçoit la tâche, une instruction SQL autonome portant sur des fichiers d'entrée spécifiques. Le worker planifie localement cette instruction et peut utiliser plusieurs threads pour l'exécuter. Les workers se transmettent les résultats entre les étapes en écrivant des fichiers sur le stockage objet partagé.

Voici quelques caractéristiques et fonctionnalités clés de DuckDB Scales :

**Exécution spéculative.** Nous sommes bien conscients de l'avantage de performance d'une exécution mono-nœud, c'est pourquoi DuckDB Scales dispose d'une astuce appelée « exécution spéculative » : lorsqu'une requête s'exécute, l'ensemble de la requête tourne d'abord sur un seul processus DuckDB à côté du coordinateur, puis, quelques secondes plus tard, le plan distribué démarre sur le cluster. Celui des deux qui termine en premier l'emporte, et l'autre est annulé. Pour une petite requête, le plan distribué ne démarre souvent même jamais. De cette façon, vous ne perdez pas un temps précieux à attendre que le cluster termine un calcul qui aurait pu être achevé sur une seule machine.

**Agrégation distribuée.** Prenons l'exemple d'une requête d'agrégation qui regroupe une grande table par colonne. D'abord, chaque worker lit sa part des fichiers de la table directement depuis le stockage objet. Pendant le scan, il pré-agrège les lignes en un résultat partiel par groupe. Lors de l'étape d'échange, chaque worker réécrit ces résultats partiels sur le stockage objet, répartis en compartiments (buckets) selon un hachage de la colonne de regroupement, de sorte que tous les résultats partiels d'un groupe donné se retrouvent dans le même compartiment. À l'étape suivante, chaque worker récupère un compartiment et le finalise, en combinant les résultats partiels en valeurs d'agrégat finales. Enfin, le coordinateur collecte les groupes finalisés et renvoie le résultat au client. Comme l'échange se fait entièrement via des fichiers sur le stockage objet, les workers ne communiquent jamais directement entre eux, et une tâche en échec peut simplement être relancée.

**Tolérance aux pannes et robustesse.** DuckDB Scales garantit la tolérance aux pannes en relançant les tâches échouées, ce qui est simple puisque les workers échangent tous les résultats intermédiaires via des fichiers sur le stockage objet plutôt que par communication directe. Les tâches de Scales sont idempotentes et livrées avec une sémantique *au moins une fois* (at least once). Chaque tâche est une requête SQL qui lit depuis le stockage objet et y réécrit son résultat, de sorte que l'exécuter deux fois ne pose aucun problème. La première tentative à valider (commit) l'emporte, et le résultat des autres est écarté. DuckDB Scales peut également gérer une distribution asymétrique des données (skew), un piège courant pour les algorithmes d'exécution de requêtes distribuées.

**Richesse fonctionnelle.** DuckDB Scales peut gérer des requêtes complexes comportant des jointures, des fonctions de fenêtrage, des agrégations sur un grand nombre de groupes. Nous avons mené des tests internes approfondis avec les charges de travail TPC-H et TPC-DS, ainsi que d'autres benchmarks et suites de tests.

### Performance

Nous avons évalué les performances de DuckDB Scales à l'aide des requêtes du célèbre benchmark TPC-H, qui modélise les requêtes analytiques qu'utiliserait un grossiste. Nous avons utilisé le jeu de données à l'échelle 100 000, qui correspond à 100 To de fichiers CSV et comporte environ 866 milliards de lignes de données en tout.

Le benchmark a été exécuté sur des instances AWS EC2 Graviton4, en utilisant S3 Express One Zone comme stockage objet. Le nœud coordinateur était une instance r8g.16xlarge (64 vCPU, 512 Gio, réseau 30 Gbps), tandis que les nœuds workers étaient des instances r8g.8xlarge (32 vCPU, 256 Gio de mémoire, réseau 15 Gbps).

#### Test de scalabilité

Nous avons réalisé un test de scalabilité en utilisant la requête Q1, fortement orientée agrégation, sur TPC-H SF100 000, et avons constaté qu'elle montait en charge de façon quasi linéaire. Avec 64 workers, DuckDB Scales a mis 37,5 secondes ; avec 128 workers, 21,1 secondes (accélération de 1,78×) ; et avec 256 workers, 11,1 secondes (accélération de 3,38×, soit une efficacité de 84 %).

Pour illustrer la vitesse de traitement, nous souhaitons souligner une mesure : de bout en bout, DuckDB Scales a exécuté des scans à une vitesse totale d'environ 54 milliards de lignes par seconde (!).

#### Requêtes TPC-H sur 256 nœuds

Il y a un peu plus d'un an, nous avions exécuté les requêtes TPC-H sur DuckDB 1.4 LTS mono-nœud en utilisant le jeu de données SF100 000. Nous avions utilisé une instance EC2 i8g.48xlarge (192 vCPU, 1,5 To de RAM, 45 To de NVMe en RAID-0). À l'époque, nous écrivions sur le blog d'ingénierie de DuckDB que *« DuckDB a terminé les 22 requêtes du benchmark grâce à son traitement de données plus grandes que la mémoire disponible. [...] Le temps d'exécution médian des requêtes était de 1,19 heure. »*

Aujourd'hui, nous sommes heureux de rapporter que nous avons exécuté cette même charge de travail avec DuckDB Scales sur un cluster de 256 nœuds, et que les requêtes se sont terminées avec **un temps d'exécution médian de 57,1 secondes.** Voici le détail des temps d'exécution par requête.

Ainsi, DuckDB pouvait déjà exécuter ces requêtes il y a un an, mais la plupart prenaient plus d'une heure ; aujourd'hui, grâce à un cluster, la plupart des requêtes prennent moins d'une minute. Cela permet aux utilisateurs de DuckDB d'exécuter leurs requêtes les plus exigeantes sur un cluster de machines, ouvrant la voie à des cas d'usage entièrement nouveaux pour DuckDB.

### Disponibilité

Le système DuckDB Scales est actuellement disponible dans Amazon Athena en version préliminaire (preview). Notre objectif à long terme est de faire fonctionner DuckDB Scales partout où DuckDB s'exécute déjà — dans le cloud, sur site (on premises), ou sur des appareils portables. Nous le publions d'abord au sein d'Amazon Athena, car un environnement de déploiement unique nous permet de nous concentrer sur la mise au point du moteur distribué. Nous prévoyons de publier DuckDB Scales en open source au premier semestre 2027, avec une documentation complète.

### Questions fréquentes

Vous vous posez probablement de nombreuses questions sur DuckDB Scales. Voici les plus courantes.

**Comment DuckDB Scales stocke-t-il les données ?**
DuckDB Scales utilise des formats de lakehouse ouverts (DuckLake ou Iceberg). Les données résident sur du stockage objet. Les workers écrivent les fichiers de données en parallèle, et le coordinateur effectue une seule validation (commit) de métadonnées par instruction.

**DuckDB Scales est-il un choix idéal pour de nombreuses petites requêtes ?**
Non. Chaque requête a un coût fixe de quelques centaines de millisecondes, donc DuckDB classique est plus rapide pour les petites requêtes.

Cela dit, la fonctionnalité d'exécution spéculative de DuckDB Scales aide à répondre rapidement aux petites requêtes : l'exécution locale se termine alors la première.

**DuckDB Scales utilise-t-il DuckLake ?**
DuckDB Scales utilise DuckLake comme format de table par défaut, mais fonctionne également avec Iceberg.

**DuckDB Scales utilise-t-il Quack ?**
DuckDB Scales peut utiliser Quack pour la communication entre le coordinateur et les workers, mais ce n'est pas la seule option. Par exemple, DuckDB Scales peut déployer des nœuds workers sur une flotte de microVM Firecracker, où la communication se fait via des files de tâches séparées. Nous travaillons également sur d'autres options de déploiement — restez à l'écoute.

**DuckDB Scales peut-il exécuter des mises à jour ?**
Oui, DuckDB Scales peut exécuter des mises à jour (`INSERT`, `DELETE`, `UPDATE`, etc.). Actuellement, dans le service Amazon Athena, cela n'est pris en charge que sur des tables Iceberg via le Glue Data Catalog.

## Pourquoi ça compte
Cette annonce marque une étape importante dans l'écosystème des moteurs analytiques « single-node-first » : DuckDB, souvent opposé aux systèmes distribués type Spark ou Trino, propose désormais sa propre voie de montée en charge horizontale tout en conservant sa simplicité SQL, ce qui pourrait redistribuer les choix d'architecture data pour les charges de travail à très grande échelle.
