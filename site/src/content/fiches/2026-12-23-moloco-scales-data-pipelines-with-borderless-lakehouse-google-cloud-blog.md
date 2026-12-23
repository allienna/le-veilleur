---
title: "Moloco scales data pipelines with borderless Lakehouse | Google Cloud Blog"
date: 2026-12-23
url: "https://cloud.google.com/blog/products/data-analytics/moloco-scales-data-pipelines-with-borderless-lakehouse/"
authors: ["Praveen Akunuru", "Ha-nyung Chung"]
keywords: ["lakehouse", "Apache Iceberg", "Spark serverless", "BigQuery", "pipelines de données", "Google Cloud"]
theme: "Data"
tone: "news"
used_in: ["2026-12-23"]
---

## Résumé
Moloco, entreprise de publicité de performance « AI-native », traite plus d'un billion de requêtes d'enchères et six milliards d'événements par jour. Elle a ré-architecturé ses pipelines amont autour d'un lakehouse Apache Iceberg sur Cloud Storage, avec le « borderless Lakehouse » de Google Cloud, BigQuery et Managed Service for Apache Spark. Résultat : des temps d'exécution moyens réduits de 65 % (jusqu'à 80 % sur certains workloads), plus aucun échec par manque de mémoire (OOM), et des jeux de données complets, sans échantillonnage, accessibles au tarif de Cloud Storage. L'article en tire quatre patterns d'architecture réutilisables et évoque la préparation du lakehouse à l'usage d'agents IA.

## Points clés
- Le découplage stockage/calcul via des tables Iceberg sur Cloud Storage permet d'interroger les mêmes données depuis BigQuery, Spark et Colab Enterprise, sans déplacement de données et avec des performances proches du stockage natif BigQuery.
- L'alignement du partitionnement Iceberg sur le rythme d'ingestion horaire (une partition réécrite atomiquement par job) garantit l'idempotence des reprises sans nettoyage manuel.
- La migration de pipelines Python Dataflow vers PySpark serverless a réduit les durées de 65 % en moyenne. Les gains viennent des UDF Java, du spill sur disque à la place des OOM, du fallback automatique de type de machine et de l'absence d'administration de cluster.
- Les tables Iceberg bucketées sur la clé de jointure, combinées au Storage Partitioned Join (SPJ) de Spark, suppriment les shuffles réseau sur les jointures multi-téraoctets.
- Le format ouvert et la couche de métadonnées standardisée d'Iceberg permettent aux analystes humains et aux agents IA d'interroger les mêmes données, avec des projets autour de Gemini.

## Analyse approfondie
**Auteurs : Praveen Akunuru (Customer Engineer, Google Cloud) et Ha-nyung Chung (Software Engineer, Moloco)**

Traiter plus d'un billion de requêtes d'enchères publicitaires programmatiques et six milliards d'événements par jour impose des arbitrages d'ingénierie difficiles entre vitesse des requêtes, stabilité des pipelines et facture de stockage. Quand une plateforme de données ingère des dizaines de téraoctets de télémétrie par heure, stocker chaque événement brut dans le stockage natif d'un data warehouse, ou surdimensionner des clusters de calcul uniquement pour survivre aux pics de mémoire, devient vite prohibitif.

Pour y répondre, Moloco, entreprise de publicité de performance « AI-native », a ré-architecturé ses pipelines de données amont en un lakehouse Apache Iceberg, avec le borderless Lakehouse de Google Cloud et Cloud Storage. En activant leurs données avec des moteurs serverless comme BigQuery et Managed Service for Apache Spark, ils ont réduit de 65 % les temps d'exécution moyens des pipelines (et jusqu'à 80 % sur plusieurs workloads clés), éliminé les échecs de jobs par manque de mémoire (out-of-memory, OOM) et mis à disposition des analystes et des ingénieurs des jeux de données complets et non échantillonnés, au prix de Cloud Storage.

### Découpler stockage et calcul à l'échelle du pétaoctet

Pendant des années, Moloco s'est appuyée sur BigQuery à la fois pour le calcul et le stockage, car cela n'exigeait aucune charge opérationnelle. Pour maîtriser les coûts de stockage sur les flux de logs à très gros volume, l'équipe d'ingénierie utilisait aussi des tables externes BigQuery adossées à des fichiers Parquet dans Cloud Storage, ou échantillonnait les jeux de données massifs avant de les charger dans des tables BigQuery natives. Cette configuration hybride faisait économiser de l'argent, mais l'échantillonnage limitait la visibilité des équipes en aval, et les fichiers Parquet bruts n'offraient pas de métadonnées au niveau table pour planifier rapidement les requêtes.

La transition vers le borderless Lakehouse de Google Cloud a permis à Moloco de séparer le calcul du stockage dans ses workflows sans sacrifier la performance SQL. Aujourd'hui, le traitement lourd des données s'exécute sur Managed Service for Apache Spark et écrit ses résultats directement dans des tables Iceberg sur Cloud Storage.

Une fois écrites, ces tables Iceberg sont immédiatement interrogeables depuis BigQuery, les jobs Spark et les notebooks Colab Enterprise, sans déplacement de données. Comme Iceberg suit les statistiques de colonnes au niveau fichier et les métadonnées de partitions, les moteurs de requête utilisent le predicate pushdown et la projection par colonne pour ne lire que les sous-ensembles de données dont une requête a besoin. Grâce à l'advanced runtime de BigQuery pour Iceberg et aux récentes améliorations des E/S de Cloud Storage, les data scientists, les ingénieurs ML et les analystes commerciaux exécutent désormais des requêtes SQL BigQuery sur des tables Iceberg avec des performances équivalentes à celles du stockage natif BigQuery.

### Concevoir des pipelines d'ingestion horaires idempotents

Parallèlement, ingérer les logs de plus d'un billion de requêtes d'enchères par jour exige des commits atomiques et idempotents avec isolation par snapshot. Si un job batch horaire échoue en cours de route puis redémarre, le pipeline ne doit ni laisser d'enregistrements dupliqués ni corrompre les requêtes en cours.

Moloco a résolu ce problème en alignant directement le partitionnement de ses tables Iceberg sur son calendrier d'ingestion horaire. Les requêtes d'enchères arrivent dans des tables Iceberg en append-only, où les données ne sont supprimées qu'à l'expiration de la rétention ou sur demande de conformité. Au lieu d'ajouter des fichiers en vrac qui pourraient dupliquer des lignes lors d'une reprise, chaque job horaire valide ses données en écrivant ou réécrivant atomiquement une seule partition horaire. Si un job doit être relancé, il remplace proprement le snapshot de cette partition dans l'arbre de métadonnées Iceberg, ce qui aide à garantir l'idempotence du pipeline sans nettoyage manuel.

Sur la base de cette conception batch, l'équipe évalue maintenant l'ingestion en streaming temps réel avec Spark Structured Streaming sur Managed Spark serverless, Managed Service for Apache Kafka écrivant directement dans des tables Iceberg ; les premiers tests montrent une forte stabilité et une bonne efficacité en coûts pour cette conception.

### Réduire les durées de 65 % et mettre fin aux échecs OOM

Associée à quelques changements d'ingénierie clés, la migration des pipelines Python Dataflow vers PySpark sur Managed Spark de Google a réduit de 65 % les durées moyennes des pipelines de Moloco, certains workloads s'exécutant jusqu'à 80 % plus vite. Comme Dataflow et Managed Spark serverless facturent tous deux au temps d'exécution CPU à la seconde, ces durées plus courtes se sont traduites directement en coûts de calcul plus faibles.

Quatre changements d'ingénierie expliquent ces gains :

1. **Remplacer la logique Python par des UDF Java :** tout en orchestrant les pipelines en PySpark, les ingénieurs ont réécrit les transformations de lignes gourmandes en calcul sous forme de user-defined functions (UDF) Java compilées, supprimant les goulets d'étranglement de sérialisation et d'exécution de Python.
2. **Écrire sur disque (spill) plutôt que planter en OOM :** dans les pipelines Dataflow, des pics soudains de trafic déclenchaient fréquemment des erreurs OOM, obligeant les ingénieurs à surdimensionner la mémoire des workers pour les pires pics. Spark gère la pression mémoire avec élégance en écrivant l'état intermédiaire sur le disque local (spilling), ce qui permet à Moloco de dimensionner les jobs pour le trafic normal plutôt que pour les anomalies de pointe.
3. **Fallback automatique de type de machine :** lors de contraintes de capacité régionales, Managed Spark serverless bascule automatiquement vers d'autres configurations de calcul pour que les calendriers batch restent tenus sans intervention manuelle.
4. **Aucune administration de cluster :** quand Moloco a démarré cette migration, l'équipe n'avait aucune expérience préalable de Spark ni d'Apache Iceberg. Comme l'exécution serverless prenait en charge la mise en place et le tuning des clusters, les ingénieurs ont pu se concentrer strictement sur la logique applicative et l'optimisation SQL, ce qui a permis à un seul ingénieur de mener le premier job lakehouse de production de Moloco de zéro au lancement en quatre mois.

### Éliminer les shuffles réseau dans les jointures multiples

Joindre plusieurs tables de plusieurs téraoctets est l'une des opérations les plus coûteuses de l'informatique distribuée. Quand de grandes tables sont jointes sur une clé à forte cardinalité, le moteur de requête hache et redistribue (shuffle) typiquement des téraoctets de données sur le réseau pour que les clés correspondantes se retrouvent sur le même nœud worker. À la place, les équipes d'ingénierie de Moloco ont converti les tables sources en tables Iceberg bucketées sur leur colonne de clé de jointure commune, puis ont réglé la requête Spark SQL pour utiliser le Storage Partitioned Join (SPJ) de Spark.

C'est possible lorsque les tables Iceberg sources partagent des spécifications de bucketing identiques : Spark SPJ reconnaît alors que les clés correspondantes sont déjà colocalisées dans des buckets de stockage correspondants sur Cloud Storage. Chaque executor Spark joint localement les buckets qui lui sont assignés, évitant totalement la phase de shuffle réseau.

Ce dernier changement d'ingénierie était particulièrement prometteur. Auparavant, Moloco exécutait une jointure de neuf tables en SQL BigQuery qui était performante, mais nécessitait un shuffle global sur le cluster. Si ce pipeline précis de jointure à neuf tables reste en cours d'évaluation en raison de considérations opérationnelles distinctes, Moloco exploite activement des tables Iceberg bucketées avec Spark SPJ dans d'autres workloads de production en direct, pour exécuter les jointures lourdes plus rapidement et pour une fraction du coût de calcul.

### Préparer le lakehouse pour les agents

Même si Moloco est encore en train de migrer vers le lakehouse ses workflows en aval de génération de features et d'entraînement de modèles, le passage de fichiers binaires propriétaires sur Cloud Storage à des tables Iceberg ouvertes a déjà ouvert la voie à l'utilisation d'agents IA.

Comme Iceberg fournit un schéma standardisé et une couche de métadonnées, les analystes humains comme les agents IA peuvent inspecter et interroger simultanément les mêmes jeux de données. Aujourd'hui, les ingénieurs de Moloco utilisent des agents IA pour aider à rédiger et implémenter de nouveaux pipelines de données. À l'avenir, l'équipe prévoit d'étendre son usage de Gemini, aux côtés d'autres modèles, dans les notebooks Colab et les agent workbenches, pour assister l'exploration interactive des données, surveiller la santé de l'infrastructure et ajuster dynamiquement les paramètres des jobs Spark à partir de la télémétrie d'exécution historique.

### Points à retenir pour votre architecture lakehouse

Si vous concevez ou modernisez une plateforme de données à haut débit sur Google Cloud, l'architecture de Moloco offre quatre patterns pratiques applicables dès aujourd'hui :

1. **Associer Iceberg sur Cloud Storage à du calcul multi-moteurs :** utilisez Managed Service for Apache Spark pour les transformations batch lourdes et BigQuery pour le SQL interactif sur les mêmes tables Iceberg du Lakehouse, en vous appuyant sur le predicate pushdown et la projection de colonnes pour éviter les scans de table complets.
2. **Aligner les frontières de partition sur les calendriers d'ingestion :** écraser une seule partition Iceberg alignée sur le temps à chaque exécution batch donne une idempotence native lors des reprises de jobs.
3. **Co-bucketer les tables pour des jointures sans shuffle :** si vos pipelines joignent de façon répétée de grandes tables sur la même clé, bucketez vos tables Iceberg sur cette clé et activez le Storage Partitioned Join de Spark pour éliminer les shuffles réseau.
4. **Combiner l'ergonomie de PySpark et la vitesse des UDF Java :** gardez l'orchestration des pipelines en PySpark pour la productivité des développeurs, mais déplacez les transformations personnalisées gourmandes en CPU vers des UDF Java compilées.

Prêt à construire votre propre borderless lakehouse ? Explorez les guides d'architecture du borderless Lakehouse de Google Cloud et apprenez à exécuter des workloads Spark serverless avec Managed Service for Apache Spark.

## Pourquoi ça compte
Ce retour d'expérience chiffré montre qu'un lakehouse ouvert sur Iceberg peut rivaliser en performance avec le stockage natif d'un data warehouse tout en réduisant coûts et charge opérationnelle. Il donne aussi des patterns concrets (idempotence par partition, SPJ, UDF Java) utiles à toute équipe data qui traite de gros volumes, et il illustre comment un format ouvert prépare les données à l'usage par des agents IA. Il s'agit toutefois d'un article publié par Google Cloud, donc d'un témoignage client à lire avec ce biais en tête.
